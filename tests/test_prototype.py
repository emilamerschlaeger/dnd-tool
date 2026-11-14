import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.prototype import (  # noqa: E402
    Prototype,
    SceneModel,
    Token,
    choose_player_screen,
    default_model,
    find_first_map,
)


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def map_path(tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    assert image.save(str(path))
    return path


@pytest.fixture
def proto(app, map_path):
    return Prototype(map_path, default_model())


# --- Modell ohne Qt ---


def test_model_move_and_toggle_notify():
    events = []
    model = SceneModel([Token("a", 0, 0, "red")])
    model.subscribe(lambda e, t: events.append((e, t.id, t.x, t.y, t.visible_to_players)))
    model.move_token("a", 10, 20)
    model.move_token("a", 10, 20)  # keine Änderung, kein Ereignis
    model.toggle_visibility("a")
    assert events == [("moved", "a", 10, 20, True), ("visibility", "a", 10, 20, False)]


def test_find_first_map(tmp_path):
    (tmp_path / "notiz.txt").write_text("x")
    (tmp_path / "b.png").write_bytes(b"")
    (tmp_path / "a.JPG").write_bytes(b"")
    assert find_first_map(tmp_path).name == "a.JPG"


def test_find_first_map_empty(tmp_path):
    with pytest.raises(FileNotFoundError):
        find_first_map(tmp_path)


# --- Szenen und Informationsschutz ---


def test_scenes_are_separate_and_both_have_map(proto):
    assert proto.dm.scene is not proto.player.scene
    assert proto.dm_view.scene() is proto.dm.scene
    assert proto.player_view.scene() is proto.player.scene
    # Karte plus Tokens: DM 1 + 2, Spieler 1 + 1
    assert len(proto.dm.scene.items()) == 3
    assert len(proto.player.scene.items()) == 2


def test_blue_token_not_in_player_scene(proto):
    assert set(proto.dm.items) == {"red", "blue"}
    assert set(proto.player.items) == {"red"}
    ids = {item.data(0) for item in proto.player.scene.items()}
    assert "blue" not in ids


def test_dm_move_updates_model_and_player_scene(proto):
    proto.dm.items["red"].setPos(123, 456)
    assert (proto.model.tokens["red"].x, proto.model.tokens["red"].y) == (123, 456)
    pos = proto.player.items["red"].pos()
    assert (pos.x(), pos.y()) == (123, 456)


def test_moving_hidden_token_does_not_leak(proto):
    proto.dm.items["blue"].setPos(300, 200)
    assert proto.model.tokens["blue"].x == 300
    assert "blue" not in proto.player.items


def test_toggle_visibility(proto):
    proto.model.toggle_visibility("red")
    assert "red" not in proto.player.items
    assert proto.dm.items["red"].opacity() == 0.5
    proto.model.toggle_visibility("blue")
    assert "blue" in proto.player.items
    pos = proto.player.items["blue"].pos()
    assert (pos.x(), pos.y()) == (proto.model.tokens["blue"].x, proto.model.tokens["blue"].y)


def test_hidden_token_moved_then_shown_appears_at_new_position(proto):
    proto.dm.items["blue"].setPos(222, 111)
    proto.model.toggle_visibility("blue")
    pos = proto.player.items["blue"].pos()
    assert (pos.x(), pos.y()) == (222, 111)


def test_key_h_toggles_selected_token(proto):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    proto.dm.items["blue"].setSelected(True)
    QTest.keyClick(proto.dm_view, Qt.Key.Key_H)
    assert proto.model.tokens["blue"].visible_to_players
    assert "blue" in proto.player.items


# --- Kameras und Fenster ---


def test_player_view_not_interactive(proto):
    assert proto.dm_view.isInteractive()
    assert not proto.player_view.isInteractive()


def test_cameras_are_independent(proto):
    proto.dm_view.scale(2, 2)
    assert proto.dm_view.zoom() == 2
    assert proto.player_view.zoom() == 1


def test_single_screen_runs_windowed(app, proto):
    if len(app.screens()) > 1:
        pytest.skip("Mehrere Bildschirme vorhanden")
    assert choose_player_screen(app) is None
    assert proto.show(app) is False
    assert not proto.player_view.isFullScreen()
    proto.player_view.close()
    proto.dm_view.hide()
