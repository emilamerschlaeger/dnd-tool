"""Tests für Plan 48a (B2 der Analyse 1): Im Vollweg nimmt das Spielerbild das Grundbild
aus dem Speicher des Teil-Updates. Pflicht: Jede Kachel und jede Überblendung gleich einem
Renderer, der das Grundbild immer neu rechnet, auch nach Anzeige- und Grid-Wechseln."""

import dataclasses
import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from tests.test_unit28a import S, blobs, noise_pixmap, render, snap  # noqa: E402
from tests.test_unit29b import DISPLAYS, TOKENS, assert_same, change, covered_snap  # noqa: E402

from dnd_tool.core.player_snapshot import PlayerGrid  # noqa: E402
from dnd_tool.ui_player import renderer as R  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402

W, H = 1100, 700


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def pair(pixmap, display):
    """Renderer wie im Spiel gegen Referenz: ganze Kacheln, Grundbild immer neu."""
    reuse = R.PlayerRenderer(pixmap, display)
    fresh = R.PlayerRenderer(pixmap, display)
    fresh.partial_updates = False
    fresh.reuse_base = False
    return reuse, fresh


def other_display(display, rng):
    """Andere Helligkeit, anderer Kontrast, andere Grid-Farbe und -Stärke."""
    return dataclasses.replace(
        display,
        brightness=int(rng.integers(-40, 41)),
        contrast=int(rng.integers(60, 180)),
        grid_rgb=str(rng.choice(["#000000", "#ffffff", "#806040"])),
        grid_width=float(rng.choice([1.0, 2.0, 5.0])),
    )


