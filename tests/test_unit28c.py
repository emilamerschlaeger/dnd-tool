"""Tests für Einheit 28c: keine Punktreihen aus sehr schmalen Sichtkeilen (F3, F8, E-101)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtGui import QColor, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from tests.test_unit28a import FOG, MH, MW, S, noise_pixmap, render, snap  # noqa: E402

from dnd_tool.core.player_snapshot import PlayerToken  # noqa: E402
from dnd_tool.core.walls import Wall  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import (  # noqa: E402
    PlayerRenderer,
    Reduced,
    drop_thin,
    erode_blocks,
    pad_edge,
    seen_region,
)
from dnd_tool.vision.party import BRIGHT_NO_GRID, Figure, VisionCache  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def in_full_square(e: np.ndarray) -> np.ndarray:
    """Eigene Rechnung: Block liegt in einem vollen 2 x 2-Quadrat (Rand wie Randblock)."""
    h, w = e.shape
    p = np.pad(e, 1, mode="edge")
    out = np.zeros_like(e)
    for r in range(h):
        for c in range(w):
            for dy in (0, 1):
                for dx in (0, 1):
                    if p[r + dy : r + dy + 2, c + dx : c + dx + 2].all():
                        out[r, c] = True
    return out & e


def diagonal_band(width=5, shape=(MH, MW)) -> np.ndarray:
    """Schräger Streifen der Stufe 2, so schmal, dass nach der Verkleinerung nur eine
    Kette einzelner Blöcke bleibt (wie ein schmaler Sichtkeil). Bei 5 Blöcken je Zeile
    bleibt genau einer je Zeile, bei 3 verschwindet der Streifen schon beim Verkleinern."""
    levels = np.zeros(shape, np.uint8)
    for y in range(10, min(shape) - 10):
        levels[y, y : y + width] = 2
    return levels


# --- drop_thin ---


def test_diagonal_chain_vanishes():
    e = np.zeros((10, 10), bool)
    for i in range(1, 9):
        e[i, i] = True
    assert not drop_thin(e).any()


def test_square_and_two_wide_shapes_stay():
    e = np.zeros((10, 10), bool)
    e[2:4, 2:4] = True  # 2 x 2
    e[6:8, 1:9] = True  # Streifen 2 breit
    assert (drop_thin(e) == e).all()


def test_one_wide_line_vanishes_but_map_edge_counts_as_outside_block():
    e = np.zeros((10, 10), bool)
    e[5, 2:8] = True  # Linie mitten in der Karte
    e[0, 2:8] = True  # Linie am oberen Kartenrand: außen zählt wie der Randblock
    out = drop_thin(e)
    assert not out[5].any()
    assert out[0, 2:8].all()


@pytest.mark.parametrize("seed", range(6))
def test_matches_own_calculation_and_is_subset(seed):
    rng = np.random.default_rng(seed)
    e = rng.random((25, 31)) < 0.55
    out = drop_thin(e)
    assert not (out & ~e).any()  # nie mehr als vorher
    assert (out == in_full_square(e)).all()


def test_band_leaves_chain_after_erosion_only():
    """Vorbedingung: Ohne 28c bliebe vom Streifen eine Kette einzelner Blöcke."""
    levels = diagonal_band()
    eroded = erode_blocks(levels == 2, border=True)
    assert eroded.sum() > 20
    assert not Reduced(levels).e2.any()
    assert not Reduced(levels).levels.any()


# --- Bild und Token-Zuschnitt ---


def test_band_shows_no_bright_dots(qapp):
    levels = diagonal_band()
    r = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb=FOG, fade_ms=0))
    r.apply(snap(levels))
    image = render(r)
    assert (image & 0xFFFFFF == 0x000000).all()


def test_monster_on_band_is_not_shown(qapp):
    levels = diagonal_band()
    pm = QPixmap(noise_pixmap())
    pm.fill(QColor("#00ff00"))
    r = PlayerRenderer(pm, PlayerDisplay(fog_rgb=FOG, fade_ms=0))
    y = 60 * S
    monster = PlayerToken("m", y + 6.0, y + 2.0, "#ff0000", 40.0)
    r.apply(snap(levels, [monster]))
    image = render(r)
    assert not ((image & 0xFFFFFF) == 0xFF0000).any()
    assert seen_region(levels, S).isEmpty()


def test_wide_band_still_shown(qapp):
    """Breiter Streifen bleibt entlang seiner ganzen Mitte sichtbar (Prüfung nach dem Bau
    28c, M1: vorher genügte ein einziges nicht schwarzes Pixel)."""
    levels = diagonal_band(width=10)
    r = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb=FOG, fade_ms=0))
    r.apply(snap(levels))
    image = render(r) & 0xFFFFFF
    # verkleinert bleiben je Zeile y die Blöcke y+2 bis y+7, Mitte bei Block y+5
    rows = range(20, 150)
    assert all(image[y * S + 2, (y + 5) * S + 2] != 0x000000 for y in rows)


def wedge(levels, y0, x0, slope, width, value, length=40):
    """Schmaler Keil mit Steigung ``slope`` (Spalten je Zeile), auch flach (H1)."""
    for k in range(length):
        y = y0 + k
        x = x0 + int(round(k * slope))
        if 0 <= y < levels.shape[0]:
            levels[y, max(x, 0) : max(x + width, 0)] = value


@pytest.mark.parametrize("seed", range(4))
def test_incremental_with_fade_at_tile_borders_equals_fresh(qapp, seed):
    """Prüfung nach dem Bau 28c, M2: mit Überblendung und gezielt über Kachelgrenzen,
    steile und flache Keile erscheinen, wachsen und verschwinden. Endbild nach dem Ende der
    Überblendung gleich dem eines frischen Renderers."""
    rng = np.random.default_rng(100 + seed)
    pixmap = noise_pixmap(seed)
    display = PlayerDisplay(fog_rgb=FOG, fade_ms=400)
    r = PlayerRenderer(pixmap, display)
    step = 512 // S  # Blöcke je Kachel
    levels = np.zeros((MH, MW), np.uint8)
    levels[:, : step // 2] = 1  # etwas Erkundetes als Hintergrund
    r.apply(snap(levels))
    for _ in range(10):
        levels = levels.copy()
        y0 = int(rng.choice([step - 20, step - 5, int(rng.integers(0, MH - 20))]))
        x0 = int(rng.choice([step - 12, 2 * step - 8, step - 3]))
        slope = float(rng.choice([0.2, 0.35, 0.5, 1.0, 2.0]))
        width = int(rng.integers(4, 9))
        value = int(rng.integers(0, 3))
        wedge(levels, y0, x0, slope, width, value)
        r.apply(snap(levels))
        r.finish_fades()
        fresh = PlayerRenderer(pixmap, display)
        fresh.apply(snap(levels))
        fresh.finish_fades()
        assert (render(r) == render(fresh)).all()


@pytest.mark.parametrize("seed", range(3))
def test_incremental_with_thin_wedges_equals_fresh(qapp, seed):
    """Schmale Keile erscheinen und verschwinden: schrittweise gerechnet wie frisch (T3)."""
    rng = np.random.default_rng(seed)
    r = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb=FOG, fade_ms=0))
    levels = np.zeros((MH, MW), np.uint8)
    for _ in range(6):
        y0, x0 = int(rng.integers(5, MH - 40)), int(rng.integers(5, MW - 40))
        width = int(rng.integers(2, 6))
        for k in range(30):
            levels[y0 + k, x0 + k : x0 + k + width] = rng.integers(1, 3)
        if rng.random() < 0.4:
            levels[y0 : y0 + 30, x0 : x0 + 30] = 0  # wieder zudecken
        r.apply(snap(levels))
        fresh = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb=FOG, fade_ms=0))
        fresh.apply(snap(levels))
        assert (render(r) == render(fresh)).all()


# --- Echte Sicht durch einen Spalt (Befund Abnahme Teil A) ---


def test_slit_view_leaves_no_thin_rest():
    """Figur sieht schräg durch einen Spalt von 4 px zwischen zwei Wandecken: echter,
    schmaler Keil hinter der Wand. Ohne 28c blieben dort dünne Reste (Punktreihe, Probe:
    25 Blöcke), mit 28c nur Blöcke in vollen 2 x 2-Quadraten."""
    mask, behind = slit_view(gap=4.0)
    eroded = erode_blocks(mask == 2, border=True) & behind
    assert (mask == 2)[behind].any()  # hinter dem Spalt ist etwas zu sehen
    thin = eroded & ~in_full_square(eroded)  # eigene Rechnung, nicht drop_thin
    assert thin.any()  # Vorbedingung: ohne 28c dünne Reste
    reduced = Reduced(mask).e2
    # Prüfung nach dem Bau 28c, M1: genau die dünnen Reste sind weg, der Rest bleibt
    assert not (reduced & thin).any()
    assert ((reduced & behind) == (eroded & ~thin)).all()


def slit_view(gap: float) -> tuple[np.ndarray, np.ndarray]:
    """Sicht einer Figur schräg durch einen Spalt der Breite ``gap`` px in einer Wand quer
    zur Diagonale von Rand zu Rand (Spalt bei (130, 130)). Rückgabe: Stufen und Bereich
    jenseits der Wand."""
    h = gap / 2 / np.sqrt(2)
    walls = [
        Wall("a", 130 - h, 130 + h, 0, 260, "wall", False),
        Wall("b", 130 + h, 130 - h, 260, 0, "wall", False),
    ]
    cache = VisionCache(400, 400)
    vision = cache.compute(walls, [Figure("f", 60, 60, 40, True, None, None)], BRIGHT_NO_GRID)
    mask = vision.mask.astype(np.uint8) * 2
    yy, xx = np.mgrid[0 : mask.shape[0], 0 : mask.shape[1]]
    return mask, (xx * S + 2) + (yy * S + 2) > 270


def test_wide_slit_view_stays_visible():
    """Prüfung nach dem Bau 28c, M1: Durch einen breiten Spalt bleibt Sicht übrig."""
    mask, behind = slit_view(gap=10.0)
    assert (Reduced(mask).e2 & behind).sum() > 50


# --- Rand und schmale Masken (Prüfung nach dem Bau 28c, Bestätigung ohne Test) ---


@pytest.mark.parametrize("shape", [(1, 1), (1, 7), (7, 1), (2, 5), (5, 2), (4, 6)])
def test_pad_edge_equals_np_pad(shape):
    rng = np.random.default_rng(sum(shape))
    for dtype in (bool, np.uint8):
        for _ in range(20):
            a = (rng.random(shape) < 0.5).astype(dtype)
            assert np.array_equal(pad_edge(a), np.pad(a, 1, mode="edge"))
            assert pad_edge(a).dtype == a.dtype


@pytest.mark.parametrize("length", range(1, 11))
def test_drop_thin_on_single_rows_and_columns(length):
    """Alle Masken aus 1 Zeile oder 1 Spalte bis Länge 10, gegen die eigene Rechnung."""
    for bits in range(1 << length):
        row = np.array([(bits >> i) & 1 for i in range(length)], dtype=bool)[None, :]
        assert np.array_equal(drop_thin(row), in_full_square(row))
        assert np.array_equal(drop_thin(row.T), in_full_square(row.T))


@pytest.mark.parametrize("shape", [(2, 2), (2, 3), (3, 3)])
def test_drop_thin_on_all_small_masks(shape):
    count = shape[0] * shape[1]
    for bits in range(1 << count):
        e = np.array([(bits >> i) & 1 for i in range(count)], dtype=bool).reshape(shape)
        assert np.array_equal(drop_thin(e), in_full_square(e))


# --- Neuzeichnen: Reichweite von drop_thin über die Kachelgrenze (Sabotage 9) ---

# Gefunden per Suche (Skript im Scratchpad): Muster vor der Kachelgrenze bei Block 128
BORDER_PATCH = [
    [2, 2, 2, 2, 0, 2, 2, 2, 2, 2, 2, 2],
    [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
    [2, 0, 0, 2, 0, 2, 2, 0, 2, 2, 0, 2],
    [2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 2, 2],
    [2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 2, 2],
    [2, 0, 2, 2, 2, 0, 0, 0, 2, 2, 0, 2],
    [2, 2, 0, 0, 2, 2, 0, 2, 2, 2, 2, 2],
    [2, 2, 0, 2, 0, 2, 2, 2, 2, 2, 2, 0],
    [0, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
    [2, 2, 0, 2, 2, 2, 2, 2, 2, 2, 2, 2],
    [2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 0, 2],
    [2, 2, 2, 0, 0, 2, 2, 2, 2, 2, 0, 2],
]


@pytest.mark.parametrize("fade_ms", [0, 400])
def test_change_three_blocks_before_tile_border_redraws_next_tile(qapp, fade_ms):
    """Seit 28c wirkt eine Änderung über Verkleinern und drop_thin bis 2 Blöcke weit auf
    die verkleinerten Stufen, die glatte Kante noch einen Block weiter. Eine Änderung 3
    Blöcke vor der Kachelgrenze ändert so Pixel in der Nachbarkachel. Das Neuzeichnen
    erfasst das, weil es die verkleinerten Stufen selbst vergleicht. Ohne diesen Vergleich
    (nur die Rohstufen um 2 Blöcke erweitert) bliebe die Nachbarkachel alt."""
    step = 512 // S
    pixmap = noise_pixmap(1)
    display = PlayerDisplay(fog_rgb=FOG, fade_ms=fade_ms)
    levels = np.zeros((MH, MW), np.uint8)
    levels[30:42, step - 8 : step + 4] = np.array(BORDER_PATCH, np.uint8)
    r = PlayerRenderer(pixmap, display)
    r.apply(snap(levels))
    r.finish_fades()
    new = levels.copy()
    new[38, step - 3] = 2 - new[38, step - 3]
    r.apply(snap(new))
    r.finish_fades()
    fresh = PlayerRenderer(pixmap, display)
    fresh.apply(snap(new))
    fresh.finish_fades()
    assert (render(r) == render(fresh)).all()
