"""DM-Fenster: Karte mit Werkzeugleiste. Schließen beendet die Anwendung."""

from __future__ import annotations

import math
import time
from collections.abc import Callable, Iterable
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum
from html import escape
from pathlib import Path

from PySide6.QtCore import QEvent, QPoint, Qt, QTimer
from PySide6.QtGui import (
    QAction,
    QActionGroup,
    QCloseEvent,
    QContextMenuEvent,
    QKeyEvent,
    QKeySequence,
    QMouseEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QToolButton,
    QVBoxLayout,
)

from dnd_tool.core.camera import PlayerCamera
from dnd_tool.core.display import DisplayProfiles
from dnd_tool.core.grid import grid_from_corners
from dnd_tool.core.light_library import LightTemplate, menu_templates
from dnd_tool.core.scene import (
    DEFAULT_FEET_PER_CELL,
    FEET_PER_CELL_CHOICES,
    LIGHT_BRIGHT,
    LIGHT_DARK,
    LIGHT_DIM,
    LIGHT_LEVELS,
    NOTES_MAX,
    SIGHT_RANGES,
    TOKEN_COLORS,
    TOKEN_SIZES,
    light_label,
    normalize_notes,
)
from dnd_tool.ui_common.camera_view import CameraView
from dnd_tool.ui_dm.display_dialog import DisplayDialog
from dnd_tool.ui_dm.library_dialog import LibraryDialog
from dnd_tool.ui_dm.light_area_tool import LightAreaTool
from dnd_tool.ui_dm.light_library_dialog import (
    LightLibraryDialog,
    LightTemplateDialog,
    LightValuesDialog,
    TemplateInput,
)
from dnd_tool.ui_dm.messages import ask_yes_no, show_message, text_tooltip
from dnd_tool.ui_dm.renderer import DmLightItem, DmRenderer, DmTokenItem
from dnd_tool.ui_dm.scene_settings_dialog import (
    LOAD_TEXT,
    NEW_SCENE_TEXT,
    SceneSettingsDialog,
    feet_label,
)
from dnd_tool.ui_dm.shortcuts import (
    BRUSH,
    BY_NAME,
    DOOR_PLACE,
    LIGHT_AREA,
    NORMAL,
    PICK,
    SHORTCUTS,
    WALL_DRAW,
    WALL_MODES,
    WALL_SELECT,
    display,
    keys_text,
    overview_rows,
)
from dnd_tool.ui_dm.wall_tool import WallTool

# Stufen des Lichtbereich-Werkzeugs (E-132): None heißt zurück auf Grundhelligkeit
LIGHT_AREA_CHOICES: tuple[tuple[str | None, str], ...] = (
    (LIGHT_BRIGHT, "hell"),
    (LIGHT_DIM, "dämmrig"),
    (LIGHT_DARK, "dunkel"),
    (None, "zurück auf Grundhelligkeit"),
)

# Erste Wand in einer Szene im Format 2 (E-065, M8)
FORMAT3_QUESTION = (
    "Mit Wänden oder Spielerfiguren wird die Szene ab jetzt im neuen Format 3 gespeichert. "
    "Der Stand m1b kann sie dann nicht mehr öffnen. Bis zur Abnahme M2 bekommt die "
    "Session-1-Szene keine Wände und keine Spielerfiguren. Weiter?"
)
# Hinweis, wenn eine Spielerfigur nichts sieht (E-071 bis E-073)
VISION_PROBLEM = "Spielerfigur ohne Sicht"
HIDDEN_FIGURE = "Spielerfigur versteckt: keine Sicht, erst für Spieler sichtbar machen"
# Automatische Sicht (F3, 25a)
AUTO_VISION_ON = (
    "Automatische Sicht an: Gedächtnis entsteht beim Ablegen von Spielerfiguren, an Türen "
    "und bei Szene zeigen."
)
AUTO_VISION_OFF = "Automatische Sicht aus: Spielerbild gesperrt bis Szene zeigen."
AUTO_VISION_OFF_QUESTION = (
    "Das Spielerbild wird gesperrt, bis du Szene zeigen klickst. Nach Szene zeigen sehen "
    "die Spieler alles Erkundete hell, auch Tokens darin. Vorher mit dem Pinsel aufräumen. "
    "Ausschalten?\n\n"
    "Erkundetes vergessen deckt alles zu, was die Spielerfiguren gerade nicht sehen, auch "
    "mit dem Pinsel Aufgedecktes. Strg+Z stellt es wieder her."
)
# Zweite Rasterecke näher als so viele Bildschirmpixel an der ersten: ignorieren (27a, N2)
CORNER_MIN_PX = 4
CORNER_TOO_CLOSE = (
    "Grid: Zweite Ecke liegt auf der ersten. Klicke eine Rasterecke unten rechts. Esc bricht ab."
)
# Antworten der Abfrage beim Ausschalten (E-066, 27b)
OFF_ONLY = "aus"
OFF_FORGET = "vergessen"
AUTO_VISION_FORGET = (
    "Automatische Sicht aus, Erkundetes vergessen: nur die letzte Sicht bleibt aufgedeckt. "
    "Spielerbild gesperrt bis Szene zeigen. Strg+Z stellt das Erkundete wieder her."
)
AUTO_VISION_FORGOT = (
    "Automatische Sicht aus, Erkundetes vergessen: Keine Spielerfigur sah etwas, alles ist "
    "zugedeckt. Strg+Z stellt das Erkundete wieder her."
)
# Bis zu so vielen Wandstücken hält die Sicht ihre Zeitgrenzen (E-074)
WALL_LIMIT = 1000
WALL_LIMIT_WARNING = "Achtung: mehr als 1000 Wandstücke, die Sicht kann langsam werden."
# Tür-Klick (W3, E-064): Trefferbreite und erlaubter Mausweg in Bildschirmpixeln
DOOR_HIT_PX = 6
DOOR_CLICK_PX = 4
RECALIBRATED_WITH_WALLS = (
    "Grid neu kalibriert. Die Wände bleiben an ihrer Stelle auf der Karte, bitte prüfen."
)

# Ab diesem Zoom sind 2 px Zittern auf dem Bildschirm nur 0,5 px auf der Karte.
# Grundlage der Akzeptanz von K3 (Entscheidung Emil, Variante A).
PRECISE_ZOOM = 4.0
ZOOM_HINT = "Hinweis: Für genaue Ecken auf mindestens 400 % zoomen."
STEEP_CORNERS = (
    "Achtung: Die zweite Ecke liegt fast senkrecht über oder unter der ersten. "
    "Ecken und Feldzahl prüfen."
)

# Fog-Pinsel (F1, E-044): Durchmesser in Feldern
BRUSH_SIZES: dict[float, str] = {0.5: "½ Feld", 1.0: "1 Feld", 2.0: "2 Felder", 4.0: "4 Felder"}
BRUSH_HINT = "Fog-Pinsel aktiv: Ziehen deckt auf, Shift deckt zu, Esc beendet."

# Pinsel-Rückruf: (x, y, zudecken, Strichbeginn, Achsensperre mit Strg)
StrokeCallback = Callable[[float, float, bool, bool, bool], None]
# Mausweg in Bildschirmpixeln, nach dem die Achse der Strg-Sperre feststeht
AXIS_LOCK_DISTANCE_PX = 10

# Tasten, mit denen die Kartenansicht sonst scrollen würde
_NO_SCROLL_KEYS = {
    Qt.Key.Key_Left,
    Qt.Key.Key_Right,
    Qt.Key.Key_Up,
    Qt.Key.Key_Down,
    Qt.Key.Key_PageUp,
    Qt.Key.Key_PageDown,
}


