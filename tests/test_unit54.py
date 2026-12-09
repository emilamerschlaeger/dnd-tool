"""Tests zu Plan 54: Strg-Klick auf ein anderes Token während des Gleitens (45 N1).

Qt ändert die Auswahl bei Strg-Druck erst beim Loslassen. Entscheidend für B-14 ist deshalb
das gegriffene Token, nicht die Auswahl beim Druck. Alles über echte Mausereignisse (QTest).
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QMouseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from tests.test_unit45a import GLIDE_MS  # noqa: E402
from tests.test_unit45a import app as app  # noqa: E402, F401  (Fixture)
from tests.test_unit45a import qapp as qapp  # noqa: E402, F401  (Fixture)

LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier
CTRL = Qt.KeyboardModifier.ControlModifier


def press_move_release(view, start, end, modifiers, steps=4):
    vp = view.viewport()
    a = view.mapFromScene(*start)
    b = view.mapFromScene(*end)
    QTest.mousePress(vp, LEFT, modifiers, a)
    if start != end:
        for i in range(1, steps + 1):
            p = QPointF(a.x() + (b.x() - a.x()) * i / steps, a.y() + (b.y() - a.y()) * i / steps)
            QApplication.sendEvent(
                vp,
                QMouseEvent(
                    QEvent.Type.MouseMove,
                    p,
                    vp.mapToGlobal(p),
                    Qt.MouseButton.NoButton,
                    LEFT,
                    modifiers,
                ),
            )
    QTest.mouseRelease(vp, LEFT, modifiers, b)


def pos(scene, token):
    t = scene.tokens[token.id]
    return (t.x, t.y)


def glide_two(app):
    """A und B markiert, Pfeiltaste nach unten, kurz nach dem Start des Gleitens."""
    scene = app.scene
    a = scene.create_token(75, 75, "#ff0000")
    b = scene.create_token(125, 75, "#00ff00")
    c = scene.create_token(275, 225, "#0000ff")
    for token in (a, b):
        app.dm_renderer.items[token.id].setSelected(True)
    app.dm_window.step_selected(0, 1)  # Ziel (75, 125) und (125, 125)
    assert app.dm_renderer.gliding
    # Warten, bis das Gleiten sichtbar läuft, aber unter der Hälfte ist: Einrasten an Ort und
    # Stelle gäbe dort das Startfeld. Feste Wartezeit schwankt unter Last
    for _ in range(GLIDE_MS):
        if scene.tokens[a.id].y > 75:
            break
        QTest.qWait(2)
    assert 75 < scene.tokens[a.id].y < 100
    return a, b, c


def test_ctrl_click_other_token_finishes_glide(app):
    a, b, c = glide_two(app)
    scene = app.scene
    press_move_release(app.dm_window.view, (275, 225), (275, 225), CTRL)
    assert pos(scene, a) == (75.0, 125.0)
    assert pos(scene, b) == (125.0, 125.0)
    QTest.qWait(GLIDE_MS + 200)
    QApplication.processEvents()
    assert pos(scene, a) == (75.0, 125.0)
    assert pos(scene, b) == (125.0, 125.0)
    assert pos(scene, c) == (275.0, 225.0)
    assert scene.moving is None


def test_ctrl_drag_other_token_moves_from_target(app):
    """Strg-Ziehen nimmt die Auswahl mit (Qt). Sie startet im Zielfeld, nicht mitten im Weg."""
    a, b, c = glide_two(app)
    scene = app.scene
    press_move_release(app.dm_window.view, (275, 225), (325, 225), CTRL)
    QTest.qWait(GLIDE_MS + 200)
    QApplication.processEvents()
    assert pos(scene, a) == (125.0, 125.0)
    assert pos(scene, b) == (175.0, 125.0)
    assert scene.moving is None


def test_grab_selected_non_gliding_token_finishes_glide(app):
    """D ist markiert, gleitet aber nicht: Greifen ohne Strg behält die Auswahl (Qt), das
    Gleiten von A und B endet trotzdem im Zielfeld (B-14: anderes Token gegriffen)."""
    a, b, c = glide_two(app)
    scene = app.scene
    d = scene.create_token(275, 75, "#ffff00")
    app.dm_renderer.items[d.id].setSelected(True)
    press_move_release(app.dm_window.view, (275, 75), (275, 75), NO)
    assert pos(scene, a) == (75.0, 125.0)
    assert pos(scene, b) == (125.0, 125.0)
    QTest.qWait(GLIDE_MS + 200)
    QApplication.processEvents()
    assert pos(scene, a) == (75.0, 125.0)
    assert pos(scene, d) == (275.0, 75.0)
    assert scene.moving is None


@pytest.mark.parametrize("modifiers", [NO, CTRL])
def test_grab_gliding_token_stops_glide(app, modifiers):
    a, b, c = glide_two(app)
    scene = app.scene
    view = app.dm_window.view
    x, y = pos(scene, a)
    QTest.mousePress(view.viewport(), LEFT, modifiers, view.mapFromScene(x, y))
    QApplication.processEvents()
    assert not app.dm_renderer.gliding
    assert scene.tokens[a.id].y == pytest.approx(y, abs=1)
    QTest.mouseRelease(view.viewport(), LEFT, modifiers, view.mapFromScene(x, y))
    QTest.qWait(GLIDE_MS + 200)
    QApplication.processEvents()
    assert scene.moving is None
