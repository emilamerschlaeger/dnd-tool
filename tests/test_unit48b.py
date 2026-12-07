"""Tests für Plan 48b (B5 der Analyse 1): ``edge_blocks`` getrennt nach Spalten und Zeilen,
``block_cover`` mit 16-bit-Code und Tabelle. Pflicht: gleiche Werte wie die alte Fassung."""

import numpy as np
import pytest

from dnd_tool.ui_player import renderer as R


def old_edge_blocks(pad, r0, c0, rows, cols):
    """Fassung vor Plan 48b, wörtlich."""
    block = pad[r0 : r0 + rows + 2, c0 : c0 + cols + 2]
    low = np.ones((rows, cols), dtype=bool)
    high = np.zeros((rows, cols), dtype=bool)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            n = block[dy : dy + rows, dx : dx + cols]
            low &= n
            high |= n
    return high & ~low


def old_block_cover(pad, by, bx, scale):
    """Fassung vor Plan 48b, wörtlich."""
    table, off_y, off_x = R._cover_table(scale)
    lut = np.rint(table * 255).astype(np.uint8)
    n = [[pad[by + dy, bx + dx].astype(np.int64) for dx in range(3)] for dy in range(3)]
    quad = np.stack(
        [
            n[oy][ox] + 2 * n[oy][ox + 1] + 4 * n[oy + 1][ox] + 8 * n[oy + 1][ox + 1]
            for oy in (0, 1)
            for ox in (0, 1)
        ],
        axis=1,
    )
    which = (off_y + 1) * 2 + (off_x + 1)
    code = quad[:, which]
    out = lut[np.arange(scale * scale)[None, :], code]
    return out.reshape(len(by), scale, scale)


def random_pad(seed, rows, cols):
    rng = np.random.default_rng(seed)
    kind = seed % 3
    if kind == 0:  # Rauschen mit wechselnder Dichte
        return rng.random((rows, cols)) < rng.uniform(0.05, 0.95)
    if kind == 1:  # Flächen mit Kanten
        coarse = rng.random((rows // 5 + 1, cols // 5 + 1)) < 0.5
        return np.repeat(np.repeat(coarse, 5, 0), 5, 1)[:rows, :cols]
    pad = np.zeros((rows, cols), bool)  # Kreis
    yy, xx = np.ogrid[:rows, :cols]
    pad[(yy - rows / 2) ** 2 + (xx - cols / 2) ** 2 < (min(rows, cols) / 3) ** 2] = True
    return pad


@pytest.mark.parametrize("seed", range(24))
def test_b5_edge_blocks_same(seed):
    rng = np.random.default_rng(seed)
    rows, cols = int(rng.integers(3, 90)), int(rng.integers(3, 90))
    pad = random_pad(seed, rows + 2, cols + 2)
    assert np.array_equal(
        R.edge_blocks(pad, 0, 0, rows, cols), old_edge_blocks(pad, 0, 0, rows, cols)
    )
    # Ausschnitt mit Versatz wie im Teil-Update
    r0, c0 = int(rng.integers(0, rows)), int(rng.integers(0, cols))
    n_rows, n_cols = rows - r0, cols - c0
    assert np.array_equal(
        R.edge_blocks(pad, r0, c0, n_rows, n_cols), old_edge_blocks(pad, r0, c0, n_rows, n_cols)
    )


@pytest.mark.parametrize("scale", [1, 2, 3, 4, 5, 8])
@pytest.mark.parametrize("seed", range(8))
def test_b5_block_cover_same(seed, scale):
    rng = np.random.default_rng(seed)
    rows, cols = int(rng.integers(1, 60)), int(rng.integers(1, 60))
    pad = random_pad(seed, rows + 2, cols + 2)
    by, bx = np.nonzero(rng.random((rows, cols)) < 0.6)
    new = R.block_cover(pad, by, bx, scale)
    old = old_block_cover(pad, by, bx, scale)
    assert new.dtype == old.dtype and new.shape == old.shape
    assert np.array_equal(new, old)


def test_b5_block_cover_all_16bit_codes():
    """Jede der 512 Umgebungen 3 x 3 einmal: alle vorkommenden Codes stimmen."""
    codes = np.arange(512)
    pads = ((codes[:, None] >> np.arange(9)) & 1).astype(bool).reshape(512, 3, 3)
    pad = np.zeros((3, 512 * 3), bool)
    for k in range(512):
        pad[:, 3 * k : 3 * k + 3] = pads[k]
    by = np.zeros(512, dtype=np.intp)
    bx = np.arange(512) * 3
    assert np.array_equal(R.block_cover(pad, by, bx, 4), old_block_cover(pad, by, bx, 4))


def test_b5_block_cover_non_bool_and_view_pad():
    """uint8-Maske und nicht zusammenhängende Ansicht wie np.pad-Ausschnitte."""
    rng = np.random.default_rng(9)
    big = rng.random((70, 90)) < 0.5
    view = big[5:50, 7:80]
    by, bx = np.nonzero(np.ones((43, 71), bool))
    assert np.array_equal(R.block_cover(view, by, bx, 4), old_block_cover(view, by, bx, 4))
    as_int = view.astype(np.uint8)
    assert np.array_equal(R.block_cover(as_int, by, bx, 4), old_block_cover(as_int, by, bx, 4))


def test_b5_empty_selection():
    pad = np.ones((5, 5), bool)
    empty = np.zeros(0, dtype=np.intp)
    assert R.block_cover(pad, empty, empty, 4).shape == (0, 4, 4)
