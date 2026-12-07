"""Tests für Plan 46a (B-15 der Analyse 2): Wird der Beamer abgezogen, während das
Spielerfenster im Vollbild ist, wird es ein normales Fenster. Beim Anstecken werden nur die
Knöpfe neu geprüft, kein automatisches Vollbild."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

import dnd_tool.app as app_module  # noqa: E402
from dnd_tool.app import PLAYER_SCREEN_LOST, App  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def tool(qapp, tmp_path: Path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    assert image.save(str(path))
    a = App(path, base_dir=tmp_path)
    yield a
    a.player_window.close()
    a.dm_window.hide()


class Spy:
    def __init__(self) -> None:
        self.calls = 0

    def __call__(self, *args, **kwargs) -> None:
        self.calls += 1


def fake_fullscreen(monkeypatch, a: App, value: bool = True) -> Spy:
    """Offscreen kennt nur einen Bildschirm: Vollbild wird vorgetäuscht."""
    monkeypatch.setattr(a.player_window, "isFullScreen", lambda: value)
    spy = Spy()
    monkeypatch.setattr(a.player_window, "leave_fullscreen", spy)
    return spy


def test_b15_removed_signal_leaves_fullscreen(qapp, tool, monkeypatch):
    """Über das echte Signal der QApplication: Vollbild verlassen, Meldung in der Statuszeile."""
    spy = fake_fullscreen(monkeypatch, tool)
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: None)
    qapp.screenRemoved.emit(qapp.primaryScreen())
    assert spy.calls == 1
    assert tool.dm_window.statusBar().currentMessage() == PLAYER_SCREEN_LOST


def test_b15_own_screen_removed_leaves_fullscreen(qapp, tool, monkeypatch):
    """Zweiter Bildschirm bleibt, aber der des Spielerfensters verschwindet."""
    spy = fake_fullscreen(monkeypatch, tool)
    other = object()
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: other)
    tool.on_screen_removed(tool.player_window.screen())
    assert spy.calls == 1


def test_b15_no_second_screen_left_leaves_fullscreen(qapp, tool, monkeypatch):
    """Fremder Bildschirm verschwindet, danach bleibt kein zweiter: Vollbild verlassen.
    Deckt den Fall ab, dass Qt das Fenster schon vor dem Signal umgesetzt hat."""
    spy = fake_fullscreen(monkeypatch, tool)
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: None)
    tool.on_screen_removed(object())
    assert spy.calls == 1


def test_b15_other_screen_removed_keeps_fullscreen(qapp, tool, monkeypatch):
    """Ein dritter Bildschirm verschwindet, der Beamer bleibt: Vollbild bleibt."""
    spy = fake_fullscreen(monkeypatch, tool)
    beamer = object()
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: beamer)
    tool.on_screen_removed(object())
    assert spy.calls == 0
    assert tool.dm_window.statusBar().currentMessage() != PLAYER_SCREEN_LOST


def test_b15_removed_without_fullscreen_no_message(qapp, tool, monkeypatch):
    spy = fake_fullscreen(monkeypatch, tool, value=False)
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: None)
    qapp.screenRemoved.emit(qapp.primaryScreen())
    assert spy.calls == 0
    assert tool.dm_window.statusBar().currentMessage() != PLAYER_SCREEN_LOST


def test_b15_removed_disables_fullscreen_button(qapp, tool, monkeypatch):
    action = tool.dm_window.action_player_fullscreen
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: object())
    tool.dm_window.refresh_actions()
    assert action.isEnabled()
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: None)
    qapp.screenRemoved.emit(qapp.primaryScreen())
    assert not action.isEnabled()


def test_b15_added_enables_button_without_fullscreen(qapp, tool, monkeypatch):
    action = tool.dm_window.action_player_fullscreen
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: None)
    tool.dm_window.refresh_actions()
    assert not action.isEnabled()
    entered = Spy()
    monkeypatch.setattr(tool.player_window, "enter_fullscreen", entered)
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: object())
    qapp.screenAdded.emit(qapp.primaryScreen())
    assert action.isEnabled()
    assert entered.calls == 0


def test_b15_real_leave_fullscreen_shows_normal_window(qapp, tool, monkeypatch):
    """Ohne Spion: Das Fenster ist danach sichtbar und nicht im Vollbild."""
    window = tool.player_window
    window.enter_fullscreen(qapp.primaryScreen())
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: None)
    qapp.screenRemoved.emit(qapp.primaryScreen())
    assert window.isVisible()
    assert not window.isFullScreen()


def test_b15_closed_app_ignores_signal(qapp, tmp_path, monkeypatch):
    """Eine geschlossene und gelöschte App darf am Signal nicht abstürzen."""
    image = QImage(40, 30, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "k.png"
    assert image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.player_window.close()
    a.dm_window.close()
    a.player_window.deleteLater()
    a.dm_window.deleteLater()
    del a
    QApplication.processEvents()
    monkeypatch.setattr(app_module, "choose_player_screen", lambda _app: None)
    qapp.screenRemoved.emit(qapp.primaryScreen())
    qapp.screenAdded.emit(qapp.primaryScreen())
