"""Tests für die Fog-Maske (Einheit 7a1, F1), ohne Qt bis auf den letzten Abschnitt."""

import dataclasses
import os
import time

import numpy as np
import pytest

from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import MASK_SCALE, Fog, Scene, Token

SECRET = "GEHEIM"


def released(width=400, height=300) -> Scene:
    scene = Scene(width, height)
    scene.release_to_players()
    return scene


def mask_of(snap) -> np.ndarray:
    fog = snap.fog
    return np.frombuffer(fog.mask, dtype=np.uint8).reshape(fog.mask_height, fog.mask_width)


# --- Maske ---


def test_mask_size_rounds_up():
    fog = Fog(401, 299)
    assert (fog.mask_width, fog.mask_height) == (101, 75)
    assert MASK_SCALE == 4


def test_starts_fully_covered():
    fog = Fog(400, 300)
    assert fog.all_covered and not fog.all_revealed
    assert fog.is_covered(200, 150)


def test_reveal_circle_only_inside():
    scene = released()
    scene.reveal_circle(200, 150, 40)
    fog = scene.fog
    assert not fog.is_covered(200, 150)
    assert not fog.is_covered(230, 150)
    assert fog.is_covered(250, 150)
    assert fog.is_covered(200, 200)
    assert not fog.all_covered and not fog.all_revealed


def test_cover_circle_inside_revealed_area():
    scene = released()
    scene.reveal_all()
    scene.cover_circle(100, 100, 20)
    assert scene.fog.is_covered(100, 100)
    assert not scene.fog.is_covered(140, 100)
    assert not scene.fog.all_revealed


def test_version_and_notification_only_on_real_change():
    scene = released()
    calls = []
    scene.subscribe(lambda: calls.append(1))
    v = scene.fog.version
    scene.reveal_circle(200, 150, 40)
    scene.reveal_circle(200, 150, 40)  # schon aufgedeckt
    scene.reveal_circle(200, 150, 10)  # liegt komplett im aufgedeckten Kreis
    scene.cover_circle(10, 10, 5)  # schon zugedeckt
    assert scene.fog.version == v + 1
    assert calls == [1]


def test_outside_map_counts_as_covered():
    scene = released()
    scene.reveal_all()
    assert scene.fog.is_covered(-1, 10)
    assert scene.fog.is_covered(10, 300)
    assert not scene.fog.is_covered(399, 299)


def test_circle_partly_outside_map():
    scene = released()
    scene.reveal_circle(0, 0, 30)
    assert not scene.fog.is_covered(2, 2)
    scene.reveal_circle(-500, -500, 30)  # ganz außerhalb: keine Änderung, kein Fehler


def test_reveal_all_and_cover_all_with_partial_mask():
    scene = released()
    scene.reveal_circle(200, 150, 40)
    scene.reveal_all()
    assert scene.fog.all_revealed
    scene.cover_all()
    assert scene.fog.all_covered


def test_set_mask_checks_shape():
    fog = Fog(400, 300)
    with pytest.raises(ValueError):
        fog.set_mask(np.ones((10, 10), dtype=bool))
    assert fog.set_mask(np.ones((75, 100), dtype=bool))
    assert fog.all_revealed


# --- Spielersicht (E-039, Prüfung H3, M2) ---


