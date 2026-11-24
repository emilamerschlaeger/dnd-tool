"""Spieler-Renderer: baut die Spieler-Szene nur aus PlayerSnapshots (E-039).

Kennt das Modell nicht. Einzige Eingabe ist ``apply(snapshot)``.

Whitelist der Szene: Kartenkacheln (mit eingerechnetem Grid und geschwärztem
Fog), Token-Grafiken, Fog-Fläche, Zuschnitt-Ebene der Tokens (F8) und die
Überblendung (25c): Bild der alten Stufe als Kind einer Kachel und eine Fläche in
der Fog-Farbe nach "zugedeckt". Keine Texte, keine Tooltips, keine Item-Daten.

Fog (F1, Einheit 7b1): Zugedeckte Stellen sind in den Kacheln selbst einfarbig in
der Fog-Farbe (bis B3 immer Schwarz, E-054), nicht von einer Fläche überdeckt. Das
Original-Kartenbild liegt nur intern im Renderer und kommt nie als Element in die
Szene (Prüfung M5).

Anzeige (B3): Helligkeit und Kontrast wirken nur auf das Kartenbild jeder Kachel,
vor Grid und Schwärzung. Zugedeckte Pixel, Fog-Fläche und Fensterhintergrund haben
genau die Fog-Farbe, voll deckend.
"""

from __future__ import annotations

import math
import time
from functools import lru_cache

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (
    QBitmap,
    QBrush,
    QColor,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRegion,
    QTransform,
)
from PySide6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsPixmapItem,
    QGraphicsRectItem,
    QGraphicsScene,
)

from dnd_tool.core.player_snapshot import PlayerGrid, PlayerSnapshot, PlayerToken
from dnd_tool.ui_common.images import TokenImageCache
from dnd_tool.ui_player.display import PlayerDisplay

Z_MAP = 0
Z_COVER_FADE = 5  # Fog-Fläche der Überblendung nach "zugedeckt": über der Karte, unter Tokens
Z_TOKENS = 10
Z_FOG = 100
# Spielerfiguren über den zugeschnittenen Tokens (F8) und über der deckenden Fog-Fläche,
# damit sie auch bei ganz zugedecktem, freigegebenem Bild zu sehen sind (E-080, M1 der
# Prüfung nach F8). Gesperrt enthält der Snapshot keine Tokens, das Bild bleibt schwarz.
Z_PLAYERS = 150

TILE_SIZE = 512  # Kartenpixel pro Kachel (Prüfung M4), Vielfaches von MASK_SCALE
# Jede Kachel ragt so viele Kartenpixel in die rechte und untere Nachbarkachel, mit
# identischem Inhalt. Sonst scheint bei geglättetem Zoom an den Kachelgrenzen der
# schwarze Hintergrund als Linie durch (Fehler aus der Probesession, 2026-11-16).
TILE_OVERLAP = 4


def opaque_argb(rgb: str) -> int:
    """Farbe als ARGB-Pixel, immer voll deckend (P4)."""
    return 0xFF000000 | (QColor(rgb).rgb() & 0x00FFFFFF)


def tone_table(brightness: int, contrast: int) -> np.ndarray:
    """Umrechnung pro Farbkanal (B3): v' = clip((v/255 - 0,5) * c + 0,5 + b) * 255,
    auf die nächste ganze Zahl gerundet. 0 % / 100 % ergibt jeden Wert unverändert."""
    v = np.arange(256, dtype=np.float64) / 255
    out = ((v - 0.5) * (contrast / 100) + 0.5 + brightness / 100) * 255
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


@lru_cache(maxsize=4)
def _pair_tables(brightness: int, contrast: int) -> tuple[np.ndarray, np.ndarray]:
    """Umrechnung für je zwei Bytes auf einmal (doppelt so schnell wie pro Byte).
    RGB32 liegt als B, G, R, A im Speicher: Paar (B, G) und Paar (R, A), A bleibt 255."""
    table = tone_table(brightness, contrast).astype(np.uint16)
    index = np.arange(65536)
    low = table[index & 255]
    blue_green = low | (table[index >> 8] << 8)
    red_alpha = low | np.uint16(0xFF00)
    return blue_green.astype(np.uint16), red_alpha.astype(np.uint16)


def apply_tone(raw: np.ndarray, width: int, brightness: int, contrast: int) -> None:
    """Helligkeit und Kontrast auf die Zeilen eines RGB32-Bilds (Bytes), an Ort und Stelle."""
    blue_green, red_alpha = _pair_tables(brightness, contrast)
    pairs = raw[:, : width * 4].view(np.uint16)
    pairs[:, 0::2] = blue_green[pairs[:, 0::2]]
    pairs[:, 1::2] = red_alpha[pairs[:, 1::2]]


def explored_channel(value: np.ndarray, fog: int, dim: int) -> np.ndarray:
    """Formel "erkundet" pro Farbkanal (25a, Prüfbefund M5): mit der Fog-Farbe mischen,
    in float32 gerechnet, gerundet. Grundlage der Tabelle, auch für Tests."""
    share = dim / 100
    mixed = value.astype(np.float32) * (1 - share) + np.float32(fog) * share
    return np.clip(np.round(mixed), 0, 255).astype(np.uint8)