class DmView(CameraView):
    """Kamera des DM. Die Kürzel liegen am DM-Fenster (B2), die Ansicht behandelt nur Esc."""

    def __init__(
        self,
        renderer: DmRenderer,
        on_context: Callable[[float, float, str | None, QContextMenuEvent], None] | None = None,
    ) -> None:
        super().__init__(renderer.scene, "DM")
        self._on_context = on_context
        self._on_pick: Callable[[float, float], None] | None = None
        self._on_pick_cancel: Callable[[], None] | None = None
        self._on_stroke: StrokeCallback | None = None
        self._on_hover: Callable[[float, float, bool], None] | None = None
        self._on_brush_cancel: Callable[[], None] | None = None
        self._on_stroke_end: Callable[[], None] | None = None
        self._stroking = False
        # Spieler-Kamera (B2): Rahmen verschieben und Spieler zoomen
        self.on_frame_move: Callable[[float, float], None] | None = None
        self.on_player_zoom: Callable[[float], None] | None = None
        self._frame_drag: tuple[float, float] | None = None
        # Wand-Werkzeug (W1b): bekommt die Mausereignisse in Kartenkoordinaten
        self.tool: WallTool | None = None
        self._on_tool_cancel: Callable[[], None] | None = None
        self.on_tool_message: Callable[[str], None] | None = None
        # Tür-Klick im normalen Modus (W3, Ausnahme von E-052 nach E-064):
        # (x, y, Kartenpixel je Bildschirmpixel)
        self.on_door_click: Callable[[float, float, float], None] | None = None
        self._door_press: tuple[QPoint, bool] | None = None

    # --- Wand-Werkzeug (W1b) ---

    def start_tool(self, tool: WallTool, on_cancel: Callable[[], None]) -> None:
        """Tokens sind solange nicht ziehbar, Rechtsklick und Rahmen ziehen sind aus."""
        self.tool = tool
        self._on_tool_cancel = on_cancel
        self.setInteractive(False)
        self.setDragMode(CameraView.DragMode.NoDrag)
        self.setMouseTracking(True)
        self.viewport().setCursor(Qt.CursorShape.CrossCursor)

    def stop_tool(self) -> None:
        if self.tool is not None:
            self.tool.finish()
        self.tool = None
        self._on_tool_cancel = None
        self.setMouseTracking(False)
        self.setInteractive(True)
        self.setDragMode(CameraView.DragMode.ScrollHandDrag)
        self.viewport().unsetCursor()

    @property
    def busy(self) -> bool:
        """Ein Werkzeug ist aktiv: Pinsel, Kalibrieren oder Wände."""
        return self.picking or self.brushing or self.tool is not None

    def _tool_args(self, event) -> tuple[float, float, bool, float]:
        point = self.mapToScene(event.position().toPoint())
        alt = bool(event.modifiers() & Qt.KeyboardModifier.AltModifier)
        return point.x(), point.y(), alt, 1.0 / max(self.zoom(), 1e-6)

    # --- Punktwahl (z. B. Grid-Kalibrierung, K3) ---

    @property
    def picking(self) -> bool:
        return self._on_pick is not None

    def start_picking(
        self, on_pick: Callable[[float, float], None], on_cancel: Callable[[], None]
    ) -> None:
        """Linksklick liefert Kartenkoordinaten. Tokens sind solange nicht ziehbar."""
        self._on_pick = on_pick
        self._on_pick_cancel = on_cancel
        self.setInteractive(False)
        self.setDragMode(CameraView.DragMode.NoDrag)
        self.viewport().setCursor(Qt.CursorShape.CrossCursor)

    def stop_picking(self) -> None:
        self._on_pick = None
        self._on_pick_cancel = None
        self.setInteractive(True)
        self.setDragMode(CameraView.DragMode.ScrollHandDrag)
        self.viewport().unsetCursor()

    # --- Fog-Pinsel (F1) ---

    @property
    def brushing(self) -> bool:
        return self._on_stroke is not None

    def start_brushing(
        self,
        on_stroke: StrokeCallback,
        on_hover: Callable[[float, float, bool], None],
        on_cancel: Callable[[], None],
    ) -> None:
        """Linke Maustaste malt. Tokens, H, Entf und Rechtsklick sind solange aus."""
        self._on_stroke = on_stroke
        self._on_hover = on_hover
        self._on_brush_cancel = on_cancel
        self._stroking = False
        self.setInteractive(False)
        self.setDragMode(CameraView.DragMode.NoDrag)
        self.setMouseTracking(True)
        self.viewport().setCursor(Qt.CursorShape.CrossCursor)

    def end_stroke(self) -> None:
        """Offenen Pinselstrich beenden, als wäre die Maustaste losgelassen (27b, N1)."""
        if self._on_stroke is not None and self._stroking:
            self._stroking = False
            if self._on_stroke_end is not None:
                self._on_stroke_end()

    def stop_brushing(self) -> None:
        self._on_stroke = None
        self._on_hover = None
        self._on_brush_cancel = None
        self._stroking = False
        self.setMouseTracking(False)
        self.setInteractive(True)
        self.setDragMode(CameraView.DragMode.ScrollHandDrag)
        self.viewport().unsetCursor()

    @staticmethod
    def _cover(event) -> bool:
        return bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)

    @staticmethod
    def _axis_lock(event) -> bool:
        return bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier)

    def forget_press(self) -> None:
        """Gehaltenen Mausdruck vergessen (Szenenwechsel, B-25): Das spätere Loslassen wird
        weder Türklick noch Rahmenziehen."""
        self._door_press = None
        self._frame_drag = None

    def _starts_frame_drag(self, event: QMouseEvent) -> bool:
        if self.on_frame_move is None or self.busy:
            return False
        if event.button() == Qt.MouseButton.MiddleButton:
            return True
        shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        return event.button() == Qt.MouseButton.LeftButton and shift

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt-Name)
        if self._starts_frame_drag(event):
            # Rahmen des Spieler-Ausschnitts verschieben (mittlere Taste oder Umschalt+Links)
            point = self.mapToScene(event.position().toPoint())
            self._frame_drag = (point.x(), point.y())
            return
        if self._on_pick is not None and event.button() == Qt.MouseButton.LeftButton:
            point = self.mapToScene(event.position().toPoint())
            self._on_pick(point.x(), point.y())
            return
        if self._on_stroke is not None:
            if event.button() == Qt.MouseButton.LeftButton:
                point = self.mapToScene(event.position().toPoint())
                self._stroking = True
                self._on_stroke(
                    point.x(), point.y(), self._cover(event), True, self._axis_lock(event)
                )
            return  # im Pinselmodus keine anderen Mausaktionen
        if self.tool is not None:
            if event.button() == Qt.MouseButton.LeftButton:
                self.tool.press(*self._tool_args(event))
            return
        self._door_press = None
        if (
            event.button() == Qt.MouseButton.LeftButton
            and event.modifiers() == Qt.KeyboardModifier.NoModifier
            and self.on_door_click is not None
        ):
            pos = event.position().toPoint()
            self._door_press = (pos, self._token_at(pos))
        super().mousePressEvent(event)

    def _token_at(self, pos: QPoint) -> bool:
        """Liegt ein Token oder ein sichtbares Lichtsymbol unter dem Mauszeiger? Beide haben
        Vorrang vor der Tür (W3, F6 E-118)."""
        for item in self.items(pos):
            while item is not None:
                if isinstance(item, DmTokenItem):
                    return True
                if isinstance(item, DmLightItem) and item.isVisible():
                    return True
                item = item.parentItem()
        return False

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt-Name)
        # Qt meldet den zweiten Klick eines schnellen Doppelklicks als Doppelklick, nicht als
        # Drücken. Pinsel und Ecken wählen behandeln ihn wie ein Drücken: zweiter Tupfer mit
        # eigenem Fog-Schritt, zweite Ecke (Einheit 27a, N7 aus 25b)
        if self._on_stroke is not None or self._on_pick is not None:
            self.mousePressEvent(event)
            return
        if self.tool is not None:
            if event.button() == Qt.MouseButton.LeftButton:
                self.tool.double_click(*self._tool_args(event))
            return
        # Qt meldet den zweiten Klick als Doppelklick, nicht als Drücken (N-D zu E-067).
        # Für die Tür zählt er wie ein Drücken: Das Loslassen danach ist der zweite Klick.
        self._door_press = None
        if (
            event.button() == Qt.MouseButton.LeftButton
            and event.modifiers() == Qt.KeyboardModifier.NoModifier
            and self.on_door_click is not None
        ):
            pos = event.position().toPoint()
            self._door_press = (pos, self._token_at(pos))
        super().mouseDoubleClickEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt-Name)
        if self._frame_drag is not None:
            point = self.mapToScene(event.position().toPoint())
            lx, ly = self._frame_drag
            self._frame_drag = (point.x(), point.y())
            if self.on_frame_move is not None:
                self.on_frame_move(point.x() - lx, point.y() - ly)  # Rahmen geht mit
            return
        if self._on_stroke is not None:
            point = self.mapToScene(event.position().toPoint())
            if self._on_hover is not None:
                self._on_hover(point.x(), point.y(), self._cover(event))
            if self._stroking and event.buttons() & Qt.MouseButton.LeftButton:
                self._on_stroke(
                    point.x(), point.y(), self._cover(event), False, self._axis_lock(event)
                )
            return
        if self.tool is not None:
            left = bool(event.buttons() & Qt.MouseButton.LeftButton)
            self.tool.move(*self._tool_args(event), left, ctrl=self._axis_lock(event))
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt-Name)
        if self._frame_drag is not None:
            self._frame_drag = None
            return
        if self._on_stroke is not None:
            if event.button() == Qt.MouseButton.LeftButton:
                self._stroking = False
                if self._on_stroke_end is not None:
                    self._on_stroke_end()
            return
        if self.tool is not None:
            if event.button() == Qt.MouseButton.LeftButton:
                self.tool.release(*self._tool_args(event), ctrl=self._axis_lock(event))
                if self.tool.message and self.on_tool_message is not None:
                    self.on_tool_message(self.tool.message)
            return
        super().mouseReleaseEvent(event)
        press, self._door_press = self._door_press, None
        if press is None or event.button() != Qt.MouseButton.LeftButton:
            return
        start, on_token = press
        moved = (event.position().toPoint() - start).manhattanLength()
        if on_token or moved >= DOOR_CLICK_PX or self.on_door_click is None:
            return  # Ziehen verschiebt nur die Karte oder das Token
        self.on_door_click(*self._tool_args(event)[:2], 1.0 / max(self.zoom(), 1e-6))

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt-Name)
        if event.key() == Qt.Key.Key_Escape and self._on_pick_cancel is not None:
            cancel = self._on_pick_cancel
            self.stop_picking()
            cancel()
            return
        if event.key() == Qt.Key.Key_Escape and self._on_brush_cancel is not None:
            cancel = self._on_brush_cancel
            self.stop_brushing()
            cancel()
            return
        if self.tool is not None and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.tool.finish()
            return
        if event.key() == Qt.Key.Key_Escape and self.tool is not None:
            # Erst den Linienzug beenden, das zweite Esc verlässt das Werkzeug
            if not self.tool.finish() and self._on_tool_cancel is not None:
                self._on_tool_cancel()
            return
        if event.key() in _NO_SCROLL_KEYS:
            return  # Pfeile und Bild auf/ab verschieben die Ansicht nie (E-052, Variante b)
        super().keyPressEvent(event)

    def zoom_centered(self, factor: float) -> bool:
        """Zoom per Taste um die Mitte der Ansicht, nicht um den Mauszeiger."""
        anchor = self.transformationAnchor()
        self.setTransformationAnchor(CameraView.ViewportAnchor.AnchorViewCenter)
        try:
            return self.zoom_by(factor)
        finally:
            self.setTransformationAnchor(anchor)

    def wheelEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        if shift and self.on_player_zoom is not None and not self.busy:
            # Umschalt+Mausrad zoomt die Spieler (B2). Windows liefert Umschalt+Rad teils
            # als waagerechte Bewegung, deshalb beide Richtungen.
            delta = event.angleDelta().y() or event.angleDelta().x()
            if delta:
                self.on_player_zoom(CameraView.ZOOM_STEP ** (delta / 120))
            return
        super().wheelEvent(event)  # Mausrad und Strg+Rad (Touchpad-Zoom) zoomen den DM

    def viewportEvent(self, event) -> bool:  # noqa: N802 (Qt-Name)
        # Keine Notiz-Tooltips beim Pinseln und Kalibrieren (Prüfbefund N3)
        if event.type() == QEvent.Type.ToolTip and self.busy:
            event.ignore()
            return True
        return super().viewportEvent(event)

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:  # noqa: N802 (Qt-Name)
        """Rechtsklick: Menü für Token oder Karte (T3, T2)."""
        if self.busy or self._on_context is None:
            return
        point = self.mapToScene(event.pos())
        token_id = None
        for item in self.items(event.pos()):
            if isinstance(item, DmTokenItem):
                token_id = item.token_id
                break
        self._on_context(point.x(), point.y(), token_id, event)


def ask_open_dm_version(parent, name: str) -> bool:
    """Warnung bei DM-Fassungen (Nachtrag K1). Standard ist "Abbrechen"."""
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Warning)
    box.setWindowTitle("Mögliche DM-Fassung")
    box.setTextFormat(Qt.TextFormat.PlainText)  # Dateiname als Text (N6 der Prüfung zu 45)
    box.setText(
        f"„{name}“ sieht nach einer DM-Fassung aus. Spieler sehen nach dem Aufdecken ihren Inhalt."
    )
    open_anyway = box.addButton("Trotzdem öffnen", QMessageBox.ButtonRole.AcceptRole)
    cancel = box.addButton("Abbrechen", QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(cancel)
    box.setEscapeButton(cancel)
    box.exec()
    return box.clickedButton() is open_anyway


def ask_start_map(start_dir: Path, suffixes: Iterable[str]) -> Path | None:
    """Dateidialog beim Programmstart ohne Kartenpfad. None bei Abbruch."""
    path, _ = QFileDialog.getOpenFileName(
        None, "Karte für den Start wählen", str(start_dir), image_filter(suffixes)
    )
    return Path(path) if path else None


def show_start_error(message: str) -> None:
    show_message(None, "Karte öffnen", message)


class NotesDialog(QDialog):
    """Mehrzeilige Notiz mit Zähler. OK ist gesperrt, solange der Text zu lang ist,
    der Dialog bleibt dann offen und nichts geht verloren (Prüfbefund M1)."""

    def __init__(self, parent, current: str) -> None:
        super().__init__(parent)
        self.setWindowTitle("Notiz (nur für den DM)")
        self.editor = QPlainTextEdit(current)
        self.counter = QLabel()
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addWidget(self.editor)
        layout.addWidget(self.counter)
        layout.addWidget(self.buttons)
        self.editor.textChanged.connect(self._update)
        self.resize(420, 300)
        self._update()

    def text(self) -> str:
        return self.editor.toPlainText()

    def _update(self) -> None:
        length = len(normalize_notes(self.text()))  # Zählung wie im Modell
        too_long = length > NOTES_MAX
        self.counter.setText(
            f"{length} / {NOTES_MAX} Zeichen" + (" – zu lang, bitte kürzen" if too_long else "")
        )
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(not too_long)


def image_filter(suffixes: Iterable[str]) -> str:
    """Filter für den Dateidialog, z. B. ``Bilder (*.jpg *.png)``."""
    patterns = " ".join(f"*{s}" for s in sorted(suffixes))
    return f"Bilder ({patterns})"


# Auswahl "Neu beginnen" beim Angebot gespeicherter Szenen (Nachtrag K7)
def sight_label(feet: int, feet_per_cell: int) -> str:
    """Menüeintrag einer Sichtweite: "60 Fuß (12 Felder)" mit der aktuellen Umrechnung
    (E-113). Krumme Werte mit einer Nachkommastelle und deutschem Komma (N1 zu Plan 31b)."""
    # Kaufmännisch gerundet: 2,25 wird 2,3 (N5 nach dem Bau, Python rundet sonst zur geraden
    # Ziffer). Rechnung mit Dezimalzahlen, damit 0,75 nicht als 0,7499… ankommt
    cells = Decimal(feet) / Decimal(feet_per_cell)
    if cells == cells.to_integral_value():
        count = str(int(cells))
    else:
        count = str(cells.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)).replace(".", ",")
    unit = "Feld" if cells == 1 else "Felder"
    return f"{feet} Fuß ({count} {unit})"


NEW_SCENE = ""
NEW_SCENE_LABEL = "Neu beginnen (leere Szene)"


# Gesperrte Szene (Nachtrag K7, 2026-11-16)
# Sieht aus wie ein eingeschalteter Werkzeugknopf (z. B. "Grid DM"), nur in Gelb (Wunsch Emil)
LOCKED_STYLE = (
    "QToolButton { background-color: #ffe27a; color: black; border: 1px solid #e6b800;"
    " border-radius: 3px; padding: 1px 3px; }"
)
LOCKED_FIELD = "Spieler ausgeblendet"
LOCKED_HINT = "Spieler sehen noch nichts – erst „Szene zeigen“ klicken."


# Statuszeile nach Anlegen und Duplizieren, Kürzel aus der zentralen Liste
SHOW_HINT = f"Rechtsklick oder {keys_text('toggle_visibility')} zum Zeigen"


def menu_text(name: str) -> str:
    """Name im Menü: "&" wäre ein Kürzelzeichen (N5 nach 30, N1 der Prüfung des Plans 34)."""
    return name.replace("&", "&&")


class ShortcutsDialog(QDialog):
    """Übersicht aller Kürzel (F1), nach Gruppen, aus der zentralen Liste."""

    def __init__(self, parent) -> None:
        super().__init__(parent)
        self.setWindowTitle("Kürzel (F1)")
        rows = []
        group = None
        for row_group, keys, description in overview_rows():
            if row_group != group:
                group = row_group
                rows.append(f"<tr><td colspan='2'><br><b>{escape(group)}</b></td></tr>")
            rows.append(
                f"<tr><td style='padding-right:16px'>{escape(keys)}</td>"
                f"<td>{escape(description)}</td></tr>"
            )
        self.label = QLabel("<table>" + "".join(rows) + "</table>")
        self.label.setTextFormat(Qt.TextFormat.RichText)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        layout.addWidget(buttons)


class UnsavedChoice(Enum):
    SAVE = "save"
    DISCARD = "discard"
    CANCEL = "cancel"


