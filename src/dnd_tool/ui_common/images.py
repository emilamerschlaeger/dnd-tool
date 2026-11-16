"""Reine Bildhelfer für Token-Bilder (T1, E-048). Ohne Bezug zum Modell.

Eingaben sind nur Bytes, Zahlen und Bild-IDs. Kein Import aus ``dnd_tool``
(Import-Test). Beide Fenster nutzen denselben runden Zuschnitt.
"""

from __future__ import annotations

import math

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


class TokenImageCache:
    """Dekodiert jedes Bild einmal pro Bild-ID, schneidet einmal pro Größe zu (Prüfung M2)."""

    def __init__(self) -> None:
        self._decoded: dict[str, QImage | None] = {}
        self._round: dict[tuple[str, int, str | None], QPixmap] = {}
        self.decodes = 0  # Zähler für Tests

    def pixmap(
        self, image_id: str, data: bytes, diameter: float, background: str | None = None
    ) -> QPixmap | None:
        """Rundes Bild oder None, wenn die Daten kein Bild sind (Farbkreis, Prüfung M1)."""
        if image_id not in self._decoded:
            self._decoded[image_id] = decode_image(data)
            self.decodes += 1
        image = self._decoded[image_id]
        if image is None:
            return None
        key = (image_id, max(1, round(diameter)), background)
        if key not in self._round:
            self._round[key] = round_pixmap(image, key[1], background)
        return self._round[key]

    def keep_only(self, image_ids: set[str]) -> None:
        """Bilder vergessen, die gerade nicht gebraucht werden."""
        for image_id in [i for i in self._decoded if i not in image_ids]:
            del self._decoded[image_id]
        for key in [k for k in self._round if k[0] not in image_ids]:
            del self._round[key]

    @property
    def image_ids(self) -> set[str]:
        return set(self._decoded)
