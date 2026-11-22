"""Tests für den Wand-Editor (Einheit 21, W1b, E-064, E-068, E-069)."""

import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QPoint, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import WALL_UNDO_STEPS, Scene, Token  # noqa: E402
from dnd_tool.core.walls import (  # noqa: E402
    DOOR,
    SNAP_ENDPOINT,
    SNAP_FREE,
    SNAP_WALL,
    WALL,
    Wall,
    WallIndex,
    open_ends,
)
from dnd_tool.ui_dm.shortcuts import NORMAL, WALL_DRAW, WALL_SELECT  # noqa: E402
from dnd_tool.ui_dm.wall_tool import WallTool  # noqa: E402

K = Qt.Key
LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier
ALT = Qt.KeyboardModifier.AltModifier
SHIFT = Qt.KeyboardModifier.ShiftModifier
CTRL = Qt.KeyboardModifier.ControlModifier
CELL = 50
SECRET = "GEHEIM"


def segs(scene):
    """Wände als Menge ungerichteter Strecken (Reihenfolge der Punkte egal)."""
    out = set()
    for w in scene.walls.values():
        a, b = (w.x1, w.y1), (w.x2, w.y2)
        out.add((min(a, b), max(a, b), w.kind))
    return out


def seg(a, b, kind=WALL):
    return (min(a, b), max(a, b), kind)


# --- Kern: Anlegen, Teilen, Verschieben, Löschen, Rückgängig ---


def test_add_segments_and_t_junction_splits_existing_wall():
    scene = Scene(1000, 1000)
    scene.add_wall_segments([(0, 0, 300, 0)])
    scene.add_wall_segments([(100, 0, 100, 200)])  # T-Stoß auf die erste Wand
    assert segs(scene) == {
        seg((0, 0), (100, 0)),
        seg((100, 0), (300, 0)),
        seg((100, 0), (100, 200)),
    }


def test_zero_length_segment_is_ignored():
    scene = Scene(1000, 1000)
    assert scene.add_wall_segments([(5, 5, 5, 5)]) == []
    assert scene.walls == {} and not scene.can_undo_walls


def test_move_point_takes_all_attached_walls():
    scene = Scene(1000, 1000)
    scene.add_wall_segments([(0, 0, 100, 0), (100, 0, 100, 100), (100, 0, 200, 50)])
    scene.move_wall_point((100, 0), (110, 10))
    assert segs(scene) == {
        seg((0, 0), (110, 10)),
        seg((110, 10), (100, 100)),
        seg((110, 10), (200, 50)),
    }


def test_move_point_onto_wall_splits_it():
    scene = Scene(1000, 1000)
    scene.add_wall_segments([(0, 0, 300, 0), (100, 100, 100, 200)])
    scene.move_wall_point((100, 100), (150, 0))
    assert seg((0, 0), (150, 0)) in segs(scene) and seg((150, 0), (300, 0)) in segs(scene)


def test_delete_door_turns_it_into_wall():
    scene = Scene(1000, 1000)
    scene.set_walls([Wall("w1", 0, 0, 100, 0), Wall("t1", 100, 0, 200, 0, DOOR, True)])
    scene.remove_wall("t1")
    assert scene.walls["t1"].kind == WALL and not scene.walls["t1"].open
    assert len(scene.walls) == 2  # Teilung bleibt
    scene.remove_wall("w1")
    assert list(scene.walls) == ["t1"]


def test_wall_undo_redo_and_limit():
    scene = Scene(1000, 1000)
    scene.add_wall_segments([(0, 0, 100, 0)])
    first = dict(scene.walls)
    scene.add_wall_segments([(0, 50, 100, 50)])
    assert scene.undo_walls() and scene.walls == first
    assert scene.redo_walls() and len(scene.walls) == 2
    assert not scene.redo_walls()
    for i in range(WALL_UNDO_STEPS + 5):
        scene.add_wall_segments([(0, 100 + i * 10, 100, 100 + i * 10)])
    steps = 0
    while scene.undo_walls():
        steps += 1
    assert steps == WALL_UNDO_STEPS


