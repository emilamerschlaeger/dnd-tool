"""Tests für Einheit 38 (W1 Nachtrag, E-144): Wandpunkte rasten am Kartenrand ein und liegen
nie außerhalb der Karte. Vorrang Endpunkt, Rand, Wand. Karte 400 x 300, 1 Kartenpixel = 1
Bildschirmpixel, die Ansicht zeigt auch Bereiche außerhalb der Karte."""

# ruff: noqa: F811 (Fixtures aus test_wall_editor als Parameter)
import dataclasses
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from tests.test_wall_editor import (  # noqa: E402, F401 (Fixtures)
    CTRL,
    LEFT,
    NO,
    app,
    click,
    click_ctrl,
    press,
    qapp,
    seg,
    segs,
    view_point,
)

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.walls import (  # noqa: E402
    WALL,
    Wall,
    clamp_to_map,
    cut_at_border,
    snap_to_border,
)
from dnd_tool.ui_dm.shortcuts import WALL_DRAW, WALL_SELECT  # noqa: E402
from dnd_tool.ui_dm.wall_tool import WallTool  # noqa: E402
from dnd_tool.vision.areas import label_regions  # noqa: E402
from dnd_tool.vision.segments import prepare  # noqa: E402

K = Qt.Key
ALT = Qt.KeyboardModifier.AltModifier


def all_inside(scene):
    return all(
        0 <= v <= lim
        for w in scene.walls.values()
        for v, lim in (
            (w.x1, scene.map_width),
            (w.x2, scene.map_width),
            (w.y1, scene.map_height),
            (w.y2, scene.map_height),
        )
    )


# --- Hilfsfunktionen ohne Qt ---


def test_cut_at_border_keeps_direction_and_sets_exact_border():
    assert cut_at_border((100, 100), (500, 140), 400, 300) == (400.0, 130.0)
    assert cut_at_border((100, 100), (-100, 0), 400, 300) == (0.0, 50.0)
    assert cut_at_border((100, 100), (200, 500), 400, 300) == (150.0, 300.0)
    assert cut_at_border((100, 100), (600, 600), 400, 300) == (300.0, 300.0)  # Ecke
    assert cut_at_border((100, 100), (150, 120), 400, 300) == (150, 120)  # innen: gleich
    assert cut_at_border((0, 100), (50, 100), 400, 300) == (50, 100)  # Start auf dem Rand


def test_clamp_and_snap_to_border():
    assert clamp_to_map(-5, 350, 400, 300) == (0.0, 300.0)
    assert snap_to_border(395, 5, 400, 300, 10) == (400.0, 0.0)
    assert snap_to_border(200, 150, 400, 300, 10) == (200, 150)


# --- Zeichnen über echte Mausereignisse ---


def test_real_clicks_line_over_border_is_cut(app):
    win = app.dm_window
    press(win, K.Key_W)
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 100, 100))
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 500, 140))
    assert segs(app.scene) == {seg((100.0, 100.0), (400.0, 130.0))}
    assert all_inside(app.scene)


def test_real_click_outside_map_starts_on_border(app):
    win = app.dm_window
    press(win, K.Key_W)
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 480, 120))
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 200, 120))
    assert segs(app.scene) == {seg((400.0, 120.0), (200.0, 120.0))}


def test_real_click_near_border_snaps_onto_it(app):
    win = app.dm_window
    press(win, K.Key_W)
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 200, 293))
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 395, 293))  # Ecke rechts unten
    assert segs(app.scene) == {seg((200.0, 300.0), (400.0, 300.0))}


def test_real_ctrl_lock_over_border(app):
    win = app.dm_window
    press(win, K.Key_W)
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 100, 100))
    QTest.mouseClick(viewport, LEFT, CTRL, view_point(win, 520, 103))
    assert segs(app.scene) == {seg((100.0, 100.0), (400.0, 100.0))}


def test_real_alt_grid_over_border(app):
    win = app.dm_window
    press(win, K.Key_W)
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, ALT, view_point(win, 103, 98))
    QTest.mouseClick(viewport, LEFT, ALT, view_point(win, 440, 102))  # Gitterecke 450
    assert segs(app.scene) == {seg((100.0, 100.0), (400.0, 100.0))}


