"""Tests für Einheit 28a: glatte Fog-Kante der Karte (E-092, E-093)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QRectF  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.core.player_snapshot import PlayerFog, PlayerSnapshot, PlayerToken  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import (  # noqa: E402
    PlayerRenderer,
    Reduced,
    block_cover,
    edge_blocks,
    smooth_region,
)

S = 4
W, H = 1100, 700  # 3 x 2 Kacheln, letzte Kacheln angeschnitten
MW, MH = -(-W // S), -(-H // S)
FOG = "#000000"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def noise_pixmap(seed=1, width=W, height=H) -> QPixmap:
    rng = np.random.default_rng(seed)
    data = rng.integers(0, 1 << 24, (height, width), dtype=np.uint32) | np.uint32(0xFF000000)
    data = data.copy()
    return QPixmap.fromImage(
        QImage(data.data, width, height, width * 4, QImage.Format.Format_RGB32).copy()
    )


def snap(levels, tokens=(), width=W, height=H) -> PlayerSnapshot:
    fog = PlayerFog(
        version=1,
        all_covered=False,
        mask_width=levels.shape[1],
        mask_height=levels.shape[0],
        mask=(levels > 0).astype(np.uint8).tobytes(),
        mask_scale=S,
        levels=levels.astype(np.uint8).tobytes(),
    )
    return PlayerSnapshot(width, height, tuple(tokens), fog)


def render(renderer, width=W, height=H, zoom=1.0, smooth=False) -> np.ndarray:
    image = QImage(int(width * zoom), int(height * zoom), QImage.Format.Format_RGB32)
    image.fill(QColor(renderer.display.fog_rgb))  # wie im Spielerfenster: Hintergrund Fog
    painter = QPainter(image)
    if smooth:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    renderer.scene.render(painter, QRectF(image.rect()), QRectF(0, 0, width, height))
    painter.end()
    arr = np.frombuffer(image.constBits(), np.uint32).reshape(image.height(), -1)
    return arr[:, : image.width()].copy()


def blobs(rng, size=8) -> np.ndarray:
    coarse = rng.integers(0, 3, (MH // size + 1, MW // size + 1)).astype(np.uint8)
    return np.repeat(np.repeat(coarse, size, 0), size, 1)[:MH, :MW]


# --- T3: schrittweise gerechnet gleich frisch gerechnet (H1) ---


@pytest.mark.parametrize("seed", range(5))
def test_incremental_equals_fresh(qapp, seed):
    """Zufällige Folgen von Abgleichen, auch mit Änderungen an Kachelgrenzen (rechts,
    unten, Ecke), in Teilkacheln und am Kartenrand: Das Endbild ist Pixel für Pixel gleich
    dem eines frischen Renderers."""
    rng = np.random.default_rng(seed)
    pixmap = noise_pixmap(seed)
    display = PlayerDisplay(fog_rgb=FOG, fade_ms=400)
    r = PlayerRenderer(pixmap, display)
    levels = blobs(rng)
    r.apply(snap(levels))
    step = 512 // S
    spots = [
        (step - 1, step - 1),
        (step, step),
        (step - 2, 2 * step),
        (MH - 1, MW - 1),
        (0, 0),
        (MH // 2, step),
        (step, MW // 2),
        (MH - 3, 2 * step + 1),
    ]
    for move in range(8):
        y, x = spots[move]
        size = int(rng.integers(2, 8))
        levels = levels.copy()
        levels[max(y - size, 0) : y + size, max(x - size, 0) : x + size] = rng.integers(0, 3)
        r.apply(snap(levels))
        r.finish_fades()
        fresh = PlayerRenderer(pixmap, display)
        fresh.apply(snap(levels))
        fresh.finish_fades()
        assert (render(r) == render(fresh)).all(), move


def test_corner_cut_reaches_next_tile(qapp):
    """H1, von Hand: Stufe 2 bis Zeile 10, darunter unbekannt. Ein Block zwei Spalten vor
    der Kachelgrenze wird unbekannt. Verkleinert ändert sich nur die linke Kachel, aber die
    Ecke an der Grenze wird zum Einzeleck, dessen schräger Schnitt im ersten Block der
    rechten Kachel liegt. Die rechte Kachel muss mitgerechnet werden."""
    step = 512 // S
    pixmap = noise_pixmap(5)
    display = PlayerDisplay(fog_rgb=FOG, fade_ms=0)
    r = PlayerRenderer(pixmap, display)
    levels = np.zeros((MH, MW), np.uint8)
    levels[:11, :] = 2
    r.apply(snap(levels))
    levels = levels.copy()
    levels[9, step - 2] = 0
    r.apply(snap(levels))
    fresh = PlayerRenderer(pixmap, display)
    fresh.apply(snap(levels))
    assert (render(r) == render(fresh)).all()


@pytest.mark.parametrize("seed", range(3))
def test_single_block_changes_before_tile_border(qapp, seed):
    """H1: Einzelne Blöcke direkt vor einer Kachelgrenze (links, oben, schräg) auf
    kleinteiligem Muster. Über das Verkleinern und die schrägen Stücke der glatten Kante
    wirkt eine Änderung bis in die Nachbarkachel, die muss mitgerechnet werden."""
    rng = np.random.default_rng(seed)
    step = 512 // S
    pixmap = noise_pixmap(seed)
    display = PlayerDisplay(fog_rgb=FOG, fade_ms=0)
    r = PlayerRenderer(pixmap, display)
    levels = blobs(rng, size=3)
    r.apply(snap(levels))
    for _ in range(40):
        levels = levels.copy()
        y = (
            int(rng.integers(step - 3, step + 1))
            if rng.random() < 0.5
            else int(rng.integers(0, MH))
        )
        x = (
            int(rng.integers(step - 3, step + 1))
            if rng.random() < 0.5
            else int(rng.integers(0, MW))
        )
        if rng.random() < 0.3:
            x = int(rng.integers(2 * step - 3, 2 * step + 1))
        levels[min(y, MH - 1), min(x, MW - 1)] = rng.integers(0, 3)
        r.apply(snap(levels))
    fresh = PlayerRenderer(pixmap, display)
    fresh.apply(snap(levels))
    assert (render(r) == render(fresh)).all()


# --- Leck der Karte im gerenderten Bild (Kantenglättung, Zoom) ---


@pytest.mark.parametrize("zoom", [1.0, 1.7, 3.0])
@pytest.mark.parametrize("seed", range(3))
def test_map_bright_only_in_seen_explored_only_in_known(qapp, zoom, seed):
    """Heller Karteninhalt nur in Stufe 2, erkundeter nur in Stufe 1 oder 2, auch an der
    glatten Kante mit Kantenglättung und Zoom (Pixelfläche plus ein Bildpixel)."""
    rng = np.random.default_rng(seed)
    pm = QPixmap(W, H)
    pm.fill(QColor("#ff00ff"))
    r = PlayerRenderer(pm, PlayerDisplay(fog_rgb=FOG, fade_ms=0, explored_dim=50))
    levels = blobs(rng, size=6)
    levels = np.maximum(levels, rng.choice([0, 1, 2], size=levels.shape, p=[0.6, 0.2, 0.2]))
    r.apply(snap(levels.astype(np.uint8)))
    image = render(r, zoom=zoom, smooth=True)
    red = (image >> 16) & 0xFF
    ys, xs = np.nonzero(red > 0)  # irgendetwas von der Karte (hell oder erkundet)
    bright_y, bright_x = np.nonzero(red > 140)  # mehr als erkundet (50 % von 255) hergibt
    margin = 1.0 / zoom
    for pts_y, pts_x, allowed in ((ys, xs, levels >= 1), (bright_y, bright_x, levels == 2)):
        for dx in (-margin, 0, 1 / zoom + margin):
            for dy in (-margin, 0, 1 / zoom + margin):
                mx = np.clip(((pts_x / zoom + dx) // S).astype(int), 0, MW - 1)
                my = np.clip(((pts_y / zoom + dy) // S).astype(int), 0, MH - 1)
                assert allowed[my, mx].all()
    assert len(bright_y) > 0


def test_fog_exact_and_guard(qapp):
    """Stufe 0 ist genau die Fog-Farbe (E-054), auch an der Kante."""
    rng = np.random.default_rng(7)
    r = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb="#0a1028", fade_ms=0))
    levels = blobs(rng, size=5)
    r.apply(snap(levels))
    image = render(r)
    zero = np.repeat(np.repeat(levels == 0, S, 0), S, 1)[:H, :W]
    assert (image[zero] & 0xFFFFFF == 0x0A1028).all()


def test_no_fog_frame_at_map_edge(qapp):
    """M2: ganz aufgedeckt reicht die Karte bis an den Rand, ohne Fog-Rahmen."""
    pm = noise_pixmap()
    r = PlayerRenderer(pm, PlayerDisplay(fog_rgb=FOG, fade_ms=0))
    r.apply(snap(np.full((MH, MW), 2, np.uint8)))
    source = pm.toImage().convertToFormat(QImage.Format.Format_RGB32)
    ref = np.frombuffer(source.constBits(), np.uint32).reshape(H, -1)[:, :W]
    assert (render(r) == ref).all()


# --- T1: Karte gegen Token, Eckberührung und Kartenrand (M4, B-M1, B-M2) ---


def token_vs_map(levels, width=W, height=H):
    """Ein großes Monster über allem: Wo die Karte hell ist, muss das Monster zu sehen
    sein, und umgekehrt, bis auf einen Saum von 1 Pixel."""
    pm = QPixmap(width, height)
    pm.fill(QColor("#00ff00"))
    display = PlayerDisplay(fog_rgb=FOG, fade_ms=0)
    with_token = PlayerRenderer(pm, display)
    bare = PlayerRenderer(pm, display)
    monster = PlayerToken("m", width / 2, height / 2, "#ff0000", float(max(width, height) * 2))
    with_token.apply(snap(levels, [monster], width, height))
    bare.apply(snap(levels, [], width, height))
    red = (render(with_token, width, height) & 0xFFFFFF) == 0xFF0000
    green = render(bare, width, height)
    bright = ((green >> 8) & 0xFF) > 191  # hell, nicht erkundet (erkundet ist etwa 128)
    diff = red ^ bright
    band = dilate(bright, 1) & dilate(~bright, 1)  # 1 px um die Kartenkante
    return diff, band, red


def dilate(mask, px):
    out = mask.copy()
    for _ in range(px):
        grown = out.copy()
        grown[1:, :] |= out[:-1, :]
        grown[:-1, :] |= out[1:, :]
        grown[:, 1:] |= out[:, :-1]
        grown[:, :-1] |= out[:, 1:]
        out = grown
    return out


def test_token_edge_equals_map_edge_at_saddle(qapp):
    """Zwei Flächen, die sich nach dem Verkleinern nur über eine Ecke berühren."""
    width, height = 200, 200
    levels = np.zeros((50, 50), np.uint8)
    levels[5:26, 5:26] = 2
    levels[24:45, 24:45] = 2  # Überlappung 2 Blöcke, nach dem Verkleinern Eckberührung
    diff, band, red = token_vs_map(levels, width, height)
    assert red.any()
    assert not (diff & ~band).any()


@pytest.mark.parametrize("seed", range(3))
def test_token_edge_equals_map_edge_random(qapp, seed):
    rng = np.random.default_rng(seed)
    levels = blobs(rng, size=6)
    diff, band, red = token_vs_map(levels)
    assert red.any()
    assert not (diff & ~band).any()


def test_token_edge_at_map_edge(qapp):
    """B-M2: am Kartenrand gilt für beide der Randblock (Ecken ausgenommen)."""
    levels = np.full((MH, MW), 2, np.uint8)
    diff, band, red = token_vs_map(levels)
    assert red.all() and not diff.any()  # auch in den Kartenecken


# --- T7: Ziehschritt ohne Stufenänderung ---


def test_drag_step_renders_no_tile(qapp):
    rng = np.random.default_rng(2)
    r = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb=FOG))
    levels = blobs(rng)
    r.apply(snap(levels, [PlayerToken("m", 100.0, 100.0, "#ff0000", 40.0)]))
    rendered = r.tiles_rendered
    for step in range(5):
        r.apply(snap(levels, [PlayerToken("m", 100.0 + 10 * step, 100.0, "#ff0000", 40.0)]))
    assert r.tiles_rendered == rendered


def test_edge_blocks_cover_whole_line(qapp):
    """Nur Kantenblöcke werden gleitend gemischt: Außerhalb davon ist die Deckung ganz 0
    oder ganz 1 und stimmt mit den verkleinerten Stufen überein."""
    rng = np.random.default_rng(3)
    levels = blobs(rng, size=5)
    red = Reduced(levels)
    edge = edge_blocks(red.pad1, 0, 0, MH, MW) | edge_blocks(red.pad2, 0, 0, MH, MW)
    r = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb=FOG, fade_ms=0))
    r.apply(snap(levels))
    image = render(r)
    fresh_blocks = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb=FOG, fade_ms=0))
    flat = red.levels.copy()  # ohne glatte Kante: dieselben Stufen als Treppe
    fresh_blocks._reduce = lambda mask, flat=flat: _flat(flat)
    fresh_blocks.apply(snap(levels))
    plain = render(fresh_blocks)
    away = ~np.repeat(np.repeat(edge, S, 0), S, 1)[:H, :W]
    assert (image[away] == plain[away]).all()


def _flat(levels):
    """Verkleinerte Stufen ohne weitere Verkleinerung (für den Vergleich oben)."""
    red = Reduced(np.zeros_like(levels))
    red.levels = levels
    red.pad1 = np.pad(levels >= 1, 1, mode="edge")
    red.pad2 = np.pad(levels == 2, 1, mode="edge")
    red.e2 = levels == 2
    return red


# --- Unabhängige Referenz der Kurve (Prüfung nach dem Bau, M1; Plan 28, Tests) ---


def reference_margin(e: np.ndarray, ys: np.ndarray, xs: np.ndarray) -> np.ndarray:
    """Eigene Rechnung, nicht der Renderer-Code: Ein Punkt (in Blockkoordinaten, Block
    (r, c) ist [r, r+1] x [c, c+1]) ist gedeckt, wenn sein L1-Abstand zur konvexen Hülle
    der gesehenen Blockmitten seiner Zelle höchstens 0,5 Block ist. Eckberührung (nur zwei
    diagonale Mitten): die beiden Mitten getrennt. Außerhalb der Karte zählt der Randblock.
    Rückgabe: 0,5 minus Abstand (positiv innen)."""
    pad = np.pad(e, 1, mode="edge")
    cy = np.floor(ys - 0.5).astype(np.int64)
    cx = np.floor(xs - 0.5).astype(np.int64)
    v, u = ys - (cy + 0.5), xs - (cx + 0.5)  # Lage in der Zelle, 0 bis 1
    tl, tr = pad[cy + 1, cx + 1], pad[cy + 1, cx + 2]
    bl, br = pad[cy + 2, cx + 1], pad[cy + 2, cx + 2]
    d = {"tl": u + v, "tr": (1 - u) + v, "bl": u + (1 - v), "br": (1 - u) + (1 - v)}
    count = tl.astype(int) + tr + bl + br
    inf = np.full(ys.shape, np.inf)
    one = np.select([tl, tr, bl, br], [d["tl"], d["tr"], d["bl"], d["br"]], inf)
    # drei Mitten: Dreieck = Zelle jenseits der Gegendiagonale der fehlenden Ecke
    missing = np.select([~tl, ~tr, ~bl, ~br], [d["tl"], d["tr"], d["bl"], d["br"]], inf)
    three = np.maximum(0.0, 1.0 - missing)
    two = np.select(
        [tl & tr, bl & br, tl & bl, tr & br, tl & br, tr & bl],
        [v, 1 - v, u, 1 - u, np.minimum(d["tl"], d["br"]), np.minimum(d["tr"], d["bl"])],
        inf,
    )
    dist = np.select([count == 0, count == 1, count == 2, count == 3], [inf, one, two, three], 0.0)
    return 0.5 - dist


def map_cover(e: np.ndarray, scale: int):
    """Deckung der Karte für alle Blöcke als Bild (h * scale, w * scale), 0 bis 255."""
    h, w = e.shape
    by, bx = np.mgrid[0:h, 0:w]
    cover = block_cover(np.pad(e, 1, mode="edge"), by.ravel(), bx.ravel(), scale)
    return cover.reshape(h, w, scale, scale).transpose(0, 2, 1, 3).reshape(h * scale, w * scale)


def token_cover(e: np.ndarray, scale: int):
    """Token-Zuschnitt (smooth_region) ohne Kantenglättung gerastert, 0 oder 255."""
    h, w = e.shape
    image = QImage(w * scale, h * scale, QImage.Format.Format_Grayscale8)
    image.fill(0)
    painter = QPainter(image)
    painter.fillPath(smooth_region(e, scale), QColor(255, 255, 255))
    painter.end()
    arr = np.frombuffer(image.constBits(), np.uint8).reshape(image.height(), -1)
    return arr[:, : image.width()].copy()


def pixel_margin(e: np.ndarray, scale: int) -> np.ndarray:
    h, w = e.shape
    yy, xx = np.mgrid[0 : h * scale, 0 : w * scale]
    return reference_margin(e, (yy + 0.5) / scale, (xx + 0.5) / scale)


def assert_matches_reference(cover: np.ndarray, margin: np.ndarray, scale: int) -> None:
    """Innen ganz gedeckt, außen gar nicht. Dazwischen nur der Saum: Rampe der Karte bzw.
    Raster des Pfads je 0,5 Pixel euklidisch, im L1-Abstand höchstens 0,71 Pixel. Mit 1
    Pixel Saum rutschten Sabotagen von 0,1 Block durch das Pixelgitter."""
    seam = 0.75 / scale
    inside, outside = margin > seam, margin < -seam
    assert inside.any() and outside.any()
    assert (cover[inside] == 255).all(), np.argwhere(inside & (cover != 255))[:5].tolist()
    assert (cover[outside] == 0).all(), np.argwhere(outside & (cover != 0))[:5].tolist()


def random_reduced(seed: int, shape=(24, 30)) -> list[np.ndarray]:
    """Zufällige Blockmuster: roh (auch einzelne Blöcke und Eckberührungen) und wie im
    Renderer verkleinert."""
    rng = np.random.default_rng(seed)
    raw = rng.random(shape) < 0.45
    coarse = np.repeat(np.repeat(rng.random((shape[0] // 3, shape[1] // 3)) < 0.5, 3, 0), 3, 1)
    return [raw, Reduced(coarse.astype(np.uint8) * 2).e2]


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("scale", [S, 4 * S])  # Kartenmaßstab und vierfache Auflösung
def test_map_curve_matches_reference(seed, scale):
    for e in random_reduced(seed):
        assert_matches_reference(map_cover(e, scale), pixel_margin(e, scale), scale)


@pytest.mark.parametrize("seed", range(4))
def test_token_clip_matches_reference(qapp, seed):
    """Vierfache Auflösung: 0,7 px Abweichung im Kartenmaßstab sind hier fast 3 Pixel."""
    scale = 4 * S
    for e in random_reduced(seed):
        assert_matches_reference(token_cover(e, scale), pixel_margin(e, scale), scale)


def area(cover: np.ndarray, scale: int) -> float:
    return float(cover.astype(np.float64).sum() / 255 / scale / scale)


def test_single_block_is_diamond_with_half_area(qapp):
    e = np.zeros((5, 5), bool)
    e[2, 2] = True
    scale = 4 * S
    for cover in (map_cover(e, scale), token_cover(e, scale)):
        assert abs(area(cover, scale) - 0.5) < 0.02
        block = cover[2 * scale : 3 * scale, 2 * scale : 3 * scale]
        assert block[scale // 2, scale // 2] == 255  # Mitte gedeckt
        assert block[0, 0] == 0 and block[-1, -1] == 0  # Ecken frei
        assert area(cover, scale) == area(block, scale)  # nichts außerhalb des Blocks


def test_straight_edge_lies_on_block_border(qapp):
    e = np.zeros((6, 8), bool)
    e[:, :3] = True
    scale = 4 * S
    for cover in (map_cover(e, scale), token_cover(e, scale)):
        assert (cover[:, : 3 * scale - 1] == 255).all()
        assert (cover[:, 3 * scale + 1 :] == 0).all()
        assert abs(area(cover, scale) - 3 * 6) < 0.02 * 6


def test_corner_touch_stays_separate(qapp):
    e = np.zeros((6, 6), bool)
    e[1:3, 1:3] = True
    e[3:5, 3:5] = True  # berühren sich nur in der Ecke (3, 3)
    scale = 4 * S
    for cover in (map_cover(e, scale), token_cover(e, scale)):
        corner = cover[3 * scale - 2 : 3 * scale + 2, 3 * scale - 2 : 3 * scale + 2]
        assert (corner == 0).all()
        # je Quadrat 2 x 2 Blöcke mit vier abgeschnittenen Ecken zu je 1/8 Block²
        assert abs(area(cover, scale) - 2 * (4 - 4 * 0.125)) < 0.05


# --- Gurt (Prüfung nach dem Bau, N4; Plan 28: c2 nie über c1) ---


class _Pads:
    """Absichtlich widersprüchliche verkleinerte Stufen für den Gurt."""

    def __init__(self, pad1, pad2):
        self.pad1, self.pad2 = pad1, pad2


def test_guard_keeps_visible_below_explored_and_inside_levels():
    rng = np.random.default_rng(11)
    mask = rng.integers(0, 3, (20, 20)).astype(np.uint8)
    by, bx = (a.ravel() for a in np.mgrid[0:20, 0:20])
    full = np.ones((22, 22), bool)
    # Kante würde alles zeigen: c1 und c2 nur in den Stufen des Blocks
    c1, c2 = PlayerRenderer._edge_cover(mask, _Pads(full, full), by, bx, S)
    level = mask[by, bx][:, None, None]
    assert (c1[np.broadcast_to(level == 0, c1.shape)] == 0).all()
    assert (c2[np.broadcast_to(level < 2, c2.shape)] == 0).all()
    assert (c1[np.broadcast_to(level >= 1, c1.shape)] == 255).all()
    # sichtbar ohne erkundet (Widerspruch): c2 nie über c1
    c1, c2 = PlayerRenderer._edge_cover(mask, _Pads(~full, full), by, bx, S)
    assert (c1 == 0).all() and (c2 == 0).all()
    # gemischt: überall c2 <= c1
    pad1 = rng.random((22, 22)) < 0.5
    pad2 = rng.random((22, 22)) < 0.5
    c1, c2 = PlayerRenderer._edge_cover(mask, _Pads(pad1, pad2), by, bx, S)
    assert (c2 <= c1).all()
