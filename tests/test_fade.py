"""Tests für Einheit 25c: Überblendung pro Punkt, schnellere Kacheln (F3, F2, E-083)."""

import math
import os
from dataclasses import replace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QRectF  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.display import (  # noqa: E402
    FOG_COLORS,
    DisplayProfiles,
    DisplaySettings,
)
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import (  # noqa: E402
    PlayerFog,
    PlayerSnapshot,
    PlayerToken,
    project,  # noqa: E402
)
from dnd_tool.core.scene import MASK_SCALE, Scene, Token  # noqa: E402
from dnd_tool.ui_dm.display_dialog import DisplayDialog  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import (  # noqa: E402
    TILE_OVERLAP,
    TILE_SIZE,
    CoverFadeItem,
    PlayerFadeItem,
    PlayerRenderer,
    mix_explored,
    opaque_argb,
)

S = MASK_SCALE
W, H = 1100, 700  # 3 x 2 Kacheln, letzte Kacheln angeschnitten
MW, MH = math.ceil(W / S), math.ceil(H / S)
FOG = FOG_COLORS["dunkelblau"]


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def noise_pixmap(seed=1, size=(W, H)) -> QPixmap:
    """Karte aus Zufallsfarben: jedes Pixel anders, damit Verwechslungen auffallen."""
    rng = np.random.default_rng(seed)
    w, h = size
    data = (rng.integers(0, 1 << 24, (h, w), dtype=np.uint32) | np.uint32(0xFF000000)).copy()
    image = QImage(data.data, w, h, w * 4, QImage.Format.Format_RGB32).copy()
    return QPixmap.fromImage(image)


def snap(levels: np.ndarray, tokens=(), all_covered=False, scale=S) -> PlayerSnapshot:
    fog = PlayerFog(
        version=1,
        all_covered=all_covered,
        mask_width=levels.shape[1],
        mask_height=levels.shape[0],
        mask=(levels > 0).astype(np.uint8).tobytes(),
        mask_scale=scale,
        levels=levels.astype(np.uint8).tobytes(),
    )
    return PlayerSnapshot(W, H, tuple(tokens), fog)


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def make_renderer(pixmap, fade_ms=400, dim=50, clock=None) -> PlayerRenderer:
    r = PlayerRenderer(pixmap, PlayerDisplay(fog_rgb=FOG, explored_dim=dim, fade_ms=fade_ms))
    r.clock = clock or Clock()
    return r


