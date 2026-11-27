"""Tests für Spielerfiguren und Sicht-Vorschau (Einheit 24, F2b, E-062 bis E-075)."""

import json
import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QMouseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.storage.scene_file import load_scene, save_scene  # noqa: E402
from dnd_tool.ui_dm.renderer import GLIDE_MS  # noqa: E402

K = Qt.Key
LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier
CELL = 50
SECRET = "GEHEIM"

ROOM = [
    Wall("a", 100, 100, 300, 100),
    Wall("b", 300, 100, 300, 150),
    Wall("t", 300, 150, 300, 200, DOOR),
    Wall("c", 300, 200, 300, 250),
    Wall("d", 300, 250, 100, 250),
    Wall("e", 100, 250, 100, 100),
]


# --- Kern ---


def counting_provider(scene):
    inner = vision_provider(scene)
    calls = []

    def compute(target):
        calls.append(1)
        return inner(target)

    return compute, calls


def test_mark_sets_format3_and_copy_has_no_mark():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    token = scene.create_token(125, 125, "#d03030")
    scene.set_gives_vision(token.id, True)
    assert scene.tokens[token.id].gives_vision and scene.keeps_format3
    copy = scene.duplicate_token(token.id)
    assert not copy.gives_vision  # E-065, N3


def test_vision_only_recomputed_on_relevant_change():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    compute, calls = counting_provider(scene)
    scene.set_vision_provider(compute)
    figure = scene.create_token(175, 175, "#d03030")
    monster = scene.create_token(225, 175, "#3050d0")
    before = len(calls)
    scene.set_gives_vision(figure.id, True)
    assert len(calls) == before + 1
    scene.move_token(monster.id, 275, 225)  # Monster: keine Sicht
    scene.reveal_all()  # Fog: keine Sicht
    assert len(calls) == before + 1
    scene.set_walls(ROOM)
    assert len(calls) == before + 2  # Wände
    scene.set_visibility(figure.id, True)
    assert len(calls) == before + 3  # Sichtbarkeit der Figur


def test_moving_uses_start_position_until_end():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    compute, calls = counting_provider(scene)
    scene.set_vision_provider(compute)
    figure = scene.create_token(175, 175, "#d03030")
    scene.set_visibility(figure.id, True)
    scene.set_gives_vision(figure.id, True)
    notified = []
    scene.subscribe(lambda: notified.append(1))
    count = len(calls)
    scene.begin_move([figure.id])
    for x in range(180, 260, 10):
        scene.move_token(figure.id, x, 175)
    assert len(calls) == count  # während der Bewegung keine Rechnung
    assert (scene.vision_figures()[0]["x"], scene.vision_figures()[0]["y"]) == (175, 175)
    moves = len(notified)
    scene.end_move()
    assert len(calls) == count + 1 and len(notified) == moves + 1
    assert (scene.vision_figures()[0]["x"], scene.vision_figures()[0]["y"]) == (250, 175)
    scene.end_move()  # zweites Ende: nichts
    assert len(calls) == count + 1


def test_end_move_without_vision_change_does_not_notify():
    scene = Scene(400, 300)
    monster = scene.create_token(175, 175, "#3050d0")
    compute, _ = counting_provider(scene)
    scene.set_vision_provider(compute)
    notified = []
    scene.subscribe(lambda: notified.append(1))
    scene.begin_move([monster.id])
    scene.end_move()
    assert notified == []


def test_mark_survives_save_and_load(tmp_path):
    (tmp_path / "karte.png").write_bytes(b"x")
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    figure = scene.create_token(125, 125, "#d03030")
    other = scene.create_token(175, 125, "#3050d0")
    scene.set_gives_vision(figure.id, True)
    file = tmp_path / "s" / "scene.json"
    save_scene(scene, tmp_path / "karte.png", file, tmp_path)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["format"] == 3
    saved = {t["id"]: t for t in data["tokens"]}
    assert saved[figure.id]["gives_vision"] is True and "gives_vision" not in saved[other.id]
    loaded = load_scene(file, tmp_path).scene
    assert loaded.tokens[figure.id].gives_vision and not loaded.tokens[other.id].gives_vision
    assert loaded.keeps_format3
    saved[figure.id]["gives_vision"] = "ja"
    file.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="gives_vision"):
        load_scene(file, tmp_path)


