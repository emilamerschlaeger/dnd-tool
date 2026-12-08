"""Tests für Einheit 29b: Teil-Update der Kacheln im Spielerfenster (E-098, E-104, E-105).

Pflichtkriterium: Teil-Update und Neuberechnung der ganzen Kachel ergeben dieselben Pixel,
verglichen direkt auf jedem Kachel-Pixmap und jedem Überblendungs-Pixmap (auch im
Überlappungsstreifen, den das Gesamtbild verdeckt), nicht nur auf dem gerenderten Bild.
"""

import dataclasses
import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from tests.test_unit28a import FOG, MH, MW, H, S, W, blobs, noise_pixmap, render, snap  # noqa: E402

from dnd_tool.core.player_snapshot import PlayerGrid, PlayerToken  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import (  # noqa: E402
    CoverFadeItem,
    PlayerFadeItem,
    PlayerRenderer,
)

DISPLAYS = [
    PlayerDisplay(fog_rgb=FOG, fade_ms=400),
    PlayerDisplay(fog_rgb="#0a1028", fade_ms=400, explored_dim=30, brightness=20, contrast=140),
    PlayerDisplay(fog_rgb="#203040", fade_ms=400, explored_dim=75, brightness=-30, contrast=70),
    PlayerDisplay(fog_rgb=FOG, fade_ms=0, explored_dim=50),
]
TOKENS = (PlayerToken("m", 300.0, 200.0, "#ff0000", 60.0),)


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def pixels_of(image: QImage) -> tuple:
    """Rohdaten im eigenen Format, ohne Umwandlung: Eine Umwandlung nach ARGB32 würde
    Pixel mit Alpha 0 und Farbe verstecken (Prüfbefund P-N1 nach 29b)."""
    assert image.depth() == 32, image.format()
    arr = np.frombuffer(image.constBits(), np.uint32).reshape(image.height(), -1)
    return image.format(), arr[:, : image.width()].copy()


def same_pixels(a: tuple, b: tuple) -> bool:
    return a[0] == b[0] and np.array_equal(a[1], b[1])


def assert_same(part: PlayerRenderer, full: PlayerRenderer, where) -> None:
    """Jedes Kachel-Pixmap, jede Überblendung und das gespeicherte Kachelbild gleich."""
    assert part._tiles.keys() == full._tiles.keys()
    for key, tile in part._tiles.items():
        a = pixels_of(tile.pixmap().toImage())
        b = pixels_of(full._tiles[key].pixmap().toImage())
        assert same_pixels(a, b), (where, key, "Kachel")
        stored = part._tile_image.get(key)
        if stored is not None:  # gespeichertes Kachelbild ist der angezeigte Endstand
            assert np.array_equal(pixels_of(stored)[1], a[1]), (where, key, "Speicher")
    assert part._fades.keys() == full._fades.keys(), where
    for key, (item, start, duration) in part._fades.items():
        other, other_start, other_duration = full._fades[key]
        assert type(item) is type(other), (where, key)
        assert (start, duration) == (other_start, other_duration)
        assert item.opacity() == other.opacity()
        # Jedes Element nach Typ vergleichen, ein unbekanntes lässt den Test scheitern
        # (Prüfbefund P-M2 nach 29b: sonst greift der Vergleich für 28b stumm nicht)
        if isinstance(item, PlayerFadeItem):
            a = pixels_of(item.pixmap().toImage())
            b = pixels_of(other.pixmap().toImage())
            assert same_pixels(a, b), (where, key, "Überblendung")
            assert item.parentItem() is part._tiles[key] and other.parentItem() is full._tiles[key]
        elif isinstance(item, CoverFadeItem):
            assert item.rect() == other.rect(), (where, key)
            assert item.brush().color() == other.brush().color(), (where, key)
        else:
            raise AssertionError(f"unbekanntes Überblendungselement {type(item)}")


def pair(pixmap, display):
    part = PlayerRenderer(pixmap, display)
    full = PlayerRenderer(pixmap, display)
    full.partial_updates = False
    # Referenz rechnet auch das Grundbild immer neu (M1 der Prüfung nach dem Bau zu 48)
    full.reuse_base = False
    return part, full


