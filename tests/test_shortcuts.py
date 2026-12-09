"""Tests für das Kürzelsystem (Einheit 16, B2, E-052), offscreen."""

import os
from html import escape

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QAction, QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import Token  # noqa: E402
from dnd_tool.ui_dm import window as window_module  # noqa: E402
from dnd_tool.ui_dm.shortcuts import (  # noqa: E402
    BY_NAME,
    SHORTCUTS,
    display,
    keys_text,
    normalized,
    overview_rows,
)
from dnd_tool.ui_dm.window import SHOW_HINT, ShortcutsDialog  # noqa: E402

K = Qt.Key
NO = Qt.KeyboardModifier.NoModifier
SHIFT = Qt.KeyboardModifier.ShiftModifier
CTRL = Qt.KeyboardModifier.ControlModifier
CTRL_SHIFT = CTRL | SHIFT
CELL = 50


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def make_app(tmp_path, grid=True):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    if grid:
        a.scene.set_grid(Grid(0, 0, CELL))
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(200, 150)
    # Feldmitten bei Grid(0, 0, 50): 25, 75, 125, ...
    a.scene.add_token(Token("red", 75, 75, "#d03030", True, CELL))
    a.scene.add_token(Token("blue", 175, 75, "#3050d0", False, CELL))
    return a


@pytest.fixture
def app(qapp, tmp_path, monkeypatch):
    a = make_app(tmp_path)
    # Dialoge ersetzen, sonst hängt der Testlauf
    win = a.dm_window
    monkeypatch.setattr(win, "ask_scene_name", lambda suggestion: None)
    monkeypatch.setattr(win, "choose_scene", lambda names: None)
    monkeypatch.setattr(win, "show_error", lambda title, message: None)
    monkeypatch.setattr(win, "ask_notes", lambda current: pytest.fail("Dialog ohne Ersatz"))
    monkeypatch.setattr(
        window_module.QFileDialog, "getOpenFileName", staticmethod(lambda *a, **k: ("", ""))
    )
    monkeypatch.setattr(ShortcutsDialog, "exec", lambda self: pytest.fail("Dialog ohne Ersatz"))
    yield a
    a.player_window.close()
    a.dm_window.hide()


def press(win, key, modifiers=NO):
    win.activateWindow()
    QApplication.processEvents()
    QTest.keyClick(win.view, key, modifiers)


def select(app, *ids):
    for item in app.dm_renderer.items.values():
        item.setSelected(item.token_id in ids)


def pos(app, token_id):
    t = app.scene.tokens[token_id]
    return (t.x, t.y)


def view_center(win):
    c = win.view.mapToScene(win.view.viewport().rect().center())
    return (c.x(), c.y())


# --- Liste ---


def test_no_duplicate_keys():
    keys = [normalized(k) for s in SHORTCUTS for k in s.all_keys]
    assert all(keys), "jede Taste muss Qt bekannt sein"
    duplicates = {k for k in keys if keys.count(k) > 1}
    assert not duplicates


def test_names_unique_and_display_german():
    assert len(BY_NAME) == len(SHORTCUTS)
    assert display("Ctrl+Shift+Return") == "Strg+Umschalt+Eingabe"
    assert display("Shift++") == "Umschalt+Plus"
    assert display("Del") == "Entf"
    assert keys_text("brush_smaller") == "[ / Bild ab"


def test_players_affecting_keys_need_ctrl_shift():
    """Grundsatz E-052: zeigen oder verdecken nur mit Strg+Umschalt."""
    for name in ("toggle_visibility", "reveal_all", "cover_all", "release"):
        for key in BY_NAME[name].all_keys:
            assert normalized(key).startswith("Ctrl+Shift+"), name


def test_every_shortcut_is_bound(app):
    win = app.dm_window
    expected = {s.name for s in SHORTCUTS if not s.in_view}
    assert set(win.shortcut_actions) == expected
    assert set(win._shortcut_handlers()) == expected
    for name, action in win.shortcut_actions.items():
        bound = [normalized(k.toString()) for k in action.shortcuts()]
        assert bound == [normalized(k) for k in BY_NAME[name].all_keys]
        assert action.shortcutContext() == Qt.ShortcutContext.WindowShortcut