def test_snapshot_mask_is_bytes_and_matches():
    scene = released()
    scene.reveal_circle(200, 150, 40)
    snap = project(scene)
    assert isinstance(snap.fog.mask, bytes)
    m = mask_of(snap)
    assert m[150 // 4, 200 // 4] == 1
    assert m[0, 0] == 0
    assert hash(snap.fog) == hash(project(scene).fog)  # vergleich- und hashbar
    assert snap == project(scene)


def test_snapshot_mask_detached_from_model():
    scene = released()
    snap = project(scene)
    scene.reveal_all()
    assert mask_of(snap).max() == 0
    with pytest.raises(dataclasses.FrozenInstanceError):
        snap.fog.mask = b""  # type: ignore[misc]


def test_locked_scene_gives_covered_mask_even_when_revealed():
    scene = Scene(400, 300)
    scene.reveal_all()
    snap = project(scene)
    assert snap.fog.all_covered and not snap.fog.all_revealed
    assert mask_of(snap).max() == 0
    scene.release_to_players()
    snap2 = project(scene)
    assert mask_of(snap2).min() == 1
    assert snap2.fog.mask != snap.fog.mask  # gleiche Version, anderer Inhalt (Prüfung M2)
    assert snap2.fog.version == snap.fog.version


def test_tokens_at_fog_edge():
    """Seit E-081: Ein Token ist dabei, sobald ein Punkt seines Felds aufgedeckt ist, nicht
    mehr nach seinem Mittelpunkt. Ganz im Fog fehlt es."""
    scene = released()
    scene.add_token(Token("drin", 200, 150, "#ffffff"))
    scene.add_token(Token("rand", 260, 150, "#ffffff"))  # Mitte im Fog, Feld ragt hinein
    scene.add_token(Token("draussen", 400, 150, "#ffffff"))  # Feld ganz im Fog
    scene.reveal_circle(200, 150, 40)
    assert [t.id for t in project(scene).tokens] == ["drin", "rand"]
    scene.cover_circle(200, 150, 10)  # Mitte von "drin" zu, Rand weiter offen
    assert [t.id for t in project(scene).tokens] == ["drin", "rand"]
    scene.cover_all()
    assert project(scene).tokens == ()


def test_secret_token_under_partial_fog():
    scene = released()
    scene.reveal_circle(200, 150, 40)
    scene.add_token(Token(SECRET, 300, 250, SECRET))  # sichtbar, aber unter Fog
    snap = project(scene)
    assert all(t.id != SECRET for t in snap.tokens)
    assert SECRET.encode() not in snap.fog.mask


def test_snapshot_reuses_mask_bytes_per_version():
    scene = released(3200, 2000)
    scene.reveal_circle(500, 500, 100)
    a = project(scene).fog.mask
    b = project(scene).fog.mask
    assert a is b  # keine Kopie bei Token-Bewegungen


# --- Leistung (Prüfung N6) ---


def test_large_map_brush_and_projection_are_fast():
    scene = released(8000, 8000)  # Maske 2000 × 2000
    start = time.perf_counter()
    for i in range(20):
        scene.reveal_circle(1000 + 50 * i, 1000, 400)  # großer Pinsel
        project(scene)
    per_stroke = (time.perf_counter() - start) * 1000 / 20
    print(f"Großer Pinsel auf 8000 × 8000: {per_stroke:.1f} ms pro Tupfer inkl. project()")
    limit = 60 if os.environ.get("CI") else 120
    assert per_stroke < limit


# --- Spielerfenster: teilweise Maske (H4-Übergang aus 7a1 seit 7b1 abgelöst) ---


def test_player_window_shows_revealed_part_only():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtGui import QColor, QPixmap
    from PySide6.QtWidgets import QApplication

    from dnd_tool.ui_player.renderer import PlayerRenderer

    QApplication.instance() or QApplication([])
    pm = QPixmap(400, 300)
    pm.fill(QColor("gray"))
    scene = released()
    scene.add_token(Token("a", 200, 150, "#ffffff"))
    r = PlayerRenderer(pm)
    scene.subscribe(lambda: r.apply(project(scene)))
    scene.reveal_circle(200, 150, 40)
    assert r.map_shown and not r.covered  # teilweise: Kacheln sichtbar
    image = r._tiles[(0, 0)].pixmap().toImage()
    assert QColor(image.pixel(200, 150)).name() == "#808080"  # aufgedeckt: Karte
    assert QColor(image.pixel(20, 20)).name() == "#000000"  # zugedeckt: schwarz
    assert set(r.items) == {"a"}
    scene.cover_all()
    assert r.covered and not r.map_shown


def test_paint_circles_is_one_change():
    scene = released()
    calls = []
    scene.subscribe(lambda: calls.append(1))
    v = scene.fog.version
    scene.paint_circles([(50, 50), (100, 50), (150, 50)], 20, reveal=True)
    assert scene.fog.version == v + 1 and calls == [1]
    assert not scene.fog.is_covered(100, 50)
    scene.paint_circles([(50, 50), (100, 50)], 20, reveal=True)  # schon offen
    assert calls == [1]
    scene.paint_circles([(100, 50)], 20, reveal=False)
    assert scene.fog.is_covered(100, 50) and calls == [1, 1]
