"""Zentraler Fehlerfang (B4, E-157, E-166).

Nicht abgefangene Ausnahmen aus Klicks, Tasten, Takten und Listenern landen über
``sys.excepthook`` hier. PySide6 reicht Ausnahmen aus Slots und überschriebenen Qt-Methoden
dorthin weiter, wenn das Ereignis über die Ereignisschleife kommt (Probe zu Plan 52).

Je Fehler: Zähler im festen Feld der Statuszeile des DM-Fensters. Beim ersten Auftreten einer
Fehlerart volle Ausgabe auf die Konsole und in ``protokoll/fehler.log`` und ein Hinweis, nicht
modal, ohne Fokus und erst, wenn keine Maustaste mehr gedrückt ist. Wiederholungen derselben
Art nur als Kurzzeile (M3 der Prüfung zu 52a), damit eine Fehlerflut die erste Ausgabe nicht
aus dem Protokoll drängt. Das Spielerfenster erfährt nichts. Der Fehlerfang ändert keine Szene.
"""

from __future__ import annotations

import re
import sys
import traceback
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from types import TracebackType

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox, QWidget

LOG_DIR_NAME = "protokoll"
LOG_NAME = "fehler.log"
MAX_LOG_BYTES = 1_000_000  # darüber wird fehler.log zu fehler.log.1 (eine alte Datei)
NOTICE_RETRY_MS = 100  # bei gedrückter Maustaste erneut versuchen (M1 der Prüfung zu 52a)
SHORT_DETAIL_CHARS = 200  # Länge des Fehlertexts in der Kurzzeile

# Verschachtelte Überschreibungen (viewportEvent um mouseMoveEvent) setzen das Präfix mehrfach
_PYSIDE_PREFIX = re.compile(r"^(?:Error calling Python override of [\w:]+\(\): )+")

ExceptHook = Callable[[type[BaseException], BaseException, TracebackType | None], object]
FaultKey = tuple[str, str, int]


def fault_key(kind: type[BaseException], tb: TracebackType | None) -> FaultKey:
    """Fehlerart: Typ und Ort der innersten Zeile. Gleiche Art heißt kein neuer Hinweis."""
    frames = traceback.extract_tb(tb) if tb is not None else []
    if not frames:
        return (kind.__name__, "", 0)
    last = frames[-1]
    return (kind.__name__, last.filename, last.lineno or 0)


def _detail(value: BaseException) -> str:
    # PySide6 setzt bei überschriebenen Qt-Methoden "Error calling Python override of
    # QGraphicsView::mousePressEvent(): " davor (belegt im Klick-Test zu 52a). Im Hinweis und
    # in der Kurzzeile nur der eigentliche Text
    try:
        return _PYSIDE_PREFIX.sub("", str(value)).strip()
    except BaseException:  # noqa: BLE001 - str() einer fremden Ausnahme kann scheitern
        return ""


def notice_text(kind: type[BaseException], value: BaseException) -> str:
    detail = _detail(value)
    first = f"{kind.__name__}: {detail}" if detail else kind.__name__
    return (
        f"Im Tool ist ein Fehler aufgetreten ({first}).\n\n"
        "Das Tool läuft weiter. Speichern wird empfohlen.\n"
        f"Details stehen in {LOG_DIR_NAME}/{LOG_NAME}. Weitere Fehler dieser Art zählt die "
        "Statuszeile ohne neuen Hinweis."
    )


def short_line(kind: type[BaseException], value: BaseException, key: FaultKey, n: int) -> str:
    """Kurzzeile für die n-te Wiederholung einer Fehlerart: Zeit, Art, Ort, Nummer."""
    detail = " ".join(_detail(value).split())[:SHORT_DETAIL_CHARS]
    text = f"{kind.__name__}: {detail}" if detail else kind.__name__
    where = f"{Path(key[1]).name}:{key[2]}" if key[1] else "?"
    return f"--- {datetime.now():%Y-%m-%d %H:%M:%S} Wiederholung {n}: {text} ({where})\n"


def mouse_buttons_down() -> bool:
    return QApplication.mouseButtons() != Qt.MouseButton.NoButton


