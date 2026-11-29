"""Tests für Einheit 36b (F6 Lichtbereiche im DM-Fenster, E-132 bis E-135)."""

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QKeyEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QGraphicsPixmapItem  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import LIGHT_AREA_CODES, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, WALL, Wall  # noqa: E402
from dnd_tool.ui_dm.light_area_tool import LightAreaTool  # noqa: E402
from dnd_tool.ui_dm.renderer import Z_AREA_PREVIEW, Z_FOG, Z_LIGHT_AREAS, Z_TOKENS  # noqa: E402
from dnd_tool.ui_dm.shortcuts import BY_NAME, LIGHT_AREA, NORMAL  # noqa: E402

CELL = 40.0


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def cave():
    return [
        Wall("w1", 200, 100, 200, 180, WALL),
        Wall("d", 200, 180, 200, 220, DOOR, True),
        Wall("w2", 200, 220, 200, 300, WALL),
        Wall("w3", 200, 100, 400, 100, WALL),
        Wall("w4", 400, 100, 400, 300, WALL),
        Wall("w5", 200, 300, 400, 300, WALL),
    ]


def unexpected_error(title, message):
    raise AssertionError(f"Unerwartete Meldung „{title}“: {message}")


@pytest.fixture
def app(qapp, tmp_path):
    image = QImage(600, 400, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, CELL))
    a.scene.set_walls(cave())
    a.dm_window.show_error = unexpected_error
    a.dm_window.refresh_actions()
    yield a
    a.player_window.close()
    a.dm_window.hide()


def start(app, level="dunkel"):
    window = app.dm_window
    window.set_light_area_level(level)
    assert window.run_shortcut("light_areas")
    tool = window.view.tool
    assert isinstance(tool, LightAreaTool) and window.mode() == LIGHT_AREA
    return window, tool


def click(tool, x, y):
    tool.press(x, y, False, 1.0)


def esc(window):
    window.view.keyPressEvent(QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Escape, Qt.NoModifier))


# --- Werkzeug, Kürzel, Knöpfe ---


def test_tool_shortcut_and_button(app):
    window = app.dm_window
    assert BY_NAME["light_areas"].keys == ("L",)
    assert "(L)" in window.toolbar.widgetForAction(window.action_light_areas).toolTip()
    window, _ = start(app)
    assert window.action_light_areas.isChecked()
    assert window.light_area_button.text() == "Stufe: dunkel"
    window.run_shortcut("light_areas")  # zweites L beendet
    assert window.view.tool is None and window.mode() == NORMAL
    assert not window.action_light_areas.isChecked()


def test_tool_needs_grid(app):
    app.scene.set_grid(None)
    app.dm_window.refresh_actions()
    assert not app.dm_window.action_light_areas.isEnabled()


def test_switch_to_wall_tool_unchecks(app):
    window, _ = start(app)
    window.action_walls_select.trigger()
    assert not window.action_light_areas.isChecked() and window.view.tool.mode != LIGHT_AREA


# --- Vorschau und Übernehmen ---


def test_preview_then_second_click_applies(app):
    window, tool = start(app)
    renderer = app.dm_renderer
    click(tool, 300, 200)
    assert renderer.area_preview_visible and tool.has_preview
    assert not app.scene.has_light_areas  # erst der zweite Klick übernimmt
    click(tool, 320, 220)  # in die Vorschau
    assert app.scene.light_areas[50, 75] == LIGHT_AREA_CODES["dunkel"]
    assert not renderer.area_preview_visible and not tool.has_preview
    assert "übernommen (dunkel)" in window.statusBar().currentMessage()