def test_wall_undo_does_not_touch_fog():
    scene = Scene(1000, 1000)
    scene.set_grid(Grid(0, 0, CELL))
    scene.begin_fog_step()
    scene.paint_circles([(100, 100)], 50, reveal=True)
    scene.end_fog_step()
    fog = scene.fog.mask_copy()
    scene.add_wall_segments([(0, 0, 100, 0)])
    scene.undo_walls()
    assert (scene.fog.mask_copy() == fog).all() and scene.can_undo_fog


# --- Index: Einrasten und Treffer ---


def test_index_snap_order_endpoint_wall_free():
    index = WallIndex([Wall("w1", 0, 0, 100, 0), Wall("t1", 0, 50, 100, 50, DOOR)])
    assert index.snap(3, 4, 10) == (0.0, 0.0, SNAP_ENDPOINT)
    assert index.snap(50, 6, 10) == (50.0, 0.0, SNAP_WALL)
    assert index.snap(50, 44, 10) == (50, 44, SNAP_FREE)  # nie auf Türen einrasten
    assert index.snap(50, 30, 10) == (50, 30, SNAP_FREE)
    assert index.snap(3, 4, 10, exclude_point=(0, 0))[2] == SNAP_WALL


def test_index_fast_with_3000_walls():
    walls = [
        Wall(f"w{i}", (i % 60) * 50, (i // 60) * 50, (i % 60) * 50 + 40, (i // 60) * 50)
        for i in range(3000)
    ]
    index = WallIndex(walls)
    start = time.perf_counter()
    for i in range(50):
        index.snap(i * 7.3, i * 3.1, 10)
        index.nearest_wall(i * 7.3, i * 3.1, 6)
    assert (time.perf_counter() - start) / 50 * 1000 < 4  # ms je Mausbewegung


# --- Werkzeug-Logik ohne Mausereignisse ---


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def app(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, CELL))
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()  # 1 Kartenpixel = 1 Bildschirmpixel
    a.dm_window.view.centerOn(200, 150)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def click(tool, x, y, alt=False):
    tool.press(x, y, alt, 1.0)
    tool.release(x, y, alt, 1.0)


def drag(tool, a, b, alt=False):
    tool.press(*a, alt, 1.0)
    tool.move(*b, alt, 1.0, True)
    tool.release(*b, alt, 1.0)


def test_polyline_free_points_and_closing(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    for point in [(13, 17), (113, 21), (97, 133)]:
        click(tool, *point)
    click(tool, 15, 19)  # nahe am Start (Fangradius 10): schließt
    assert segs(app.scene) == {
        seg((13, 17), (113, 21)),
        seg((113, 21), (97, 133)),
        seg((97, 133), (13, 17)),
    }
    assert tool.points == []  # Linienzug beendet


def test_polyline_alt_snaps_to_grid(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 47, 53, alt=True)
    click(tool, 104, 46, alt=True)
    assert segs(app.scene) == {seg((50, 50), (100, 50))}


def test_room_corners_on_grid_without_alt(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    drag(tool, (47, 53), (153, 148))
    assert segs(app.scene) == {
        seg((50, 50), (150, 50)),
        seg((150, 50), (150, 150)),
        seg((150, 150), (50, 150)),
        seg((50, 150), (50, 50)),
    }


def test_room_with_alt_is_free(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    drag(tool, (47, 53), (153, 148), alt=True)
    assert seg((47, 53), (153, 53)) in segs(app.scene)


def test_adjacent_rooms_share_wall_without_overlap(app):
    """Zwei Rechtecke mit gemeinsamer Wand: keine doppelte Wand (Bereinigung)."""
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    drag(tool, (50, 50), (150, 150))
    drag(tool, (150, 50), (250, 150))
    shared = [w for w in app.scene.walls.values() if w.x1 == w.x2 == 150]
    assert len(shared) == 1


def test_small_mouse_jitter_is_a_click_not_a_room(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    tool.press(60, 60, False, 1.0)
    tool.move(62, 61, False, 1.0, True)  # unter 4 Pixeln
    tool.release(62, 61, False, 1.0)
    assert app.scene.walls == {} and tool.points == [(62, 61)]


def test_double_click_finishes_without_extra_point(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 10, 10)
    click(tool, 100, 10)
    tool.double_click(100, 10, False, 1.0)
    tool.release(100, 10, False, 1.0)
    assert tool.points == [] and len(app.scene.walls) == 1


def test_select_drag_endpoint_and_delete(app):
    app.scene.add_wall_segments([(50, 50, 150, 50), (150, 50, 150, 150)])
    tool = WallTool(app.dm_renderer, WALL_SELECT)
    drag(tool, (152, 48), (180, 70))
    assert segs(app.scene) == {seg((50, 50), (180, 70)), seg((180, 70), (150, 150))}
    click(tool, 100, 61)  # Mitte der ersten Wand (schräg), Trefferbreite 6
    assert app.dm_renderer.selected_wall is not None
    assert tool.delete_selected()
    assert len(app.scene.walls) == 1 and app.dm_renderer.selected_wall is None


def test_select_click_on_empty_deselects(app):
    app.scene.add_wall_segments([(50, 50, 150, 50)])
    tool = WallTool(app.dm_renderer, WALL_SELECT)
    click(tool, 100, 52)
    assert app.dm_renderer.selected_wall is not None
    click(tool, 100, 120)
    assert app.dm_renderer.selected_wall is None
    assert not tool.delete_selected()


# --- Fenster: Modus, Kürzel, Rückfragen ---


def press(win, key, modifiers=NO):
    QTest.keyClick(win.view, key, modifiers)
    QApplication.processEvents()


def view_point(win, x, y) -> QPoint:
    return win.view.mapFromScene(x, y)


def test_w_and_shift_w_switch_tools_and_esc_leaves(app):
    win = app.dm_window
    press(win, K.Key_W)
    assert win.mode() == WALL_DRAW and win.action_walls_draw.isChecked()
    assert "Wände zeichnen" in win.statusBar().currentMessage()
    press(win, K.Key_W, SHIFT)
    assert win.mode() == WALL_SELECT and not win.action_walls_draw.isChecked()
    press(win, K.Key_F)  # Pinsel beendet das Wand-Werkzeug
    assert win.view.brushing and win.view.tool is None
    press(win, K.Key_W)
    assert win.mode() == WALL_DRAW and not win.view.brushing
    press(win, K.Key_Escape)
    assert win.mode() == NORMAL and not win.action_walls_draw.isChecked()


def test_real_mouse_clicks_draw_and_esc_ends_line_first(app):
    win = app.dm_window
    press(win, K.Key_W)
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 23, 37))
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 123, 41))
    assert len(app.scene.walls) == 1
    press(win, K.Key_Escape)  # beendet nur den Linienzug
    assert win.mode() == WALL_DRAW and win.view.tool.points == []
    press(win, K.Key_Escape)
    assert win.mode() == NORMAL


def test_real_double_click_finishes_line(app):
    """Echter Qt-Doppelklick (N-D aus der vierten Prüfung): ein Stück, Linienzug zu."""
    win = app.dm_window
    press(win, K.Key_W)
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 23, 37))
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 123, 41))
    QTest.mouseDClick(viewport, LEFT, NO, view_point(win, 123, 41))
    QApplication.processEvents()
    assert len(app.scene.walls) == 1 and win.view.tool.points == []
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 200, 200))
    assert len(app.scene.walls) == 1  # neuer Linienzug beginnt, keine Wand zum alten Ende


