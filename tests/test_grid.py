"""Tests für core.grid: Quadratraster und Kalibrierung (K3), ohne Qt."""

import itertools

import pytest

from dnd_tool.core.grid import DEVIATION_WARNING, Grid, grid_from_corners, grid_lines
from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import Scene

# Testkarte mit "eingebranntem" Raster: krummer Ursprung, krumme Zellgröße
TRUE = Grid(origin_x=37.4, origin_y=23.9, cell_size=61.3)


def corner(col: int, row: int) -> tuple[float, float]:
    return (TRUE.origin_x + col * TRUE.cell_size, TRUE.origin_y + row * TRUE.cell_size)


def test_grid_cell_at_and_center_roundtrip():
    g = Grid(10, 20, 50)
    assert g.cell_at(10, 20) == (0, 0)
    assert g.cell_at(9.9, 19.9) == (-1, -1)
    assert g.cell_center(2, 3) == (135, 195)
    assert g.cell_at(*g.cell_center(7, 4)) == (7, 4)


def test_grid_rejects_invalid_size():
    with pytest.raises(ValueError):
        Grid(0, 0, 0)


def test_exact_corners_give_exact_grid():
    cal = grid_from_corners(corner(1, 1), corner(25, 15), 24)
    assert cal.cells_x == 24 and cal.cells_y == 14
    assert cal.grid.cell_size == pytest.approx(TRUE.cell_size)
    assert cal.grid.origin_x == pytest.approx(TRUE.origin_x)
    assert cal.grid.origin_y == pytest.approx(TRUE.origin_y)
    assert cal.deviation == pytest.approx(0, abs=1e-9)


# 0,5 px Klickfehler auf der Karte = 2 px auf dem Bildschirm bei 400 % Zoom (Entscheidung Emil, A)
@pytest.mark.parametrize("noise", list(itertools.product([-0.5, 0, 0.5], repeat=4)))
def test_k3_fields_1_and_20_match_burnt_grid(noise):
    """Akzeptanz K3: Feld 1 und Feld 20 liegen im Bildgrid (0,5 px Klickfehler, Zoom >= 400 %)."""
    ax, ay = corner(1, 1)
    bx, by = corner(25, 15)
    cal = grid_from_corners((ax + noise[0], ay + noise[1]), (bx + noise[2], by + noise[3]), 24)
    tolerance = 0.02 * TRUE.cell_size
    for col in (0, 19):  # Feld 1 und Feld 20 einer Zeile
        true_center = TRUE.cell_center(col, 2)
        found = cal.grid.cell_center(*cal.grid.cell_at(*true_center))
        assert found[0] == pytest.approx(true_center[0], abs=tolerance)
        assert found[1] == pytest.approx(true_center[1], abs=tolerance)


def test_corner_order_does_not_matter():
    a, b = corner(1, 1), corner(25, 15)
    g1 = grid_from_corners(a, b, 24).grid
    g2 = grid_from_corners(b, a, 24).grid
    g3 = grid_from_corners((a[0], b[1]), (b[0], a[1]), 24).grid
    assert g1 == g2 == g3


def test_goblin_ambush_dimensions():
    """32 × 20 Felder auf 3200 × 2000 px, Ecken an den Bildrändern."""
    cal = grid_from_corners((0, 0), (3200, 2000), 32)
    assert (cal.cells_x, cal.cells_y) == (32, 20)
    assert cal.grid.cell_size == pytest.approx(100)
    assert (cal.grid.origin_x, cal.grid.origin_y) == pytest.approx((0, 0))


def test_distorted_map_is_flagged():
    # waagerecht 100 px, senkrecht 103 px pro Feld
    cal = grid_from_corners((0, 0), (2000, 10 * 103), 20)
    assert cal.deviation > DEVIATION_WARNING
    assert cal.is_suspicious


def test_same_row_corners_use_horizontal_size():
    cal = grid_from_corners((50, 50), (550, 52), 5)
    assert cal.cells_y == 0
    assert cal.grid.cell_size == pytest.approx(100)
    assert not cal.is_suspicious


@pytest.mark.parametrize(("a", "b", "n"), [((0, 0), (100, 100), 0), ((5, 0), (5, 100), 3)])
def test_invalid_input_rejected(a, b, n):
    with pytest.raises(ValueError):
        grid_from_corners(a, b, n)


def test_scene_set_grid_notifies():
    scene = Scene(400, 300)
    calls = []
    scene.subscribe(lambda: calls.append(1))
    g = Grid(0, 0, 50)
    scene.set_grid(g)
    scene.set_grid(g)  # keine Änderung
    scene.set_player_grid_visible(False)  # keine Änderung
    scene.set_player_grid_visible(True)
    assert scene.grid == g
    assert calls == [1, 1]


def test_player_grid_only_when_switched_on():
    """K4: Das Grid erreicht die Spieler nur über PlayerGrid und nur, wenn eingeschaltet."""
    scene = Scene(400, 300)
    scene.release_to_players()  # Spielersicht freigeben (E-042)
    scene.set_player_grid_visible(True)
    assert project(scene).grid is None  # eingeschaltet, aber nicht kalibriert
    scene.set_grid(Grid(10, 20, 50))
    snap = project(scene)
    assert (snap.grid.origin_x, snap.grid.origin_y, snap.grid.cell_size) == (10, 20, 50)
    scene.set_player_grid_visible(False)
    assert project(scene).grid is None


def test_grid_lines_cover_map():
    lines = grid_lines(10, 20, 50, 200, 120)
    vertical = [ln for ln in lines if ln[0] == ln[2]]
    horizontal = [ln for ln in lines if ln[1] == ln[3]]
    assert [ln[0] for ln in vertical] == [10, 60, 110, 160]
    assert [ln[1] for ln in horizontal] == [20, 70, 120]  # 120 = Kartenrand
    assert all(ln[1] == 0 and ln[3] == 120 for ln in vertical)
    with pytest.raises(ValueError):
        grid_lines(0, 0, 0, 10, 10)


# --- Einrasten (T5) ---


@pytest.mark.parametrize(
    ("size", "expected"),
    [
        (0.5, (75, 125)),  # Feldmitte
        (1.0, (75, 125)),  # Feldmitte
        (3.0, (75, 125)),  # Mitte des mittleren Felds
        (2.0, (100, 100)),  # nächster Kreuzungspunkt
        (4.0, (100, 100)),
    ],
)
def test_snap_by_size(size, expected):
    g = Grid(0, 0, 50)
    assert g.snap(88, 112, size) == expected


def test_snap_respects_origin():
    g = Grid(10, 20, 50)
    assert g.snap(12, 22, 1.0) == (35, 45)
    assert g.snap(12, 22, 2.0) == (10, 20)


def test_scene_snapping():
    scene = Scene(400, 300)
    t = scene.create_token(88, 112, "#000000")
    assert (t.x, t.y) == (88, 112)  # ohne Grid kein Einrasten
    scene.set_grid(Grid(0, 0, 50))
    scene.place_token(t.id, 88, 112)
    assert (t.x, t.y) == (75, 125)
    scene.set_token_size(t.id, 2.0)  # gerade Größe: auf den Kreuzungspunkt
    assert (t.x, t.y) in {(50, 100), (100, 100), (50, 150), (100, 150)}
    u = scene.create_token(88, 112, "#000000", 2.0)
    assert (u.x, u.y) == (100, 100)
