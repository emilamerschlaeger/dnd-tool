"""Tests zu Plan 52c: Nacharbeit zur Prüfung zu 52a (M1, M3, N1, N3, N5).

Gedrückte Maustasten kennt Qt nur aus Ereignissen über das Fenster (QTest auf windowHandle).
Gepostete Ereignisse an das Viewport setzen QApplication.mouseButtons() nicht (Probe zu 52c).
QTest liefert direkt aus Python, eine Ausnahme beim Ziehen kommt also beim Aufrufer an und
wird hier wie im Betrieb an den Fehlerfang gegeben.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import Qt, QTimer  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core import scene as scene_module  # noqa: E402
from dnd_tool.ui_dm import error_report as ER  # noqa: E402
from test_backup import make_project  # noqa: E402

LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier
WAIT_MS = 3 * ER.NOTICE_RETRY_MS


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def app(qapp, tmp_path):
    project = make_project(tmp_path)
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    map_path = project / "assets" / "Chapter 1" / "start.png"
    image.save(str(map_path))
    a = App(map_path, base_dir=project)
    a.dm_window.resize(500, 400)
    a.dm_window.show()
    hook_before = sys.excepthook
    yield a
    a.uninstall_error_report()
    assert sys.excepthook is hook_before
    assert scene_module.error_sink is None
    a.autosave_timer.stop()
    a.player_window.close()
    a.dm_window.hide()


@pytest.fixture
def reporter(app):
    r = app.install_error_report()
    r.notices = []
    r.show_notice = r.notices.append
    return r


def spin(rounds=5):
    for _ in range(rounds):
        QApplication.processEvents()


def log_path(app):
    return app.base_dir / "protokoll" / "fehler.log"


def flood_error():
    raise ValueError("Flut <b>")


def caught(function):
    try:
        function()
    except BaseException as error:  # noqa: BLE001
        return error
    raise AssertionError("kein Fehler")


# --- M1: Hinweis erst ohne gedrückte Maustaste ---


def test_notice_waits_while_button_held(app, reporter):
    held = [True]
    reporter.buttons_down = lambda: held[0]
    QTimer.singleShot(0, lambda: 1 / 0)
    spin()
    QTest.qWait(WAIT_MS)
    assert reporter.count == 1
    assert reporter.notices == []  # Taste gedrückt: noch kein Hinweis
    held[0] = False
    QTest.qWait(WAIT_MS)
    assert len(reporter.notices) == 1
    QTest.qWait(WAIT_MS)
    assert len(reporter.notices) == 1  # genau einmal


def test_broken_button_query_still_shows_notice(app, reporter):
    def broken():
        raise RuntimeError("Abfrage kaputt")

    reporter.buttons_down = broken
    QTimer.singleShot(0, lambda: 1 / 0)
    spin()
    assert len(reporter.notices) == 1


def test_drag_error_notice_after_release(app, reporter):
    """Echtes Ziehen eines Tokens: ein Listener scheitert beim ersten Zug. Das Loslassen kommt
    an, die Bewegung endet, der Hinweis erscheint erst danach."""
    win = app.dm_window
    token = app.scene.create_token(60, 60, "#d03030")
    spin()
    failed = []

    def broken_listener():
        if app.scene.moving is not None and not failed:
            failed.append(True)
            raise RuntimeError("Zug kaputt")

    app.scene.subscribe(broken_listener)
    view = win.view
    handle = win.windowHandle()

    def at(x, y):
        local = view.mapFromScene(x, y)
        return view.viewport().mapTo(win, local)

    QTest.mousePress(handle, LEFT, NO, at(token.x, token.y))
    assert QApplication.mouseButtons() == LEFT
    for step in range(1, 6):
        try:
            QTest.mouseMove(handle, at(token.x + 30 * step, token.y + 20 * step))
        except RuntimeError as error:  # im Betrieb über sys.excepthook
            reporter.report(error)
    assert failed and reporter.count == 1
    QTest.qWait(WAIT_MS)
    assert reporter.notices == []  # noch gedrückt
    QTest.mouseRelease(handle, LEFT, NO, at(token.x + 150, token.y + 100))
    spin()
    assert QApplication.mouseButtons() == Qt.MouseButton.NoButton
    assert app.scene.moving is None  # Loslassen kam an
    moved = app.scene.tokens[token.id]
    assert (moved.x, moved.y) != (60, 60)
    QTest.qWait(WAIT_MS)
    assert len(reporter.notices) == 1
    assert "Zug kaputt" in reporter.notices[0]


def test_real_notice_without_activation_and_plain_text(app):
    r = app.install_error_report()
    QTimer.singleShot(0, flood_error)
    spin()
    boxes = [
        w for w in QApplication.topLevelWidgets() if isinstance(w, QMessageBox) and w.isVisible()
    ]
    assert len(boxes) == 1
    box = boxes[0]
    assert box.testAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    assert box.textFormat() == Qt.TextFormat.PlainText
    assert "Flut <b>" in box.text()
    box.close()
    spin()
    assert not r._open_notices


# --- M3: volle Ausgabe nur beim ersten Auftreten ---


def test_repeats_give_short_lines(app, reporter, capsys):
    for _ in range(50):
        reporter.report(caught(flood_error))
    text = log_path(app).read_text(encoding="utf-8")
    assert text.count("Traceback") == 1
    assert text.count("Wiederholung") == 49
    assert "Wiederholung 50: ValueError: Flut <b> (test_unit52c.py:" in text
    err = capsys.readouterr().err
    assert err.count("Traceback") == 1
    assert err.count("Wiederholung") == 49
    assert reporter.count == 50
    reporter.report(caught(lambda: [][1]))  # andere Fehlerart: wieder voll
    text = log_path(app).read_text(encoding="utf-8")
    assert text.count("Traceback") == 2
    assert "IndexError" in text
    spin()
    assert len(reporter.notices) == 2


def test_short_line_strips_prefix_and_newlines():
    error = RuntimeError(
        "Error calling Python override of QGraphicsView::viewportEvent(): "
        "Error calling Python override of QGraphicsView::mouseMoveEvent(): zwei\nZeilen"
    )
    line = ER.short_line(RuntimeError, error, ("RuntimeError", str(Path("a/b.py")), 7), 3)
    assert line.endswith("Wiederholung 3: RuntimeError: zwei Zeilen (b.py:7)\n")
    assert line.count("\n") == 1


# --- N1: Schritte einzeln geschützt ---


def test_set_count_failure_keeps_notice_and_log(app, reporter):
    def broken_count(count):
        raise RuntimeError("Zähler kaputt")

    reporter.set_count = broken_count
    QTimer.singleShot(0, lambda: 1 / 0)
    spin()
    assert reporter.count == 1
    assert len(reporter.notices) == 1
    assert "ZeroDivisionError" in log_path(app).read_text(encoding="utf-8")


# --- N3: gesperrter Umlauf ---


def test_blocked_rotation_still_appends(app, reporter, monkeypatch, capsys):
    monkeypatch.setattr(ER, "MAX_LOG_BYTES", 100)
    folder = app.base_dir / "protokoll"
    folder.mkdir()
    log_path(app).write_text("alt\n" * 100, encoding="utf-8")

    def locked(self, target):
        raise PermissionError("fehler.log.1 ist offen")

    monkeypatch.setattr(Path, "replace", locked)
    for _ in range(2):
        QTimer.singleShot(0, lambda: 1 / 0)
        spin()
    text = log_path(app).read_text(encoding="utf-8")
    assert text.startswith("alt")
    assert "ZeroDivisionError" in text and "Wiederholung 2" in text
    assert not (folder / "fehler.log.1").exists()
    assert capsys.readouterr().err.count("Fehlerprotokoll nicht schreibbar") == 1


# --- N5: doppelter Einbau ---


def test_double_install_app_returns_same_reporter(app):
    before = sys.excepthook
    first = app.install_error_report()
    second = app.install_error_report()
    assert first is second
    app.uninstall_error_report()
    assert sys.excepthook is before
    assert scene_module.error_sink is None


def test_double_install_reporter_restores_original(app):
    before = sys.excepthook
    r = ER.ErrorReporter(app.dm_window, app.base_dir / "protokoll", lambda n: None)
    r.install()
    r.install()
    assert sys.excepthook == r.hook
    r.uninstall()
    assert sys.excepthook is before
