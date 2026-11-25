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
    seen_region,
)
from dnd_tool.vision.party import Figure, VisionCache  # noqa: E402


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
    levels = diagonal_band(width=10)
    r = PlayerRenderer(noise_pixmap(), PlayerDisplay(fog_rgb=FOG, fade_ms=0))
    r.apply(snap(levels))
    assert (render(r) & 0xFFFFFF != 0x000000).any()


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
    walls = [  # Wand quer zur Diagonale von Rand zu Rand, Spalt bei (130, 130)
        Wall("a", 128.59, 131.41, 0, 260, "wall", False),
        Wall("b", 131.41, 128.59, 260, 0, "wall", False),
    ]
    cache = VisionCache(400, 400)
    vision = cache.compute(walls, [Figure("f", 60, 60, 40, True)])
    mask = vision.mask.astype(np.uint8) * 2
    yy, xx = np.mgrid[0 : mask.shape[0], 0 : mask.shape[1]]
    behind = (xx * S + 2) + (yy * S + 2) > 270  # jenseits der Wand
    eroded = erode_blocks(mask == 2, border=True) & behind
    assert (mask == 2)[behind].any()  # hinter dem Spalt ist etwas zu sehen
    assert eroded.any() and not (in_full_square(eroded) == eroded).all()  # dünne Reste
    reduced = Reduced(mask).e2
    assert (in_full_square(reduced) == reduced).all()
