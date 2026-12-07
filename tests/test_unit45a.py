"""Tests für Plan 45a (Analyse 2026-11, Paket 1c): Kalibrier-Fehlklick (B-22, E-152) und
Gleiten beim Greifen eines anderen Tokens (B-14, T5). Übernommen und erweitert aus den
Nachweisen der Analyse 2 und 2b, Bedienung über echte Mausereignisse."""

import math
import os
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QMouseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import MIN_CELL_PX, Grid, grid_from_corners  # noqa: E402
from dnd_tool.ui_dm.renderer import GLIDE_MS  # noqa: E402
from dnd_tool.ui_dm.window import STEEP_CORNERS, DmWindow  # noqa: E402

LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier
CELL = 50


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def make_app(tmp_path, w, h):
    image = QImage(w, h, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = Path(tmp_path) / "karte.png"
    assert image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.dm_window.resize(900, 700)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(w / 2, h / 2)
    QApplication.processEvents()
    return a


@pytest.fixture
def big_app(qapp, tmp_path):
    a = make_app(tmp_path, 1200, 900)
    yield a
    a.player_window.close()
    a.dm_window.hide()


@pytest.fixture
def app(qapp, tmp_path):
    a = make_app(tmp_path, 400, 300)
    a.scene.set_grid(Grid(0, 0, CELL))
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(200, 150)
    QApplication.processEvents()
    yield a
    a.player_window.close()
    a.dm_window.hide()


# --- B-22: Kalibrierung ---


def test_min_cell_bound():
    """E-152: genau 8 px angenommen, 7,9 px abgelehnt."""
    assert grid_from_corners((0, 0), (80, 80), 10).grid.cell_size == MIN_CELL_PX
    with pytest.raises(ValueError, match="mindestens 8 px"):
        grid_from_corners((0, 0), (79, 79), 10)


def test_min_cell_checks_mean_cell():
    """Waagerecht genau 8 px, senkrecht kleiner: das Mittel liegt unter 8 px."""
    with pytest.raises(ValueError, match="mindestens 8 px"):
        grid_from_corners((0, 0), (80, 30), 10)  # 4 Felder senkrecht zu 7,5 px


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
@pytest.mark.parametrize("field", [0, 1, 2])
def test_grid_rejects_non_finite(field, value):
    values = [10.0, 20.0, 50.0]
    values[field] = value
    with pytest.raises(ValueError):
        Grid(*values)


def test_steep_corners_flagged():
    assert grid_from_corners((0, 0), (100, 600), 10).steep
    assert not grid_from_corners((0, 0), (600, 600), 10).steep


def click_scene(view, x, y):
    QTest.mouseClick(view.viewport(), LEFT, NO, view.mapFromScene(x, y))
    QApplication.processEvents()


def calibrate(app, a, b, cells, monkeypatch, zoom=1.0):
    win = app.dm_window
    view = win.view
    monkeypatch.setattr(DmWindow, "ask_cells_x", lambda self: cells)
    view.resetTransform()
    view.scale(zoom, zoom)
    view.centerOn(*a)
    QApplication.processEvents()
    win.start_calibration()
    click_scene(view, *a)
    view.centerOn(*b)
    QApplication.processEvents()
    start = time.perf_counter()
    click_scene(view, *b)
    return time.perf_counter() - start


@pytest.mark.parametrize("cells", [10, 100, 1000])
def test_b22_misclick_below_first_corner_rejected(big_app, monkeypatch, cells):
    """Fehlklick bei 400 %: zweite Ecke 0,25 px neben der senkrechten Linie. Abgelehnt mit
    Meldung, kein Grid, kein Hänger (vorher 0,5 / 5 / 67 s)."""
    seconds = calibrate(big_app, (300, 100), (300.25, 800), cells, monkeypatch, zoom=4.0)
    assert big_app.scene.grid is None
    assert "mindestens 8 px" in big_app.dm_window.statusBar().currentMessage()
    assert seconds < 1.0


def test_b22_steep_corners_warn(big_app, monkeypatch):
    """Ecken fast senkrecht übereinander, aber Zelle groß genug: Grid gesetzt, mit Warnung."""
    calibrate(big_app, (300, 100), (400, 800), 1, monkeypatch)
    assert big_app.scene.grid is not None
    assert STEEP_CORNERS in big_app.dm_window.statusBar().currentMessage()


def test_b22_normal_calibration_without_warning(big_app, monkeypatch):
    calibrate(big_app, (100, 100), (600, 600), 10, monkeypatch)
    assert big_app.scene.grid.cell_size == pytest.approx(50, abs=0.5)
    assert STEEP_CORNERS not in big_app.dm_window.statusBar().currentMessage()


# --- B-14: Gleiten ---


def press_move_release(view, start, end, steps=4) -> None:
    """Greifen, mit gedrückter Taste ziehen, loslassen. Ohne Warten danach."""
    vp = view.viewport()
    a = view.mapFromScene(*start)
    b = view.mapFromScene(*end)
    QTest.mousePress(vp, LEFT, NO, a)
    for i in range(1, steps + 1):
        p = QPointF(a.x() + (b.x() - a.x()) * i / steps, a.y() + (b.y() - a.y()) * i / steps)
        QApplication.sendEvent(
            vp,
            QMouseEvent(
                QEvent.Type.MouseMove, p, vp.mapToGlobal(p), Qt.MouseButton.NoButton, LEFT, NO
            ),
        )
    QTest.mouseRelease(vp, LEFT, NO, b)


def test_b14_other_token_finishes_glide(app):
    """A gleitet, B wird gegriffen: A endet exakt im Zielfeld, B wird normal abgelegt."""
    scene = app.scene
    first = scene.create_token(75, 75, "#ff0000")
    second = scene.create_token(275, 225, "#0000ff")
    view = app.dm_window.view
    press_move_release(view, (75, 75), (160, 80))  # gleitet nach (175, 75)
    assert app.dm_renderer.gliding
    QTest.qWait(GLIDE_MS // 3)
    press_move_release(view, (275, 225), (275, 175))
    assert (scene.tokens[first.id].x, scene.tokens[first.id].y) == (175.0, 75.0)
    QTest.qWait(GLIDE_MS + 200)
    QApplication.processEvents()
    assert (scene.tokens[first.id].x, scene.tokens[first.id].y) == (175.0, 75.0)
    assert (scene.tokens[second.id].x, scene.tokens[second.id].y) == (275.0, 175.0)


def test_b14_same_token_stops_glide(app):
    """Dasselbe Token neu gegriffen: Gleiten hält an der aktuellen Stelle an (wie bisher)."""
    scene = app.scene
    first = scene.create_token(75, 75, "#ff0000")
    view = app.dm_window.view
    press_move_release(view, (75, 75), (160, 80))
    QTest.qWait(GLIDE_MS // 3)
    token = scene.tokens[first.id]
    x_mid = token.x
    assert 75 < x_mid < 175
    QTest.mousePress(view.viewport(), LEFT, NO, view.mapFromScene(x_mid, token.y))
    QApplication.processEvents()
    assert not app.dm_renderer.gliding
    assert scene.tokens[first.id].x == pytest.approx(x_mid, abs=1)
    QTest.mouseRelease(view.viewport(), LEFT, NO, view.mapFromScene(x_mid, token.y))
