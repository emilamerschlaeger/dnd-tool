"""Tests für Token-Bilder in den Fenstern (Einheit 8b, T1, E-047, E-048), offscreen."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QBuffer, QIODevice  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene  # noqa: E402
from dnd_tool.ui_common.images import TokenImageCache, decode_image, round_pixmap  # noqa: E402
from dnd_tool.ui_dm.renderer import DmRenderer, DmTokenImageItem  # noqa: E402
from dnd_tool.ui_player.renderer import PlayerRenderer, PlayerTokenImageItem  # noqa: E402

SECRET = "GEHEIM"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def png_bytes(width=200, height=120, color="green", fmt="PNG") -> bytes:
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    assert image.save(buffer, fmt)
    return bytes(buffer.data())


# --- Bildhelfer in ui_common ---


def test_decode_and_reject(qapp):
    assert decode_image(png_bytes()) is not None
    assert decode_image(b"kein Bild") is None
    assert decode_image(b"") is None


@pytest.mark.parametrize("fmt", ["PNG", "JPG", "BMP", "WEBP"])
def test_supported_formats(qapp, fmt):
    assert decode_image(png_bytes(fmt=fmt)) is not None


def test_large_image_is_downscaled_when_decoding(qapp):
    image = decode_image(png_bytes(4000, 2000))
    assert max(image.width(), image.height()) == 1024


def test_round_pixmap_corners_transparent_center_opaque(qapp):
    pixmap = round_pixmap(decode_image(png_bytes(200, 120)), 100)
    assert (pixmap.width(), pixmap.height()) == (100, 100)
    image = pixmap.toImage()
    assert QColor.fromRgba(image.pixel(0, 0)).alpha() == 0
    assert QColor.fromRgba(image.pixel(99, 99)).alpha() == 0
    center = QColor.fromRgba(image.pixel(50, 50))
    assert center.alpha() == 255 and center.green() > 100


def test_cache_decodes_once_per_id(qapp):
    cache = TokenImageCache()
    data = png_bytes()
    for diameter in (50, 50.2, 100, 50):
        assert cache.pixmap("a", data, diameter) is not None
    assert cache.decodes == 1
    assert cache.pixmap("kaputt", b"x", 50) is None
    cache.keep_only({"a"})
    assert cache.image_ids == {"a"}


# --- Spielerfenster ---


def player_case():
    scene = Scene(400, 300)
    scene.release_to_players()
    scene.set_grid(Grid(0, 0, 50))
    scene.reveal_all()
    token = scene.create_token(125, 125, "#d03030")
    r = PlayerRenderer(QPixmap(400, 300))
    scene.subscribe(lambda: r.apply(project(scene)))
    return scene, token.id, r


def image_items(scene_items, cls):
    return [i for i in scene_items if isinstance(i, cls)]


def test_player_shows_round_image_with_border_in_token_color(qapp):
    scene, tid, r = player_case()
    scene.set_visibility(tid, True)
    scene.set_token_image(tid, "C:/a.png", png_bytes())
    item = r.items[tid]
    assert item.image_item is not None
    assert item.pen().color().name() == "#000000"  # schwarzer Rand (Wunsch Emil)
    shown = item.image_item.pixmap().width() * item.image_item.scale()
    assert shown == pytest.approx(50)  # 1 Feld
    scene.set_token_size(tid, 2.0)
    shown = item.image_item.pixmap().width() * item.image_item.scale()
    assert shown == pytest.approx(100)
    scene.clear_token_image(tid)
    assert item.image_item is None
    assert image_items(r.scene.items(), PlayerTokenImageItem) == []


def test_hidden_token_image_never_reaches_player(qapp):
    scene, tid, r = player_case()
    scene.set_token_image(tid, f"C:/{SECRET}.png", png_bytes())  # Token ist versteckt
    assert tid not in r.items
    assert r.images.image_ids == set()
    assert image_items(r.scene.items(), PlayerTokenImageItem) == []


def test_image_cache_forgets_when_token_hidden_again(qapp):
    scene, tid, r = player_case()
    scene.set_token_image(tid, "C:/a.png", png_bytes())
    scene.set_visibility(tid, True)
    assert len(r.images.image_ids) == 1
    scene.set_visibility(tid, False)
    assert r.images.image_ids == set()
    assert image_items(r.scene.items(), PlayerTokenImageItem) == []


def test_broken_image_shows_color_circle(qapp):
    scene, tid, r = player_case()
    scene.set_visibility(tid, True)
    scene.set_token_image(tid, "C:/kaputt.png", b"kein Bild")
    item = r.items[tid]
    assert item.image_item is None
    assert item.brush().color().name() == "#d03030"


def test_moving_does_not_decode_again(qapp):
    scene, tid, r = player_case()
    scene.set_visibility(tid, True)
    scene.set_token_image(tid, "C:/a.png", png_bytes())
    before = r.images.decodes
    for i in range(10):
        scene.move_token(tid, 130 + i, 125)
    assert r.images.decodes == before


def test_no_path_in_player_scene(qapp):
    scene, tid, r = player_case()
    scene.set_visibility(tid, True)
    scene.set_token_image(tid, f"C:/bilder/{SECRET}_Falle.png", png_bytes())
    for item in r.scene.items():
        assert item.toolTip() == ""
        for key in range(4):
            assert item.data(key) is None
    assert SECRET not in repr(project(scene))


# --- DM-Fenster ---


def test_dm_shows_image_also_for_hidden_tokens(qapp):
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    tid = scene.create_token(125, 125, "#3050d0").id
    r = DmRenderer(scene, QPixmap(400, 300))
    scene.set_token_image(tid, "C:/a.png", png_bytes())
    item = r.items[tid]
    assert isinstance(item.image_item, DmTokenImageItem)
    assert item.opacity() < 1.0  # versteckt: halbtransparent
    scene.remove_token(tid)
    assert r.images.image_ids == set()


# --- Bedienung über die App ---


@pytest.fixture
def img_app(qapp, tmp_path):
    base = tmp_path / "repo"
    (base / "assets" / "tokens").mkdir(parents=True)
    map_path = base / "assets" / "karte.png"
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    assert image.save(str(map_path))
    a = App(map_path, base_dir=base)
    a.scene.set_grid(Grid(0, 0, 50))
    a.scene.reveal_all()
    token = a.scene.create_token(125, 125, "#d03030")
    a.scene.set_visibility(token.id, True)
    yield a, token.id, base
    a.player_window.close()
    a.dm_window.hide()


def find_action(menu, text):
    for action in menu.actions():
        if action.text() == text:
            return action
    return None


def test_choose_image_via_menu(img_app, monkeypatch):
    a, tid, base = img_app
    path = base / "assets" / "tokens" / "goblin.png"
    path.write_bytes(png_bytes())
    seen = []
    monkeypatch.setattr(a.dm_window, "ask_token_image", lambda start: seen.append(start) or path)
    menu = a.dm_window.token_menu(tid)
    assert not find_action(menu, "Bild entfernen").isEnabled()
    find_action(menu, "Bild wählen …").trigger()
    assert seen == [base / "assets" / "tokens"]
    assert a.scene.tokens[tid].image_path == path.resolve().as_posix()
    assert a.player_renderer.items[tid].image_item is not None
    assert a.dm_renderer.items[tid].image_item is not None
    find_action(a.dm_window.token_menu(tid), "Bild entfernen").trigger()
    assert a.scene.tokens[tid].image_path is None
    assert a.player_renderer.items[tid].image_item is None


def test_choosing_non_image_is_rejected(img_app, monkeypatch):
    a, tid, base = img_app
    bad = base / "assets" / "tokens" / "notiz.png"
    bad.write_bytes(b"kein Bild")
    errors = []
    monkeypatch.setattr(a.dm_window, "ask_token_image", lambda start: bad)
    monkeypatch.setattr(a.dm_window, "show_error", lambda t, m: errors.append(m))
    a.choose_token_image(tid)
    assert errors and "notiz.png" in errors[0]
    assert a.scene.tokens[tid].image_path is None


def test_image_outside_repo_gives_backup_hint(img_app, monkeypatch, tmp_path_factory):
    a, tid, _ = img_app
    outside = tmp_path_factory.mktemp("woanders") / "drache.png"
    outside.write_bytes(png_bytes())
    monkeypatch.setattr(a.dm_window, "ask_token_image", lambda start: outside)
    a.choose_token_image(tid)
    assert "nicht im Backup" in a.dm_window.statusBar().currentMessage()


def test_saved_scene_with_broken_image_warns_on_load(img_app, monkeypatch):
    a, tid, base = img_app
    path = base / "assets" / "tokens" / "goblin.png"
    path.write_bytes(png_bytes())
    monkeypatch.setattr(a.dm_window, "ask_token_image", lambda start: path)
    a.choose_token_image(tid)
    monkeypatch.setattr(a.dm_window, "ask_scene_name", lambda s: "Bilder")
    a.dm_window.action_save.trigger()
    path.write_bytes(b"kaputt")  # Datei durch Nicht-Bild ersetzt
    warnings = []
    monkeypatch.setattr(a.dm_window, "show_warning", lambda t, m: warnings.append(m))
    a.load("Bilder")
    text = " ".join(warnings)
    assert "geändert" in text and "kein lesbares Bild" in text
    a.dm_window.action_release.trigger()
    assert a.player_renderer.items[tid].image_item is None  # Farbkreis


def test_fourteen_large_image_tokens_move_fast(img_app):
    import time

    a, _, base = img_app
    ids = []
    for i in range(14):
        data = png_bytes(4000, 3000, QColor.fromHsv(i * 25, 200, 200).name())
        token = a.scene.create_token(25 + 25 * (i % 14), 200, "#d03030")
        a.scene.set_visibility(token.id, True)
        start = time.perf_counter()
        a.scene.set_token_image(token.id, f"C:/bild{i}.png", data)
        ids.append(token.id)
    setup_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    moves = 0
    for step in range(20):
        for token_id in ids:
            a.dm_renderer.items[token_id].setPos(30 + step * 5, 40 + step * 5)
            moves += 1
    per_move = (time.perf_counter() - start) * 1000 / moves
    print(
        f"14 Bild-Tokens (4000 px): letztes Bild setzen {setup_ms:.0f} ms, "
        f"Bewegung {per_move:.2f} ms"
    )
    assert per_move < 10
