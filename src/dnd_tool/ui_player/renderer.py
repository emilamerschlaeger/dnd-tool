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
    QBrush,
    QColor,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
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


def blend_levels(
    base: np.ndarray, c1: np.ndarray, c2: np.ndarray, fog_argb: int, dim: int
) -> np.ndarray:
    """Pixel mit glatter Kante (28a): hell mal c2 plus erkundet mal (c1 - c2) plus
    Fog-Farbe mal (1 - c1), Deckungsgrade 0 bis 255, ganzzahlig gerechnet. Bei c1 = 0
    genau die Fog-Farbe (E-054), bei c2 = 255 genau das Grundbild."""
    out = np.empty(base.shape, dtype=np.uint32)
    # Kurzwege für reine Pixel (die meisten in Kantenblöcken), gemischt wird nur der Rest
    bright = c2 == 255
    unknown = c1 == 0
    explored_only = (c1 == 255) & (c2 == 0)
    partial = ~(bright | unknown | explored_only)
    out[bright] = base[bright]
    out[unknown] = fog_argb
    if explored_only.any():
        out[explored_only] = mix_explored(base[explored_only], fog_argb, dim)
    if partial.any():
        src = base[partial]
        explored = mix_explored(src, fog_argb, dim)
        w2 = c2[partial].astype(np.uint32)
        w1 = c1[partial].astype(np.uint32) - w2
        w0 = np.uint32(255) - c1[partial].astype(np.uint32)
        value = np.full(src.shape, 0xFF000000, dtype=np.uint32)
        for shift in (0, 8, 16):
            channel = (
                ((src >> shift) & 0xFF) * w2
                + ((explored >> shift) & 0xFF) * w1
                + np.uint32((fog_argb >> shift) & 0xFF) * w0
                + np.uint32(127)
            ) // np.uint32(255)
            value |= channel << shift
        out[partial] = value
    return out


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
            # Ring-Bilder nur für Tokens, die keine Spielerfiguren sind (E-156). Ihr
            # Überstand liegt im Token und wird mit ihm auf den gesehenen Bereich
            # zugeschnitten (F8)
            pixmap = self._images.token_pixmap(
                token.image_id, token.image, diameter, token.color, allow_ring=not token.player
            )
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
            # Pixmap auf genau den Durchmesser bringen (gerundete Pixelgröße ausgleichen)
            pixmap.place(self.image_item, diameter)
            self.setBrush(Qt.BrushStyle.NoBrush)
            if pixmap.ring:
                self.setPen(Qt.PenStyle.NoPen)  # der rote Ring ist der Rand (E-156)
            else:
                self.setPen(QPen(QColor("black"), diameter * 0.03))  # wie ohne Bild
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


# Glatte Kante (E-079, 27c, 28a, E-093): erst um einen Block nach innen verkleinern (alle
# 8 Nachbarn), dann die Kante als gerade Stücke durch die Mitten der Blockkanten, an
# Eckberührungen getrennt. Beim Token-Zuschnitt ist das ein Eckenschnitt von einem halben
# Block, bei der Karte dieselbe Linie Pixel für Pixel (Marching Squares). Die Linie weicht
# höchstens einen halben Block von der verkleinerten Treppe ab und liegt damit immer im
# Gesehenen.
CLIP_CUTS = (0.5,)  # Schnittweite in Blöcken: entspricht der Linie der Karte (28a, E-093)


def erode_blocks(seen: np.ndarray, border: bool = False) -> np.ndarray:
    """Nur Blöcke, deren 8 Nachbarn ebenfalls gesehen sind. Außerhalb zählt als
    ungesehen, mit ``border`` wie der Randblock (Kartenrand ohne Fog-Rahmen, 28a, M2)."""
    h, w = seen.shape
    if border:
        padded = np.pad(seen, 1, mode="edge")
    else:
        padded = np.zeros((h + 2, w + 2), dtype=bool)
        padded[1:-1, 1:-1] = seen
    out = seen.copy()
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            out &= padded[dy : dy + h, dx : dx + w]
    return out


_SQRT_HALF = math.sqrt(0.5)


