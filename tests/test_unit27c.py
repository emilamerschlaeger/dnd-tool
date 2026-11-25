"""Tests für Einheit 27c: glatte Schnittkanten an Tokens, nur nach innen (E-079, F8)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QRectF  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.core.player_snapshot import PlayerFog, PlayerSnapshot, PlayerToken  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import (  # noqa: E402
    PlayerRenderer,
    erode_blocks,
    seen_region,
    token_box,
)

S = 4  # Kartenpixel je Block
UP = 4  # Rasterpunkte je Kartenpixel beim Nachrechnen


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def raster(path: QPainterPath, h: int, w: int) -> np.ndarray:
    """Pfad gerastert, UP Punkte je Kartenpixel, ohne Glättung."""
    image = QImage(w * S * UP, h * S * UP, QImage.Format.Format_RGB32)
    image.fill(QColor("black"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
    painter.scale(UP, UP)
    painter.fillPath(path, QColor("white"))
    painter.end()
    arr = np.frombuffer(image.constBits(), np.uint32).reshape(image.height(), -1)
    return (arr[:, : image.width()] & 0xFF) > 0


def blocks_to_raster(blocks: np.ndarray) -> np.ndarray:
    return np.repeat(np.repeat(blocks, S * UP, axis=0), S * UP, axis=1)


def random_seen(rng, h, w) -> np.ndarray:
    coarse = rng.random((h // 5 + 1, w // 5 + 1)) < 0.5
    seen = np.repeat(np.repeat(coarse, 5, 0), 5, 1)[:h, :w]
    seen = seen | (rng.random((h, w)) < 0.05)  # Inseln
    seen = seen & ~(rng.random((h, w)) < 0.05)  # Löcher
    return seen


@pytest.mark.parametrize("seed", range(12))
def test_smooth_region_inside_stair(qapp, seed):
    """Kern von 27c: Kein Punkt des glatten Bereichs liegt außerhalb der Stufe 2."""
    rng = np.random.default_rng(seed)
    h, w = 30, 45
    seen = random_seen(rng, h, w)
    path = seen_region(seen.astype(np.uint8) * 2, S)
    got = raster(path, h, w)
    assert not (got & ~blocks_to_raster(seen)).any()
    # und nicht trivial leer: der größte Teil des Verkleinerten ist dabei (abgerundete Ecken
    # kosten bei kleinen Inseln anteilig mehr, gemessen 83 bis 89 Prozent)
    eroded = blocks_to_raster(erode_blocks(seen))
    assert got.sum() >= 0.75 * eroded.sum() > 0


def test_holes_islands_single_block_and_edge(qapp):
    seen = np.zeros((20, 20), dtype=bool)
    seen[:, :] = True
    seen[8:11, 8:11] = False  # Loch
    seen[0:2, 15:20] = False  # Einschnitt am Rand
    path = seen_region(seen.astype(np.uint8) * 2, S)
    got = raster(path, 20, 20)
    assert not (got & ~blocks_to_raster(seen)).any()
    centre = (9.5 * S * UP, 9.5 * S * UP)
    assert not got[int(centre[1]), int(centre[0])]  # Loch bleibt Loch
    single = np.zeros((10, 10), dtype=np.uint8)
    single[5, 5] = 2
    assert seen_region(single, S).isEmpty()  # einzelner Block verschwindet
    edge = np.full((10, 10), 2, dtype=np.uint8)
    got = raster(seen_region(edge, S), 10, 10)
    # Seit 28a (M2, E-093): außerhalb der Karte zählt wie der Randblock, kein Fog-Rahmen
    # (bewusst geändert, vorher einen Block nach innen)
    assert got.all()  # auch die Kartenecken (Umrisse am Kartenrand fortgesetzt, 28a)


def test_diagonal_touch_stays_inside(qapp):
    """Zwei Flächen, die sich nach dem Verkleinern nur über eine Ecke berühren."""
    seen = np.zeros((20, 20), dtype=bool)
    seen[1:10, 1:10] = True
    seen[9:19, 9:19] = True  # Überlappung 1 Block, nach dem Verkleinern Eckberührung
    got = raster(seen_region(seen.astype(np.uint8) * 2, S), 20, 20)
    assert not (got & ~blocks_to_raster(seen)).any()
    assert got.any()


def test_corners_are_smooth(qapp):
    """Die Kante ist kein Treppenverlauf mehr: An einer Ecke liegt der Eckpunkt nicht im
    Bereich, die Kantenmitte schon."""
    seen = np.zeros((20, 20), dtype=np.uint8)
    seen[2:18, 2:18] = 2
    path = seen_region(seen, S)
    corner = 3 * S  # Ecke des verkleinerten Bereichs
    assert not path.contains(QRectF(corner, corner, 0.5, 0.5).center())
    assert path.contains(QRectF(10 * S, corner + 0.5, 0, 0).center())


@pytest.mark.parametrize("seed", range(6))
def test_windows_equal_full_inside_boxes(qapp, seed):
    """Mit Token-Fenstern ist der Bereich innerhalb jedes Fensters derselbe wie ohne."""
    rng = np.random.default_rng(seed)
    h, w = 40, 60
    seen = random_seen(rng, h, w).astype(np.uint8) * 2
    boxes = []
    for _ in range(5):
        x, y = rng.uniform(0, w * S), rng.uniform(0, h * S)
        boxes.append(token_box(float(x), float(y), float(rng.choice([20, 40, 60]))))
    full = raster(seen_region(seen, S), h, w)
    part = raster(seen_region(seen, S, tuple(boxes)), h, w)
    # Nie außerhalb der Stufe 2. Außerhalb der Token-Flächen darf die Fenster-Variante von
    # der ganzen Karte abweichen (kürzere Kanten am Fensterrand), dort liegt kein Token
    assert not (part & ~blocks_to_raster(seen == 2)).any()
    for x0, y0, x1, y1 in boxes:
        ys = slice(max(int(y0 * UP), 0), max(int(y1 * UP) + 1, 0))
        xs = slice(max(int(x0 * UP), 0), max(int(x1 * UP) + 1, 0))
        assert (part[ys, xs] == full[ys, xs]).all()


def test_token_box_covers_drawn_token(qapp):
    """Das Fenster umfasst alles, was ein Token zeichnet (Kreis und Rand)."""
    renderer = PlayerRenderer(QPixmap(400, 300))
    snap = snapshot(np.full((75, 100), 2, np.uint8), [PlayerToken("o", 200, 150, "#d03030", 80)])
    renderer.apply(snap)
    item = renderer.items["o"]
    drawn = item.sceneBoundingRect()
    x0, y0, x1, y1 = token_box(200, 150, 80)
    assert x0 <= drawn.left() and y0 <= drawn.top()
    assert drawn.right() <= x1 and drawn.bottom() <= y1


def snapshot(levels, tokens, width=400, height=300):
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


def render(renderer) -> QImage:
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("magenta"))
    painter = QPainter(image)
    renderer.scene.render(painter, QRectF(0, 0, 400, 300), QRectF(0, 0, 400, 300))
    painter.end()
    return image


def test_monster_in_open_area_whole(qapp):
    pm = QPixmap(400, 300)
    pm.fill(QColor("white"))
    renderer = PlayerRenderer(pm, PlayerDisplay(fade_ms=0))
    monster = PlayerToken("o", 200, 150, "#d03030", 60)
    renderer.apply(snapshot(np.full((75, 100), 2, np.uint8), [monster]))
    image = render(renderer)
    # Rand des Kreises (Abstand 28 px) noch rot bzw. Rand schwarz, also ganz zu sehen
    assert QColor(image.pixel(200 + 26, 150)).name() == "#d03030"
    assert QColor(image.pixel(200 - 26, 150)).name() == "#d03030"


def test_moving_monster_updates_clip(qapp):
    """Der Zuschnitt hängt jetzt auch an den Token-Flächen: Bewegt sich ein Monster in
    einen anderen gesehenen Bereich, wird es dort gezeigt."""
    pm = QPixmap(400, 300)
    pm.fill(QColor("white"))
    renderer = PlayerRenderer(pm, PlayerDisplay(fade_ms=0))
    levels = np.zeros((75, 100), np.uint8)
    levels[5:30, 5:30] = 2  # links oben
    levels[45:70, 70:95] = 2  # rechts unten
    renderer.apply(snapshot(levels, [PlayerToken("o", 70, 70, "#d03030", 40)]))
    assert QColor(render(renderer).pixel(70, 70)).name() == "#d03030"
    renderer.apply(snapshot(levels, [PlayerToken("o", 330, 230, "#d03030", 40)]))
    image = render(renderer)
    assert QColor(image.pixel(330, 230)).name() == "#d03030"
    renderer.apply(snapshot(levels, [PlayerToken("o", 200, 150, "#d03030", 40)]))
    assert QColor(render(renderer).pixel(200, 150)).name() != "#d03030"  # dazwischen: Fog


def test_token_scale_change_updates_clip(qapp):
    pm = QPixmap(400, 300)
    pm.fill(QColor("white"))
    renderer = PlayerRenderer(pm, PlayerDisplay(fade_ms=0, token_scale=50))
    levels = np.full((75, 100), 2, np.uint8)
    renderer.apply(snapshot(levels, [PlayerToken("o", 200, 150, "#d03030", 100)]))
    renderer.set_display(PlayerDisplay(fade_ms=0, token_scale=200))  # Token doppelt so groß
    image = render(renderer)
    assert QColor(image.pixel(200 + 90, 150)).name() == "#d03030"  # weit außen noch da
