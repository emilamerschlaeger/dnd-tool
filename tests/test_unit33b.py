"""Tests für Einheit 33b: Lichtquellen im DM-Fenster (F6, E-116 bis E-119)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog, QDialogButtonBox  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.ui_dm.renderer import (  # noqa: E402
    LIGHT_COLORS,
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
    # E-129: Kreise aller wirksamen Lichter lila, das Symbol behält die Farbe der Art
    assert renderer.light_ranges["bright"].pen().color() == QColor("#A927F5")
    assert renderer.light_ranges["dim"].pen().color() == QColor("#A927F5")
    assert item.brush().color() == QColor(LIGHT_COLORS["torch"])
    for path_item in renderer.light_ranges.values():
        assert path_item.acceptedMouseButtons() == Qt.MouseButton.NoButton  # Kreise ohne Maus


def test_carried_light_has_no_symbol_but_ranges(app):
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    app.dm_window.carry_light("m", "lamp")
    assert app.dm_renderer.light_items == {}
    # E-126, E-129: getragen und wirksam lila wie jedes wirksame Licht
    ranges = app.dm_renderer.light_ranges
    assert not ranges["dim"].path().isEmpty() and ranges["dim_off"].path().isEmpty()
    assert ranges["dim"].pen().color() == QColor("#A927F5")
    app.scene.set_light_on(app.scene.carried_light("m").id, False)  # aus: grau wie jede
    assert ranges["dim"].path().isEmpty() and not ranges["dim_off"].path().isEmpty()
    assert ranges["dim_off"].pen().color() == QColor(LIGHT_INACTIVE_COLOR)


def test_carried_light_of_hidden_token_grey(app):
    """N3 nach 34: Licht eines für Spieler versteckten Trägers wirkt nicht, also grau statt
    lila (E-117, E-126, E-129)."""
    app.scene.add_token(Token("v", 300, 220, "#202020", False))
    app.dm_window.carry_light("v", "lamp")
    QApplication.processEvents()
    ranges = app.dm_renderer.light_ranges
    assert ranges["dim"].path().isEmpty() and not ranges["dim_off"].path().isEmpty()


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
    # 34b: dazu "In Lichtbibliothek speichern …" (N6 der Prüfung des Plans 34)
    assert titles(sub) == ["Licht an", "Lichtwerte …", "Löschen", "In Lichtbibliothek speichern …"]
    next(a for a in sub.actions() if a.text() == "Licht an").trigger()
    assert not app.scene.lights[light_id].on


def test_light_symbol_has_priority_over_door(app):
    window = app.dm_window
    app.scene.set_walls([Wall("d", 300, 100, 300, 300, DOOR, False)])
    window.set_light("torch", 303, 200)  # Symbol über der Tür, 3 px daneben
    point = window.view.mapFromScene(303, 200)
    assert window.view._token_at(point)  # Klick schaltet keine Tür
    # N1 nach dem Bau: Lichtmenü mit Tür-Eintrag oben, dann die Licht-Einträge
    menu_titles = [t for t in titles(window.context_menu(303, 200, None)) if t]
    assert menu_titles[0].startswith("Tür") and menu_titles[1:] == [
        "Licht an",
        "Lichtwerte …",
        "Löschen",
        "In Lichtbibliothek speichern …",
    ]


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
    sub = submenu(menu, "Aus Lichtbibliothek")
    # 34b: Vorlagen alphabetisch (N2). 34c: in "Aus Lichtbibliothek", Verwalten unter
    # "Licht hier anlegen" (E-129)
    assert titles(sub) == [
        "Fackel (20 / 20 Fuß)",
        "Kerze (5 / 5 Fuß)",
        "Lampe (15 / 30 Fuß)",
        "Laterne mit Kapuze (30 / 30 Fuß)",
        "Laterne, Kapuze unten (0 / 5 Fuß)",
    ]
    app.dm_window.action_lights.setChecked(False)
    sub.actions()[0].trigger()
    light = next(iter(app.scene.lights.values()))
    assert (light.kind, light.x, light.y) == ("torch", 150, 120)
    assert app.dm_window.action_lights.isChecked()


def test_token_menu_carry_replace_with_question(app, monkeypatch):
    window = app.dm_window
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    carry = submenu(window.token_menu("m"), "Licht tragen")
    carry.actions()[1].trigger()  # Kerze (34b: alphabetisch, Fackel zuerst)
    assert app.scene.carried_light("m").kind == "candle"
    asked = []
    monkeypatch.setattr(window, "ask_replace_light", lambda: asked.append(1) or False)
    submenu(window.token_menu("m"), "Licht tragen").actions()[0].trigger()
    assert asked and app.scene.carried_light("m").kind == "candle"  # Nein: bleibt
    monkeypatch.setattr(window, "ask_replace_light", lambda: True)
    submenu(window.token_menu("m"), "Licht tragen").actions()[0].trigger()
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
    assert titles(menu) == ["Licht an", "Lichtwerte …", "Löschen", "In Lichtbibliothek speichern …"]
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
    assert "Licht hier anlegen" in titles(menu)  # Kartenmenü, Symbol ist aus


# --- Nacharbeit nach der Prüfung nach dem Bau 33 ---


def mouse_drag(view, start, end, steps=5, before_release=None):
    """Echtes Ziehen mit der Maus im Ansichtsfenster (N3). ``before_release`` prüft den
    Zwischenstand bei noch gedrückter Taste."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtTest import QTest

    viewport = view.viewport()
    a = view.mapFromScene(*start)
    b = view.mapFromScene(*end)
    QTest.mousePress(viewport, Qt.MouseButton.LeftButton, pos=a)
    for i in range(1, steps + 1):
        p = QPointF(a.x() + (b.x() - a.x()) * i / steps, a.y() + (b.y() - a.y()) * i / steps)
        QApplication.sendEvent(
            viewport,
            QMouseEvent(
                QEvent.Type.MouseMove,
                p,
                viewport.mapToGlobal(p),
                Qt.MouseButton.NoButton,
                Qt.MouseButton.LeftButton,
                Qt.KeyboardModifier.NoModifier,
            ),
        )
    if before_release is not None:
        before_release()
    QTest.mouseRelease(viewport, Qt.MouseButton.LeftButton, pos=b)
    QApplication.processEvents()