def test_buttons_show_shortcut_in_tooltip(app):
    """Nachtrag B2: Beim Hovern zeigt jeder Knopf mit Kürzel sein Kürzel."""
    win = app.dm_window
    for shortcut in SHORTCUTS:
        if shortcut.target is None:
            continue
        target = getattr(win, shortcut.target)
        widget = win.toolbar.widgetForAction(target) if isinstance(target, QAction) else target
        assert widget is not None, shortcut.target
        for key in shortcut.keys:
            assert display(key) in widget.toolTip(), (shortcut.name, widget.toolTip())
    assert win.toolbar.widgetForAction(win.action_toggle).toolTip() == (
        "Sichtbarkeit umschalten (Strg+Umschalt+H)"
    )


def test_status_hint_names_new_key(app):
    assert SHOW_HINT == "Rechtsklick oder Strg+Umschalt+H zum Zeigen"
    app.dm_window.duplicate_token("red")
    assert "Strg+Umschalt+H" in app.dm_window.statusBar().currentMessage()


# --- Wirkung ---


def test_button_shortcuts_trigger_their_buttons(app):
    """Jedes Kürzel mit Knopf löst genau dann den Knopf aus, wenn er nutzbar ist."""
    win = app.dm_window
    app.scene.players_released = False
    win.refresh_actions()
    for shortcut in SHORTCUTS:
        target = getattr(win, shortcut.target) if shortcut.target else None
        if not isinstance(target, QAction):
            continue
        fired = []
        target.triggered.connect(lambda *_, f=fired: f.append(True))
        enabled = target.isEnabled()
        assert win.run_shortcut(shortcut.name)
        assert fired == ([True] if enabled else []), shortcut.name
        if win.view.picking:
            press(win, K.Key_Escape)
        if win.view.brushing:
            win.stop_brush()
        if win.view.tool is not None:  # Wand-Werkzeuge (W1b)
            win.stop_wall_tool()
    # Strg+Umschalt+Eingabe hat freigegeben, danach war Strg+Umschalt+P nutzbar und hat
    # wieder ausgeblendet (Plan 55, Reihenfolge in SHORTCUTS)
    assert not app.scene.players_released


def test_real_keys_reach_actions(app):
    win = app.dm_window
    shown = app.dm_renderer.grid_shown
    press(win, K.Key_G)
    assert app.dm_renderer.grid_shown is not shown
    assert win.action_grid_dm.isChecked() is not shown
    assert not app.scene.player_grid_visible  # G schaltet nur das DM-Grid
    press(win, K.Key_G, SHIFT)
    assert app.scene.player_grid_visible
    press(win, K.Key_A, CTRL_SHIFT)
    assert app.scene.fog.all_revealed
    press(win, K.Key_V, CTRL_SHIFT)
    assert app.scene.fog.all_covered
    press(win, K.Key_Z, CTRL)
    assert app.scene.fog.all_revealed  # Strg+Z nimmt das Zudecken zurück


def test_h_alone_does_nothing(app):
    select(app, "red")
    press(app.dm_window, K.Key_H)
    assert app.scene.tokens["red"].visible_to_players
    press(app.dm_window, K.Key_H, CTRL_SHIFT)
    assert not app.scene.tokens["red"].visible_to_players


def test_ctrl_d_duplicates_selected_hidden(app):
    select(app, "red", "blue")
    press(app.dm_window, K.Key_D, CTRL)
    assert len(app.scene.tokens) == 4
    copies = [t for i, t in app.scene.tokens.items() if i not in ("red", "blue")]
    assert all(not t.visible_to_players for t in copies)


def test_n_edits_note_of_single_token(app, monkeypatch):
    win = app.dm_window
    monkeypatch.setattr(win, "ask_notes", lambda current: "Boss")
    select(app, "red")
    press(win, K.Key_N)
    assert app.scene.tokens["red"].notes == "Boss"
    select(app, "red", "blue")
    monkeypatch.setattr(win, "ask_notes", lambda current: pytest.fail("nur bei einem Token"))
    press(win, K.Key_N)
    assert "genau ein Token" in win.statusBar().currentMessage()
    select(app)
    press(win, K.Key_N)


