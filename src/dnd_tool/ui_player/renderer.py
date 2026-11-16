"""Spieler-Renderer: baut die Spieler-Szene nur aus PlayerSnapshots (E-039).

Kennt das Modell nicht. Einzige Eingabe ist ``apply(snapshot)``.

Whitelist der Szene: Kartenkacheln (mit eingerechnetem Grid und geschwärztem
Fog), Token-Grafiken, Fog-Fläche. Keine Texte, keine Tooltips, keine Item-Daten.

Fog (F1, Einheit 7b1): Zugedeckte Stellen sind in den Kacheln selbst reines
Schwarz, nicht von einer Fläche überdeckt. Das Original-Kartenbild liegt nur
intern im Renderer und kommt nie als Element in die Szene (Prüfung M5).
"""

from __future__ import annotations

import math

import numpy as np
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsPixmapItem,
    QGraphicsRectItem,
    QGraphicsScene,
)

from dnd_tool.core.player_snapshot import PlayerGrid, PlayerSnapshot, PlayerToken
from dnd_tool.ui_common.images import TokenImageCache

Z_MAP = 0
Z_TOKENS = 10
Z_FOG = 100

TILE_SIZE = 512  # Kartenpixel pro Kachel (Prüfung M4), Vielfaches von MASK_SCALE
# Jede Kachel ragt so viele Kartenpixel in die rechte und untere Nachbarkachel, mit
# identischem Inhalt. Sonst scheint bei geglättetem Zoom an den Kachelgrenzen der
# schwarze Hintergrund als Linie durch (Fehler aus der Probesession, 2026-11-16).
TILE_OVERLAP = 4
BLACK = 0xFF000000

# Startwerte bis B3 (Anzeige-Profil): Farbe und Stärke relativ zur Zellgröße
GRID_COLOR = "black"
GRID_WIDTH_FACTOR = 0.02


class PlayerTokenImageItem(QGraphicsPixmapItem):
    """Rundes Token-Bild (T1). Kind des Tokens, liegt unter dessen Rand."""

    def __init__(self, parent: QGraphicsEllipseItem) -> None:
        super().__init__(parent)
        self.setFlag(QGraphicsPixmapItem.GraphicsItemFlag.ItemStacksBehindParent)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.setTransformationMode(Qt.TransformationMode.SmoothTransformation)


class PlayerTokenItem(QGraphicsEllipseItem):
    """Token-Grafik nur zur Anzeige: nicht beweglich, nicht auswählbar."""

    def __init__(self, token: PlayerToken, images: TokenImageCache | None = None) -> None:
        super().__init__()
        self.setZValue(Z_TOKENS)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self._images = images or TokenImageCache()
        self.image_item: PlayerTokenImageItem | None = None
        self.update_from(token)

    def update_from(self, token: PlayerToken) -> None:
        r = token.diameter / 2
        self.setRect(-r, -r, 2 * r, 2 * r)
        pixmap = None
        if token.image is not None and token.image_id is not None:
            pixmap = self._images.pixmap(token.image_id, token.image, token.diameter, token.color)
        if pixmap is None:
            # Farbkreis (ohne Bild oder kaputtes Bild, Prüfung M1)
            if self.image_item is not None:
                self.image_item.setParentItem(None)
                if self.scene() is not None:
                    self.scene().removeItem(self.image_item)
                self.image_item = None
            self.setBrush(QBrush(QColor(token.color)))
            # Randstärke relativ zur Token-Größe, keine festen Pixel
            self.setPen(QPen(QColor("black"), token.diameter * 0.03))
        else:
            if self.image_item is None:
                self.image_item = PlayerTokenImageItem(self)
            self.image_item.setPixmap(pixmap)
            # Pixmap auf genau den Durchmesser bringen (gerundete Pixelgröße ausgleichen)
            self.image_item.setScale(token.diameter / max(pixmap.width(), 1))
            self.image_item.setPos(-r, -r)
            self.setBrush(Qt.BrushStyle.NoBrush)
            self.setPen(
                QPen(QColor("black"), token.diameter * 0.03)
            )  # schwarzer Rand wie ohne Bild
        self.setPos(token.x, token.y)


