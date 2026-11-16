"""Tests für Einheit 10: Token kopieren (T7) und Token-Farbe hinter Bildern (Nachtrag T1)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QBuffer, QIODevice  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene, _ring_offsets  # noqa: E402
from dnd_tool.ui_common.images import TokenImageCache, decode_image, round_pixmap  # noqa: E402
from dnd_tool.ui_player.renderer import PlayerRenderer  # noqa: E402

SECRET = "GEHEIM"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def scene_with(visible=True) -> tuple[Scene, str]:
    scene = Scene(1000, 800)
    scene.release_to_players()
    scene.set_grid(Grid(0, 0, 100))
    scene.reveal_all()
    token = scene.create_token(450, 450, "#d03030", 1.0)
    scene.set_visibility(token.id, visible)
    return scene, token.id


# --- Kopieren (T7) ---


def test_ring_order_straight_before_diagonal():
    assert _ring_offsets(1)[:4] == [(1, 0), (0, 1), (-1, 0), (0, -1)]
    assert set(_ring_offsets(1)[4:]) == {(1, 1), (1, -1), (-1, 1), (-1, -1)}
    assert len(_ring_offsets(2)) == 16


def test_duplicate_copies_properties_and_gets_new_id():
    scene, tid = scene_with()
    scene.set_token_size(tid, 2.0)
    scene.set_token_image(tid, "C:/goblin.png", b"bild")
    calls = []
    scene.subscribe(lambda: calls.append(1))
    copy = scene.duplicate_token(tid)
    source = scene.tokens[tid]
    assert copy.id != tid and copy.id in scene.tokens
    assert (copy.color, copy.size_cells) == (source.color, source.size_cells)
    assert source.visible_to_players and not copy.visible_to_players  # Kopie immer versteckt
    assert (copy.image_path, copy.image_sha256) == (source.image_path, source.image_sha256)
    assert scene.image_data(copy) == b"bild"
    assert calls == [1]  # eine einzige Änderung


def test_copy_lands_in_free_neighbour_cell():
    scene, tid = scene_with()
    first = scene.duplicate_token(tid)
    assert (first.x, first.y) == (550, 450)  # rechts
    second = scene.duplicate_token(tid)
    assert (second.x, second.y) == (450, 550)  # unten, weil rechts belegt
    third = scene.duplicate_token(tid)
    assert (third.x, third.y) == (350, 450)  # links


def test_copy_at_map_edge_stays_on_map():
    scene, tid = scene_with()
    scene.move_token(tid, 950, 750)  # Ecke unten rechts
    copy = scene.duplicate_token(tid)
    assert 0 <= copy.x < 1000 and 0 <= copy.y < 800
    assert (copy.x, copy.y) == (850, 750)  # links, weil rechts und unten außerhalb


def test_copy_of_large_token_keeps_distance():
    scene, tid = scene_with()
    scene.set_token_size(tid, 2.0)
    source = scene.tokens[tid]
    copy = scene.duplicate_token(tid)
    assert abs(copy.x - source.x) == 200 or abs(copy.y - source.y) == 200


def test_copy_of_hidden_token_stays_hidden():
    scene, tid = scene_with(visible=False)
    scene.tokens[tid].color = "#123456"
    copy = scene.duplicate_token(tid)
    assert not copy.visible_to_players
    assert project(scene).tokens == ()


def test_copy_without_grid_offsets_by_diameter():
    scene = Scene(1000, 800)
    from dnd_tool.core.scene import Token

    scene.add_token(Token("a", 100, 100, "#ffffff", diameter=60))
    copy = scene.duplicate_token("a")
    assert (copy.x, copy.y) == (160, 100)


def test_copy_survives_save_and_load(tmp_path):
    from dnd_tool.storage.scene_file import load_scene, save_scene

    scene, tid = scene_with()
    copy = scene.duplicate_token(tid)
    file = tmp_path / "scene.json"
    save_scene(scene, tmp_path / "karte.png", file, tmp_path)
    loaded = load_scene(file, tmp_path).scene
    assert copy.id in loaded.tokens
    assert loaded.create_token(10, 10, "#000000").id not in {tid, copy.id}


# --- Token-Farbe hinter durchsichtigen Bildstellen (Nachtrag T1) ---


def half_transparent_png() -> bytes:
    """Linke Hälfte grün, rechte Hälfte völlig durchsichtig."""
    image = QImage(100, 100, QImage.Format.Format_ARGB32)
    image.fill(QColor(0, 0, 0, 0))
    for x in range(50):
        for y in range(100):
            image.setPixelColor(x, y, QColor("green"))
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    assert image.save(buffer, "PNG")
    return bytes(buffer.data())


def test_transparent_image_parts_show_token_color(qapp):
    image = decode_image(half_transparent_png())
    pixmap = round_pixmap(image, 100, "#d03030").toImage()
    right = QColor.fromRgba(pixmap.pixel(80, 50))
    left = QColor.fromRgba(pixmap.pixel(20, 50))
    assert right.name() == "#d03030" and right.alpha() == 255
    assert left.green() > 100 and left.red() < 50
    assert QColor.fromRgba(pixmap.pixel(0, 0)).alpha() == 0  # außerhalb des Kreises


def test_color_change_redraws_image_background(qapp):
    cache = TokenImageCache()
    data = half_transparent_png()
    red = cache.pixmap("a", data, 100, "#d03030").toImage()
    blue = cache.pixmap("a", data, 100, "#3050d0").toImage()
    assert QColor.fromRgba(red.pixel(80, 50)).name() == "#d03030"
    assert QColor.fromRgba(blue.pixel(80, 50)).name() == "#3050d0"
    assert cache.decodes == 1


def test_player_token_image_uses_token_color(qapp):
    scene, tid = scene_with()
    r = PlayerRenderer(QPixmap(1000, 800))
    scene.subscribe(lambda: r.apply(project(scene)))
    scene.set_token_image(tid, "C:/halb.png", half_transparent_png())
    item = r.items[tid].image_item
    image = item.pixmap().toImage()
    x = int(image.width() * 0.8)
    assert QColor.fromRgba(image.pixel(x, image.height() // 2)).name() == "#d03030"
    scene.set_token_color(tid, "#3050d0")
    image = r.items[tid].image_item.pixmap().toImage()
    assert QColor.fromRgba(image.pixel(x, image.height() // 2)).name() == "#3050d0"


def test_whole_image_visible_inside_circle(qapp):
    """Wunsch Emil (2026-11-16): Bild vollständig sichtbar, Rest in Token-Farbe."""
    image = QImage(200, 100, QImage.Format.Format_RGB32)
    image.fill(QColor("green"))
    for x in range(10):
        for y in range(10):
            image.setPixelColor(x, y, QColor("yellow"))  # Ecke oben links
            image.setPixelColor(199 - x, 99 - y, QColor("yellow"))  # Ecke unten rechts
    pixmap = round_pixmap(image, 100, "#d03030").toImage()
    colors = {QColor.fromRgba(pixmap.pixel(x, y)).name() for x in range(100) for y in range(100)}
    assert "#ffff00" in colors  # beide Ecken des Bildes sind zu sehen, nichts abgeschnitten
    assert QColor.fromRgba(pixmap.pixel(50, 8)).name() == "#d03030"  # oben frei: Token-Farbe
    assert QColor.fromRgba(pixmap.pixel(50, 50)).name() == "#008000"  # Mitte: Bild