def render(r: PlayerRenderer) -> np.ndarray:
    """Szene pixelgenau in Kartengröße, ohne Glättung."""
    image = QImage(W, H, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    painter = QPainter(image)
    r.scene.render(painter, QRectF(0, 0, W, H), QRectF(0, 0, W, H))
    painter.end()
    return (
        np.frombuffer(image.constBits(), dtype=np.uint32)
        .reshape(H, image.bytesPerLine() // 4)[:, :W]
        .copy()
    )


def pixel_levels(levels: np.ndarray) -> np.ndarray:
    return np.repeat(np.repeat(levels, S, axis=0), S, axis=1)[:H, :W]


def final_image(pixmap, levels, dim=50) -> np.ndarray:
    """Fertiges Bild einer Stufenmaske, ohne Überblendung."""
    r = make_renderer(pixmap, fade_ms=0, dim=dim)
    r.apply(snap(levels))
    return render(r)


def fade_items(r: PlayerRenderer) -> list:
    return [i for i in r.scene.items() if isinstance(i, (PlayerFadeItem, CoverFadeItem))]


def random_levels(rng, blobs=False) -> np.ndarray:
    if not blobs:
        return rng.integers(0, 3, (MH, MW)).astype(np.uint8)
    # zusammenhängende Flächen über die Kachelgrenzen
    coarse = rng.integers(0, 3, (MH // 16 + 1, MW // 16 + 1)).astype(np.uint8)
    return np.repeat(np.repeat(coarse, 16, axis=0), 16, axis=1)[:MH, :MW]


# --- Mischen über Tabelle (M4) ---


def old_formula(bgr: np.ndarray, fog_argb: int, dim: int) -> np.ndarray:
    """Rechnung von 25a, wörtlich: Gleitkomma float32, gerundet."""
    fog_bgr = np.array(
        [fog_argb & 0xFF, (fog_argb >> 8) & 0xFF, (fog_argb >> 16) & 0xFF], dtype=np.float32
    )
    share = dim / 100
    mixed = bgr.astype(np.float32) * (1 - share) + fog_bgr * share
    return np.clip(np.round(mixed), 0, 255).astype(np.uint8)


@pytest.mark.parametrize("fog", [*FOG_COLORS.values(), "#7f3a10", "#ffffff"])
def test_table_equals_formula_for_all_values(fog):
    v = np.arange(256, dtype=np.uint32)
    blue, green, red = v, 255 - v, (v * 7) % 256  # jeder Kanal durchläuft alle Werte
    pixels = 0xFF000000 | (red << 16) | (green << 8) | blue
    bgr = np.stack([blue, green, red], axis=1).astype(np.uint8)
    fog_argb = opaque_argb(fog)
    for dim in range(20, 81):
        got = mix_explored(pixels.astype(np.uint32), fog_argb, dim)
        want = old_formula(bgr, fog_argb, dim)
        assert ((got >> 24) == 0xFF).all()
        assert (got & 0xFF == want[:, 0]).all(), dim
        assert ((got >> 8) & 0xFF == want[:, 1]).all(), dim
        assert ((got >> 16) & 0xFF == want[:, 2]).all(), dim


# --- Geänderte Kacheln mit numpy (M4) ---


def old_dirty_tiles(old, mask, scale):
    """Schleife von 25a als Referenz."""
    diff = old != mask
    step = TILE_SIZE // scale
    overlap = -(-TILE_OVERLAP // scale)
    rows, cols = np.nonzero(diff)
    dirty = set()
    for r, c in zip(rows.tolist(), cols.tolist(), strict=True):
        txs = {c // step} | ({c // step - 1} if c % step < overlap and c >= step else set())
        tys = {r // step} | ({r // step - 1} if r % step < overlap and r >= step else set())
        dirty.update((tx, ty) for tx in txs for ty in tys)
    return sorted(dirty)


@pytest.mark.parametrize("scale", [2, 4, 8])
def test_dirty_tiles_equal_old_loop(qapp, scale):
    """Auch mit anderem Maßstab als MASK_SCALE (Prüfbefund N8 nach 25c)."""
    r = make_renderer(noise_pixmap())
    rng = np.random.default_rng(5)
    step = TILE_SIZE // scale
    mh, mw = math.ceil(H / scale), math.ceil(W / scale)
    base = rng.integers(0, 3, (mh, mw)).astype(np.uint8)
    cases = []
    for _ in range(30):
        new = base.copy()
        for _ in range(int(rng.integers(1, 6))):
            y, x = int(rng.integers(0, mh)), int(rng.integers(0, mw))
            new[y, x] = (new[y, x] + 1) % 3
        cases.append(new)
    # Streifen an den Kachelgrenzen, Ecke, letzte Teilkachel
    for y, x in [
        (0, step),
        (step, 0),
        (step, step),
        (step + 1, step),
        (mh - 1, mw - 1),
        (5, 2 * step),
    ]:
        new = base.copy()
        new[y, x] = (new[y, x] + 1) % 3
        cases.append(new)
    for new in cases:
        # Seit 28a: reine Zuordnung von Punkten zu Kacheln getrennt (bewusst angepasst),
        # die Erweiterung um zwei Blöcke prüft test_unit28a.py
        assert r.tiles_of_points(base != new, scale) == old_dirty_tiles(base, new, scale)


# --- Überblendung pro Punkt: Differenztest (H3, Leck) ---


@pytest.mark.parametrize("seed", range(6))
def test_fade_shows_old_only_where_brighter(qapp, seed):
    """Jedes Pixel, das nicht heller wird und nicht von sichtbar zu erkundet wechselt
    (Nachtrag 25c), zeigt bei jeder Deckkraft genau das neue Bild. Das schließt jedes
    Zudecken zu "unbekannt" ein. An den übrigen Pixeln zeigt Deckkraft 1 genau das alte
    Bild (kein Aufblitzen), Deckkraft 0,5 liegt dazwischen."""
    # Seit 28a (glatte Kante) bewusst nach Pixeln statt nach rohen Stufen formuliert:
    # Kriterium unverändert, Einteilung über die verkleinerten Stufen abseits der Kanten
    from dnd_tool.ui_player.renderer import Reduced, edge_blocks

    rng = np.random.default_rng(seed)
    pixmap = noise_pixmap(seed)
    dim = int(rng.integers(20, 81))
    old = random_levels(rng, blobs=True)
    new = random_levels(rng, blobs=True)
    ref_old = final_image(pixmap, old, dim)
    ref_new = final_image(pixmap, new, dim)
    clock = Clock()
    r = make_renderer(pixmap, dim=dim, clock=clock)
    r.apply(snap(old))
    r.finish_fades()
    assert (render(r) == ref_old).all()
    r.apply(snap(new))
    assert r.fading
    red_old, red_new = Reduced(old), Reduced(new)
    edge = np.zeros((MH, MW), dtype=bool)
    for red in (red_old, red_new):
        edge |= edge_blocks(red.pad1, 0, 0, MH, MW) | edge_blocks(red.pad2, 0, 0, MH, MW)
    edge_px = pixel_levels(edge.astype(np.uint8)) > 0
    old_px, new_px = pixel_levels(red_old.levels), pixel_levels(red_new.levels)
    brighter = ((new_px > old_px) | ((old_px == 2) & (new_px == 1))) & ~edge_px
    same = ~brighter & ~edge_px
    assert brighter.any() and ((new_px < old_px) & ~edge_px).any()
    fog = opaque_argb(FOG) & 0xFFFFFFFF
    covered = ref_new == fog  # zu unbekannt: immer sofort das neue Bild
    full = render(r)
    assert ((full == ref_new) | (full == ref_old)).all()  # nur alt oder neu
    assert (full[covered] == ref_new[covered]).all()
    assert (full[same] == ref_new[same]).all()
    assert (full[brighter] == ref_old[brighter]).all()  # kein Aufblitzen
    clock.now = 0.2  # Hälfte von 400 ms
    r._tick_fades()
    half = render(r)
    assert (half[covered] == ref_new[covered]).all()
    assert (half[same] == ref_new[same]).all()
    for shift in (0, 8, 16):
        a = (half >> shift) & 0xFF
        lo = np.minimum((ref_old >> shift) & 0xFF, (ref_new >> shift) & 0xFF)
        hi = np.maximum((ref_old >> shift) & 0xFF, (ref_new >> shift) & 0xFF)
        assert ((a + 1 >= lo) & (a <= hi + 1)).all()
    clock.now = 0.4
    r._tick_fades()
    assert not r.fading and not fade_items(r)
    assert (render(r) == ref_new).all()


def test_fade_pixmaps_hold_no_higher_level(qapp):
    """H3: Das Überblendungsbild enthält nur Fog-Farbe, erkundet oder Durchsichtiges,
    nie Kartenpixel der Stufe 2 (hier: Karte rein magenta)."""
    pm = QPixmap(W, H)
    pm.fill(QColor("#ff00ff"))
    old = np.zeros((MH, MW), np.uint8)
    old[:, : MW // 2] = 1
    new = np.full((MH, MW), 2, np.uint8)
    r = make_renderer(pm)
    r.apply(snap(old))
    r.finish_fades()
    r.apply(snap(new))
    allowed = {0, opaque_argb(FOG) & 0xFFFFFFFF}
    explored = int(
        mix_explored(np.array([opaque_argb("#ff00ff")], np.uint32), opaque_argb(FOG), 50)[0]
    )
    allowed.add(explored)
    for item in fade_items(r):
        image = item.pixmap().toImage().convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
        arr = np.frombuffer(image.constBits(), dtype=np.uint32)
        assert set(np.unique(arr).tolist()) <= allowed


def test_cover_to_unknown_switches_immediately(qapp):
    """Zu "unbekannt" (DM deckt zu) wechselt sofort, auch nach dem Nachtrag 25c."""
    pm = noise_pixmap()
    r = make_renderer(pm)
    start = np.full((MH, MW), 2, np.uint8)
    start[:, MW // 2 :] = 1
    r.apply(snap(start))
    r.finish_fades()
    covered = start.copy()
    covered[:, MW // 4 : 3 * MW // 4] = 0  # sichtbar zu 0 und erkundet zu 0
    r.apply(snap(covered))
    assert not r.fading and not fade_items(r)
    assert (render(r) == final_image(pm, covered)).all()


def test_seen_to_explored_fades_with_map(qapp):
    """Nachtrag 25c (Entscheidung Emil): sichtbar zu erkundet blendet über. Das alte Bild
    ist die Karte, wie eben noch gesehen. Ein Monster dort ist sofort weg."""
    pm = noise_pixmap()
    clock = Clock()
    r = make_renderer(pm, clock=clock)
    seen = np.full((MH, MW), 2, np.uint8)
    r.apply(snap(seen))
    r.finish_fades()
    explored = seen.copy()
    explored[:, : MW // 2] = 1
    monster = PlayerToken("orc", 300, 300, "#00ff00", 60)
    r.apply(snap(explored, tokens=(monster,)))
    assert r.fading
    image = render(r)
    assert (image == final_image(pm, seen)).all()  # Deckkraft 1: noch das alte Bild
    assert image[300, 300] & 0xFFFFFF != 0x00FF00  # Monster im Erkundeten nicht zu sehen
    clock.now = 0.4
    r._tick_fades()
    assert (render(r) == final_image(pm, explored)).all()


# --- Tokens (E-064, N6) ---


def test_tokens_immediate_over_fade(qapp):
    pm = noise_pixmap()
    old = np.zeros((MH, MW), np.uint8)
    new = np.zeros((MH, MW), np.uint8)
    new[50:120, 50:150] = 2  # Kartenpixel 200..480 x 200..600
    r = make_renderer(pm)
    r.apply(snap(old))
    r.finish_fades()
    monster = PlayerToken("orc", 400, 300, "#00ff00", 60)
    hero = PlayerToken("pc", 300, 300, "#ff0000", 60, player=True)
    r.apply(snap(new, tokens=(monster, hero)))
    assert r.fading
    image = render(r)
    assert image[300, 400] & 0xFFFFFF == 0x00FF00  # Monster sofort, voll deckend
    assert image[300, 300] & 0xFFFFFF == 0xFF0000  # Spielerfigur über der Überblendung


# --- Abräumen (M1, M2, M3) ---


@pytest.mark.parametrize("kind", ["covered", "size", "bytes", "scale"])
def test_every_early_return_clears_fades(qapp, kind):
    pm = noise_pixmap()
    r = make_renderer(pm)
    r.apply(snap(np.zeros((MH, MW), np.uint8)))
    r.finish_fades()
    r.apply(snap(np.full((MH, MW), 2, np.uint8)))
    assert r.fading
    if kind == "covered":
        r.apply(snap(np.zeros((MH, MW), np.uint8), all_covered=True))
    elif kind == "size":
        r.apply(snap(np.zeros((MH - 1, MW), np.uint8)))  # Maske zu niedrig für die Karte
    elif kind == "bytes":
        bad = snap(np.zeros((MH, MW), np.uint8))
        r.apply(replace(bad, fog=replace(bad.fog, levels=bad.fog.levels[:-1])))
    else:
        r.apply(snap(np.zeros((math.ceil(H / 3), math.ceil(W / 3)), np.uint8), scale=3))
    assert r.covered and not r.fading and not fade_items(r)
    assert not r._fade_timer.isActive()


def test_after_covered_fade_in_from_fog(qapp):
    """Entscheidung M3: Nach "zugedeckt" blendet die Karte aus der Fog-Farbe ein."""
    pm = noise_pixmap()
    levels = random_levels(np.random.default_rng(3), blobs=True)
    r = make_renderer(pm)
    r.apply(snap(levels))
    r.finish_fades()
    r.apply(snap(levels, all_covered=True))  # Sperre
    clock = r.clock
    r.apply(snap(levels))  # Szene zeigen
    # Eine Fog-Fläche statt eines Bilds pro Kachel (Prüfbefund N9 nach 25c)
    kinds = [type(i) for i in fade_items(r)]
    assert kinds == [CoverFadeItem]
    image = render(r)
    assert (image & 0xFFFFFF == opaque_argb(FOG) & 0xFFFFFF).all()  # erst ganz Fog-Farbe
    clock.now = 0.2
    r._tick_fades()
    half = render(r)
    final = final_image(pm, levels)
    fog = opaque_argb(FOG)
    for shift in (0, 8, 16):
        a = (half >> shift) & 0xFF
        lo = np.minimum((final >> shift) & 0xFF, (fog >> shift) & 0xFF)
        hi = np.maximum((final >> shift) & 0xFF, (fog >> shift) & 0xFF)
        assert ((a + 1 >= lo) & (a <= hi + 1)).all()
    r.finish_fades()
    assert (render(r) == final).all()


def test_cover_fade_below_tokens_and_cleared_by_display(qapp):
    pm = noise_pixmap()
    levels = np.full((MH, MW), 2, np.uint8)
    r = make_renderer(pm)
    monster = PlayerToken("orc", 400, 300, "#00ff00", 60)
    r.apply(snap(levels, tokens=(monster,)))  # aus "zugedeckt"
    assert r.fading
    assert render(r)[300, 400] & 0xFFFFFF == 0x00FF00  # Token über der Fog-Fläche
    r.set_display(replace(r.display, fade_ms=800))  # nur Dauer: bleibt
    assert r.fading
    r.set_display(replace(r.display, fog_rgb=FOG_COLORS["dunkelgrau"]))  # Farbe: weg
    assert not r.fading and not fade_items(r)


def test_one_start_time_per_apply(qapp):
    """Prüfbefund N1 nach 25c: alle Kacheln eines Abgleichs starten gleichzeitig."""
    ticks = iter(range(1000))
    r = make_renderer(noise_pixmap())
    r.clock = lambda: float(next(ticks))  # jede Abfrage eine neue Zeit
    r.apply(snap(np.zeros((MH, MW), np.uint8)))
    r.finish_fades()
    r.apply(snap(np.full((MH, MW), 2, np.uint8)))
    starts = {start for _, start, _ in r._fades.values()}
    assert len(r._fades) == 6 and len(starts) == 1


def test_overlap_strip_shows_old_until_fade_ends(qapp):
    """Prüfbefund N5 nach 25c: Im Überlappungsstreifen (Kartenpixel 512 bis 515) liegt
    die Nachbarkachel über der Überblendung der linken Kachel. Beide haben eine eigene
    Überblendung, das Ergebnis ist dasselbe."""
    pm = noise_pixmap()
    old = np.zeros((MH, MW), np.uint8)
    new = old.copy()
    # Kartenpixel 488 bis 535 über die Grenze bei 512. Seit 28a breiter (bewusst): Ein
    # Streifen von zwei Blöcken verschwindet beim Verkleinern ganz
    new[:, 122:134] = 2
    clock = Clock()
    r = make_renderer(pm, clock=clock)
    r.apply(snap(old))
    r.finish_fades()
    r.apply(snap(new))
    assert {(0, 0), (1, 0)} <= set(r._fades)
    ref_old, ref_new = final_image(pm, old), final_image(pm, new)
    strip = np.s_[:, 508:516]
    assert (render(r)[strip] == ref_old[strip]).all()
    clock.now = 0.4
    r._tick_fades()
    assert (render(r)[strip] == ref_new[strip]).all()


# --- Zudecken während laufender Überblendung (Prüfbefund M1 nach 25c) ---


def magenta_case(clock):
    pm = QPixmap(W, H)
    pm.fill(QColor("#ff00ff"))
    r = make_renderer(pm, clock=clock)
    seen = np.full((MH, MW), 2, np.uint8)
    r.apply(snap(seen))
    r.finish_fades()
    explored = seen.copy()
    explored[:, : MW // 2] = 1  # links: sichtbar zu erkundet, blendet mit Kartenbild
    r.apply(snap(explored))
    clock.now = 0.1
    r._tick_fades()
    covered = explored.copy()
    yy, xx = np.mgrid[0:MH, 0:MW]
    hole = np.hypot(xx * S + S / 2 - 300, yy * S + S / 2 - 350) <= 120
    covered[hole] = 0  # der DM deckt mitten in der Überblendung zu
    r.apply(snap(covered))
    return r, covered


def magenta_hits(image: np.ndarray) -> np.ndarray:
    red, green, blue = (image >> 16) & 0xFF, (image >> 8) & 0xFF, image & 0xFF
    return (red > 40) & (blue > 40) & (green < red) & (green < blue)


def render_zoom(r: PlayerRenderer, zoom: float) -> np.ndarray:
    """Wie im Fenster: geglättet, verkleinert oder vergrößert."""
    image = QImage(int(W * zoom), int(H * zoom), QImage.Format.Format_RGB32)
    image.fill(QColor("black"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    r.scene.render(painter, QRectF(image.rect()), QRectF(0, 0, W, H))
    painter.end()
    return (
        np.frombuffer(image.constBits(), dtype=np.uint32)
        .reshape(image.height(), image.bytesPerLine() // 4)[:, : image.width()]
        .copy()
    )


@pytest.mark.parametrize("zoom", [0.13, 0.5, 1.0, 1.7, 3.0])
@pytest.mark.parametrize("now", [0.1, 0.25])
def test_cover_during_fade_shows_no_map_at_any_zoom(qapp, zoom, now):
    clock = Clock()
    r, covered = magenta_case(clock)
    clock.now = now
    r._tick_fades()
    hits = magenta_hits(render_zoom(r, zoom))
    ys, xs = np.nonzero(hits)
    dist = np.hypot(xs / zoom - 300, ys / zoom - 350)
    assert (dist > 120 - S - 4 - 2 / zoom - 2).all()  # im Loch nur Fog, bis auf den Saum
    assert hits.any()  # der Rest zeigt die Karte noch (sonst prüft der Test nichts)


def test_cover_during_fade_pixel_exact(qapp):
    clock = Clock()
    r, covered = magenta_case(clock)
    image = render(r)
    hole = pixel_levels(covered) == 0
    assert (image[hole] & 0xFFFFFF == opaque_argb(FOG) & 0xFFFFFF).all()


def test_cover_during_fade_in_real_window(qapp):
    """Mit echtem Spielerfenster: Zwischenspeicher der Kacheln und Glättung."""
    from dnd_tool.ui_player.window import PlayerWindow

    clock = Clock()
    pm = QPixmap(W, H)
    pm.fill(QColor("#ff00ff"))
    r = make_renderer(pm, clock=clock)
    window = PlayerWindow(r)
    try:
        window.resize(W // 2, H // 2)
        window.show()
        window.show_region(0, 0, W, H)
        seen = np.full((MH, MW), 2, np.uint8)
        r.apply(snap(seen))
        r.finish_fades()
        QApplication.processEvents()
        explored = seen.copy()
        explored[:, : MW // 2] = 1
        r.apply(snap(explored))
        before = grab(window)
        assert magenta_hits(before[:, : W // 4 - 10]).any()  # links noch Kartenbild
        covered = explored.copy()
        covered[:, : MW // 2] = 0  # ganze linke Hälfte zugedeckt
        r.apply(snap(covered))
        for now in (0.0, 0.2):
            clock.now = now
            r._tick_fades()
            image = grab(window)
            assert not magenta_hits(image[:, : W // 4 - 4]).any()
    finally:
        window.close()


def test_player_window_raises_pixmap_cache(qapp):
    """Prüfbefund M2 nach 25c: Bei 1920 x 1080 und Standard-Zoom reichten 10 MB nicht."""
    from PySide6.QtGui import QPixmapCache

    from dnd_tool.ui_player.window import PIXMAP_CACHE_KB, PlayerWindow

    window = PlayerWindow(make_renderer(noise_pixmap()))
    try:
        assert PIXMAP_CACHE_KB >= 128 * 1024
        assert QPixmapCache.cacheLimit() >= PIXMAP_CACHE_KB
    finally:
        window.close()


def grab(window) -> np.ndarray:
    QApplication.processEvents()
    image = window.grab().toImage().convertToFormat(QImage.Format.Format_RGB32)
    return (
        np.frombuffer(image.constBits(), dtype=np.uint32)
        .reshape(image.height(), image.bytesPerLine() // 4)[:, : image.width()]
        .copy()
    )


def test_same_levels_keep_fade_changed_tile_rebuilds(qapp):
    pm = noise_pixmap()
    old = np.zeros((MH, MW), np.uint8)
    new = np.full((MH, MW), 2, np.uint8)
    r = make_renderer(pm)
    r.apply(snap(old))
    r.finish_fades()
    r.apply(snap(new))
    items = {k: v[0] for k, v in r._fades.items()}
    rendered = r.tiles_rendered
    r.apply(snap(new, tokens=(PlayerToken("x", 50, 50, "#ffffff", 40),)))  # nur ein Token
    assert {k: v[0] for k, v in r._fades.items()} == items
    assert r.tiles_rendered == rendered
    newer = new.copy()
    newer[10, 10] = 0  # nur Kachel (0, 0) wird zugedeckt (zu "unbekannt": sofort)
    r.apply(snap(newer))
    assert (0, 0) not in r._fades  # dort nur Zudecken: Überblendung weg
    assert all(r._fades[k][0] is items[k] for k in items if k != (0, 0))
    newest = newer.copy()
    newest[10, 140] = 1  # Kachel (1, 0): sichtbar zu erkundet, neu gebaut (Nachtrag 25c)
    r.apply(snap(newest))
    assert r._fades[(1, 0)][0] is not items[(1, 0)]
    assert all(r._fades[k][0] is items[k] for k in items if k not in ((0, 0), (1, 0)))


def test_display_change_clears_fade_duration_change_does_not(qapp):
    pm = noise_pixmap()
    r = make_renderer(pm)
    r.apply(snap(np.zeros((MH, MW), np.uint8)))
    r.finish_fades()
    r.apply(snap(np.full((MH, MW), 2, np.uint8)))
    rendered = r.tiles_rendered
    r.set_display(replace(r.display, fade_ms=800))  # nicht im Kachelstand (M6)
    assert r.fading and r.tiles_rendered == rendered
    r.set_display(replace(r.display, explored_dim=70))  # Kachelstand: alle neu (N3)
    assert not r.fading and not fade_items(r)


def test_fade_off_builds_nothing(qapp):
    r = make_renderer(noise_pixmap(), fade_ms=0)
    r.apply(snap(np.zeros((MH, MW), np.uint8)))
    r.apply(snap(np.full((MH, MW), 2, np.uint8)))
    assert not r.fading and not fade_items(r)


def test_tick_ends_fade_and_stops_timer(qapp):
    clock = Clock()
    r = make_renderer(noise_pixmap(), clock=clock)
    r.apply(snap(np.zeros((MH, MW), np.uint8)))
    r.finish_fades()
    r.apply(snap(np.full((MH, MW), 2, np.uint8)))
    assert r._fade_timer.isActive()
    clock.now = 0.1
    r._tick_fades()
    assert all(abs(item.opacity() - 0.75) < 1e-6 for item in fade_items(r))
    clock.now = 0.5
    r._tick_fades()
    assert not r.fading and not fade_items(r) and not r._fade_timer.isActive()


def test_dispose_stops_and_blocks_new_fades(qapp):
    r = make_renderer(noise_pixmap())
    r.apply(snap(np.zeros((MH, MW), np.uint8)))
    r.apply(snap(np.full((MH, MW), 2, np.uint8)))
    assert r.fading
    r.dispose()
    assert not r.fading and not r._fade_timer.isActive()
    r.apply(snap(np.zeros((MH, MW), np.uint8)))
    r.apply(snap(np.full((MH, MW), 2, np.uint8)))
    assert not r.fading


def test_map_switch_disposes_old_renderer(qapp, tmp_path):
    image = QImage(600, 400, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    first, second = tmp_path / "a.png", tmp_path / "b.png"
    image.save(str(first))
    image.save(str(second))
    a = App(first, base_dir=tmp_path)
    try:
        a.scene.reveal_all()
        old = a.player_renderer
        assert old.fading
        a.open_map(second)
        assert a.player_renderer is not old
        assert not old.fading and not old._fade_timer.isActive()
        a.scene.reveal_all()  # neue Szene blendet ein, die alte bleibt still
        assert a.player_renderer.fading and not old.fading
    finally:
        a.player_window.close()
        a.dm_window.hide()


def test_move_before_drop_renders_nothing(qapp):
    """Abgleich 1 aus move_token: keine Kachel, keine Überblendung (H2)."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.set_vision_provider(vision_provider(scene))
    scene.add_token(Token("pc", 175, 175, "#30a040", True, 40, gives_vision=True))
    scene.release_to_players()
    scene.set_auto_vision(True)
    pm = QPixmap(400, 300)
    pm.fill(QColor("gray"))
    r = PlayerRenderer(pm)
    scene.subscribe(lambda: r.apply(project(scene)))
    r.apply(project(scene))
    r.finish_fades()
    rendered = r.tiles_rendered
    scene.begin_move(["pc"])
    scene.move_token("pc", 225, 175)
    assert r.tiles_rendered == rendered and not r.fading


# --- Wert im Anzeige-Profil (M6) ---


def test_profile_fade_value():
    assert DisplaySettings().fade_ms == 400
    data = DisplaySettings().to_dict()
    del data["fade_ms"]
    settings, problems = DisplaySettings.from_dict(data)
    assert settings.fade_ms == 400 and problems == []  # alte Datei: still Standard
    for given, want in [(0, 0), (20, 0), (70, 100), (333, 350), (1234, 1000), (650.4, 650)]:
        data["fade_ms"] = given
        assert DisplaySettings.from_dict(data)[0].fade_ms == want, given
    data["fade_ms"] = True
    settings, problems = DisplaySettings.from_dict(data)
    assert settings.fade_ms == 400 and "fade_ms ungültig" in problems


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
@pytest.mark.parametrize("field", ["fade_ms", "explored_dim", "brightness", "grid_width"])
def test_profile_rejects_non_finite(field, bad):
    """Prüfbefund N4 nach 25c: NaN und Unendlich (JSON erlaubt sie in Python) gelten als
    ungültig und ergeben den Standard, statt beim Laden abzubrechen."""
    data = DisplaySettings().to_dict()
    data[field] = bad
    settings, problems = DisplaySettings.from_dict(data)
    assert getattr(settings, field) == getattr(DisplaySettings(), field)
    assert f"{field} ungültig" in problems


def test_dialog_round_trip(qapp):
    profiles = DisplayProfiles().with_profile("Monitor", DisplaySettings(fade_ms=0))
    dialog = DisplayDialog(None, profiles, lambda p: None)
    assert dialog.fade_ms.value() == 0 and dialog.fade_ms.text() == "aus"
    dialog.fade_ms.setValue(250)
    assert dialog.read().fade_ms == 250
    assert dialog.profiles.current.fade_ms == 250


def test_dialog_shows_effective_value(qapp):
    """Prüfbefund N3 nach 25c: Der Dialog zeigt nie einen Wert, der anders wirkt."""
    dialog = DisplayDialog(None, DisplayProfiles(), lambda p: None)
    spin = dialog.fade_ms
    spin.setValue(0)
    spin.stepBy(1)
    assert spin.value() == 100  # aus, Pfeil hoch: 100
    spin.stepBy(1)
    assert spin.value() == 150
    spin.setValue(100)
    spin.stepBy(-1)
    assert spin.value() == 0 and spin.text() == "aus"
    for typed, shown in [(70, 100), (30, 100), (20, 0), (333, 350), (1000, 1000)]:
        spin.setValue(typed)
        assert spin.value() == shown, typed
        assert dialog.read().fade_ms == shown


def test_app_passes_fade_without_rerender(qapp, tmp_path):
    image = QImage(600, 400, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "a.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    try:
        a.scene.reveal_all()
        rendered = a.player_renderer.tiles_rendered
        profiles = a.profiles.with_profile(a.profiles.active, DisplaySettings(fade_ms=800))
        a.apply_display(profiles)
        assert a.player_renderer.display.fade_ms == 800
        assert a.player_renderer.tiles_rendered == rendered
    finally:
        a.player_window.close()
        a.dm_window.hide()
