"""Tests für Türen (Einheit 22, W2, W3, E-064)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, WALL, Wall, door_span  # noqa: E402
from dnd_tool.storage.scene_file import load_scene, save_scene  # noqa: E402
from dnd_tool.ui_dm.shortcuts import DOOR_PLACE, NORMAL  # noqa: E402
from dnd_tool.ui_dm.wall_tool import DOOR_REJECTED, WallTool  # noqa: E402

K = Qt.Key
LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier
CTRL = Qt.KeyboardModifier.ControlModifier
CELL = 50
SECRET = "GEHEIM"


def doors(scene):
    return sorted(
        (min((w.x1, w.y1), (w.x2, w.y2)), max((w.x1, w.y1), (w.x2, w.y2)), w.open)
        for w in scene.walls.values()
        if w.kind == DOOR
    )


def wall_spans(scene):
    return sorted(
        (min((w.x1, w.y1), (w.x2, w.y2)), max((w.x1, w.y1), (w.x2, w.y2)))
        for w in scene.walls.values()
        if w.kind == WALL
    )


# --- Kern ---


def test_add_door_splits_wall_without_gap():
    scene = Scene(1000, 1000)
    scene.add_wall_segments([(0, 0, 300, 0)])
    assert scene.add_door(100, 0, 150, 0)
    assert doors(scene) == [((100, 0), (150, 0), False)]
    assert wall_spans(scene) == [((0, 0), (100, 0)), ((150, 0), (300, 0))]


def test_door_on_door_rejected_without_change():
    scene = Scene(1000, 1000)
    scene.add_wall_segments([(0, 0, 300, 0)])
    scene.add_door(100, 0, 150, 0)
    before, version = dict(scene.walls), scene.walls_version
    undo = len(scene._wall_undo)
    assert not scene.add_door(120, 0, 200, 0)
    assert scene.walls == before and scene.walls_version == version
    assert len(scene._wall_undo) == undo


def test_toggle_door_counts_as_change_but_no_undo_step():
    scene = Scene(1000, 1000)
    scene.add_wall_segments([(0, 0, 300, 0)])
    scene.add_door(100, 0, 150, 0)
    scene.mark_saved()
    door_id = next(w.id for w in scene.walls.values() if w.is_door)
    undo = len(scene._wall_undo)
    assert scene.toggle_door(door_id) is True and scene.walls[door_id].open
    assert scene.has_unsaved_changes and len(scene._wall_undo) == undo
    assert scene.toggle_door(door_id) is False
    with pytest.raises(ValueError):
        scene.toggle_door(next(w.id for w in scene.walls.values() if not w.is_door))


def test_door_span_clips_to_wall():
    wall = Wall("w", 0, 0, 100, 0)
    assert door_span(wall, 0.5, 50) == (0.25, 0.75)
    assert door_span(wall, 0.0, 50) == (0.0, 0.5)  # am Anfang begrenzt
    assert door_span(wall, 1.0, 50) == (0.5, 1.0)
    assert door_span(Wall("k", 0, 0, 30, 0), 0.5, 50) == (0.0, 1.0)  # kurze Wand: ganz


def test_door_state_survives_save_and_load(tmp_path):
    (tmp_path / "karte.png").write_bytes(b"x")
    scene = Scene(1000, 800)
    scene.add_wall_segments([(0, 0, 300, 0)])
    scene.add_door(100, 0, 150, 0)
    door_id = next(w.id for w in scene.walls.values() if w.is_door)
    scene.toggle_door(door_id)
    file = tmp_path / "szene" / "scene.json"
    save_scene(scene, tmp_path / "karte.png", file, tmp_path)
    loaded = load_scene(file, tmp_path).scene
    assert loaded.walls == scene.walls and loaded.walls[door_id].open


# --- Werkzeug ---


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


def test_click_sets_one_cell_door_on_grid(app):
    app.scene.add_wall_segments([(0, 100, 300, 100)])
    tool = WallTool(app.dm_renderer, DOOR_PLACE)
    click(tool, 123, 103)
    assert doors(app.scene) == [((100, 100), (150, 100), False)]
    assert wall_spans(app.scene) == [((0, 100), (100, 100)), ((150, 100), (300, 100))]


def test_click_on_organic_wall_sets_free_door(app):
    app.scene.add_wall_segments([(13, 17, 213, 117)])
    tool = WallTool(app.dm_renderer, DOOR_PLACE)
    click(tool, 113, 67)  # Mitte der schrägen Wand
    ((ax, ay), (bx, by), _), *_ = doors(app.scene)
    assert abs(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 - CELL) < 1e-9
    assert abs((ax + bx) / 2 - 113) < 1e-9  # mittig am Klickpunkt
    # Endpunkte der Tür sind Endpunkte der Wandstücke: keine Lücke
    ends = {(w.x1, w.y1) for w in app.scene.walls.values() if not w.is_door}
    ends |= {(w.x2, w.y2) for w in app.scene.walls.values() if not w.is_door}
    assert {(ax, ay), (bx, by)} <= ends


def test_drag_sets_door_with_grid_and_alt_free(app):
    app.scene.add_wall_segments([(0, 100, 300, 100)])
    tool = WallTool(app.dm_renderer, DOOR_PLACE)
    drag(tool, (47, 100), (153, 101))
    assert doors(app.scene) == [((50, 100), (150, 100), False)]
    drag(tool, (203, 100), (247, 100), alt=True)
    assert ((203, 100), (247, 100), False) in doors(app.scene)


def test_door_at_wall_end_is_clipped(app):
    app.scene.add_wall_segments([(0, 100, 300, 100)])
    tool = WallTool(app.dm_renderer, DOOR_PLACE)
    click(tool, 290, 100)
    assert doors(app.scene) == [((250, 100), (300, 100), False)]


def test_drag_stays_on_its_wall_piece(app):
    """Ziehen über eine bestehende Tür hinweg: Die neue Tür bleibt auf dem Wandstück,
    auf dem das Ziehen beginnt. Tür auf Tür entsteht so gar nicht erst."""
    app.scene.add_wall_segments([(0, 100, 300, 100)])
    tool = WallTool(app.dm_renderer, DOOR_PLACE)
    drag(tool, (50, 100), (150, 100))
    drag(tool, (20, 100), (120, 100), alt=True)
    assert doors(app.scene) == [
        ((20, 100), (50, 100), False),
        ((50, 100), (150, 100), False),
    ]


def test_rejected_door_shows_message(app, monkeypatch):
    app.scene.add_wall_segments([(0, 100, 300, 100)])
    monkeypatch.setattr(app.scene, "add_door", lambda *a: False)  # Kern lehnt ab
    tool = WallTool(app.dm_renderer, DOOR_PLACE)
    click(tool, 125, 100)
    assert tool.message == DOOR_REJECTED


def test_click_beside_walls_does_nothing(app):
    app.scene.add_wall_segments([(0, 100, 300, 100)])
    tool = WallTool(app.dm_renderer, DOOR_PLACE)
    click(tool, 150, 200)
    assert doors(app.scene) == [] and tool.message is None


# --- Fenster: Kürzel, Klick im Spiel, Menü ---


def press(win, key, modifiers=NO):
    QTest.keyClick(win.view, key, modifiers)
    QApplication.processEvents()


def vp(win, x, y) -> QPoint:
    return win.view.mapFromScene(x, y)


@pytest.fixture
def door_app(app):
    app.scene.add_wall_segments([(0, 100, 300, 100)])
    app.scene.add_door(100, 100, 150, 100)
    app.door_id = next(w.id for w in app.scene.walls.values() if w.is_door)
    return app


def test_t_starts_door_tool_and_ctrl_z_undoes_door(door_app):
    win = door_app.dm_window
    press(win, K.Key_T)
    assert win.mode() == DOOR_PLACE and win.action_doors.isChecked()
    QTest.mouseClick(win.view.viewport(), LEFT, NO, vp(win, 223, 100))
    assert len(doors(door_app.scene)) == 2
    press(win, K.Key_Z, CTRL)
    assert len(doors(door_app.scene)) == 1
    press(win, K.Key_Escape)
    assert win.mode() == NORMAL


def wait_for_door():
    """Seit 25b öffnet eine Tür erst nach der Doppelklick-Zeit des Systems."""
    QTest.qWait(QApplication.doubleClickInterval() + 100)


def test_click_toggles_door_in_normal_mode(door_app):
    win = door_app.dm_window
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, vp(win, 125, 103))  # 3 px daneben
    assert not door_app.scene.walls[door_app.door_id].open  # wartet noch (25b)
    assert "öffnet" in win.statusBar().currentMessage()
    wait_for_door()
    assert door_app.scene.walls[door_app.door_id].open
    assert "geöffnet" in win.statusBar().currentMessage()
    QTest.mouseClick(viewport, LEFT, NO, vp(win, 125, 100))  # zweiter Klick schließt sofort
    assert not door_app.scene.walls[door_app.door_id].open


def test_click_too_far_or_on_wall_does_nothing(door_app):
    win = door_app.dm_window
    QTest.mouseClick(win.view.viewport(), LEFT, NO, vp(win, 125, 110))  # 10 px daneben
    QTest.mouseClick(win.view.viewport(), LEFT, NO, vp(win, 200, 100))  # Wand, keine Tür
    assert not door_app.scene.walls[door_app.door_id].open


def test_drag_over_door_pans_without_toggle(door_app):
    win = door_app.dm_window
    viewport = win.view.viewport()
    QTest.mousePress(viewport, LEFT, NO, vp(win, 125, 100))
    QTest.mouseMove(viewport, vp(win, 135, 100))
    QTest.mouseRelease(viewport, LEFT, NO, vp(win, 135, 100))
    assert not door_app.scene.walls[door_app.door_id].open


def test_small_jitter_still_counts_as_click(door_app):
    win = door_app.dm_window
    viewport = win.view.viewport()
    QTest.mousePress(viewport, LEFT, NO, vp(win, 125, 100))
    QTest.mouseRelease(viewport, LEFT, NO, vp(win, 127, 101))  # 3 px Mausweg
    wait_for_door()
    assert door_app.scene.walls[door_app.door_id].open


def test_token_on_door_has_priority_and_menu_toggles(door_app):
    win = door_app.dm_window
    door_app.scene.add_token(Token("red", 125, 100, "#d03030", True, CELL))
    QTest.mouseClick(win.view.viewport(), LEFT, NO, vp(win, 125, 100))
    assert not door_app.scene.walls[door_app.door_id].open  # Token gewählt, Tür bleibt zu
    menu = win.context_menu(125, 100, "red")
    first = menu.actions()[0]
    assert first.text() == "Tür öffnen"
    first.trigger()
    wait_for_door()
    assert door_app.scene.walls[door_app.door_id].open
    assert win.context_menu(125, 100, "red").actions()[0].text() == "Tür schließen"
    assert "Tür" not in win.context_menu(250, 250, None).actions()[0].text()


def test_no_door_click_in_tools(door_app):
    win = door_app.dm_window
    press(win, K.Key_W, Qt.KeyboardModifier.ShiftModifier)
    QTest.mouseClick(win.view.viewport(), LEFT, NO, vp(win, 125, 100))
    assert not door_app.scene.walls[door_app.door_id].open


def test_doors_never_reach_player_scene(door_app):
    """Kennwort-Test: Türen und ihr Zustand nur in der DM-Szene."""
    win = door_app.dm_window
    door_app.scene.reveal_all()
    door_app.scene.release_to_players()
    before = sorted(type(i).__name__ for i in door_app.player_renderer.scene.items())
    QTest.mouseClick(win.view.viewport(), LEFT, NO, vp(win, 125, 100))
    door_app.scene.set_walls(
        [*door_app.scene.walls.values(), Wall(SECRET, 0, 0, 50, 0, DOOR, True)]
    )
    after = sorted(type(i).__name__ for i in door_app.player_renderer.scene.items())
    assert after == before
    assert door_app.dm_renderer.wall_segments("doors_open")