def test_enter_finishes_line(app):
    win = app.dm_window
    press(win, K.Key_W)
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 23, 37))
    press(win, K.Key_Return)
    assert win.view.tool.points == [] and win.mode() == WALL_DRAW


def test_tokens_not_draggable_in_wall_tool(app):
    win = app.dm_window
    app.scene.add_token(Token("red", 75, 75, "#d03030", True, CELL))
    press(win, K.Key_W)
    QTest.mousePress(win.view.viewport(), LEFT, NO, view_point(win, 75, 75))
    QTest.mouseMove(win.view.viewport(), view_point(win, 175, 75))
    QTest.mouseRelease(win.view.viewport(), LEFT, NO, view_point(win, 175, 75))
    assert (app.scene.tokens["red"].x, app.scene.tokens["red"].y) == (75, 75)


def test_ctrl_z_routes_by_mode(app):
    """Gegenprobe zur alten Befürchtung H1: Außerhalb des Werkzeugs bleibt Strg+Z Fog."""
    win = app.dm_window
    app.scene.begin_fog_step()
    app.scene.paint_circles([(100, 100)], 50, reveal=True)
    app.scene.end_fog_step()
    press(win, K.Key_W)
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 20, 20))
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 120, 20))
    assert len(app.scene.walls) == 1
    press(win, K.Key_Escape)
    press(win, K.Key_Escape)
    press(win, K.Key_Z, CTRL)  # NORMAL: Fog
    assert app.scene.fog.all_covered and len(app.scene.walls) == 1
    press(win, K.Key_W)
    press(win, K.Key_Z, CTRL)  # Wand-Werkzeug: Wände
    assert app.scene.walls == {} and app.scene.fog.all_covered
    press(win, K.Key_Y, CTRL)
    assert len(app.scene.walls) == 1