def test_arrows_move_selected_one_cell(app):
    win = app.dm_window
    select(app, "red")
    press(win, K.Key_Right)
    assert app.dm_renderer.gliding  # Gleiten wie beim Ziehen (T5)
    app.dm_renderer.finish_glide()
    assert pos(app, "red") == (125, 75)
    press(win, K.Key_Down)
    press(win, K.Key_Down)  # schnelles Nachdrücken: vom Zielfeld aus weiter
    app.dm_renderer.finish_glide()
    assert pos(app, "red") == (125, 175)
    press(win, K.Key_Left)
    press(win, K.Key_Up)
    app.dm_renderer.finish_glide()
    assert pos(app, "red") == (75, 125)
    assert pos(app, "blue") == (175, 75)  # nicht markiert


def test_arrows_move_group_and_stop_at_map_edge(app):
    win = app.dm_window
    select(app, "red", "blue")
    press(win, K.Key_Left)
    app.dm_renderer.finish_glide()
    assert pos(app, "red") == (25, 75) and pos(app, "blue") == (125, 75)
    press(win, K.Key_Left)  # red stünde außerhalb: die Gruppe bleibt stehen
    app.dm_renderer.finish_glide()
    assert pos(app, "red") == (25, 75) and pos(app, "blue") == (125, 75)


def test_arrows_without_selection_do_nothing(app):
    """Variante b (E-052): keine Wirkung, auch die Ansicht bleibt stehen."""
    win = app.dm_window
    win.view.scale(3, 3)  # hineingezoomt, damit Verschieben möglich wäre
    win.view.centerOn(200, 150)
    select(app)
    before = view_center(win)
    for key in (K.Key_Left, K.Key_Right, K.Key_Up, K.Key_Down, K.Key_PageUp, K.Key_PageDown):
        press(win, key)
    assert view_center(win) == pytest.approx(before)
    assert pos(app, "red") == (75, 75) and pos(app, "blue") == (175, 75)


def test_arrows_without_grid_do_nothing(qapp, tmp_path):
    a = make_app(tmp_path, grid=False)
    try:
        select(a, "red")
        press(a.dm_window, K.Key_Right)
        assert not a.dm_renderer.gliding
        assert pos(a, "red") == (75, 75)
    finally:
        a.player_window.close()
        a.dm_window.hide()


def test_brush_keys(app):
    win = app.dm_window
    press(win, K.Key_F)
    assert win.view.brushing
    press(win, K.Key_BracketLeft)
    assert win.brush_size == 0.5
    press(win, K.Key_BracketLeft)
    assert win.brush_size == 0.5  # kleinste Größe
    press(win, K.Key_PageUp)
    press(win, K.Key_BracketRight)
    press(win, K.Key_BracketRight)
    press(win, K.Key_BracketRight)
    assert win.brush_size == 4.0
    press(win, K.Key_PageDown)
    assert win.brush_size == 2.0
    assert win.brush_size_button.text() == "Pinsel: 2 Felder"
    press(win, K.Key_F)
    assert not win.view.brushing


def test_dm_zoom_keys(app):
    win = app.dm_window
    target = app.camera.target
    zoom = win.view.zoom()
    center = view_center(win)
    press(win, K.Key_Plus)
    assert win.view.zoom() > zoom
    assert view_center(win) == pytest.approx(center, abs=1)  # um die Mitte, nicht die Maus
    press(win, K.Key_Minus)
    press(win, K.Key_Minus)
    assert win.view.zoom() < zoom
    assert app.camera.target == target  # Spieler unverändert


def test_player_zoom_keys_with_german_layout(app):
    win = app.dm_window
    zoom = win.view.zoom()
    width = app.camera.target[2]
    press(win, K.Key_Plus, SHIFT)
    assert app.camera.target[2] < width
    # Deutsche Tastatur: Umschalt+Plus kommt als "*", Umschalt+Minus als "_"
    narrower = app.camera.target[2]
    press(win, K.Key_Asterisk, SHIFT)
    assert app.camera.target[2] < narrower
    press(win, K.Key_Underscore, SHIFT)
    press(win, K.Key_Minus, SHIFT)
    assert app.camera.target[2] == pytest.approx(width)
    assert win.view.zoom() == pytest.approx(zoom)  # DM unverändert


