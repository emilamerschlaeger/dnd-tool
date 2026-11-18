"""Tests für die Wand-Ebene im DM-Fenster (Einheit 20, W1a), offscreen."""

import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.ui_dm.renderer import (  # noqa: E402
    DOOR_CLOSED_COLOR,
    DOOR_OPEN_COLOR,
    WALL_COLOR,
    WALL_WIDTH_PX,
    Z_FOG,
    Z_WALLS,
    DmRenderer,
    DmTokenItem,
)

SECRET = "GEHEIM"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


WALLS = [
    Wall("w1", 0, 0, 300, 0),
    Wall("w2", 300, 0, 300, 200),
    Wall("t1", 0, 100, 0, 200, DOOR, False),
    Wall("t2", 100, 200, 200, 200, DOOR, True),
]


def test_layers_show_walls_and_doors_by_kind(qapp):
    model = Scene(400, 300)
    renderer = DmRenderer(model, QPixmap(400, 300))
    assert all(renderer.wall_segments(n) == [] for n in renderer.wall_layers)
    model.set_walls(WALLS)
    assert renderer.wall_segments("walls") == [(0, 0, 300, 0), (300, 0, 300, 200)]
    assert renderer.wall_segments("doors_closed") == [(0, 100, 0, 200)]
    assert renderer.wall_segments("doors_open") == [(100, 200, 200, 200)]
    model.set_walls([])
    assert all(renderer.wall_segments(n) == [] for n in renderer.wall_layers)


def test_layer_pens_colors_and_cosmetic_width(qapp):
    renderer = DmRenderer(Scene(400, 300), QPixmap(400, 300))
    expected = {
        "walls": (WALL_COLOR, Qt.PenStyle.SolidLine),
        "doors_closed": (DOOR_CLOSED_COLOR, Qt.PenStyle.SolidLine),
        "doors_open": (DOOR_OPEN_COLOR, Qt.PenStyle.DashLine),
    }
    for name, (color, style) in expected.items():
        layer = renderer.wall_layers[name]
        pen = layer.pen()
        assert pen.color().name() == color and pen.style() == style
        assert pen.isCosmetic() and pen.widthF() == WALL_WIDTH_PX
        assert layer.zValue() == Z_WALLS > Z_FOG
        assert layer.acceptedMouseButtons() == Qt.MouseButton.NoButton
    assert WALL_COLOR == "#ff8000"


def test_redraw_only_on_wall_change(qapp, monkeypatch):
    model = Scene(400, 300)
    renderer = DmRenderer(model, QPixmap(400, 300))
    model.set_walls(WALLS)
    calls = []
    monkeypatch.setattr(renderer, "_draw_walls", lambda: calls.append(1))
    model.reveal_all()
    model.create_token(50, 50, "#d03030")
    assert calls == []
    model.set_walls(WALLS[:1])
    assert calls == [1]


def test_token_on_wall_stays_draggable(qapp):
    """Die Wand-Ebene liegt über den Tokens, darf aber keine Klicks schlucken."""
    model = Scene(400, 300)
    renderer = DmRenderer(model, QPixmap(400, 300))
    model.add_token(Token("a", 150, 0, "#d03030", True, 40))
    model.set_walls(WALLS)
    under = renderer.scene.items(QPointF(150, 0))  # oberstes zuerst
    assert any(i in renderer.wall_layers.values() for i in under)
    clickable = [i for i in under if i.acceptedMouseButtons() & Qt.MouseButton.LeftButton]
    assert isinstance(clickable[0], DmTokenItem)


@pytest.fixture
def map_path(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    assert image.save(str(path))
    return path


@pytest.fixture
def app(map_path):
    a = App(map_path)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def test_walls_never_reach_player_scene(app):
    """Kennwort-Test über den ganzen Weg: Wände nur in der DM-Szene."""
    app.scene.set_grid(Grid(0, 0, 50))
    app.dm_window.action_reveal.trigger()
    app.scene.release_to_players()
    before = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    app.scene.set_walls(
        [Wall(SECRET, 10, 10, 200, 10), Wall(f"{SECRET}2", 10, 50, 90, 50, DOOR, True)]
    )
    after = sorted(type(i).__name__ for i in app.player_renderer.scene.items())
    assert after == before
    assert app.dm_renderer.wall_segments("walls") == [(10, 10, 200, 10)]
    for item in app.player_renderer.scene.items():
        assert SECRET not in repr(item.data(0)) and SECRET not in item.toolTip()


def test_drag_stays_fast_with_1500_walls(qapp):
    """Leistung: 1500 Wände bremsen das Ziehen eines Tokens nicht."""
    model = Scene(4800, 4000)
    model.set_grid(Grid(0, 0, 100))
    walls = [
        Wall(f"w{i}", (i % 48) * 100, (i // 48) * 100, (i % 48) * 100 + 100, (i // 48) * 100)
        for i in range(1500)
    ]
    model.set_walls(walls)
    renderer = DmRenderer(model, QPixmap(4800, 4000))
    token = model.create_token(250, 250, "#d03030")
    start = time.perf_counter()
    for step in range(60):
        model.move_token(token.id, 250 + step * 10, 250)
    per_move_ms = (time.perf_counter() - start) / 60 * 1000
    assert per_move_ms < 16
    assert len(renderer.wall_segments("walls")) == 1500
