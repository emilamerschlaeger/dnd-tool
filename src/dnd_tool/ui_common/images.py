"""Reine Bildhelfer für Token-Bilder (T1, E-048). Ohne Bezug zum Modell.

Eingaben sind nur Bytes, Zahlen und Bild-IDs. Kein Import aus ``dnd_tool``
(Import-Test). Beide Fenster nutzen denselben runden Zuschnitt.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QImage, QImageReader, QPainter, QPainterPath, QPixmap

# Große Bilder (z. B. 4000 px) werden beim Dekodieren verkleinert (Prüfung M2)
MAX_DECODED_SIDE = 1024


def decode_image(data: bytes, max_side: int = MAX_DECODED_SIDE) -> QImage | None:
    """Dekodiert Bilddaten, verkleinert auf höchstens ``max_side``. None, wenn kein Bild."""
    buffer = QBuffer()
    buffer.setData(QByteArray(data))
    if not buffer.open(QIODevice.OpenModeFlag.ReadOnly):
        return None
    reader = QImageReader(buffer)
    size = reader.size()
    if size.isValid() and max(size.width(), size.height()) > max_side:
        reader.setScaledSize(
            size.scaled(QSize(max_side, max_side), Qt.AspectRatioMode.KeepAspectRatio)
        )
    image = reader.read()
    buffer.close()
    return None if image.isNull() else image


def trim_transparent(image: QImage) -> QImage:
    """Schneidet völlig durchsichtige Ränder ab, damit das sichtbare Motiv im Kreis
    größer erscheint (Wunsch Emil, 2026-11-16). Voll deckende Bilder bleiben gleich."""
    if not image.hasAlphaChannel():
        return image
    argb = image.convertToFormat(QImage.Format.Format_ARGB32)
    pixels = np.frombuffer(argb.constBits(), dtype=np.uint32).reshape(
        argb.height(), argb.bytesPerLine() // 4
    )[:, : argb.width()]
    visible = (pixels >> 24) > 0
    if not visible.any():
        return image
    rows = np.nonzero(visible.any(axis=1))[0]
    cols = np.nonzero(visible.any(axis=0))[0]
    x0, x1, y0, y1 = int(cols[0]), int(cols[-1]), int(rows[0]), int(rows[-1])
    if (x0, y0, x1, y1) == (0, 0, image.width() - 1, image.height() - 1):
        return image
    return argb.copy(x0, y0, x1 - x0 + 1, y1 - y0 + 1)


def round_pixmap(image: QImage, diameter: int, background: str | None = None) -> QPixmap:
    """Rundes Token-Bild mit ``diameter`` Pixeln Kantenlänge.

    Das Bild ist vollständig sichtbar: Es wird so verkleinert, dass es ganz in den
    Kreis passt, und mittig gesetzt (Wunsch Emil, 2026-11-16). ``background`` füllt den
    Kreis vorher, damit freie Flächen und durchsichtige Bildstellen nahtlos die
    Token-Farbe zeigen (Nachtrag T1).
    """
    d = max(1, diameter)
    # Rechteck passt ganz in den Kreis, wenn seine Diagonale dem Durchmesser entspricht
    factor = d / math.hypot(image.width(), image.height())
    w = max(1, round(image.width() * factor))
    h = max(1, round(image.height() * factor))
    scaled = image.scaled(
        w, h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation
    )
    x = (d - w) // 2
    y = (d - h) // 2
    result = QPixmap(d, d)
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath()
    path.addEllipse(QRectF(0, 0, d, d))
    painter.setClipPath(path)
    if background is not None:
        painter.fillRect(0, 0, d, d, QColor(background))
    painter.drawImage(x, y, scaled)
    painter.end()
    return result


# Roter Ring der Monster-Bilder (Nachtrag T1, E-156): Farbgrenzen, Mindestanteil roter
# Pixel, höchste Breite des Rings und Abdeckung rundum (Winkelfächer)
RING_RED_MIN = 110
RING_OTHER_MAX = 90
RING_ALPHA_MIN = 200
RING_MIN_SHARE = 0.005
RING_MAX_BAND = 0.15  # Breite des Rings höchstens dieser Anteil am Außenradius
RING_MIN_RADIUS = 0.25  # Außenradius mindestens dieser Anteil an der kürzeren Bildseite
RING_SECTORS = 72
RING_MIN_SECTORS = 68  # fast geschlossen: wenige Lücken, z. B. durch Überstand
RING_MIN_DENSITY = 0.2  # Anteil roter Pixel an der Fläche des Rings (Ring ist schattiert)
# Kein Hintergrund außen am Ring (M4 der Prüfung nach dem Bau zu 42, neu nach der Prüfung zu
# 43): Ein schmaler Streifen direkt außerhalb des Rings, in Winkelabschnitte geteilt. Ein
# Hintergrund deckt ihn rundum, ein Überstand nur auf einigen Abschnitten. Kein Ring, wenn
# mindestens dieser Anteil der Abschnitte mit Pixeln im Bild deckend ist
RING_BAND_WIDTH = 0.08  # Breite des Streifens als Anteil am Außenradius, mindestens 3 px
RING_MAX_OPAQUE_SECTORS = 0.9
# Erkennung auf einer verkleinerten Kopie (N1 der Prüfung nach dem Bau zu 42)
RING_DETECT_MAX_SIDE = 512

# Grenzen der Erkennung (N2 der Prüfung nach dem Bau zu 42). Nicht erkannt werden, dann gilt
# der bisherige runde Zuschnitt:
# - sehr dunkles Rot (Rotanteil unter RING_RED_MIN) oder Rot mit viel Grün oder Blau,
# - Ringe mit Lücken über etwa 20 Grad zusammen (RING_MIN_SECTORS von RING_SECTORS),
# - Ringe breiter als RING_MAX_BAND des Radius oder kleiner als RING_MIN_RADIUS des Bilds,
# - Bilder ohne Durchsichtigkeit (JPG) oder mit deckendem Grund rund um den Ring, etwa ein
#   roter Ring auf weißem Grund. Ebenso ein Bild, dessen Überstand den Ring fast rundum
#   umschließt (etwa eine Aura): Es wird rund zugeschnitten.
# Bekannte Grenzen der Streifenregel (N2 der Prüfung nach dem Bau zu 43b, Entscheidung Emil:
# nur dokumentieren). Alle sind Darstellungsfehler, kein Leck, denn auch der Überstand wird im
# Spielerfenster auf den gesehenen Bereich zugeschnitten:
# - halbdurchsichtiger Grund (Alpha unter 128) gilt als Ring-Bild, das Rechteck als Überstand,
# - deckender Grund mit durchsichtigem Abstand zum Ring, breiter als der Streifen, ebenso,
# - Ring am Bildrand mit Überstand nur in den Ecken wird rund zugeschnitten,
# - deckende Außenlinie oder Glühen rundum, breiter als etwa der halbe Streifen, ebenso.


@dataclass(frozen=True)
class Ring:
    """Roter Ring eines Token-Bilds: Mittelpunkt und Außenradius in Bildpixeln."""

    cx: float
    cy: float
    radius: float


def find_ring(image: QImage) -> Ring | None:
    """Erkennt einen roten, fast geschlossenen, schmalen Kreisring (Monster-Bilder, E-156).
    None, wenn es keinen gibt: dann gilt der bisherige runde Zuschnitt. Große Bilder werden
    für die Erkennung verkleinert, das Ergebnis gilt in Pixeln des übergebenen Bilds."""
    if not image.hasAlphaChannel():
        return None  # deckendes Bild: nie ein Ring-Bild (M4)
    w, h = image.width(), image.height()
    if max(w, h) <= RING_DETECT_MAX_SIDE:
        return _find_ring(image)
    small = image.scaled(
        RING_DETECT_MAX_SIDE,
        RING_DETECT_MAX_SIDE,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    ring = _find_ring(small)
    if ring is None:
        return None
    fx, fy = w / small.width(), h / small.height()
    return Ring(ring.cx * fx, ring.cy * fy, ring.radius * (fx + fy) / 2)


def _find_ring(image: QImage) -> Ring | None:
    argb = image.convertToFormat(QImage.Format.Format_ARGB32)
    w, h = argb.width(), argb.height()
    if w < 8 or h < 8:
        return None
    pixels = np.frombuffer(argb.constBits(), dtype=np.uint8).reshape(h, argb.bytesPerLine())[
        :, : w * 4
    ]
    b, g, r, a = (pixels[:, i::4].astype(np.int16) for i in range(4))
    red = (
        (r >= RING_RED_MIN) & (g <= RING_OTHER_MAX) & (b <= RING_OTHER_MAX) & (a >= RING_ALPHA_MIN)
    )
    ys, xs = np.nonzero(red)
    if len(xs) < RING_MIN_SHARE * w * h:
        return None
    x, y = xs + 0.5, ys + 0.5  # Pixelmitten
    # Kreis durch die roten Pixel, rote Bildteile neben dem Ring (z. B. Federn) als
    # Ausreißer schrittweise weglassen
    keep = np.ones(len(x), dtype=bool)
    cx = cy = radius = 0.0
    for _ in range(5):
        if keep.sum() < 3:
            return None
        cx, cy, radius = _fit_circle(x[keep], y[keep])
        residual = np.abs(np.hypot(x - cx, y - cy) - radius)
        keep = residual <= RING_MAX_BAND * radius
    dist = np.hypot(x[keep] - cx, y[keep] - cy)
    inner, outer = np.percentile(dist, [2, 99.5])
    if outer < RING_MIN_RADIUS * min(w, h) or outer - inner > RING_MAX_BAND * outer:
        return None
    band = (dist >= inner) & (dist <= outer)
    area = math.pi * (outer * outer - inner * inner)
    if band.sum() < RING_MIN_DENSITY * area:
        return None
    angles = np.arctan2(y[keep][band] - cy, x[keep][band] - cx)
    sectors = np.unique(((angles + math.pi) / (2 * math.pi) * RING_SECTORS).astype(int))
    if len(sectors) < RING_MIN_SECTORS:
        return None
    if _background_around(a, cx, cy, float(outer)):
        return None  # sonst würde das ganze Rechteck zum Überstand (M4)
    return Ring(float(cx), float(cy), float(outer) + 0.5)


def _background_around(alpha: np.ndarray, cx: float, cy: float, outer: float) -> bool:
    """Deckt ein Grund den Streifen direkt außerhalb des Rings fast rundum? Abschnitte ohne
    Pixel im Bild (Ring berührt den Bildrand) zählen nicht mit."""
    h, w = alpha.shape
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
    dist = np.hypot(dx, dy)
    width = max(3.0, RING_BAND_WIDTH * outer)
    band = (dist > outer + 1.5) & (dist <= outer + 1.5 + width)
    if not band.any():
        return False
    sector = ((np.arctan2(dy[band], dx[band]) + math.pi) / (2 * math.pi) * RING_SECTORS).astype(
        int
    ) % RING_SECTORS
    total = np.bincount(sector, minlength=RING_SECTORS)
    opaque = np.bincount(sector, weights=alpha[band] >= 128, minlength=RING_SECTORS)
    counted = total >= 3
    if not counted.any():
        return False
    covered = (opaque[counted] >= 0.5 * total[counted]).sum()
    return covered >= RING_MAX_OPAQUE_SECTORS * counted.sum()


def _fit_circle(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Kreis nach kleinsten Quadraten (Kasa): x² + y² = a·x + b·y + c."""
    matrix = np.column_stack([x, y, np.ones_like(x)])
    (a, b, c), *_ = np.linalg.lstsq(matrix, x * x + y * y, rcond=None)
    cx, cy = a / 2, b / 2
    return float(cx), float(cy), float(math.sqrt(max(c + cx * cx + cy * cy, 0.0)))


