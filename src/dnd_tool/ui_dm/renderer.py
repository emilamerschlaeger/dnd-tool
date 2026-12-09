"""DM-Renderer: zeigt das ganze Modell und meldet Bewegungen zurück ans Modell."""

from __future__ import annotations

import html
from collections.abc import Callable

import numpy as np
from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import QBrush, QColor, QGuiApplication, QImage, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsPathItem,
    QGraphicsPixmapItem,
    QGraphicsRectItem,
    QGraphicsScene,
)

from dnd_tool.core.grid import Grid, grid_lines
from dnd_tool.core.scene import (
    LIGHT_KINDS,
    LIGHT_STATUS_SHINES,
    LightSource,
    Scene,
    Token,
    light_label,
)
from dnd_tool.core.walls import WallIndex, open_ends
from dnd_tool.ui_common.images import TokenImageCache, TokenPixmap

# Dauer des Gleitens ins eingerastete Feld (Nachtrag T5, Wunsch Emil)
GLIDE_MS = 150

Z_MAP = 0
Z_GRID = 5
Z_TOKENS = 10
Z_FOG = 100
Z_BRUSH = 200  # Pinsel-Vorschau über allem, nur im DM-Fenster
Z_PLAYER_FRAME = 150  # Rahmen des Spieler-Ausschnitts: über Fog, unter der Vorschau
PLAYER_FRAME_COLOR = "#30c0ff"
# Wände und Türen (W1, W2): über dem Fog, damit der DM sie auch im Zugedeckten sieht.
# Nur in der DM-Szene, nehmen keine Klicks an (Tokens bleiben ziehbar)
Z_WALLS = 120
# Sicht-Vorschau (F2b, E-075): helles Gelb mit etwa 25 % Deckkraft, nur im DM-Fenster,
# zwischen Fog und Wänden
Z_VISION = 110
VISION_RGBA = (255, 235, 90, 64)
# Sicherheitsprüfung der Bewegung (E-065, H2): hängt das Signal, endet es hier
MOTION_CHECK_MS = 500
WALL_COLOR = "#ff8000"  # kräftiges Orange (Entscheidung Emil)
DOOR_CLOSED_COLOR = "#8b4513"  # Braun
DOOR_OPEN_COLOR = "#30c040"  # Grün, gestrichelt
WALL_WIDTH_PX = 3  # Bildschirmpixel, gleich dick bei jedem Zoom
# Wand-Editor (W1b): Vorschau, Fangpunkt und Auswahl, nur im DM-Fenster
Z_WALL_EDIT = 130
WALL_PREVIEW_COLOR = "#ffd040"
WALL_SELECTED_COLOR = "#30c0ff"
SNAP_MARK_PX = 6  # Radius der Fangpunkt-Markierung in Bildschirmpixeln
# Offene Enden (E-071): rote Punkte, nur in den Wand-Werkzeugen
OPEN_END_COLOR = "#ff2020"
OPEN_END_PX = 10  # Durchmesser in Bildschirmpixeln
OPEN_END_STUB = 1e-3  # Kartenpixel, unsichtbar kurz, aber nicht null

# Lichtquellen (F6, E-116 bis E-119): nur im DM-Fenster. Symbole knapp unter den Tokens
# (das Token hat beim Klicken Vorrang, E-118), Reichweiten darunter und ohne Maus
Z_LIGHT_RANGES = 8
Z_LIGHT_SYMBOLS = 9
# Lichtbereiche (F6, E-132 bis E-135): Tönung unter den Tokens, Vorschau über dem DM-Fog wie
# die Pinsel-Vorschau (M-g, N9 der Prüfungen des Plans 36). Nur im DM-Fenster
Z_LIGHT_AREAS = 7
Z_AREA_PREVIEW = 190
# Tönung je Wert der Bereichsmaske (0 keine, 1 hell, 2 dämmrig, 3 dunkel), ARGB
LIGHT_AREA_TINTS = (0x00000000, 0x50FFE066, 0x5A4F7FD9, 0x70301040)
AREA_PREVIEW_ARGB = 0x7000C8C8
LIGHT_SYMBOL_CELLS = 0.25  # Durchmesser des Symbols in Feldern
LIGHT_COLORS = {
    "candle": "#fff2a0",
    "lamp": "#ffd27a",
    "lantern_hooded": "#ffb347",
    "lantern_hood_down": "#c08040",
    "torch": "#ff7a1a",
    "fire": "#ff4020",
    "magic": "#b08cff",
    "other": "#e0e0e0",
}
LIGHT_RANGE_COLOR = "#ffcc33"  # Symbol einer unbekannten Art
# Kreise aller wirksamen Lichter, frei und getragen (Entscheidung Emil, E-126, E-129)
LIGHT_ACTIVE_COLOR = "#A927F5"
LIGHT_INACTIVE_COLOR = "#909090"

HIDDEN_OPACITY = 0.5
# Deckkraft des Fogs nur im DM-Fenster. Im Spielerfenster deckt er immer voll (E-040).
DM_FOG_ALPHA = 110
# Rot, damit es sich vom schwarzen eingebrannten Raster abhebt (Wunsch Emil)
DM_GRID_COLOR = "#e02020"
DM_GRID_WIDTH_FACTOR = 0.02