def test_delete_key_routes_by_mode(app):
    win = app.dm_window
    app.scene.add_wall_segments([(50, 50, 150, 50)])
    app.scene.add_token(Token("red", 75, 75, "#d03030", True, CELL))
    app.dm_renderer.items["red"].setSelected(True)
    press(win, K.Key_W, SHIFT)
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 100, 51))
    press(win, K.Key_Delete)
    assert app.scene.walls == {} and "red" in app.scene.tokens


def test_format3_question_only_without_format3(app, format3_answer):
    win = app.dm_window
    format3_answer["format3"] = False
    press(win, K.Key_W)
    assert win.mode() == NORMAL and not win.action_walls_draw.isChecked()
    assert format3_answer["asked"] == 1
    press(win, K.Key_W, SHIFT)  # Auswählen ändert nichts am Format: keine Frage
    assert win.mode() == WALL_SELECT and format3_answer["asked"] == 1
    press(win, K.Key_Escape)
    format3_answer["format3"] = True
    press(win, K.Key_W)
    assert win.mode() == WALL_DRAW
    app.scene.add_wall_segments([(0, 0, 50, 0)])
    press(win, K.Key_Escape)
    press(win, K.Key_W)
    assert format3_answer["asked"] == 2  # Szene ist jetzt Format 3: keine Frage mehr


def test_no_walls_without_grid(app):
    win = app.dm_window
    press(win, K.Key_W)
    app.scene.set_grid(None)
    assert win.mode() == NORMAL
    assert not win.action_walls_draw.isEnabled() and not win.action_walls_select.isEnabled()
    press(win, K.Key_W)
    assert win.mode() == NORMAL


def test_recalibration_with_walls_shows_hint(app, monkeypatch):
    win = app.dm_window
    app.scene.add_wall_segments([(50, 50, 150, 50)])
    monkeypatch.setattr(win, "ask_cells_x", lambda: 2)
    win.start_calibration()
    win._on_corner(0, 0)
    win._on_corner(100, 100)
    assert "Wände bleiben" in win.statusBar().currentMessage()


