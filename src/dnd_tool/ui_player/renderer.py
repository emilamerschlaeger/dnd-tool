"""Spieler-Renderer: baut die Spieler-Szene nur aus PlayerSnapshots (E-039).

Kennt das Modell nicht. Einzige Eingabe ist ``apply(snapshot)``.
Whitelist der Szene: Kartenbild, Grid-Overlay, Token-Grafiken, Fog-Fläche. Keine Texte,
keine Tooltips, keine Item-Daten.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsPathItem,
    QGraphicsPixmapItem,
    QGraphicsRectItem,
    QGraphicsScene,
)

from dnd_tool.core.player_snapshot import PlayerGrid, PlayerSnapshot, PlayerToken

Z_MAP = 0
Z_GRID = 5
Z_TOKENS = 10
Z_FOG = 100

# Startwerte bis B3 (Anzeige-Profil): Farbe und Stärke relativ zur Zellgröße
GRID_COLOR = "black"
GRID_WIDTH_FACTOR = 0.02


class PlayerTokenItem(QGraphicsEllipseItem):
    """Token-Grafik nur zur Anzeige: nicht beweglich, nicht auswählbar."""

    def __init__(self, token: PlayerToken) -> None:
        super().__init__()
        self.setZValue(Z_TOKENS)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.update_from(token)

    def update_from(self, token: PlayerToken) -> None:
        r = token.diameter / 2
        self.setRect(-r, -r, 2 * r, 2 * r)
        self.setBrush(QBrush(QColor(token.color)))
        # Randstärke relativ zur Token-Größe, keine festen Pixel
        self.setPen(QPen(QColor("black"), token.diameter * 0.03))
        self.setPos(token.x, token.y)


class FogItem(QGraphicsRectItem):
    """Undurchsichtige Fog-Fläche. Im Spielerfenster immer voll deckend (E-040)."""

    def __init__(self, rect: QRectF) -> None:
        super().__init__(rect)
        self.setZValue(Z_FOG)
        self.setBrush(QBrush(QColor("black")))
        self.setPen(Qt.PenStyle.NoPen)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)


class PlayerGridItem(QGraphicsPathItem):
    """Grid-Overlay der Spieler (K4). Liegt unter Tokens und Fog."""

    def __init__(self) -> None:
        super().__init__()
        self.setZValue(Z_GRID)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.grid: PlayerGrid | None = None

    def set_grid(self, grid: PlayerGrid | None, width: float, height: float) -> None:
        self.grid = grid
        path = QPainterPath()
        if grid is not None:
            for x1, y1, x2, y2 in grid.lines(width, height):
                path.moveTo(x1, y1)
                path.lineTo(x2, y2)
            self.setPen(QPen(QColor(GRID_COLOR), grid.cell_size * GRID_WIDTH_FACTOR))
        self.setPath(path)


class PlayerRenderer:
    """Hält die Spieler-Szene. Startzustand: vollständig zugedeckt."""

    def __init__(self, pixmap: QPixmap) -> None:
        self.scene = QGraphicsScene()
        self._map = QGraphicsPixmapItem(pixmap)
        self._map.setZValue(Z_MAP)
        self.scene.addItem(self._map)
        rect = pixmap.rect().toRectF()
        self.scene.setSceneRect(rect)
        self._fog = FogItem(rect)
        self.scene.addItem(self._fog)
        self._grid = PlayerGridItem()
        self.scene.addItem(self._grid)
        self.items: dict[str, PlayerTokenItem] = {}
        self._fog_state: tuple[bool, bytes] | None = None
        self._set_covered(True)

    @property
    def covered(self) -> bool:
        return self._fog.isVisible()

    @property
    def grid_shown(self) -> bool:
        return self._grid.isVisible() and self._grid.grid is not None

    def _set_covered(self, covered: bool) -> None:
        # Doppelt gesichert: Fog-Fläche sichtbar UND Kartenbild ausgeblendet.
        self._fog.setVisible(covered)
        self._map.setVisible(not covered)
        self._grid.setVisible(not covered)

    def apply(self, snapshot: PlayerSnapshot) -> None:
        """Gleicht die Szene über die Token-IDs mit dem Snapshot ab."""
        rect = QRectF(
            0,
            0,
            max(snapshot.map_width, self._map.pixmap().width()),
            max(snapshot.map_height, self._map.pixmap().height()),
        )
        if self._fog.rect() != rect:
            self._fog.setRect(rect)

        wanted = {t.id: t for t in snapshot.tokens}
        for token_id in [i for i in self.items if i not in wanted]:
            self.scene.removeItem(self.items.pop(token_id))
        for token_id, token in wanted.items():
            item = self.items.get(token_id)
            if item is None:
                item = PlayerTokenItem(token)
                self.scene.addItem(item)
                self.items[token_id] = item
            else:
                item.update_from(token)

        if snapshot.grid != self._grid.grid:
            self._grid.set_grid(snapshot.grid, rect.width(), rect.height())

        # Inhalt vergleichen, nicht nur die Version (Prüfung M2). Bis 7b1 zeigt das
        # Spielerfenster die Karte nur, wenn alles aufgedeckt ist (Prüfung H4).
        fog_state = (snapshot.fog.all_revealed, snapshot.fog.mask)
        if fog_state != self._fog_state:
            self._set_covered(not snapshot.fog.all_revealed)
            self._fog_state = fog_state