@lru_cache(maxsize=4)
def _cover_table(scale: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Deckungsgrad je Pixelposition eines Blocks und je Fall der vier umgebenden
    Blockmitten (Bits: oben links 1, oben rechts 2, unten links 4, unten rechts 8).
    Rückgabe: Tabelle (Positionen x 16 Fälle), Versatz der Zelle in y und x je Position.
    Die Linie läuft durch die Mitten der Blockkanten, Eckberührungen getrennt, Rampe 1 px.
    """
    count = scale * scale
    table = np.zeros((count, 16), dtype=np.float32)
    off_y = np.zeros(count, dtype=np.int64)
    off_x = np.zeros(count, dtype=np.int64)
    for v in range(scale):
        for u in range(scale):
            k = v * scale + u
            gy, gx = (v + 0.5) / scale - 0.5, (u + 0.5) / scale - 0.5
            oy, ox = (-1 if gy < 0 else 0), (-1 if gx < 0 else 0)
            y, x = gy - oy, gx - ox  # Lage in der Zelle, 0 bis 1
            off_y[k], off_x[k] = oy, ox
            corner = {  # Abstand zur Schnittlinie an jeder Ecke, positiv zur Ecke hin
                1: (0.5 - (x + y)) * _SQRT_HALF,
                2: (0.5 - ((1 - x) + y)) * _SQRT_HALF,
                4: (0.5 - (x + (1 - y))) * _SQRT_HALF,
                8: (0.5 - ((1 - x) + (1 - y))) * _SQRT_HALF,
            }
            for case in range(16):
                ones = [b for b in (1, 2, 4, 8) if case & b]
                if not ones:
                    s = -1.0
                elif len(ones) == 4:
                    s = 1.0
                elif len(ones) == 1:
                    s = corner[ones[0]]
                elif len(ones) == 3:
                    zero = 15 - case
                    s = -corner[zero]
                elif case == 3:  # oben
                    s = 0.5 - y
                elif case == 12:  # unten
                    s = y - 0.5
                elif case == 5:  # links
                    s = 0.5 - x
                elif case == 10:  # rechts
                    s = x - 0.5
                else:  # Eckberührung: beide Ecken getrennt, wie im Token-Zuschnitt
                    s = max(corner[ones[0]], corner[ones[1]])
                table[k, case] = min(max(0.5 + s * scale, 0.0), 1.0)
    return table, off_y, off_x


def edge_blocks(pad: np.ndarray, r0: int, c0: int, rows: int, cols: int) -> np.ndarray:
    """Blöcke, deren 3 x 3-Umgebung nicht einheitlich ist (nur dort ist die Kante nicht
    ganz 0 oder ganz 1). ``pad`` hat einen Block Rand.

    Getrennt nach Spalten und Zeilen: erst 3 x 1, dann 1 x 3 (B5 der Analyse 1, Plan 48b).

    ``pad`` muss eine Bool-Maske sein (heute immer ``pad1`` oder ``pad2``). Mit einer
    uint8-Maske kommt still ein uint8-Feld zurück statt eines Fehlers. Als Maske benutzt,
    liest numpy es als Indexliste (N3 der Prüfung zu 48, nachgeprüft in 51b)."""
    block = pad[r0 : r0 + rows + 2, c0 : c0 + cols + 2]
    lo = block[:, 0:cols] & block[:, 1 : cols + 1]
    lo &= block[:, 2 : cols + 2]
    hi = block[:, 0:cols] | block[:, 1 : cols + 1]
    hi |= block[:, 2 : cols + 2]
    low = lo[0:rows] & lo[1 : rows + 1]
    low &= lo[2 : rows + 2]
    high = hi[0:rows] | hi[1 : rows + 1]
    high |= hi[2 : rows + 2]
    return high & ~low


@lru_cache(maxsize=4)
def _cover_lut16(scale: int) -> np.ndarray:
    """Deckungsgrad je 16-bit-Code und Pixelposition, (65536, scale * scale) uint8 (etwa
    1 MB bei Maßstab 4). Der Code fasst die Fälle der vier Zellen zu je 4 Bit zusammen:
    oben links, oben rechts, unten links, unten rechts (Plan 48b)."""
    table, off_y, off_x = _cover_table(scale)
    lut = np.rint(table * 255).astype(np.uint8)  # (Positionen, 16)
    which = (off_y + 1) * 2 + (off_x + 1)  # Zelle je Pixelposition 0 bis 3
    codes = np.arange(65536)
    case = (codes[:, None] >> (4 * which[None, :])) & 15  # (65536, Positionen)
    return np.ascontiguousarray(lut[np.arange(scale * scale)[None, :], case])


def block_cover(pad: np.ndarray, by: np.ndarray, bx: np.ndarray, scale: int) -> np.ndarray:
    """Deckungsgrad (0 bis 255) aller Pixel der Blöcke (by, bx), Form (n, scale, scale).

    Ein 16-bit-Code je Block aus seiner 3 x 3-Umgebung, dann eine Tabellenzeile je Block
    (B5 der Analyse 1, Plan 48b).

    Erwartet (by, bx) als Blocknummern ohne den Rand von ``pad``, die 3 x 3-Umgebung liegt
    dann ganz in ``pad``. Ungeprüft und still (N3 der Prüfung zu 48): Eine Spalte außerhalb
    liest in der Nachbarzeile, ein IndexError kommt erst hinter dem Ende von ``pad``. Werte
    über 1 zählen als 1. Die Aufrufer
    geben nur Blöcke aus ``edge_blocks`` und die Bool-Masken ``pad1`` und ``pad2``."""
    w = pad.shape[1]
    flat = np.ascontiguousarray(pad, dtype=bool).reshape(-1).view(np.uint8)
    base = by * w + bx
    n = [[flat[base + (dy * w + dx)].astype(np.uint16) for dx in range(3)] for dy in range(3)]
    code = np.zeros(len(by), dtype=np.uint16)
    shift = 0
    for oy in (0, 1):
        for ox in (0, 1):
            # Fall der Zelle: Bits oben links 1, oben rechts 2, unten links 4, unten rechts 8
            q = n[oy][ox] | (n[oy][ox + 1] << 1) | (n[oy + 1][ox] << 2) | (n[oy + 1][ox + 1] << 3)
            code |= q << shift
            shift += 4
    return _cover_lut16(scale)[code].reshape(len(by), scale, scale)


def _dilate(mask: np.ndarray, radius: int) -> np.ndarray:
    """Erweitern um ``radius`` Blöcke in alle Richtungen (getrennt nach Zeilen und Spalten)."""
    out = mask.copy()
    for _ in range(radius):
        grown = out.copy()
        grown[1:, :] |= out[:-1, :]
        grown[:-1, :] |= out[1:, :]
        out = grown
    for _ in range(radius):
        grown = out.copy()
        grown[:, 1:] |= out[:, :-1]
        grown[:, :-1] |= out[:, 1:]
        out = grown
    return out


def pad_edge(inside: np.ndarray) -> np.ndarray:
    """Ein Block Rand wie der Randblock, gleich np.pad(mode="edge"), aber ohne dessen
    Kosten (Zeit: Teilgrenze Spielerfenster, 28c, E-098)."""
    h, w = inside.shape
    p = np.empty((h + 2, w + 2), dtype=inside.dtype)
    p[1:-1, 1:-1] = inside
    p[0, 1:-1] = inside[0]
    p[-1, 1:-1] = inside[-1]
    p[:, 0] = p[:, 1]
    p[:, -1] = p[:, -2]
    return p


def drop_thin(inside: np.ndarray) -> np.ndarray:
    """Nur Blöcke, die in einem vollen Quadrat aus 2 x 2 Blöcken liegen (Mindestbreite 2,
    28c, E-101). Entfernt schräge Ketten, Striche und Linien von 1 Block Breite, die
    sehr schmale Sichtkeile nach der Verkleinerung hinterlassen (sonst Punktreihen).
    Am Kartenrand zählt außerhalb wie der Randblock. Ergebnis ist eine Teilmenge."""
    p = pad_edge(inside)
    # square[i, j]: volles 2 x 2-Quadrat mit linker oberer Ecke (i, j) im Rand-Raster
    square = p[:-1, :-1] & p[:-1, 1:]
    square &= p[1:, :-1]
    square &= p[1:, 1:]
    # Block (r, c) liegt im Rand-Raster bei (r + 1, c + 1), in vier möglichen Quadraten
    keep = square[:-1, :-1] | square[:-1, 1:]
    keep |= square[1:, :-1]
    keep |= square[1:, 1:]
    keep &= inside
    return keep


def reduce_blocks(seen: np.ndarray) -> np.ndarray:
    """Verkleinern um einen Block (28a), danach dünne Reste weg (28c). Kartenrand wie
    Randblock. Gemeinsam für Karte und Token-Zuschnitt: beide enden an derselben Linie."""
    return drop_thin(erode_blocks(seen, border=True))


class Reduced:
    """Verkleinerte Stufen eines Stands (28a, 28c): e1 (erkundet oder sichtbar), e2
    (sichtbar), je mit einem Block Rand wie der Randblock, und die Stufen daraus (0, 1, 2)."""

    def __init__(self, mask: np.ndarray, key: bytes = b"") -> None:
        self.key = key or mask.tobytes()  # die Stufen, aus denen gerechnet wurde
        e2 = reduce_blocks(mask == 2)
        e1 = reduce_blocks(mask >= 1)
        self.levels = (e1.astype(np.uint8) + e2.astype(np.uint8)).astype(np.uint8)
        self.pad1 = pad_edge(e1)
        self.pad2 = pad_edge(e2)
        self.e2 = e2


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
    direction = np.concatenate(dirs).astype(np.int64)
    count = len(start)
    if count == 0:
        return []
    step = np.array([(1, 0), (0, 1), (-1, 0), (0, -1)])
    end = start + step[direction]
    width = w + 2
    start_key = start[:, 1] * width + start[:, 0]
    end_key = end[:, 1] * width + end[:, 0]
    # Nachfolger jeder Kante mit numpy (Zeit, Prüfbefund M1 nach 27c): die Kante, die an
    # ihrem Ende beginnt. Bei Berührung über eine Ecke beginnen dort zwei: rechts abbiegen
    # (Richtung + 1), so bleiben die Umrisse getrennt und jede Kante hat genau einen
    # Nachfolger und einen Vorgänger.
    order = np.argsort(start_key, kind="stable")
    sorted_keys = start_key[order]
    first = np.searchsorted(sorted_keys, end_key, side="left")
    many = np.searchsorted(sorted_keys, end_key, side="right") - first
    succ = order[first]
    pinch = np.nonzero(many > 1)[0]
    if len(pinch):
        other = order[first[pinch] + 1]
        right = (direction[pinch] + 1) % 4
        succ[pinch] = np.where(direction[other] == right, other, succ[pinch])
    corner = direction[succ] != direction  # Ecke am Ende der Kante
    succ_list = succ.tolist()
    visited = bytearray(count)
    loops = []
    for first_edge in range(count):
        if visited[first_edge]:
            continue
        cycle = []
        index = first_edge
        while not visited[index]:
            visited[index] = 1
            cycle.append(index)
            index = succ_list[index]
        cycle_arr = np.array(cycle)
        points = end[cycle_arr[corner[cycle_arr]]]
        if len(points) >= 3:
            loops.append(points.astype(np.float64))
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
    Treppe (F8, E-079, 27c). Verkleinert mit Kartenrand wie Randblock (28a), ohne dünne
    Reste (28c)."""
    return smooth_region(reduce_blocks(levels == 2), scale, boxes)


def smooth_region(
    inside_all: np.ndarray,
    scale: int,
    boxes: tuple[tuple[float, float, float, float], ...] | None = None,
) -> QPainterPath:
    """Glatter Pfad um einen schon verkleinerten Bereich, dieselbe Linie wie die
    Fog-Kante der Karte (28a). Mit ``boxes`` nur in diesen Fenstern (Token-Flächen) mit
    drei Blöcken Rand, außerhalb leer. Der Fensterrand erzeugt eine künstliche Kante, die
    höchstens einen halben Block in das Fenster reicht und die Token-Fläche nicht berührt."""
    h, w = inside_all.shape
    if boxes is None:
        parts = [((0, 0, w, h), [(0, 0, w, h)])]
    else:
        rects = []
        for x0, y0, x1, y1 in boxes:
            c0, r0 = max(int(x0 // scale) - 3, 0), max(int(y0 // scale) - 3, 0)
            c1, r1 = min(int(x1 // scale) + 4, w), min(int(y1 // scale) + 4, h)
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
        inside = inside_all[r0:r1, c0:c1] & window
        if not inside.any():
            continue
        # Am Kartenrand wie der Randblock fortsetzen: Die Umrisse enden dann außerhalb der
        # Karte, und keine Ecke wird am Kartenrand abgeschnitten, genau wie bei der Karte
        # (28a, B-M2). An Fenstergrenzen innerhalb der Karte bleibt außen ungesehen.
        top, left = int(r0 == 0), int(c0 == 0)
        bottom, right = int(r1 == h), int(c1 == w)
        if top or left or bottom or right:
            inside = np.pad(inside, ((top, bottom), (left, right)), mode="edge")
            r0, c0 = r0 - top, c0 - left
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
        self._rendered_reduced: Reduced | None = None  # verkleinerte Stufen dazu (28a)
        self._reduced_cache: tuple[bytes, Reduced] | None = None  # je Stufen nur einmal (B-M7)
        self._rendered_grid: PlayerGrid | None = None
        self._rendered_state: tuple | None = None  # Anzeige-Stand der Kacheln (M2)
        self._grid: PlayerGrid | None = None
        self.tiles_rendered = 0  # Zähler für Tests der Teil-Neuberechnung (M3)
        # Teil-Update (29b, E-104, E-105): je Kachel das Grundbild (Karte, Helligkeit,
        # Kontrast, Grid) als numpy-Kopie und das zuletzt gemischte Kachelbild als Qt-eigenes
        # Bild. Das Kachelbild ist immer der Endstand, die Überblendung ein eigenes Element.
        # Neu gemischt werden nur Blöcke mit geänderter Roh- oder verkleinerter Stufe, um
        # einen Block erweitert. Speicher-Regel (Lehre 28a): numpy-Ansichten auf ein Qt-Bild
        # nur innerhalb einer Kachel zwischen bits() und QPixmap.fromImage, nie speichern.
        self._tile_base: dict[tuple[int, int], np.ndarray] = {}
        self._tile_image: dict[tuple[int, int], QImage] = {}
        self._tile_cache_state: tuple | None = None  # (Grid, Anzeige-Stand) der Speicher
        self._changed_blocks: np.ndarray | None = None  # geänderte Blöcke des Abgleichs
        self.partial_updates = True  # Schalter nur für Tests: False rechnet ganze Kacheln
        # Schalter nur für Tests: False rechnet im Vollweg das Grundbild immer neu (Plan 48a)
        self.reuse_base = True
        self.partial_tiles = 0  # Zähler der Teil-Updates (Tests)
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
        """Gleicht Tokens über die IDs ab und berechnet geänderte Kacheln neu.

        Im Zweifel zu (B-18 der Analyse, M3 der Prüfung nach dem Bau zu 41): Bricht der
        Abgleich an irgendeiner Stelle ab, auch vor oder nach den Kacheln, zeigt das Bild
        nichts von einem halben, vielleicht offeneren Stand. Speicher verwerfen, der
        nächste Abgleich rechnet jede Kachel ganz neu und deckt wieder auf (29b, M2)."""
        try:
            self._apply(snapshot)
        except BaseException:
            self.cover_after_error()
            raise

    def cover_after_error(self) -> None:
        """Im Zweifel zu nach einem Fehler, im Abgleich oder schon davor (Snapshot, Plan
        43b): zuerst zudecken, dann aufräumen. Scheitert das Aufräumen, bleibt es zugedeckt
        und der nächste Abgleich rechnet alles neu.

        Plan 43c: Auch alle Tokens weg (Spielerfiguren liegen über der Fog-Fläche, M1) und
        der Zuschnitt leer (Randstreifen neben der Karte, N1). Der letzte Snapshot wird
        vergessen: Neue Anzeige-Werte zeichnen dann nicht den alten Stand wieder (H1), das
        Bild bleibt zu bis zum nächsten gelungenen Abgleich."""
        self._was_covered = True
        self._rendered_mask = None
        self._rendered_reduced = None
        self._last_snapshot = None
        self._set_covered(True)
        try:
            self._clear_tokens()
            self._clear_fades()
        finally:
            self._clear_tile_cache()

    def _clear_tokens(self) -> None:
        """Jedes Token erst aus der Szene nehmen, dann aus dem Verzeichnis streichen, den
        Zuschnitt zuletzt leeren (Plan 43d, M1 der Prüfung nach dem Bau zu 43c): Bricht das
        ab, bleibt jedes übrige Token bekannt, und der nächste Abgleich räumt es weg. Nie ein
        Token in der Szene, das kein Abgleich mehr erreicht (DM-Information)."""
        self._clip_key = None
        for token_id in list(self.items):
            item = self.items[token_id]
            if item.scene() is not None:
                self.scene.removeItem(item)
            del self.items[token_id]
        self.clip_layer.set_region(QPainterPath())

    def _apply(self, snapshot: PlayerSnapshot) -> None:
        self._last_snapshot = snapshot
        scale = self._display.token_scale / 100
        wanted = {t.id: t for t in snapshot.tokens}
        for token_id in [i for i in self.items if i not in wanted]:
            self.scene.removeItem(self.items.pop(token_id))
        for token_id, token in wanted.items():
            item = self.items.get(token_id)
            if item is None:
                item = PlayerTokenItem(token, self.images, scale)
                # gleich in die richtige Ebene: ein Monster nie, auch nicht kurz, ohne
                # Zuschnitt in der Szene (Niedrig der Prüfung nach dem Bau zu 43)
                if token.player:
                    self.scene.addItem(item)
                else:
                    item.setParentItem(self.clip_layer)
                self.items[token_id] = item
            else:
                item.update_from(token, scale)
            # F8: Spielerfiguren ganz und über der Zuschnitt-Ebene, alle anderen darin
            parent = None if token.player else self.clip_layer
            if item.parentItem() is not parent:
                item.setParentItem(parent)
            item.setZValue(Z_PLAYERS if token.player else Z_TOKENS)
        mask = self._levels_of(snapshot)
        reduced = self._reduce(mask) if mask is not None else None
        self._update_clip(snapshot, reduced)
        # Bilder von Tokens, die nicht mehr im Snapshot stehen, sofort vergessen
        self.images.keep_only({t.image_id for t in snapshot.tokens if t.image_id})

        self._grid = snapshot.grid
        if mask is None:
            # Zugedeckt, gesperrt oder unpassend: zuerst jede Überblendung abräumen (M1)
            self._clear_fades()
            # Speicher des Teil-Updates bleibt: Nach "zugedeckt" rechnet der nächste Abgleich
            # jede Kachel ganz und überschreibt ihn (29b). Leeren ließe den Speicher pendeln.
            self._was_covered = True
            self._set_covered(True)
            return
        scale = snapshot.fog.mask_scale
        if self._display.tile_state != self._rendered_state:
            self._clear_fade(COVER_FADE)  # Fog-Fläche in alter Farbe: weg (N3, N9)
        cache_state = (snapshot.grid, self._display.tile_state)
        if cache_state != self._tile_cache_state:  # Anzeige oder Grid geändert (29b, M1)
            self._clear_tile_cache()
            self._tile_cache_state = cache_state
        dirty = self._dirty_tiles(mask, reduced, snapshot.grid, scale)
        old = (self._rendered_mask, self._rendered_reduced)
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
        elif old[0] is None or old[1] is None or old[0].shape != mask.shape:
            old = None
        fade = fading_on and old is not None
        grid = snapshot.grid
        fog_argb = opaque_argb(self._display.fog_rgb)
        dim = self._display.explored_dim
        # Teil-Update nur, wenn der Stand davor ganz bekannt ist (29b, M1): nicht beim ersten
        # Abgleich, nicht nach "zugedeckt", nicht nach Anzeige- oder Grid-Wechsel (dann sind
        # die Speicher leer) und nicht, wenn ohnehin jede Kachel neu ist (zusätzliche Sicherung)
        select = None
        if (
            self.partial_updates
            and not self._was_covered
            and old is not None
            and self._changed_blocks is not None
            and len(dirty) < len(self._tiles)
        ):
            select = _dilate(self._changed_blocks, 1)
        # Erst das Grundbild (Qt), dann das Mischen (numpy). Nacheinander im Hauptfaden: Mit
        # zwei Hilfsfäden für das Mischen gab es einen ungeklärten Absturz in 13 Testläufen,
        # Entscheidung Emil: ohne Hilfsfäden (E-095). Abbruch: siehe apply
        for key in dirty:
            # Speicher der Kachel erst nach setPixmap wieder eintragen: Bricht der
            # Abgleich ab, bleibt nichts Halbfertiges als Grundlage stehen (29b, M2)
            image = self._tile_image.pop(key, None)
            base = self._tile_base.pop(key, None)
            pixels = None
            if select is not None and image is not None and base is not None:
                pixels = self._tile_pixels(image, scale)
            if pixels is not None:
                fade_pixels = self._mix_blocks(
                    key,
                    pixels,
                    base,
                    select,
                    mask,
                    reduced,
                    scale,
                    fog_argb,
                    dim,
                    old if fade else None,
                )
                self.partial_tiles += 1
            else:
                # Grundbild aus dem Speicher, wenn vorhanden (B2 der Analyse 1, Plan 48a): Es
                # gilt für die heutige Anzeige und das heutige Grid, bei jedem Wechsel ist
                # der Speicher oben geleert worden
                stored = base if self.reuse_base else None
                image, pixels, reused = self._prepare_tile(key, grid, stored)
                if not reused:
                    base = pixels.copy()  # Grundbild vor dem Mischen
                fade_pixels = self._mix_tile(
                    key, pixels, mask, reduced, scale, fog_argb, dim, old if fade else None
                )
            del pixels  # keine numpy-Ansicht über fromImage hinaus (Speicher-Regel)
            # Nur Kacheln mit geänderten Stufen oder Anzeige verlieren ihre Überblendung
            self._clear_fade(key)
            self._tiles[key].setPixmap(QPixmap.fromImage(image))
            self.tiles_rendered += 1
            if fade_pixels is not None:
                self._start_fade(key, QPixmap.fromImage(fade_pixels), now)
            if not self._disposed and base.shape[0] % scale == 0 and base.shape[1] % scale == 0:
                self._tile_image[key] = image
                self._tile_base[key] = base
        if dirty or self._rendered_mask is None:
            self._rendered_mask = mask.copy()
            self._rendered_reduced = reduced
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
        self._clear_tile_cache()  # Speicher sofort frei, nicht erst beim nächsten gc (29b, M3)

    def _clear_tile_cache(self) -> None:
        """Grundbilder und Kachelbilder des Teil-Updates verwerfen (29b)."""
        self._tile_base.clear()
        self._tile_image.clear()

    def _reduce(self, mask: np.ndarray) -> Reduced:
        """Verkleinerte Stufen, nur neu bei geänderten Stufen (Ziehen, B-M7 nach Plan 28)."""
        key = mask.tobytes()
        cached = self._reduced_cache
        if cached is not None and cached[0] == key:
            return cached[1]
        reduced = Reduced(mask, key)
        self._reduced_cache = (key, reduced)
        return reduced

    def _update_clip(self, snapshot: PlayerSnapshot, reduced: Reduced | None) -> None:
        """Zuschnitt der Token-Ebene auf Stufe 2 (F8) mit glatter Kante (27c), dieselbe
        Linie wie die Fog-Kante der Karte (28a). Nur neu bei geänderten Stufen oder
        Token-Flächen. Gerechnet nur in Fenstern um die Tokens, außerhalb bleibt der Bereich
        leer, dort liegt nichts in der Ebene (Zeit, 27c). Ohne passende Stufen: leer."""
        scale = self._display.token_scale / 100
        boxes = tuple(
            self._token_extent(t, token_box(t.x, t.y, t.diameter * scale))
            for t in snapshot.tokens
            if not t.player
        )
        # Schlüssel sind die Stufen selbst, keine Objektkennung (könnte wiederverwendet werden)
        key = (reduced.key if reduced is not None else None, boxes)
        if key == self._clip_key:
            return
        self._clip_key = key
        if reduced is None or not boxes:
            self.clip_layer.set_region(QPainterPath())
            return
        self.clip_layer.set_region(smooth_region(reduced.e2, snapshot.fog.mask_scale, boxes))

    def _token_extent(
        self, token: PlayerToken, box: tuple[float, float, float, float]
    ) -> tuple[float, float, float, float]:
        """Fläche, auf die das Token zeichnet: der Kreis samt Rand, bei Ring-Bildern auch der
        Überstand (E-156). Sonst schnitte das Fenster des Zuschnitts den Überstand ab, auch
        wo er gesehen wird."""
        item = self.items.get(token.id)
        if item is None or item.image_item is None:
            return box
        rect = item.image_item.sceneBoundingRect()
        return (
            min(box[0], rect.left()),
            min(box[1], rect.top()),
            max(box[2], rect.right()),
            max(box[3], rect.bottom()),
        )

    def _dirty_tiles(
        self, mask: np.ndarray, reduced: Reduced, grid: PlayerGrid | None, scale: int
    ) -> list[tuple[int, int]]:
        """Kacheln, deren Stufen, verkleinerte Stufen oder Grid sich seit der letzten
        Berechnung geändert haben. Gilt für Aufdecken und Zudecken gleichermaßen (Prüfung
        M3). Eine Änderung wirkt über die glatte Kante auf ihre Nachbarblöcke: Die
        Änderungen werden um zwei Blöcke in alle Richtungen erweitert (28a, H1)."""
        old = self._rendered_mask
        old_reduced = self._rendered_reduced
        self._changed_blocks = None  # Vollweg, außer der Vergleich unten ist möglich (29b)
        if (
            old is None
            or old_reduced is None
            or old.shape != mask.shape
            or grid != self._rendered_grid
            or self._display.tile_state != self._rendered_state  # Anzeige geändert (M2)
        ):
            return list(self._tiles)
        diff = (old != mask) | (old_reduced.levels != reduced.levels)
        self._changed_blocks = diff  # auch für das Teil-Update (29b), nur einmal gerechnet
        if not diff.any():
            return []
        return self.tiles_of_points(_dilate(diff, 2), scale)

    @staticmethod
    def tiles_of_points(diff: np.ndarray, scale: int) -> list[tuple[int, int]]:
        """Kacheln, die einen der markierten Maskenpunkte enthalten, samt
        Überlappungsstreifen. Reine Zuordnung, ohne Erweiterung."""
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

    def _prepare_tile(
        self, key: tuple[int, int], grid: PlayerGrid | None, stored: np.ndarray | None = None
    ) -> tuple[QImage, np.ndarray, bool]:
        """Grundbild einer Kachel: Karte, Helligkeit und Kontrast, Grid. Nur im Hauptfaden
        (alle Qt-Aufrufe hier, getrennt vom Mischen in ``_mix_tile``). Rückgabe: Bild,
        eine numpy-Ansicht seiner Pixel, die das Bild am Leben braucht, und ob ``stored``
        übernommen wurde.

        ``stored``: gespeichertes Grundbild derselben Kachel (Plan 48a). Dann nur dessen
        Pixel in eine Kopie des Kartenausschnitts (gleiches Format, gleiche Eigenschaften),
        ohne Helligkeit, Kontrast und Grid neu zu rechnen."""
        tx, ty = key
        x0, y0 = tx * TILE_SIZE, ty * TILE_SIZE
        w = min(TILE_SIZE + TILE_OVERLAP, self._width - x0)
        h = min(TILE_SIZE + TILE_OVERLAP, self._height - y0)
        image = self._source.copy(x0, y0, w, h)
        if stored is not None and stored.shape == (h, w):
            pixels = np.frombuffer(image.bits(), dtype=np.uint32).reshape(
                h, image.bytesPerLine() // 4
            )[:, :w]
            pixels[:, :] = stored
            return image, pixels, True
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
        pixels = np.frombuffer(image.bits(), dtype=np.uint32).reshape(h, image.bytesPerLine() // 4)
        return image, pixels[:, :w], False

    def _mix_tile(
        self,
        key: tuple[int, int],
        pixels: np.ndarray,
        mask: np.ndarray,
        reduced: Reduced,
        scale: int,
        fog_argb: int,
        dim: int,
        old: tuple[np.ndarray, Reduced] | None = None,
    ) -> QImage | None:
        """Stufen in das Grundbild mischen (28a): aus den verkleinerten Stufen wie bisher,
        danach die Kantenblöcke mit glatter Kante. Mit altem Stand zusätzlich die Pixel des
        Überblendungsbilds (25c): wo es heller wird und von sichtbar zu erkundet das Bild des
        alten Stands, sonst durchsichtig. Aus demselben Grundbild gebaut, nie aus dem alten
        Kachelbild (Prüfbefund H3).

        Schreibt mit numpy in ``pixels``. Rückgabe: Überblendungsbild (Qt-eigener
        Speicher) oder None."""
        fade_pixels = None
        tx, ty = key
        x0, y0 = tx * TILE_SIZE, ty * TILE_SIZE
        h, w = pixels.shape
        # Stufen blockweise, ohne Glättung, nach Helligkeit, Kontrast und Grid (M1, E-054):
        # Stufe 1 "erkundet" mit der Fog-Farbe mischen (Prüfbefund M5 zu 25a), Stufe 0
        # deckend in der Fog-Farbe. So bleibt "erkundet" immer heller als "unbekannt".
        r0, c0 = y0 // scale, x0 // scale
        n_rows, n_cols = math.ceil((y0 + h) / scale) - r0, math.ceil((x0 + w) / scale) - c0
        rows, cols = slice(r0, r0 + n_rows), slice(c0, c0 + n_cols)
        # Blockweise arbeiten statt Stufen auf Pixel hochzurechnen (Zeit, 28a). Eine Kachel
        # am Kartenrand, die nicht in ganze Blöcke aufgeht, bekommt einen Hilfspuffer.
        exact = h == n_rows * scale and w == n_cols * scale and pixels.flags.c_contiguous
        work = pixels if exact else np.zeros((n_rows * scale, n_cols * scale), dtype=np.uint32)
        if not exact:
            work[:h, :w] = pixels
        blocks = work.reshape(n_rows, scale, n_cols, scale).transpose(0, 2, 1, 3)
        level = reduced.levels[rows, cols]
        # Kantenblöcke des neuen und, für die Überblendung, des alten Stands (B-M3)
        edge = edge_blocks(reduced.pad1, r0, c0, n_rows, n_cols) | edge_blocks(
            reduced.pad2, r0, c0, n_rows, n_cols
        )
        if old is not None:
            edge |= edge_blocks(old[1].pad1, r0, c0, n_rows, n_cols) | edge_blocks(
                old[1].pad2, r0, c0, n_rows, n_cols
            )
        ey, ex = np.nonzero(edge)
        base = blocks[ey, ex].copy()  # Grundbild der Kantenblöcke vor dem Mischen
        by, bx = ey + r0, ex + c0
        c1, c2 = self._edge_cover(mask, reduced, by, bx, scale)
        if old is not None:
            old_mask, old_reduced = old
            old_level = old_reduced.levels[rows, cols]
            brighter = level > old_level  # höhere Stufe heißt heller (0 < 1 < 2)
            # Nachtrag 25c (Entscheidung Emil): sichtbar zu erkundet blendet ebenfalls über.
            # Zu "unbekannt" (Pinsel, Rückgängig, Sperre) bleibt sofort.
            dimmed = (old_level == 2) & (level == 1)
            # Alte Deckungsgrade nur dort neu, wo sich die 3 x 3-Umgebung oder die Stufe des
            # Blocks geändert hat, sonst gleich den neuen (Zeit, 28a)
            changed = self._neighbourhood_changed(old_mask, old_reduced, mask, reduced, by, bx)
            o1, o2 = c1.copy(), c2.copy()
            if changed.any():
                o1[changed], o2[changed] = self._edge_cover(
                    old_mask, old_reduced, by[changed], bx[changed], scale
                )
            # Kantenpixel gleitend (28a, M3): heller, oder dunkler ohne Anteil Richtung
            # unbekannt (c1 sinkt nicht, B-N3)
            new_sum = c1.astype(np.int16) + c2
            old_sum = o1.astype(np.int16) + o2
            edge_fade = (new_sum > old_sum) | ((old_sum > new_sum) & (c1 >= o1))
            if brighter.any() or dimmed.any() or edge_fade.any():
                # Qt-eigenes Bild, numpy schreibt direkt hinein: keine Kopie und kein
                # Speicher, der vor dem Pixmap freigegeben wird (Absturz beim Bau von 28a)
                fade_qimage = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
                fade_qimage.fill(0)  # durchsichtig
                fade_view = np.frombuffer(fade_qimage.bits(), dtype=np.uint32).reshape(
                    h, fade_qimage.bytesPerLine() // 4
                )[:, :w]
                fade = fade_view if exact else np.zeros(work.shape, dtype=np.uint32)
                faded = fade.reshape(n_rows, scale, n_cols, scale).transpose(0, 2, 1, 3)
                faded[brighter & (old_level == 0)] = fog_argb
                was_explored = brighter & (old_level == 1)
                if was_explored.any():
                    faded[was_explored] = mix_explored(blocks[was_explored], fog_argb, dim)
                faded[dimmed] = blocks[dimmed]  # Grundbild: Karte, wie eben noch gesehen
                if edge_fade.any():
                    # Altes Bild nur an überblendeten Kantenpixeln mischen (Zeit)
                    values = np.zeros(base.shape, dtype=np.uint32)
                    values[edge_fade] = blend_levels(
                        base[edge_fade], o1[edge_fade], o2[edge_fade], fog_argb, dim
                    )
                    faded[ey, ex] = values
                elif len(ey):
                    faded[ey, ex] = np.uint32(0)
                if not exact:
                    fade_view[:, :] = fade[:h, :w]
                fade_pixels = fade_qimage
        explored = level == 1
        if explored.any():
            blocks[explored] = mix_explored(blocks[explored], fog_argb, dim)
        blocks[level == 0] = fog_argb
        if len(ey):
            blocks[ey, ex] = blend_levels(base, c1, c2, fog_argb, dim)
        if not exact:
            pixels[:, :] = work[:h, :w]
        return fade_pixels

    @staticmethod
    def _tile_pixels(image: QImage, scale: int) -> np.ndarray | None:
        """numpy-Ansicht auf ein gespeichertes Kachelbild für das Teil-Update, oder None,
        wenn die Kachel nicht in ganzen Blöcken aufgeht (dann Vollweg, 29b). Die Ansicht
        gilt nur bis zum QPixmap.fromImage dieser Kachel (Speicher-Regel). Hinweis: Bei einem
        Maßstab, durch den TILE_SIZE + TILE_OVERLAP nicht teilbar ist, gehen die inneren
        Kacheln nicht auf und das Teil-Update fällt aus (heute fest 4, P-N5)."""
        h, w = image.height(), image.width()
        if h % scale or w % scale:
            return None
        pixels = np.frombuffer(image.bits(), dtype=np.uint32).reshape(h, image.bytesPerLine() // 4)[
            :, :w
        ]
        return pixels if pixels.flags.c_contiguous else None

    def _mix_blocks(
        self,
        key: tuple[int, int],
        pixels: np.ndarray,
        base: np.ndarray,
        select: np.ndarray,
        mask: np.ndarray,
        reduced: Reduced,
        scale: int,
        fog_argb: int,
        dim: int,
        old: tuple[np.ndarray, Reduced] | None = None,
    ) -> QImage | None:
        """Teil-Update (29b): wie ``_mix_tile``, aber nur für die Blöcke in ``select``, in
        das zuletzt gemischte Kachelbild ``pixels``, aus dem gespeicherten Grundbild
        ``base``. Ein Block hängt nur von seiner Rohstufe (Gurt), seiner verkleinerten Stufe
        und der 3 x 3-Umgebung der verkleinerten Stufen ab, die Überblendung ebenso. Blöcke
        außerhalb von ``select`` sind deshalb unverändert richtig. Gleiches Ergebnis wie die
        ganze Kachel (Pflichttest)."""
        tx, ty = key
        h, w = pixels.shape
        r0, c0 = ty * TILE_SIZE // scale, tx * TILE_SIZE // scale
        n_rows, n_cols = h // scale, w // scale
        rows, cols = slice(r0, r0 + n_rows), slice(c0, c0 + n_cols)
        sy, sx = np.nonzero(select[rows, cols])
        if len(sy) == 0:
            return None
        blocks = pixels.reshape(n_rows, scale, n_cols, scale).transpose(0, 2, 1, 3)
        base4 = base.reshape(n_rows, scale, n_cols, scale).transpose(0, 2, 1, 3)
        src = base4[sy, sx]  # Grundbild der gewählten Blöcke (Kopie durch die Indexierung)
        lev = reduced.levels[rows, cols][sy, sx]
        ry, rx = sy + r0, sx + c0  # Blöcke in Kartenkoordinaten
        # Kantenblöcke über die ganze Kachel wie im Vollweg, dann nur die ausgewählten:
        # zusammenhängende Schnitte sind schneller als verstreute Zugriffe (gemessen, P-M5)
        edge = edge_blocks(reduced.pad1, r0, c0, n_rows, n_cols) | edge_blocks(
            reduced.pad2, r0, c0, n_rows, n_cols
        )
        if old is not None:  # Kanten des alten Stands wie im Vollweg
            edge |= edge_blocks(old[1].pad1, r0, c0, n_rows, n_cols) | edge_blocks(
                old[1].pad2, r0, c0, n_rows, n_cols
            )
        esel = edge[sy, sx]
        by, bx = ry[esel], rx[esel]
        c1, c2 = self._edge_cover(mask, reduced, by, bx, scale)
        fade_pixels = None
        if old is not None:
            old_mask, old_reduced = old
            old_lev = old_reduced.levels[rows, cols][sy, sx]
            brighter = lev > old_lev
            dimmed = (old_lev == 2) & (lev == 1)
            changed = self._neighbourhood_changed(old_mask, old_reduced, mask, reduced, by, bx)
            o1, o2 = c1.copy(), c2.copy()
            if changed.any():
                o1[changed], o2[changed] = self._edge_cover(
                    old_mask, old_reduced, by[changed], bx[changed], scale
                )
            new_sum = c1.astype(np.int16) + c2
            old_sum = o1.astype(np.int16) + o2
            edge_fade = (new_sum > old_sum) | ((old_sum > new_sum) & (c1 >= o1))
            if brighter.any() or dimmed.any() or edge_fade.any():
                # Qt-eigenes Bild wie im Vollweg (Absturz beim Bau von 28a)
                fade_qimage = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
                fade_qimage.fill(0)  # durchsichtig
                fade_view = np.frombuffer(fade_qimage.bits(), dtype=np.uint32).reshape(
                    h, fade_qimage.bytesPerLine() // 4
                )[:, :w]
                faded = fade_view.reshape(n_rows, scale, n_cols, scale).transpose(0, 2, 1, 3)
                values = np.zeros(src.shape, dtype=np.uint32)
                values[brighter & (old_lev == 0)] = fog_argb
                was_explored = brighter & (old_lev == 1)
                if was_explored.any():
                    values[was_explored] = mix_explored(src[was_explored], fog_argb, dim)
                values[dimmed] = src[dimmed]  # Grundbild: Karte, wie eben noch gesehen
                # Kantenblöcke überschreiben wie im Vollweg: altes Bild nur an überblendeten
                # Kantenpixeln, sonst durchsichtig
                edge_values = np.zeros((len(by), scale, scale), dtype=np.uint32)
                if edge_fade.any():
                    edge_values[edge_fade] = blend_levels(
                        src[esel][edge_fade], o1[edge_fade], o2[edge_fade], fog_argb, dim
                    )
                values[esel] = edge_values
                faded[sy, sx] = values
                fade_pixels = fade_qimage
        out = src.copy()
        explored = lev == 1
        if explored.any():
            out[explored] = mix_explored(src[explored], fog_argb, dim)
        out[lev == 0] = fog_argb
        if len(by):
            out[esel] = blend_levels(src[esel], c1, c2, fog_argb, dim)
        blocks[sy, sx] = out
        return fade_pixels

    @staticmethod
    def _neighbourhood_changed(
        old_mask: np.ndarray,
        old: Reduced,
        mask: np.ndarray,
        new: Reduced,
        by: np.ndarray,
        bx: np.ndarray,
    ) -> np.ndarray:
        """Hat sich für die Blöcke (by, bx) etwas geändert, das ihre Deckungsgrade
        bestimmt: die eigene Stufe (Gurt) oder ein Block der 3 x 3-Umgebung in e1 oder e2."""
        changed = old_mask[by, bx] != mask[by, bx]
        for dy in range(3):
            for dx in range(3):
                ty, tx = by + dy, bx + dx  # Rand-Raster: Block (by, bx) liegt bei +1
                changed |= old.pad1[ty, tx] != new.pad1[ty, tx]
                changed |= old.pad2[ty, tx] != new.pad2[ty, tx]
        return changed

    @staticmethod
    def _edge_cover(
        mask: np.ndarray, reduced: Reduced, by: np.ndarray, bx: np.ndarray, scale: int
    ) -> tuple[np.ndarray, np.ndarray]:
        """Deckungsgrade c1 (erkundet oder sichtbar) und c2 (sichtbar) der Kantenblöcke mit
        Sicherheitsgurt (28a, M1): c1 nie über Stufe 1 oder 2 des Blocks, c2 nie über c1
        und nie außerhalb der Stufe 2. Ein Fehler in der Kante kann so nichts zeigen, was
        der Block nicht zeigen darf."""
        c1 = block_cover(reduced.pad1, by, bx, scale)
        c2 = block_cover(reduced.pad2, by, bx, scale)
        level = mask[by, bx][:, None, None]
        c1 = np.where(level >= 1, c1, np.uint8(0))
        c2 = np.where(level == 2, np.minimum(c2, c1), np.uint8(0))
        return c1, c2