def test_real_room_over_border(app):
    win = app.dm_window
    press(win, K.Key_W)
    viewport = win.view.viewport()
    QTest.mousePress(viewport, LEFT, NO, view_point(win, 300, 100))
    QTest.mouseMove(viewport, view_point(win, 400, 200))
    QTest.mouseMove(viewport, view_point(win, 480, 360))
    QTest.mouseRelease(viewport, LEFT, NO, view_point(win, 480, 360))
    assert all_inside(app.scene)
    assert segs(app.scene) == {
        seg((300.0, 100.0), (400.0, 100.0)),
        seg((400.0, 100.0), (400.0, 300.0)),
        seg((400.0, 300.0), (300.0, 300.0)),
        seg((300.0, 300.0), (300.0, 100.0)),
    }


def test_real_drag_endpoint_over_border(app):
    app.scene.add_wall_segments([(100, 100, 300, 100)])
    win = app.dm_window
    press(win, K.Key_W, Qt.KeyboardModifier.ShiftModifier)
    viewport = win.view.viewport()
    QTest.mousePress(viewport, LEFT, NO, view_point(win, 300, 100))
    QTest.mouseMove(viewport, view_point(win, 380, 100))
    QTest.mouseMove(viewport, view_point(win, 460, 100))
    QTest.mouseRelease(viewport, LEFT, NO, view_point(win, 460, 100))
    assert segs(app.scene) == {seg((100.0, 100.0), (400.0, 100.0))}


# --- Vorrang Endpunkt, Rand, Wand ---


def test_endpoint_beats_border(app):
    app.scene.add_wall_segments([(393, 200, 300, 200)])
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 397, 203)
    click(tool, 397, 250)
    assert seg((393.0, 200.0), (397.0, 250.0)) not in segs(app.scene)
    assert tool.points[0] == (393.0, 200.0)


def test_border_beats_wall(app):
    app.scene.add_wall_segments([(396, 0, 396, 300)])
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 397, 150)  # Wand 1 px, Rand 3 px entfernt: Rand
    assert tool.points[0] == (400.0, 150.0)


def test_old_walls_outside_stay_and_do_not_catch(app):
    old = Wall("alt", 380, 50, 403, 50, WALL)
    app.scene.set_walls([old])
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 399, 53)  # alter Endpunkt außerhalb in Fangweite: fängt nicht, Punkt am Rand
    assert tool.points[0] == (400.0, 53.0)
    assert app.scene.walls["alt"] == old


def test_drag_endpoint_with_alt_over_border(app):
    """Endpunkt mit Alt über den Rand ziehen: Gitterecke außerhalb, geklemmt auf den Rand."""
    app.scene.add_wall_segments([(100, 100, 300, 100)])
    tool = WallTool(app.dm_renderer, WALL_SELECT)
    tool.press(300, 100, True, 1.0)
    tool.move(380, 100, True, 1.0, True)
    tool.move(460, 100, True, 1.0, True)  # Gitterecke (450, 100)
    tool.release(460, 100, True, 1.0)
    assert segs(app.scene) == {seg((100.0, 100.0), (400.0, 100.0))}


def test_wall_drawing_never_reaches_player_scene(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 100, 100)
    click(tool, 500, 140)
    app.scene.reveal_all()
    app.scene.release_to_players()
    snapshot = project(app.scene)
    assert not any("wall" in f.name.lower() for f in dataclasses.fields(snapshot))


# --- Zusammenspiel mit den Lichtbereichen (Akzeptanz) ---


@pytest.mark.parametrize("width", [400, 401, 402, 403])
def test_cave_drawn_to_edge_separates_for_every_width(qapp, tmp_path, width):
    """Eine bis an den Rand gezeichnete Höhle (Maus über den Rand) trennt bei jedem Rest der
    Breite und Höhe beim Teilen durch 4."""
    height = width - 100
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    try:
        a.scene.set_grid(Grid(0, 0, 50))
        tool = WallTool(a.dm_renderer, WALL_DRAW)
        for point in [(width + 80, 100), (200, 100), (200, 400), (width + 50, 400)]:
            click(tool, *point)
        tool.finish()
        assert all_inside(a.scene)
        labels = label_regions(prepare(a.scene.walls.values(), width, height))
        assert len(set(labels.ravel().tolist())) == 2
    finally:
        a.player_window.close()
        a.dm_window.hide()
        QApplication.processEvents()