def change(levels, rng, mh, mw):
    levels = levels.copy()
    kind = rng.random()
    if kind < 0.4:  # Keil, steil oder flach
        y0, x0 = int(rng.integers(0, mh)), int(rng.integers(0, mw))
        slope = float(rng.choice([0.2, 0.5, 1.0, 2.0]))
        width, value = int(rng.integers(3, 9)), int(rng.integers(0, 3))
        for k in range(40):
            y, x = y0 + k, x0 + int(round(k * slope))
            if y < mh:
                levels[y, max(x, 0) : max(x + width, 0)] = value
    elif kind < 0.7:  # Rechteck, oft an Kachelgrenzen
        y = int(rng.choice([int(rng.integers(0, mh)), 125, 127, 128, 129]))
        x = int(rng.choice([int(rng.integers(0, mw)), 125, 127, 128, 129, 255, 256]))
        size = int(rng.integers(1, 25))
        levels[y : y + size, x : x + size] = rng.integers(0, 3)
    else:  # einzelne Blöcke
        for _ in range(int(rng.integers(1, 6))):
            levels[int(rng.integers(0, mh)), int(rng.integers(0, mw))] = rng.integers(0, 3)
    return levels


def covered_snap(levels, width, height):
    s = snap(levels, TOKENS, width, height)
    return dataclasses.replace(s, fog=dataclasses.replace(s.fog, all_covered=True))


