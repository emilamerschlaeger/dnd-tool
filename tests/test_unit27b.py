"""Tests für Einheit 27b: Erkundetes vergessen beim Ausschalten der Sicht (E-066, F3)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.storage.scene_file import load_scene, save_scene  # noqa: E402
from dnd_tool.ui_dm.window import OFF_FORGET, OFF_ONLY  # noqa: E402

CELL = 50
# Raum 100..300 x 100..250, Tür "t" rechts, dahinter ein zweiter Raum bis 390
ROOMS = [
    Wall("a", 100, 100, 300, 100),
    Wall("b", 300, 100, 300, 150),
    Wall("t", 300, 150, 300, 200, DOOR),
    Wall("c", 300, 200, 300, 250),
    Wall("d", 300, 250, 100, 250),
    Wall("e", 100, 250, 100, 100),
    Wall("r1", 300, 100, 390, 100),
    Wall("r2", 390, 100, 390, 250),
    Wall("r3", 390, 250, 300, 250),
]
RIGHT_ROOM = (345, 175)
OUTSIDE = (50, 50)


def known(scene, x, y) -> bool:
    return not scene.fog.is_covered(x, y)


def explored_scene() -> Scene:
    """Raum 1 gesehen, rechter Raum über die offene Tür erkundet, Pinsel außerhalb.
    Danach Tür zu: aktuelle Sicht nur Raum 1."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    scene.set_vision_provider(vision_provider(scene))
    scene.set_walls(ROOMS)
    scene.add_token(Token("pc", 175, 175, "#30a040", True, 40, gives_vision=True))
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.begin_fog_step()
    scene.paint_circles([OUTSIDE], 20, reveal=True)
    scene.end_fog_step()
    scene.toggle_door("t")  # Gedächtnis: rechter Raum
    scene.toggle_door("t")  # zu: rechter Raum nur erkundet
    assert known(scene, *RIGHT_ROOM) and known(scene, *OUTSIDE) and known(scene, 200, 175)
    return scene


# --- Kern ---


def test_forget_keeps_exactly_current_sight():
    scene = explored_scene()
    sight = scene.vision.mask.copy()
    assert scene.forget_explored()
    assert (scene.fog.mask_copy() == sight).all()
    assert known(scene, 200, 175)
    assert not known(scene, *RIGHT_ROOM)  # erkundet: vergessen
    assert not known(scene, *OUTSIDE)  # mit dem Pinsel aufgedeckt: vergessen


def test_hidden_figure_adds_nothing():
    scene = explored_scene()
    scene.add_token(Token("spy", 345, 175, "#3050d0", False, 40, gives_vision=True))
    scene.forget_explored()
    assert not known(scene, *RIGHT_ROOM)  # versteckte Figur sieht für niemanden (F4)


def test_no_figure_sees_covers_all():
    scene = explored_scene()
    scene.set_visibility("pc", False)  # einzige Figur versteckt
    assert scene.forget_explored()
    assert scene.fog.all_covered


def test_only_with_vision_on():
    scene = explored_scene()
    scene.set_auto_vision(False)
    before = scene.fog.mask_copy()
    assert not scene.forget_explored()
    assert (scene.fog.mask_copy() == before).all()


def test_undo_restores_and_redo_forgets_again():
    scene = explored_scene()
    before = scene.fog.mask_copy()
    sight = scene.vision.mask.copy()
    scene.forget_explored()
    scene.set_auto_vision(False)  # wie im Fenster: danach aus
    assert scene.undo_fog()
    assert (scene.fog.mask_copy() == before).all()
    assert scene.redo_fog()
    assert (scene.fog.mask_copy() == sight).all()


def test_second_forget_without_change_is_no_step():
    scene = explored_scene()
    scene.forget_explored()
    assert not scene.forget_explored()


def test_save_and_load_keep_reduced_state(tmp_path):
    (tmp_path / "karte.png").write_bytes(b"x")
    scene = explored_scene()
    scene.forget_explored()
    scene.set_auto_vision(False)
    file = tmp_path / "s" / "scene.json"
    save_scene(scene, tmp_path / "karte.png", file, tmp_path)
    loaded = load_scene(file, tmp_path).scene
    assert (loaded.fog.mask_copy() == scene.fog.mask_copy()).all()
    assert not loaded.auto_vision