@lru_cache(maxsize=8)
def _explored_tables(fog_argb: int, dim: int) -> tuple[np.ndarray, np.ndarray]:
    """Mischung "erkundet" als Tabelle für je zwei Bytes (25c, M4): (B, G) im unteren und
    (R, A) im oberen Halbwort eines Pixels. A bleibt 255. Gleiche Werte wie die Formel."""
    v = np.arange(256)
    blue = explored_channel(v, fog_argb & 0xFF, dim).astype(np.uint32)
    green = explored_channel(v, (fog_argb >> 8) & 0xFF, dim).astype(np.uint32)
    red = explored_channel(v, (fog_argb >> 16) & 0xFF, dim).astype(np.uint32)
    index = np.arange(65536)
    low = blue[index & 255] | (green[index >> 8] << 8)
    high = (red[index & 255] | np.uint32(0xFF00)) << 16
    return low.astype(np.uint32), high.astype(np.uint32)


def mix_explored(pixels: np.ndarray, fog_argb: int, dim: int) -> np.ndarray:
    """ARGB-Pixel (uint32, voll deckend) mit der Fog-Farbe mischen, über die Tabelle."""
    low, high = _explored_tables(fog_argb, dim)
    return low[pixels & 0xFFFF] | high[pixels >> 16]


def upsample_levels(sub: np.ndarray, scale: int, h: int, w: int) -> np.ndarray:
    """Stufen eines Maskenausschnitts auf Kartenpixel hochrechnen, blockweise ohne Glättung.
    Eine Rechnung für neue und alte Stufen (Prüfbefund H3 zu 25c)."""
    hs, ws = sub.shape
    big = np.broadcast_to(sub[:, None, :, None], (hs, scale, ws, scale))
    return big.reshape(hs * scale, ws * scale)[:h, :w]


class PlayerTokenImageItem(QGraphicsPixmapItem):
    """Rundes Token-Bild (T1). Kind des Tokens, liegt unter dessen Rand."""

    def __init__(self, parent: QGraphicsEllipseItem) -> None:
        super().__init__(parent)
        self.setFlag(QGraphicsPixmapItem.GraphicsItemFlag.ItemStacksBehindParent)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.setTransformationMode(Qt.TransformationMode.SmoothTransformation)


class PlayerTokenItem(QGraphicsEllipseItem):
    """Token-Grafik nur zur Anzeige: nicht beweglich, nicht auswählbar."""

    def __init__(
        self, token: PlayerToken, images: TokenImageCache | None = None, scale: float = 1.0
    ) -> None:
        super().__init__()
        self.setZValue(Z_TOKENS)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self._images = images or TokenImageCache()
        self.image_item: PlayerTokenImageItem | None = None
        self.update_from(token, scale)

    def update_from(self, token: PlayerToken, scale: float = 1.0) -> None:
        # Token-Größe nur bei den Spielern (B3), um die Mitte. Die Token-Regel in project()
        # rechnet mit dem Feld und bleibt davon unberührt (E-081, N2 nach F8: hingenommen).
        diameter = token.diameter * scale
        r = diameter / 2
        self.setRect(-r, -r, 2 * r, 2 * r)
        pixmap = None
        if token.image is not None and token.image_id is not None:
            pixmap = self._images.pixmap(token.image_id, token.image, diameter, token.color)
        if pixmap is None:
            # Farbkreis (ohne Bild oder kaputtes Bild, Prüfung M1)
            if self.image_item is not None:
                self.image_item.setParentItem(None)
                if self.scene() is not None:
                    self.scene().removeItem(self.image_item)
                self.image_item = None
            self.setBrush(QBrush(QColor(token.color)))
            # Randstärke relativ zur Token-Größe, keine festen Pixel
            self.setPen(QPen(QColor("black"), diameter * 0.03))
        else:
            if self.image_item is None:
                self.image_item = PlayerTokenImageItem(self)
            self.image_item.setPixmap(pixmap)
            # Pixmap auf genau den Durchmesser bringen (gerundete Pixelgröße ausgleichen)
            self.image_item.setScale(diameter / max(pixmap.width(), 1))
            self.image_item.setPos(-r, -r)
            self.setBrush(Qt.BrushStyle.NoBrush)
            self.setPen(QPen(QColor("black"), diameter * 0.03))  # schwarzer Rand wie ohne Bild
        self.setPos(token.x, token.y)


class TokenClipLayer(QGraphicsItem):
    """Ebene für Tokens außer Spielerfiguren (F8): schneidet sie auf den aktuell gesehenen
    Bereich zu (Stufe 2). Zeichnet selbst nichts, nimmt keine Klicks an."""

    def __init__(self) -> None:
        super().__init__()
        self.setZValue(Z_TOKENS)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemClipsChildrenToShape)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemHasNoContents)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self._path = QPainterPath()

    def set_region(self, path: QPainterPath) -> None:
        self.prepareGeometryChange()
        self._path = path

    def boundingRect(self) -> QRectF:  # noqa: N802 (Qt-Name)
        return self._path.boundingRect()

    def shape(self) -> QPainterPath:
        return self._path

    def paint(self, painter, option, widget=None) -> None:
        pass