def test_wall_edit_never_reaches_player_scene(app):
    """Kennwort-Test: Vorschau, Fangpunkt und Auswahl nur in der DM-Szene."""
    win = app.dm_window
    app.scene.reveal_all()
    app.scene.release_to_players()
    before = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    press(win, K.Key_W)
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 20, 20))
    QTest.mouseMove(win.view.viewport(), view_point(win, 90, 60))
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 120, 20))
    app.scene.set_walls([*app.scene.walls.values(), Wall(SECRET, 0, 200, 50, 200)])
    after = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    assert after == before
    assert app.dm_renderer.wall_preview.scene() is app.dm_renderer.scene


def test_scene_switch_stops_tool(app, tmp_path):
    win = app.dm_window
    press(win, K.Key_W)
    image = QImage(200, 100, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    other = tmp_path / "neu.png"
    image.save(str(other))
    app.open_map(other)
    assert win.mode() == NORMAL and not win.action_walls_draw.isChecked()


# --- Strg-Sperre im Linienzug (E-070) ---


def click_ctrl(tool, x, y, alt=False):
    tool.press(x, y, alt, 1.0)
    tool.release(x, y, alt, 1.0, ctrl=True)


def test_ctrl_locks_axis_per_segment(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 13, 17)
    click_ctrl(tool, 113, 29)  # mehr waagerecht: y bleibt 17
    click_ctrl(tool, 121, 140)  # mehr senkrecht: x bleibt 113
    assert segs(app.scene) == {seg((13, 17), (113, 17)), seg((113, 17), (113, 140))}


def test_ctrl_lock_beats_snapping(app):
    app.scene.add_wall_segments([(100, 20, 100, 80)])  # Endpunkt (100, 20) nah am Weg
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 13, 17)
    click_ctrl(tool, 103, 22)  # ohne Sperre würde (100, 20) fangen
    assert seg((13, 17), (103, 17)) in segs(app.scene)


def test_ctrl_alt_snaps_free_coordinate_to_grid(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 13, 17)
    click_ctrl(tool, 113, 29, alt=True)  # x auf die Gitterlinie 100
    assert segs(app.scene) == {seg((13, 17), (100, 17))}


def test_ctrl_closes_room_when_start_lies_on_locked_line(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 20, 20)
    click_ctrl(tool, 120, 24)  # (120, 20)
    click_ctrl(tool, 123, 120)  # (120, 120)
    click(tool, 20, 120)  # ohne Strg: Ecke genau unter dem Start
    click_ctrl(tool, 22, 26)  # senkrecht x = 20: Start (20, 20) liegt auf der Linie, fängt
    assert tool.points == []  # Raum geschlossen
    assert seg((20, 120), (20, 20)) in segs(app.scene) and len(app.scene.walls) == 4


def test_ctrl_does_not_bend_to_start_off_the_line(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 20, 20)
    click_ctrl(tool, 120, 24)  # (120, 20)
    click_ctrl(tool, 123, 120)  # (120, 120)
    click_ctrl(tool, 26, 118)  # (26, 120)
    click_ctrl(tool, 22, 26)  # senkrecht x = 26: Start (20, 20) nicht auf der Linie
    # E-071: Die gesperrte Linie trifft die obere Wand bei (26, 20) und fängt dort,
    # die obere Wand wird geteilt (T-Stoß). Keine schräge Verbindung zum Start.
    assert seg((26, 120), (26, 20)) in segs(app.scene)
    assert seg((20, 20), (26, 20)) in segs(app.scene)
    assert seg((26, 20), (120, 20)) in segs(app.scene)
    assert tool.points  # Linienzug läuft weiter, nicht geschlossen


def test_ctrl_without_line_and_first_point_unchanged(app):
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click_ctrl(tool, 13, 17)  # erster Punkt: keine Sperre, frei
    assert tool.points == [(13, 17)]


