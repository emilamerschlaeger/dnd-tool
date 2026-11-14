"""Kamera-Basis: eine QGraphicsView mit eigenem Zoom und Ausschnitt (E-022)."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QSize, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QResizeEvent, QWheelEvent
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
        # Keine Scrollbalken: Verschieben läuft per Ziehen. Scrollbalken würden die
        # Ansichtsfläche ändern und das Mitskalieren beim Größenwechsel verfälschen.
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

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

    def _fit_zoom(self, size: QSize) -> float | None:
        """Zoom, bei dem die ganze Szene in ein Fenster dieser Größe passt."""
        rect = self.sceneRect()
        if rect.isEmpty() or size.width() <= 0 or size.height() <= 0:
            return None
        return min(size.width() / rect.width(), size.height() / rect.height())

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802 (Qt-Name)
        """Karte folgt der Fenstergröße, Ausschnitt bleibt gleich (Entscheidung Emil, Variante A).

        Der Zoom bleibt relativ zur eingepassten Karte gleich. Eine eingepasste
        Karte bleibt also eingepasst, ein hineingezoomter Ausschnitt bleibt
        erhalten. Die Mitte des Ausschnitts bleibt stehen.
        """
        if not event.oldSize().isValid():
            super().resizeEvent(event)
            return  # erstes Anzeigen: das Einpassen übernimmt der Startpunkt
        # Qt hat die Ansichtsfläche hier schon umgestellt. Die alte Fläche ergibt
        # sich aus der alten Fenstergröße abzüglich des (gleichbleibenden) Rahmens.
        new_size = self.viewport().size()
        frame = event.size() - new_size
        old_size = event.oldSize() - frame
        # Mitte des Ausschnitts, bezogen auf die alte Fläche
        old_center = QPoint(old_size.width() // 2, old_size.height() // 2)
        center = self.mapToScene(old_center)
        super().resizeEvent(event)
        old_fit = self._fit_zoom(old_size)
        new_fit = self._fit_zoom(new_size)
        if old_fit is None or new_fit is None:
            return
        factor = new_fit / old_fit
        self.scale(factor, factor)  # bewusst ohne Zoom-Grenzen, sonst wäre es nicht umkehrbar
        self.centerOn(center)