# --- DM-Fenster ---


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
    s = a.scene
    s.set_grid(Grid(0, 0, CELL))
    s.set_walls(ROOMS)
    s.add_token(Token("pc", 175, 175, "#30a040", True, 40, gives_vision=True))
    s.add_token(Token("orc", 345, 175, "#d03030", True, 40))  # Monster im rechten Raum
    s.release_to_players()
    s.set_auto_vision(True)
    s.begin_fog_step()
    s.paint_circles([OUTSIDE], 20, reveal=True)
    s.end_fog_step()
    s.toggle_door("t")
    s.toggle_door("t")
    a.dm_window.refresh_actions()
    yield a
    a.player_window.close()
    a.dm_window.hide()


def test_switch_off_and_forget(app, auto_vision_off_answer):
    auto_vision_off_answer["off"] = OFF_FORGET
    sight = app.scene.vision.mask.copy()
    app.dm_window.action_auto_vision.trigger()
    assert not app.scene.auto_vision and not app.scene.players_released
    assert (app.scene.fog.mask_copy() == sight).all()
    assert "vergessen" in app.dm_window.statusBar().currentMessage()
    assert app.player_renderer.covered  # gesperrt bis Szene zeigen


def test_after_show_scene_players_see_only_last_sight(app, auto_vision_off_answer):
    auto_vision_off_answer["off"] = OFF_FORGET
    app.dm_window.action_auto_vision.trigger()
    app.scene.release_to_players()  # Szene zeigen
    snap = project(app.scene)
    levels = np.frombuffer(snap.fog.levels, np.uint8).reshape(
        snap.fog.mask_height, snap.fog.mask_width
    )
    seen = app.scene.fog.mask_copy()
    assert ((levels == 2) == seen).all()  # Sicht aus: nur Bekanntes hell, und das ist die Sicht
    assert "orc" not in {t.id for t in snap.tokens}  # Monster im Vergessenen fehlt


def test_cancel_changes_nothing(app, auto_vision_off_answer):
    auto_vision_off_answer["off"] = False
    before = app.scene.fog.mask_copy()
    app.dm_window.action_auto_vision.trigger()
    assert app.scene.auto_vision and app.dm_window.action_auto_vision.isChecked()
    assert (app.scene.fog.mask_copy() == before).all()


def test_switch_off_only_keeps_memory(app, auto_vision_off_answer):
    auto_vision_off_answer["off"] = True
    before = app.scene.fog.mask_copy()
    app.dm_window.action_auto_vision.trigger()
    assert not app.scene.auto_vision
    assert (app.scene.fog.mask_copy() == before).all()


def test_message_when_nothing_seen(app, auto_vision_off_answer):
    auto_vision_off_answer["off"] = OFF_FORGET
    app.scene.set_visibility("pc", False)
    app.dm_window.action_auto_vision.trigger()
    assert app.scene.fog.all_covered
    assert "alles ist zugedeckt" in app.dm_window.statusBar().currentMessage()


@pytest.mark.parametrize(
    ("label", "want"),
    [("Ausschalten", OFF_ONLY), ("Ausschalten und vergessen", OFF_FORGET), ("Abbrechen", None)],
)
def test_real_dialog_buttons(app, auto_vision_off_answer, monkeypatch, label, want):
    """Die echte Abfrage: drei Knöpfe, Abbrechen ist Standard und Esc."""
    seen = {}

    def fake_exec(box):
        names = [b.text() for b in box.buttons()]
        seen["names"] = names
        seen["default"] = box.defaultButton().text()
        seen["escape"] = box.escapeButton().text()
        next(b for b in box.buttons() if b.text() == label).click()
        return 0

    monkeypatch.setattr(QMessageBox, "exec", fake_exec)
    real = auto_vision_off_answer["real"]
    assert real(app.dm_window) == want
    assert sorted(seen["names"]) == sorted(
        ["Ausschalten", "Ausschalten und vergessen", "Abbrechen"]
    )
    assert seen["default"] == "Abbrechen" and seen["escape"] == "Abbrechen"
