"""Tests für Einheit 33b: Lichtquellen im DM-Fenster (F6, E-116 bis E-119)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog, QDialogButtonBox  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.ui_dm.renderer import (  # noqa: E402
    LIGHT_INACTIVE_COLOR,
    DmLightItem,
)
from dnd_tool.ui_dm.window import LightValuesDialog  # noqa: E402

CELL = 40.0


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def app(qapp, tmp_path):
    image = QImage(600, 400, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, CELL))
    a.scene.set_ambient_light("dunkel")
    a.scene.set_auto_vision(True)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def titles(menu):
    return [action.text() for action in menu.actions()]


def submenu(menu, title):
    return next(action.menu() for action in menu.actions() if action.text() == title)


def flush():
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


# --- Anzeige ---


def test_free_light_symbol_and_ranges(app):
    light_id = app.dm_window.set_light("torch", 300, 200)
    renderer = app.dm_renderer
    item = renderer.light_items[light_id]
    assert (item.pos().x(), item.pos().y()) == (300, 200)
    assert item.rect().width() == pytest.approx(CELL * 0.25)
    assert "Fackel" in item.toolTip() and "20 / 20" in item.toolTip()
    assert not renderer.light_ranges["bright"].path().isEmpty()
    assert not renderer.light_ranges["dim"].path().isEmpty()
    for path_item in renderer.light_ranges.values():
        assert path_item.acceptedMouseButtons() == Qt.MouseButton.NoButton  # Kreise ohne Maus


def test_carried_light_has_no_symbol_but_ranges(app):
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    app.dm_window.carry_light("m", "lamp")
    assert app.dm_renderer.light_items == {}
    assert not app.dm_renderer.light_ranges["dim"].path().isEmpty()


def test_inactive_light_grey_with_reason(app):
    app.scene.set_walls([Wall("w", 100, 200, 500, 200)])
    light_id = app.dm_window.set_light("torch", 300, 200)
    item = app.dm_renderer.light_items[light_id]
    assert item.brush().color() == QColor(LIGHT_INACTIVE_COLOR)
    assert "an Wand" in item.toolTip()
    assert app.dm_renderer.light_ranges["bright"].path().isEmpty()
    assert not app.dm_renderer.light_ranges["bright_off"].path().isEmpty()
    app.scene.move_light(light_id, 300, 300)
    assert item.brush().color() != QColor(LIGHT_INACTIVE_COLOR)
    app.scene.set_light_on(light_id, False)
    assert item.brush().color() == QColor(LIGHT_INACTIVE_COLOR) and "aus" in item.toolTip()


def test_player_window_has_no_light_items(app):
    app.dm_window.set_light("torch", 300, 200)
    app.scene.release_to_players()
    QApplication.processEvents()
    for item in app.player_renderer.scene.items():
        assert not isinstance(item, DmLightItem)
        assert "Fackel" not in item.toolTip()


# --- Knopf und Hinweise ---


def test_toggle_hides_and_disables_and_new_light_turns_on(app):
    window = app.dm_window
    light_id = window.set_light("torch", 300, 200)
    window.action_lights.setChecked(False)
    item = app.dm_renderer.light_items[light_id]
    assert not item.isVisible() and app.dm_renderer.light_at(300, 200) is None
    assert not app.dm_renderer.light_ranges["dim"].isVisible()
    point = window.view.mapFromScene(300, 200)
    assert not window.view._token_at(point)  # unsichtbar: nicht klickbar, auch nicht für Türen
    window.set_light("candle", 100, 100)
    assert window.action_lights.isChecked() and item.isVisible()


def test_hints_when_light_does_nothing(app):
    window = app.dm_window
    app.scene.set_ambient_light("hell")
    window.set_light("torch", 300, 200)
    assert "dämmrig oder dunkel" in window.statusBar().currentMessage()
    app.scene.set_ambient_light("dunkel")
    app.scene.set_auto_vision(False)
    window.set_light("torch", 200, 200)
    assert "automatischer Sicht" in window.statusBar().currentMessage()


# --- Vorrang ---


def test_token_has_priority_and_menu_lists_lights_below(app):
    window = app.dm_window
    light_id = window.set_light("torch", 300, 220)
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    QApplication.processEvents()
    assert app.dm_renderer.items["m"].zValue() > app.dm_renderer.light_items[light_id].zValue()
    menu = window.context_menu(300, 220, "m")
    assert "Licht hier: Fackel" in titles(menu)
    sub = submenu(menu, "Licht hier: Fackel")
    assert titles(sub) == ["Licht an", "Lichtwerte …", "Löschen"]
    next(a for a in sub.actions() if a.text() == "Licht an").trigger()
    assert not app.scene.lights[light_id].on


def test_light_symbol_has_priority_over_door(app):
    window = app.dm_window
    app.scene.set_walls([Wall("d", 300, 100, 300, 300, DOOR, False)])
    window.set_light("torch", 303, 200)  # Symbol über der Tür, 3 px daneben
    point = window.view.mapFromScene(303, 200)
    assert window.view._token_at(point)  # Klick schaltet keine Tür
    assert window.context_menu(303, 200, None).actions()[0].text() == "Licht an"


# --- Ziehen ---


def test_drag_light_jumps_on_release(app):
    window = app.dm_window
    app.scene.add_token(Token("p", 100, 220, "#d03030", True, gives_vision=True))
    app.scene.set_token_sight("p", None, 0)
    light_id = window.set_light("torch", 200, 220)
    renderer = app.dm_renderer
    before = app.scene.vision.mask.copy()
    renderer.light_drag_started(light_id)
    renderer.light_items[light_id].setPos(450, 300)
    assert (app.scene.lights[light_id].x, app.scene.lights[light_id].y) == (450, 300)
    assert (app.scene.vision.mask == before).all()  # Licht noch an der Startposition
    renderer.light_drag_finished()
    assert not (app.scene.vision.mask == before).all()


def test_drag_ends_on_mode_change_and_clamps(app):
    window = app.dm_window
    light_id = window.set_light("torch", 200, 220)
    renderer = app.dm_renderer
    renderer.light_drag_started(light_id)
    renderer.light_items[light_id].setPos(-50, 9999)
    assert (app.scene.lights[light_id].x, app.scene.lights[light_id].y) == (2.0, 398.0)
    window.start_brush()  # Moduswechsel
    assert app.scene.light_moving is None and renderer.light_dragging is None


def test_drag_ends_on_scene_change(app, tmp_path):
    light_id = app.dm_window.set_light("torch", 200, 220)
    old_scene = app.scene
    app.dm_renderer.light_drag_started(light_id)
    image = QImage(300, 200, QImage.Format.Format_RGB32)
    image.fill(QColor("green"))
    other = tmp_path / "andere.png"
    image.save(str(other))
    app.open_map(other)
    assert old_scene.light_moving is None


# --- Menüs ---


def test_map_menu_sets_light(app):
    menu = app.dm_window.map_menu(150, 120)
    sub = submenu(menu, "Licht hier setzen")
    assert titles(sub) == [
        "Kerze (5 / 5 Fuß)",
        "Lampe (15 / 30 Fuß)",
        "Laterne mit Kapuze (30 / 30 Fuß)",
        "Laterne, Kapuze unten (0 / 5 Fuß)",
        "Fackel (20 / 20 Fuß)",
    ]
    app.dm_window.action_lights.setChecked(False)
    sub.actions()[4].trigger()
    light = next(iter(app.scene.lights.values()))
    assert (light.kind, light.x, light.y) == ("torch", 150, 120)
    assert app.dm_window.action_lights.isChecked()


def test_token_menu_carry_replace_with_question(app, monkeypatch):
    window = app.dm_window
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    carry = submenu(window.token_menu("m"), "Licht tragen")
    carry.actions()[0].trigger()  # Kerze
    assert app.scene.carried_light("m").kind == "candle"
    asked = []
    monkeypatch.setattr(window, "ask_replace_light", lambda: asked.append(1) or False)
    submenu(window.token_menu("m"), "Licht tragen").actions()[4].trigger()
    assert asked and app.scene.carried_light("m").kind == "candle"  # Nein: bleibt
    monkeypatch.setattr(window, "ask_replace_light", lambda: True)
    submenu(window.token_menu("m"), "Licht tragen").actions()[4].trigger()
    assert app.scene.carried_light("m").kind == "torch" and len(app.scene.lights) == 1


def test_token_menu_carried_light_entries(app):
    window = app.dm_window
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    window.carry_light("m", "torch")
    menu = window.token_menu("m")
    for title in ("Licht an", "Lichtwerte …", "Licht abnehmen", "Licht ablegen"):
        assert title in titles(menu)
    next(a for a in menu.actions() if a.text() == "Licht ablegen").trigger()
    light = next(iter(app.scene.lights.values()))
    assert light.token_id is None
    menu = window.token_menu("m")
    assert "Licht abnehmen" not in titles(menu)
    window.carry_light("m", "candle")
    next(a for a in window.token_menu("m").actions() if a.text() == "Licht abnehmen").trigger()
    assert app.scene.carried_light("m") is None and len(app.scene.lights) == 1


def test_no_light_entries_without_grid(qapp, tmp_path):
    image = QImage(200, 100, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "k.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.add_token(Token("m", 50, 50, "#202020", True))
    assert "Licht tragen" not in titles(a.dm_window.token_menu("m"))
    a.player_window.close()
    a.dm_window.hide()


def test_light_menu_and_values_dialog(app, monkeypatch):
    window = app.dm_window
    light_id = window.set_light("torch", 300, 200)
    menu = window.context_menu(300, 200, None)
    assert titles(menu) == ["Licht an", "Lichtwerte …", "Löschen"]
    monkeypatch.setattr(window, "ask_light_values", lambda b, d: (30, 10))
    next(a for a in menu.actions() if a.text() == "Lichtwerte …").trigger()
    light = app.scene.lights[light_id]
    assert (light.bright, light.dim) == (30, 10)
    monkeypatch.setattr(window, "ask_light_values", lambda b, d: None)  # Abbrechen
    window.edit_light_values(light_id)
    assert (light.bright, light.dim) == (30, 10)
    next(a for a in window.light_menu(light_id).actions() if a.text() == "Löschen").trigger()
    assert light_id not in app.scene.lights and light_id not in app.dm_renderer.light_items


def test_values_dialog(qapp):
    dialog = LightValuesDialog(None, 20, 20)
    ok = dialog.buttons.button(QDialogButtonBox.StandardButton.Ok)
    assert dialog.bright_box.maximum() == 120 and dialog.bright_box.singleStep() == 5
    assert ok.isEnabled() and dialog.values() == (20, 20)
    dialog.bright_box.setValue(0)
    dialog.dim_box.setValue(0)
    assert not ok.isEnabled()  # 0/0 unzulässig (E-117)
    dialog.dim_box.setValue(7)  # eingetippt: auf 5er-Schritt gerundet
    assert dialog.values() == (0, 5) and ok.isEnabled()


def test_values_dialog_removed_after_close(app, monkeypatch):
    window = app.dm_window
    monkeypatch.setattr(LightValuesDialog, "exec", lambda self: QDialog.DialogCode.Rejected)
    assert window.ask_light_values(20, 20) is None
    flush()
    assert not window.findChildren(LightValuesDialog)


def test_context_menu_routes_to_light_menu_only_when_visible(app):
    window = app.dm_window
    window.set_light("torch", 300, 200)
    window.action_lights.setChecked(False)
    menu = window.context_menu(300, 200, None)
    assert "Licht hier setzen" in titles(menu)  # Kartenmenü, Symbol ist aus