def test_real_ctrl_click_draws_straight_wall(app):
    win = app.dm_window
    press(win, K.Key_W)
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, view_point(win, 23, 37))
    QTest.mouseMove(viewport, view_point(win, 123, 49))
    QTest.mouseClick(viewport, LEFT, CTRL, view_point(win, 123, 49))
    assert segs(app.scene) == {seg((23, 37), (123, 37))}
    assert "Strg" in win.statusBar().currentMessage()


# --- Lückenschutz im Editor (Einheit 22b, E-071) ---


def test_ctrl_snaps_to_crossing_with_straight_wall(app):
    app.scene.add_wall_segments([(100, 0, 100, 200)])
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 13, 50)
    click_ctrl(tool, 93, 55)  # waagerecht y = 50, Wand x = 100 liegt 7 px weiter
    assert seg((13, 50), (100, 50)) in segs(app.scene)
    assert {seg((100, 0), (100, 50)), seg((100, 50), (100, 200))} <= segs(app.scene)


def test_ctrl_snaps_to_crossing_with_oblique_wall(app):
    app.scene.add_wall_segments([(100, 0, 140, 200)])  # schräg: bei y = 50 ist x = 110
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 13, 50)
    click_ctrl(tool, 104, 52)
    hit = [w for w in app.scene.walls.values() if (w.x1, w.y1) == (13, 50)][0]
    assert hit.y2 == 50 and abs(hit.x2 - 110) < 1e-9  # gesperrte Koordinate exakt
    # Schnittpunkt ist geteilt und verbunden: offen sind nur die drei freien Enden
    assert set(open_ends(app.scene.walls.values())) == {(13, 50), (100, 0), (140, 200)}


def test_ctrl_crossing_ignores_doors(app):
    app.scene.set_walls([Wall("t1", 100, 0, 100, 200, DOOR)])
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    click(tool, 13, 50)
    click_ctrl(tool, 93, 55)
    assert seg((13, 50), (93, 50)) in segs(app.scene)  # Türen werden nicht geteilt


def test_room_corner_snaps_to_existing_endpoint_before_grid(app):
    app.scene.add_wall_segments([(13, 17, 13, 117)])  # Endpunkt (13, 17) neben dem Gitter
    tool = WallTool(app.dm_renderer, WALL_DRAW)
    drag(tool, (16, 20), (153, 148))
    assert seg((13, 17), (150, 17)) in segs(app.scene)  # Ecke am Endpunkt, Gegenecke am Gitter


def test_open_ends_function():
    room = [
        Wall("a", 0, 0, 100, 0),
        Wall("b", 100, 0, 100, 100),
        Wall("c", 100, 100, 0, 100),
        Wall("d", 0, 100, 0, 0),
    ]
    assert open_ends(room) == []
    assert open_ends(room[:3]) == [(0, 0), (0, 100)]
    t_junction = [*room, Wall("e", 50, 0, 50, 60)]  # T-Stoß ohne Teilung, freies Ende unten
    assert open_ends(t_junction) == [(50, 60)]
    gap = [Wall("f", 0, 0, 100, 0), Wall("g", 50, 0.5, 50, 80)]  # Spalt 0,5 px: zu
    assert open_ends(gap) == [(0, 0), (100, 0), (50, 80)]
    with_door = [Wall("w", 0, 0, 100, 0), Wall("t", 100, 0, 150, 0, DOOR)]
    assert open_ends(with_door) == [(0, 0), (150, 0)]