def test_player_keys(app):
    win = app.dm_window
    app.camera.zoom(4)
    win.view.centerOn(300, 200)
    press(win, K.Key_S)
    x, y, w, h = app.camera.target
    assert (x + w / 2, y + h / 2) == pytest.approx(view_center(win), abs=3)
    press(win, K.Key_S, SHIFT)
    assert app.camera.target == pytest.approx((0, 0, 400, 300))


def test_f1_shows_overview(app, monkeypatch):
    shown = []
    monkeypatch.setattr(ShortcutsDialog, "exec", lambda self: shown.append(self.label.text()))
    press(app.dm_window, K.Key_F1)
    assert len(shown) == 1
    for group, keys, description in overview_rows():
        assert group in shown[0]
        assert escape(keys) in shown[0]
        assert escape(description) in shown[0]
    assert "Strg+Umschalt+H" in shown[0] and "Pfeil links" in shown[0]


# --- Modi ---


def test_brush_mode_allows_only_brush_keys(app, monkeypatch):
    win = app.dm_window
    select(app, "red")
    win.start_brush()
    target = app.camera.target
    zoom = win.view.zoom()
    press(win, K.Key_H, CTRL_SHIFT)
    press(win, K.Key_Delete)
    press(win, K.Key_D, CTRL)
    press(win, K.Key_Right)
    press(win, K.Key_A, CTRL_SHIFT)
    press(win, K.Key_G)
    press(win, K.Key_K)
    press(win, K.Key_S, SHIFT)
    press(win, K.Key_Plus, SHIFT)
    assert app.scene.tokens["red"].visible_to_players
    assert len(app.scene.tokens) == 2
    assert pos(app, "red") == (75, 75) and not app.dm_renderer.gliding
    assert app.scene.fog.all_covered
    assert app.dm_renderer.grid_shown is win.action_grid_dm.isChecked()
    assert not win.view.picking
    assert app.camera.target == target  # Spieler-Kamera im Modus gesperrt (B2)
    # erlaubt: Größe, Zoom DM, Hilfe, F beendet
    press(win, K.Key_BracketRight)
    assert win.brush_size == 2.0
    press(win, K.Key_Plus)
    assert win.view.zoom() > zoom
    shown = []
    monkeypatch.setattr(ShortcutsDialog, "exec", lambda self: shown.append(True))
    press(win, K.Key_F1)
    assert shown == [True]
    press(win, K.Key_F)
    assert not win.view.brushing


def test_pick_mode_allows_only_zoom_help_escape(app, monkeypatch):
    win = app.dm_window
    win.start_calibration()
    zoom = win.view.zoom()
    press(win, K.Key_F)
    press(win, K.Key_A, CTRL_SHIFT)
    press(win, K.Key_Z, CTRL)
    press(win, K.Key_G, SHIFT)
    assert not win.view.brushing and win.view.picking
    assert app.scene.fog.all_covered
    assert not app.scene.player_grid_visible
    press(win, K.Key_Plus)
    assert win.view.zoom() > zoom
    shown = []
    monkeypatch.setattr(ShortcutsDialog, "exec", lambda self: shown.append(True))
    press(win, K.Key_F1)
    assert shown == [True]
    press(win, K.Key_Escape)
    assert not win.view.picking


def test_run_shortcut_respects_modes(app):
    win = app.dm_window
    win.start_calibration()
    assert not win.run_shortcut("reveal_all")
    assert win.run_shortcut("dm_zoom_in")
    press(win, K.Key_Escape)
    assert win.run_shortcut("reveal_all")


def test_no_shortcut_for_save_as(app, monkeypatch):
    """Wunsch Emil (Abnahme M1b): Speichern unter nur über den Knopf."""
    win = app.dm_window
    monkeypatch.setattr(win, "ask_scene_name", lambda s: pytest.fail("Speichern unter"))
    press(win, K.Key_S, CTRL_SHIFT)
    assert "Ctrl+Shift+S" not in [normalized(k) for s in SHORTCUTS for k in s.all_keys]
    assert "(" not in win.toolbar.widgetForAction(win.action_save_as).toolTip()