def run_sequence(seed, display, steps, width=W, height=H, with_grid=True):
    """Folge mit Teil- und Vollweg: Abgleiche während laufender Überblendung, echtes
    Zudecken, Anzeige- und Grid-Wechsel mitten in der Folge. Vergleich nach jedem Schritt,
    auch bei Zwischenbildern der Überblendung."""
    rng = np.random.default_rng(seed)
    mh, mw = math.ceil(height / S), math.ceil(width / S)
    pm = noise_pixmap(seed, width, height)
    part, full = pair(pm, display)
    grid = PlayerGrid(3.0, 5.0, 37.0) if with_grid else None
    levels = np.zeros((mh, mw), np.uint8)
    levels[: mh // 2, : mw // 2] = blobs(rng, size=5)[: mh // 2, : mw // 2]
    clock = 0.0
    for step in range(steps):
        if step:
            levels = change(levels, rng, mh, mw)
        event = rng.random()
        for r in (part, full):
            r.clock = lambda c=clock: c
        if event < 0.05:  # echtes Zudecken und wieder auf
            for r in (part, full):
                r.apply(covered_snap(levels, width, height))
        elif event < 0.12:  # Anzeige wechseln, alles, was das Grundbild bestimmt (P-M3)
            new = dataclasses.replace(
                display,
                explored_dim=int(rng.integers(20, 80)),
                brightness=int(rng.integers(-40, 41)),
                contrast=int(rng.integers(60, 180)),
                fog_rgb=str(rng.choice(["#000000", "#0a1028", "#203040"])),
                grid_rgb=str(rng.choice(["#000000", "#ffffff", "#806040"])),
                grid_width=float(rng.choice([1.0, 2.0, 5.0])),
            )
            for r in (part, full):
                r.set_display(new)
        elif event < 0.2 and with_grid:  # Grid an, aus, verschoben oder andere Größe
            grid = (
                None
                if grid is not None and rng.random() < 0.4
                else PlayerGrid(
                    float(rng.uniform(0, 30)), float(rng.uniform(0, 30)), float(rng.uniform(25, 60))
                )
            )
        snapshot = dataclasses.replace(snap(levels, TOKENS, width, height), grid=grid)
        for r in (part, full):
            r.apply(snapshot)
        assert_same(part, full, (seed, step, "nach apply"))
        clock += float(rng.choice([0.05, 0.15, 0.5]))  # oft noch während der Überblendung
        for r in (part, full):
            r.clock = lambda c=clock: c
            r._tick_fades()
        assert_same(part, full, (seed, step, "Zwischenbild"))
        assert np.array_equal(render(part, width, height), render(full, width, height))
    return part


@pytest.mark.parametrize("display_index", range(len(DISPLAYS)))
@pytest.mark.parametrize("seed", range(3))
def test_partial_equals_full_on_random_sequences(qapp, display_index, seed):
    part = run_sequence(100 * display_index + seed, DISPLAYS[display_index], steps=20)
    assert part.partial_tiles > 0  # das Teil-Update lief wirklich


def test_long_sequence(qapp):
    """Fehler eines Teil-Updates blieben dauerhaft stehen: lange Folge."""
    part = run_sequence(7, DISPLAYS[0], steps=100, with_grid=False)
    assert part.partial_tiles > 50


@pytest.mark.parametrize(("width", "height"), [(1101, 701), (1099, 702)])
def test_map_size_not_divisible_by_block(qapp, width, height):
    """Randkacheln, die nicht in ganzen Blöcken aufgehen, laufen über den Vollweg."""
    part = run_sequence(11, DISPLAYS[0], steps=12, width=width, height=height)
    assert part.partial_tiles > 0


def test_single_tile_map(qapp):
    """Karte mit einer Kachel: Die zusätzliche Sicherung "alle Kacheln neu, dann Vollweg"
    (Prüfbefund M1, bewusst behalten) greift immer, das Teil-Update läuft dort nie. Solche
    Karten sind höchstens 512 px groß und schnell. Bilder trotzdem gleich."""
    part = run_sequence(12, DISPLAYS[1], steps=12, width=400, height=300)
    assert part.partial_tiles == 0


# --- Speicher, Abbruch, Ablösen ---


def test_dispose_clears_cache_and_does_not_refill(qapp):
    part, _ = pair(noise_pixmap(1), DISPLAYS[0])
    levels = blobs(np.random.default_rng(1))
    part.apply(snap(levels, TOKENS))
    assert part._tile_image and part._tile_base
    part.dispose()
    assert not part._tile_image and not part._tile_base
    part.apply(snap(change(levels, np.random.default_rng(2), MH, MW), TOKENS))
    assert not part._tile_image and not part._tile_base


def test_after_cover_full_tiles_then_partial_again(qapp):
    """Nach "zugedeckt" rechnet der nächste Abgleich jede Kachel ganz, danach wieder
    Teil-Updates. Der Speicher bleibt dabei stehen (kein Pendeln im Dauertest)."""
    rng = np.random.default_rng(1)
    part, full = pair(noise_pixmap(1), DISPLAYS[3])
    levels = blobs(rng)
    for r in (part, full):
        r.apply(snap(levels, TOKENS))
        r.apply(covered_snap(levels, W, H))
    assert len(part._tile_image) == len(part._tiles)
    levels = change(levels, rng, MH, MW)
    before = part.partial_tiles
    for r in (part, full):
        r.apply(snap(levels, TOKENS))
    assert part.partial_tiles == before  # Vollweg nach dem Zudecken
    assert_same(part, full, "nach Zudecken")
    levels = levels.copy()
    levels[10:20, 10:20] = 2 - levels[10:20, 10:20]
    for r in (part, full):
        r.apply(snap(levels, TOKENS))
    assert part.partial_tiles > before
    assert_same(part, full, "danach Teil-Update")


def test_abort_in_the_middle_falls_back_to_full(qapp, monkeypatch):
    """Bricht ein Abgleich mitten im Teil-Update ab, rechnet der nächste jede Kachel ganz
    neu, kein Block bleibt auf einem halben Stand (Prüfbefund M2)."""
    rng = np.random.default_rng(3)
    pm = noise_pixmap(3)
    part, full = pair(pm, DISPLAYS[0])
    levels = blobs(rng)
    for r in (part, full):
        r.apply(snap(levels, TOKENS))
    levels = levels.copy()
    levels[:, : MW // 2] = 2  # große Änderung über mehrere Kacheln
    calls = {"n": 0}
    original = PlayerRenderer._mix_blocks

    def failing(self, *args, **kwargs):
        calls["n"] += 1
        if calls["n"] == 2:
            raise MemoryError("künstlich")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(PlayerRenderer, "_mix_blocks", failing)
    with pytest.raises(MemoryError):
        part.apply(snap(levels, TOKENS))
    assert calls["n"] == 2
    assert not part._tile_image and part._rendered_mask is None
    monkeypatch.setattr(PlayerRenderer, "_mix_blocks", original)
    part.apply(snap(levels, TOKENS))
    full.apply(snap(levels, TOKENS))
    for r in (part, full):
        r.finish_fades()
    assert_same(part, full, "nach Abbruch")


def test_abort_in_full_path_falls_back_to_full(qapp, monkeypatch):
    """Prüfbefund P-N2 nach 29b: Abbruch auch im Vollweg (Anzeige-Wechsel rechnet jede
    Kachel ganz), danach stimmt alles mit einem Renderer ohne Abbruch überein."""
    rng = np.random.default_rng(6)
    part, full = pair(noise_pixmap(6), DISPLAYS[1])
    levels = blobs(rng)
    for r in (part, full):
        r.apply(snap(levels, TOKENS))
    calls = {"n": 0}
    original = PlayerRenderer._mix_tile

    def failing(self, *args, **kwargs):
        calls["n"] += 1
        if calls["n"] == 3:
            raise MemoryError("künstlich")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(PlayerRenderer, "_mix_tile", failing)
    new_display = dataclasses.replace(DISPLAYS[1], brightness=-20)
    with pytest.raises(MemoryError):
        part.set_display(new_display)
    assert not part._tile_image and part._rendered_mask is None
    monkeypatch.setattr(PlayerRenderer, "_mix_tile", original)
    full.set_display(new_display)
    levels = change(levels, rng, MH, MW)
    for r in (part, full):
        r.apply(snap(levels, TOKENS))
        r.finish_fades()
    assert_same(part, full, "nach Abbruch im Vollweg")


def test_writing_stored_image_does_not_change_pixmap(qapp):
    """Speicher-Regel (Lehre 28a): Das angezeigte Pixmap teilt keinen Speicher, in den das
    Teil-Update später schreibt."""
    part, _ = pair(noise_pixmap(4), DISPLAYS[3])
    part.apply(snap(blobs(np.random.default_rng(4)), TOKENS))
    key = next(iter(part._tile_image))
    shown = pixels_of(part._tiles[key].pixmap().toImage())
    image = part._tile_image[key]
    view = np.frombuffer(image.bits(), np.uint32)
    view[:] = 0xFF123456
    del view
    assert same_pixels(pixels_of(part._tiles[key].pixmap().toImage()), shown)


def test_display_change_renders_full_tiles(qapp):
    part, _ = pair(noise_pixmap(5), DISPLAYS[0])
    levels = blobs(np.random.default_rng(5))
    part.apply(snap(levels, TOKENS))
    before = part.partial_tiles
    part.set_display(dataclasses.replace(DISPLAYS[0], explored_dim=20))
    assert part.partial_tiles == before


# --- Abnahmeaufbau: Teil gegen Voll ---


def test_acceptance_setup_partial_equals_full(qapp, tmp_path):
    """Künstliche Stadt mit 1000 Stücken und echter Sicht: Abgleiche der App (Teil-Update)
    gegen einen Renderer, der jede Kachel ganz rechnet."""
    from tests.test_vision import town

    from dnd_tool.app import App
    from dnd_tool.core.grid import Grid
    from dnd_tool.core.player_snapshot import project
    from dnd_tool.core.scene import Token

    width, height = 4800, 4000
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "gross.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    try:
        a.scene.set_grid(Grid(0, 0, 100))
        a.scene.set_walls(town(1000, width, height, seed=7))
        for i, (x, y) in enumerate([(1450, 1250), (3350, 1250), (1450, 2850), (3350, 2850)]):
            a.scene.add_token(Token(f"p{i}", x, y, "#d03030", True, gives_vision=True))
        a.scene.release_to_players()
        a.scene.set_auto_vision(True)
        QApplication.processEvents()
        part = a.player_renderer
        full = PlayerRenderer(QPixmap.fromImage(image), part.display)
        full.partial_updates = False
        part.clock = full.clock = lambda: 0.0  # gleiche Startzeiten der Überblendungen
        full.apply(project(a.scene))
        part.finish_fades()
        full.finish_fades()
        for x, y in [(3250, 2850), (3350, 2750), (3150, 2950), (1500, 1300), (3350, 2850)]:
            a.scene.begin_move(["p3"])
            a.scene.move_token("p3", x, y)
            a.scene.end_move()
            QApplication.processEvents()
            full.apply(project(a.scene))
            assert_same(part, full, (x, y))
        assert part.partial_tiles > 0
    finally:
        a.player_window.close()
        a.dm_window.hide()
