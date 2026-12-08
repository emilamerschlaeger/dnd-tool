"""Praxischeck zu Plan 52c (M1 der Prüfung zu 52a): Fehler beim Ziehen.

Startet das Tool wie gewohnt. Einziger Unterschied: In der Ansicht des DM-Fensters scheitert
bei jedem Ziehen mit gedrückter linker Taste der erste Zug, nachdem er ausgeführt ist. Das
gilt für Token, Pinsel und Rahmen. Der Produktcode bleibt unverändert, pytest sammelt diese
Datei nicht ein (kein test_-Name).

Start in der PowerShell im Projektordner:
    .venv\\Scripts\\python tests\\manuell\\fehler_beim_ziehen.py
"""

import sys

from PySide6.QtCore import Qt

from dnd_tool import app as app_module
from dnd_tool.ui_dm.window import DmView

_original_press = DmView.mousePressEvent
_original_move = DmView.mouseMoveEvent


def _press(self, event):
    self._test_failed_this_drag = False
    _original_press(self, event)


def _move(self, event):
    _original_move(self, event)
    if event.buttons() & Qt.MouseButton.LeftButton and not getattr(
        self, "_test_failed_this_drag", True
    ):
        self._test_failed_this_drag = True
        raise RuntimeError("Testschalter: absichtlicher Fehler beim Ziehen")


DmView.mousePressEvent = _press
DmView.mouseMoveEvent = _move

if __name__ == "__main__":
    sys.exit(app_module.main())
