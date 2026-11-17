"""Tests für Einheit 15: Spieler-Kamera vom DM-Fenster aus (B2, B1, E-050, E-051)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QMouseEvent, QWheelEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.camera import MIN_FRACTION_WITHOUT_GRID, PlayerCamera, visible_region  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


# --- reine Funktion und Modell (ohne Qt) ---


def test_visible_region_widens_to_view_ratio():
    assert visible_region((0, 0, 400, 300), 800, 300) == (-200.0, 0.0, 800.0, 300.0)
    assert visible_region((0, 0, 400, 300), 400, 600) == (0.0, -150.0, 400.0, 600.0)
    x, y, w, h = visible_region((100, 100, 200, 200), 1600, 900)
    assert (w / h) == pytest.approx(1600 / 900)
    assert (x + w / 2, y + h / 2) == (200, 200)


def test_portrait_map_fully_visible_on_wide_screen():
    """H1 der ersten Prüfung: Hochformat-Karte ganz auf 16:9."""
    cam = PlayerCamera(1000, 2000)
    cam.set_view_size(1600, 900)
    x, y, w, h = cam.visible()
    assert x <= 0 and y <= 0 and x + w >= 1000 and y + h >= 2000


def test_limits_size_and_position():
    cam = PlayerCamera(1000, 800)
    cam.set_cell_size(50)
    cam.zoom(1000)  # ganz hinein: mindestens 1 Feld
    assert min(cam.target[2], cam.target[3]) == pytest.approx(50)
    cam.zoom(0.0001)  # ganz heraus: höchstens die ganze Karte
    assert cam.target == pytest.approx((0, 0, 1000, 800))
    cam.zoom(4)
    cam.move_by(10_000, 10_000)  # Zielbereich bleibt ganz auf der Karte (Wunsch Emil)
    x, y, w, h = cam.target
    assert (x + w, y + h) == pytest.approx((1000, 800))


def test_minimum_without_grid_and_after_calibration():
    cam = PlayerCamera(3200, 2000)
    cam.zoom(1000)
    assert cam.target[2] == pytest.approx(3200 * MIN_FRACTION_WITHOUT_GRID) or cam.target[
        3
    ] == pytest.approx(2000 * MIN_FRACTION_WITHOUT_GRID)
    cam.set_cell_size(300)  # Neukalibrierung mit größerer Mindestgröße
    assert min(cam.target[2], cam.target[3]) >= 300 - 1e-9


def test_notifies_only_on_change_and_unsubscribe():
    cam = PlayerCamera(1000, 800)
    calls = []

    def listener():
        calls.append(1)

    cam.subscribe(listener)
    cam.show_all()  # schon ganze Karte
    cam.set_view_size(800, 600)
    cam.set_view_size(800, 600)
    cam.zoom(2)
    assert calls == [1, 1]
    cam.unsubscribe(listener)
    cam.zoom(2)
    assert calls == [1, 1]


def test_no_view_size_no_region():
    assert PlayerCamera(100, 100).visible() is None


# --- Zusammenspiel im Programm ---


def make_map(tmp_path, name="karte.png", size=(3200, 2000)):
    image = QImage(*size, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / name
    image.save(str(path))
    return path


@pytest.fixture
def app(qapp, tmp_path):
    a = App(make_map(tmp_path), base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, 100))
    a.scene.reveal_all()
    a.dm_window.resize(1200, 800)
    a.dm_window.show()
    a.player_window.resize(1000, 600)
    a.player_window.show()
    qapp.processEvents()
    a.fit_maps()
    qapp.processEvents()
    yield a
    a.player_window.close()
    a.dm_window.hide()


def assert_frame_matches_player(a):
    """Akzeptanz B2: Rahmen höchstens 1 Pixel des Spielerfensters vom Sichtbaren entfernt."""
    shown = a.player_window.visible_scene_rect()
    frame = a.dm_renderer.player_frame.rect()
    assert a.dm_renderer.player_frame.isVisible()
    tolerance = frame.width() / a.player_window.viewport().width() + 1e-6
    for got, want in (
        (frame.left(), shown.left()),
        (frame.top(), shown.top()),
        (frame.right(), shown.right()),
        (frame.bottom(), shown.bottom()),
    ):
        assert got == pytest.approx(want, abs=tolerance)


def test_frame_matches_player_view_after_commands(app):
    assert_frame_matches_player(app)
    app.camera.zoom(3)
    assert_frame_matches_player(app)
    app.camera.move_by(700, -300)
    assert_frame_matches_player(app)
    app.camera.center_on(3100, 1900)  # an den Kartenrand: Qt begrenzt nicht (E-051)
    assert_frame_matches_player(app)


@pytest.mark.parametrize("size", [(1000, 600), (500, 900), (1400, 300), (777, 555)])
def test_frame_matches_after_resize(app, qapp, size):
    app.camera.zoom(2)
    app.player_window.resize(*size)
    qapp.processEvents()
    assert app.camera.view_size == (
        app.player_window.viewport().width(),
        app.player_window.viewport().height(),
    )
    assert_frame_matches_player(app)


def test_fullscreen_and_back_keeps_target(app, qapp):
    app.camera.zoom(2)
    target = app.camera.target
    app.player_window.showFullScreen()
    qapp.processEvents()
    assert_frame_matches_player(app)
    app.player_window.leave_fullscreen()
    qapp.processEvents()
    assert app.camera.target == target
    assert_frame_matches_player(app)


def test_show_all_shows_whole_portrait_map(qapp, tmp_path):
    a = App(make_map(tmp_path, "hoch.png", size=(1000, 2000)), base_dir=tmp_path)
    a.player_window.resize(1600, 900)
    a.player_window.show()
    qapp.processEvents()
    a.camera.show_all()
    shown = a.player_window.visible_scene_rect()
    assert shown.left() <= 0.5 and shown.top() <= 0.5
    assert shown.right() >= 999.5 and shown.bottom() >= 1999.5
    a.player_window.close()


def test_one_command_one_apply(app, monkeypatch):
    """Kein Rückkopplungskreis: eine Kamera-Änderung wendet genau einmal an."""
    calls = []
    original = app.player_window.show_region
    monkeypatch.setattr(
        app.player_window, "show_region", lambda *r: calls.append(r) or original(*r)
    )
    app.camera.zoom(2)
    QApplication.processEvents()
    assert len(calls) == 1


def test_frame_only_in_dm_scene_and_player_inventory_unchanged(app):
    before = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    for action in (lambda: app.camera.zoom(2), lambda: app.camera.move_by(300, 200)):
        action()
    after = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    assert before == after
    assert app.dm_renderer.player_frame.scene() is app.dm_renderer.scene
    assert app.dm_renderer.player_frame.acceptedMouseButtons() == Qt.MouseButton.NoButton


# --- passives Spielerfenster (P5) ---


def test_player_window_ignores_input(app, qapp):
    pw = app.player_window
    before = pw.visible_scene_rect()
    vp = pw.viewport()
    QApplication.sendEvent(
        vp,
        QWheelEvent(
            QPointF(100, 100),
            QPointF(vp.mapToGlobal(QPoint(100, 100))),
            QPoint(0, 0),
            QPoint(0, 240),
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        ),
    )
    QTest.mousePress(vp, Qt.MouseButton.LeftButton, pos=QPoint(100, 100))
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(300, 300),
        QPointF(vp.mapToGlobal(QPoint(300, 300))),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    QApplication.sendEvent(vp, move)
    QTest.mouseRelease(vp, Qt.MouseButton.LeftButton, pos=QPoint(300, 300))
    for key in (Qt.Key.Key_Right, Qt.Key.Key_Down, Qt.Key.Key_PageDown):
        QTest.keyClick(pw, key)
    assert pw.visible_scene_rect() == before


# --- Bedienung im DM-Fenster (M3, P6) ---


def send_mouse(view, kind, x, y, button, buttons, mods=Qt.KeyboardModifier.NoModifier):
    vp = view.viewport()
    p = QPointF(view.mapFromScene(x, y))
    QApplication.sendEvent(vp, QMouseEvent(kind, p, vp.mapToGlobal(p), button, buttons, mods))


def drag_frame(view, start, end, button, mods=Qt.KeyboardModifier.NoModifier):
    send_mouse(view, QEvent.Type.MouseButtonPress, *start, button, button, mods)
    send_mouse(view, QEvent.Type.MouseMove, *end, Qt.MouseButton.NoButton, button, mods)
    send_mouse(view, QEvent.Type.MouseButtonRelease, *end, button, Qt.MouseButton.NoButton, mods)


def center(rect):
    x, y, w, h = rect
    return (x + w / 2, y + h / 2)


def test_middle_drag_moves_frame(app):
    app.camera.zoom(3)
    before = center(app.camera.target)
    drag_frame(app.dm_window.view, (1000, 800), (1300, 900), Qt.MouseButton.MiddleButton)
    after = center(app.camera.target)
    assert after[0] - before[0] == pytest.approx(300, abs=10)
    assert after[1] - before[1] == pytest.approx(100, abs=10)


def test_shift_left_drag_moves_frame_for_touchpad(app):
    app.camera.zoom(3)
    before = center(app.camera.target)
    drag_frame(
        app.dm_window.view,
        (1000, 800),
        (1200, 800),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.ShiftModifier,
    )
    assert center(app.camera.target)[0] - before[0] == pytest.approx(200, abs=10)


def wheel(view, delta, mods):
    vp = view.viewport()
    p = QPointF(vp.rect().center())
    QApplication.sendEvent(
        vp,
        QWheelEvent(
            p,
            QPointF(vp.mapToGlobal(p.toPoint())),
            QPoint(0, 0),
            QPoint(0, delta),
            Qt.MouseButton.NoButton,
            mods,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        ),
    )


def test_shift_wheel_zooms_players_ctrl_wheel_zooms_dm(app):
    view = app.dm_window.view
    width = app.camera.target[2]
    dm_zoom = view.zoom()
    wheel(view, 120, Qt.KeyboardModifier.ShiftModifier)
    assert app.camera.target[2] < width  # Spieler hineingezoomt
    assert view.zoom() == pytest.approx(dm_zoom)  # DM unverändert
    width = app.camera.target[2]
    wheel(view, 120, Qt.KeyboardModifier.ControlModifier)  # Touchpad-Zoom
    assert app.camera.target[2] == pytest.approx(width)
    assert view.zoom() > dm_zoom


def test_camera_controls_locked_while_brushing(app):
    app.dm_window.start_brush()
    target = app.camera.target
    wheel(app.dm_window.view, 120, Qt.KeyboardModifier.ShiftModifier)
    drag_frame(app.dm_window.view, (1000, 800), (1300, 900), Qt.MouseButton.MiddleButton)
    assert app.camera.target == target
    app.dm_window.stop_brush()


def test_buttons_here_and_all(app):
    view = app.dm_window.view
    view.resetTransform()
    view.scale(0.5, 0.5)
    view.centerOn(2500, 1500)
    app.camera.zoom(4)
    app.dm_window.action_player_here.trigger()
    cx, cy = center(app.camera.target)
    dm_center = view.mapToScene(view.viewport().rect().center())
    assert (cx, cy) == pytest.approx((dm_center.x(), dm_center.y()), abs=3)
    assert "Spieler-Ausschnitt" in app.dm_window.statusBar().currentMessage()
    app.dm_window.action_player_all.trigger()
    assert app.camera.target == pytest.approx((0, 0, 3200, 2000))


def test_fullscreen_button_disabled_without_second_screen(app, qapp):
    if len(qapp.screens()) > 1:
        pytest.skip("Mehrere Bildschirme vorhanden")
    assert not app.dm_window.action_player_fullscreen.isEnabled()
    assert app.toggle_player_fullscreen() is False


# --- Kartenwechsel (P7) ---


def test_map_switch_resets_camera_and_moves_frame(app, tmp_path, qapp):
    old_scene = app.scene
    old_renderer = app.dm_renderer
    app.camera.zoom(3)
    app.open_map(make_map(tmp_path, "neu.png", size=(2000, 1000)))
    qapp.processEvents()
    assert app.camera.target == pytest.approx((0, 0, 2000, 1000))
    frames = [i for i in app.dm_renderer.scene.items() if i is app.dm_renderer.player_frame]
    assert len(frames) == 1
    assert_frame_matches_player(app)
    target = app.camera.target
    old_scene.set_grid(Grid(0, 0, 900))  # alte Szene wirkt nicht mehr auf die Kamera
    assert app.camera.target == target and app.camera.cell_size is None
    assert old_renderer.player_frame.scene() is old_renderer.scene


def test_grid_change_reclamps_camera(app):
    app.camera.zoom(1000)
    app.scene.set_grid(Grid(0, 0, 400))
    assert min(app.camera.target[2], app.camera.target[3]) >= 400 - 1e-9


# --- Rahmen nie über den Kartenrand beim Hineinzoomen (Wunsch Emil, Praxischeck 15) ---


@pytest.mark.parametrize("view", [(1600, 900), (900, 1600), (1000, 1000)])
@pytest.mark.parametrize("corner", [(0, 0), (3200, 0), (0, 2000), (3200, 2000)])
def test_zoomed_region_stays_inside_map(view, corner):
    cam = PlayerCamera(3200, 2000)
    cam.set_cell_size(100)
    cam.set_view_size(*view)
    cam.zoom(4)
    cam.center_on(*corner)
    x, y, w, h = cam.visible()
    assert x >= -1e-9 and y >= -1e-9
    assert x + w <= 3200 + 1e-9 and y + h <= 2000 + 1e-9


def test_region_larger_than_map_is_centered():
    cam = PlayerCamera(1000, 2000)  # Hochformat auf Breitbild: breiter als die Karte
    cam.set_view_size(1600, 900)
    x, y, w, h = cam.visible()
    assert w > 1000
    assert x == pytest.approx((1000 - w) / 2)
    assert (y, h) == pytest.approx((0, 2000))


def test_frame_inside_map_in_program(app, qapp):
    app.camera.zoom(3)
    app.camera.center_on(3200, 2000)
    frame = app.dm_renderer.player_frame.rect()
    assert frame.right() <= 3200 + 1e-6 and frame.bottom() <= 2000 + 1e-6
    assert_frame_matches_player(app)


# --- Standard-Zoom und Obergrenze pro Achse (Einheit 17, E-055, E-056) ---


def default_cam(size=(3200, 2000), cell=100, view=(1600, 900)):
    cam = PlayerCamera(*size)
    cam.set_cell_size(cell)
    if view is not None:
        cam.set_view_size(*view)
    return cam


def test_default_shows_n_cells_centered():
    cam = default_cam()
    cam.show_default(10)
    x, y, w, h = cam.visible()
    assert w == pytest.approx(1000)
    assert (x + w / 2, y + h / 2) == pytest.approx((1600, 1000))


def test_default_without_grid_or_n_is_whole_map():
    cam = default_cam(cell=None)
    cam.show_default(10)
    assert cam.target == pytest.approx((0, 0, 3200, 2000))
    cam = default_cam()
    cam.zoom(3)
    cam.show_default(None)
    assert cam.target == pytest.approx((0, 0, 3200, 2000))


def test_zoom_in_after_default_down_to_minimum():
    """P1: Nach dem Standard-Zoom lässt sich wieder hineinzoomen."""
    cam = default_cam()
    cam.show_default(10)
    width = cam.visible()[2]
    cam.zoom(1.15)
    assert cam.visible()[2] < width
    cam.zoom(1000)
    assert min(cam.target[2], cam.target[3]) == pytest.approx(100)


@pytest.mark.parametrize(
    ("size", "view"),
    [((1000, 2000), (1600, 900)), ((3200, 2000), (900, 1600)), ((3200, 2000), (1600, 900))],
)
def test_zoom_out_after_default_reaches_whole_map(size, view):
    """P1: Herauszoomen zeigt am Ende die ganze Karte, auch Hochformat im Breitbild."""
    cam = default_cam(size=size, view=view)
    cam.show_default(5)
    for _ in range(60):
        cam.zoom(1 / 1.15)
    x, y, w, h = cam.visible()
    assert x <= 1e-6 and y <= 1e-6
    assert x + w >= size[0] - 1e-6 and y + h >= size[1] - 1e-6
    assert cam.target == pytest.approx((0, 0, *size))


def test_target_never_larger_than_map_per_axis():
    cam = default_cam(size=(1000, 2000))
    cam.zoom(0.0001)
    assert cam.target[2] <= 1000 + 1e-9 and cam.target[3] <= 2000 + 1e-9


@pytest.mark.parametrize("new_view", [(500, 900), (1600, 900), (900, 1600), (1920, 1080)])
def test_zoomed_out_then_resize_never_smaller_than_whole_map(new_view):
    """Q1: Nach Fensterwechsel höchstens die ganze Karte sichtbar."""
    cam = default_cam(size=(1000, 2000), view=(1000, 600))
    cam.zoom(0.0001)
    cam.set_view_size(*new_view)
    full = visible_region((0, 0, 1000, 2000), *new_view)
    assert cam.visible()[2] <= full[2] + 1e-6 and cam.visible()[3] <= full[3] + 1e-6


def test_default_n_wider_than_map_in_portrait_window():
    cam = default_cam(view=(900, 1600))
    cam.show_default(40)  # 40 Felder, die Karte hat nur 32
    x, y, w, h = cam.visible()
    assert w == pytest.approx(3200)


def test_default_pending_until_first_view_size():
    """Q2, Variante a: ohne gemeldete Größe einmal nachrechnen."""
    cam = default_cam(view=None)
    calls = []
    cam.subscribe(lambda: calls.append(1))
    cam.show_default(10)
    cam.set_view_size(1600, 900)
    assert cam.visible()[2] == pytest.approx(1000)
    assert len(calls) == 2  # Standard-Zoom, dann Größe und Nachrechnung zusammen
    target = cam.target
    cam.set_view_size(1920, 1080)  # spätere Wechsel behalten den Zielbereich (B1)
    assert cam.target == target


def test_default_pending_ends_with_operation():
    cam = default_cam(view=None)
    cam.show_default(10)
    cam.zoom(1.15)
    target = cam.target
    cam.set_view_size(1600, 900)
    assert cam.target == target


def test_resize_after_default_keeps_target():
    cam = default_cam()
    cam.show_default(10)
    target = cam.target
    cam.set_view_size(1920, 1080)
    assert cam.target == target


def test_no_notify_for_zoom_at_upper_bound():
    cam = default_cam()
    cam.zoom(0.0001)
    calls = []
    cam.subscribe(lambda: calls.append(1))
    cam.zoom(1 / 1.15)
    cam.zoom(0.5)
    assert calls == []


def test_recalibration_after_default_keeps_minimum():
    cam = default_cam()
    cam.show_default(5)
    cam.zoom(1000)
    cam.set_cell_size(300)
    assert min(cam.target[2], cam.target[3]) >= 300 - 1e-9