@dataclass(frozen=True)
class TokenPixmap:
    """Bild eines Tokens samt Lage: ``center`` ist die Token-Mitte und ``radius`` der
    Token-Radius, beides in Pixeln des Pixmaps. Bei Ring-Bildern ist das Pixmap größer als
    der Token-Kreis (Überstand, E-156)."""

    pixmap: QPixmap
    center_x: float
    center_y: float
    radius: float
    ring: bool

    def place(self, item, diameter: float) -> None:
        """Setzt ein QGraphicsPixmapItem (Kind des Tokens) auf Maßstab und Lage."""
        scale = (diameter / 2) / max(self.radius, 1e-9)
        item.setPixmap(self.pixmap)
        item.setScale(scale)
        item.setPos(-self.center_x * scale, -self.center_y * scale)


def ring_pixmap(image: QImage, diameter: int, ring: Ring) -> TokenPixmap:
    """Ganzes Bild, so skaliert, dass der Außenrand des Rings den Durchmesser hat. Kein
    runder Zuschnitt: Bildteile über den Ring hinaus bleiben (E-156)."""
    factor = (max(1, diameter) / 2) / ring.radius
    w = max(1, round(image.width() * factor))
    h = max(1, round(image.height() * factor))
    scaled = image.scaled(
        w, h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation
    )
    fx, fy = w / image.width(), h / image.height()
    return TokenPixmap(
        QPixmap.fromImage(scaled), ring.cx * fx, ring.cy * fy, ring.radius * factor, True
    )


