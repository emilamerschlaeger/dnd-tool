"""Tests für ui_dm, storage.maps und den Startpunkt (Einheit 1c), offscreen."""

import ast
import json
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
from dnd_tool.ui_dm.renderer import (  # noqa: E402
    DM_FOG_ALPHA,
    GLIDE_MS,
    HIDDEN_OPACITY,
    DmRenderer,
)
from dnd_tool.ui_dm.window import UnsavedChoice  # noqa: E402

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
    # Kartenbild in voller Größe (die Fog-Ebene ist seit 7b1 ein eigenes, kleineres Bild)
    maps = [
        i
        for i in r.scene.items()
        if isinstance(i, QGraphicsPixmapItem) and i.pixmap().size() == pm.size()
    ]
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


def test_dm_fog_layer_follows_mask(qapp):
    """F1 (7b1): Das DM-Fenster zeigt genau die zugedeckten Stellen dunkel."""
    model = Scene(400, 300)
    r = DmRenderer(model, QPixmap(400, 300))
    model.reveal_circle(200, 150, 40)
    assert r.fog_shown
    assert not r.covered_at(200, 150)
    assert r.covered_at(20, 20)
    model.cover_circle(200, 150, 10)
    assert r.covered_at(200, 150)
    assert not r.covered_at(230, 150)
    model.reveal_all()
    assert not r.fog_shown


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


CTRL_SHIFT = Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier


def press(win, key, modifiers=Qt.KeyboardModifier.NoModifier):
    """Taste im aktiven DM-Fenster (Kürzel wirken nur bei aktivem Fenster, E-052)."""
    win.activateWindow()
    QApplication.processEvents()
    QTest.keyClick(win.view, key, modifiers)


def test_ctrl_shift_h_toggles_selected(shown_app):
    # Seit Einheit 16 Strg+Umschalt+H statt H (geplante Änderung, E-052)
    app = shown_app
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["red"].setSelected(True)
    press(app.dm_window, Qt.Key.Key_H)
    assert app.scene.tokens["red"].visible_to_players  # H allein wirkt nicht mehr
    press(app.dm_window, Qt.Key.Key_H, CTRL_SHIFT)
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
    monkeypatch.setattr(app.dm_window, "show_error", lambda title, msg: messages.append(msg))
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
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.DISCARD)
    app.dm_window.action_open.trigger()
    assert app.map_path == path
    assert "*.webp" in calls[0] and "*.png" in calls[0] and "*.jpg" in calls[0]


def test_cancelled_dialog_changes_nothing_and_asks_nothing(app, monkeypatch):
    import dnd_tool.ui_dm.window as dm_window_module

    asked = []
    monkeypatch.setattr(dm_window_module.QFileDialog, "getOpenFileName", lambda *a: ("", ""))
    monkeypatch.setattr(
        app.dm_window, "ask_unsaved", lambda: asked.append(1) or UnsavedChoice.DISCARD
    )
    old_scene = app.scene
    app.dm_window.action_open.trigger()
    assert app.scene is old_scene
    assert asked == []


# --- Abfrage bei ungespeicherten Änderungen (Nachtrag K1/K7, Prüfung H2) ---


def open_via_dialog(app, monkeypatch, path):
    import dnd_tool.ui_dm.window as dm_window_module

    monkeypatch.setattr(dm_window_module.QFileDialog, "getOpenFileName", lambda *a: (str(path), ""))
    app.dm_window.action_open.trigger()


def test_cancel_keeps_everything(app, tmp_path, monkeypatch):
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.CANCEL)
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["red"].setPos(111, 99)
    old_scene, old_path = app.scene, app.map_path
    open_via_dialog(app, monkeypatch, write_map(tmp_path, "neu.png"))
    assert app.scene is old_scene
    assert app.map_path == old_path
    assert not app.player_renderer.covered
    assert (app.scene.tokens["red"].x, app.scene.tokens["red"].y) == (111, 99)


def test_no_question_without_unsaved_changes(map_path, tmp_path, monkeypatch):
    a = App(map_path, base_dir=tmp_path)
    monkeypatch.setattr(a.dm_window, "ask_unsaved", lambda: pytest.fail("darf nicht fragen"))
    open_via_dialog(a, monkeypatch, write_map(tmp_path, "neu.png"))
    assert a.map_path.name == "neu.png"


def test_save_choice_saves_then_switches(app, tmp_path, monkeypatch):
    app.base_dir = tmp_path
    app.scenes_dir = tmp_path / "szenen"
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.SAVE)
    monkeypatch.setattr(app.dm_window, "ask_scene_name", lambda s: "Vorher")
    open_via_dialog(app, monkeypatch, write_map(tmp_path, "neu.png"))
    assert (tmp_path / "szenen" / "Vorher" / "scene.json").is_file()
    assert app.map_path.name == "neu.png"


def test_save_choice_cancelled_name_stays(app, tmp_path, monkeypatch):
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.SAVE)
    monkeypatch.setattr(app.dm_window, "ask_scene_name", lambda s: None)
    old_scene = app.scene
    open_via_dialog(app, monkeypatch, write_map(tmp_path, "neu.png"))
    assert app.scene is old_scene


