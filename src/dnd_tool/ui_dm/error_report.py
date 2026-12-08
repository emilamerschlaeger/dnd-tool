"""Zentraler Fehlerfang (B4, E-157, E-166).

Nicht abgefangene Ausnahmen aus Klicks, Tasten, Takten und Listenern landen über
``sys.excepthook`` hier. PySide6 reicht Ausnahmen aus Slots und überschriebenen Qt-Methoden
dorthin weiter, wenn das Ereignis über die Ereignisschleife kommt (Probe zu Plan 52).

Je Fehler: volle Ausgabe auf die Konsole und in ``protokoll/fehler.log``, Zähler im festen
Feld der Statuszeile des DM-Fensters. Beim ersten Auftreten einer Fehlerart zusätzlich ein
Hinweis, nicht modal und erst nach der laufenden Aktion. Das Spielerfenster erfährt nichts.
Der Fehlerfang ändert keine Szene.
"""

from __future__ import annotations

import re
import sys
import traceback
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from types import TracebackType

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMessageBox, QWidget

LOG_DIR_NAME = "protokoll"
LOG_NAME = "fehler.log"
MAX_LOG_BYTES = 1_000_000  # darüber wird fehler.log zu fehler.log.1 (eine alte Datei)

_PYSIDE_PREFIX = re.compile(r"^Error calling Python override of [\w:]+\(\): ")

ExceptHook = Callable[[type[BaseException], BaseException, TracebackType | None], object]


def fault_key(kind: type[BaseException], tb: TracebackType | None) -> tuple[str, str, int]:
    """Fehlerart: Typ und Ort der innersten Zeile. Gleiche Art heißt kein neuer Hinweis."""
    frames = traceback.extract_tb(tb) if tb is not None else []
    if not frames:
        return (kind.__name__, "", 0)
    last = frames[-1]
    return (kind.__name__, last.filename, last.lineno or 0)


def notice_text(kind: type[BaseException], value: BaseException) -> str:
    # PySide6 setzt bei überschriebenen Qt-Methoden "Error calling Python override of
    # QGraphicsView::mousePressEvent(): " davor. Im Hinweis nur der eigentliche Text
    detail = _PYSIDE_PREFIX.sub("", str(value)).strip()
    first = f"{kind.__name__}: {detail}" if detail else kind.__name__
    return (
        f"Im Tool ist ein Fehler aufgetreten ({first}).\n\n"
        "Das Tool läuft weiter. Speichern wird empfohlen.\n"
        f"Details stehen in {LOG_DIR_NAME}/{LOG_NAME}. Weitere Fehler dieser Art zählt die "
        "Statuszeile ohne neuen Hinweis."
    )


class ErrorReporter:
    """Fängt Fehler, zählt sie und zeigt sie nur im DM-Fenster."""

    def __init__(
        self,
        parent: QWidget,
        log_dir: Path,
        set_count: Callable[[int], None],
    ) -> None:
        self.parent = parent
        self.log_dir = log_dir
        self.set_count = set_count
        self.count = 0
        self.seen: set[tuple[str, str, int]] = set()
        self._busy = False
        self._log_failed = False
        self._previous: ExceptHook | None = None
        self._open_notices: list[QMessageBox] = []
        # Austauschbar für Tests (wie die ask_*-Abfragen des DM-Fensters)
        self.show_notice: Callable[[str], None] = self._show_notice

    # --- Ein- und Ausbau ---

    def install(self) -> None:
        self._previous = sys.excepthook
        sys.excepthook = self.hook

    def uninstall(self) -> None:
        if sys.excepthook == self.hook:
            sys.excepthook = self._previous or sys.__excepthook__
        self._previous = None

    # --- Fehlerweg ---

    def report(self, error: BaseException) -> None:
        """Für Fehler, die schon gefangen sind (Listener hinter einem ersten Fehler)."""
        self.hook(type(error), error, error.__traceback__)

    def hook(
        self, kind: type[BaseException], value: BaseException, tb: TracebackType | None
    ) -> None:
        if issubclass(kind, KeyboardInterrupt) or self._busy:
            # Strg+C wie gewohnt. Ein Fehler im Fehlerfang selbst nur auf die Konsole
            sys.__excepthook__(kind, value, tb)
            return
        self._busy = True
        try:
            sys.__excepthook__(kind, value, tb)  # Konsole wie bisher
            self._write_log(kind, value, tb)
            self.count += 1
            self.set_count(self.count)
            key = fault_key(kind, tb)
            if key not in self.seen:
                self.seen.add(key)
                text = notice_text(kind, value)
                # Erst nach der laufenden Maus- oder Tastaktion zeigen
                QTimer.singleShot(0, lambda: self._notice_safely(text))
        except BaseException:  # noqa: BLE001 - der Fehlerfang darf nie selbst abbrechen
            traceback.print_exc()
        finally:
            self._busy = False

    def _notice_safely(self, text: str) -> None:
        if self._busy:
            return
        self._busy = True
        try:
            self.show_notice(text)
        except BaseException:  # noqa: BLE001
            traceback.print_exc()
        finally:
            self._busy = False

    def _show_notice(self, text: str) -> None:
        """Nicht modal: keine zweite Ereignisschleife, Takte und Eingaben laufen weiter."""
        box = QMessageBox(self.parent)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Fehler im Tool")
        box.setText(text)
        box.setModal(False)
        box.finished.connect(lambda _result, b=box: self._forget_notice(b))
        self._open_notices.append(box)
        box.show()

    def _forget_notice(self, box: QMessageBox) -> None:
        if box in self._open_notices:
            self._open_notices.remove(box)
        box.deleteLater()

    def _write_log(
        self, kind: type[BaseException], value: BaseException, tb: TracebackType | None
    ) -> None:
        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            path = self.log_dir / LOG_NAME
            if path.exists() and path.stat().st_size > MAX_LOG_BYTES:
                path.replace(path.with_name(LOG_NAME + ".1"))
            text = "".join(traceback.format_exception(kind, value, tb))
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(f"--- {datetime.now():%Y-%m-%d %H:%M:%S}\n{text}")
        except OSError as error:
            if not self._log_failed:  # einmal melden, nicht bei jedem Fehler
                self._log_failed = True
                print(f"Fehlerprotokoll nicht schreibbar: {error}", file=sys.stderr)