@pytest.fixture
def shown(app):
    app.dm_window.resize(900, 700)
    app.dm_window.show()
    app.dm_window.view.fitInView(app.dm_renderer.scene.sceneRect())
    QApplication.processEvents()
    return app


def test_real_mouse_drags_light(shown):
    """N3: Ziehen mit der Maus verschiebt das Licht, die Wirkung kommt beim Loslassen."""
    shown.scene.add_token(Token("p", 100, 220, "#d03030", True, gives_vision=True))
    shown.scene.set_token_sight("p", None, 0)
    light_id = shown.dm_window.set_light("torch", 200, 220)
    before = shown.scene.vision.mask.copy()

    def during():
        assert shown.scene.lights[light_id].x != 200  # Symbol bewegt sich mit
        assert (shown.scene.vision.mask == before).all()  # Licht noch an der Startposition

    mouse_drag(shown.dm_window.view, (200, 220), (400, 220), before_release=during)
    assert not (shown.scene.vision.mask == before).all()  # nach dem Loslassen neu
    light = shown.scene.lights[light_id]
    assert light.x == pytest.approx(400, abs=3) and light.y == pytest.approx(220, abs=3)
    assert shown.scene.light_moving is None and shown.dm_renderer.light_dragging is None


def test_real_mouse_token_wins_over_light(shown):
    """N3: Token über einem Lichtsymbol: Ziehen bewegt das Token, das Licht bleibt."""
    light_id = shown.dm_window.set_light("torch", 300, 220)
    shown.scene.add_token(Token("m", 300, 220, "#202020", True))
    QApplication.processEvents()
    mouse_drag(shown.dm_window.view, (300, 220), (420, 220))
    assert shown.scene.tokens["m"].x != 300
    assert (shown.scene.lights[light_id].x, shown.scene.lights[light_id].y) == (300, 220)


def test_real_mouse_click_on_light_does_not_toggle_door(shown):
    """N3: Klick auf ein Lichtsymbol über einer Tür schaltet die Tür nicht. Die Tür öffnet
    verzögert (25b), deshalb 1 s warten. Positivkontrolle: Klick auf die Tür neben dem
    Licht öffnet sie."""
    from PySide6.QtTest import QTest

    shown.scene.set_walls([Wall("d", 300, 100, 300, 300, DOOR, False)])
    shown.dm_window.set_light("torch", 302, 200)
    QApplication.processEvents()
    viewport = shown.dm_window.view.viewport()
    point = shown.dm_window.view.mapFromScene(302, 200)
    QTest.mouseClick(viewport, Qt.MouseButton.LeftButton, pos=point)
    QTest.qWait(1000)
    assert not shown.scene.walls["d"].open
    door_point = shown.dm_window.view.mapFromScene(300, 260)
    QTest.mouseClick(viewport, Qt.MouseButton.LeftButton, pos=door_point)
    QTest.qWait(1000)
    assert shown.scene.walls["d"].open  # Positivkontrolle