def test_real_mouse_events_through_view(app, capfd):
    """Livetest 36: Echte Mausereignisse durch die Kartenansicht (Drücken, Bewegen,
    Loslassen, Doppelklick), nicht nur direkte Aufrufe des Werkzeugs. Vorher meldete das
    Loslassen einen TypeError im Terminal."""
    window, tool = start(app)
    view = window.view
    window.show()
    QApplication.processEvents()
    pos = view.mapFromScene(QPointF(300, 200))
    QTest.mouseMove(view.viewport(), pos)
    QTest.mouseClick(
        view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, pos
    )
    assert tool.has_preview
    QTest.mouseClick(
        view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, pos
    )
    assert app.scene.light_areas[50, 75] == LIGHT_AREA_CODES["dunkel"]
    QTest.mouseDClick(
        view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, pos
    )
    QApplication.processEvents()
    assert "Traceback" not in capfd.readouterr().err


def test_tool_methods_match_wall_tool():
    """Gleiche Aufrufsignaturen wie das Wand-Werkzeug (die Ansicht ruft beide gleich auf)."""
    import inspect

    from dnd_tool.ui_dm.wall_tool import WallTool

    for name in ("press", "move", "release", "double_click", "finish"):
        mine = list(inspect.signature(getattr(LightAreaTool, name)).parameters)
        walls = list(inspect.signature(getattr(WallTool, name)).parameters)
        assert mine == walls, name


def test_click_beside_shows_new_preview(app):
    """N4, E-134: Ein Klick neben die Vorschau zeigt die Vorschau der neuen Stelle."""
    _, tool = start(app)
    click(tool, 300, 200)
    inside = tool._region.copy()
    click(tool, 100, 200)
    assert tool.has_preview and not (tool._region & inside).any()
    assert not app.scene.has_light_areas


def test_escape_discards_preview_then_ends_tool(app):
    window, tool = start(app)
    click(tool, 300, 200)
    esc(window)
    assert window.view.tool is tool and not tool.has_preview
    esc(window)
    assert window.view.tool is None and not window.action_light_areas.isChecked()


def test_level_choice_and_remove(app):
    window, tool = start(app, "hell")
    click(tool, 300, 200)
    click(tool, 300, 200)
    assert app.scene.light_areas[50, 75] == LIGHT_AREA_CODES["hell"]
    window.light_area_level_actions[None].trigger()
    assert tool.level is None and window.light_area_button.text().endswith("Grundhelligkeit")
    click(tool, 300, 200)
    click(tool, 300, 200)
    assert not app.scene.has_light_areas


def test_large_area_asks(app, monkeypatch):
    """N8: Füllt die Vorschau fast die ganze Karte, fragt der zweite Klick."""
    app.scene.set_walls([])
    window, tool = start(app)
    asked = []
    monkeypatch.setattr(window, "ask_large_area", lambda: asked.append(1) or False)
    tool._confirm_large = window.ask_large_area
    click(tool, 100, 100)
    assert "fast die ganze Karte" in tool.message
    click(tool, 100, 100)
    assert asked and not app.scene.has_light_areas and tool.has_preview
    monkeypatch.setattr(window, "ask_large_area", lambda: True)
    tool._confirm_large = window.ask_large_area
    click(tool, 100, 100)
    assert app.scene.has_light_areas


def test_preview_stale_after_wall_change(app):
    """M5: Nach einer Wandänderung verfällt die Vorschau, der Klick übernimmt nichts."""
    _, tool = start(app)
    click(tool, 300, 200)
    app.scene.set_walls([*cave(), Wall("x", 250, 100, 250, 300, WALL)])
    assert not tool.has_preview and not app.dm_renderer.area_preview_visible
    click(tool, 300, 200)  # neue Vorschau, nicht übernommen
    assert tool.has_preview and not app.scene.has_light_areas


def test_preview_stale_after_area_change(app):
    _, tool = start(app)
    click(tool, 300, 200)
    region = app.scene.area_region(100, 200)
    app.scene.apply_light_area(region, "hell")
    assert not tool.has_preview


# --- Strg+Z und Strg+Y (M3, E-134) ---