def test_unsaved_dialog_defaults_to_cancel(app, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    seen = {}

    def fake_exec(box):
        seen["text"] = box.text()
        seen["default"] = box.defaultButton().text()
        seen["escape"] = box.escapeButton().text()
        return 0  # kein Knopf gewählt (z. B. Fenster geschlossen)

    monkeypatch.setattr(QMessageBox, "exec", fake_exec)
    assert app.dm_window.ask_unsaved() is UnsavedChoice.CANCEL
    assert seen["default"] == "Abbrechen" and seen["escape"] == "Abbrechen"
    assert "Fog und Tokens gehen sonst verloren" in seen["text"]


def test_close_with_cancel_keeps_window(app, qapp, monkeypatch):
    from PySide6.QtGui import QCloseEvent

    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.CANCEL)
    event = QCloseEvent()
    app.dm_window.closeEvent(event)
    assert not event.isAccepted()


def test_close_without_changes_does_not_ask(map_path, tmp_path, monkeypatch):
    from PySide6.QtGui import QCloseEvent

    a = App(map_path, base_dir=tmp_path)
    monkeypatch.setattr(a.dm_window, "ask_unsaved", lambda: pytest.fail("darf nicht fragen"))
    event = QCloseEvent()
    a.dm_window.closeEvent(event)
    assert event.isAccepted()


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
    press(win, Qt.Key.Key_H, CTRL_SHIFT)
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
    renderer = shown_app.dm_renderer
    # Seit Einheit 20 und 21 gibt es weitere Pfade: Wand-Ebenen, Vorschau, Auswahl
    walls = [*renderer.wall_layers.values(), renderer.wall_preview, renderer.wall_selection]
    item = next(
        i
        for i in shown_app.dm_renderer.scene.items()
        if isinstance(i, QGraphicsPathItem) and i not in walls
    )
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
    # F6 (E-117): Lichter brauchen das Grid ebenso, zweiter ausgegrauter Hinweis
    assert texts == ["Token anlegen: erst Grid kalibrieren", "Licht anlegen: erst Grid kalibrieren"]
    assert not any(action.isEnabled() for action in menu.actions())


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


def test_delete_key_removes_selected(shown_app):
    # Seit Einheit 16 Kürzel am aktiven Fenster, deshalb angezeigtes Fenster
    app = shown_app
    app.dm_window.action_reveal.trigger()
    app.dm_renderer.items["red"].setSelected(True)
    press(app.dm_window, Qt.Key.Key_Delete)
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
    QTest.qWait(GLIDE_MS + 150)  # Gleiten ins Feld abwarten (Nachtrag T5)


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
    QTest.qWait(GLIDE_MS + 150)  # Gleiten ins Feld abwarten (Nachtrag T5)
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


# --- K7: Speichern und Laden über das DM-Fenster (Einheit 6a2) ---


@pytest.fixture
def k7(tmp_path, monkeypatch, qapp):
    """App mit eigenem Basisordner: Karte unter assets/, Szenen unter szenen/."""
    base = tmp_path / "repo"
    (base / "assets").mkdir(parents=True)
    path = write_map(base / "assets", "karte.png", size=(400, 300))
    a = App(path, base_dir=base)
    from dnd_tool.core.grid import Grid

    a.scene.set_grid(Grid(0, 0, 50))
    a.dm_window.refresh_actions()
    a.scene.reveal_all()
    t = a.scene.create_token(120, 80, "#d03030")
    a.scene.set_visibility(t.id, True)
    a.scene.create_token(220, 180, "#3050d0")  # versteckt
    a.scene.set_player_grid_visible(True)
    names = iter(["Hinterhalt"])
    monkeypatch.setattr(a.dm_window, "ask_scene_name", lambda s: next(names))
    monkeypatch.setattr(a.dm_window, "show_warning", lambda t, m: None)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def test_save_writes_scene_and_clears_marker(k7):
    assert k7.dm_window.windowTitle().endswith("*")
    k7.dm_window.action_save.trigger()
    assert (k7.scenes_dir / "Hinterhalt" / "scene.json").is_file()
    assert k7.scene_name == "Hinterhalt"
    assert k7.dm_window.windowTitle() == "DM – Hinterhalt"
    k7.scene.reveal_all()  # keine Änderung
    assert not k7.dm_window.windowTitle().endswith("*")
    k7.scene.cover_all()
    assert k7.dm_window.windowTitle() == "DM – Hinterhalt *"