def test_topmost_symbol_for_menu_and_drag(app):
    """N2: Überlappende Symbole: Menü und Ziehen treffen dasselbe, oberste Licht. "l3" ist
    zuletzt gesetzt und liegt oben, nach Text käme "l2" zuerst."""
    window = app.dm_window
    window.set_light("candle", 100, 50)  # l1
    window.set_light("candle", 300, 200)  # l2
    window.set_light("candle", 300, 200)  # l3, oben
    assert app.dm_renderer.light_at(300, 200) == "l3"
    assert app.dm_renderer.lights_at(300, 200) == ["l3", "l2"]
    top = next(
        it for it in app.dm_renderer.scene.items(QPointF(300, 200)) if isinstance(it, DmLightItem)
    )
    assert top.light_id == "l3"  # das Element, das die Maus beim Ziehen bekommt
    menu = window.context_menu(300, 200, None)
    next(a for a in menu.actions() if a.text() == "Löschen").trigger()
    assert "l3" not in app.scene.lights and "l2" in app.scene.lights


def test_tooltip_while_dragging(app):
    """N10: Beim Ziehen zeigt der Tooltip nicht den Status der Startposition."""
    light_id = app.dm_window.set_light("torch", 200, 220)
    renderer = app.dm_renderer
    renderer.light_drag_started(light_id)
    assert "wird verschoben" in renderer.light_items[light_id].toolTip()
    renderer.light_drag_finished()
    assert "wird verschoben" not in renderer.light_items[light_id].toolTip()


def test_drop_from_hidden_carrier_shows_hint(app):
    """M1: Ablegen von einem versteckten Träger: Hinweis, dass das Licht jetzt wirkt."""
    window = app.dm_window
    app.scene.add_token(Token("m", 300, 220, "#202020", False))
    window.carry_light("m", "torch")
    menu = window.token_menu("m")
    next(a for a in menu.actions() if a.text() == "Licht ablegen").trigger()
    assert "Träger war versteckt" in window.statusBar().currentMessage()


def test_drop_and_door_with_ten_lights_acceptance(qapp, tmp_path):
    """M4: Ablegen bis Spielerbild und Türklick mit 10 Lichtquellen, 1000 Stücken und
    4 Spielerfiguren, dunkel (Aufbau wie der Abnahmetest). Grenze wie dort."""
    import dataclasses
    import time

    import numpy as np
    from tests.test_player_sight import LIMIT_DROP_MS
    from tests.test_vision import town

    width, height = 4800, 4000
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "gross.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    try:
        a.player_window.resize(1280, 800)
        a.player_window.show()
        scene = a.scene
        scene.set_grid(Grid(0, 0, 100))
        walls = town(1000, width, height, seed=7)
        walls[0] = dataclasses.replace(walls[0], kind=DOOR, open=False)
        scene.set_walls(walls)
        spots = [(1450, 1250), (3350, 1250), (1450, 2850), (3350, 2850)]
        for i, (x, y) in enumerate(spots):
            scene.add_token(Token(f"p{i}", x, y, "#d03030", True, gives_vision=True))
            scene.set_token_sight(f"p{i}", 30, 0)
        rng = np.random.default_rng(3)
        for _ in range(6):
            scene.add_light("torch", float(rng.uniform(300, 4500)), float(rng.uniform(300, 3700)))
        for i, (x, y) in enumerate(spots):
            scene.add_token(Token(f"m{i}", x + 300, y, "#202020", True))
            scene.carry_light(f"m{i}", "lantern_hooded")
        scene.set_ambient_light("dunkel")
        scene.release_to_players()
        scene.set_auto_vision(True)
        QApplication.processEvents()
        renderer = a.player_renderer

        def timed(action, runs=8):
            times = []
            for run in range(runs):
                renderer.finish_fades()
                start = time.perf_counter()
                action(run)
                a.player_window.viewport().repaint()
                QApplication.processEvents()
                if run >= 2:
                    times.append((time.perf_counter() - start) * 1000)
            return float(np.median(times))

        targets = [(3250, 2850), (3350, 2750), (3150, 2950), (3350, 2850)]

        def drop(run):
            scene.begin_move(["p3"])
            scene.move_token("p3", *targets[run % 4])
            scene.end_move()

        drop_ms = timed(drop)
        door_ms = timed(lambda run: scene.toggle_door(walls[0].id))
        print(f"Mit 10 Lichtquellen: Ablegen {drop_ms:.0f} ms, Türklick {door_ms:.0f} ms")
        assert drop_ms < LIMIT_DROP_MS
        assert door_ms < LIMIT_DROP_MS
    finally:
        a.player_window.close()
        a.dm_window.hide()
