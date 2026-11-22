"""Tests für F8: Tokens am Fog-Rand abschneiden (Entscheidung Emil, 2026-11-23)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QPointF, QRectF  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import PlayerRenderer, seen_region  # noqa: E402

RED = "#d03030"
GREEN = "#30a040"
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


def white_map():
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    return QPixmap.fromImage(image)


def render(renderer):
    image = QImage(400, 300, QImage.Format.Format_ARGB32)
    image.fill(QColor("magenta"))
    painter = QPainter(image)
    renderer.scene.render(painter, QRectF(0, 0, 400, 300), QRectF(0, 0, 400, 300))
    painter.end()
    return image


def color_at(image, x, y):
    return QColor(image.pixel(x, y)).name()


def test_seen_region_matches_levels(qapp):
    levels = np.zeros((10, 20), dtype=np.uint8)
    levels[2:5, 3:9] = 2
    levels[6:8, 10:12] = 1  # erkundet gehört nicht dazu
    path = seen_region(levels, 4)
    assert path.contains(QPointF(3 * 4 + 1, 2 * 4 + 1)) and path.contains(
        QPointF(8 * 4 + 3, 4 * 4 + 3)
    )
    assert not path.contains(QPointF(9 * 4 + 1, 2 * 4 + 1))  # rechts daneben
    assert not path.contains(QPointF(10 * 4 + 1, 6 * 4 + 1))  # erkundet
    assert not path.contains(QPointF(3 * 4 + 1, 5 * 4 + 1))  # darunter
    assert seen_region(np.zeros((4, 4), dtype=np.uint8), 4).isEmpty()


def test_monster_cut_at_fog_edge_with_brush(qapp):
    """Pinsel: Mitte aufgedeckt, ein Teil des Monsters im Fog: nur der helle Teil zu sehen."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.add_token(Token("orc", 200, 150, RED, True, 50))
    scene.paint_circles([(170, 150)], 40, reveal=True)  # deckt bis x = 210 auf
    scene.release_to_players()
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(project(scene))
    assert "orc" in renderer.items
    image = render(renderer)
    assert color_at(image, 195, 150) == RED  # im Aufgedeckten
    assert color_at(image, 218, 150) == "#000000"  # im Fog: abgeschnitten


def make_auto_scene():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.set_vision_provider(vision_provider(scene))
    scene.set_walls(ROOM)
    scene.add_token(Token("pc", 175, 175, GREEN, True, 40, gives_vision=True))
    scene.release_to_players()
    scene.set_auto_vision(True)
    return scene


def test_monster_cut_to_currently_seen_with_auto_vision(qapp):
    """Monster mit Mehrheit im Raum, Rest hinter der geschlossenen Tür (erkundet): nur der
    gesehene Teil ist zu sehen, im nur Erkundeten verschwindet es (Wunsch Emil)."""
    scene = make_auto_scene()
    scene.toggle_door("t")
    scene.toggle_door("t")  # zweiter Raum jetzt erkundet (Stufe 1)
    scene.add_token(Token("orc", 290, 175, RED, True, 50))  # 265..315: Mehrheit im Raum
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000", explored_dim=50))
    renderer.apply(project(scene))
    assert "orc" in renderer.items
    image = render(renderer)
    assert color_at(image, 285, 175) == RED  # im gesehenen Raum
    assert color_at(image, 310, 175) != RED  # hinter der Tür, nur erkundet: abgeschnitten


def test_player_figure_always_whole(qapp):
    """Spielerfiguren immer ganz und hell, auch im Fog (Entscheidung Emil, F8)."""
    scene = make_auto_scene()
    scene.add_token(Token("far", 40, 40, GREEN, True, 40, gives_vision=True))  # außerhalb
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    snapshot = project(scene)
    assert {t.id for t in snapshot.tokens if t.player} == {"pc", "far"}
    renderer.apply(snapshot)
    image = render(renderer)
    assert color_at(image, 40, 40) == GREEN  # im Fog, trotzdem ganz zu sehen
    assert renderer.items["far"].parentItem() is None
    assert renderer.items["pc"].zValue() > renderer.clip_layer.zValue()


def test_clip_follows_level_changes(qapp):
    scene = make_auto_scene()
    scene.add_token(Token("orc", 340, 175, RED, True, 50))
    scene.toggle_door("t")
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(project(scene))
    assert color_at(render(renderer), 335, 175) == RED  # Tür offen: gesehen
    scene.toggle_door("t")
    renderer.apply(project(scene))
    assert "orc" not in renderer.items  # Halbe-Felder-Regel: weg


def test_flag_switch_moves_token_between_layers(qapp):
    scene = make_auto_scene()
    renderer = PlayerRenderer(white_map())
    renderer.apply(project(scene))
    assert renderer.items["pc"].parentItem() is None
    scene.set_gives_vision("pc", False)
    scene.set_gives_vision("pc", True)
    scene.tokens["pc"].gives_vision = False  # direkt, ohne Neuberechnung der Sicht
    renderer.apply(project(scene))
    assert renderer.items["pc"].parentItem() is renderer.clip_layer


def test_covered_scene_shows_no_monster_layer(qapp):
    scene = Scene(400, 300)
    scene.add_token(Token("orc", 200, 150, RED, True, 50))
    scene.reveal_all()
    scene.release_to_players()
    renderer = PlayerRenderer(white_map())
    renderer.apply(project(scene))
    scene.cover_all()
    renderer.apply(project(scene))
    assert renderer.clip_layer.shape().isEmpty()


def test_player_figure_whole_in_fog_with_brush(qapp):
    """E-080 (Praxischeck F8): Auch bei ausgeschalteter Sicht ist eine Spielerfigur im Fog
    ganz zu sehen. Ein Monster mit Mitte im Fog bleibt weg (Mittelpunkt-Regel)."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.add_token(Token("pc", 60, 60, GREEN, True, 40, gives_vision=True))
    scene.add_token(Token("orc", 340, 60, RED, True, 40))
    scene.add_token(Token("hidden_pc", 340, 240, GREEN, False, 40, gives_vision=True))
    scene.paint_circles([(200, 150)], 60, reveal=True)
    scene.release_to_players()
    snapshot = project(scene)
    assert {t.id for t in snapshot.tokens} == {"pc"}  # versteckte Figur und Monster fehlen
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(snapshot)
    image = render(renderer)
    assert color_at(image, 60, 60) == GREEN and color_at(image, 75, 60) == GREEN


def test_doorway_monster_cut_to_room_part(qapp):
    """E-081 mit F8: Monster in der Türöffnung, Tür zu. Es bleibt im Spielerbild, aber nur
    der Teil im gesehenen Raum ist zu sehen, hinter der Tür nichts."""
    scene = make_auto_scene()
    scene.add_token(Token("orc", 310, 175, RED, True, 50))  # Feld 285 bis 335
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(project(scene))
    assert "orc" in renderer.items
    image = render(renderer)
    assert color_at(image, 292, 175) == RED  # im Raum
    for x in (304, 315, 330):
        assert color_at(image, x, 175) != RED, x  # hinter der geschlossenen Tür
