"""Rückfragen und Meldungen im DM-Fenster als reiner Text.

Namen von Vorlagen, Szenen und Dateien kommen vom DM. Mit HTML-Zeichen würde Qt sie als
Rich Text zeigen (B-30 der Analyse 2b). Deshalb immer ``PlainText``, kein Maskieren:
maskierter Text ohne Tags erschiene sonst wörtlich mit "&lt;"."""

from __future__ import annotations

from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox, QWidget

Button = QMessageBox.StandardButton
YES_NO = Button.Yes | Button.No


def message_box(
    parent: QWidget | None,
    icon: QMessageBox.Icon,
    title: str,
    text: str,
    buttons: QMessageBox.StandardButton = Button.Ok,
    default: QMessageBox.StandardButton = Button.NoButton,
) -> QMessageBox:
    box = QMessageBox(icon, title, text, buttons, parent)
    box.setTextFormat(Qt.TextFormat.PlainText)
    if default != Button.NoButton:
        box.setDefaultButton(default)
    return box


def text_tooltip(text: str) -> str:
    """Tooltip, der beliebigen Text wörtlich zeigt. Tooltips haben kein PlainText: Qt rät
    das Format. Maskiert und in <p> gefasst ist es immer Rich Text, "&" und "<" erscheinen
    dann richtig (N6 der Prüfung zu 45, Plan 53c). Nur maskiert erschiene "&" ohne "<" als
    "&amp;"."""
    return f"<p>{escape(text)}</p>"


def ask_yes_no(parent: QWidget | None, title: str, text: str, default_yes: bool = False) -> bool:
    """Ja/Nein-Frage. Esc und Schließkreuz heißen Nein: Qt nimmt den Nein-Knopf als
    Esc-Knopf, wie bei QMessageBox.question."""
    default = Button.Yes if default_yes else Button.No
    box = message_box(parent, QMessageBox.Icon.Question, title, text, YES_NO, default)
    return box.exec() == Button.Yes


def show_message(parent: QWidget | None, title: str, text: str, warning: bool = True) -> None:
    icon = QMessageBox.Icon.Warning if warning else QMessageBox.Icon.Information
    message_box(parent, icon, title, text).exec()