def test_mark_never_reaches_snapshot():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    scene.set_vision_provider(vision_provider(scene))
    scene.add_token(Token(SECRET, 175, 175, "#d03030", True, gives_vision=True))
    scene.set_walls(ROOM)
    scene.reveal_all()
    scene.release_to_players()
    text = repr(project(scene))
    assert "gives_vision" not in text and "vision" not in text.lower()
    assert scene.vision is not None and scene.vision.mask.any()


# --- Oberfläche ---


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
    a.scene.set_walls(ROOM)
    a.scene.reveal_all()
    a.scene.add_token(Token("pc", 175, 175, "#d03030", True))
    a.scene.add_token(Token("orc", 225, 125, "#3050d0", True))
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(200, 150)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def press(win, key, modifiers=NO):
    win.activateWindow()
    QApplication.processEvents()
    QTest.keyClick(win.view, key, modifiers)
    QApplication.processEvents()


def drag(view, start, end, steps=5, release=True):
    vp = view.viewport()
    a = view.mapFromScene(*start)
    b = view.mapFromScene(*end)
    QTest.mousePress(vp, LEFT, pos=a)
    for i in range(1, steps + 1):
        p = QPointF(a.x() + (b.x() - a.x()) * i / steps, a.y() + (b.y() - a.y()) * i / steps)
        event = QMouseEvent(
            QEvent.Type.MouseMove, p, vp.mapToGlobal(p), Qt.MouseButton.NoButton, LEFT, NO
        )
        QApplication.sendEvent(vp, event)
    if release:
        QTest.mouseRelease(vp, LEFT, pos=b)
        QApplication.processEvents()
        QTest.qWait(GLIDE_MS + 150)


def menu_action(win, token_id, text):
    menu = win.context_menu(0, 0, token_id)
    return next(a for a in menu.actions() if a.text() == text)


def test_menu_marks_player_figure_and_preview_shows_room(app):
    win = app.dm_window
    action = menu_action(win, "pc", "Spielerfigur (Sicht)")
    assert action.isCheckable() and not action.isChecked()
    action.trigger()
    assert app.scene.tokens["pc"].gives_vision
    assert menu_action(win, "pc", "Spielerfigur (Sicht)").isChecked()
    QApplication.processEvents()
    renderer = app.dm_renderer
    assert renderer.vision_shown_at(150, 150)  # im Raum
    assert not renderer.vision_shown_at(350, 175)  # hinter geschlossener Tür
    app.scene.toggle_door("t")
    assert renderer.vision_shown_at(350, 175)  # Tür offen: sofort neu
    menu_action(win, "pc", "Spielerfigur (Sicht)").trigger()
    assert not renderer.vision_shown_at(150, 150)


def test_format3_question_when_marking(app, format3_answer):
    app.scene.keeps_format3 = False
    format3_answer["format3"] = False
    menu_action(app.dm_window, "pc", "Spielerfigur (Sicht)").trigger()
    assert not app.scene.tokens["pc"].gives_vision and format3_answer["asked"] == 1
    format3_answer["format3"] = True
    menu_action(app.dm_window, "pc", "Spielerfigur (Sicht)").trigger()
    assert app.scene.tokens["pc"].gives_vision and format3_answer["asked"] == 2
    menu_action(app.dm_window, "pc", "Spielerfigur (Sicht)").trigger()  # ausschalten: keine Frage
    assert format3_answer["asked"] == 2


def test_drag_recomputes_only_after_drop(app):
    app.scene.set_gives_vision("pc", True)
    before = app.scene.vision
    drag(app.dm_window.view, (175, 175), (225, 225), release=False)
    assert app.scene.moving is not None and app.scene.vision is before  # während des Ziehens
    QTest.mouseRelease(
        app.dm_window.view.viewport(), LEFT, pos=app.dm_window.view.mapFromScene(225, 225)
    )
    QApplication.processEvents()
    QTest.qWait(GLIDE_MS + 150)
    assert app.scene.moving is None and app.scene.vision is not before
    figure = app.scene.vision_figures()[0]
    assert (figure["x"], figure["y"]) == (225, 225)