class DmTokenImageItem(QGraphicsPixmapItem):
    """Rundes Token-Bild (T1) im DM-Fenster. Kind des Tokens, unter dessen Rand."""

    def __init__(self, parent: QGraphicsEllipseItem) -> None:
        super().__init__(parent)
        self.setFlag(QGraphicsPixmapItem.GraphicsItemFlag.ItemStacksBehindParent)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.setTransformationMode(Qt.TransformationMode.SmoothTransformation)

    def shape(self) -> QPainterPath:
        """Keine Trefferfläche: Klick- und Greiffläche ist allein der Token-Kreis (E-156).
        Ein Klick auf den Überstand eines Ring-Bilds trifft, was darunter liegt, etwa eine
        Tür (M2 der Prüfung nach dem Bau zu 42). Gezeichnet wird weiter das ganze Bild."""
        return QPainterPath()


# Tooltip zeigt höchstens so viele Zeichen der Notiz, den Rest der Dialog (Prüfbefund M3)
NOTES_TOOLTIP_MAX = 200
NOTES_MARK_COLOR = "#f0c020"


def notes_tooltip(notes: str) -> str:
    """Notiz als Tooltip-Text. Maskiert, damit Qt sie nicht als HTML liest (Befund M2)."""
    if not notes:
        return ""
    short = notes if len(notes) <= NOTES_TOOLTIP_MAX else notes[:NOTES_TOOLTIP_MAX] + " …"
    return "<p style='white-space:pre-wrap'>" + html.escape(short) + "</p>"


def light_tooltip(light: LightSource, state: str) -> str:
    """Tooltip eines Lichtsymbols: Name, Art in Klammern, Werte, Zustand (N4 der Prüfung des
    Plans 34). Maskiert, damit ein Name mit "<" nicht als HTML gelesen wird (N1)."""
    kind = LIGHT_KINDS.get(light.kind, light.kind)
    text = f"{light_label(light)} ({kind}): {light.bright} / {light.dim} Fuß, {state}"
    return "<p style='white-space:pre'>" + html.escape(text) + "</p>"


class DmNotesMark(QGraphicsEllipseItem):
    """Kleiner Punkt im Token: Es gibt eine Notiz (T6). Nur im DM-Fenster, nimmt keine
    Mausklicks an, damit der Rechtsklick das Token-Menü öffnet (Befund N2)."""

    def __init__(self, parent: QGraphicsEllipseItem) -> None:
        super().__init__(parent)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.setBrush(QBrush(QColor(NOTES_MARK_COLOR)))

    def place(self, diameter: float) -> None:
        r = diameter / 2
        mark = r * 0.28
        offset = r * 0.55  # innerhalb des Kreises, oben rechts
        self.setRect(offset * 0.7071 - mark, -offset * 0.7071 - mark, 2 * mark, 2 * mark)
        self.setPen(QPen(QColor("black"), max(diameter * 0.015, 0.5)))


class DmTokenItem(QGraphicsEllipseItem):
    """Verschiebbares Token. Meldet jede Positionsänderung ans Modell."""

    def __init__(
        self,
        token: Token,
        diameter: float,
        on_moved: Callable[[str, float, float], None],
        renderer: DmRenderer | None = None,
    ) -> None:
        super().__init__()
        self.token_id = token.id
        self._on_moved = on_moved
        self._renderer = renderer
        self.image_item: DmTokenImageItem | None = None
        self.notes_mark: DmNotesMark | None = None
        self.setZValue(Z_TOKENS)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.update_from(token, diameter)

    def update_from(self, token: Token, diameter: float, pixmap: TokenPixmap | None = None) -> None:
        r = diameter / 2
        self.setRect(-r, -r, 2 * r, 2 * r)
        if pixmap is None:
            if self.image_item is not None:
                self.image_item.setParentItem(None)
                if self.scene() is not None:
                    self.scene().removeItem(self.image_item)
                self.image_item = None
            self.setBrush(QBrush(QColor(token.color)))
            self.setPen(QPen(QColor("black"), diameter * 0.03))
        else:
            if self.image_item is None:
                self.image_item = DmTokenImageItem(self)
            pixmap.place(self.image_item, diameter)
            self.setBrush(Qt.BrushStyle.NoBrush)
            if pixmap.ring:
                self.setPen(Qt.PenStyle.NoPen)  # der rote Ring ist der Rand (E-156)
            else:
                self.setPen(QPen(QColor("black"), diameter * 0.03))  # wie ohne Bild
        if token.notes:
            if self.notes_mark is None:
                self.notes_mark = DmNotesMark(self)
            self.notes_mark.place(diameter)
        elif self.notes_mark is not None:
            self.notes_mark.setParentItem(None)
            if self.scene() is not None:
                self.scene().removeItem(self.notes_mark)
            self.notes_mark = None
        self.setToolTip(notes_tooltip(token.notes))
        self.setOpacity(1.0 if token.visible_to_players else HIDDEN_OPACITY)
        self.setPos(token.x, token.y)  # gleiche Position: Qt tut nichts

    def itemChange(self, change, value):  # noqa: N802 (Qt-Name)
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            pos = self.pos()
            self._on_moved(self.token_id, pos.x(), pos.y())
        return super().itemChange(change, value)

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        super().mousePressEvent(event)
        if self._renderer is not None and event.button() == Qt.MouseButton.LeftButton:
            self._renderer.drag_started(self.token_id)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        super().mouseReleaseEvent(event)
        if self._renderer is not None and event.button() == Qt.MouseButton.LeftButton:
            self._renderer.drag_finished()


