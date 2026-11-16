"""Tests für Einheit 11: Rückgängig für Fog (F7), Strg-Achsensperre (Nachtrag F1),
durchsichtige Ränder bei Token-Bildern."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import FOG_UNDO_STEPS, Scene  # noqa: E402
from dnd_tool.ui_common.images import trim_transparent  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def scene() -> Scene:
    s = Scene(400, 300)
    s.release_to_players()
    s.set_grid(Grid(0, 0, 50))
    return s


# --- Verlauf im Modell ---


def test_stroke_is_one_step():
    s = scene()
    s.begin_fog_step()
    s.paint_circles([(100, 100)], 20, reveal=True)
    s.paint_circles([(140, 100)], 20, reveal=True)
    s.paint_circles([(180, 100)], 20, reveal=True)
    s.end_fog_step()
    assert not s.fog.is_covered(180, 100)
    assert s.undo_fog()
    assert s.fog.all_covered  # ganzer Strich zurück
    assert not s.undo_fog()


def test_stroke_without_change_leaves_no_step():
    s = scene()
    s.begin_fog_step()
    s.paint_circles([(100, 100)], 20, reveal=False)  # schon zugedeckt
    s.end_fog_step()
    assert not s.can_undo_fog


def test_undo_redo_reveal_all_and_cover_all():
    s = scene()
    s.reveal_all()
    s.cover_all()
    assert s.undo_fog() and s.fog.all_revealed
    assert s.undo_fog() and s.fog.all_covered
    assert s.redo_fog() and s.fog.all_revealed
    assert s.redo_fog() and s.fog.all_covered
    assert not s.redo_fog()


def test_new_step_clears_redo():
    s = scene()
    s.reveal_all()
    s.undo_fog()
    s.begin_fog_step()
    s.paint_circles([(100, 100)], 20, reveal=True)
    s.end_fog_step()
    assert not s.can_redo_fog


def test_history_keeps_twenty_steps():
    s = scene()
    for i in range(FOG_UNDO_STEPS + 5):
        s.begin_fog_step()
        s.paint_circles([(10 + 15 * i, 150)], 5, reveal=True)
        s.end_fog_step()
    undone = 0
    while s.undo_fog():
        undone += 1
    assert undone == FOG_UNDO_STEPS == 20
    assert not s.fog.is_covered(10, 150)  # die ältesten 5 Schritte bleiben


def test_undo_does_not_touch_tokens_or_grid():
    s = scene()
    t = s.create_token(125, 125, "#d03030")
    s.reveal_all()
    s.move_token(t.id, 225, 125)
    s.undo_fog()
    assert (s.tokens[t.id].x, s.tokens[t.id].y) == (225, 125)
    assert s.grid == Grid(0, 0, 50)


def test_players_see_undone_state():
    s = scene()
    t = s.create_token(125, 125, "#d03030")
    s.set_visibility(t.id, True)
    s.reveal_all()
    assert [x.id for x in project(s).tokens] == [t.id]
    s.cover_all()
    s.undo_fog()
    assert [x.id for x in project(s).tokens] == [t.id]
    s.undo_fog()
    snap = project(s)
    assert snap.tokens == () and snap.fog.all_covered


def test_undo_marks_unsaved():
    s = scene()
    s.reveal_all()
    s.mark_saved()
    s.undo_fog()
    assert s.has_unsaved_changes


def test_loaded_scene_starts_with_empty_history(tmp_path):
    from dnd_tool.storage.scene_file import load_scene, save_scene

    s = scene()
    s.reveal_all()
    file = tmp_path / "scene.json"
    save_scene(s, tmp_path / "karte.png", file, tmp_path)
    loaded = load_scene(file, tmp_path).scene
    assert not loaded.can_undo_fog
    assert not loaded.undo_fog()
    assert loaded.fog.all_revealed


# --- Bedienung im DM-Fenster ---


@pytest.fixture
def win_app(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, 50))
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    qapp.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(200, 150)
    qapp.processEvents()
    yield a
    a.player_window.close()
    a.dm_window.hide()


def stroke(win, points, ctrl=False):
    win._on_brush_stroke(*points[0], False, True, ctrl)
    for x, y in points[1:]:
        win._on_brush_stroke(x, y, False, False, ctrl)
    win._on_brush_stroke_end()


def test_ctrl_z_and_ctrl_y_in_window(win_app, qapp):
    win = win_app.dm_window
    win.start_brush()
    stroke(win, [(100, 100), (200, 100)])
    assert not win_app.scene.fog.is_covered(150, 100)
    win.activateWindow()
    win.action_undo_fog.trigger()
    assert win_app.scene.fog.all_covered
    assert win_app.player_renderer.covered
    assert "zurückgenommen" in win.statusBar().currentMessage()
    win.action_redo_fog.trigger()
    assert not win_app.scene.fog.is_covered(150, 100)
    # Kürzel kommen seit Einheit 16 aus der zentralen Liste (B2, E-052)
    assert win.shortcut_actions["undo_fog"].shortcut().toString() == "Ctrl+Z"
    assert win.shortcut_actions["redo_fog"].shortcut().toString() == "Ctrl+Y"


def test_undo_after_toolbar_reveal(win_app):
    win = win_app.dm_window
    win.action_reveal.trigger()
    win.action_undo_fog.trigger()
    assert win_app.scene.fog.all_covered


def test_map_switch_clears_history(win_app, tmp_path):
    win_app.dm_window.action_reveal.trigger()
    image = QImage(300, 200, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "neu.png"
    image.save(str(path))
    win_app.open_map(path)
    assert not win_app.scene.can_undo_fog


# --- Strg-Achsensperre (Nachtrag F1) ---


def test_ctrl_locks_horizontal(win_app):
    win = win_app.dm_window
    win.start_brush()
    stroke(win, [(100, 150), (130, 154), (200, 170), (300, 190)], ctrl=True)
    fog = win_app.scene.fog
    assert not fog.is_covered(300, 150)  # waagerecht bei y=150
    assert fog.is_covered(300, 190)  # die Maus war tiefer, gemalt wurde nicht dort
    assert fog.is_covered(200, 195)


def test_ctrl_locks_vertical(win_app):
    win = win_app.dm_window
    win.start_brush()
    stroke(win, [(200, 50), (204, 80), (215, 160), (230, 250)], ctrl=True)
    fog = win_app.scene.fog
    assert not fog.is_covered(200, 250)
    assert fog.is_covered(250, 250)


def test_direction_open_until_ten_screen_pixels(win_app):
    win = win_app.dm_window
    win.start_brush()
    win._on_brush_stroke(100, 150, False, True, True)
    win._on_brush_stroke(104, 157, False, False, True)  # unter 10 px: Richtung offen
    assert win._axis is None
    win._on_brush_stroke(150, 160, False, False, True)
    assert win._axis == "x"
    win._on_brush_stroke_end()


def test_without_ctrl_free_stroke(win_app):
    win = win_app.dm_window
    win.start_brush()
    stroke(win, [(100, 100), (300, 250)])
    assert not win_app.scene.fog.is_covered(300, 250)


def test_ctrl_released_mid_stroke_frees_movement(win_app):
    win = win_app.dm_window
    win.start_brush()
    win._on_brush_stroke(100, 150, False, True, True)
    win._on_brush_stroke(200, 155, False, False, True)  # gesperrt waagerecht
    win._on_brush_stroke(300, 250, False, False, False)  # Strg los: frei
    win._on_brush_stroke_end()
    assert not win_app.scene.fog.is_covered(300, 250)


def test_real_mouse_with_ctrl(win_app, qapp):
    from PySide6.QtCore import QEvent, QPointF
    from PySide6.QtGui import QMouseEvent

    win = win_app.dm_window
    win.start_brush()
    view = win.view
    vp = view.viewport()
    ctrl = Qt.KeyboardModifier.ControlModifier

    def send(kind, x, y, buttons):
        p = QPointF(view.mapFromScene(x, y))
        button = (
            Qt.MouseButton.NoButton if kind == QEvent.Type.MouseMove else Qt.MouseButton.LeftButton
        )
        QApplication.sendEvent(vp, QMouseEvent(kind, p, vp.mapToGlobal(p), button, buttons, ctrl))

    held = Qt.MouseButton.LeftButton
    send(QEvent.Type.MouseButtonPress, 100, 150, held)
    for x, y in [(130, 155), (200, 175), (300, 195)]:
        send(QEvent.Type.MouseMove, x, y, held)
    send(QEvent.Type.MouseButtonRelease, 300, 195, Qt.MouseButton.NoButton)
    assert not win_app.scene.fog.is_covered(300, 150)
    assert win_app.scene.fog.is_covered(300, 195)
    win.action_undo_fog.trigger()
    assert win_app.scene.fog.all_covered  # ganzer Strich ein Schritt
    QTest.keyClick(view, Qt.Key.Key_Escape)


# --- Durchsichtige Ränder (Wunsch Emil, 2026-11-16) ---


def test_trim_transparent_margins(qapp):
    image = QImage(200, 200, QImage.Format.Format_ARGB32)
    image.fill(QColor(0, 0, 0, 0))
    for x in range(60, 140):
        for y in range(50, 170):
            image.setPixelColor(x, y, QColor("green"))
    trimmed = trim_transparent(image)
    assert (trimmed.width(), trimmed.height()) == (80, 120)


def test_trim_keeps_opaque_and_empty_images(qapp):
    opaque = QImage(50, 40, QImage.Format.Format_RGB32)
    opaque.fill(QColor("green"))
    assert trim_transparent(opaque).size() == opaque.size()
    empty = QImage(50, 40, QImage.Format.Format_ARGB32)
    empty.fill(QColor(0, 0, 0, 0))
    assert trim_transparent(empty).size() == empty.size()


def test_trimmed_motif_is_larger_in_token(qapp):
    from PySide6.QtCore import QBuffer, QIODevice

    from dnd_tool.ui_common.images import TokenImageCache

    image = QImage(200, 200, QImage.Format.Format_ARGB32)
    image.fill(QColor(0, 0, 0, 0))
    for x in range(70, 130):
        for y in range(70, 130):
            image.setPixelColor(x, y, QColor("green"))
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    pixmap = TokenImageCache().pixmap("a", bytes(buffer.data()), 100, "#d03030").toImage()
    green = sum(
        1
        for x in range(100)
        for y in range(100)
        if QColor.fromRgba(pixmap.pixel(x, y)).name() == "#008000"
    )
    # ungeschnitten wäre das Motiv nur gut 21 px breit (60/200 von 70,7 px), jetzt 70 px
    assert green > 60 * 60
    assert np.isclose(green, 70 * 70, rtol=0.1)