def blocky_region(levels: np.ndarray, scale: int) -> QPainterPath:
    """Bereich der Stufe 2 als Treppe aus Maskenblöcken, in Kartenpixeln (F8, bis 27c)."""
    seen = levels == 2
    if not seen.any():
        return QPainterPath()
    h, w = seen.shape
    # 1 Bit pro Punkt: gesetzte Bits sind der gesehene Bereich
    packed = np.packbits(seen, axis=1)  # höchstes Bit zuerst, wie Format_Mono
    data = packed.tobytes()  # lokal halten, solange QImage den Puffer liest
    image = QImage(data, w, h, packed.shape[1], QImage.Format.Format_Mono).copy()
    # QBitmap: schwarz (color1) gehört zur Region. Bit 1 = gesehen = schwarz
    image.setColorTable([0xFFFFFFFF, 0xFF000000])
    region = QRegion(QBitmap.fromImage(image))
    path = QPainterPath()
    path.addRegion(region)
    return QTransform.fromScale(scale, scale).map(path)


# Glatte Schnittkante (E-079, Einheit 27c): erst um einen Block nach innen verkleinern
# (alle 8 Nachbarn, sonst berührt ein behaltener Block das Ungesehene an einer Ecke),
# dann Ecken mit fester Schnittweite abschneiden. Jede Abweichung von der verkleinerten
# Treppe bleibt unter einem Block, die Kante liegt damit immer im Gesehenen.
CLIP_CUTS = (0.5, 0.25)  # Schnittweite je Durchgang in Blöcken (Abweichung zusammen < 1)


def erode_blocks(seen: np.ndarray) -> np.ndarray:
    """Nur Blöcke, deren 8 Nachbarn ebenfalls gesehen sind. Außerhalb der Karte zählt
    als ungesehen."""
    h, w = seen.shape
    padded = np.zeros((h + 2, w + 2), dtype=bool)
    padded[1:-1, 1:-1] = seen
    out = seen.copy()
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            out &= padded[dy : dy + h, dx : dx + w]
    return out


def outline_loops(inside: np.ndarray) -> list[np.ndarray]:
    """Umrisse als geschlossene Linienzüge auf dem Blockraster (Ecken in Blockkoordinaten,
    x nach rechts, y nach unten), nur an Richtungswechseln. Das Innere liegt rechts der
    Laufrichtung. Löcher sind eigene Linienzüge."""
    h, w = inside.shape
    padded = np.zeros((h + 2, w + 2), dtype=bool)
    padded[1:-1, 1:-1] = inside
    core = padded[1:-1, 1:-1]
    # Randkanten je Richtung: (Startecke x, y), Richtung 0 rechts, 1 runter, 2 links, 3 hoch
    starts, dirs = [], []
    rows, cols = np.nonzero(core & ~padded[:-2, 1:-1])  # oben offen: nach rechts
    starts.append(np.stack([cols, rows], 1))
    dirs.append(np.zeros(len(rows), dtype=np.int8))
    rows, cols = np.nonzero(core & ~padded[1:-1, 2:])  # rechts offen: nach unten
    starts.append(np.stack([cols + 1, rows], 1))
    dirs.append(np.ones(len(rows), dtype=np.int8))
    rows, cols = np.nonzero(core & ~padded[2:, 1:-1])  # unten offen: nach links
    starts.append(np.stack([cols + 1, rows + 1], 1))
    dirs.append(np.full(len(rows), 2, dtype=np.int8))
    rows, cols = np.nonzero(core & ~padded[1:-1, :-2])  # links offen: nach oben
    starts.append(np.stack([cols, rows + 1], 1))
    dirs.append(np.full(len(rows), 3, dtype=np.int8))
    start = np.concatenate(starts)
    direction = np.concatenate(dirs)
    if len(start) == 0:
        return []
    step = np.array([(1, 0), (0, 1), (-1, 0), (0, -1)])
    width = w + 2
    keys = (start[:, 1] * width + start[:, 0]).tolist()
    outgoing: dict[int, list[int]] = {}
    for index, key in enumerate(keys):
        outgoing.setdefault(key, []).append(index)
    used = np.zeros(len(start), dtype=bool)
    dir_list = direction.tolist()
    loops = []
    for first in range(len(start)):
        if used[first]:
            continue
        points = []
        index = first
        while not used[index]:
            used[index] = True
            d = dir_list[index]
            x, y = start[index]
            nx, ny = x + step[d][0], y + step[d][1]
            options = [i for i in outgoing[ny * width + nx] if not used[i]]
            if not options:
                # Zurück am Start: die Startecke nur, wenn sich dort die Richtung ändert
                if dir_list[first] != d:
                    points.append((nx, ny))
                break
            if len(options) > 1:
                # Berührung über eine Ecke: rechts abbiegen, getrennte Umrisse (Inneres rechts)
                options.sort(key=lambda i, d=d: (dir_list[i] - d) % 4 != 1)
            nxt = options[0]
            if dir_list[nxt] != d:
                points.append((nx, ny))  # Ecke nur bei Richtungswechsel
            index = nxt
        if len(points) >= 3:
            loops.append(np.array(points, dtype=np.float64))
    return loops