def test_undo_discards_preview_then_area_never_fog(app):
    window, tool = start(app)
    app.scene.reveal_all()  # ein Fog-Schritt im Verlauf
    assert app.scene.can_undo_fog
    fog_before = app.scene.fog.mask_copy()
    click(tool, 300, 200)
    click(tool, 300, 200)
    click(tool, 100, 200)  # offene Vorschau
    assert window.run_shortcut("undo_fog")
    assert not tool.has_preview and app.scene.has_light_areas  # erst die Vorschau weg
    assert window.run_shortcut("undo_fog")
    assert not app.scene.has_light_areas
    assert window.run_shortcut("undo_fog")  # nichts mehr: kein Fog-Schritt
    assert (app.scene.fog.mask_copy() == fog_before).all() and app.scene.can_undo_fog


def test_redo_without_effect_in_tool(app):
    window, tool = start(app)
    app.scene.reveal_all()
    assert app.scene.undo_fog()  # Strg+Y könnte das Aufdecken wiederherstellen
    fog_before = app.scene.fog.mask_copy()
    assert not window.run_shortcut("redo_fog")
    window.redo_pressed()  # auch direkt ohne Wirkung
    assert (app.scene.fog.mask_copy() == fog_before).all()


# --- Anzeige ---


def test_tint_layers_and_visibility(app):
    _, tool = start(app)
    renderer = app.dm_renderer
    click(tool, 300, 200)
    click(tool, 300, 200)
    QApplication.processEvents()
    areas_item = renderer._areas_item
    assert not areas_item.pixmap().isNull() and areas_item.isVisible()
    assert Z_LIGHT_AREAS < Z_TOKENS and Z_AREA_PREVIEW > Z_FOG  # M-g, N9
    app.dm_window.action_lights.setChecked(False)
    assert not areas_item.isVisible()
    click(tool, 100, 200)
    assert renderer.area_preview_visible  # Vorschau auch bei ausgeblendeten Lichtern


def test_player_window_never_shows_areas(app):
    player = app.player_renderer
    before = sorted(type(item).__name__ for item in player.scene.items())
    _, tool = start(app)
    click(tool, 300, 200)
    click(tool, 300, 200)
    QApplication.processEvents()
    after = sorted(type(item).__name__ for item in player.scene.items())
    assert after == before
    for item in player.scene.items():
        if isinstance(item, QGraphicsPixmapItem):
            assert item.zValue() not in (Z_LIGHT_AREAS, Z_AREA_PREVIEW)


# --- Speichern, Hinweise ---


def test_fill_marks_unsaved_and_saves_format4(app, tmp_path, monkeypatch):
    app.scene.mark_saved()
    _, tool = start(app)
    click(tool, 300, 200)
    click(tool, 300, 200)
    assert app.scene.has_unsaved_changes
    monkeypatch.setattr(app.dm_window, "ask_scene_name", lambda s: "Höhle")
    assert app.save_as()
    data = json.loads((tmp_path / "szenen" / "Höhle" / "scene.json").read_text(encoding="utf-8"))
    assert data["format"] == 4 and "light_areas" in data


def test_hint_without_auto_vision(app):
    window, tool = start(app)
    click(tool, 300, 200)
    click(tool, 300, 200)
    assert "automatischer Sicht" in window.statusBar().currentMessage()


def test_light_hint_uses_level_at_light(app):
    """M8: Licht im dunklen Bereich bei heller Grundhelligkeit wirkt, kein Hinweis
    "wirkt erst bei dämmrig oder dunkel"."""
    window = app.dm_window
    app.scene.set_auto_vision(True)
    app.scene.apply_light_area(app.scene.area_region(300, 200), "dunkel")
    window.set_light("torch", 300, 200)
    assert "wirkt erst" not in window.statusBar().currentMessage()
    window.set_light("torch", 100, 200)  # heller Außenbereich
    assert "wirkt erst" in window.statusBar().currentMessage()