class TokenImageCache:
    """Dekodiert jedes Bild einmal pro Bild-ID, schneidet einmal pro Größe zu (Prüfung M2).
    Die Ringerkennung läuft einmal je Bild (E-156)."""

    def __init__(self) -> None:
        self._decoded: dict[str, QImage | None] = {}
        self._rings: dict[str, Ring | None] = {}
        self._round: dict[tuple, TokenPixmap] = {}
        self.decodes = 0  # Zähler für Tests

    def _image(self, image_id: str, data: bytes) -> QImage | None:
        if image_id not in self._decoded:
            decoded = decode_image(data)
            image = None if decoded is None else trim_transparent(decoded)
            self._decoded[image_id] = image
            self._rings[image_id] = None if image is None else find_ring(image)
            self.decodes += 1
        return self._decoded[image_id]

    def pixmap(
        self, image_id: str, data: bytes, diameter: float, background: str | None = None
    ) -> QPixmap | None:
        """Rundes Bild oder None, wenn die Daten kein Bild sind (Farbkreis, Prüfung M1)."""
        shown = self.token_pixmap(image_id, data, diameter, background, allow_ring=False)
        return None if shown is None else shown.pixmap

    def token_pixmap(
        self,
        image_id: str,
        data: bytes,
        diameter: float,
        background: str | None = None,
        allow_ring: bool = True,
    ) -> TokenPixmap | None:
        """Bild mit Lage. Ring-Bilder (E-156) nur mit ``allow_ring`` (nie für
        Spielerfiguren), sonst rund im Kreis wie bisher. None ohne lesbares Bild."""
        image = self._image(image_id, data)
        if image is None:
            return None
        d = max(1, round(diameter))
        ring = self._rings.get(image_id) if allow_ring else None
        key = (image_id, d, None if ring is not None else background, ring is not None)
        if key not in self._round:
            if ring is not None:
                self._round[key] = ring_pixmap(image, d, ring)
            else:
                self._round[key] = TokenPixmap(
                    round_pixmap(image, d, background), d / 2, d / 2, d / 2, False
                )
        return self._round[key]

    def drop_sizes(self) -> None:
        """Alle zugeschnittenen Größen vergessen, dekodierte Bilder behalten
        (z. B. nach Wechsel der Token-Größe im Spielerfenster, B3)."""
        self._round.clear()

    def keep_only(self, image_ids: set[str]) -> None:
        """Bilder vergessen, die gerade nicht gebraucht werden."""
        for image_id in [i for i in self._decoded if i not in image_ids]:
            del self._decoded[image_id]
            self._rings.pop(image_id, None)
        for key in [k for k in self._round if k[0] not in image_ids]:
            del self._round[key]

    @property
    def image_ids(self) -> set[str]:
        return set(self._decoded)
