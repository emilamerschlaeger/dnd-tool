"""Tests für Plan 42 (Nachtrag T1, E-156): Token-Bilder mit rotem Ring. Ring wird erkannt und
liegt auf dem Token-Rand, Überstand ist sichtbar und im Spielerfenster auf den gesehenen
Bereich zugeschnitten, kein schwarzer Rand, Spielerfiguren wie bisher. Mit selbst erzeugten
Bildern nach dem Muster der Beispielbilder von Emil, dazu ein lesender Lauf mit ihnen."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QBuffer, QIODevice, QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import PlayerFog, PlayerSnapshot, PlayerToken  # noqa: E402
from dnd_tool.ui_common.images import (  # noqa: E402
    TokenImageCache,
    decode_image,
    find_ring,
    trim_transparent,
)
from dnd_tool.ui_player.renderer import PlayerRenderer  # noqa: E402

RED = QColor(200, 30, 30)
OVERHANG = QColor(0, 220, 0)
ASSETS = Path(__file__).resolve().parents[1] / "assets" / "tokens"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def ring_image(
    size=400,
    radius=120,
    thickness=14,
    overhang=True,
    arc=360,
    filled=False,
    ring=True,
) -> QImage:
    """Rund freigestelltes Bild wie die Monster-Bilder: Motiv im Kreis, roter Ring außen
    (schattiert), grüner Überstand nach links über den Ring hinaus."""
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    c = size / 2
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(60, 80, 140))
    p.drawEllipse(QPointF(c, c), radius - thickness / 2, radius - thickness / 2)
    if overhang:
        p.setBrush(OVERHANG)
        p.drawRect(QRectF(c - radius - 70, c - 15, 90, 30))
    if ring:
        if filled:
            p.setBrush(RED)
            p.drawEllipse(QPointF(c, c), radius, radius)
        else:
            for i, shade in enumerate((170, 200, 225, 200, 160)):
                pen = QPen(QColor(shade, 25, 25), thickness / 5)
                pen.setCapStyle(Qt.PenCapStyle.FlatCap)
                p.setPen(pen)
                p.setBrush(Qt.BrushStyle.NoBrush)
                r = radius - thickness / 10 - i * thickness / 5
                p.drawArc(QRectF(c - r, c - r, 2 * r, 2 * r), 0, int(arc * 16))
    p.end()
    return image


def png(image: QImage) -> bytes:
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    assert image.save(buffer, "PNG")
    return bytes(buffer.data())


# --- Erkennung ---


def test_ring_found_with_outer_radius(qapp):
    image = trim_transparent(ring_image())
    ring = find_ring(image)
    assert ring is not None
    assert abs(ring.radius - 120) <= 1.5
    # Mitte nach dem Abschneiden der durchsichtigen Ränder (Überstand links)
    assert abs(ring.cy - image.height() / 2) <= 1.5


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(ring=False),
        dict(arc=180),
        dict(filled=True),
        dict(radius=40, overhang=False),
    ],
    ids=["ohne_ring", "halber_ring", "rote_scheibe", "zu_klein"],
)
def test_no_ring_detected(qapp, kwargs):
    assert find_ring(trim_transparent(ring_image(**kwargs))) is None


def test_plain_photo_has_no_ring(qapp):
    image = QImage(300, 200, QImage.Format.Format_RGB32)
    image.fill(QColor(180, 40, 40))  # einfarbig rot, kein Ring
    assert find_ring(image) is None


@pytest.mark.skipif(not ASSETS.is_dir(), reason="Beispielbilder von Emil fehlen")
@pytest.mark.parametrize("name", ["Aarakocra Aeromancer.webp", "Adult Blue Dragon.webp"])
def test_examples_of_emil_have_ring(qapp, name):
    """Nur lesend: Die Beispielbilder werden erkannt, Ring etwa 90 Prozent der Breite."""
    path = ASSETS / name
    if not path.is_file():
        pytest.skip("Beispielbild fehlt")
    image = trim_transparent(decode_image(path.read_bytes()))
    ring = find_ring(image)
    assert ring is not None
    assert abs(ring.radius - 230) <= 3


# --- Lage im Token ---


def test_ring_pixmap_puts_ring_on_token_edge(qapp):
    cache = TokenImageCache()
    data = png(ring_image())
    shown = cache.token_pixmap("m", data, 100, "#d03030", allow_ring=True)
    assert shown is not None and shown.ring
    assert abs(shown.radius - 50) <= 0.5
    image = shown.pixmap.toImage()
    # knapp innerhalb des Token-Rands rechts: rot; knapp außerhalb: durchsichtig
    x_in = round(shown.center_x + shown.radius - 2)
    x_out = round(shown.center_x + shown.radius + 2)
    y = round(shown.center_y)
    assert QColor(image.pixel(x_in, y)).red() > 140
    assert QColor.fromRgba(image.pixel(x_out, y)).alpha() == 0
    # Überstand links außerhalb des Token-Kreises ist im Bild
    x_over = round(shown.center_x - shown.radius - 10)
    assert QColor(image.pixel(x_over, y)).green() > 150


def test_without_allow_ring_round_as_before(qapp):
    cache = TokenImageCache()
    shown = cache.token_pixmap("m", png(ring_image()), 100, "#d03030", allow_ring=False)
    assert not shown.ring and shown.pixmap.width() == 100


# --- Fenster ---


def make_map(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    image = QImage(600, 400, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = folder / "karte.png"
    assert image.save(str(path))
    return path


@pytest.fixture
def app(qapp, tmp_path):
    a = App(make_map(tmp_path / "assets"), base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, 100))
    a.dm_window.refresh_actions()
    yield a
    a.player_window.close()
    a.dm_window.hide()


def add_image_token(a: App, x: float, y: float, player: bool = False) -> str:
    token = a.scene.create_token(x, y, "#d03030")
    a.scene.set_token_image(token.id, "monster.png", png(ring_image()))
    if player:
        a.scene.set_gives_vision(token.id, True)
    a.scene.set_visibility(token.id, True)
    return token.id


def test_dm_ring_image_without_black_border(app):
    tid = add_image_token(app, 250, 250)
    item = app.dm_renderer.items[tid]
    assert item.image_item is not None
    assert item.pen().style() == Qt.PenStyle.NoPen
    # Ring auf dem Token-Rand: Bildbreite im Token größer als der Durchmesser (Überstand)
    shown = item.image_item.pixmap().width() * item.image_item.scale()
    assert shown > item.rect().width()


def test_dm_player_figure_keeps_round_image_and_border(app):
    tid = add_image_token(app, 250, 250, player=True)
    item = app.dm_renderer.items[tid]
    assert item.pen().style() != Qt.PenStyle.NoPen
    shown = item.image_item.pixmap().width() * item.image_item.scale()
    assert abs(shown - item.rect().width()) < 0.5


def test_dm_click_on_overhang_does_not_grab_token(app):
    tid = add_image_token(app, 350, 250)
    win = app.dm_window
    win.resize(900, 700)
    win.show()
    QApplication.processEvents()
    win.view.resetTransform()
    win.view.centerOn(300, 200)
    token = app.scene.tokens[tid]
    r = app.scene.token_diameter(token) / 2
    over = win.view.mapFromScene(token.x - r - 10, token.y)  # Überstand links
    vp = win.view.viewport()
    QTest.mousePress(vp, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, over)
    QTest.mouseMove(vp, over + over.__class__(60, 40))
    QTest.mouseRelease(
        vp, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, over + over.__class__(60, 40)
    )
    QApplication.processEvents()
    assert (app.scene.tokens[tid].x, app.scene.tokens[tid].y) == (token.x, token.y)


# --- Spielerfenster: Zuschnitt auch für den Überstand (Lecktest) ---

W, H = 600, 400
MW, MH = W // 4, H // 4


def snapshot(levels: bytes, tokens: tuple) -> PlayerSnapshot:
    return PlayerSnapshot(
        map_width=W,
        map_height=H,
        tokens=tokens,
        fog=PlayerFog(
            version=1,
            all_covered=not any(levels),
            all_revealed=all(v == 2 for v in levels),
            mask_width=MW,
            mask_height=MH,
            mask=bytes(1 if v else 0 for v in levels),
            levels=levels,
        ),
    )


def render(renderer: PlayerRenderer) -> QImage:
    image = QImage(W, H, QImage.Format.Format_ARGB32)
    image.fill(QColor("white"))
    p = QPainter(image)
    renderer.scene.render(p, QRectF(0, 0, W, H), QRectF(0, 0, W, H))
    p.end()
    return image


@pytest.mark.parametrize("player", [False, True])
def test_player_overhang_clipped_to_seen_area(qapp, player):
    """Monster rechts von der Grenze des gesehenen Bereichs (x ab 240 gesehen), Überstand
    ragt nach links ins Ungesehene: dort nur Fog, nie der grüne Überstand. Spielerfiguren
    werden nicht zugeschnitten, zeigen aber auch keinen Überstand (altes System)."""
    pixmap = QPixmap(W, H)
    pixmap.fill(QColor("#808080"))
    renderer = PlayerRenderer(pixmap)
    levels = bytearray(MW * MH)
    for row in range(MH):
        for col in range(60, MW):  # x ab 240 gesehen
            levels[row * MW + col] = 2
    data = png(ring_image())
    token = PlayerToken("m", 300, 200, "#d03030", 100, data, "bild", player)
    renderer.apply(snapshot(bytes(levels), (token,)))
    renderer.finish_fades()
    image = render(renderer)
    hidden = QColor(image.pixel(225, 200))  # Überstand, aber ungesehen
    assert not (hidden.green() > 150 and hidden.red() < 100)
    # Positivkontrolle: alles gesehen, Überstand bei Monstern sichtbar
    renderer.apply(snapshot(bytes([2]) * (MW * MH), (token,)))
    renderer.finish_fades()
    shown = QColor(render(renderer).pixel(225, 200))
    overhang_visible = shown.green() > 150 and shown.red() < 100
    assert overhang_visible is (not player)