def cut_corners(loop: np.ndarray, cut: float) -> np.ndarray:
    """Jede Ecke durch zwei Punkte im Abstand ``cut`` (höchstens halbe Kantenlänge)
    ersetzen. Die neue Kante weicht höchstens ``cut`` von der alten Ecke ab."""
    nxt = np.roll(loop, -1, axis=0)
    edge = nxt - loop
    length = np.hypot(edge[:, 0], edge[:, 1])[:, None]
    unit = edge / np.maximum(length, 1e-12)
    dist = np.minimum(cut, length / 2)
    after_start = loop + unit * dist  # Punkt nach dem Anfang jeder Kante
    before_end = nxt - unit * dist  # Punkt vor dem Ende jeder Kante
    out = np.empty((2 * len(loop), 2))
    out[0::2] = after_start
    out[1::2] = before_end
    return out


def token_box(x: float, y: float, diameter: float) -> tuple[float, float, float, float]:
    """Fläche, auf die ein Token zeichnen kann (Kreis samt Rand), in Kartenpixeln."""
    half = diameter / 2 + diameter * 0.03 + 1  # Rand ist 3 % breit, zur Hälfte außen
    return (x - half, y - half, x + half, y + half)


def seen_region(
    levels: np.ndarray,
    scale: int,
    boxes: tuple[tuple[float, float, float, float], ...] | None = None,
) -> QPainterPath:
    """Bereich der Stufe 2 als Pfad in Kartenpixeln mit glatter Kante, ganz innerhalb der
    Treppe (F8, E-079, Einheit 27c). Mit ``boxes`` nur in diesen Fenstern (Token-Flächen),
    außerhalb leer. Jedes Fenster bekommt zwei Blöcke Rand, damit das Verkleinern an der
    Fenstergrenze die Token-Fläche nicht berührt."""
    seen = levels == 2
    h, w = seen.shape
    if boxes is None:
        parts = [((0, 0, w, h), [(0, 0, w, h)])]
    else:
        rects = []
        for x0, y0, x1, y1 in boxes:
            c0, r0 = max(int(x0 // scale) - 2, 0), max(int(y0 // scale) - 2, 0)
            c1, r1 = min(int(x1 // scale) + 3, w), min(int(y1 // scale) + 3, h)
            if c0 < c1 and r0 < r1:
                rects.append((c0, r0, c1, r1))
        parts = _window_groups(rects)
    path = QPainterPath()
    path.setFillRule(Qt.FillRule.OddEvenFill)
    for (c0, r0, c1, r1), members in parts:
        # Nur der Ausschnitt einer Gruppe sich berührender Fenster: Gruppen haben keine
        # gemeinsamen Blöcke, ihre Umrisse überlagern sich nie (Zeit, 27c)
        window = np.zeros((r1 - r0, c1 - c0), dtype=bool)
        for a0, b0, a1, b1 in members:
            window[b0 - r0 : b1 - r0, a0 - c0 : a1 - c0] = True
        inside = erode_blocks(seen[r0:r1, c0:c1] & window)
        if not inside.any():
            continue
        for loop in outline_loops(inside):
            for cut in CLIP_CUTS:
                loop = cut_corners(loop, cut)
            loop = (loop + (c0, r0)) * scale  # Blockkoordinaten in Kartenpixel
            path.addPolygon(QPolygonF([QPointF(x, y) for x, y in loop.tolist()]))
            path.closeSubpath()
    return path


def _window_groups(rects: list[tuple[int, int, int, int]]) -> list[tuple[tuple, list]]:
    """Fenster, die sich überlappen oder berühren, zu Gruppen mit gemeinsamem Ausschnitt."""
    groups: list[tuple[list[int], list]] = []
    for rect in rects:
        box = list(rect)
        members = [rect]
        merged = True
        while merged:
            merged = False
            for group in groups:
                gb = group[0]
                if box[0] <= gb[2] and gb[0] <= box[2] and box[1] <= gb[3] and gb[1] <= box[3]:
                    groups.remove(group)
                    box = [
                        min(box[0], gb[0]),
                        min(box[1], gb[1]),
                        max(box[2], gb[2]),
                        max(box[3], gb[3]),
                    ]
                    members += group[1]
                    merged = True
                    break
        groups.append((box, members))
    return [(tuple(box), members) for box, members in groups]


class FogItem(QGraphicsRectItem):
    """Undurchsichtige Fog-Fläche für vollständig zugedeckt oder gesperrt (E-040, E-042),
    in der Fog-Farbe (E-054)."""

    def __init__(self, rect: QRectF, rgb: str = "#000000") -> None:
        super().__init__(rect)
        self.setZValue(Z_FOG)
        self.set_color(rgb)
        self.setPen(Qt.PenStyle.NoPen)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)

    def set_color(self, rgb: str) -> None:
        self.setBrush(QBrush(QColor.fromRgba(opaque_argb(rgb))))


class PlayerTileItem(QGraphicsPixmapItem):
    """Eine Kachel des Spielerbilds: Karte, Grid und geschwärzter Fog in einem Bild."""

    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        self.setZValue(Z_MAP)
        self.setPos(x, y)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        # Geglättet verkleinern: Ungeglättet fallen dünne Grid-Linien je nach Zoom
        # zwischen die Bildpunkte (Abnahme M1b, Rückmeldung 2)
        self.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        # Geglättetes Verkleinern einmal pro Zoomstufe statt bei jedem Neuzeichnen
        self.setCacheMode(QGraphicsPixmapItem.CacheMode.DeviceCoordinateCache)


class PlayerFadeItem(QGraphicsPixmapItem):
    """Überblendung einer Kachel (F3, 25c, E-083): Kind der Kachel, also unter allen
    Tokens. Enthält nur an heller gewordenen Punkten und an Punkten von sichtbar zu
    erkundet (Nachtrag 25c) das Bild der alten Stufe, sonst durchsichtig. Zu "unbekannt"
    nie. Blendet von deckend nach durchsichtig aus."""

    def __init__(self, parent: PlayerTileItem, pixmap: QPixmap) -> None:
        # Kind der Kachel: Im Überlappungsstreifen liegt die später eingefügte Nachbarkachel
        # (gleiches Z, Kacheln zeilenweise eingefügt) darüber, mit eigener Überblendung und
        # identischem Inhalt. Geprüft im Test zum Überlappungsstreifen (N5 nach 25c).
        super().__init__(pixmap, parent)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self.setCacheMode(QGraphicsPixmapItem.CacheMode.DeviceCoordinateCache)


class CoverFadeItem(QGraphicsRectItem):
    """Fog-Fläche, die nach "zugedeckt" über der ganzen Karte ausblendet (Entscheidung M3,
    Prüfbefund N9 nach 25c). Über allen Kacheln, unter allen Tokens. Zeigt nur die
    Fog-Farbe, keine Daten."""

    def __init__(self, rect: QRectF, rgb: str) -> None:
        super().__init__(rect)
        self.setZValue(Z_COVER_FADE)
        self.setPen(Qt.PenStyle.NoPen)
        self.setBrush(QBrush(QColor.fromRgba(opaque_argb(rgb))))
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)


COVER_FADE = "zugedeckt"  # Schlüssel der Fog-Fläche unter den laufenden Überblendungen
FADE_TICK_MS = 16  # Takt der Überblendung, die Deckkraft folgt der vergangenen Zeit


class PlayerRenderer:
    """Hält die Spieler-Szene. Startzustand: vollständig zugedeckt."""

    def __init__(self, pixmap: QPixmap, display: PlayerDisplay | None = None) -> None:
        # Anzeige schon beim Anlegen, auch nach Kartenwechsel und Laden (M6)
        self._display = display or PlayerDisplay()
        self._last_snapshot: PlayerSnapshot | None = None
        # Original nur intern, nie in der Szene (Prüfung M5)
        self._source = pixmap.toImage().convertToFormat(QImage.Format.Format_RGB32)
        self._width = self._source.width()
        self._height = self._source.height()
        self.scene = QGraphicsScene()
        rect = QRectF(0, 0, self._width, self._height)
        self.scene.setSceneRect(rect)
        self._fog = FogItem(rect, self._display.fog_rgb)
        self.scene.addItem(self._fog)
        self._tiles: dict[tuple[int, int], PlayerTileItem] = {}
        for ty in range(math.ceil(self._height / TILE_SIZE)):
            for tx in range(math.ceil(self._width / TILE_SIZE)):
                tile = PlayerTileItem(tx * TILE_SIZE, ty * TILE_SIZE)
                tile.setVisible(False)
                self.scene.addItem(tile)
                self._tiles[(tx, ty)] = tile
        self.items: dict[str, PlayerTokenItem] = {}
        # F8: Tokens außer Spielerfiguren nur im aktuell gesehenen Bereich
        self.clip_layer = TokenClipLayer()
        self.scene.addItem(self.clip_layer)
        self._clip_key: tuple | None = None  # (Stufen, Token-Flächen) des Zuschnitts
        self.images = TokenImageCache()  # nur Bilder aus Snapshots (E-048)
        # Stand, mit dem die Kacheln zuletzt berechnet wurden (nicht nur die Version, M2)
        self._rendered_mask: np.ndarray | None = None
        self._rendered_grid: PlayerGrid | None = None
        self._rendered_state: tuple | None = None  # Anzeige-Stand der Kacheln (M2)
        self._grid: PlayerGrid | None = None
        self.tiles_rendered = 0  # Zähler für Tests der Teil-Neuberechnung (M3)
        # Überblendung (25c): laufende Überblendungen pro Kachel mit Startzeit und Dauer.
        # Ein Taktgeber für alle (M7), Uhr für Tests austauschbar.
        self.clock = time.monotonic
        # Schlüssel: Kachel, oder COVER_FADE für die Fog-Fläche nach "zugedeckt"
        self._fades: dict[object, tuple[QGraphicsItem, float, float]] = {}
        self._fade_timer = QTimer()
        self._fade_timer.setInterval(FADE_TICK_MS)
        self._fade_timer.timeout.connect(self._tick_fades)
        self._disposed = False
        # Nach "zugedeckt" blendet die Karte aus der Fog-Farbe ein (Entscheidung M3)
        self._was_covered = True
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

    # --- Anzeige (B3) ---

    @property
    def display(self) -> PlayerDisplay:
        return self._display

    def set_display(self, display: PlayerDisplay) -> None:
        """Neue Darstellung. Läuft immer über den letzten Snapshot (P5): Eine gesperrte
        oder ganz zugedeckte Szene bleibt dabei zugedeckt."""
        old = self._display
        self._display = display
        self._fog.set_color(display.fog_rgb)
        if old.token_scale != display.token_scale:
            self.images.drop_sizes()  # alte Durchmesser verwerfen (M4)
        if self._last_snapshot is not None:
            self.apply(self._last_snapshot)

    # --- Abgleich ---

    def apply(self, snapshot: PlayerSnapshot) -> None:
        """Gleicht Tokens über die IDs ab und berechnet geänderte Kacheln neu."""
        self._last_snapshot = snapshot
        scale = self._display.token_scale / 100
        wanted = {t.id: t for t in snapshot.tokens}
        for token_id in [i for i in self.items if i not in wanted]:
            self.scene.removeItem(self.items.pop(token_id))
        for token_id, token in wanted.items():
            item = self.items.get(token_id)
            if item is None:
                item = PlayerTokenItem(token, self.images, scale)
                self.scene.addItem(item)
                self.items[token_id] = item
            else:
                item.update_from(token, scale)
            # F8: Spielerfiguren ganz und über der Zuschnitt-Ebene, alle anderen darin
            parent = None if token.player else self.clip_layer
            if item.parentItem() is not parent:
                item.setParentItem(parent)
            item.setZValue(Z_PLAYERS if token.player else Z_TOKENS)
        self._update_clip(snapshot)
        # Bilder von Tokens, die nicht mehr im Snapshot stehen, sofort vergessen
        self.images.keep_only({t.image_id for t in snapshot.tokens if t.image_id})

        self._grid = snapshot.grid
        mask = self._levels_of(snapshot)
        if mask is None:
            # Zugedeckt, gesperrt oder unpassend: zuerst jede Überblendung abräumen (M1)
            self._clear_fades()
            self._was_covered = True
            self._set_covered(True)
            return
        scale = snapshot.fog.mask_scale
        if self._display.tile_state != self._rendered_state:
            self._clear_fade(COVER_FADE)  # Fog-Fläche in alter Farbe: weg (N3, N9)
        dirty = self._dirty_tiles(mask, snapshot.grid, scale)
        old = self._rendered_mask
        fading_on = self._display.fade_ms > 0 and not self._disposed
        now = self.clock()  # eine Startzeit für alle Kacheln eines Abgleichs (N1)
        if self._was_covered:
            # Nach "zugedeckt" aus der Fog-Farbe einblenden (M3): alte Stufe ist überall 0.
            # Eine Fläche in der Fog-Farbe über allen Kacheln statt eines Bilds pro Kachel,
            # pixelgleich, ohne Speicher und Rechenzeit (Prüfbefund N9 nach 25c)
            dirty = list(self._tiles)
            old = None
            if fading_on:
                self._start_cover_fade(now)
        elif old is not None and old.shape != mask.shape:
            old = None
        fade = fading_on and old is not None
        for key in dirty:
            # Nur Kacheln mit geänderten Stufen oder Anzeige verlieren ihre Überblendung (M2)
            self._clear_fade(key)
            overlay = self._render_tile(key, mask, snapshot.grid, scale, old if fade else None)
            if overlay is not None:
                self._start_fade(key, overlay, now)
        if dirty or self._rendered_mask is None:
            self._rendered_mask = mask.copy()
            self._rendered_grid = snapshot.grid
            self._rendered_state = self._display.tile_state
        self._was_covered = False
        self._set_covered(False)

    def _levels_of(self, snapshot: PlayerSnapshot) -> np.ndarray | None:
        """Stufen 0, 1, 2 (25a) als Maske, oder None für "ganz zugedeckt zeigen"."""
        fog = snapshot.fog
        if fog.all_covered or not fog.mask:
            return None
        # Ältere Snapshots ohne Stufen: aufgedeckt heißt sichtbar.
        if fog.levels:
            mask = np.frombuffer(fog.levels, dtype=np.uint8)
        else:
            mask = np.frombuffer(fog.mask, dtype=np.uint8) * np.uint8(2)
        if mask.size != fog.mask_width * fog.mask_height:
            return None  # Stufen passen nicht: lieber nichts zeigen
        scale = fog.mask_scale
        if (
            TILE_SIZE % scale
            or math.ceil(self._width / scale) != fog.mask_width
            or math.ceil(self._height / scale) != fog.mask_height  # Lücke vor 25c, Test
        ):
            return None  # Maske passt nicht: lieber nichts zeigen
        return mask.reshape(fog.mask_height, fog.mask_width)

    # --- Überblendung (F3, 25c, E-083) ---

    @property
    def fading(self) -> bool:
        return bool(self._fades)

    def _start_fade(self, key: tuple[int, int], pixmap: QPixmap, now: float) -> None:
        item = PlayerFadeItem(self._tiles[key], pixmap)
        self._add_fade(key, item, now)

    def _start_cover_fade(self, now: float) -> None:
        self._clear_fade(COVER_FADE)
        item = CoverFadeItem(QRectF(0, 0, self._width, self._height), self._display.fog_rgb)
        self.scene.addItem(item)
        self._add_fade(COVER_FADE, item, now)

    def _add_fade(self, key, item, now: float) -> None:
        self._fades[key] = (item, now, self._display.fade_ms / 1000)
        if not self._fade_timer.isActive():
            self._fade_timer.start()

    def _clear_fade(self, key) -> None:
        entry = self._fades.pop(key, None)
        if entry is not None:
            item = entry[0]
            item.setParentItem(None)
            if item.scene() is not None:
                item.scene().removeItem(item)
        if not self._fades:
            self._fade_timer.stop()

    def _clear_fades(self) -> None:
        for key in list(self._fades):
            self._clear_fade(key)
        self._fade_timer.stop()

    def _tick_fades(self) -> None:
        now = self.clock()
        for key, (item, start, duration) in list(self._fades.items()):
            done = (now - start) / duration if duration > 0 else 1.0
            if done >= 1.0:
                self._clear_fade(key)
            else:
                item.setOpacity(1.0 - done)

    def finish_fades(self) -> None:
        """Alle Überblendungen sofort beenden (Tests, Abräumen)."""
        self._clear_fades()

    def dispose(self) -> None:
        """Renderer abgelöst (Kartenwechsel, Laden): Taktgeber stoppen, nichts mehr starten.
        Die alte Szene kann ihn über ihre Listener noch erreichen (M7 zu 25c)."""
        self._disposed = True
        self._clear_fades()

    def _update_clip(self, snapshot: PlayerSnapshot) -> None:
        """Zuschnitt der Token-Ebene auf Stufe 2 (F8) mit glatter Kante (27c), nur neu bei
        geänderten Stufen oder Token-Flächen. Gerechnet nur in Fenstern um die Tokens,
        außerhalb bleibt der Bereich leer, dort liegt nichts in der Ebene (Zeit, 27c).
        Ohne Stufen: leerer Bereich. Ganz zugedeckt heißt alle Stufen 0, also leer."""
        fog = snapshot.fog
        levels = fog.levels
        scale = self._display.token_scale / 100
        boxes = tuple(
            token_box(t.x, t.y, t.diameter * scale) for t in snapshot.tokens if not t.player
        )
        key = (levels, boxes)
        if key == self._clip_key:
            return
        self._clip_key = key
        if not levels or not boxes or len(levels) != fog.mask_width * fog.mask_height:
            self.clip_layer.set_region(QPainterPath())
            return
        array = np.frombuffer(levels, dtype=np.uint8).reshape(fog.mask_height, fog.mask_width)
        self.clip_layer.set_region(seen_region(array, fog.mask_scale, boxes))

    def _dirty_tiles(
        self, mask: np.ndarray, grid: PlayerGrid | None, scale: int
    ) -> list[tuple[int, int]]:
        """Kacheln, deren Maske oder Grid sich seit der letzten Berechnung geändert hat.
        Gilt für Aufdecken und Zudecken gleichermaßen (Prüfung M3)."""
        old = self._rendered_mask
        if (
            old is None
            or old.shape != mask.shape
            or grid != self._rendered_grid
            or self._display.tile_state != self._rendered_state  # Anzeige geändert (M2)
        ):
            return list(self._tiles)
        diff = old != mask
        if not diff.any():
            return []
        step = TILE_SIZE // scale
        overlap = -(-TILE_OVERLAP // scale)  # Maskenpunkte im Überlappungsstreifen
        # Mit numpy pro Kachel zusammenfassen statt Schleife über jeden Punkt (M4 zu 25c).
        # Ein Punkt gehört zu seiner Kachel und, wenn er im Überlappungsstreifen liegt,
        # auch zur linken bzw. oberen Nachbarkachel (und im Eckstück zur schrägen).
        rows, cols = diff.shape
        nty, ntx = -(-rows // step), -(-cols // step)
        padded = np.zeros((nty * step, ntx * step), dtype=bool)
        padded[:rows, :cols] = diff
        blocks = padded.reshape(nty, step, ntx, step)
        dirty = blocks.any(axis=(1, 3))
        left = blocks[:, :, :, :overlap].any(axis=(1, 3))
        top = blocks[:, :overlap, :, :].any(axis=(1, 3))
        corner = blocks[:, :overlap, :, :overlap].any(axis=(1, 3))
        dirty[:, :-1] |= left[:, 1:]
        dirty[:-1, :] |= top[1:, :]
        dirty[:-1, :-1] |= corner[1:, 1:]
        tys, txs = np.nonzero(dirty)
        return sorted(zip(txs.tolist(), tys.tolist(), strict=True))

    def _render_tile(
        self,
        key: tuple[int, int],
        mask: np.ndarray,
        grid: PlayerGrid | None,
        scale: int,
        old: np.ndarray | None = None,
    ) -> QPixmap | None:
        """Kachel neu rechnen. Mit alten Stufen zusätzlich das Überblendungsbild (25c):
        an heller gewordenen Punkten und von sichtbar zu erkundet das Bild der alten Stufe,
        sonst durchsichtig. Es wird
        aus demselben Grundbild gebaut, nie aus dem alten Kachelbild (Prüfbefund H3)."""
        tx, ty = key
        x0, y0 = tx * TILE_SIZE, ty * TILE_SIZE
        w = min(TILE_SIZE + TILE_OVERLAP, self._width - x0)
        h = min(TILE_SIZE + TILE_OVERLAP, self._height - y0)
        image = self._source.copy(x0, y0, w, h)
        display = self._display
        if display.adjusts_map:
            # Helligkeit und Kontrast nur auf das Kartenbild, vor Grid und Schwärzung (B3).
            raw = np.frombuffer(image.bits(), dtype=np.uint8).reshape(h, image.bytesPerLine())
            apply_tone(raw, w, display.brightness, display.contrast)
        if grid is not None:
            pen_width = grid.cell_size * display.grid_width / 100
            margin = pen_width + 2  # Zeichenrand aus der Linienstärke (M3)
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            painter.setPen(QPen(QColor.fromRgba(opaque_argb(display.grid_rgb)), pen_width))
            painter.translate(-x0, -y0)
            for x1, y1, x2, y2 in grid.lines(self._width, self._height):
                if x1 == x2 and not (x0 - margin <= x1 <= x0 + w + margin):
                    continue
                if y1 == y2 and not (y0 - margin <= y1 <= y0 + h + margin):
                    continue
                painter.drawLine(round(x1), round(y1), round(x2), round(y2))
            painter.end()
        # Stufen blockweise, ohne Glättung, nach Helligkeit, Kontrast und Grid (M1, E-054):
        # Stufe 1 "erkundet" mit der Fog-Farbe mischen (Prüfbefund M5 zu 25a), Stufe 0
        # deckend in der Fog-Farbe. So bleibt "erkundet" immer heller als "unbekannt".
        rows = slice(y0 // scale, math.ceil((y0 + h) / scale))
        cols = slice(x0 // scale, math.ceil((x0 + w) / scale))
        levels = upsample_levels(mask[rows, cols], scale, h, w)
        fog_argb = opaque_argb(display.fog_rgb)
        dim = display.explored_dim
        pixels = np.frombuffer(image.bits(), dtype=np.uint32).reshape(h, image.bytesPerLine() // 4)
        pixels = pixels[:, :w]
        fade_pixmap = None
        if old is not None:
            old_levels = upsample_levels(old[rows, cols], scale, h, w)
            brighter = levels > old_levels  # höhere Stufe heißt heller (0 < 1 < 2)
            # Nachtrag 25c (Entscheidung Emil): sichtbar zu erkundet blendet ebenfalls über.
            # Zu "unbekannt" (Pinsel, Rückgängig, Sperre) bleibt sofort.
            dimmed = (old_levels == 2) & (levels == 1)
            if brighter.any() or dimmed.any():
                fade = np.zeros((h, w), dtype=np.uint32)  # durchsichtig
                fade[brighter & (old_levels == 0)] = fog_argb
                was_explored = brighter & (old_levels == 1)
                if was_explored.any():
                    fade[was_explored] = mix_explored(pixels[was_explored], fog_argb, dim)
                fade[dimmed] = pixels[dimmed]  # Grundbild: Karte, wie eben noch gesehen
                fade_image = QImage(
                    fade.data, w, h, w * 4, QImage.Format.Format_ARGB32_Premultiplied
                ).copy()  # eigener Speicher, der numpy-Puffer lebt nur hier
                fade_pixmap = QPixmap.fromImage(fade_image)
        explored = levels == 1
        if explored.any():
            pixels[explored] = mix_explored(pixels[explored], fog_argb, dim)
        pixels[levels == 0] = fog_argb
        self._tiles[key].setPixmap(QPixmap.fromImage(image))
        self.tiles_rendered += 1
        return fade_pixmap