def test_second_save_uses_same_name(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    monkeypatch.setattr(k7.dm_window, "ask_scene_name", lambda s: pytest.fail("fragt erneut"))
    k7.scene.cover_all()
    k7.dm_window.action_save.trigger()
    assert not k7.scene.has_unsaved_changes


def test_load_restores_state_but_locks_players(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    saved = state_of(k7.scene)
    k7.scene.cover_all()
    monkeypatch.setattr(k7.dm_window, "choose_scene", lambda names: names[0])
    monkeypatch.setattr(k7.dm_window, "ask_unsaved", lambda: UnsavedChoice.DISCARD)
    k7.dm_window.action_load.trigger()
    assert state_of(k7.scene) == saved
    # gesperrt (E-042): schwarz, keine Tokens, kein Grid
    assert k7.player_renderer.covered
    assert k7.player_renderer.items == {}
    assert not k7.player_renderer.grid_shown
    assert k7.dm_window.action_release.isEnabled()
    assert "gesperrt" in k7.dm_window.statusBar().currentMessage()
    assert k7.dm_renderer.grid_shown and k7.dm_window.action_grid_dm.isChecked()
    # Szene zeigen
    k7.dm_window.action_release.trigger()
    assert not k7.player_renderer.covered
    assert set(k7.player_renderer.items) == {"t1"}
    assert k7.player_renderer.grid_shown
    assert not k7.dm_window.action_release.isEnabled()
    assert not k7.scene.has_unsaved_changes


def state_of(scene):
    return (
        scene.grid,
        scene.player_grid_visible,
        scene.fog.all_covered,
        sorted(
            (t.id, t.x, t.y, t.color, t.visible_to_players, t.size_cells)
            for t in scene.tokens.values()
        ),
    )


def test_secret_through_save_load_release(k7, monkeypatch):
    k7.scene.add_token(Token(SECRET, 60, 60, "#123456", visible_to_players=False))
    k7.dm_window.action_save.trigger()
    monkeypatch.setattr(k7.dm_window, "choose_scene", lambda names: names[0])
    k7.dm_window.action_load.trigger()
    assert SECRET in k7.dm_renderer.items
    k7.dm_window.action_release.trigger()
    assert SECRET not in k7.player_renderer.items
    colors = {i.brush().color().name() for i in k7.player_renderer.items.values()}
    assert "#123456" not in colors


def test_save_as_existing_other_scene_asks(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    names = iter(["Andere", "Hinterhalt"])
    monkeypatch.setattr(k7.dm_window, "ask_scene_name", lambda s: next(names))
    k7.dm_window.action_save_as.trigger()  # neue Szene "Andere"
    asked = []
    monkeypatch.setattr(k7.dm_window, "confirm_overwrite", lambda n: asked.append(n) or False)
    k7.scene.cover_all()
    assert not k7.save_as()  # "Hinterhalt" gibt es schon, abgelehnt
    assert asked == ["Hinterhalt"]
    assert k7.scene_name == "Andere"
    assert k7.scene.has_unsaved_changes


def test_invalid_name_is_rejected_and_asked_again(k7, monkeypatch):
    names = iter(["Höhle?", "CON", "Höhle"])
    errors = []
    monkeypatch.setattr(k7.dm_window, "ask_scene_name", lambda s: next(names))
    monkeypatch.setattr(k7.dm_window, "show_error", lambda t, m: errors.append(m))
    assert k7.save_as()
    assert len(errors) == 2
    assert (k7.scenes_dir / "Höhle" / "scene.json").is_file()


def test_save_failure_reports_and_stays_unsaved(k7, monkeypatch):
    import dnd_tool.storage.scene_file as sf

    errors = []
    monkeypatch.setattr(k7.dm_window, "show_error", lambda t, m: errors.append(m))

    def locked(src, dst):
        raise PermissionError("gesperrt")

    monkeypatch.setattr(sf.os, "replace", locked)
    monkeypatch.setattr(sf, "REPLACE_DELAY_S", 0)
    assert not k7.save()
    assert errors and "Speichern fehlgeschlagen" in errors[0]
    assert k7.scene.has_unsaved_changes
    assert k7.scene_name is None


def test_load_without_scenes_reports(k7, monkeypatch):
    errors = []
    monkeypatch.setattr(k7.dm_window, "show_error", lambda t, m: errors.append(m))
    monkeypatch.setattr(k7.dm_window, "choose_scene", lambda n: pytest.fail("keine Auswahl"))
    k7.dm_window.action_load.trigger()
    assert errors == ["Es gibt noch keine gespeicherten Szenen."]


def test_load_cancel_in_list_changes_nothing(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    old = k7.scene
    monkeypatch.setattr(k7.dm_window, "choose_scene", lambda n: None)
    k7.dm_window.action_load.trigger()
    assert k7.scene is old


def test_load_missing_map_asks_for_new_location(k7, monkeypatch, tmp_path):
    k7.dm_window.action_save.trigger()
    moved = tmp_path / "verschoben.png"
    k7.map_path.rename(moved)
    asked = []
    monkeypatch.setattr(k7.dm_window, "ask_map_location", lambda name: asked.append(name) or moved)
    k7.load("Hinterhalt")
    assert asked == ["karte.png"]
    assert k7.map_path == moved
    assert "Neuer Kartenort" in k7.dm_window.statusBar().currentMessage()
    k7.dm_window.action_save.trigger()
    data = json.loads((k7.scenes_dir / "Hinterhalt" / "scene.json").read_text(encoding="utf-8"))
    assert data["map"]["path"].endswith("verschoben.png")


def test_load_missing_map_cancelled(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    k7.map_path.unlink()
    old = k7.scene
    monkeypatch.setattr(k7.dm_window, "ask_map_location", lambda name: None)
    with pytest.raises(ValueError, match="nicht gefunden"):
        k7.load("Hinterhalt")
    assert k7.scene is old


def test_load_map_with_other_dimensions_is_rejected(k7):
    k7.dm_window.action_save.trigger()
    write_map(k7.map_path.parent, k7.map_path.name, size=(500, 300))
    old = k7.scene
    with pytest.raises(ValueError, match="500 × 300"):
        k7.load("Hinterhalt")
    assert k7.scene is old


def test_load_map_with_other_file_size_warns(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    write_map(k7.map_path.parent, k7.map_path.name, size=(400, 300), color="red")
    warnings = []
    monkeypatch.setattr(k7.dm_window, "show_warning", lambda t, m: warnings.append(m))
    k7.load("Hinterhalt")
    assert warnings and "andere Größe" in warnings[0]
    assert k7.scene_name == "Hinterhalt"


def test_new_map_is_released_and_unnamed(k7, tmp_path):
    k7.dm_window.action_save.trigger()
    k7.open_map(write_map(tmp_path, "neu.png"))
    assert k7.scene_name is None
    assert k7.scene.players_released
    assert not k7.dm_window.action_release.isEnabled()
    assert k7.dm_window.windowTitle() == "DM – neue Szene"


# --- Autosave (Einheit 6b, K7, E-043) ---


def autosave_path(app, name):
    from dnd_tool.storage.scene_file import autosave_file

    return autosave_file(app.scenes_dir, name)


def make_newer(newer, older):
    stamp = older.stat().st_mtime + 60
    os.utime(newer, (stamp, stamp))


def test_autosave_only_on_changes_and_keeps_marker(k7):
    k7.dm_window.action_save.trigger()
    backup = autosave_path(k7, "Hinterhalt")
    k7.autosave_tick()
    assert not backup.exists()  # nichts geändert
    k7.scene.cover_all()
    k7.autosave_tick()
    assert backup.is_file()
    assert k7.dm_window.windowTitle().endswith("*")  # Autosave ist keine Speicherung
    before = backup.stat().st_mtime_ns
    k7.autosave_tick()  # seit dem letzten Autosave nichts geändert
    assert backup.stat().st_mtime_ns == before


def test_save_and_discard_remove_backup(k7, tmp_path, monkeypatch):
    k7.dm_window.action_save.trigger()
    k7.scene.cover_all()
    k7.autosave_tick()
    backup = autosave_path(k7, "Hinterhalt")
    assert backup.is_file()
    k7.dm_window.action_save.trigger()
    assert not backup.exists()
    k7.scene.reveal_all()
    k7.autosave_tick()
    assert backup.is_file()
    monkeypatch.setattr(k7.dm_window, "ask_unsaved", lambda: UnsavedChoice.DISCARD)
    k7.open_map_interactive(write_map(tmp_path, "neu.png")) if k7.confirm_leave() else None
    assert not backup.exists()


def test_unnamed_scene_autosaves_and_save_cleans_up(k7, monkeypatch):
    backup = autosave_path(k7, None)
    assert backup.parent.name == "_ungespeichert"
    k7.autosave_tick()
    assert backup.is_file()
    k7.dm_window.action_save.trigger()  # bekommt den Namen "Hinterhalt"
    assert not backup.exists()


def test_load_offers_newer_backup_yes(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    k7.scene.cover_all()
    moved = k7.scene.create_token(320, 220, "#e0c020")
    k7.autosave_tick()
    expected = state_of(k7.scene)
    make_newer(autosave_path(k7, "Hinterhalt"), k7.scenes_dir / "Hinterhalt" / "scene.json")
    asked = []
    monkeypatch.setattr(k7.dm_window, "ask_restore", lambda when, name: asked.append(name) or True)
    k7.load("Hinterhalt")
    assert asked == ["Hinterhalt"]
    assert state_of(k7.scene) == expected
    assert moved.id in k7.scene.tokens
    assert k7.scene.has_unsaved_changes and k7.dm_window.windowTitle().endswith("*")
    assert k7.player_renderer.covered and k7.player_renderer.items == {}  # gesperrt
    assert "wiederhergestellt" in k7.dm_window.statusBar().currentMessage()


def test_load_offers_newer_backup_no(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    saved = state_of(k7.scene)
    k7.scene.cover_all()
    k7.autosave_tick()
    backup = autosave_path(k7, "Hinterhalt")
    make_newer(backup, k7.scenes_dir / "Hinterhalt" / "scene.json")
    monkeypatch.setattr(k7.dm_window, "ask_restore", lambda when, name: False)
    k7.load("Hinterhalt")
    assert state_of(k7.scene) == saved
    assert not k7.scene.has_unsaved_changes
    assert not backup.exists()


def test_rejected_backup_survives_failed_load(k7, monkeypatch):
    """M6 (E-065): Scheitert das Laden, bleibt die abgelehnte Sicherung erhalten."""
    k7.dm_window.action_save.trigger()
    k7.scene.cover_all()
    k7.autosave_tick()
    backup = autosave_path(k7, "Hinterhalt")
    file = k7.scenes_dir / "Hinterhalt" / "scene.json"
    file.write_text("{kaputt", encoding="utf-8")
    make_newer(backup, file)
    kept = backup.read_bytes()
    monkeypatch.setattr(k7.dm_window, "ask_restore", lambda when, name: False)
    with pytest.raises(ValueError):
        k7.load("Hinterhalt")
    assert backup.read_bytes() == kept


def test_older_backup_is_not_offered(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    k7.scene.cover_all()
    k7.autosave_tick()
    make_newer(k7.scenes_dir / "Hinterhalt" / "scene.json", autosave_path(k7, "Hinterhalt"))
    monkeypatch.setattr(k7.dm_window, "ask_restore", lambda *a: pytest.fail("darf nicht fragen"))
    k7.load("Hinterhalt")


def test_restart_offers_unnamed_backup(k7, monkeypatch):
    """Absturz-Simulation: Ein neues Programm findet die Sicherung des alten."""
    k7.autosave_tick()
    expected = state_of(k7.scene)
    restarted = App(k7.map_path, base_dir=k7.base_dir)
    asked = []
    monkeypatch.setattr(
        restarted.dm_window, "ask_restore", lambda when, name: asked.append(name) or True
    )
    restarted.offer_unsaved_restore()
    assert asked == [None]
    assert state_of(restarted.scene) == expected
    assert restarted.scene_name is None
    assert restarted.scene.has_unsaved_changes
    assert restarted.player_renderer.covered and restarted.player_renderer.items == {}
    restarted.dm_window.action_release.trigger()
    assert set(restarted.player_renderer.items) == {"t1"}
    restarted.player_window.close()


def test_restart_unnamed_backup_declined_is_removed(k7, monkeypatch):
    k7.autosave_tick()
    restarted = App(k7.map_path, base_dir=k7.base_dir)
    monkeypatch.setattr(restarted.dm_window, "ask_restore", lambda when, name: False)
    restarted.offer_unsaved_restore()
    assert not autosave_path(k7, None).exists()
    assert restarted.scene.tokens == {}


def test_restart_without_backup_asks_nothing(k7, monkeypatch):
    restarted = App(k7.map_path, base_dir=k7.base_dir)
    monkeypatch.setattr(restarted.dm_window, "ask_restore", lambda *a: pytest.fail("fragt"))
    restarted.offer_unsaved_restore()


def test_secret_through_autosave_restore(k7, monkeypatch):
    k7.scene.add_token(Token(SECRET, 60, 60, "#123456", visible_to_players=False))
    k7.autosave_tick()
    restarted = App(k7.map_path, base_dir=k7.base_dir)
    monkeypatch.setattr(restarted.dm_window, "ask_restore", lambda when, name: True)
    restarted.offer_unsaved_restore()
    assert SECRET in restarted.dm_renderer.items
    restarted.dm_window.action_release.trigger()
    assert SECRET not in restarted.player_renderer.items
    restarted.player_window.close()


def test_autosave_failure_only_in_status_bar(k7, monkeypatch):
    import dnd_tool.storage.scene_file as sf

    monkeypatch.setattr(k7.dm_window, "show_error", lambda *a: pytest.fail("kein Dialog"))

    def locked(src, dst):
        raise PermissionError("gesperrt")

    monkeypatch.setattr(sf.os, "replace", locked)
    monkeypatch.setattr(sf, "REPLACE_DELAY_S", 0)
    k7.autosave_tick()
    assert "fehlgeschlagen" in k7.dm_window.statusBar().currentMessage()
    monkeypatch.undo()
    k7.autosave_tick()  # nächster Takt klappt
    assert autosave_path(k7, None).is_file()


def test_autosave_is_fast_with_fourteen_tokens(k7):
    import time

    for i in range(12):
        k7.scene.create_token(30 + 25 * i, 260, "#30a040")
    assert len(k7.scene.tokens) == 14
    start = time.perf_counter()
    k7.autosave_tick()
    ms = (time.perf_counter() - start) * 1000
    print(f"Autosave: {ms:.1f} ms bei 14 Tokens")
    assert ms < 200


def test_timer_interval_is_thirty_seconds(k7):
    assert k7.autosave_timer.interval() == 30_000


def test_reserved_name_rejected(k7, monkeypatch):
    names = iter(["_ungespeichert", "Echt"])
    errors = []
    monkeypatch.setattr(k7.dm_window, "ask_scene_name", lambda s: next(names))
    monkeypatch.setattr(k7.dm_window, "show_error", lambda t, m: errors.append(m))
    assert k7.save_as()
    assert errors and "reserviert" in errors[0]


def test_tests_never_use_real_repo_folder(app):
    """Schutz für echte Szenen und Sicherungen (conftest.isolated_base_dir)."""
    from dnd_tool.app import default_base_dir

    real_repo = Path(__file__).resolve().parents[1]
    assert app.base_dir != real_repo
    assert default_base_dir() != real_repo
    assert real_repo not in app.scenes_dir.parents


# --- Format 2 über die App (Einheit 7a2) ---


def test_partial_mask_survives_save_load_and_autosave(k7, monkeypatch):
    k7.scene.cover_all()
    k7.scene.reveal_circle(120, 80, 30)
    expected = k7.scene.fog.mask_copy()
    k7.dm_window.action_save.trigger()
    k7.load("Hinterhalt")
    assert (k7.scene.fog.mask_copy() == expected).all()
    k7.scene.reveal_circle(300, 200, 20)
    expected = k7.scene.fog.mask_copy()
    k7.autosave_tick()
    make_newer(autosave_path(k7, "Hinterhalt"), k7.scenes_dir / "Hinterhalt" / "scene.json")
    monkeypatch.setattr(k7.dm_window, "ask_restore", lambda when, name: True)
    k7.load("Hinterhalt")
    assert (k7.scene.fog.mask_copy() == expected).all()


def test_broken_mask_warns_in_dm_window_and_stays_covered(k7, monkeypatch):
    k7.dm_window.action_save.trigger()
    file = k7.scenes_dir / "Hinterhalt" / "scene.json"
    data = json.loads(file.read_text(encoding="utf-8"))
    data["fog"]["data"] = "kaputt"
    file.write_text(json.dumps(data), encoding="utf-8")
    warnings = []
    monkeypatch.setattr(k7.dm_window, "show_warning", lambda t, m: warnings.append(m))
    k7.load("Hinterhalt")
    assert warnings and "zugedeckt" in warnings[0]
    assert k7.scene.fog.all_covered
    k7.dm_window.action_release.trigger()
    assert k7.player_renderer.covered and k7.player_renderer.items == {}


# --- Fog-Pinsel (Einheit 7b2, F1, E-044, E-045) ---


def mouse(view, kind, x, y, buttons, modifiers=Qt.KeyboardModifier.NoModifier):
    from PySide6.QtCore import QEvent, QPointF
    from PySide6.QtGui import QMouseEvent

    vp = view.viewport()
    p = QPointF(view.mapFromScene(x, y))
    types = {
        "press": QEvent.Type.MouseButtonPress,
        "move": QEvent.Type.MouseMove,
        "release": QEvent.Type.MouseButtonRelease,
    }
    button = Qt.MouseButton.NoButton if kind == "move" else Qt.MouseButton.LeftButton
    event = QMouseEvent(types[kind], p, vp.mapToGlobal(p), button, buttons, modifiers)
    QApplication.sendEvent(vp, event)


def brush_stroke(view, points, shift=False):
    mods = Qt.KeyboardModifier.ShiftModifier if shift else Qt.KeyboardModifier.NoModifier
    held = Qt.MouseButton.LeftButton
    mouse(view, "press", *points[0], held, mods)
    for x, y in points[1:]:
        mouse(view, "move", x, y, held, mods)
    mouse(view, "release", *points[-1], Qt.MouseButton.NoButton, mods)


@pytest.fixture
def brush_app(shown_app):
    from dnd_tool.core.grid import Grid

    shown_app.scene.set_grid(Grid(0, 0, 50))
    shown_app.dm_window.refresh_actions()
    view = shown_app.dm_window.view
    view.resetTransform()
    view.centerOn(200, 150)
    QApplication.processEvents()
    return shown_app


def test_brush_disabled_without_grid(shown_app):
    win = shown_app.dm_window
    assert not win.action_brush.isEnabled()
    win.start_brush()
    assert not win.view.brushing and not win.action_brush.isChecked()


def test_brush_reveals_along_stroke(brush_app):
    win = brush_app.dm_window
    win.action_brush.trigger()
    assert win.view.brushing and win.statusBar().currentMessage().startswith("Fog-Pinsel aktiv")
    brush_stroke(win.view, [(100, 100), (300, 100)])
    fog = brush_app.scene.fog
    for x in range(100, 301, 10):  # lückenlos entlang des Strichs
        assert not fog.is_covered(x, 100), x
    assert fog.is_covered(100, 160)  # außerhalb des Radius (25 px bei 1 Feld)
    assert not brush_app.player_renderer.covered  # Spieler sehen den Strich sofort


def test_fast_stroke_has_no_gaps(brush_app):
    win = brush_app.dm_window
    win.set_brush_size(0.5)  # Radius 12,5 px
    win.action_brush.trigger()
    brush_stroke(win.view, [(40, 200), (360, 200)])  # ein einziger großer Sprung
    for x in range(40, 361, 4):
        assert not brush_app.scene.fog.is_covered(x, 200), x


def test_shift_covers(brush_app):
    brush_app.scene.reveal_all()
    win = brush_app.dm_window
    win.action_brush.trigger()
    brush_stroke(win.view, [(200, 150), (240, 150)], shift=True)
    fog = brush_app.scene.fog
    assert fog.is_covered(200, 150) and fog.is_covered(240, 150)
    assert not fog.is_covered(200, 220)


def test_brush_size_sets_radius(brush_app):
    win = brush_app.dm_window
    for size, radius in [(0.5, 12.5), (1.0, 25), (2.0, 50), (4.0, 100)]:
        win.set_brush_size(size)
        assert win.brush_radius() == radius
    assert win.brush_size_button.text() == "Pinsel: 4 Felder"
    win.action_brush.trigger()
    brush_stroke(win.view, [(200, 150)])
    assert not brush_app.scene.fog.is_covered(290, 150)


def test_escape_ends_brush_and_restores_tokens(brush_app):
    win = brush_app.dm_window
    win.action_brush.trigger()
    assert not win.view.isInteractive()  # Tokens im Modus fest
    QTest.keyClick(win.view, Qt.Key.Key_Escape)
    assert not win.view.brushing and not win.action_brush.isChecked()
    assert win.view.isInteractive()
    assert not brush_app.dm_renderer.brush_preview.isVisible()


def test_tokens_keys_and_menu_locked_while_brushing(brush_app, monkeypatch):
    win = brush_app.dm_window
    brush_app.dm_renderer.items["red"].setSelected(True)
    win.action_brush.trigger()
    press(win, Qt.Key.Key_H, CTRL_SHIFT)
    press(win, Qt.Key.Key_Delete)
    assert "red" in brush_app.scene.tokens
    assert brush_app.scene.tokens["red"].visible_to_players
    red = brush_app.scene.tokens["red"]
    start = (red.x, red.y)
    brush_stroke(win.view, [start, (start[0] + 60, start[1])])  # malt statt zu ziehen
    assert (red.x, red.y) == start
    monkeypatch.setattr(win, "_show_context_menu", lambda *a: pytest.fail("Menü im Modus"))
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QContextMenuEvent

    win.view.contextMenuEvent(QContextMenuEvent(QContextMenuEvent.Reason.Mouse, QPoint(5, 5)))


def test_preview_only_in_dm_scene(brush_app):
    win = brush_app.dm_window
    win.action_brush.trigger()
    mouse(win.view, "move", 200, 150, Qt.MouseButton.NoButton)
    preview = brush_app.dm_renderer.brush_preview
    assert preview.isVisible() and preview.scene() is brush_app.dm_renderer.scene
    assert preview.rect().width() == pytest.approx(50)
    mouse(win.view, "move", 210, 150, Qt.MouseButton.NoButton, Qt.KeyboardModifier.ShiftModifier)
    assert preview.pen().color().name() == "#e02020"  # rot beim Zudecken
    for item in brush_app.player_renderer.scene.items():
        assert item is not preview
        assert type(item).__name__ in {
            "TokenClipLayer",  # F8: Zuschnitt-Ebene, zeichnet nichts
            "PlayerFadeItem",  # 25c: Überblendung, nur Bildpunkte der alten Stufe
            "CoverFadeItem",  # 25c: Fog-Fläche, blendet nach "zugedeckt" aus
            "PlayerTileItem",
            "PlayerTokenItem",
            "PlayerTokenImageItem",
            "FogItem",
        }


def test_map_switch_and_calibration_end_brush(brush_app, tmp_path):
    win = brush_app.dm_window
    win.action_brush.trigger()
    win.start_calibration()
    assert not win.view.brushing and win.view.picking
    QTest.keyClick(win.view, Qt.Key.Key_Escape)
    win.action_brush.trigger()
    brush_app.open_map(write_map(tmp_path, "neu.png"))
    assert not win.view.brushing and not win.action_brush.isChecked()
    assert not win.action_brush.isEnabled()  # neue Karte ohne Grid


def test_hidden_token_stays_hidden_in_revealed_area(brush_app):
    brush_app.scene.add_token(Token(SECRET, 200, 150, "#123456", visible_to_players=False))
    win = brush_app.dm_window
    win.action_brush.trigger()
    brush_stroke(win.view, [(180, 150), (220, 150)])
    assert not brush_app.scene.fog.is_covered(200, 150)
    assert SECRET not in brush_app.player_renderer.items


def test_long_stroke_on_large_map_is_fast(qapp, tmp_path):
    import time

    from dnd_tool.core.grid import Grid

    path = write_map(tmp_path, "gross.png", size=(6000, 6000))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, 100))
    a.dm_window.refresh_actions()
    a.dm_window.set_brush_size(2.0)
    a.dm_window.start_brush()
    start = time.perf_counter()
    a.dm_window._on_brush_stroke(500, 500, False, True)
    for i in range(1, 41):
        a.dm_window._on_brush_stroke(500 + 100 * i, 500 + 50 * i, False, False)
    per_point = (time.perf_counter() - start) * 1000 / 41
    print(f"Pinselstrich 6000 × 6000: {per_point:.1f} ms pro Mausbewegung")
    assert per_point < 50  # vor dem Zusammenfassen der Tupfer: 44 ms
    a.player_window.close()


# --- Fehler aus dem Praxischeck 7b2: Pinsel-Schalter nach dem Kalibrieren grau ---


def test_brush_enabled_after_real_calibration(shown_app, monkeypatch):
    """Echter Weg über zwei Klicks und die Feldzahl, nicht über refresh_actions()."""
    win = shown_app.dm_window
    assert not win.action_brush.isEnabled()
    monkeypatch.setattr(win, "ask_cells_x", lambda: 3)
    win.action_grid.trigger()
    click_scene(win.view, 100, 50)
    click_scene(win.view, 400, 250)
    assert shown_app.scene.grid is not None
    assert win.action_brush.isEnabled()


def test_brush_enabled_after_grid_set_on_model(shown_app):
    """Jede Grid-Änderung am Modell aktualisiert die Schalter, ohne Extra-Aufruf."""
    from dnd_tool.core.grid import Grid

    win = shown_app.dm_window
    shown_app.scene.set_grid(Grid(0, 0, 50))
    assert win.action_brush.isEnabled()
    assert win.action_grid_dm.isEnabled() and win.action_grid_player.isEnabled()


def test_brush_enabled_after_loading_scene_with_grid(k7, tmp_path):
    k7.dm_window.action_save.trigger()
    k7.open_map(write_map(tmp_path, "neu.png"))
    assert not k7.dm_window.action_brush.isEnabled()
    k7.load("Hinterhalt")
    assert k7.dm_window.action_brush.isEnabled()


def test_old_scene_does_not_drive_buttons(shown_app, tmp_path):
    from dnd_tool.core.grid import Grid

    old = shown_app.scene
    shown_app.open_map(write_map(tmp_path, "neu.png"))
    old.set_grid(Grid(0, 0, 50))  # alte Szene: darf die Schalter nicht beeinflussen
    assert not shown_app.dm_window.action_brush.isEnabled()


# --- Warnung bei DM-Fassungen (Nachtrag K1, 2026-11-15) ---


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Cragmaw Hideout_DM.webp", True),
        ("The Sword Coast_DM.webp", True),
        ("DM_Karte.png", True),
        ("Karte DM Fassung.jpg", True),
        ("karte-dm.png", True),
        ("LMoP 2-04 Edermath Orchard 32x20.jpg", False),
        ("Admiral.png", False),
        ("LMoP 1-02 Cragmaw Hideout Map.jpg", False),
        ("DMZ.png", False),
    ],
)
def test_looks_like_dm_version(name, expected):
    from dnd_tool.storage.maps import looks_like_dm_version

    assert looks_like_dm_version(Path(name)) is expected


def test_dm_version_cancel_keeps_scene(app, tmp_path, monkeypatch):
    path = write_map(tmp_path, "Hoehle_DM.png")
    asked = []
    monkeypatch.setattr(
        app.dm_window, "ask_open_dm_version", lambda name: asked.append(name) or False
    )
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: pytest.fail("erst nach Warnung"))
    old = app.scene
    open_via_dialog(app, monkeypatch, path)
    assert asked == ["Hoehle_DM.png"]
    assert app.scene is old


def test_dm_version_open_anyway(app, tmp_path, monkeypatch):
    path = write_map(tmp_path, "Hoehle_DM.png")
    monkeypatch.setattr(app.dm_window, "ask_open_dm_version", lambda name: True)
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.DISCARD)
    open_via_dialog(app, monkeypatch, path)
    assert app.map_path == path
    assert app.player_renderer.covered  # wie jede neue Karte zugedeckt (E-040)


def test_normal_map_no_dm_warning(app, tmp_path, monkeypatch):
    monkeypatch.setattr(app.dm_window, "ask_open_dm_version", lambda n: pytest.fail("Warnung"))
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.DISCARD)
    open_via_dialog(app, monkeypatch, write_map(tmp_path, "LMoP 2-04 Edermath Orchard.png"))
    assert app.map_path.name == "LMoP 2-04 Edermath Orchard.png"


def test_dm_warning_dialog_defaults_to_cancel(app, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    seen = {}

    def fake_exec(box):
        seen["default"] = box.defaultButton().text()
        seen["escape"] = box.escapeButton().text()
        seen["text"] = box.text()
        return 0

    monkeypatch.setattr(QMessageBox, "exec", fake_exec)
    assert app.dm_window.ask_open_dm_version("X_DM.png") is False
    assert seen["default"] == "Abbrechen" and seen["escape"] == "Abbrechen"
    assert "DM-Fassung" in seen["text"]


def test_dm_warning_when_relocating_map_on_load(k7, monkeypatch, tmp_path):
    k7.dm_window.action_save.trigger()
    k7.map_path.unlink()
    dm_copy = write_map(tmp_path, "karte_DM.png", size=(400, 300))
    monkeypatch.setattr(k7.dm_window, "ask_map_location", lambda name: dm_copy)
    monkeypatch.setattr(k7.dm_window, "ask_open_dm_version", lambda name: False)
    old = k7.scene
    with pytest.raises(ValueError, match="abgebrochen"):
        k7.load("Hinterhalt")
    assert k7.scene is old


@pytest.mark.parametrize("path", sorted((SRC / "ui_dm").glob("*.py")), ids=lambda p: p.name)
def test_ui_dm_depends_only_on_core_and_ui_common(path: Path):
    """Modultabelle: ui_dm hängt von core und PySide6 ab, gemeinsam genutzt ui_common (E-038)."""
    for name in imported_modules(path):
        if name.startswith("dnd_tool"):
            assert name.startswith(("dnd_tool.core", "dnd_tool.ui_common", "dnd_tool.ui_dm")), (
                f"{path.name}: {name}"
            )


# --- Start ohne Kartenpfad: Dialog (Entscheidung Emil, 2026-11-15) ---


def start_with(answers, args=(), confirm=lambda name: True):
    from dnd_tool.app import start_app

    asked, errors, dm = [], [], []
    queue = list(answers)

    def ask_map():
        asked.append(1)
        return queue.pop(0) if queue else None

    def confirm_dm(name):
        dm.append(name)
        return confirm(name)

    app = start_app(list(args), ask_map, confirm_dm, errors.append)
    return app, asked, errors, dm


def test_start_with_path_argument_asks_nothing(map_path):
    a, asked, errors, _ = start_with([], args=[str(map_path)])
    assert a is not None and a.map_path == map_path
    assert asked == [] and errors == []
    a.player_window.close()


def test_start_without_path_opens_dialog(map_path):
    a, asked, _, _ = start_with([map_path])
    assert a is not None and a.map_path == map_path and asked == [1]
    a.player_window.close()


def test_start_cancelled_returns_none_without_crash():
    a, asked, errors, _ = start_with([])
    assert a is None and asked == [1] and errors == []


def test_start_dm_version_warns_and_asks_again(tmp_path, map_path):
    dm_file = write_map(tmp_path, "Hoehle_DM.png")
    a, asked, _, dm = start_with([dm_file, map_path], confirm=lambda name: False)
    assert dm == ["Hoehle_DM.png"]
    assert a is not None and a.map_path == map_path and len(asked) == 2
    a.player_window.close()


def test_start_unreadable_file_reports_and_asks_again(tmp_path, map_path):
    bad = tmp_path / "kaputt.png"
    bad.write_bytes(b"kein Bild")
    a, asked, errors, _ = start_with([bad, map_path])
    assert len(errors) == 1 and "kaputt.png" in errors[0]
    assert a is not None and a.map_path == map_path
    a.player_window.close()


def test_start_bad_argument_falls_back_to_dialog(tmp_path, map_path):
    a, asked, errors, _ = start_with([map_path], args=[str(tmp_path / "fehlt.png")])
    assert len(errors) == 1 and asked == [1]
    assert a.map_path == map_path
    a.player_window.close()


def test_main_returns_zero_when_start_cancelled(monkeypatch):
    import dnd_tool.app as app_module

    monkeypatch.setattr(app_module, "ask_start_map", lambda start, suffixes: None)
    assert app_module.main([]) == 0


# --- Einheit 10: Duplizieren über das Menü (T7) ---


def test_duplicate_via_menu(app):
    calibrated(app)
    app.dm_window.action_reveal.trigger()
    before = set(app.scene.tokens)
    find_action(app.dm_window.token_menu("blue"), "Duplizieren").trigger()
    (new_id,) = set(app.scene.tokens) - before
    assert not app.scene.tokens[new_id].visible_to_players
    assert new_id in app.dm_renderer.items
    before = set(app.scene.tokens)
    find_action(app.dm_window.token_menu("red"), "Duplizieren").trigger()  # sichtbares Original
    (copy_of_visible,) = set(app.scene.tokens) - before
    assert not app.scene.tokens[copy_of_visible].visible_to_players
    assert copy_of_visible not in app.player_renderer.items
    assert new_id not in app.player_renderer.items
    assert "versteckt" in app.dm_window.statusBar().currentMessage()
