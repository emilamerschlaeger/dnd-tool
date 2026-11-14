"""Kamera-Basis: eine QGraphicsView mit eigenem Zoom und Ausschnitt (E-022)."""

from __future__ import annotations

from PySide6.QtGui import QBrush, QColor, QPainter, QWheelEvent
from PySide6.QtWidgets import QGraphicsScene, QGraphicsView


class CameraView(QGraphicsView):
    """Zoom per Mausrad, Verschieben per Ziehen. Grenzen sind Faktoren, keine Pixel."""

    ZOOM_STEP = 1.15
    MIN_ZOOM = 0.05
    MAX_ZOOM = 8.0

    def __init__(self, scene: QGraphicsScene, title: str) -> None:
        super().__init__(scene)
        self.setWindowTitle(title)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setBackgroundBrush(QBrush(QColor("black")))

    def zoom(self) -> float:
        return self.transform().m11()

    def zoom_by(self, factor: float) -> bool:
        """Zoomt um ``factor``. Rückgabe False, wenn die Grenze überschritten würde."""
        new_zoom = self.zoom() * factor
        if not self.MIN_ZOOM <= new_zoom <= self.MAX_ZOOM:
            return False
        self.scale(factor, factor)
        return True

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802 (Qt-Name)
        steps = event.angleDelta().y() / 120
        if steps:
            self.zoom_by(self.ZOOM_STEP**steps)
