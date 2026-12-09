"""Tests zu Plan 55: Spieler ausblenden (Nachtrag K7, V3-01) und Mauszeiger aus (Nachtrag B1,
V3-02a)."""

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
from dnd_tool.core.light_library import LIGHT_KINDS  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.storage.scene_file import load_scene, save_scene  # noqa: E402
from dnd_tool.ui_dm.window import LOCKED_FIELD  # noqa: E402
from test_backup import make_project  # noqa: E402

K = Qt.Key
CTRL_SHIFT = Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier
KIND = next(iter(LIGHT_KINDS))

# Raum 100..300 x 100..250 mit Tür rechts
ROOM = [
    Wall("a", 100, 100, 300, 100),
    Wall("b", 300, 100, 300, 150),
    Wall("t", 300, 150, 300, 200, DOOR),
    Wall("c", 300, 200, 300, 250),
    Wall("d", 300, 250, 100, 250),
    Wall("e", 100, 250, 100, 100),
]


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def app(qapp, tmp_path):
    project_dir = make_project(tmp_path)
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    for x in range(0, 400, 20):  # Streifen: eine sichtbare Karte hat mehr als eine Farbe
        for y in range(300):
            image.setPixelColor(x, y, QColor("black"))
    map_path = project_dir / "assets" / "Chapter 1" / "start.png"
    image.save(str(map_path))
    a = App(map_path, base_dir=project_dir)
    a.dm_window.resize(600, 450)
    a.dm_window.show()
    a.player_window.resize(400, 300)
    a.player_window.show()
    scene = a.scene
    scene.set_grid(Grid(0, 0, 50))
    scene.set_walls(ROOM)
    pc = scene.create_token(175, 175, "#d03030")
    scene.set_gives_vision(pc.id, True)
    scene.set_visibility(pc.id, True)  # nur sichtbare Figuren geben den Spielern Sicht
    a.pc_id = pc.id
    QApplication.processEvents()
    yield a
    a.autosave_timer.stop()
    a.player_window.close()
    a.dm_window.hide()


def settle(app):
    QApplication.processEvents()
    QTest.qWait(app.player_window.renderer.display.fade_ms + 150)
    QApplication.processEvents()


def player_colors(app):
    image = app.player_window.grab().toImage().convertToFormat(QImage.Format.Format_RGB32)
    data = np.frombuffer(image.constBits(), dtype=np.uint32, count=image.width() * image.height())
    return set(np.unique(data & 0xFFFFFF).tolist())


def fog_rgb_value(app):
    return QColor(app.player_window.renderer.display.fog_rgb).rgb() & 0xFFFFFF


def known_at(scene, x, y):
    return not scene.fog.is_covered(x, y)


def released_and_shown(app):
    app.dm_window.release_scene()
    app.scene.reveal_all()
    settle(app)
    assert len(player_colors(app)) > 1  # Karte sichtbar


# --- Sperre im Modell ---


def test_lock_changes_nothing_but_release(app):
    scene = app.scene
    scene.set_auto_vision(True)
    released_and_shown(app)
    scene.add_light(KIND, 200, 200)
    scene.mark_saved()
    lights = dict(scene.lights)
    fog = scene.fog.mask_copy()
    tokens = {t.id: (t.x, t.y, t.visible_to_players) for t in scene.tokens.values()}
    walls = list(scene.walls.values()) if isinstance(scene.walls, dict) else list(scene.walls)
    app.dm_window.lock_players()
    assert not scene.players_released
    assert scene.auto_vision
    assert np.array_equal(scene.fog.mask_copy(), fog)
    assert {t.id: (t.x, t.y, t.visible_to_players) for t in scene.tokens.values()} == tokens
    now = list(scene.walls.values()) if isinstance(scene.walls, dict) else list(scene.walls)
    assert now == walls
    assert scene.lights == lights
    assert not scene.has_unsaved_changes  # keine inhaltliche Änderung
    assert scene.vision is not None  # Sicht bleibt gerechnet
    assert project(scene).fog.all_covered


