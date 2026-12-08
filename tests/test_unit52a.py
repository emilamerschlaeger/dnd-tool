"""Tests zu Plan 52a (B4, E-157, E-166): zentraler Fehlerfang im DM-Fenster.

Klicks kommen wie im Betrieb über die Ereignisschleife (postEvent). QTest liefert Ereignisse
direkt aus Python, dort käme die Ausnahme beim Aufrufer an statt im Hook (Probe zu Plan 52).
"""

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt, QTimer  # noqa: E402
from PySide6.QtGui import QColor, QImage, QMouseEvent  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core import scene as scene_module  # noqa: E402
from dnd_tool.ui_dm import error_report as ER  # noqa: E402
from test_backup import make_project  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def app(qapp, tmp_path):
    project = make_project(tmp_path)
    image = QImage(200, 100, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    map_path = project / "assets" / "Chapter 1" / "start.png"
    image.save(str(map_path))
    a = App(map_path, base_dir=project)
    a.dm_window.resize(400, 300)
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


def post_click(app, x=20, y=20):
    """Linksklick über die Ereignisschleife auf die Ansicht des DM-Fensters."""
    viewport = app.dm_window.view.viewport()
    for kind in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease):
        event = QMouseEvent(
            kind,
            QPointF(x, y),
            QPointF(x, y),
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton
            if kind == QEvent.Type.MouseButtonPress
            else Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
        )
        QApplication.postEvent(viewport, event)
    spin()


def error_label(app):
    return app.dm_window._error_count


def log_text(app):
    return (app.base_dir / "protokoll" / "fehler.log").read_text(encoding="utf-8")


# --- Erfasste Fehler ---


def test_click_error_gives_notice_count_and_log(app, reporter):
    def broken_pick(x, y):
        raise RuntimeError("Klick kaputt")

    app.dm_window.view._on_pick = broken_pick
    post_click(app)
    assert reporter.count == 1
    assert len(reporter.notices) == 1
    assert "RuntimeError: Klick kaputt" in reporter.notices[0]
    assert "Speichern wird empfohlen" in reporter.notices[0]
    assert error_label(app).text() == "Fehler: 1"
    assert error_label(app).isVisibleTo(app.dm_window)
    assert "broken_pick" in log_text(app) and "Klick kaputt" in log_text(app)


def test_tool_stays_usable_after_click_error(app, reporter):
    calls = []

    def broken_pick(x, y):
        raise RuntimeError("einmal")

    app.dm_window.view._on_pick = broken_pick
    post_click(app)
    app.dm_window.view._on_pick = lambda x, y: calls.append((x, y))
    post_click(app, 30, 30)
    assert len(calls) == 1  # der nächste Klick wirkt
    assert reporter.count == 1


def test_timer_error_hundred_times_one_notice(app, reporter, monkeypatch):
    """Takt: der Autosave-Takt scheitert bei jedem Lauf. Ein Hinweis, Zähler läuft."""

    def broken_glide():
        raise ValueError("Takt kaputt")

    monkeypatch.setattr(app.dm_renderer, "finish_glide", broken_glide)
    app.autosave_timer.setInterval(0)
    app.autosave_timer.start()
    for _ in range(400):
        QApplication.processEvents()
        if reporter.count >= 100:
            break
    app.autosave_timer.stop()
    spin()
    assert reporter.count >= 100
    assert len(reporter.notices) == 1
    assert "ValueError: Takt kaputt" in reporter.notices[0]
    assert error_label(app).text() == f"Fehler: {reporter.count}"


def test_listener_errors_first_and_second(app, reporter):
    """Listener: der erste Fehler geht über den Hook, der zweite über error_sink. Zwei
    Fehlerarten, zwei Hinweise."""

    def first():
        raise KeyError("erster Listener")

    def second():
        raise LookupError("zweiter Listener")

    app.scene.subscribe(first)
    app.scene.subscribe(second)
    QTimer.singleShot(0, lambda: app.scene.create_token(50, 50, "#d03030"))
    spin()
    assert reporter.count == 2
    assert len(reporter.notices) == 2
    joined = "".join(reporter.notices)
    assert "erster Listener" in joined and "zweiter Listener" in joined


def test_error_sink_without_reporter_prints(capsys):
    """Ohne App bleibt core bei der Konsole (core kennt kein Qt)."""
    assert scene_module.error_sink is None
    scene_module._print_error(RuntimeError("nur Konsole"))
    assert "nur Konsole" in capsys.readouterr().err