class DmLightItem(QGraphicsEllipseItem):
    """Symbol einer freien Lichtquelle (F6). Ziehbar ohne Einrasten, meldet die Position
    ans Modell. Getragene Quellen haben kein eigenes Symbol (E-117)."""

    def __init__(self, light_id: str, renderer: DmRenderer) -> None:
        super().__init__()
        self.light_id = light_id
        self._renderer = renderer
        self.setZValue(Z_LIGHT_SYMBOLS)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )

    def itemChange(self, change, value):  # noqa: N802 (Qt-Name)
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            pos = self.pos()
            self._renderer.light_moved(self.light_id, pos.x(), pos.y())
        return super().itemChange(change, value)

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        super().mousePressEvent(event)
        if event.button() == Qt.MouseButton.LeftButton:
            self._renderer.light_drag_started(self.light_id)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        super().mouseReleaseEvent(event)
        if event.button() == Qt.MouseButton.LeftButton:
            self._renderer.light_drag_finished()


def light_status_text(model: Scene, light_id: str) -> str:
    """Status einer Lichtquelle aus der Sicht (DM-Daten). Ohne Sicht: leer."""
    status = getattr(model.vision, "lights", {}).get(light_id)
    return getattr(status, "status", "")


class DmRenderer:
    """Hält die DM-Szene synchron mit dem Modell."""

    def __init__(self, model: Scene, pixmap: QPixmap) -> None:
        self.model = model
        self.scene = QGraphicsScene()
        self._map = QGraphicsPixmapItem(pixmap)
        self._map.setZValue(Z_MAP)
        self.scene.addItem(self._map)
        rect = QRectF(
            0,
            0,
            max(model.map_width, pixmap.width()),
            max(model.map_height, pixmap.height()),
        )
        self.scene.setSceneRect(rect)
        # Fog als halbtransparentes Bild der Maske (F1): Der DM sieht die Karte darunter
        self._fog = QGraphicsPixmapItem()
        self._fog.setZValue(Z_FOG)
        self._fog.setScale(model.fog.scale)
        self._fog.setTransformationMode(Qt.TransformationMode.FastTransformation)  # klare Blöcke
        self._fog.setAcceptedMouseButtons(Qt.MouseButton.NoButton)  # Tokens bleiben ziehbar
        self.scene.addItem(self._fog)
        self._fog_version: int | None = None
        self.brush_preview = QGraphicsEllipseItem()
        self.brush_preview.setZValue(Z_BRUSH)
        self.brush_preview.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.brush_preview.setBrush(Qt.BrushStyle.NoBrush)
        self.brush_preview.setVisible(False)
        self.scene.addItem(self.brush_preview)
        # Rahmen des Spieler-Ausschnitts (B2): nur in der DM-Szene, nimmt keine Klicks an
        self.player_frame = QGraphicsRectItem()
        self.player_frame.setZValue(Z_PLAYER_FRAME)
        frame_pen = QPen(QColor(PLAYER_FRAME_COLOR), 2)
        frame_pen.setCosmetic(True)  # gleich dick bei jedem Zoom
        self.player_frame.setPen(frame_pen)
        self.player_frame.setBrush(Qt.BrushStyle.NoBrush)
        self.player_frame.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.player_frame.setVisible(False)
        self.scene.addItem(self.player_frame)
        self._grid = QGraphicsPathItem()
        self._grid.setZValue(Z_GRID)
        self._grid.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self._grid.setVisible(False)
        self.scene.addItem(self._grid)
        self._drawn_grid: Grid | None = None
        # Eine Pfad-Ebene pro Art statt eines Elements pro Wand (1500 Wände, Leistung)
        self.wall_layers: dict[str, QGraphicsPathItem] = {}
        for name, color, style in (
            ("walls", WALL_COLOR, Qt.PenStyle.SolidLine),
            ("doors_closed", DOOR_CLOSED_COLOR, Qt.PenStyle.SolidLine),
            ("doors_open", DOOR_OPEN_COLOR, Qt.PenStyle.DashLine),
        ):
            layer = QGraphicsPathItem()
            pen = QPen(QColor(color), WALL_WIDTH_PX)
            pen.setCosmetic(True)
            pen.setStyle(style)
            pen.setCapStyle(Qt.PenCapStyle.FlatCap)
            layer.setPen(pen)
            layer.setZValue(Z_WALLS)
            layer.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
            self.scene.addItem(layer)
            self.wall_layers[name] = layer
        self._walls_version: int | None = None
        # Sicht-Vorschau: Maske der Spielersicht, getönt, nimmt keine Klicks an
        self._vision_item = QGraphicsPixmapItem()
        self._vision_item.setZValue(Z_VISION)
        self._vision_item.setScale(model.fog.scale)
        self._vision_item.setTransformationMode(Qt.TransformationMode.FastTransformation)
        self._vision_item.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.scene.addItem(self._vision_item)
        self._drawn_vision: object | None = None
        # Lichtbereiche: Tönung (mit "Lichter zeigen" ausblendbar) und Vorschau der Füllung
        self._areas_item = self._mask_item(Z_LIGHT_AREAS, model.fog.scale)
        self._areas_version: int | None = None
        self._area_preview = self._mask_item(Z_AREA_PREVIEW, model.fog.scale)
        self._area_preview.setVisible(False)
        # Bewegung des DM: Sicherheitsprüfung, falls ein Ende nicht ankommt
        self._motion_timer = QTimer()
        self._motion_timer.setInterval(MOTION_CHECK_MS)
        self._motion_timer.timeout.connect(self._check_motion)
        self._index: WallIndex | None = None
        self._index_version: int | None = None
        # Wand-Editor: Vorschau (gestrichelt), Auswahl (dicker), Fangpunkt (Kreis)
        self.wall_preview = self._edit_item(WALL_PREVIEW_COLOR, WALL_WIDTH_PX, Qt.PenStyle.DashLine)
        self.wall_selection = self._edit_item(WALL_SELECTED_COLOR, WALL_WIDTH_PX + 3)
        self.selected_wall: str | None = None
        self.snap_mark = QGraphicsEllipseItem()
        mark_pen = QPen(QColor(WALL_PREVIEW_COLOR), 2)
        mark_pen.setCosmetic(True)
        self.snap_mark.setPen(mark_pen)
        self.snap_mark.setZValue(Z_WALL_EDIT)
        self.snap_mark.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.snap_mark.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations)
        self.snap_mark.setRect(-SNAP_MARK_PX, -SNAP_MARK_PX, 2 * SNAP_MARK_PX, 2 * SNAP_MARK_PX)
        self.snap_mark.setVisible(False)
        self.scene.addItem(self.snap_mark)
        # Offene Enden: Punkte als Strecken der Länge null mit runder, kosmetischer Kappe,
        # damit sie bei jedem Zoom gleich groß bleiben
        self.open_end_layer = QGraphicsPathItem()
        end_pen = QPen(QColor(OPEN_END_COLOR), OPEN_END_PX)
        end_pen.setCosmetic(True)
        end_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        self.open_end_layer.setPen(end_pen)
        self.open_end_layer.setZValue(Z_WALL_EDIT)
        self.open_end_layer.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.open_end_layer.setVisible(False)
        self.scene.addItem(self.open_end_layer)
        self.open_end_points: list[tuple[float, float]] = []
        self._open_ends_version: int | None = None
        self.items: dict[str, DmTokenItem] = {}
        # Lichtquellen (F6): Symbole freier Quellen, Reichweiten als vier Pfade (hell und
        # dämmrig, wirksam in Lila und nicht wirksam in Grau, E-126, E-129), alle ohne Maus
        # außer den Symbolen
        self.light_items: dict[str, DmLightItem] = {}
        self.light_ranges: dict[str, QGraphicsPathItem] = {}
        for name, color, style in (
            ("bright", LIGHT_ACTIVE_COLOR, Qt.PenStyle.DashLine),
            ("dim", LIGHT_ACTIVE_COLOR, Qt.PenStyle.DotLine),
            ("bright_off", LIGHT_INACTIVE_COLOR, Qt.PenStyle.DashLine),
            ("dim_off", LIGHT_INACTIVE_COLOR, Qt.PenStyle.DotLine),
        ):
            path_item = QGraphicsPathItem()
            pen = QPen(QColor(color), 2)
            pen.setCosmetic(True)
            pen.setStyle(style)
            path_item.setPen(pen)
            path_item.setBrush(Qt.BrushStyle.NoBrush)
            path_item.setZValue(Z_LIGHT_RANGES)
            path_item.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
            self.scene.addItem(path_item)
            self.light_ranges[name] = path_item
        self.lights_visible = True  # Knopf "Lichter zeigen", nicht gespeichert (N4, N7)
        self.light_dragging: str | None = None
        self.images = TokenImageCache()
        # Während des Ziehens bewegt sich das Token live, auch bei den Spielern
        # (Wunsch Emil). Eingerastet wird erst beim Loslassen (T5).
        self.dragging = False
        self._glide: QVariantAnimation | None = None
        self._glide_targets: list = []
        model.subscribe(self.sync)
        self.sync()

    @property
    def fog_shown(self) -> bool:
        return self._fog.isVisible()

    @property
    def grid_shown(self) -> bool:
        return self._grid.isVisible() and self._drawn_grid is not None

    def set_grid_visible(self, visible: bool) -> None:
        """Grid-Overlay nur im DM-Fenster (K4). Kein Modellzustand."""
        self._grid.setVisible(visible)

    def _draw_grid(self, grid: Grid | None) -> None:
        self._drawn_grid = grid
        path = QPainterPath()
        if grid is not None:
            rect = self.scene.sceneRect()
            lines = grid_lines(
                grid.origin_x, grid.origin_y, grid.cell_size, rect.width(), rect.height()
            )
            for x1, y1, x2, y2 in lines:
                path.moveTo(x1, y1)
                path.lineTo(x2, y2)
            self._grid.setPen(QPen(QColor(DM_GRID_COLOR), grid.cell_size * DM_GRID_WIDTH_FACTOR))
        self._grid.setPath(path)

    def sync(self) -> None:
        wanted = self.model.tokens
        for token_id in [i for i in self.items if i not in wanted]:
            self.scene.removeItem(self.items.pop(token_id))
        for token_id, token in wanted.items():
            item = self.items.get(token_id)
            diameter = self.model.token_diameter(token)
            pixmap = self.token_pixmap(token, diameter)
            if item is None:
                item = DmTokenItem(token, diameter, self.model.move_token, self)
                self.scene.addItem(item)
                self.items[token_id] = item
            item.update_from(token, diameter, pixmap)
        self.images.keep_only({t.image_sha256 for t in wanted.values() if t.image_sha256})
        fog = self.model.fog
        # Bei Sicht an zeigt die Fog-Ebene, was für die Spieler dunkel ist (Stufe 0),
        # sonst die Maske "bekannt" wie bisher (Prüfbefund M9 zu 25a)
        levels = self.model.player_levels() if self.model.auto_vision else None
        fog_state = (fog.version, self.model.auto_vision, id(levels))
        if fog_state != self._fog_version:
            self._draw_fog(levels)
            self._fog_version = fog_state
        if levels is None:
            self._fog.setVisible(not fog.all_revealed)
        else:
            self._fog.setVisible(bool((levels == 0).any()))
        if self.model.grid != self._drawn_grid:
            self._draw_grid(self.model.grid)
        if self.model.walls_version != self._walls_version:
            self._draw_walls()
            self._draw_selection()  # gelöschte oder geteilte Wand: Auswahl folgt
            self._walls_version = self.model.walls_version
        if self.open_end_layer.isVisible():
            self._draw_open_ends()
        if self.model.vision is not self._drawn_vision:
            self._draw_vision()
        if self.model.light_areas_version != self._areas_version:
            self._draw_light_areas()
        self._sync_lights()

    # --- Lichtquellen (F6, E-116 bis E-119) ---

    def _sync_lights(self) -> None:
        model = self.model
        free = {lid: li for lid, li in model.lights.items() if li.token_id is None}
        for light_id in [i for i in self.light_items if i not in free]:
            self.scene.removeItem(self.light_items.pop(light_id))
        cell = model.grid.cell_size if model.grid is not None else None
        paths = {name: QPainterPath() for name in self.light_ranges}
        for light_id, light in model.lights.items():
            status = light_status_text(model, light_id)
            active = light.on and status in ("", LIGHT_STATUS_SHINES)  # Konstante (N6)
            if light.token_id is None:
                x, y, half = light.x, light.y, 0.0
                item = self.light_items.get(light_id)
                if item is None:
                    item = DmLightItem(light_id, self)
                    self.scene.addItem(item)
                    self.light_items[light_id] = item
                r = (cell or 0) * LIGHT_SYMBOL_CELLS / 2
                item.setRect(-r, -r, 2 * r, 2 * r)
                color = (
                    LIGHT_COLORS.get(light.kind, LIGHT_RANGE_COLOR)
                    if active
                    else (LIGHT_INACTIVE_COLOR)
                )
                item.setBrush(QBrush(QColor(color)))
                pen = QPen(QColor("black"), 1)
                pen.setCosmetic(True)
                item.setPen(pen)
                state = "aus" if not light.on else (status or LIGHT_STATUS_SHINES)
                if self.light_dragging == light_id:
                    # Beim Ziehen gilt der Status noch für die Startposition (N10)
                    state = "wird verschoben, Wirkung nach dem Loslassen"
                item.setToolTip(light_tooltip(light, state))
                item.setVisible(self.lights_visible)
                item.setPos(x, y)  # gleiche Position: Qt tut nichts
            else:
                token = model.tokens[light.token_id]
                x, y = token.x, token.y
                half = model.token_diameter(token) / 2
            if cell is None:
                continue
            suffix = "" if active else "_off"  # wirksam lila, unwirksam grau (E-129)
            for kind, feet in (("bright", light.bright), ("dim", light.bright + light.dim)):
                reach = feet / model.feet_per_cell * cell
                if reach <= 0:
                    continue
                # Bereich wie in der Sicht: Fußabdruck (frei ein Punkt) um R erweitert
                size = 2 * (half + reach)
                paths[kind + suffix].addRoundedRect(
                    x - half - reach, y - half - reach, size, size, reach, reach
                )
        for name, path in paths.items():
            self.light_ranges[name].setPath(path)
            self.light_ranges[name].setVisible(self.lights_visible)

    def set_lights_visible(self, visible: bool) -> None:
        """Knopf "Lichter zeigen" (E-116): aus heißt unsichtbar und nicht klickbar. Blendet
        auch die Tönung der Lichtbereiche aus, die Vorschau bleibt sichtbar (N9)."""
        self.lights_visible = visible
        self._areas_item.setVisible(visible)
        self._sync_lights()

    # --- Lichtbereiche (F6, E-132 bis E-135) ---

    def _mask_item(self, z: float, scale: int) -> QGraphicsPixmapItem:
        item = QGraphicsPixmapItem()
        item.setZValue(z)
        item.setScale(scale)
        item.setTransformationMode(Qt.TransformationMode.FastTransformation)
        item.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.scene.addItem(item)
        return item

    @staticmethod
    def _mask_pixmap(index: np.ndarray, colors: tuple[int, ...]) -> QPixmap:
        """Maske als Bild mit einem Byte je Punkt und Farbtabelle (ARGB, nicht
        vormultipliziert), statt vier Bytes je Punkt (B6 der Analyse 1, Plan 48c). Das
        Pixmap ist Byte für Byte gleich dem aus einem ARGB32-Bild."""
        if index.dtype != np.bool_ and index.size and int(index.max()) >= len(colors):
            raise IndexError("Maskenwert ohne Farbe")
        h, w = index.shape
        data = np.ascontiguousarray(index, dtype=np.uint8)
        image = QImage(data.data, w, h, w, QImage.Format.Format_Indexed8)
        image.setColorTable([int(c) for c in colors])
        # fromImage wandelt um und kopiert, danach braucht das Pixmap ``data`` nicht mehr
        return QPixmap.fromImage(image)

    def _draw_light_areas(self) -> None:
        areas = self.model.light_areas
        self._areas_version = self.model.light_areas_version
        if not areas.any():
            self._areas_item.setPixmap(QPixmap())
            return
        self._areas_item.setPixmap(self._mask_pixmap(areas, LIGHT_AREA_TINTS))

    def show_area_preview(self, region: np.ndarray) -> None:
        """Vorschau der Füllung über dem DM-Fog (M-g)."""
        self._area_preview.setPixmap(self._mask_pixmap(region, (0, AREA_PREVIEW_ARGB)))
        self._area_preview.setVisible(True)

    def hide_area_preview(self) -> None:
        self._area_preview.setVisible(False)
        self._area_preview.setPixmap(QPixmap())

    @property
    def area_preview_visible(self) -> bool:
        return self._area_preview.isVisible()

    def light_at(self, x: float, y: float) -> str | None:
        """Oberstes sichtbares Lichtsymbol an der Kartenstelle."""
        hits = self.lights_at(x, y)
        return hits[0] if hits else None

    def lights_at(self, x: float, y: float) -> list[str]:
        """Alle sichtbaren Lichtsymbole an der Kartenstelle, oberstes zuerst wie Qt sie
        stapelt (für Menü und Ziehen dasselbe Licht, N2 der Prüfung nach dem Bau 33)."""
        return [
            item.light_id
            for item in self.scene.items(QPointF(x, y))
            if isinstance(item, DmLightItem) and item.isVisible()
        ]

    def light_moved(self, light_id: str, x: float, y: float) -> None:
        if light_id in self.model.lights:
            self.model.move_light(light_id, x, y)

    def light_drag_started(self, light_id: str) -> None:
        """Ziehen eines Lichts: Licht bis zum Loslassen an der Startposition (E-117)."""
        self.light_dragging = light_id
        self.model.begin_light_move([light_id])
        self._motion_timer.start()
        self._sync_lights()  # Tooltip "wird verschoben" (N10)

    def light_drag_finished(self) -> None:
        self.light_dragging = None
        self.model.end_light_move()
        self._sync_lights()  # Status wieder für die neue Stelle, auch ohne Änderung

    # --- Sicht-Vorschau (F2b) ---

    def _draw_vision(self) -> None:
        vision = self.model.vision
        self._drawn_vision = vision
        mask = getattr(vision, "mask", None)
        if mask is None or not mask.any():
            self._vision_item.setPixmap(QPixmap())
            return
        r, g, b, a = VISION_RGBA
        color = (a << 24) | (r << 16) | (g << 8) | b
        self._vision_item.setPixmap(self._mask_pixmap(mask, (0, color)))

    def set_vision_preview(self, visible: bool) -> None:
        self._vision_item.setVisible(visible)

    def vision_shown_at(self, x: float, y: float) -> bool:
        """Für Tests: Ist die Vorschau an dieser Kartenstelle getönt?"""
        if not self._vision_item.isVisible() or self._vision_item.pixmap().isNull():
            return False
        s = self.model.fog.scale
        image = self._vision_item.pixmap().toImage()
        return QColor.fromRgba(image.pixel(int(x // s), int(y // s))).alpha() > 0

    # --- Bewegung des DM (E-065, E-067) ---

    def _begin_motion(self, token_ids: list[str]) -> None:
        self.model.begin_move(token_ids)
        self._motion_timer.start()

    def _end_motion(self) -> None:
        self._motion_timer.stop()
        self.model.end_move()

    def end_motion(self) -> None:
        """Moduswechsel: Ziehen und Gleiten sofort beenden (E-067, M-C), auch das Ziehen
        eines Lichts (M2 der zweiten Prüfung zu Plan 33)."""
        if self.light_dragging is not None:
            self.light_drag_finished()
        if self.dragging:
            self.drag_finished()
        self.finish_glide()
        if not self.dragging and self._glide is None:
            self._end_motion()

    def _check_motion(self) -> None:
        """Sicherheitsnetz: keine Maustaste mehr gedrückt, aber das Ende kam nicht an."""
        released = not (QGuiApplication.mouseButtons() & Qt.MouseButton.LeftButton)
        if self.light_dragging is not None and released:
            self.light_drag_finished()  # auch nach Fokusverlust mitten im Ziehen
        if self.dragging and released:
            self.drag_finished()
        if not self.dragging and self._glide is None and self.light_dragging is None:
            self._end_motion()

    def set_open_ends_visible(self, visible: bool) -> None:
        """Offene Enden nur in den Wand-Werkzeugen zeigen (E-071)."""
        self.open_end_layer.setVisible(visible)
        if visible:
            self._draw_open_ends()

    def _draw_open_ends(self) -> None:
        if self._open_ends_version == self.model.walls_version:
            return
        self._open_ends_version = self.model.walls_version
        model = self.model
        self.open_end_points = open_ends(model.walls.values(), model.map_width, model.map_height)
        path = QPainterPath()
        for x, y in self.open_end_points:
            path.moveTo(x, y)
            # Qt verwirft eine Linie auf denselben Punkt (Fehler im Praxischeck 22b).
            # Ein winziges Stück mit runder Kappe ergibt den Punkt.
            path.lineTo(x + OPEN_END_STUB, y)
        self.open_end_layer.setPath(path)

    def _draw_walls(self) -> None:
        paths = {name: QPainterPath() for name in self.wall_layers}
        for wall in self.model.walls.values():
            if not wall.is_door:
                name = "walls"
            else:
                name = "doors_open" if wall.open else "doors_closed"
            paths[name].moveTo(wall.x1, wall.y1)
            paths[name].lineTo(wall.x2, wall.y2)
        for name, layer in self.wall_layers.items():
            layer.setPath(paths[name])

    def wall_index(self) -> WallIndex:
        """Abfragen auf die Wände (Einrasten, Treffer), neu gebaut je Wandstand."""
        if self._index is None or self._index_version != self.model.walls_version:
            self._index = WallIndex(self.model.walls.values())
            self._index_version = self.model.walls_version
        return self._index

    def door_at(self, x: float, y: float, radius: float) -> str | None:
        """Tür innerhalb ``radius`` Kartenpixeln (W3), sonst None."""
        hit = self.wall_index().nearest_wall(x, y, radius, doors_only=True)
        return hit[0] if hit else None

    def _edit_item(
        self, color: str, width: float, style: Qt.PenStyle = Qt.PenStyle.SolidLine
    ) -> QGraphicsPathItem:
        item = QGraphicsPathItem()
        pen = QPen(QColor(color), width)
        pen.setCosmetic(True)
        pen.setStyle(style)
        item.setPen(pen)
        item.setZValue(Z_WALL_EDIT)
        item.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.scene.addItem(item)
        return item

    def show_wall_preview(self, segments: list[tuple[float, float, float, float]]) -> None:
        """Gestrichelte Vorschau: Gummiband, Rechteck oder verschobene Wände."""
        path = QPainterPath()
        for x1, y1, x2, y2 in segments:
            path.moveTo(x1, y1)
            path.lineTo(x2, y2)
        self.wall_preview.setPath(path)

    def show_snap_mark(self, point: tuple[float, float] | None) -> None:
        """Kreis am Fangpunkt (Endpunkt, Wand oder Gitter). None: ausblenden."""
        if point is None:
            self.snap_mark.setVisible(False)
            return
        self.snap_mark.setPos(*point)
        self.snap_mark.setVisible(True)

    def select_wall(self, wall_id: str | None) -> None:
        self.selected_wall = wall_id
        self._draw_selection()

    def _draw_selection(self) -> None:
        path = QPainterPath()
        wall = self.model.walls.get(self.selected_wall) if self.selected_wall else None
        if wall is None:
            self.selected_wall = None
        else:
            path.moveTo(wall.x1, wall.y1)
            path.lineTo(wall.x2, wall.y2)
        self.wall_selection.setPath(path)

    def clear_wall_edit(self) -> None:
        self.show_wall_preview([])
        self.show_snap_mark(None)
        self.select_wall(None)

    def wall_segments(self, name: str) -> list[tuple[float, float, float, float]]:
        """Für Tests: gezeichnete Strecken einer Ebene ("walls", "doors_closed", "doors_open")."""
        path = self.wall_layers[name].path()
        points = [path.elementAt(i) for i in range(path.elementCount())]
        return [(a.x, a.y, b.x, b.y) for a, b in zip(points[0::2], points[1::2], strict=True)]

    def token_pixmap(self, token: Token, diameter: float) -> TokenPixmap | None:
        """Bild des Tokens. Ring-Bilder nur für Tokens, die keine Spielerfiguren sind
        (E-156)."""
        data = self.model.image_data(token)
        if data is None or token.image_sha256 is None:
            return None
        return self.images.token_pixmap(
            token.image_sha256, data, diameter, token.color, allow_ring=not token.gives_vision
        )

    def drag_started(self, grabbed_id: str | None = None) -> None:
        # Greifen während des Gleitens: dasselbe Token hält an der aktuellen Stelle an, ein
        # anderes beendet das Gleiten exakt im Zielfeld (T5, B-14 der Analyse 2). Maßgeblich
        # ist das gegriffene Token: Bei Strg-Druck ändert Qt die Auswahl erst beim Loslassen,
        # sie enthält dann noch die gleitenden Tokens (N1 der Prüfung zu 45). Ohne Angabe
        # (direkter Aufruf) gilt die Auswahl
        gliding = {token_id for token_id, _, _ in self._glide_targets}
        grabbed = {grabbed_id} if grabbed_id is not None else set(self.selected_ids())
        if gliding & grabbed:
            self.stop_glide()
        else:
            self.finish_glide()
        self.dragging = True
        self._begin_motion(self.selected_ids())

    def drag_finished(self) -> None:
        """Alle gezogenen Tokens einrasten und ans Modell melden. Mit Grid gleiten sie
        in GLIDE_MS ins Feld (Nachtrag T5)."""
        if not self.dragging:
            return
        self.dragging = False
        # Erst alle Positionen lesen, dann einrasten. Sonst setzt das Neuzeichnen
        # nach dem ersten Einrasten die übrigen Tokens zurück (Fehler im Praxischeck).
        drops = [
            (i.token_id, i.pos().x(), i.pos().y())
            for i in self.scene.selectedItems()
            if isinstance(i, DmTokenItem)
        ]
        glides = []
        for token_id, x, y in drops:
            token = self.model.tokens[token_id]
            target = self.model.snapped(x, y, token.size_cells)
            if target == (x, y):
                self.model.place_token(token_id, x, y)
            else:
                glides.append((token_id, (x, y), target))
        if glides:
            self._start_glide(glides)
        else:
            self._end_motion()  # abgelegt ohne Gleiten: Sicht jetzt neu (E-065)
        # Grafik auf die Modellposition zurücksetzen, auch wenn sich dort nichts änderte
        self.sync()

    # --- Gleiten (Nachtrag T5) ---

    @property
    def gliding(self) -> bool:
        return self._glide is not None

    def glide_tokens(self, moves: list) -> None:
        """Tokens gleiten von Start nach Ziel (Pfeiltasten, B2). moves: (id, start, ziel)."""
        if moves:
            self._start_glide(moves)

    def _start_glide(self, glides: list) -> None:
        self.stop_glide()
        self._begin_motion([token_id for token_id, _, _ in glides])  # Pfeiltasten (M-C)
        self._glide_targets = glides
        animation = QVariantAnimation()
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setDuration(GLIDE_MS)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.valueChanged.connect(self._glide_step)
        animation.finished.connect(self.finish_glide)
        self._glide = animation
        animation.start()

    def _glide_step(self, progress: float) -> None:
        # Zwischenpositionen laufen über das Modell, wie beim Ziehen: Die Spieler sehen
        # das Gleiten über project(), kein zweiter Datenweg
        for token_id, (x0, y0), (x1, y1) in self._glide_targets:
            if token_id in self.model.tokens:
                p = float(progress)
                self.model.move_token(token_id, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)

    def finish_glide(self) -> None:
        """Gleiten sofort beenden, alle Tokens exakt ins Zielfeld (z. B. vor dem Speichern)."""
        if self._glide is None:
            return
        animation, self._glide = self._glide, None
        animation.stop()
        for token_id, _, (x1, y1) in self._glide_targets:
            if token_id in self.model.tokens:
                self.model.move_token(token_id, x1, y1)
        self._glide_targets = []
        if not self.dragging:
            self._end_motion()  # Ende des Gleitens = Ablegen (E-065, H2)

    def stop_glide(self) -> None:
        """Gleiten an der aktuellen Stelle anhalten (Token wird neu gegriffen)."""
        if self._glide is None:
            return
        animation, self._glide = self._glide, None
        animation.stop()
        self._glide_targets = []

    def _draw_fog(self, levels=None) -> None:
        """Zugedeckte Maskenpunkte halbtransparent schwarz, aufgedeckte durchsichtig.
        Mit Stufen (Sicht an): dunkel ist, was die Spieler nicht sehen (Stufe 0)."""
        fog = self.model.fog
        covered = ~fog.mask_copy() if levels is None else levels == 0
        self._fog.setPixmap(self._mask_pixmap(covered, (0, DM_FOG_ALPHA << 24)))

    def covered_at(self, x: float, y: float) -> bool:
        """Für Tests: ist die DM-Fog-Ebene an dieser Kartenstelle dunkel?"""
        fog = self.model.fog
        mx, my = int(x // fog.scale), int(y // fog.scale)
        image = self._fog.pixmap().toImage()
        return self._fog.isVisible() and QColor.fromRgba(image.pixel(mx, my)).alpha() > 0

    def set_player_frame(self, region: tuple[float, float, float, float] | None) -> None:
        """Rahmen des tatsächlich sichtbaren Spieler-Ausschnitts (B2). None: kein Rahmen."""
        if region is None:
            self.player_frame.setVisible(False)
            return
        self.player_frame.setRect(QRectF(*region))
        self.player_frame.setVisible(True)

    def show_brush_preview(self, x: float, y: float, radius: float, cover: bool) -> None:
        """Kreis unter dem Mauszeiger: hell = aufdecken, rot = zudecken (Shift)."""
        color = QColor("#e02020") if cover else QColor("#f0f0f0")
        self.brush_preview.setPen(QPen(color, max(radius * 0.06, 1.0)))
        self.brush_preview.setRect(x - radius, y - radius, 2 * radius, 2 * radius)
        self.brush_preview.setVisible(True)

    def hide_brush_preview(self) -> None:
        self.brush_preview.setVisible(False)

    def selected_ids(self) -> list[str]:
        return [i.token_id for i in self.scene.selectedItems() if isinstance(i, DmTokenItem)]