class FogItem(QGraphicsRectItem):
    """Undurchsichtige Fog-Fläche für vollständig zugedeckt oder gesperrt (E-040, E-042)."""

    def __init__(self, rect: QRectF) -> None:
        super().__init__(rect)
        self.setZValue(Z_FOG)
        self.setBrush(QBrush(QColor("black")))
        self.setPen(Qt.PenStyle.NoPen)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)


class PlayerTileItem(QGraphicsPixmapItem):
    """Eine Kachel des Spielerbilds: Karte, Grid und geschwärzter Fog in einem Bild."""

    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        self.setZValue(Z_MAP)
        self.setPos(x, y)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)


class PlayerRenderer:
    """Hält die Spieler-Szene. Startzustand: vollständig zugedeckt."""

    def __init__(self, pixmap: QPixmap) -> None:
        # Original nur intern, nie in der Szene (Prüfung M5)
        self._source = pixmap.toImage().convertToFormat(QImage.Format.Format_RGB32)
        self._width = self._source.width()
        self._height = self._source.height()
        self.scene = QGraphicsScene()
        rect = QRectF(0, 0, self._width, self._height)
        self.scene.setSceneRect(rect)
        self._fog = FogItem(rect)
        self.scene.addItem(self._fog)
        self._tiles: dict[tuple[int, int], PlayerTileItem] = {}
        for ty in range(math.ceil(self._height / TILE_SIZE)):
            for tx in range(math.ceil(self._width / TILE_SIZE)):
                tile = PlayerTileItem(tx * TILE_SIZE, ty * TILE_SIZE)
                tile.setVisible(False)
                self.scene.addItem(tile)
                self._tiles[(tx, ty)] = tile
        self.items: dict[str, PlayerTokenItem] = {}
        self.images = TokenImageCache()  # nur Bilder aus Snapshots (E-048)
        # Stand, mit dem die Kacheln zuletzt berechnet wurden (nicht nur die Version, M2)
        self._rendered_mask: np.ndarray | None = None
        self._rendered_grid: PlayerGrid | None = None
        self._grid: PlayerGrid | None = None
        self.tiles_rendered = 0  # Zähler für Tests der Teil-Neuberechnung (M3)
        self._set_covered(True)

    # --- Zustand ---

    @property
    def covered(self) -> bool:
        """Vollständig zugedeckt: schwarze Fläche, keine Kacheln."""
        return self._fog.isVisible()

    @property
    def map_shown(self) -> bool:
        return any(tile.isVisible() for tile in self._tiles.values())

    @property
    def grid_shown(self) -> bool:
        return self._grid is not None and not self.covered

    def _set_covered(self, covered: bool) -> None:
        # Doppelt gesichert: Fog-Fläche sichtbar UND alle Kacheln ausgeblendet.
        self._fog.setVisible(covered)
        for tile in self._tiles.values():
            tile.setVisible(not covered)

    # --- Abgleich ---

    def apply(self, snapshot: PlayerSnapshot) -> None:
        """Gleicht Tokens über die IDs ab und berechnet geänderte Kacheln neu."""
        wanted = {t.id: t for t in snapshot.tokens}
        for token_id in [i for i in self.items if i not in wanted]:
            self.scene.removeItem(self.items.pop(token_id))
        for token_id, token in wanted.items():
            item = self.items.get(token_id)
            if item is None:
                item = PlayerTokenItem(token, self.images)
                self.scene.addItem(item)
                self.items[token_id] = item
            else:
                item.update_from(token)
        # Bilder von Tokens, die nicht mehr im Snapshot stehen, sofort vergessen
        self.images.keep_only({t.image_id for t in snapshot.tokens if t.image_id})

        self._grid = snapshot.grid
        fog = snapshot.fog
        if fog.all_covered or not fog.mask:
            self._set_covered(True)
            return
        mask = np.frombuffer(fog.mask, dtype=np.uint8).reshape(fog.mask_height, fog.mask_width)
        scale = fog.mask_scale
        if TILE_SIZE % scale or math.ceil(self._width / scale) != fog.mask_width:
            self._set_covered(True)  # Maske passt nicht: lieber nichts zeigen
            return
        dirty = self._dirty_tiles(mask, snapshot.grid, scale)
        for key in dirty:
            self._render_tile(key, mask, snapshot.grid, scale)
        if dirty or self._rendered_mask is None:
            self._rendered_mask = mask.copy()
            self._rendered_grid = snapshot.grid
        self._set_covered(False)

    def _dirty_tiles(
        self, mask: np.ndarray, grid: PlayerGrid | None, scale: int
    ) -> list[tuple[int, int]]:
        """Kacheln, deren Maske oder Grid sich seit der letzten Berechnung geändert hat.
        Gilt für Aufdecken und Zudecken gleichermaßen (Prüfung M3)."""
        old = self._rendered_mask
        if old is None or old.shape != mask.shape or grid != self._rendered_grid:
            return list(self._tiles)
        diff = old != mask
        if not diff.any():
            return []
        step = TILE_SIZE // scale
        overlap = -(-TILE_OVERLAP // scale)  # Maskenpunkte im Überlappungsstreifen
        rows, cols = np.nonzero(diff)
        dirty: set[tuple[int, int]] = set()
        for r, c in zip(rows.tolist(), cols.tolist(), strict=True):
            # Ein Punkt gehört zu seiner Kachel und, wenn er im Überlappungsstreifen
            # liegt, auch zur linken bzw. oberen Nachbarkachel
            txs = {c // step} | ({c // step - 1} if c % step < overlap and c >= step else set())
            tys = {r // step} | ({r // step - 1} if r % step < overlap and r >= step else set())
            dirty.update((tx, ty) for tx in txs for ty in tys)
        return sorted(dirty)

    def _render_tile(
        self,
        key: tuple[int, int],
        mask: np.ndarray,
        grid: PlayerGrid | None,
        scale: int,
    ) -> None:
        tx, ty = key
        x0, y0 = tx * TILE_SIZE, ty * TILE_SIZE
        w = min(TILE_SIZE + TILE_OVERLAP, self._width - x0)
        h = min(TILE_SIZE + TILE_OVERLAP, self._height - y0)
        image = self._source.copy(x0, y0, w, h)
        if grid is not None:
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            painter.setPen(QPen(QColor(GRID_COLOR), grid.cell_size * GRID_WIDTH_FACTOR))
            painter.translate(-x0, -y0)
            for x1, y1, x2, y2 in grid.lines(self._width, self._height):
                if x1 == x2 and not (x0 - 10 <= x1 <= x0 + w + 10):
                    continue
                if y1 == y2 and not (y0 - 10 <= y1 <= y0 + h + 10):
                    continue
                painter.drawLine(round(x1), round(y1), round(x2), round(y2))
            painter.end()
        # Zugedeckte Stellen auf reines Schwarz setzen, blockweise, ohne Glättung.
        # Das geschieht nach dem Grid, damit keine Rasterlinie im Schwarzen bleibt (M1).
        sub = mask[
            y0 // scale : math.ceil((y0 + h) / scale), x0 // scale : math.ceil((x0 + w) / scale)
        ]
        covered = np.repeat(np.repeat(sub == 0, scale, axis=0), scale, axis=1)[:h, :w]
        pixels = np.frombuffer(image.bits(), dtype=np.uint32).reshape(h, image.bytesPerLine() // 4)
        pixels[:, :w][covered] = BLACK
        self._tiles[key].setPixmap(QPixmap.fromImage(image))
        self.tiles_rendered += 1