def run(seed, display, steps=24, size=(W, H), dispose_at=None):
    """Zufallsfolge. ``size``: Kartenmaße, auch nicht durch 4 teilbar. ``dispose_at``:
    Schritt, vor dem beide Renderer abgelöst werden (51b, N2 der Prüfung zu 48)."""
    w, h = size
    rng = np.random.default_rng(seed)
    mh, mw = math.ceil(h / S), math.ceil(w / S)
    reuse, fresh = pair(noise_pixmap(seed, w, h), display)
    grid = PlayerGrid(3.0, 5.0, 37.0)
    levels = np.zeros((mh, mw), np.uint8)
    levels[: mh // 2, : mw // 2] = blobs(rng, size=5)[: mh // 2, : mw // 2]
    clock = 0.0
    for step in range(steps):
        event = rng.random()
        if event < 0.3:  # alle Kacheln: Grundhelligkeit umschalten (Vollweg)
            levels = np.where(levels == 2, 1, np.where(levels == 1, 2, levels)).astype(np.uint8)
            if not levels.any():
                levels[:, :] = 2
        elif step:
            levels = change(levels, rng, mh, mw)
        for r in (reuse, fresh):
            r.clock = lambda c=clock: c
        if event > 0.92:  # echtes Zudecken und wieder auf
            for r in (reuse, fresh):
                r.apply(covered_snap(levels, w, h))
            if rng.random() < 0.6:  # Anzeige ändern, solange zugedeckt (N1 der Prüfung zu 48)
                new = other_display(display, rng)
                for r in (reuse, fresh):
                    r.set_display(new)
        elif event > 0.82:  # Anzeige wechseln: Helligkeit, Kontrast, Grid-Farbe und -Stärke
            new = other_display(display, rng)
            for r in (reuse, fresh):
                r.set_display(new)
        elif event > 0.72:  # Grid an, aus oder verschoben
            grid = (
                None
                if grid is not None and rng.random() < 0.4
                else PlayerGrid(*map(float, rng.uniform([0, 0, 25], [30, 30, 60])))
            )
        if step == dispose_at:  # abgelöst (Kartenwechsel), danach nichts mehr speichern
            for r in (reuse, fresh):
                r.dispose()
        snapshot = dataclasses.replace(snap(levels, TOKENS, w, h), grid=grid)
        for r in (reuse, fresh):
            r.apply(snapshot)
        assert_same(reuse, fresh, (seed, step, "nach apply"))
        if dispose_at is not None and step >= dispose_at:
            assert not reuse._tile_base and not reuse._tile_image, (seed, step)
        clock += float(rng.choice([0.05, 0.15, 0.5]))
        for r in (reuse, fresh):
            r.clock = lambda c=clock: c
            r._tick_fades()
        assert_same(reuse, fresh, (seed, step, "Zwischenbild"))
        assert np.array_equal(render(reuse, w, h), render(fresh, w, h))
    return reuse


@pytest.mark.parametrize("display_index", range(len(DISPLAYS)))
@pytest.mark.parametrize("seed", range(3))
def test_b2_reuse_equals_fresh_base(qapp, display_index, seed):
    run(500 + 10 * display_index + seed, DISPLAYS[display_index])


@pytest.mark.parametrize("size", [(1101, 703), (1103, 701), (1102, 698)])
@pytest.mark.parametrize("seed", range(3))
def test_b2_edge_tiles_not_divisible_by_4(qapp, size, seed):
    """Kartenmaße nicht durch 4 teilbar (N2 der Prüfung zu 48): Randkacheln werden nicht
    gespeichert, das Bild bleibt gleich der Referenz."""
    reuse = run(700 + seed, DISPLAYS[seed % len(DISPLAYS)], size=size)
    stored = set(reuse._tile_base)
    assert stored and stored == set(reuse._tile_image)
    assert stored < set(reuse._tiles)  # Randkacheln fehlen im Speicher


@pytest.mark.parametrize("dispose_at", [1, 6, 15])
@pytest.mark.parametrize("seed", range(2))
def test_b2_dispose_mid_sequence(qapp, dispose_at, seed):
    """Abgelöst mitten in der Folge (N2 der Prüfung zu 48): Speicher sofort leer, danach
    nichts mehr gespeichert, Bild gleich der Referenz."""
    run(800 + seed, DISPLAYS[seed % len(DISPLAYS)], dispose_at=dispose_at)


def count_tone(monkeypatch):
    calls = []
    real = R.apply_tone

    def counting(*args):
        calls.append(1)
        return real(*args)

    monkeypatch.setattr(R, "apply_tone", counting)
    return calls


def test_b2_display_change_while_covered(qapp):
    """Beamer-Fall gezielt (N1 der Prüfung zu 48): zudecken, Helligkeit ändern, aufdecken.
    Das Bild zeigt die neue Helligkeit, gleich einem frischen Renderer."""
    display = PlayerDisplay(fade_ms=0, brightness=10, contrast=120, grid_width=2.0)
    pm = noise_pixmap(6, W, H)
    renderer = R.PlayerRenderer(pm, display)
    mh, mw = math.ceil(H / S), math.ceil(W / S)
    levels = np.ones((mh, mw), np.uint8)
    levels[: mh // 2] = 2
    grid = PlayerGrid(3.0, 5.0, 37.0)
    shown = dataclasses.replace(snap(levels, (), W, H), grid=grid)
    renderer.apply(shown)
    renderer.apply(dataclasses.replace(covered_snap(levels, W, H), grid=grid))
    changed = dataclasses.replace(display, brightness=-30, contrast=80)
    renderer.set_display(changed)
    renderer.apply(shown)
    fresh = R.PlayerRenderer(pm, changed)
    fresh.reuse_base = False
    fresh.apply(shown)
    assert np.array_equal(render(renderer, W, H), render(fresh, W, H))


def test_b2_all_tiles_without_recomputing_base(qapp, monkeypatch):
    """Grundhelligkeit umschalten mit Beamer-Profil: keine Kachel rechnet Helligkeit und
    Kontrast neu."""
    display = PlayerDisplay(fade_ms=0, brightness=10, contrast=120)
    renderer = R.PlayerRenderer(noise_pixmap(1, W, H), display)
    mh, mw = math.ceil(H / S), math.ceil(W / S)
    explored = np.ones((mh, mw), np.uint8)
    renderer.apply(snap(explored, (), W, H))
    calls = count_tone(monkeypatch)
    renderer.apply(snap(explored * 2, (), W, H))
    assert renderer.tiles_rendered and not calls


def test_b2_display_change_recomputes_base(qapp, monkeypatch):
    """Nach einem Anzeige-Wechsel wird jedes Grundbild neu gerechnet (Speicher geleert)."""
    display = PlayerDisplay(fade_ms=0, brightness=10, contrast=120)
    renderer = R.PlayerRenderer(noise_pixmap(2, W, H), display)
    mh, mw = math.ceil(H / S), math.ceil(W / S)
    levels = np.ones((mh, mw), np.uint8)
    renderer.apply(snap(levels, (), W, H))
    calls = count_tone(monkeypatch)
    renderer.set_display(dataclasses.replace(display, brightness=-20))
    assert len(calls) == len(renderer._tiles)


def test_b2_grid_change_matches_fresh_renderer(qapp):
    """Grid verschoben, danach alle Kacheln: Bild wie ein frischer Renderer."""
    display = PlayerDisplay(fade_ms=0, brightness=15, contrast=130, grid_width=3.0)
    pm = noise_pixmap(3, W, H)
    renderer = R.PlayerRenderer(pm, display)
    mh, mw = math.ceil(H / S), math.ceil(W / S)
    levels = np.ones((mh, mw), np.uint8)
    first = dataclasses.replace(snap(levels, (), W, H), grid=PlayerGrid(0.0, 0.0, 40.0))
    moved = dataclasses.replace(snap(levels * 2, (), W, H), grid=PlayerGrid(7.0, 3.0, 40.0))
    renderer.apply(first)
    renderer.apply(moved)
    fresh = R.PlayerRenderer(pm, display)
    fresh.reuse_base = False
    fresh.apply(moved)
    assert np.array_equal(render(renderer, W, H), render(fresh, W, H))