def test_player_window_stays_plain_while_locked(app):
    scene = app.scene
    released_and_shown(app)
    app.dm_window.lock_players()
    settle(app)
    assert player_colors(app) == {fog_rgb_value(app)}
    scene.begin_move([app.pc_id])
    scene.move_token(app.pc_id, 225, 175)
    scene.end_move()
    scene.toggle_door("t")
    scene.cover_all()
    scene.reveal_all()
    scene.add_light(KIND, 200, 200)
    settle(app)
    assert player_colors(app) == {fog_rgb_value(app)}
    assert project(scene).fog.all_covered and not project(scene).tokens
    app.dm_window.release_scene()
    settle(app)
    assert len(player_colors(app)) > 1  # aktueller Stand wieder sichtbar


def test_no_memory_while_locked(app):
    scene = app.scene
    scene.set_auto_vision(True)
    app.dm_window.release_scene()
    scene.cover_all()
    app.dm_window.lock_players()
    assert not known_at(scene, 125, 175)
    scene.begin_move([app.pc_id])
    scene.move_token(app.pc_id, 125, 175)
    scene.end_move()  # Ablegen in der Sperre: kein Gedächtnis (E-067)
    assert not known_at(scene, 125, 175)
    assert scene.fog.all_covered
    app.dm_window.release_scene()  # "Szene zeigen" ist ein Ereignis: Gedächtnis jetzt
    assert known_at(scene, 125, 175)


def test_lock_with_auto_vision_off(app):
    scene = app.scene
    assert not scene.auto_vision
    released_and_shown(app)
    app.dm_window.lock_players()
    settle(app)
    assert not scene.players_released
    assert player_colors(app) == {fog_rgb_value(app)}


def test_lock_when_locked_does_nothing(app):
    app.scene.lock_players()
    calls = []
    app.scene.subscribe(lambda: calls.append(True))
    assert not app.scene.players_released
    app.scene.lock_players()
    assert calls == []


# --- DM-Fenster: Kürzel, Knopf, Feld ---


def press(win, key, modifiers):
    win.activateWindow()
    QApplication.processEvents()
    QTest.keyClick(win.view, key, modifiers)
    QApplication.processEvents()


@pytest.mark.parametrize("brush", [False, True])
def test_shortcut_locks_in_any_mode(app, brush):
    win = app.dm_window
    win.release_scene()
    assert win.action_lock_players.isEnabled()
    assert not win._locked_field.isVisibleTo(win)
    if brush:
        win.action_brush.trigger()
        assert win.view.brushing
    press(win, K.Key_P, CTRL_SHIFT)
    assert not app.scene.players_released
    assert not win.action_lock_players.isEnabled()
    assert win.action_release.isEnabled()
    assert win._locked_field.isVisibleTo(win)
    assert win._locked_field.text() == LOCKED_FIELD
    if brush:
        win.stop_brush()
    press(win, K.Key_Return, CTRL_SHIFT)
    assert app.scene.players_released
    assert not win._locked_field.isVisibleTo(win)


def test_field_follows_lock_like_after_load(app, tmp_path):
    """Das Feld gilt für jede Sperre, auch für eine geladene Szene (E-042)."""
    win = app.dm_window
    assert app.scene.players_released  # neue Karte ist freigegeben, Fog deckt alles
    assert not win._locked_field.isVisibleTo(win)
    file = tmp_path / "geladen.json"
    save_scene(app.scene, app.map_path, file, app.base_dir)
    app.scene.players_released = False  # Zustand nach dem Laden (E-042)
    win.refresh_actions()
    assert win._locked_field.isVisibleTo(win)


def test_toolbar_button_and_tooltip(app):
    win = app.dm_window
    button = win.toolbar.widgetForAction(win.action_lock_players)
    assert button is not None
    assert "Strg+Umschalt+P" in button.toolTip()


# --- Speichern ---


def test_lock_not_saved(app, tmp_path):
    scene = app.scene
    app.dm_window.release_scene()
    app.dm_window.lock_players()
    file = tmp_path / "pause.json"
    save_scene(scene, app.map_path, file, app.base_dir)
    text = file.read_text(encoding="utf-8")
    assert "players_released" not in text and "lock" not in text.lower()
    loaded = load_scene(file, app.base_dir)
    assert not loaded.scene.players_released


# --- Mauszeiger ---


def test_player_window_has_no_cursor(app):
    assert app.player_window.viewport().cursor().shape() == Qt.CursorShape.BlankCursor
    assert app.dm_window.view.viewport().cursor().shape() != Qt.CursorShape.BlankCursor
    app.player_window.set_renderer(app.player_window.renderer)  # wie beim Kartenwechsel
    assert app.player_window.viewport().cursor().shape() == Qt.CursorShape.BlankCursor