def test_arrow_keys_recompute_after_glide(app):
    app.scene.set_gives_vision("pc", True)
    app.dm_renderer.items["pc"].setSelected(True)
    before = app.scene.vision
    press(app.dm_window, K.Key_Right)
    assert app.scene.moving is not None and app.scene.vision is before  # gleitet noch
    QTest.qWait(GLIDE_MS + 150)
    assert app.scene.moving is None and app.scene.vision is not before


def test_mode_change_ends_drag(app):
    app.scene.set_gives_vision("pc", True)
    drag(app.dm_window.view, (175, 175), (232, 168), release=False)
    assert app.scene.moving is not None
    press(app.dm_window, K.Key_W)  # Moduswechsel mitten im Ziehen
    QTest.qWait(GLIDE_MS + 150)
    assert app.scene.moving is None and not app.dm_renderer.dragging
    # Maustaste loslassen: Qt merkt sich den Zustand sonst für die folgenden Tests
    QTest.mouseRelease(app.dm_window.view.viewport(), LEFT)
    QApplication.processEvents()


def test_safety_timer_ends_stuck_motion(app):
    renderer = app.dm_renderer
    app.scene.set_gives_vision("pc", True)
    renderer.items["pc"].setSelected(True)
    renderer.drag_started()  # Loslassen kommt nie an
    assert app.scene.moving is not None
    renderer._check_motion()  # keine Maustaste gedrückt
    QTest.qWait(GLIDE_MS + 150)
    assert app.scene.moving is None and not renderer.dragging
    assert not renderer._motion_timer.isActive()


def test_hint_for_figure_without_sight(app):
    app.scene.set_gives_vision("pc", True)
    app.scene.move_token("pc", 300, 175)  # Mitte genau auf der Türlinie (ohne Einrasten)
    message = app.dm_window.statusBar().currentMessage()
    assert "Spielerfigur ohne Sicht" in message and "pc" in message
    assert "halbiert" in message or "kein Ursprung" in message


def test_v_toggles_preview(app):
    app.scene.set_gives_vision("pc", True)
    win = app.dm_window
    assert app.dm_renderer.vision_shown_at(150, 150)
    press(win, K.Key_V)
    assert not win.action_vision.isChecked() and not app.dm_renderer.vision_shown_at(150, 150)
    press(win, K.Key_V)
    assert app.dm_renderer.vision_shown_at(150, 150)


def test_preview_and_mark_never_reach_player_scene(app):
    app.scene.release_to_players()
    before = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    app.scene.set_gives_vision("pc", True)
    app.scene.toggle_door("t")
    after = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    assert after == before
    assert app.dm_renderer._vision_item.scene() is app.dm_renderer.scene


def test_drop_fast_with_1000_walls(qapp, tmp_path):
    from tests.test_vision import town

    width, height = 4800, 4000
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "gross.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    try:
        a.scene.set_grid(Grid(0, 0, 100))
        a.scene.set_walls(town(1000, width, height))
        for i, (x, y) in enumerate([(1450, 1250), (3350, 1250), (1450, 2850), (3350, 2850)]):
            a.scene.add_token(Token(f"p{i}", x, y, "#d03030", True, gives_vision=True))
        a.scene.set_visibility("p0", True)  # erste Rechnung mit allen Figuren
        a.scene.begin_move(["p3"])
        a.scene.move_token("p3", 3250, 2850)
        start = time.perf_counter()
        a.scene.end_move()  # Ablegen: Sicht und Vorschau neu
        elapsed = (time.perf_counter() - start) * 1000
        print(f"Ablegen mit Vorschau: {elapsed:.0f} ms")
        assert elapsed <= 120
        assert np.asarray(a.scene.vision.mask).any()
    finally:
        a.player_window.close()
        a.dm_window.hide()


def test_hint_for_hidden_player_figure(app):
    """Entscheidung Emil (2026-11-22, Variante a): versteckte Figur sieht nichts, Hinweis."""
    app.scene.add_token(Token("hid", 125, 175, "#30a040", False))
    app.scene.set_gives_vision("hid", True)
    message = app.dm_window.statusBar().currentMessage()
    assert "Spielerfigur versteckt" in message and "hid" in message
    assert not app.dm_renderer.vision_shown_at(150, 150)  # keine Sicht
    app.scene.set_visibility("hid", True)
    assert app.dm_renderer.vision_shown_at(150, 150)