def test_error_sink_failure_falls_back_to_console(capsys, monkeypatch):
    def broken_sink(error):
        raise OSError("Sink kaputt")

    monkeypatch.setattr(scene_module, "error_sink", broken_sink)
    scene_module._print_error(RuntimeError("trotzdem sichtbar"))
    assert "trotzdem sichtbar" in capsys.readouterr().err


# --- Robustheit ---


def test_notice_error_no_loop(app, reporter):
    """Scheitert der Hinweis selbst, gibt es keine Schleife und keinen weiteren Zähler."""
    shown = []

    def broken_notice(text):
        shown.append(text)
        raise RuntimeError("Hinweis kaputt")

    reporter.show_notice = broken_notice
    QTimer.singleShot(0, lambda: 1 / 0)
    spin(10)
    assert len(shown) == 1
    assert reporter.count == 1
    QTimer.singleShot(0, lambda: [][1])  # danach geht es weiter
    spin()
    assert reporter.count == 2 and len(shown) == 2


def test_unwritable_log_still_counts(app, reporter, capsys):
    blocker = app.base_dir / "kein_ordner"
    blocker.write_text("x", encoding="utf-8")
    reporter.log_dir = blocker  # eine Datei statt eines Ordners
    for _ in range(3):
        QTimer.singleShot(0, lambda: 1 / 0)
        spin()
    assert reporter.count == 3
    assert len(reporter.notices) == 1
    assert capsys.readouterr().err.count("Fehlerprotokoll nicht schreibbar") == 1


def test_log_rotates_above_limit(app, reporter, monkeypatch):
    monkeypatch.setattr(ER, "MAX_LOG_BYTES", 100)
    folder = app.base_dir / "protokoll"
    folder.mkdir()
    (folder / "fehler.log").write_text("alt\n" * 100, encoding="utf-8")
    QTimer.singleShot(0, lambda: 1 / 0)
    spin()
    assert (folder / "fehler.log.1").read_text(encoding="utf-8").startswith("alt")
    assert "ZeroDivisionError" in (folder / "fehler.log").read_text(encoding="utf-8")


def test_keyboard_interrupt_not_counted(app, reporter, monkeypatch):
    seen = []
    monkeypatch.setattr(sys, "__excepthook__", lambda *args: seen.append(args[0]))
    reporter.hook(KeyboardInterrupt, KeyboardInterrupt(), None)
    assert seen == [KeyboardInterrupt]
    assert reporter.count == 0


def test_real_notice_not_modal_in_dm_window(app):
    r = app.install_error_report()
    QTimer.singleShot(0, lambda: 1 / 0)
    spin()
    boxes = [
        w for w in QApplication.topLevelWidgets() if isinstance(w, QMessageBox) and w.isVisible()
    ]
    assert len(boxes) == 1
    box = boxes[0]
    assert not box.isModal()
    assert box.parent() is app.dm_window
    assert box.windowTitle() == "Fehler im Tool"
    box.close()
    spin()
    assert not r._open_notices


# --- Spielerfenster ---


def test_player_window_untouched(app, reporter):
    app.player_window.resize(320, 200)
    app.player_window.show()
    spin()
    before = app.player_window.grab().toImage()
    children_before = len(app.player_window.findChildren(QMessageBox))
    app.dm_window.view._on_pick = lambda x, y: 1 / 0
    post_click(app)
    QTimer.singleShot(0, lambda: [][1])
    spin()
    assert reporter.count == 2
    assert app.player_window.grab().toImage() == before
    assert len(app.player_window.findChildren(QMessageBox)) == children_before == 0


def test_main_installs_and_removes(monkeypatch, app):
    """main baut den Fehlerfang ein und nach exec wieder aus."""
    import dnd_tool.app as app_module

    states = []

    class FakeQt:
        def exec(self):
            states.append((sys.excepthook, scene_module.error_sink, app.error_reporter))
            return 0

    monkeypatch.setattr(
        app_module, "QApplication", type("Q", (), {"instance": staticmethod(FakeQt)})
    )
    monkeypatch.setattr(app_module, "start_app", lambda *a, **k: app)
    monkeypatch.setattr(app, "show", lambda qt: None)
    monkeypatch.setattr(app, "offer_start_choices", lambda: None)
    before = sys.excepthook
    assert app_module.main([]) == 0
    hook, sink, reporter = states[0]
    assert hook == reporter.hook
    assert sink == reporter.report
    assert sys.excepthook is before
    assert scene_module.error_sink is None
    assert app.error_reporter is None