def test_unlimited_hint_covers_all_levels(app):
    """M-E (Prüfung des Plans 36c): Der Hinweis prüft alle wirksamen Stufen. Helle
    Grundhelligkeit, dunkle Höhle: die Figur sieht dort unbegrenzt, Hinweis nach dem
    Übernehmen hinter dem Text des Übernehmens."""
    window, tool = start(app)
    app.scene.add_token(Token("p", 100, 200, "#d03030", True, gives_vision=True))
    app.scene.set_token_sight("p", None, None)
    click(tool, 300, 200)
    click(tool, 300, 200)
    message = window.statusBar().currentMessage()
    assert message.startswith("Lichtbereich übernommen (dunkel)")
    assert "Licht dunkel: 1 Spielerfigur(en) sehen hier unbegrenzt" in message
    assert app.scene.effective_light_levels() == ["dunkel", "hell"]


def test_unlimited_hint_on_ambient_change_with_areas(app):
    window = app.dm_window
    app.scene.add_token(Token("p", 100, 200, "#d03030", True, gives_vision=True))
    app.scene.set_token_sight("p", None, None)
    app.scene.apply_light_area(app.scene.area_region(300, 200), "hell")
    window.set_ambient_light("dunkel")  # außerhalb dunkel
    assert "Licht dunkel" in window.statusBar().currentMessage()


def test_unlimited_hint_after_undo(app):
    """N2 (Prüfung nach 36c): Strg+Z nimmt "zurück auf Grundhelligkeit" zurück, die dunkle
    Höhle kommt wieder, der Hinweis erscheint hinter dem Text des Zurücknehmens. Über ein
    echtes Tastenereignis Strg+Z in der Ansicht (N5 nach 36d: prüft auch die Belegung im
    Modus Lichtbereich, nicht nur den Handler)."""
    window, tool = start(app)
    app.scene.add_token(Token("p", 100, 200, "#d03030", True, gives_vision=True))
    app.scene.set_token_sight("p", None, None)
    click(tool, 300, 200)
    click(tool, 300, 200)  # dunkel
    window.set_light_area_level(None)
    click(tool, 300, 200)
    click(tool, 300, 200)  # zurück auf Grundhelligkeit (hell)
    assert app.scene.effective_light_levels() == ["hell"]
    window.show()
    window.activateWindow()
    QApplication.processEvents()
    QTest.keyClick(window.view, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    assert app.scene.effective_light_levels() == ["dunkel", "hell"]
    message = window.statusBar().currentMessage()
    assert message.startswith("Lichtbereich: Schritt zurückgenommen.")
    assert "Licht dunkel: 1 Spielerfigur(en) sehen hier unbegrenzt" in message


def test_unlimited_hint_names_each_level_once(app):
    """N2: Bei mehreren Stufen mit unbegrenzter Sicht ein Satz ohne mehrdeutiges "hier"."""
    window = app.dm_window
    app.scene.add_token(Token("p", 100, 200, "#d03030", True, gives_vision=True))
    app.scene.set_token_sight("p", None, None)
    app.scene.apply_light_area(app.scene.area_region(300, 200), "dunkel")
    window.set_ambient_light("dämmrig")
    message = window.statusBar().currentMessage()
    assert "Licht dunkel 1, Licht dämmrig 1" in message
    assert "hier" not in message and "Sicht dunkel bzw. dämmrig" in message


def test_double_click_in_preview_applies_once(app):
    """N-A: Ein Doppelklick durch die Ansicht übernimmt genau einmal, danach keine neue
    Vorschau."""
    window, tool = start(app)
    view = window.view
    window.show()
    QApplication.processEvents()
    pos = view.mapFromScene(QPointF(300, 200))
    left, none = Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier
    QTest.mouseMove(view.viewport(), pos)
    QTest.mouseClick(view.viewport(), left, none, pos)  # erster Klick: Vorschau
    assert tool.has_preview
    QTest.mouseDClick(view.viewport(), left, none, pos)  # zügiger zweiter Klick
    assert app.scene.light_areas[50, 75] == LIGHT_AREA_CODES["dunkel"]
    assert not tool.has_preview and len(app.scene._area_undo) == 1