def test_open_ends_fast_with_3000_walls():
    walls = [
        Wall(f"w{i}", (i % 60) * 50, (i // 60) * 50, (i % 60) * 50 + 50, (i // 60) * 50)
        for i in range(3000)
    ]
    start = time.perf_counter()
    ends = open_ends(walls)
    assert time.perf_counter() - start < 0.5
    assert len(ends) == 100  # je Zeile Anfang und Ende


def test_open_ends_shown_only_in_wall_tools(app):
    win = app.dm_window
    app.scene.add_wall_segments([(50, 50, 150, 50)])
    layer = app.dm_renderer.open_end_layer
    assert not layer.isVisible()
    press(win, K.Key_W)
    assert layer.isVisible() and app.dm_renderer.open_end_points == [(50, 50), (150, 50)]
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 150, 50))
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 150, 120))
    assert app.dm_renderer.open_end_points == [(50, 50), (150, 120)]  # folgt dem Zeichnen
    press(win, K.Key_Escape)
    press(win, K.Key_Escape)
    assert not layer.isVisible()
    press(win, K.Key_T)
    assert layer.isVisible()
    press(win, K.Key_Escape)
    assert not layer.isVisible()


def test_open_ends_never_reach_player_scene(app):
    win = app.dm_window
    app.scene.reveal_all()
    app.scene.release_to_players()
    before = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    app.scene.add_wall_segments([(50, 50, 150, 50)])
    press(win, K.Key_W)
    after = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    assert after == before
    assert app.dm_renderer.open_end_layer.scene() is app.dm_renderer.scene


def test_drag_preview_uses_tolerance(app):
    """N2: Vorschau und Verschieben erkennen angeschlossene Wände gleich."""
    app.scene.set_walls([Wall("a", 0, 0, 100, 0), Wall("b", 100 + 1e-9, 0, 100, 100)])
    tool = WallTool(app.dm_renderer, WALL_SELECT)
    tool.press(100, 0, False, 1.0)
    tool.move(130, 30, False, 1.0, True)
    assert len(tool._attached((100, 0))) == 2
    assert len(app.dm_renderer.wall_preview.path().toSubpathPolygons()) == 2


def test_open_ends_are_really_drawn(app):
    """Fehler im Praxischeck 22b: Die Punkte standen in der Liste, Qt zeichnete sie nicht.
    Deshalb hier das echte Bild prüfen."""
    from PySide6.QtGui import QPainter

    app.scene.add_wall_segments([(50, 50, 150, 50)])
    press(app.dm_window, K.Key_W)
    image = QImage(200, 200, QImage.Format.Format_ARGB32)
    image.fill(QColor("white"))
    painter = QPainter(image)
    app.dm_renderer.scene.render(
        painter, source=QRectF(0, 0, 200, 200), target=QRectF(0, 0, 200, 200)
    )
    painter.end()

    def red_near(cx, cy):
        return sum(
            1
            for x in range(cx - 8, cx + 9)
            for y in range(cy - 8, cy + 9)
            if QColor(image.pixel(x, y)).name() == "#ff2020"
        )

    assert red_near(50, 50) > 20 and red_near(150, 50) > 20
    assert red_near(100, 50) == 0  # in der Mitte der Wand kein Punkt


# --- Zahl der Wandstücke (E-074) ---


def test_wall_count_in_status_and_warning_over_limit(app):
    win = app.dm_window
    app.scene.add_wall_segments([(50, 50, 150, 50), (150, 50, 150, 150)])
    press(win, K.Key_W)
    message = win.statusBar().currentMessage()
    assert "Wandstücke: 2." in message and "Achtung" not in message
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 150, 150))
    QTest.mouseClick(win.view.viewport(), LEFT, NO, view_point(win, 50, 150))
    assert "Wandstücke: 3." in win.statusBar().currentMessage()  # folgt dem Zeichnen
    press(win, K.Key_Escape)
    press(win, K.Key_Escape)
    many = [Wall(f"m{i}", 0, i * 0.25, 10, i * 0.25) for i in range(1001)]
    app.scene.set_walls(many)
    press(win, K.Key_W, Qt.KeyboardModifier.ShiftModifier)
    message = win.statusBar().currentMessage()
    assert "Wandstücke: 1001." in message and "mehr als 1000" in message
    press(win, K.Key_Escape)
    assert "Wandstücke" not in win.statusBar().currentMessage()