class DmWindow(QMainWindow):
    """Hauptfenster des DM.

    Die Callbacks (Karte öffnen, Speichern, Laden, Verlassen prüfen) setzt der
    Startpunkt. ``ui_dm`` kennt das Spielerfenster nicht.
    """

    def __init__(
        self,
        renderer: DmRenderer,
        on_open_map: Callable[[Path], None] | None = None,
        start_dir: Path | None = None,
        suffixes: Iterable[str] = (),
        on_before_leave: Callable[[], bool] = lambda: True,
        on_save: Callable[[], bool] | None = None,
        on_save_as: Callable[[], bool] | None = None,
        on_load: Callable[[], None] | None = None,
        on_choose_token_image: Callable[[str], None] | None = None,
        is_dm_version: Callable[[Path], bool] = lambda path: False,
        camera: PlayerCamera | None = None,
        on_toggle_player_fullscreen: Callable[[], bool] | None = None,
        can_player_fullscreen: Callable[[], bool] = lambda: False,
        display_profiles: DisplayProfiles | None = None,
        on_display_preview: Callable[[DisplayProfiles], None] = lambda profiles: None,
        on_display_save: Callable[[DisplayProfiles], bool] = lambda profiles: True,
        on_backup: Callable[[], str | None] | None = None,
        on_save_template: Callable[[str], None] | None = None,
        template_entries: Callable[[], list[tuple[str, bool]]] = lambda: [],
        library_problem: Callable[[], str | None] = lambda: None,
        on_insert_template: Callable[[str, float, float], None] | None = None,
        on_manage_library: Callable[[], None] | None = None,
        light_templates: Callable[[], list[LightTemplate]] = lambda: [],
        light_library_problem: Callable[[], str | None] = lambda: None,
        on_save_light_template: Callable[[str], None] | None = None,
        on_manage_light_library: Callable[[], None] | None = None,
    ) -> None:
        super().__init__()
        self.setWindowTitle("DM")
        self.renderer = renderer
        self._on_open_map = on_open_map
        self._on_before_leave = on_before_leave
        self._on_choose_token_image = on_choose_token_image
        # Token-Bibliothek (T4): Rückrufe der App, die Datei liegt nur dort
        self._on_save_template = on_save_template
        self._template_entries = template_entries  # (Name, sichtbar einsetzen)
        self._library_problem = library_problem  # Grund der Sperre oder None
        self._on_insert_template = on_insert_template
        self._on_manage_library = on_manage_library
        # Lichtbibliothek (F6, E-123 bis E-125): eigene Rückrufe und eigene Sperre (M1)
        self._light_templates = light_templates  # geladene Vorlagen, leer: Vorgaben
        self._light_library_problem = light_library_problem
        self._on_save_light_template = on_save_light_template
        self._on_manage_light_library = on_manage_light_library
        self._is_dm_version = is_dm_version  # Prüfung kommt vom Startpunkt
        self.camera = camera
        self._toggle_player_fullscreen = on_toggle_player_fullscreen
        self._can_player_fullscreen = can_player_fullscreen
        self._start_dir = start_dir
        self._filter = image_filter(suffixes) if suffixes else ""
        self.view = DmView(renderer, self._show_context_menu)
        self.setCentralWidget(self.view)
        if camera is not None:
            self.view.on_frame_move = camera.move_by
            self.view.on_player_zoom = camera.zoom

        toolbar = self.addToolBar("Werkzeuge")
        self.toolbar = toolbar
        toolbar.setMovable(False)
        # K7: Speichern, Laden, Freigabe für die Spieler (E-042, E-043)
        self.action_save = QAction("Speichern", self)
        self.action_save.setEnabled(on_save is not None)
        if on_save is not None:
            self.action_save.triggered.connect(lambda: on_save())
        self.action_save_as = QAction("Speichern unter …", self)
        self.action_save_as.setEnabled(on_save_as is not None)
        if on_save_as is not None:
            self.action_save_as.triggered.connect(lambda: on_save_as())
        self.action_load = QAction("Szene laden …", self)
        self.action_load.setEnabled(on_load is not None)
        if on_load is not None:
            self.action_load.triggered.connect(lambda: on_load())
        self.action_release = QAction("Szene zeigen", self)
        self.action_release.triggered.connect(self.release_scene)
        self.action_lock_players = QAction("Spieler ausblenden", self)
        self.action_lock_players.triggered.connect(self.lock_players)
        self.action_open = QAction("Karte öffnen …", self)
        self.action_open.triggered.connect(self.choose_map)
        self.action_open.setEnabled(on_open_map is not None)
        self.action_toggle = QAction("Sichtbarkeit umschalten", self)
        self.action_toggle.triggered.connect(self.toggle_selected)
        self.action_reveal = QAction("Alles aufdecken", self)
        self.action_reveal.triggered.connect(lambda: self.renderer.model.reveal_all())
        self.action_cover = QAction("Alles zudecken", self)
        self.action_cover.triggered.connect(lambda: self.renderer.model.cover_all())
        self.action_grid = QAction("Grid kalibrieren", self)
        self.action_grid.triggered.connect(self.start_calibration)
        # K4: zwei getrennte Schalter (Entscheidung Emil, Variante a)
        self.action_grid_dm = QAction("Grid DM", self)
        self.action_grid_dm.setCheckable(True)
        self.action_grid_dm.toggled.connect(lambda on: self.renderer.set_grid_visible(on))
        self.action_grid_player = QAction("Grid Spieler", self)
        self.action_grid_player.setCheckable(True)
        self.action_grid_player.toggled.connect(
            lambda on: self.renderer.model.set_player_grid_visible(on)
        )
        # Fog-Pinsel (F1, E-044): Schalter und Größe
        # Spieler-Kamera (B2) und Vollbild (B1)
        self.action_player_here = QAction("Spieler: hierher", self)
        self.action_player_here.triggered.connect(self.player_here)
        self.action_player_all = QAction("Spieler: ganze Karte", self)
        self.action_player_all.triggered.connect(self.player_show_all)
        self.action_player_fullscreen = QAction("Spieler: Vollbild", self)
        self.action_player_fullscreen.triggered.connect(self.player_fullscreen)
        for action in (self.action_player_here, self.action_player_all):
            action.setEnabled(camera is not None)
        # Anzeige-Profile (B3): Knopf zeigt das aktive Profil (N3, E-054)
        self.display_profiles = display_profiles or DisplayProfiles()
        self._on_display_preview = on_display_preview
        self._on_display_save = on_display_save
        self.action_display = QAction(self)
        self.action_display.triggered.connect(self.edit_display)
        self._update_display_action()
        # Sicherung (S1, E-060): per Knopf und beim Schließen
        self._on_backup = on_backup
        self.action_backup = QAction("Sicherung", self)
        self.action_backup.setToolTip("Projekt jetzt nach OneDrive sichern")
        self.action_backup.setEnabled(on_backup is not None)
        self.action_backup.triggered.connect(self.run_backup)
        self.action_brush = QAction("Fog-Pinsel", self)
        self.action_brush.setCheckable(True)
        self.action_brush.toggled.connect(self._brush_toggled)
        self.brush_size = 1.0
        self.brush_size_button = QToolButton(self)
        self.brush_size_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        size_menu = QMenu(self.brush_size_button)
        size_group = QActionGroup(size_menu)
        self.brush_size_actions: dict[float, QAction] = {}
        for size, label in BRUSH_SIZES.items():
            action = size_menu.addAction(label)
            action.setCheckable(True)
            action.setChecked(size == self.brush_size)
            size_group.addAction(action)
            action.triggered.connect(lambda _=False, s=size: self.set_brush_size(s))
            self.brush_size_actions[size] = action
        self.brush_size_button.setMenu(size_menu)
        self.brush_size_button.setText(f"Pinsel: {BRUSH_SIZES[self.brush_size]}")
        # Grundhelligkeit der Szene (F5, E-109 bis E-111), folgt der geladenen Szene (N2)
        self.light_button = QToolButton(self)
        self.light_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        light_menu = QMenu(self.light_button)
        light_group = QActionGroup(light_menu)
        self.light_actions: dict[str, QAction] = {}
        for level in LIGHT_LEVELS:
            action = light_menu.addAction(level)
            action.setCheckable(True)
            light_group.addAction(action)
            action.triggered.connect(lambda _=False, lv=level: self.set_ambient_light(lv))
            self.light_actions[level] = action
        self.light_button.setMenu(light_menu)
        # Fuß pro Gridfeld der Szene (E-113), folgt der geladenen Szene wie das Licht
        self.feet_button = QToolButton(self)
        self.feet_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        feet_menu = QMenu(self.feet_button)
        feet_group = QActionGroup(feet_menu)
        self.feet_actions: dict[int, QAction] = {}
        for feet in FEET_PER_CELL_CHOICES:
            action = feet_menu.addAction(feet_label(feet))
            action.setCheckable(True)
            feet_group.addAction(action)
            action.triggered.connect(lambda _=False, f=feet: self.set_feet_per_cell(f))
            self.feet_actions[feet] = action
        self.feet_button.setMenu(feet_menu)
        self._last_dab: tuple[float, float] | None = None
        self._axis_origin: tuple[float, float] | None = None
        self._axis: str | None = None
        # Rückgängig und Wiederherstellen für Fog (F7), Kürzel aus der zentralen Liste
        self.action_undo_fog = QAction("Fog rückgängig", self)
        self.action_undo_fog.triggered.connect(self.undo_fog)
        self.action_redo_fog = QAction("Fog wiederherstellen", self)
        self.action_redo_fog.triggered.connect(self.redo_fog)
        # Wand-Editor (W1b): zwei Werkzeuge, nur mit Grid
        self.action_walls_draw = QAction("Wände zeichnen", self)
        self.action_walls_draw.setCheckable(True)
        self.action_walls_draw.toggled.connect(lambda on: self._wall_toggled(WALL_DRAW, on))
        self.action_walls_select = QAction("Wände auswählen", self)
        self.action_walls_select.setCheckable(True)
        self.action_walls_select.toggled.connect(lambda on: self._wall_toggled(WALL_SELECT, on))
        # Automatische Sicht (F3, 25a): Zustand aus der Szene (N2)
        self.action_auto_vision = QAction("Automatische Sicht", self)
        self.action_auto_vision.setCheckable(True)
        self.action_auto_vision.toggled.connect(self._auto_vision_toggled)
        # Sicht-Vorschau (F2b): nur im DM-Fenster, Standard an
        self.action_vision = QAction("Sicht-Vorschau", self)
        self.action_vision.setCheckable(True)
        self.action_vision.setChecked(True)
        self.action_vision.toggled.connect(lambda on: self.renderer.set_vision_preview(on))
        # Lichtquellen (F6): Symbole und Kreise nur im DM-Fenster, abschaltbar (E-116),
        # nicht gespeichert (N4 der Prüfung zu Plan 33)
        self.action_lights = QAction("Lichter zeigen", self)
        self.action_lights.setCheckable(True)
        self.action_lights.setChecked(True)
        self.action_lights.toggled.connect(lambda on: self.renderer.set_lights_visible(on))
        self.action_doors = QAction("Türen setzen", self)
        self.action_doors.setCheckable(True)
        self.action_doors.toggled.connect(lambda on: self._wall_toggled(DOOR_PLACE, on))
        # Lichtbereiche (F6, Einheit 36b, E-132 bis E-135): Werkzeug mit wählbarer Stufe,
        # nur mit Grid wie die Wand-Werkzeuge
        self.light_area_level: str | None = LIGHT_DARK
        self.action_light_areas = QAction("Lichtbereich", self)
        self.action_light_areas.setCheckable(True)
        self.action_light_areas.toggled.connect(self._light_area_toggled)
        self.light_area_button = QToolButton(self)
        self.light_area_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        area_menu = QMenu(self.light_area_button)
        area_group = QActionGroup(area_menu)
        self.light_area_level_actions: dict[str | None, QAction] = {}
        for level, label in LIGHT_AREA_CHOICES:
            choice = area_menu.addAction(label)
            choice.setCheckable(True)
            area_group.addAction(choice)
            choice.triggered.connect(lambda _=False, lv=level: self.set_light_area_level(lv))
            self.light_area_level_actions[level] = choice
        self.light_area_button.setMenu(area_menu)
        self._update_light_area_button()
        # Tür-Klick im normalen Modus (W3) und Meldungen der Werkzeuge
        self.view.on_door_click = self.door_clicked
        # Verzögertes Öffnen (25b): (Szene, Tür) und ein Einmal-Timer
        self._pending_door: tuple | None = None
        self._door_blocked: tuple | None = None  # (Szene, Tür) nach Schließen oder Abbruch
        self._door_block_until = 0.0
        self._door_timer = QTimer(self)
        self._door_timer.setSingleShot(True)
        self._door_timer.timeout.connect(self._open_pending_door)
        self.view.on_tool_message = lambda text: self.statusBar().showMessage(text, 5000)
        for action in (
            self.action_save,
            self.action_save_as,
            self.action_load,
            self.action_release,
            self.action_lock_players,
            self.action_open,
            self.action_grid,
            self.action_grid_dm,
            self.action_grid_player,
            self.action_toggle,
            self.action_reveal,
            self.action_cover,
            self.action_brush,
            self.action_walls_draw,
            self.action_walls_select,
            self.action_doors,
            self.action_light_areas,
            self.action_vision,
            self.action_auto_vision,
            self.action_lights,
            self.action_player_here,
            self.action_player_all,
            self.action_player_fullscreen,
            self.action_display,
            self.action_backup,
        ):
            toolbar.addAction(action)
        toolbar.addWidget(self.brush_size_button)
        # Direkt hinter "Automatische Sicht", nicht am Ende hinter dem Überlauf (N2)
        toolbar.insertWidget(self.action_player_here, self.light_button)
        toolbar.insertWidget(self.action_player_here, self.feet_button)
        toolbar.insertWidget(self.action_vision, self.light_area_button)  # Stufe am Werkzeug
        self._install_shortcuts()
        self._corners: list[tuple[float, float]] = []
        self._imprecise = False
        self._watch_model()
        self.refresh_actions()

    # --- Kürzel (B2, E-052) ---

    def _install_shortcuts(self) -> None:
        """Tastenbelegung und Tooltips aus der zentralen Liste. Die Knöpfe selbst tragen
        kein Kürzel: Jedes Kürzel prüft erst den Modus, dann den Zustand seines Knopfs."""
        self.shortcut_actions: dict[str, QAction] = {}
        for shortcut in SHORTCUTS:
            if shortcut.in_view:
                continue  # Esc behandelt die Kartenansicht
            action = QAction(shortcut.description, self)
            action.setShortcuts([QKeySequence(k) for k in shortcut.all_keys])
            action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
            action.triggered.connect(lambda _=False, n=shortcut.name: self.run_shortcut(n))
            self.addAction(action)
            self.shortcut_actions[shortcut.name] = action
        targets: dict[str, list[str]] = {}
        for shortcut in SHORTCUTS:
            if shortcut.target is not None:
                targets.setdefault(shortcut.target, []).extend(shortcut.keys)
        for target, keys in targets.items():
            widget = getattr(self, target)
            base = "Pinselgröße" if target == "brush_size_button" else widget.text()
            widget.setToolTip(f"{base} ({', '.join(display(k) for k in keys)})")

    def mode(self) -> str:
        if self.view.picking:
            return PICK
        if self.view.brushing:
            return BRUSH
        if self.view.tool is not None:
            return self.view.tool.mode
        return NORMAL

    def run_shortcut(self, name: str) -> bool:
        """Führt ein Kürzel aus. False, wenn es im aktuellen Modus gesperrt ist."""
        if self.mode() not in BY_NAME[name].modes:
            return False
        self._shortcut_handlers()[name]()
        return True

    def _shortcut_handlers(self) -> dict[str, Callable[[], object]]:
        def press(action: QAction) -> Callable[[], None]:
            # Gesperrter Knopf = gesperrtes Kürzel
            return lambda: action.trigger() if action.isEnabled() else None

        step = CameraView.ZOOM_STEP
        return {
            "toggle_visibility": press(self.action_toggle),
            "delete": self.delete_pressed,
            "duplicate": self.duplicate_selected,
            "notes": self.notes_selected,
            "move_left": lambda: self.step_selected(-1, 0),
            "move_right": lambda: self.step_selected(1, 0),
            "move_up": lambda: self.step_selected(0, -1),
            "move_down": lambda: self.step_selected(0, 1),
            "brush": press(self.action_brush),
            "brush_smaller": lambda: self.change_brush_size(-1),
            "brush_bigger": lambda: self.change_brush_size(1),
            "undo_fog": self.undo_pressed,
            "redo_fog": self.redo_pressed,
            "walls_draw": press(self.action_walls_draw),
            "walls_select": press(self.action_walls_select),
            "doors": press(self.action_doors),
            "light_areas": press(self.action_light_areas),
            "vision_preview": press(self.action_vision),
            "auto_vision": press(self.action_auto_vision),
            "reveal_all": press(self.action_reveal),
            "cover_all": press(self.action_cover),
            "grid_dm": press(self.action_grid_dm),
            "grid_player": press(self.action_grid_player),
            "calibrate": press(self.action_grid),
            "dm_zoom_in": lambda: self.view.zoom_centered(step),
            "dm_zoom_out": lambda: self.view.zoom_centered(1 / step),
            "player_zoom_in": lambda: self.player_zoom(step),
            "player_zoom_out": lambda: self.player_zoom(1 / step),
            "player_here": press(self.action_player_here),
            "player_all": press(self.action_player_all),
            "player_fullscreen": press(self.action_player_fullscreen),
            "release": press(self.action_release),
            "lock_players": press(self.action_lock_players),
            "save": press(self.action_save),
            "open_map": press(self.action_open),
            "load": press(self.action_load),
            "help": self.show_shortcuts,
        }

    def show_shortcuts(self) -> None:
        """Übersicht aller Kürzel (F1), als Dialog am DM-Fenster, nie auf dem Beamer."""
        ShortcutsDialog(self).exec()

    def player_zoom(self, factor: float) -> None:
        if self.camera is not None:
            self.camera.zoom(factor)

    def change_brush_size(self, direction: int) -> None:
        sizes = sorted(BRUSH_SIZES)
        index = sizes.index(self.brush_size) + direction
        if 0 <= index < len(sizes):
            self.set_brush_size(sizes[index])
            if self.view.brushing:
                self.renderer.hide_brush_preview()  # neue Größe beim nächsten Mauszug

    def step_selected(self, dcol: int, drow: int) -> None:
        """Pfeiltasten (T5): markierte Tokens gemeinsam ein Feld weiter, mit Gleiten.
        Ohne Markierung, ohne Grid oder am Kartenrand passiert nichts."""
        model = self.renderer.model
        grid = model.grid
        ids = self.renderer.selected_ids()
        if grid is None or not ids:
            return
        self.renderer.finish_glide()  # schnelles Nachdrücken: vom Zielfeld aus weiter
        moves = []
        for token_id in ids:
            token = model.tokens[token_id]
            target = model.snapped(
                token.x + dcol * grid.cell_size, token.y + drow * grid.cell_size, token.size_cells
            )
            tx, ty = target
            if not (0 <= tx <= model.map_width and 0 <= ty <= model.map_height):
                return  # die Gruppe bleibt zusammen stehen
            moves.append((token_id, (token.x, token.y), target))
        self.renderer.glide_tokens(moves)

    def duplicate_selected(self) -> None:
        for token_id in self.renderer.selected_ids():
            self.duplicate_token(token_id)

    def notes_selected(self) -> None:
        ids = self.renderer.selected_ids()
        if len(ids) != 1:
            self.statusBar().showMessage("Notiz: genau ein Token markieren.", 4000)
            return
        self.edit_notes(ids[0])

    def _watch_model(self) -> None:
        """Schalter folgen jeder Änderung der aktuellen Szene, egal auf welchem Weg
        (Kalibrieren, Laden, Wiederherstellen). Struktur statt Einzelaufrufe."""
        model = self.renderer.model
        model.subscribe(lambda: self.refresh_actions() if self.renderer.model is model else None)

    def refresh_actions(self) -> None:
        self._update_lock_hint()
        self.action_player_fullscreen.setEnabled(
            self._toggle_player_fullscreen is not None and self._can_player_fullscreen()
        )
        self._update_grid_actions()
        self.action_release.setEnabled(not self.renderer.model.players_released)
        self.action_lock_players.setEnabled(self.renderer.model.players_released)
        has_grid = self.renderer.model.grid is not None
        if not has_grid and self.view.brushing:
            self.stop_brush()
        if not has_grid and self.view.tool is not None:
            self.stop_wall_tool()
        self.action_brush.setEnabled(has_grid)  # Pinsel nur mit Grid (E-045)
        self.action_walls_draw.setEnabled(has_grid)  # Wände nur mit Grid (E-063)
        self.action_walls_select.setEnabled(has_grid)
        self.action_doors.setEnabled(has_grid)
        self.action_light_areas.setEnabled(has_grid)
        if isinstance(self.view.tool, LightAreaTool):
            self.view.tool.check_stale()  # Wände oder Bereiche geändert (M5)
        self._update_wall_hint()
        self._update_vision_hint()
        # Knopf zeigt den Zustand der aktuellen Szene, auch nach Laden (N2 zu 25a)
        self.action_auto_vision.blockSignals(True)
        self.action_auto_vision.setChecked(self.renderer.model.auto_vision)
        self.action_auto_vision.blockSignals(False)
        self._update_light_button()

    def _update_light_button(self) -> None:
        level = self.renderer.model.ambient_light
        self.light_button.setText(f"Licht: {level}")
        for name, action in self.light_actions.items():
            action.setChecked(name == level)
        model = self.renderer.model
        feet = model.feet_per_cell
        # Unbestätigt (Abbrechen im Ladedialog, M3 nach dem Bau, E-114): mit Fragezeichen
        mark = "" if model.feet_per_cell_known else "?"
        self.feet_button.setText(f"Feld: {feet_label(feet)}{mark}")
        for value, action in self.feet_actions.items():
            action.setChecked(value == feet and model.feet_per_cell_known)

    def set_feet_per_cell(self, feet: int) -> None:
        """Fuß pro Gridfeld ändern (E-113). Die Sicht rechnet sofort neu."""
        self.renderer.model.set_feet_per_cell(feet)
        self._update_light_button()

    def set_ambient_light(self, level: str) -> None:
        """Grundhelligkeit ändern (F5). Hinweis, wenn eine Spielerfigur in dieser Stufe
        unbegrenzt sieht (N-e, E-111)."""
        self.renderer.model.set_ambient_light(level)
        self._update_light_button()
        self.hint_unlimited_sight()

    def hint_unlimited_sight(self, prefix: str = "") -> bool:
        """Statuszeile nennt Spielerfiguren, die in der aktuellen Stufe unbegrenzt sehen
        (N-e, E-111). Aufgerufen beim Umschalten, wenn ein Token zur Spielerfigur wird, nach
        dem Dialog der neuen Szene und nach dem Laden (M1 nach dem Bau, E-114), dort hinter
        ``prefix``. Im Hellen sehen alle unbegrenzt, dann kein Hinweis. Rückgabe: gezeigt."""
        model = self.renderer.model
        # Alle wirksamen Stufen: Grundhelligkeit, wo kein Bereich liegt, und jede Stufe in
        # den Lichtbereichen (M-E der Prüfung des Plans 36c)
        found = [
            (level, len(unlimited))
            for level in model.effective_light_levels()
            if (unlimited := model.figures_unlimited_in(level))
        ]
        if not found:
            return False
        if len(found) == 1:
            level, count = found[0]
            hint = (
                f"Licht {level}: {count} Spielerfigur(en) sehen hier unbegrenzt "
                f"(Rechtsklick auf die Figur, Sicht {level})."
            )
        else:  # ein "hier" je Stufe wäre mehrdeutig (N2 der Prüfung nach 36c)
            listed = ", ".join(f"Licht {level} {count}" for level, count in found)
            sights = " bzw. ".join(level for level, _ in found)
            hint = (
                f"Spielerfiguren mit unbegrenzter Sicht je Lichtstufe: {listed} "
                f"(Rechtsklick auf die Figur, Sicht {sights})."
            )
        if prefix:
            self.statusBar().showMessage(f"{prefix} {hint}")
        else:
            self.statusBar().showMessage(hint, 8000)
        return True

    def ask_scene_settings(self) -> tuple[str, int]:
        """Grundhelligkeit und Fuß pro Feld einer neuen Szene in einem Dialog (E-110,
        E-113). Abbrechen, Esc und Kreuz heißen hell und 5 Fuß (N1, M6 zu Plan 31b)."""
        dialog = SceneSettingsDialog(self, NEW_SCENE_TEXT)
        dialog.exec()
        chosen = dialog.chosen()
        dialog.deleteLater()  # am Fenster hängend, sonst bliebe er bis zum Schließen
        return chosen or (LIGHT_BRIGHT, DEFAULT_FEET_PER_CELL)

    def ask_load_settings(self, light: str) -> tuple[str, int] | None:
        """Grundhelligkeit und Fuß pro Feld für eine geladene Szene ohne gespeicherte Fuß
        pro Feld (H1 zu Plan 31b, M4 nach dem Bau), vorbelegt mit der geladenen
        Grundhelligkeit. None bei Abbrechen: der Wert bleibt unbestätigt (M3, E-114)."""
        dialog = SceneSettingsDialog(self, LOAD_TEXT, light)
        dialog.exec()
        chosen = dialog.chosen()
        dialog.deleteLater()
        return chosen

    def _update_vision_hint(self) -> None:
        """Statuszeile nennt Spielerfiguren ohne Sicht und den Grund (E-071 bis E-073).
        Nur wenn sich das Ergebnis ändert, damit andere Meldungen stehen bleiben."""
        vision = self.renderer.model.vision
        if vision is getattr(self, "_hinted_vision", None):
            return
        self._hinted_vision = vision
        figures = getattr(vision, "figures", {}) or {}
        problems = [
            f"{token_id}: {fv.status}"
            for token_id, fv in sorted(figures.items())
            if fv.status not in ("sieht", "versteckt")
        ]
        hidden = sorted(token_id for token_id, fv in figures.items() if fv.status == "versteckt")
        parts = []
        if problems:
            parts.append(f"{VISION_PROBLEM} ({', '.join(problems)}).")
        if hidden:
            # Entscheidung Emil (2026-11-22, Variante a): versteckt keine Sicht, aber Hinweis
            parts.append(f"{HIDDEN_FIGURE} ({', '.join(hidden)}).")
        if parts:
            self.statusBar().showMessage(" ".join(parts), 8000)

    def _update_lock_hint(self) -> None:
        """Gesperrte Szene (E-042): Knopf "Szene zeigen" hervorheben. Deckt der DM dabei
        Fog auf, erinnert die Statuszeile daran, dass die Spieler noch nichts sehen."""
        model = self.renderer.model
        locked = not model.players_released
        button = (
            self.toolbar.widgetForAction(self.action_release) if hasattr(self, "toolbar") else None
        )
        if button is not None:
            button.setStyleSheet(LOCKED_STYLE if locked else "")
        self._set_locked_field(locked)
        fog_state = (id(model), model.fog.version)
        previous = getattr(self, "_seen_fog_state", None)
        self._seen_fog_state = fog_state
        if (
            locked
            and previous is not None
            and previous[0] == fog_state[0]
            and previous[1] != fog_state[1]
            and not model.fog.all_covered
        ):
            self.statusBar().showMessage(LOCKED_HINT, 8000)

    def _set_locked_field(self, locked: bool) -> None:
        """Festes Feld der Statuszeile, solange die Spieler nichts sehen (nach dem Laden und
        nach "Spieler ausblenden", Nachtrag K7)."""
        label = getattr(self, "_locked_field", None)
        if label is None:
            label = QLabel(LOCKED_FIELD)
            label.setStyleSheet("font-weight: bold;")
            label.setToolTip("Erst „Szene zeigen“ blendet das Spielerbild wieder ein.")
            self.statusBar().addPermanentWidget(label)
            self._locked_field = label
        label.setVisible(locked)

    def release_scene(self) -> None:
        """Szene zeigen: Spieler sehen ab jetzt den Stand der Szene (E-042)."""
        self.renderer.model.release_to_players()
        self.refresh_actions()
        self.statusBar().showMessage("Szene für Spieler freigegeben.", 5000)

    def lock_players(self) -> None:
        """Spieler ausblenden (Nachtrag K7): Spielerbild einfarbig bis "Szene zeigen"."""
        self.renderer.model.lock_players()
        self.refresh_actions()
        self.statusBar().showMessage(
            "Spieler ausgeblendet. „Szene zeigen“ blendet wieder ein.", 5000
        )

    def show_scene_state(self, name: str | None, unsaved: bool) -> None:
        title = f"DM – {name}" if name else "DM – neue Szene"
        self.setWindowTitle(title + (" *" if unsaved else ""))

    def _update_grid_actions(self) -> None:
        """Schalter nur nutzbar, wenn die Szene kalibriert ist. Zustand aus der Szene."""
        has_grid = self.renderer.model.grid is not None
        for action, checked in (
            (self.action_grid_dm, self.renderer.grid_shown),
            (self.action_grid_player, self.renderer.model.player_grid_visible),
        ):
            action.blockSignals(True)
            action.setChecked(checked)
            action.blockSignals(False)
            action.setEnabled(has_grid)

    def set_renderer(self, renderer: DmRenderer) -> None:
        """Neue Szene nach Kartenwechsel. Die Kamera wird danach neu eingepasst."""
        if self.view.picking:
            self.view.stop_picking()
            self._corners = []
            self.statusBar().clearMessage()
        if self.view.brushing:
            self.stop_brush()
        if self.view.tool is not None:
            self.stop_wall_tool()
        self.renderer.end_motion()
        self._cancel_pending_door()  # wartende Tür gehört zur alten Szene (E-067)
        # Gehaltener Mausdruck gehört zur alten Szene: nie zum Türklick oder Rahmenziehen in
        # der neuen (B-25 der Analyse)
        self.view.forget_press()
        self.renderer = renderer
        self.view.setScene(renderer.scene)
        renderer.set_vision_preview(self.action_vision.isChecked())
        renderer.set_lights_visible(self.action_lights.isChecked())
        self._watch_model()
        self.refresh_actions()

    # --- Fog-Pinsel (F1, E-044, E-045) ---

    def brush_radius(self) -> float:
        grid = self.renderer.model.grid
        return 0.0 if grid is None else self.brush_size * grid.cell_size / 2

    def set_brush_size(self, size: float) -> None:
        self.brush_size = size
        self.brush_size_actions[size].setChecked(True)
        self.brush_size_button.setText(f"Pinsel: {BRUSH_SIZES[size]}")

    def _brush_toggled(self, on: bool) -> None:
        if on:
            self.start_brush()
        else:
            self.stop_brush()

    def start_brush(self) -> None:
        if self.renderer.model.grid is None:
            self._set_brush_checked(False)
            return
        if self.view.picking:
            self.view.stop_picking()
            self._corners = []
        if self.view.tool is not None:
            self.stop_wall_tool()
        self.renderer.end_motion()  # Moduswechsel beendet Ziehen und Gleiten (E-067)
        self._last_dab = None
        self.view.start_brushing(self._on_brush_stroke, self._on_brush_hover, self.stop_brush)
        self.view._on_stroke_end = self._on_brush_stroke_end
        self._set_brush_checked(True)
        self.statusBar().showMessage(BRUSH_HINT)

    def stop_brush(self) -> None:
        if self.view.brushing:
            self.view.stop_brushing()
        self.view._on_stroke_end = None
        self.renderer.model.end_fog_step()
        self.renderer.hide_brush_preview()
        self._last_dab = None
        self._set_brush_checked(False)
        if self.statusBar().currentMessage() == BRUSH_HINT:
            self.statusBar().clearMessage()

    def _set_brush_checked(self, checked: bool) -> None:
        self.action_brush.blockSignals(True)
        self.action_brush.setChecked(checked)
        self.action_brush.blockSignals(False)

    def _on_brush_hover(self, x: float, y: float, cover: bool) -> None:
        self.renderer.show_brush_preview(x, y, self.brush_radius(), cover)

    def _on_brush_stroke_end(self) -> None:
        self.renderer.model.end_fog_step()
        self._axis_origin = None
        self._axis = None

    def _on_brush_stroke(
        self, x: float, y: float, cover: bool, start: bool, axis_lock: bool = False
    ) -> None:
        """Ein Strichpunkt. Zwischen zwei Punkten wird lückenlos aufgefüllt.

        Ein ganzer Strich ist ein Schritt für Rückgängig (F7). Mit Strg wird der Strich
        auf waagerecht oder senkrecht gesperrt (Nachtrag F1).
        """
        radius = self.brush_radius()
        if radius <= 0:
            return
        if start:
            self.renderer.model.begin_fog_step()
            self._axis_origin = (x, y)
            self._axis = None
        x, y = self._apply_axis_lock(x, y, axis_lock)
        points = [(x, y)]
        if not start and self._last_dab is not None:
            lx, ly = self._last_dab
            distance = math.hypot(x - lx, y - ly)
            steps = max(1, math.ceil(distance / (radius / 2)))
            points = [
                (lx + (x - lx) * i / steps, ly + (y - ly) * i / steps) for i in range(1, steps + 1)
            ]
        # Alle Tupfer dieser Mausbewegung als eine Änderung: ein Neuzeichnen statt vieler
        self.renderer.model.paint_circles(points, radius, reveal=not cover)
        self._last_dab = (x, y)
        self.renderer.show_brush_preview(x, y, radius, cover)

    def _apply_axis_lock(self, x: float, y: float, axis_lock: bool) -> tuple[float, float]:
        """Strg-Sperre: Achse nach AXIS_LOCK_DISTANCE_PX Mausweg festlegen, die andere
        Koordinate bleibt die des Punkts, an dem die Sperre begann."""
        if not axis_lock:
            self._axis_origin = None
            self._axis = None
            return (x, y)
        if self._axis_origin is None:
            self._axis_origin = self._last_dab or (x, y)
        ox, oy = self._axis_origin
        if self._axis is None:
            threshold = AXIS_LOCK_DISTANCE_PX / max(self.view.zoom(), 1e-6)
            if max(abs(x - ox), abs(y - oy)) < threshold:
                return (ox, oy)  # Richtung noch offen
            self._axis = "x" if abs(x - ox) >= abs(y - oy) else "y"
        return (x, oy) if self._axis == "x" else (ox, y)

    # --- Spieler-Kamera (B2) und Vollbild (B1) ---

    def player_here(self) -> None:
        """Spieler-Ausschnitt auf die Mitte der DM-Ansicht (Hinweis, Prüfbefund N1)."""
        if self.camera is None:
            return
        center = self.view.mapToScene(self.view.viewport().rect().center())
        self.camera.center_on(center.x(), center.y())
        self.statusBar().showMessage(
            "Spieler-Ausschnitt verschoben. Die Spieler sehen die Bewegung.", 4000
        )

    def player_show_all(self) -> None:
        if self.camera is not None:
            self.camera.show_all()

    def player_fullscreen(self) -> None:
        if self._toggle_player_fullscreen is None:
            return
        if not self._toggle_player_fullscreen():
            self.statusBar().showMessage("Kein zweiter Bildschirm gefunden.", 4000)
        self.refresh_actions()

    # --- Anzeige-Profile (B3) ---

    def _update_display_action(self) -> None:
        self.action_display.setText(f"Anzeige: {self.display_profiles.active} …")
        self.action_display.setToolTip("Anzeige des Spielerfensters einstellen")

    def set_display_profiles(self, profiles: DisplayProfiles) -> None:
        self.display_profiles = profiles
        self._update_display_action()

    def edit_display(self) -> None:
        """Dialog am DM-Fenster. Vorschau sofort, gespeichert wird nur bei OK."""
        dialog = DisplayDialog(self, self.display_profiles, self._on_display_preview)
        if not self.run_display_dialog(dialog):
            return  # Abbrechen hat den alten Stand schon wiederhergestellt
        # Die Spieler sehen die neuen Werte schon, der Knopf zeigt sie auch bei Fehlern
        self.set_display_profiles(dialog.profiles)
        if self._on_display_save(dialog.profiles):
            self.statusBar().showMessage(
                f"Anzeige gespeichert, aktiv: {dialog.profiles.active}.", 5000
            )

    # --- Sicherung (S1) ---

    def run_backup(self) -> bool:
        """Sicherung jetzt. Erfolg in der Statuszeile, Fehler als Meldung."""
        if self._on_backup is None:
            return False
        self.statusBar().showMessage("Sicherung läuft …")
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            error = self._on_backup()
        finally:
            QApplication.restoreOverrideCursor()
        if error:
            self.statusBar().clearMessage()
            self.show_error("Sicherung", error)
            return False
        self.statusBar().showMessage("Sicherung erstellt.", 5000)
        return True

    def ask_backup(self) -> bool:
        """Beim Schließen: Sicherung erstellen? Standard ist "Ja"."""
        answer = QMessageBox.question(
            self,
            "Sicherung",
            "Vor dem Beenden eine Sicherung nach OneDrive erstellen?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        return answer == QMessageBox.StandardButton.Yes

    def run_display_dialog(self, dialog: DisplayDialog) -> bool:
        """In Tests ersetzbar. True bei OK."""
        return dialog.exec() == QDialog.DialogCode.Accepted

    # --- Wand-Editor (W1b, E-068, E-069) ---

    # --- Lichtbereiche (F6, Einheit 36b, E-132 bis E-135) ---

    def _light_area_toggled(self, on: bool) -> None:
        if on:
            self.start_light_area_tool()
        elif isinstance(self.view.tool, LightAreaTool):
            self.stop_wall_tool()

    def start_light_area_tool(self) -> None:
        if self.renderer.model.grid is None:
            self._set_wall_checked()
            return
        if self.view.brushing:
            self.stop_brush()
        if self.view.picking:
            self.view.stop_picking()
            self._corners = []
        if self.view.tool is not None:
            self.view.stop_tool()
            self.renderer.clear_wall_edit()
            self.renderer.set_open_ends_visible(False)
        self.renderer.end_motion()  # Moduswechsel beendet Ziehen und Gleiten (E-067)
        tool = LightAreaTool(
            self.renderer, self.light_area_level, self.ask_large_area, self._light_area_applied
        )
        self.view.start_tool(tool, self.stop_wall_tool)
        self._set_wall_checked()
        self.statusBar().showMessage(tool.hint)

    def set_light_area_level(self, level: str | None) -> None:
        """Stufe des Werkzeugs: hell, dämmrig, dunkel oder None (Grundhelligkeit)."""
        self.light_area_level = level
        self._update_light_area_button()
        tool = self.view.tool
        if isinstance(tool, LightAreaTool):
            tool.set_level(level)
            self.statusBar().showMessage(tool.hint)

    def _update_light_area_button(self) -> None:
        label = dict(LIGHT_AREA_CHOICES)[self.light_area_level]
        self.light_area_button.setText(f"Stufe: {label}")
        for level, action in self.light_area_level_actions.items():
            action.setChecked(level == self.light_area_level)

    def ask_large_area(self) -> bool:
        """Füllt die Vorschau fast die ganze Karte, fragt der zweite Klick nach (N8)."""
        answer = QMessageBox.question(
            self,
            "Lichtbereich",
            "Der Bereich füllt fast die ganze Karte. Vermutlich hat eine Wand eine Lücke. "
            "Trotzdem übernehmen?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return answer == QMessageBox.StandardButton.Yes

    def _light_area_applied(self, level: str | None) -> None:
        label = dict(LIGHT_AREA_CHOICES)[level]
        text = f"Lichtbereich übernommen ({label}). Strg+Z nimmt zurück."
        if not self.renderer.model.auto_vision:
            text += " Er wirkt nur bei eingeschalteter automatischer Sicht."
        # Sichtweiten stehen ab Werk auf unbegrenzt (E-109): Hinweis, damit ein dunkler
        # Bereich nicht scheinbar wirkungslos bleibt (M2, M-E)
        if not self.hint_unlimited_sight(prefix=text):
            self.statusBar().showMessage(text, 8000)

    def _wall_toggled(self, mode: str, on: bool) -> None:
        if on:
            self.start_wall_tool(mode)
        elif self.view.tool is not None and self.view.tool.mode == mode:
            self.stop_wall_tool()

    def start_wall_tool(self, mode: str) -> None:
        model = self.renderer.model
        if model.grid is None or (
            mode == WALL_DRAW and not model.keeps_format3 and not self.ask_format3()
        ):
            self._set_wall_checked()
            return
        if self.view.brushing:
            self.stop_brush()
        if self.view.picking:
            self.view.stop_picking()
            self._corners = []
        if self.view.tool is not None:
            self.view.stop_tool()
            self.renderer.clear_wall_edit()
        self.renderer.end_motion()  # Moduswechsel beendet Ziehen und Gleiten (E-067)
        self._cancel_pending_door()  # im Werkzeug kann die Tür zur Wand werden (N2 zu 25b)
        tool = WallTool(self.renderer, mode)
        self.view.start_tool(tool, self.stop_wall_tool)
        self.renderer.set_open_ends_visible(True)  # offene Enden nur im Werkzeug (E-071)
        self._set_wall_checked()
        self._shown_wall_count = None
        self._update_wall_hint()

    def wall_hint(self) -> str:
        """Bedienung des Werkzeugs und Zahl der Wandstücke, ab WALL_LIMIT mit Warnung (E-074)."""
        tool = self.view.tool
        count = len(self.renderer.model.walls)
        text = f"{tool.hint} Wandstücke: {count}."
        if count > WALL_LIMIT:
            text += f" {WALL_LIMIT_WARNING}"
        return text

    def _update_wall_hint(self) -> None:
        """Statuszeile im Wand-Werkzeug nachführen, wenn sich die Zahl der Stücke ändert."""
        if self.view.tool is None or isinstance(self.view.tool, LightAreaTool):
            return
        count = len(self.renderer.model.walls)
        if count == getattr(self, "_shown_wall_count", None):
            return
        self._shown_wall_count = count
        self.statusBar().showMessage(self.wall_hint())

    def stop_wall_tool(self) -> None:
        hint = self.view.tool.hint if self.view.tool is not None else None
        self.view.stop_tool()
        self.renderer.clear_wall_edit()
        self.renderer.set_open_ends_visible(False)
        self._set_wall_checked()
        self._shown_wall_count = None
        if hint is not None and self.statusBar().currentMessage().startswith(hint):
            self.statusBar().clearMessage()

    def _set_wall_checked(self) -> None:
        """Knöpfe aller Werkzeuge mit Karte (Wände, Türen, Lichtbereich) folgen dem Modus."""
        mode = self.view.tool.mode if self.view.tool is not None else None
        for action, own in (
            (self.action_walls_draw, WALL_DRAW),
            (self.action_walls_select, WALL_SELECT),
            (self.action_doors, DOOR_PLACE),
            (self.action_light_areas, LIGHT_AREA),
        ):
            action.blockSignals(True)
            action.setChecked(mode == own)
            action.blockSignals(False)

    def door_clicked(self, x: float, y: float, px: float) -> bool:
        """Klick im normalen Modus auf eine Tür öffnet oder schließt sie (W3)."""
        door = self.renderer.door_at(x, y, DOOR_HIT_PX * px)
        if door is None:
            return False
        self.toggle_door(door)
        return True

    def toggle_door(self, door_id: str) -> None:
        """Tür umschalten (W3, 25b, E-067 M-B). Schließen wirkt sofort. Öffnen erst nach
        der Doppelklick-Zeit des Systems, ein zweiter Klick davor bricht ab: So schreibt ein
        versehentlicher Doppelklick weder Sicht noch Gedächtnis."""
        model = self.renderer.model
        self.renderer.finish_glide()  # ein laufendes Gleiten endet zuerst
        if self._door_blocked == (model, door_id) and time.monotonic() < self._door_block_until:
            return  # zweiter Klick eines Doppelklicks nach Schließen oder Abbruch (M1, N3)
        pending = self._pending_door
        if pending is not None and pending == (model, door_id):
            self._cancel_pending_door()
            self._block_door(model, door_id)
            self.statusBar().showMessage("Tür bleibt zu.", 3000)
            return
        if pending is not None:
            # Klick auf eine andere Tür ist kein Doppelklick: die wartende sofort öffnen (M3)
            self._door_timer.stop()
            self._open_pending_door()
        if model.walls[door_id].open:
            model.toggle_door(door_id)
            self._block_door(model, door_id)
            self.statusBar().showMessage("Tür geschlossen.", 3000)
            return
        self._pending_door = (model, door_id)
        self._door_timer.start(max(1, QApplication.doubleClickInterval()))
        self.statusBar().showMessage("Tür öffnet …", 3000)

    def _open_pending_door(self) -> None:
        pending, self._pending_door = self._pending_door, None
        if pending is None:
            return
        model, door_id = pending
        # Nur für genau diese Szene (Timer gehört zur Szene, E-067)
        if model is not self.renderer.model or door_id not in model.walls:
            return
        door = model.walls[door_id]
        if door.is_door and not door.open:  # in der Wartezeit zur Wand gemacht (N2)
            model.toggle_door(door_id)
            self.statusBar().showMessage("Tür geöffnet.", 3000)

    def _cancel_pending_door(self) -> None:
        self._door_timer.stop()
        self._pending_door = None

    def _block_door(self, model, door_id: str) -> None:
        """Dieselbe Tür nimmt für die Doppelklick-Zeit keinen Klick an (M1, N3 zu 25b)."""
        self._door_blocked = (model, door_id)
        self._door_block_until = time.monotonic() + QApplication.doubleClickInterval() / 1000

    def set_door(self, door_id: str, open_: bool) -> None:
        """Rechtsklick-Menü: Zustand sofort setzen, ohne Wartezeit. Ein Menüpunkt ist kein
        versehentlicher Doppelklick (Prüfbefund M2 zu 25b)."""
        model = self.renderer.model
        self.renderer.finish_glide()
        if self._pending_door == (model, door_id):
            self._cancel_pending_door()
        door = model.walls.get(door_id)
        if door is None or not door.is_door or door.open == open_:
            return
        model.toggle_door(door_id)
        self.statusBar().showMessage("Tür geöffnet." if open_ else "Tür geschlossen.", 3000)

    def _door_near(self, x: float, y: float) -> str | None:
        return self.renderer.door_at(x, y, DOOR_HIT_PX / max(self.view.zoom(), 1e-6))

    def _add_door_action(self, menu: QMenu, door_id: str | None) -> None:
        """Rechtsklick-Menü: Tür umschalten, auch wenn ein Token sie verdeckt (W3)."""
        if door_id is None:
            return
        is_open = self.renderer.model.walls[door_id].open
        action = menu.addAction("Tür schließen" if is_open else "Tür öffnen")
        # Der angezeigte Zustand gilt, auch wenn die Tür inzwischen umgeschaltet hat (M2)
        action.triggered.connect(lambda: self.set_door(door_id, not is_open))
        menu.addSeparator()

    def _auto_vision_toggled(self, on: bool) -> None:
        model = self.renderer.model
        message = AUTO_VISION_ON
        if not on:
            # Ein offener Pinselstrich endet vor der Abfrage: Der Dialog schluckt sonst das
            # Loslassen, und das Vergessen landet im Strich (Prüfbefund N1 zu 27b)
            self.view.end_stroke()
            answer = self.ask_auto_vision_off()
            if answer not in (OFF_ONLY, OFF_FORGET):
                self.refresh_actions()  # Knopf zurück auf an
                return
            message = AUTO_VISION_OFF
            # Erst vergessen (Sicht noch an), dann ausschalten (E-066, 27b). Meldung nur bei
            # echter Änderung (Prüfbefund N3)
            if answer == OFF_FORGET and model.forget_explored():
                message = AUTO_VISION_FORGOT if model.fog.all_covered else AUTO_VISION_FORGET
        if on and not model.keeps_format3 and not self.ask_format3():
            self.refresh_actions()  # Knopf zurück auf aus (Format-3-Frage, E-065)
            return
        model.set_auto_vision(on)
        self.refresh_actions()
        self.statusBar().showMessage(message, 8000)

    def ask_auto_vision_off(self) -> str | None:
        """Ausschalten sperrt das Spielerbild (E-064), Hinweis aus E-065 (M3). Drei Wahlen
        (E-066, 27b): nur ausschalten, ausschalten und Erkundetes vergessen, Abbrechen
        (Standard). Rückgabe OFF_ONLY, OFF_FORGET oder None."""
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle("Automatische Sicht ausschalten")
        box.setText(AUTO_VISION_OFF_QUESTION)
        off = box.addButton("Ausschalten", QMessageBox.ButtonRole.AcceptRole)
        forget = box.addButton("Ausschalten und vergessen", QMessageBox.ButtonRole.DestructiveRole)
        cancel = box.addButton("Abbrechen", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        box.setEscapeButton(cancel)
        box.exec()
        clicked = box.clickedButton()
        if clicked is off:
            return OFF_ONLY
        if clicked is forget:
            return OFF_FORGET
        return None

    def set_player_figure(self, token_id: str, on: bool) -> bool:
        """Spielerfigur markieren (F2b). In einer Szene im Format 2 vorher fragen (E-065)."""
        model = self.renderer.model
        if on and not model.keeps_format3 and not self.ask_format3():
            return False
        model.set_gives_vision(token_id, on)
        if on:
            self.hint_unlimited_sight()  # M1 nach dem Bau (E-114)
        return True

    def ask_format3(self) -> bool:
        """Erste Wand in einer Szene im Format 2 (E-065). Standard ist "Abbrechen"."""
        answer = QMessageBox.question(
            self,
            "Wände zeichnen",
            FORMAT3_QUESTION,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        return answer == QMessageBox.StandardButton.Yes

    def delete_pressed(self) -> None:
        """Entf: im Wand-Auswählen die gewählte Wand, sonst die markierten Tokens."""
        if self.mode() == WALL_SELECT:
            if self.view.tool is not None and self.view.tool.delete_selected():
                self.statusBar().showMessage("Wand gelöscht (Strg+Z nimmt zurück).", 4000)
            return
        self.delete_selected()

    def undo_pressed(self) -> None:
        """Strg+Z: im Wand-Werkzeug Wände, im Lichtbereich zuerst die Vorschau, dann die
        letzte Füllung, nie den Fog (M3, E-134), sonst Fog (F7 unverändert, E-064)."""
        if self.mode() == LIGHT_AREA:
            tool = self.view.tool
            if tool is not None and tool.finish():
                return
            if self.renderer.model.undo_light_area():
                # Zurückgenommen kann eine dunkle Stufe wiederkommen: Hinweis neu prüfen (N2)
                text = "Lichtbereich: Schritt zurückgenommen."
                if not self.hint_unlimited_sight(prefix=text):
                    self.statusBar().showMessage(text, 4000)
            return
        if self.mode() in WALL_MODES:
            tool = self.view.tool
            if tool is not None:
                tool.finish()
            if self.renderer.model.undo_walls():
                self.statusBar().showMessage("Wände: Schritt zurückgenommen.", 4000)
            return
        self.undo_fog()

    def redo_pressed(self) -> None:
        if self.mode() == LIGHT_AREA:
            return  # Strg+Y ohne Wirkung im Lichtbereich, nie am Fog (M3, E-134)
        if self.mode() in WALL_MODES:
            if self.renderer.model.redo_walls():
                self.statusBar().showMessage("Wände: Schritt wiederhergestellt.", 4000)
            return
        self.redo_fog()

    # --- Rückgängig für Fog (F7) ---

    def undo_fog(self) -> None:
        if self.renderer.model.undo_fog():
            self.statusBar().showMessage(
                "Fog: Schritt zurückgenommen (Strg+Y stellt wieder her).", 4000
            )

    def redo_fog(self) -> None:
        if self.renderer.model.redo_fog():
            self.statusBar().showMessage("Fog: Schritt wiederhergestellt.", 4000)

    # --- Grid-Kalibrierung (K3) ---

    def start_calibration(self) -> None:
        if self.view.brushing:
            self.stop_brush()
        if self.view.tool is not None:
            self.stop_wall_tool()
        self.renderer.end_motion()  # Moduswechsel beendet Ziehen und Gleiten (E-067)
        self._corners = []
        self._imprecise = False
        self.view.start_picking(self._on_corner, self._on_calibration_cancelled)
        self.statusBar().showMessage(
            "Grid: Klicke eine Rasterecke oben links. Tipp: vorher hineinzoomen, "
            "Ecken weit auseinander wählen. Esc bricht ab."
        )

    def _on_calibration_cancelled(self) -> None:
        self._corners = []
        self.statusBar().showMessage("Grid-Kalibrierung abgebrochen.", 5000)

    def _on_corner(self, x: float, y: float) -> None:
        if self._corners:
            fx, fy = self._corners[0]
            near = CORNER_MIN_PX / max(self.view.zoom(), 1e-6)
            if math.hypot(x - fx, y - fy) < near:
                # Doppelklick an einer Stelle: zweite Ecke ignorieren (Prüfbefund N2 zu 27a)
                self.statusBar().showMessage(CORNER_TOO_CLOSE)
                return
        self._corners.append((x, y))
        if self.view.zoom() < PRECISE_ZOOM:
            self._imprecise = True
        if len(self._corners) == 1:
            text = "Grid: Klicke eine Rasterecke unten rechts. Esc bricht ab."
            if self._imprecise:
                text += f" {ZOOM_HINT}"
            self.statusBar().showMessage(text)
            return
        self.view.stop_picking()
        a, b = self._corners
        self._corners = []
        cells_x = self.ask_cells_x()
        if cells_x is None:
            self._on_calibration_cancelled()
            return
        try:
            calibration = grid_from_corners(a, b, cells_x)
        except ValueError as error:
            self.statusBar().showMessage(f"Grid nicht gesetzt: {error}", 8000)
            return
        self.renderer.model.set_grid(calibration.grid)
        # Nach dem Kalibrieren nur das DM-Grid einschalten, zur Kontrolle
        self.renderer.set_grid_visible(True)
        self.refresh_actions()  # auch den Pinsel-Schalter (Fehler im Praxischeck 7b2)
        text = (
            f"Grid gesetzt: {calibration.grid.cell_size:.1f} px pro Feld, "
            f"{calibration.cells_x} × {calibration.cells_y} Felder zwischen den Ecken."
        )
        if calibration.steep:
            text += f" {STEEP_CORNERS}"
        if calibration.is_suspicious:
            text += (
                f" Achtung: waagerecht und senkrecht weichen um "
                f"{calibration.deviation:.1%} ab. Ecken oder Feldzahl prüfen."
            )
        if self._imprecise:
            text += f" {ZOOM_HINT}"
        if self.renderer.model.walls:
            text += f" {RECALIBRATED_WITH_WALLS}"
        self.statusBar().showMessage(text)

    def ask_cells_x(self) -> int | None:
        value, ok = QInputDialog.getInt(
            self,
            "Grid kalibrieren",
            "Wie viele Felder liegen waagerecht zwischen den Ecken?",
            10,
            1,
            1000,
        )
        return value if ok else None

    def choose_map(self) -> None:
        if self._on_open_map is None:
            return
        start = str(self._start_dir) if self._start_dir else ""
        path, _ = QFileDialog.getOpenFileName(self, "Karte öffnen", start, self._filter)
        if not path:
            return  # Abbruch im Dialog: keine Abfrage
        if not self.confirm_map_file(Path(path)):
            return
        # Die Abfrage bei ungespeicherten Änderungen macht der Wechsel selbst (Plan 40b)
        self._on_open_map(Path(path))

    def confirm_map_file(self, path: Path) -> bool:
        """Warnung bei DM-Fassungen (Nachtrag K1). True, wenn geöffnet werden darf."""
        if not self._is_dm_version(path):
            return True
        return self.ask_open_dm_version(path.name)

    # --- Dialoge (in Tests ersetzbar) ---

    def ask_open_dm_version(self, name: str) -> bool:
        """Standard ist "Abbrechen"."""
        return ask_open_dm_version(self, name)

    def ask_unsaved(self) -> UnsavedChoice:
        """Speichern / Verwerfen / Abbrechen. Standard ist Abbrechen."""
        box = QMessageBox(self)
        box.setWindowTitle("Ungespeicherte Änderungen")
        box.setText("Die Szene hat ungespeicherte Änderungen. Fog und Tokens gehen sonst verloren.")
        save = box.addButton("Speichern", QMessageBox.ButtonRole.AcceptRole)
        discard = box.addButton("Verwerfen", QMessageBox.ButtonRole.DestructiveRole)
        cancel = box.addButton("Abbrechen", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        box.setEscapeButton(cancel)
        box.exec()
        clicked = box.clickedButton()
        if clicked is save:
            return UnsavedChoice.SAVE
        if clicked is discard:
            return UnsavedChoice.DISCARD
        return UnsavedChoice.CANCEL

    def ask_restore(self, when: str, name: str | None) -> bool:
        """Automatische Sicherung wiederherstellen? Standard ist "Ja", auch Esc und das
        Schließkreuz heißen "Ja": nur ein ausdrückliches Nein verwirft (E-153)."""
        if name is None:
            text = f"Es gibt eine ungespeicherte Szene von {when}. Wiederherstellen?"
        else:
            text = (
                f"Für „{name}“ gibt es eine automatische Sicherung von {when}, "
                "neuer als die Speicherung. Wiederherstellen?"
            )
        box = QMessageBox(
            QMessageBox.Icon.Question,
            "Automatische Sicherung",
            text,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            self,
        )
        box.setTextFormat(Qt.TextFormat.PlainText)  # Szenenname als Text (N6 der Prüfung zu 45)
        box.setDefaultButton(QMessageBox.StandardButton.Yes)
        box.setEscapeButton(QMessageBox.StandardButton.Yes)
        answer = box.exec()
        box.deleteLater()
        return answer == QMessageBox.StandardButton.Yes

    def set_backup_warning(self, text: str | None) -> None:
        """Festes Feld der Statuszeile (E-155): andere Meldungen überschreiben es nicht."""
        label = getattr(self, "_backup_warning", None)
        if label is None:
            label = QLabel()
            label.setStyleSheet("color: #b00020; font-weight: bold;")
            self.statusBar().addPermanentWidget(label)
            self._backup_warning = label
        label.setText(text or "")
        label.setVisible(bool(text))

    def set_error_count(self, count: int) -> None:
        """Festes rotes Feld der Statuszeile für den Fehlerfang (B4): "Fehler: n"."""
        label = getattr(self, "_error_count", None)
        if label is None:
            label = QLabel()
            label.setStyleSheet("color: #b00020; font-weight: bold;")
            label.setToolTip("Details in protokoll/fehler.log")
            self.statusBar().addPermanentWidget(label)
            self._error_count = label
        label.setText(f"Fehler: {count}" if count else "")
        label.setVisible(count > 0)

    @property
    def backup_warning(self) -> str:
        label = getattr(self, "_backup_warning", None)
        return label.text() if label is not None and not label.isHidden() else ""

    def ask_template_name(self, suggestion: str) -> str | None:
        """Name der Vorlage (T4). Abbrechen: None."""
        name, ok = QInputDialog.getText(
            self, "In Token-Bibliothek speichern", "Name der Vorlage:", text=suggestion
        )
        return name if ok else None

    def confirm_replace_template(self, name: str) -> bool:
        return ask_yes_no(
            self,
            "In Token-Bibliothek speichern",
            f"Eine Vorlage „{name}“ gibt es schon. Ersetzen?",
        )

    def ask_light_template_name(self, suggestion: str) -> str | None:
        """Name einer Lichtvorlage (F6, E-123). Abbrechen: None."""
        name, ok = QInputDialog.getText(
            self, "In Lichtbibliothek speichern", "Name der Vorlage:", text=suggestion
        )
        return name if ok else None

    def confirm_replace_light_template(self, name: str) -> bool:
        return ask_yes_no(
            self,
            "In Lichtbibliothek speichern",
            f"Eine Lichtvorlage „{name}“ gibt es schon. Ersetzen?",
        )

    def manage_light_library(
        self,
        templates: Callable[[], list[LightTemplate]],
        put: Callable[[str | None, TemplateInput], str | None],
        remove: Callable[[str], str | None],
    ) -> None:
        dialog = LightLibraryDialog(self, templates, put, remove)
        dialog.exec()
        dialog.deleteLater()  # abräumen wie der Dialog der Token-Bibliothek (E-115)

    def manage_library(
        self,
        names: Callable[[], list[str]],
        rename: Callable[[str, str], str | None],
        remove: Callable[[str], str | None],
    ) -> None:
        dialog = LibraryDialog(self, names, rename, remove)
        dialog.exec()
        # Blieb am Fenster hängend bis zum Programmende (Einheit 32, Gegenprobe). Die anderen
        # Dialoge gibt PySide selbst frei, sobald kein Verweis mehr besteht (gemessen)
        dialog.deleteLater()

    def ask_scene_name(self, suggestion: str) -> str | None:
        name, ok = QInputDialog.getText(self, "Speichern unter", "Name der Szene:", text=suggestion)
        return name if ok else None

    def confirm_overwrite(self, name: str) -> bool:
        return ask_yes_no(
            self,
            "Speichern unter",
            f"Eine Szene „{name}“ gibt es schon. Überschreiben?",
        )

    def ask_scene_for_map(self, names: list[str]) -> str | None:
        """Szene zur Karte laden oder neu beginnen (Nachtrag K7).

        Rückgabe: Szenenname, NEW_SCENE für "Neu beginnen" oder None bei Abbruch.
        Die zuletzt gespeicherte Szene ist vorausgewählt.
        """
        items = [NEW_SCENE_LABEL, *names]
        choice, ok = QInputDialog.getItem(
            self,
            "Gespeicherte Szenen",
            "Zu dieser Karte gibt es gespeicherte Szenen:",
            items,
            1,
            False,
        )
        if not ok:
            return None
        return NEW_SCENE if choice == NEW_SCENE_LABEL else choice

    def choose_scene(self, names: list[str]) -> str | None:
        name, ok = QInputDialog.getItem(self, "Szene laden", "Szene:", names, 0, False)
        return name if ok else None

    def ask_token_image(self, start_dir: Path) -> Path | None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Token-Bild wählen", str(start_dir), self._filter
        )
        return Path(path) if path else None

    def ask_map_location(self, missing_name: str) -> Path | None:
        start = str(self._start_dir) if self._start_dir else ""
        path, _ = QFileDialog.getOpenFileName(
            self, f"Karte nicht gefunden: {missing_name} – neuen Ort wählen", start, self._filter
        )
        return Path(path) if path else None

    def show_error(self, title: str, message: str) -> None:
        show_message(self, title, message)

    def show_warning(self, title: str, message: str) -> None:
        show_message(self, title, message, warning=False)

    # --- Tokens (T3, T2) ---

    def _show_context_menu(
        self, x: float, y: float, token_id: str | None, event: QContextMenuEvent
    ) -> None:
        menu = self.context_menu(x, y, token_id)
        menu.exec(event.globalPos())  # der gewählte Eintrag löst noch während exec aus
        # Abräumen: am Fenster hängend blieb jedes Menü (etwa 160 KB) bis zum Programmende
        # (Langfassung des Dauertests mit Sicht, 2026-11-27)
        menu.deleteLater()

    def context_menu(self, x: float, y: float, token_id: str | None) -> QMenu:
        """Menü für Token, Lichtsymbol oder Karte, oben "Tür öffnen/schließen", wenn eine Tür
        nah ist. Das Token hat Vorrang vor einem Lichtsymbol darunter (E-118), dessen
        Einträge stehen dann im Token-Menü (E-119)."""
        door = self._door_near(x, y)
        if token_id:
            return self.token_menu(token_id, door, x, y)
        light_id = self.renderer.light_at(x, y)
        if light_id is not None:
            return self.light_menu(light_id, door)
        return self.map_menu(x, y, door)

    # --- Lichtquellen (F6, E-116 bis E-119) ---

    def light_menu(self, light_id: str, door_id: str | None = None) -> QMenu:
        """Rechtsklick auf ein Lichtsymbol: An/Aus, Werte, Löschen. Liegt es auf einer Tür,
        oben "Tür öffnen/schließen" wie im Token-Menü (N1 der Prüfung nach dem Bau 33)."""
        menu = QMenu(self)
        self._add_door_action(menu, door_id)
        self._fill_light_actions(menu, light_id, "Löschen")
        return menu

    def drop_light(self, light_id: str) -> None:
        """ "Licht ablegen" (E-117). Trug ein für Spieler verstecktes Token das Licht, leuchtet
        es danach für die Spieler: Hinweis (M1 der Prüfung nach dem Bau 33)."""
        model = self.renderer.model
        light = model.lights[light_id]
        carrier = model.tokens.get(light.token_id) if light.token_id else None
        model.drop_light(light_id)
        if carrier is not None and not carrier.visible_to_players and light.on:
            self.statusBar().showMessage(
                "Licht abgelegt. Es wirkt jetzt für die Spieler, der Träger war versteckt.", 8000
            )

    def _fill_light_actions(self, menu: QMenu, light_id: str, remove_label: str) -> None:
        model = self.renderer.model
        light = model.lights[light_id]
        switch = menu.addAction("Licht an")
        switch.setCheckable(True)
        switch.setChecked(light.on)
        switch.triggered.connect(lambda checked: model.set_light_on(light_id, checked))
        values = menu.addAction("Lichtwerte …")
        values.triggered.connect(lambda: self.edit_light_values(light_id))
        remove = menu.addAction(remove_label)
        remove.triggered.connect(lambda: model.remove_light(light_id))
        # In die Lichtbibliothek (E-123), an jeder Stelle mit Lichteinträgen (N6), gesperrt
        # ausgegraut mit Grund im Tooltip
        to_library = menu.addAction("In Lichtbibliothek speichern …")
        problem = self._light_library_problem()
        save = self._on_save_light_template
        to_library.setEnabled(save is not None and problem is None)
        if problem is not None:
            to_library.setToolTip(text_tooltip(problem))  # Grund als Text (N2 nach 34, N6 zu 45)
            menu.setToolTipsVisible(True)
        if save is not None:
            to_library.triggered.connect(lambda: save(light_id))

    def _add_light_templates(self, menu: QMenu, choose: Callable[[LightTemplate], None]) -> None:
        """Vorlagen als Einträge "Name (hell / dämmrig Fuß)", alphabetisch. Ohne geladene
        Vorlage die Vorgaben (H2, E-125). Gesperrt: ausgegrauter Eintrag mit Grund."""
        for template in menu_templates(self._light_templates()):
            label = f"{menu_text(template.name)} ({template.bright} / {template.dim} Fuß)"
            action = menu.addAction(label)
            action.triggered.connect(lambda _=False, t=template: choose(t))
        problem = self._light_library_problem()
        if problem is not None:
            locked = menu.addAction("Lichtbibliothek gesperrt")
            locked.setEnabled(False)
            locked.setToolTip(text_tooltip(problem))
            menu.setToolTipsVisible(True)

    def _add_light_section(self, menu: QMenu, token_id: str, x, y) -> None:
        """Licht im Token-Menü: tragen, und für ein getragenes Licht An/Aus, Werte, Ablegen,
        Abnehmen. Dazu die freien Lichter unter dem Mauszeiger (E-119)."""
        model = self.renderer.model
        carry = menu.addMenu("Licht tragen")
        self._add_light_templates(
            carry, lambda t: self.carry_light(token_id, t.kind, t.bright, t.dim, t.name)
        )
        carried = model.carried_light(token_id)
        if carried is not None:
            self._fill_light_actions(menu, carried.id, "Licht abnehmen")
            drop = menu.addAction("Licht ablegen")
            drop.triggered.connect(lambda: self.drop_light(carried.id))
        if x is None or y is None:
            return
        for light_id in self.renderer.lights_at(x, y):
            name = menu_text(light_label(model.lights[light_id]))
            self._fill_light_actions(menu.addMenu(f"Licht hier: {name}"), light_id, "Löschen")

    def set_light(
        self,
        kind: str,
        x: float,
        y: float,
        bright: int | None = None,
        dim: int | None = None,
        name: str = "",
    ) -> str:
        """Freies Licht setzen (nur mit Grid, frei ohne Einrasten). Die Anzeige der Lichter
        geht dabei wieder an (N7 der zweiten Prüfung). Werte und Name aus einer Vorlage."""
        light = self.renderer.model.add_light(kind, x, y, bright, dim, name)
        self.action_lights.setChecked(True)
        self._light_hint(light.id)
        return light.id

    def carry_light(
        self,
        token_id: str,
        kind: str,
        bright: int | None = None,
        dim: int | None = None,
        name: str = "",
    ) -> None:
        """Token trägt ein Licht. Trägt es schon eins, fragt das Tool (E-118)."""
        model = self.renderer.model
        if model.carried_light(token_id) is not None and not self.ask_replace_light():
            return
        light = model.carry_light(token_id, kind, True, bright, dim, name)
        self.action_lights.setChecked(True)
        self._light_hint(light.id)

    def _light_hint(self, light_id: str | None = None) -> None:
        """Hinweis, wenn ein Licht gerade nichts bewirkt (N3 der Prüfung zu Plan 33). Mit
        Lichtbereichen zählt die Helligkeit an der Stelle des Lichts (M8 zu Plan 36)."""
        model = self.renderer.model
        level = model.ambient_light
        light = model.lights.get(light_id) if light_id is not None else None
        if light is not None:
            token = model.tokens.get(light.token_id) if light.token_id else None
            x, y = (token.x, token.y) if token is not None else (light.x, light.y)
            if x is not None and y is not None:
                level = model.light_level_at(x, y)
        if level == LIGHT_BRIGHT:
            self.statusBar().showMessage(
                "Licht gesetzt. Es wirkt erst bei Licht dämmrig oder dunkel.", 8000
            )
        elif not model.auto_vision:
            self.statusBar().showMessage(
                "Licht gesetzt. Es wirkt nur bei eingeschalteter automatischer Sicht.", 8000
            )

    def edit_light_values(self, light_id: str) -> None:
        light = self.renderer.model.lights[light_id]
        values = self.ask_light_values(light.bright, light.dim)
        if values is not None:
            self.renderer.model.set_light_values(light_id, *values)

    def ask_replace_light(self) -> bool:
        """Token trägt schon ein Licht: ersetzen? Standard ist "Nein" (E-118)."""
        answer = QMessageBox.question(
            self,
            "Licht tragen",
            "Das Token trägt schon ein Licht. Ersetzen?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return answer == QMessageBox.StandardButton.Yes

    def ask_light_values(self, bright: int, dim: int) -> tuple[int, int] | None:
        """Dialog "Lichtwerte": hell und dämmrig in Fuß, 0 bis 120 in 5er-Schritten. None
        bei Abbrechen."""
        dialog = LightValuesDialog(self, bright, dim)
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        values = dialog.values() if accepted else None
        dialog.deleteLater()
        return values

    def map_menu(self, x: float, y: float, door_id: str | None = None) -> QMenu:
        """Rechtsklick auf die Karte (nur mit Grid, T2, E-117). Einheitlich für Token und Licht
        (Einheit 34c, E-129): "… hier anlegen" mit "… verwalten" ganz unten, dazu
        "Aus …-Bibliothek" mit den Vorlagen."""
        menu = QMenu(self)
        self._add_door_action(menu, door_id)
        if self.renderer.model.grid is None:
            hint = menu.addAction("Token anlegen: erst Grid kalibrieren")
            hint.setEnabled(False)
            light_hint = menu.addAction("Licht anlegen: erst Grid kalibrieren")
            light_hint.setEnabled(False)
            return menu
        self._add_token_section(menu, x, y)
        self._add_light_map_section(menu, x, y)
        return menu

    def _add_token_section(self, menu: QMenu, x: float, y: float) -> None:
        """Token hier anlegen (Farben, Token-Bibliothek verwalten) und Aus Token-Bibliothek.
        Gesperrt: ausgegrauter Eintrag statt der Vorlagen, damit der Grund erkennbar bleibt
        (N4 nach 30)."""
        create = menu.addMenu("Token hier anlegen")
        for name, color in TOKEN_COLORS.items():
            action = create.addAction(name)
            action.triggered.connect(lambda _=False, c=color: self.create_token(x, y, c))
        create.addSeparator()
        locked = self._library_problem() is not None
        entries = []
        if not locked and self._on_insert_template is not None:
            entries = self._template_entries()
        manage = create.addAction("Token-Bibliothek verwalten …")
        manage.setEnabled(self._on_manage_library is not None and bool(entries))
        if self._on_manage_library is not None:
            manage.triggered.connect(self._on_manage_library)
        if locked:
            locked_entry = menu.addAction("Token-Bibliothek gesperrt (Datei fehlerhaft)")
            locked_entry.setEnabled(False)
            return
        library = menu.addMenu("Aus Token-Bibliothek")
        insert = self._on_insert_template
        for name, visible in entries:
            # "&" wäre im Menü ein Kürzelzeichen (N5), sichtbare Vorlagen gekennzeichnet (M1)
            label = menu_text(name) + (" (sichtbar)" if visible else "")
            action = library.addAction(label)
            action.triggered.connect(lambda _=False, n=name: insert(n, x, y))
        library.setEnabled(bool(entries))

    def _add_light_map_section(self, menu: QMenu, x: float, y: float) -> None:
        """Licht hier anlegen (Neues Licht …, Lichtbibliothek verwalten) und Aus
        Lichtbibliothek (Vorlagen, Rückfall und Sperre nach E-125)."""
        create = menu.addMenu("Licht hier anlegen")
        new = create.addAction("Neues Licht …")
        new.triggered.connect(lambda: self.new_light(x, y))
        create.addSeparator()
        manage = create.addAction("Lichtbibliothek verwalten …")
        manage.setEnabled(
            self._on_manage_light_library is not None and self._light_library_problem() is None
        )
        if self._on_manage_light_library is not None:
            manage.triggered.connect(self._on_manage_light_library)
        library = menu.addMenu("Aus Lichtbibliothek")
        self._add_light_templates(
            library, lambda t: self.set_light(t.kind, x, y, t.bright, t.dim, t.name)
        )

    def ask_new_light(self) -> TemplateInput | None:
        """Dialog "Neues Licht": Name (leer heißt Name der Art), Art, hell, dämmrig. None bei
        Abbrechen. Eigene Methode, damit Tests sie ersetzen können."""
        dialog = LightTemplateDialog(self, None, name_required=False)
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        result = dialog.result_input() if accepted else None
        dialog.deleteLater()
        return result

    def new_light(self, x: float, y: float) -> str | None:
        """Neues Licht an der Stelle des Rechtsklicks (34c). Fehler, etwa ein zu langer Name,
        als Meldung. Liefert die ID oder None."""
        values = self.ask_new_light()
        if values is None:
            return None
        name, kind, bright, dim = values
        try:
            return self.set_light(kind, x, y, bright, dim, name if name.strip() else "")
        except ValueError as error:
            self.show_error("Licht", str(error))
            return None

    def token_menu(
        self, token_id: str, door_id: str | None = None, x: float | None = None, y=None
    ) -> QMenu:
        """Rechtsklick auf ein Token: Größe, Farbe, Sichtbarkeit, Licht, Löschen."""
        model = self.renderer.model
        token = model.tokens[token_id]
        menu = QMenu(self)
        self._add_door_action(menu, door_id)  # Token verdeckt die Tür (W3)
        sizes = menu.addMenu("Größe")
        size_group = QActionGroup(sizes)
        for size, name in TOKEN_SIZES.items():
            label = f"{name} ({size:g} Feld{'er' if size > 1 else ''})"
            action = sizes.addAction(label)
            action.setCheckable(True)
            action.setChecked(token.size_cells == size)
            size_group.addAction(action)
            action.triggered.connect(
                lambda _=False, s=size: self.renderer.model.set_token_size(token_id, s)
            )
        colors = menu.addMenu("Farbe")
        for name, color in TOKEN_COLORS.items():
            action = colors.addAction(name)
            action.setCheckable(True)
            action.setChecked(token.color == color)
            action.triggered.connect(
                lambda _=False, c=color: self.renderer.model.set_token_color(token_id, c)
            )
        notes = menu.addAction("Notiz bearbeiten …")
        notes.triggered.connect(lambda: self.edit_notes(token_id))
        duplicate = menu.addAction("Duplizieren")
        duplicate.triggered.connect(lambda: self.duplicate_token(token_id))
        to_library = menu.addAction("In Token-Bibliothek speichern …")  # T4
        to_library.setEnabled(self._on_save_template is not None)
        if self._on_save_template is not None:
            save_template = self._on_save_template
            to_library.triggered.connect(lambda: save_template(token_id))
        image = menu.addAction("Bild wählen …")
        image.setEnabled(self._on_choose_token_image is not None)
        if self._on_choose_token_image is not None:
            choose = self._on_choose_token_image
            image.triggered.connect(lambda: choose(token_id))
        remove_image = menu.addAction("Bild entfernen")
        remove_image.setEnabled(token.image_path is not None)
        remove_image.triggered.connect(lambda: self.renderer.model.clear_token_image(token_id))
        visible = menu.addAction("Für Spieler sichtbar")
        visible.setCheckable(True)
        visible.setChecked(token.visible_to_players)
        visible.triggered.connect(
            lambda checked: self.renderer.model.set_visibility(token_id, checked)
        )
        player = menu.addAction("Spielerfigur (Sicht)")
        player.setCheckable(True)
        player.setChecked(token.gives_vision)
        player.triggered.connect(lambda checked: self.set_player_figure(token_id, checked))
        if token.gives_vision:  # Sichtweiten nur bei Spielerfiguren (F5, N3)
            self._add_sight_menu(menu, token_id, LIGHT_DIM)
            self._add_sight_menu(menu, token_id, LIGHT_DARK)
        if model.grid is not None:  # Lichter nur mit Grid (E-117)
            menu.addSeparator()
            self._add_light_section(menu, token_id, x, y)
        menu.addSeparator()
        delete = menu.addAction("Löschen (Entf)")
        delete.triggered.connect(lambda: self.renderer.model.remove_token(token_id))
        return menu

    def _add_sight_menu(self, menu: QMenu, token_id: str, level: str) -> None:
        """Untermenü "Sicht dämmrig" oder "Sicht dunkel" mit den erlaubten Werten."""
        model = self.renderer.model
        token = model.tokens[token_id]
        current = token.sight_dim if level == LIGHT_DIM else token.sight_dark
        sub = menu.addMenu(f"Sicht {level}")
        group = QActionGroup(sub)
        for value in (None, *SIGHT_RANGES):
            label = "unbegrenzt" if value is None else sight_label(value, model.feet_per_cell)
            action = sub.addAction(label)
            action.setCheckable(True)
            action.setChecked(value == current and (value is None) == (current is None))
            group.addAction(action)

            def choose(_=False, v=value) -> None:
                t = model.tokens[token_id]
                dim, dark = (v, t.sight_dark) if level == LIGHT_DIM else (t.sight_dim, v)
                model.set_token_sight(token_id, dim, dark)

            action.triggered.connect(choose)

    def create_token(self, x: float, y: float, color: str) -> str:
        token = self.renderer.model.create_token(x, y, color)
        self.statusBar().showMessage(
            f"Token angelegt, für Spieler noch versteckt ({SHOW_HINT}).", 5000
        )
        return token.id

    def edit_notes(self, token_id: str) -> None:
        """Notiz bearbeiten (T6). Abbrechen ändert nichts."""
        current = self.renderer.model.tokens[token_id].notes
        text = self.ask_notes(current)
        if text is None:
            return
        self.renderer.model.set_token_notes(token_id, text)

    def ask_notes(self, current: str) -> str | None:
        dialog = NotesDialog(self, current)  # am DM-Fenster, nie auf dem Beamer (Befund M4)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return dialog.text()
        return None

    def duplicate_token(self, token_id: str) -> str:
        """Kopie im nächsten freien Feld (T7), immer zuerst versteckt."""
        copy = self.renderer.model.duplicate_token(token_id)
        self.statusBar().showMessage(
            f"Token dupliziert, für Spieler noch versteckt ({SHOW_HINT}).", 5000
        )
        return copy.id

    def delete_selected(self) -> None:
        for token_id in self.renderer.selected_ids():
            self.renderer.model.remove_token(token_id)

    def toggle_selected(self) -> None:
        for token_id in self.renderer.selected_ids():
            self.renderer.model.toggle_visibility(token_id)

    def fit_map(self) -> None:
        self.view.fitInView(self.renderer.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 (Qt-Name)
        if not self._on_before_leave():  # Prüfung H2: nichts unbemerkt verlieren
            event.ignore()
            return
        try:
            if self._on_backup is not None and self.ask_backup():
                self.run_backup()  # Fehler werden gemeldet, Schließen geht trotzdem (S1)
        finally:
            # Auch nach einem unerwarteten Fehler der Sicherung beenden (B-07, Plan 40a):
            # sonst schlösse nur das DM-Fenster und das Programm liefe weiter
            QApplication.quit()
            super().closeEvent(event)