def _print_exc_safely() -> None:
    try:
        traceback.print_exc()
    except BaseException:  # noqa: BLE001 - ohne Konsole bleibt nur Schweigen
        pass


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
        self.seen: dict[FaultKey, int] = {}  # Fehlerart -> Anzahl
        self._busy = False
        self._log_failed = False
        self._previous: ExceptHook | None = None
        self._open_notices: list[QMessageBox] = []
        # Austauschbar für Tests (wie die ask_*-Abfragen des DM-Fensters)
        self.show_notice: Callable[[str], None] = self._show_notice
        self.buttons_down: Callable[[], bool] = mouse_buttons_down

    # --- Ein- und Ausbau ---

    def install(self) -> None:
        if sys.excepthook == self.hook:
            return  # zweiter Einbau merkt sich nicht sich selbst als Vorgänger (N5)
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
            key = fault_key(kind, tb)
            n = self.seen.get(key, 0) + 1
            self.seen[key] = n
            # Jeder Schritt einzeln: scheitert einer, laufen die anderen (N1)
            self._guarded(self._echo, kind, value, tb, key, n)
            self._guarded(self._write_log, kind, value, tb, key, n)
            self.count += 1
            self._guarded(self.set_count, self.count)
            if n == 1:
                text = notice_text(kind, value)
                # Erst nach dem laufenden Ereignis, und nicht bei gedrückter Maustaste
                QTimer.singleShot(0, lambda: self._notice_safely(text))
        except BaseException:  # noqa: BLE001 - der Fehlerfang darf nie selbst abbrechen
            _print_exc_safely()
        finally:
            self._busy = False

    @staticmethod
    def _guarded(step: Callable[..., object], *args: object) -> None:
        try:
            step(*args)
        except BaseException:  # noqa: BLE001
            _print_exc_safely()

    def _echo(
        self,
        kind: type[BaseException],
        value: BaseException,
        tb: TracebackType | None,
        key: FaultKey,
        n: int,
    ) -> None:
        if n == 1:
            sys.__excepthook__(kind, value, tb)  # Konsole wie bisher
        else:
            print(short_line(kind, value, key, n), end="", file=sys.stderr)

    def _notice_safely(self, text: str) -> None:
        if self._busy:
            return
        try:
            held = self.buttons_down()
        except BaseException:  # noqa: BLE001
            held = False
        if held:
            # Ziehen oder Pinseln läuft noch. Ein Fenster jetzt nähme der Aktion das
            # Loslassen oder die Tasten (M1 der Prüfung zu 52a)
            QTimer.singleShot(NOTICE_RETRY_MS, lambda: self._notice_safely(text))
            return
        self._busy = True
        try:
            self.show_notice(text)
        except BaseException:  # noqa: BLE001
            _print_exc_safely()
        finally:
            self._busy = False

    def _show_notice(self, text: str) -> None:
        """Nicht modal: keine zweite Ereignisschleife, Takte und Eingaben laufen weiter.
        Ohne Aktivierung: Tasten bleiben beim DM-Fenster."""
        box = QMessageBox(self.parent)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Fehler im Tool")
        box.setTextFormat(Qt.TextFormat.PlainText)  # Ausnahmetext kann "<" enthalten
        box.setText(text)
        box.setModal(False)
        box.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        box.finished.connect(lambda _result, b=box: self._forget_notice(b))
        self._open_notices.append(box)
        box.show()

    def _forget_notice(self, box: QMessageBox) -> None:
        if box in self._open_notices:
            self._open_notices.remove(box)
        box.deleteLater()

    def _write_log(
        self,
        kind: type[BaseException],
        value: BaseException,
        tb: TracebackType | None,
        key: FaultKey,
        n: int,
    ) -> None:
        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            self._log_problem(error)
            return
        path = self.log_dir / LOG_NAME
        try:
            if path.exists() and path.stat().st_size > MAX_LOG_BYTES:
                path.replace(path.with_name(LOG_NAME + ".1"))
        except OSError as error:
            # Umlauf gesperrt (fehler.log.1 offen): trotzdem weiter anhängen (N3)
            self._log_problem(error)
        if n == 1:
            text = "".join(traceback.format_exception(kind, value, tb))
            entry = f"--- {datetime.now():%Y-%m-%d %H:%M:%S}\n{text}"
        else:
            entry = short_line(kind, value, key, n)
        try:
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(entry)
        except OSError as error:
            self._log_problem(error)

    def _log_problem(self, error: OSError) -> None:
        if not self._log_failed:  # einmal melden, nicht bei jedem Fehler
            self._log_failed = True
            print(f"Fehlerprotokoll nicht schreibbar: {error}", file=sys.stderr)
