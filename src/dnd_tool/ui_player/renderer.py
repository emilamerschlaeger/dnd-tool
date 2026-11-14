"""Spieler-Renderer: baut die Spieler-Szene nur aus PlayerSnapshots (E-039).

Kennt das Modell nicht. Einzige Eingabe ist ``apply(snapshot)``.
Whitelist der Szene: Kartenbild, Token-Grafiken, Fog-Fläche. Keine Texte,
keine Tooltips, keine Item-Daten.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPixmap
from PySide6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsPixmapItem,
    QGraphicsRectItem,
    QGraphicsScene,
)

from dnd_tool.core.player_snapshot import PlayerSnapshot, PlayerToken

Z_MAP = 0
Z_TOKENS = 10
Z_FOG = 100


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
        self.items: dict[str, PlayerTokenItem] = {}
        self._fog_state: tuple[int, bool] | None = None
        self._set_covered(True)

    @property
    def covered(self) -> bool:
        return self._fog.isVisible()

    def _set_covered(self, covered: bool) -> None:
        # Doppelt gesichert: Fog-Fläche sichtbar UND Kartenbild ausgeblendet.
        self._fog.setVisible(covered)
        self._map.setVisible(not covered)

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

        fog_state = (snapshot.fog.version, snapshot.fog.all_covered)
        if fog_state != self._fog_state:
            self._set_covered(snapshot.fog.all_covered)
            self._fog_state = fog_state
