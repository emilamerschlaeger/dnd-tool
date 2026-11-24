"""Tests für Einheit 27a: Doppelklick im Pinselmodus und beim Ecken wählen (F1, K3)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402

LEFT = Qt.MouseButton.LeftButton
RIGHT = Qt.MouseButton.RightButton
NO = Qt.KeyboardModifier.NoModifier
SHIFT = Qt.KeyboardModifier.ShiftModifier


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def app(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    QApplication.processEvents()
    view = a.dm_window.view
    view.resetTransform()
    view.centerOn(200, 150)
    yield a
    a.player_window.close()
    a.dm_window.hide()


@pytest.fixture
def brush(app):
    app.scene.set_grid(Grid(0, 0, 50))
    app.dm_window.refresh_actions()
    app.dm_window.set_brush_size(0.5)  # Radius 12,5 px
    app.dm_window.action_brush.trigger()
    assert app.dm_window.view.brushing
    return app


def vp(view, x, y) -> QPoint:
    return view.mapFromScene(x, y)


def double_click(view, first, second, button=LEFT, mods=NO):
    """Folge eines echten Doppelklicks unter Windows: Drücken, Loslassen, Doppelklick,
    Loslassen (QTest.mouseDClick schickt nur das Doppelklick-Ereignis)."""
    viewport = view.viewport()
    QTest.mouseClick(viewport, button, mods, vp(view, *first))
    QTest.mouseDClick(viewport, button, mods, vp(view, *second))
    QTest.mouseRelease(viewport, button, mods, vp(view, *second))


def known(app, x, y) -> bool:
    return not app.scene.fog.is_covered(x, y)


def test_double_dab_paints_both_as_two_steps(brush):
    view = brush.dm_window.view
    double_click(view, (100, 150), (300, 150))
    assert known(brush, 100, 150) and known(brush, 300, 150)  # zweiter Tupfer gemalt
    assert brush.scene.undo_fog()
    assert known(brush, 100, 150) and not known(brush, 300, 150)  # eigener Schritt
    assert brush.scene.undo_fog()
    assert not known(brush, 100, 150)


def test_double_dab_same_place_is_one_step(brush):
    """Der zweite Tupfer an derselben Stelle ändert keinen Punkt und legt keinen Schritt an
    (25b): ein Strg+Z genügt."""
    view = brush.dm_window.view
    double_click(view, (200, 150), (200, 150))
    assert known(brush, 200, 150)
    assert brush.scene.undo_fog() and not known(brush, 200, 150)
    assert not brush.scene.undo_fog()


def test_double_dab_partly_overlapping(brush):
    """Überlappende Tupfer: der zweite Schritt enthält nur seine neuen Punkte."""
    view = brush.dm_window.view
    double_click(view, (200, 150), (215, 150))
    assert known(brush, 200, 150) and known(brush, 225, 150)
    assert brush.scene.undo_fog()
    assert known(brush, 200, 150) and not known(brush, 225, 150)


def test_double_dab_with_shift_covers(brush):
    brush.scene.reveal_all()
    view = brush.dm_window.view
    double_click(view, (100, 150), (300, 150), mods=SHIFT)
    assert not known(brush, 100, 150) and not known(brush, 300, 150)


def test_right_double_click_paints_nothing(brush):
    view = brush.dm_window.view
    double_click(view, (100, 150), (300, 150), button=RIGHT)
    assert brush.scene.fog.all_covered


def test_double_click_picks_both_corners(app, monkeypatch):
    """Nebenbefund 27a: Beim Kalibrieren ging die zweite Ecke eines Doppelklicks verloren."""
    win = app.dm_window
    monkeypatch.setattr(win, "ask_cells_x", lambda: 2)
    win.action_grid.trigger()
    assert win.view.picking
    double_click(win.view, (100, 50), (300, 250))
    assert not win.view.picking
    grid = app.scene.grid
    assert grid is not None
    assert grid.cell_size == pytest.approx(100, abs=2)
