"""Tests für ui_dm, storage.maps und den Startpunkt (Einheit 1c), offscreen."""

import ast
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QGraphicsPixmapItem  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.storage.maps import find_first_map  # noqa: E402
from dnd_tool.ui_dm.renderer import DM_FOG_ALPHA, HIDDEN_OPACITY, DmRenderer  # noqa: E402

SECRET = "GEHEIM"
SRC = Path(__file__).resolve().parents[1] / "src" / "dnd_tool"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def map_path(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    assert image.save(str(path))
    return path


def demo_tokens(map_width: int, map_height: int) -> list[Token]:
    """Test-Tokens (früher Startgerüst): rot für Spieler sichtbar, blau nur für den DM."""
    diameter = max(map_width, map_height) / 32
    y = map_height * 0.3
    return [
        Token("red", map_width * 0.2, y, "#d03030", True, diameter),
        Token("blue", map_width * 0.3, y, "#3050d0", False, diameter),
    ]


def add_demo_tokens(app) -> None:
    for token in demo_tokens(app.scene.map_width, app.scene.map_height):
        app.scene.add_token(token)


@pytest.fixture
def app(map_path):
    a = App(map_path)
    add_demo_tokens(a)
    yield a
    a.player_window.close()
    a.dm_window.hide()


# --- DM-Renderer ---


def test_dm_scene_shows_all_tokens_and_map(qapp):
    pm = QPixmap(400, 300)
    model = Scene(400, 300)
    for t in demo_tokens(400, 300):
        model.add_token(t)
    r = DmRenderer(model, pm)
    assert set(r.items) == {"red", "blue"}
    assert r.items["blue"].opacity() == HIDDEN_OPACITY
    assert r.items["red"].opacity() == 1.0
    maps = [i for i in r.scene.items() if isinstance(i, QGraphicsPixmapItem)]
    assert len(maps) == 1 and maps[0].isVisible()


def test_dm_fog_is_translucent_and_follows_model(qapp):
    model = Scene(400, 300)
    r = DmRenderer(model, QPixmap(400, 300))
    assert r.fog_shown
    assert DM_FOG_ALPHA < 255
    model.reveal_all()
    assert not r.fog_shown
    model.cover_all()
    assert r.fog_shown


def test_dm_renderer_follows_model_changes(qapp):
    model = Scene(400, 300)
    r = DmRenderer(model, QPixmap(400, 300))
    model.add_token(Token("x", 10, 10, "#00ff00"))
    assert "x" in r.items
    model.move_token("x", 40, 50)
    pos = r.items["x"].pos()
    assert (pos.x(), pos.y()) == (40, 50)


# --- Zusammenspiel über den Startpunkt ---


def test_app_starts_covered_for_players(app):
    assert app.player_renderer.covered
    assert app.player_renderer.items == {}
    assert app.dm_renderer.fog_shown


def test_drag_moves_model_and_player_token(app):
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["red"].setPos(123, 77)
    assert (app.scene.tokens["red"].x, app.scene.tokens["red"].y) == (123, 77)
    pos = app.player_renderer.items["red"].pos()
    assert (pos.x(), pos.y()) == (123, 77)


def test_moving_hidden_token_does_not_leak(app):
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["blue"].setPos(300, 200)
    assert app.scene.tokens["blue"].x == 300
    assert "blue" not in app.player_renderer.items


def test_toolbar_reveal_and_cover(app):
    app.dm_window.action_reveal.trigger()
    assert not app.player_renderer.covered
    assert set(app.player_renderer.items) == {"red"}
    app.dm_window.action_cover.trigger()
    assert app.player_renderer.covered
    assert app.player_renderer.items == {}


def test_toolbar_toggle_selected(app):
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["blue"].setSelected(True)
    app.dm_window.action_toggle.trigger()
    assert app.scene.tokens["blue"].visible_to_players
    assert "blue" in app.player_renderer.items


def test_key_h_toggles_selected(app):
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["red"].setSelected(True)
    QTest.keyClick(app.dm_window.view, Qt.Key.Key_H)
    assert not app.scene.tokens["red"].visible_to_players
    assert "red" not in app.player_renderer.items
    assert app.dm_renderer.items["red"].opacity() == HIDDEN_OPACITY


def test_secret_never_reaches_player_scene(app):
    """Kennwort-Test über den ganzen Weg: Modell, project(), Spieler-Szene."""
    app.scene.add_token(Token(SECRET, 50, 50, "#123456", visible_to_players=False))
    app.dm_window.action_reveal.trigger()
    assert SECRET in app.dm_renderer.items  # der DM sieht es
    assert SECRET not in app.player_renderer.items
    colors = {i.brush().color().name() for i in app.player_renderer.items.values()}
    assert "#123456" not in colors


def test_player_and_dm_scenes_are_separate(app):
    assert app.dm_renderer.scene is not app.player_renderer.scene
    assert app.player_window.scene() is app.player_renderer.scene


def test_show_single_screen_windowed(qapp, app):
    if len(qapp.screens()) > 1:
        pytest.skip("Mehrere Bildschirme vorhanden")
    assert app.show(qapp) is False
    assert app.dm_window.isVisible()
    assert app.player_window.isVisible()
    assert not app.player_window.isFullScreen()
    app.fit_maps()


def test_invalid_map_rejected(qapp, tmp_path):
    bad = tmp_path / "kaputt.png"
    bad.write_bytes(b"keine Bilddaten")
    with pytest.raises(ValueError):
        App(bad)


# --- storage.maps ---


def test_find_first_map(tmp_path):
    (tmp_path / "notiz.txt").write_text("x")
    (tmp_path / "b.png").write_bytes(b"")
    (tmp_path / "a.JPG").write_bytes(b"")
    assert find_first_map(tmp_path).name == "a.JPG"


def test_find_first_map_empty(tmp_path):
    with pytest.raises(FileNotFoundError):
        find_first_map(tmp_path)


# --- Modulregeln ---


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, f"{path.name}: relativer Import nicht erlaubt"
            names.add(node.module or "")
    return names


@pytest.mark.parametrize("path", sorted((SRC / "ui_dm").glob("*.py")), ids=lambda p: p.name)
def test_ui_dm_does_not_import_ui_player(path: Path):
    for name in imported_modules(path):
        assert not name.startswith("dnd_tool.ui_player"), f"{path.name}: {name}"


@pytest.mark.parametrize("path", sorted((SRC / "storage").glob("*.py")), ids=lambda p: p.name)
def test_storage_imports_no_qt(path: Path):
    for name in imported_modules(path):
        assert not name.startswith(("PySide6", "PyQt", "shiboken")), f"{path.name}: {name}"


# --- K1: Karte öffnen (Einheit 3) ---


def write_map(tmp_path, name: str, size=(320, 200), color="darkGreen") -> Path:
    image = QImage(*size, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    path = tmp_path / name
    assert image.save(str(path)), f"Speichern fehlgeschlagen: {name}"
    return path


@pytest.mark.parametrize("name", ["karte.png", "karte.jpg", "karte.webp"])
def test_k1_formats_load(qapp, tmp_path, name):
    path = write_map(tmp_path, name)
    a = App(path)
    assert (a.scene.map_width, a.scene.map_height) == (320, 200)


@pytest.mark.parametrize("name", ["neu.png", "neu.jpg", "neu.webp"])
def test_open_map_switches_and_covers(app, tmp_path, name):
    app.dm_window.action_reveal.trigger()
    assert not app.player_renderer.covered
    old_scene = app.scene
    app.open_map(write_map(tmp_path, name))
    assert app.scene is not old_scene
    assert (app.scene.map_width, app.scene.map_height) == (320, 200)
    # neue Karte vollständig zugedeckt, obwohl die alte aufgedeckt war (E-040)
    assert app.player_renderer.covered
    assert app.player_renderer.items == {}
    assert app.player_window.scene() is app.player_renderer.scene
    assert app.dm_window.view.scene() is app.dm_renderer.scene
    assert app.dm_renderer.fog_shown


def test_old_scene_cannot_reach_player_after_switch(app, tmp_path):
    old_scene = app.scene
    old_player = app.player_renderer
    app.open_map(write_map(tmp_path, "neu.png"))
    old_scene.reveal_all()
    old_scene.set_visibility("blue", True)
    assert app.player_renderer is not old_player
    assert app.player_renderer.covered
    assert app.player_renderer.items == {}


def test_toolbar_acts_on_new_scene_after_switch(app, tmp_path):
    app.open_map(write_map(tmp_path, "neu.png"))
    add_demo_tokens(app)
    app.dm_window.action_reveal.trigger()
    assert not app.scene.fog.all_covered
    assert set(app.player_renderer.items) == {"red"}
    app.dm_renderer.items["blue"].setSelected(True)
    app.dm_window.action_toggle.trigger()
    assert "blue" in app.player_renderer.items


def test_broken_map_keeps_old_and_reports(app, tmp_path, monkeypatch):
    messages = []
    monkeypatch.setattr(app.dm_window, "show_error", messages.append)
    old_scene = app.scene
    bad = tmp_path / "kaputt.webp"
    bad.write_bytes(b"keine Bilddaten")
    app.open_map_interactive(bad)
    assert app.scene is old_scene
    assert len(messages) == 1 and "kaputt.webp" in messages[0]


def test_open_action_uses_dialog_path(app, tmp_path, monkeypatch):
    import dnd_tool.ui_dm.window as dm_window_module

    path = write_map(tmp_path, "dialog.png")
    calls = []

    def fake_dialog(parent, title, start, file_filter):
        calls.append(file_filter)
        return str(path), file_filter

    monkeypatch.setattr(dm_window_module.QFileDialog, "getOpenFileName", fake_dialog)
    monkeypatch.setattr(app.dm_window, "confirm_leave_map", lambda: True)
    app.dm_window.action_open.trigger()
    assert app.map_path == path
    assert "*.webp" in calls[0] and "*.png" in calls[0] and "*.jpg" in calls[0]


def test_cancelled_dialog_changes_nothing_and_asks_nothing(app, monkeypatch):
    import dnd_tool.ui_dm.window as dm_window_module

    asked = []
    monkeypatch.setattr(dm_window_module.QFileDialog, "getOpenFileName", lambda *a: ("", ""))
    monkeypatch.setattr(app.dm_window, "confirm_leave_map", lambda: asked.append(1) or True)
    old_scene = app.scene
    app.dm_window.action_open.trigger()
    assert app.scene is old_scene
    assert asked == []


# --- Nachtrag K1: Sicherheitsabfrage ---


def test_confirm_no_keeps_everything(app, tmp_path, monkeypatch):
    import dnd_tool.ui_dm.window as dm_window_module

    path = write_map(tmp_path, "neu.png")
    monkeypatch.setattr(dm_window_module.QFileDialog, "getOpenFileName", lambda *a: (str(path), ""))
    monkeypatch.setattr(app.dm_window, "confirm_leave_map", lambda: False)
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["red"].setPos(111, 99)
    old_scene, old_path = app.scene, app.map_path
    app.dm_window.action_open.trigger()
    assert app.scene is old_scene
    assert app.map_path == old_path
    assert not app.player_renderer.covered
    assert (app.scene.tokens["red"].x, app.scene.tokens["red"].y) == (111, 99)


def test_confirm_dialog_defaults_to_no(app, monkeypatch):
    import dnd_tool.ui_dm.window as dm_window_module

    seen = {}

    def fake_question(parent, title, text, buttons, default):
        seen.update(text=text, default=default)
        return default  # Enter drücken = Standardknopf

    monkeypatch.setattr(dm_window_module.QMessageBox, "question", fake_question)
    assert app.dm_window.confirm_leave_map() is False
    assert seen["default"] == dm_window_module.QMessageBox.StandardButton.No
    assert "Fog und Tokens gehen verloren" in seen["text"]


# --- K3: Grid-Kalibrierung im DM-Fenster (Einheit 4a) ---


@pytest.fixture
def shown_app(qapp, app):
    app.dm_window.resize(800, 600)
    app.dm_window.show()
    QApplication.processEvents()
    app.dm_window.fit_map()
    return app


def click_scene(view, x, y):
    pos = view.mapFromScene(x, y)
    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=pos)


def test_calibration_sets_grid(shown_app, monkeypatch):
    win = shown_app.dm_window
    monkeypatch.setattr(win, "ask_cells_x", lambda: 3)
    win.action_grid.trigger()
    assert win.view.picking
    assert not win.view.isInteractive()  # Tokens im Modus nicht ziehbar
    click_scene(win.view, 100, 50)
    click_scene(win.view, 400, 250)
    assert not win.view.picking
    assert win.view.isInteractive()
    grid = shown_app.scene.grid
    assert grid is not None
    # Klickgenauigkeit hängt vom Zoom ab (Karte 400 px auf ca. 800 px Fenster)
    assert grid.cell_size == pytest.approx(100, abs=2)
    assert "Grid gesetzt" in win.statusBar().currentMessage()


def test_calibration_escape_cancels(shown_app, monkeypatch):
    win = shown_app.dm_window
    monkeypatch.setattr(win, "ask_cells_x", lambda: pytest.fail("darf nicht fragen"))
    win.action_grid.trigger()
    click_scene(win.view, 100, 50)
    QTest.keyClick(win.view, Qt.Key.Key_Escape)
    assert not win.view.picking
    assert shown_app.scene.grid is None
    assert "abgebrochen" in win.statusBar().currentMessage()


def test_calibration_cancel_in_number_dialog(shown_app, monkeypatch):
    win = shown_app.dm_window
    monkeypatch.setattr(win, "ask_cells_x", lambda: None)
    win.action_grid.trigger()
    click_scene(win.view, 100, 50)
    click_scene(win.view, 400, 250)
    assert shown_app.scene.grid is None
    assert win.view.isInteractive()


def test_key_h_ignored_while_picking(shown_app):
    win = shown_app.dm_window
    shown_app.dm_renderer.items["red"].setSelected(True)
    win.action_grid.trigger()
    QTest.keyClick(win.view, Qt.Key.Key_H)
    assert shown_app.scene.tokens["red"].visible_to_players
    QTest.keyClick(win.view, Qt.Key.Key_Escape)


def test_map_switch_ends_calibration(shown_app, tmp_path):
    win = shown_app.dm_window
    win.action_grid.trigger()
    shown_app.open_map(write_map(tmp_path, "neu.png"))
    assert not win.view.picking
    assert win.view.isInteractive()
    assert shown_app.scene.grid is None


def test_zoom_hint_when_clicking_zoomed_out(shown_app, monkeypatch):
    from dnd_tool.ui_dm.window import ZOOM_HINT

    win = shown_app.dm_window
    monkeypatch.setattr(win, "ask_cells_x", lambda: 3)
    assert win.view.zoom() < 4
    win.action_grid.trigger()
    click_scene(win.view, 100, 50)
    assert ZOOM_HINT in win.statusBar().currentMessage()
    click_scene(win.view, 400, 250)
    assert ZOOM_HINT in win.statusBar().currentMessage()
    assert shown_app.scene.grid is not None  # Klick wird trotzdem angenommen


def test_no_zoom_hint_when_zoomed_in(shown_app, monkeypatch):
    from dnd_tool.ui_dm.window import ZOOM_HINT

    win = shown_app.dm_window
    monkeypatch.setattr(win, "ask_cells_x", lambda: 1)
    win.view.resetTransform()
    win.view.scale(4, 4)
    win.view.centerOn(150, 100)
    win.action_grid.trigger()
    click_scene(win.view, 120, 80)
    assert ZOOM_HINT not in win.statusBar().currentMessage()
    click_scene(win.view, 170, 120)
    assert "Grid gesetzt" in win.statusBar().currentMessage()
    assert ZOOM_HINT not in win.statusBar().currentMessage()


# --- K4: Grid-Schalter (Einheit 4b) ---


def calibrate(app, monkeypatch, cells=3):
    win = app.dm_window
    monkeypatch.setattr(win, "ask_cells_x", lambda: cells)
    win.action_grid.trigger()
    click_scene(win.view, 100, 50)
    click_scene(win.view, 400, 250)


def test_grid_switches_disabled_without_calibration(app):
    assert not app.dm_window.action_grid_dm.isEnabled()
    assert not app.dm_window.action_grid_player.isEnabled()
    assert not app.dm_renderer.grid_shown


def test_calibration_turns_on_dm_grid_only(shown_app, monkeypatch):
    calibrate(shown_app, monkeypatch)
    win = shown_app.dm_window
    assert win.action_grid_dm.isEnabled() and win.action_grid_dm.isChecked()
    assert shown_app.dm_renderer.grid_shown
    assert not win.action_grid_player.isChecked()
    shown_app.scene.reveal_all()
    assert not shown_app.player_renderer.grid_shown  # Spieler sehen die Kalibrierung nicht


def test_grid_switches_are_independent(shown_app, monkeypatch):
    calibrate(shown_app, monkeypatch)
    shown_app.scene.reveal_all()
    win = shown_app.dm_window
    win.action_grid_player.trigger()
    assert shown_app.player_renderer.grid_shown
    assert shown_app.dm_renderer.grid_shown
    win.action_grid_dm.trigger()
    assert not shown_app.dm_renderer.grid_shown
    assert shown_app.player_renderer.grid_shown
    win.action_grid_player.trigger()
    assert not shown_app.player_renderer.grid_shown


def test_dm_grid_is_red(shown_app, monkeypatch):
    from PySide6.QtWidgets import QGraphicsPathItem

    calibrate(shown_app, monkeypatch)
    item = next(i for i in shown_app.dm_renderer.scene.items() if isinstance(i, QGraphicsPathItem))
    assert item.pen().color().red() > 200 and item.pen().color().green() < 60


def test_map_switch_resets_grid(shown_app, monkeypatch, tmp_path):
    calibrate(shown_app, monkeypatch)
    shown_app.dm_window.action_grid_player.trigger()
    shown_app.open_map(write_map(tmp_path, "neu.png"))
    win = shown_app.dm_window
    assert shown_app.scene.grid is None
    assert not win.action_grid_dm.isChecked() and not win.action_grid_dm.isEnabled()
    assert not win.action_grid_player.isChecked() and not win.action_grid_player.isEnabled()
    shown_app.scene.reveal_all()
    assert not shown_app.player_renderer.grid_shown


# --- Tokens über Rechtsklick (Einheit 5a: T3, T2) ---


def find_action(menu, text):
    for action in menu.actions():
        if action.text() == text:
            return action
        sub = action.menu()
        if sub is not None:
            found = find_action(sub, text)
            if found is not None:
                return found
    return None


def calibrated(app):
    from dnd_tool.core.grid import Grid

    app.scene.set_grid(Grid(0, 0, 50))
    app.dm_window._update_grid_actions()
    return app


def test_map_menu_without_grid_only_hint(app):
    menu = app.dm_window.map_menu(100, 100)
    texts = [a.text() for a in menu.actions()]
    assert texts == ["Token anlegen: erst Grid kalibrieren"]
    assert not menu.actions()[0].isEnabled()


def test_create_token_via_menu_is_hidden_for_players(app):
    calibrated(app)
    app.dm_window.action_reveal.trigger()
    before = set(app.scene.tokens)
    find_action(app.dm_window.map_menu(120, 80), "Grün").trigger()
    (new_id,) = set(app.scene.tokens) - before
    token = app.scene.tokens[new_id]
    # eingerastet auf die Feldmitte (T5, Einheit 5b): Feld (2, 1) bei 50 px
    assert (token.x, token.y, token.color) == (125, 75, "#30a040")
    assert new_id in app.dm_renderer.items
    assert app.dm_renderer.items[new_id].opacity() == HIDDEN_OPACITY
    assert new_id not in app.player_renderer.items
    find_action(app.dm_window.token_menu(new_id), "Für Spieler sichtbar").trigger()
    assert new_id in app.player_renderer.items


def test_token_menu_size_color_delete(app):
    calibrated(app)
    app.dm_window.action_reveal.trigger()
    menu = app.dm_window.token_menu("red")
    find_action(menu, "Groß (2 Felder)").trigger()
    assert app.scene.tokens["red"].size_cells == 2.0
    assert app.dm_renderer.items["red"].rect().width() == pytest.approx(100)
    assert app.player_renderer.items["red"].rect().width() == pytest.approx(100)
    find_action(app.dm_window.token_menu("red"), "Lila").trigger()
    assert app.player_renderer.items["red"].brush().color().name() == "#8040c0"
    find_action(app.dm_window.token_menu("red"), "Löschen (Entf)").trigger()
    assert "red" not in app.scene.tokens
    assert "red" not in app.dm_renderer.items
    assert "red" not in app.player_renderer.items


def test_token_menu_marks_current_state(app):
    calibrated(app)
    menu = app.dm_window.token_menu("blue")
    assert find_action(menu, "Mittel (1 Feld)").isChecked()
    assert find_action(menu, "Blau").isChecked()
    assert not find_action(menu, "Für Spieler sichtbar").isChecked()


def test_delete_key_removes_selected(app):
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["red"].setSelected(True)
    QTest.keyClick(app.dm_window.view, Qt.Key.Key_Delete)
    assert "red" not in app.scene.tokens
    assert "red" not in app.player_renderer.items
    assert "blue" in app.scene.tokens


def test_no_demo_tokens_at_start(map_path):
    a = App(map_path)
    assert a.scene.tokens == {}


def test_t3_fourteen_tokens_without_delay(app):
    """Akzeptanz T3/E-014: 14 Tokens anlegen und bewegen ohne spürbare Verzögerung."""
    import time

    calibrated(app)
    app.dm_window.action_reveal.trigger()
    ids = [app.dm_window.create_token(25 + 25 * i, 25, "#d03030") for i in range(12)]
    for token_id in ids:
        app.scene.set_visibility(token_id, True)
    assert len(app.scene.tokens) == 14
    start = time.perf_counter()
    moves = 0
    for step in range(20):
        for token_id in ids:
            app.dm_renderer.items[token_id].setPos(30 + step, 40 + step)
            moves += 1
    per_move_ms = (time.perf_counter() - start) * 1000 / moves
    assert per_move_ms < 5, f"{per_move_ms:.2f} ms pro Bewegung"
    print(f"T3: {per_move_ms:.3f} ms pro Bewegung bei 14 Tokens")


# --- Einrasten beim Ziehen (Einheit 5b: T5) ---


def drag(view, start, end, steps=5):
    """Echter Ziehvorgang mit gedrückter linker Taste (QTest.mouseMove kann das nicht)."""
    from PySide6.QtCore import QEvent, QPointF
    from PySide6.QtGui import QMouseEvent

    vp = view.viewport()
    a = view.mapFromScene(*start)
    b = view.mapFromScene(*end)
    QTest.mousePress(vp, Qt.MouseButton.LeftButton, pos=a)
    positions = []
    for i in range(1, steps + 1):
        p = QPointF(a.x() + (b.x() - a.x()) * i / steps, a.y() + (b.y() - a.y()) * i / steps)
        event = QMouseEvent(
            QEvent.Type.MouseMove,
            p,
            vp.mapToGlobal(p),
            Qt.MouseButton.NoButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
        QApplication.sendEvent(vp, event)
        positions.append(p)
    QTest.mouseRelease(vp, Qt.MouseButton.LeftButton, pos=b)
    QApplication.processEvents()


@pytest.fixture
def snap_app(shown_app):
    from dnd_tool.core.grid import Grid

    shown_app.scene.set_grid(Grid(0, 0, 50))
    shown_app.dm_window._update_grid_actions()
    shown_app.scene.reveal_all()
    shown_app.scene.place_token("red", 125, 125)
    shown_app.dm_window.view.resetTransform()
    shown_app.dm_window.view.centerOn(200, 150)
    QApplication.processEvents()
    return shown_app


def test_drag_snaps_to_cell_center(snap_app):
    seen = []
    snap_app.scene.subscribe(
        lambda: seen.append((snap_app.scene.tokens["red"].x, snap_app.scene.tokens["red"].y))
    )
    drag(snap_app.dm_window.view, (125, 125), (232, 168))
    red = snap_app.scene.tokens["red"]
    assert (red.x, red.y) == (225, 175)
    pos = snap_app.dm_renderer.items["red"].pos()
    assert (pos.x(), pos.y()) == (225, 175)
    pos = snap_app.player_renderer.items["red"].pos()
    assert (pos.x(), pos.y()) == (225, 175)
    # Live-Bewegung während des Ziehens (Wunsch Emil), zuletzt die eingerastete Position
    assert len(seen) > 2
    assert seen[-1] == (225, 175)
    assert seen[-2] != (225, 175)


def test_players_see_token_move_during_drag(snap_app):
    from PySide6.QtCore import QEvent, QPointF
    from PySide6.QtGui import QMouseEvent

    view = snap_app.dm_window.view
    vp = view.viewport()
    a = view.mapFromScene(125, 125)
    QTest.mousePress(vp, Qt.MouseButton.LeftButton, pos=a)
    p = QPointF(view.mapFromScene(180, 140))
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        p,
        vp.mapToGlobal(p),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    QApplication.sendEvent(vp, move)
    mid = snap_app.player_renderer.items["red"].pos()
    assert mid.x() == pytest.approx(180, abs=2) and mid.y() == pytest.approx(140, abs=2)
    QTest.mouseRelease(vp, Qt.MouseButton.LeftButton, pos=p.toPoint())
    end = snap_app.player_renderer.items["red"].pos()
    assert (end.x(), end.y()) == (175, 125)


@pytest.mark.parametrize("first", ["red", "blue"])
def test_multi_drag_snaps_all_tokens(snap_app, first):
    """Fehler aus dem Praxischeck: Bei zwei markierten Tokens sprang eines zurück."""
    s = snap_app.scene
    s.place_token("blue", 175, 125)
    items = snap_app.dm_renderer.items
    second = "blue" if first == "red" else "red"
    items[first].setSelected(True)
    items[second].setSelected(True)
    start = (s.tokens[first].x, s.tokens[first].y)
    drag(snap_app.dm_window.view, start, (start[0] + 103, start[1] + 98))
    assert (s.tokens["red"].x, s.tokens["red"].y) == (225, 225)
    assert (s.tokens["blue"].x, s.tokens["blue"].y) == (275, 225)
    for token_id in ("red", "blue"):
        pos = items[token_id].pos()
        assert (pos.x(), pos.y()) == (s.tokens[token_id].x, s.tokens[token_id].y)


def test_drag_large_token_snaps_to_intersection(snap_app):
    snap_app.scene.set_token_size("red", 2.0)
    start = (snap_app.scene.tokens["red"].x, snap_app.scene.tokens["red"].y)
    drag(snap_app.dm_window.view, start, (start[0] + 108, start[1] + 41))
    red = snap_app.scene.tokens["red"]
    assert red.x % 50 == 0 and red.y % 50 == 0


def test_drag_without_grid_is_free(shown_app):
    shown_app.scene.reveal_all()
    shown_app.dm_window.view.resetTransform()
    shown_app.dm_window.view.centerOn(200, 150)
    QApplication.processEvents()
    red = shown_app.scene.tokens["red"]
    start = (red.x, red.y)
    drag(shown_app.dm_window.view, start, (start[0] + 37, start[1] + 21))
    assert (red.x, red.y) != start
    assert (red.x, red.y) == pytest.approx((start[0] + 37, start[1] + 21), abs=1.5)


def test_drop_on_same_cell_resets_graphic(snap_app):
    drag(snap_app.dm_window.view, (125, 125), (131, 118))
    pos = snap_app.dm_renderer.items["red"].pos()
    assert (pos.x(), pos.y()) == (125, 125)
    assert not snap_app.dm_renderer.dragging
