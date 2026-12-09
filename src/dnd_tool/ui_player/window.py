"""Spielerfenster: Vollbild auf dem zweiten Bildschirm, sonst normales Fenster (B1).

Seit B2 (E-050, E-051) ist das Spielerfenster passiv: Es zeigt den Bereich, den der
Startpunkt per ``show_region`` übergibt, und meldet nur seine Größe zurück. Maus, Rad
und Tasten (außer Esc) werden verworfen. ``ui_player`` kennt das Kameramodell nicht.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QGuiApplication,
    QKeyEvent,
    QPixmapCache,
    QResizeEvent,
    QScreen,
)
from PySide6.QtWidgets import QFrame, QGraphicsView

from dnd_tool.ui_common.camera_view import CameraView
from dnd_tool.ui_player.display import PlayerDisplay
from dnd_tool.ui_player.renderer import PlayerRenderer, opaque_argb

# Anteil des Bildschirms im Fenstermodus, statt fester Pixelmaße
WINDOWED_FRACTION = 0.6
# Zwischenspeicher für skalierte Kachelbilder (DeviceCoordinateCache). Der Standard von
# 10 MB reicht bei 1920 x 1080 und Standard-Zoom nicht: Jedes Bild der Überblendung
# skalierte die Kacheln neu, 13 ms und Spitzen bis 75 ms. Ab 128 MB etwa 1,5 ms
# (Prüfbefund M2 nach 25c, gemessen 2026-11-23). Wird nur bei Bedarf belegt.
PIXMAP_CACHE_KB = 128 * 1024


def choose_player_screen(app: QGuiApplication) -> QScreen | None:
    """Erster Bildschirm, der nicht der primäre ist, oder None."""
    primary = app.primaryScreen()
    for screen in app.screens():
        if screen is not primary:
            return screen
    return None


class PlayerWindow(CameraView):
    """Keine Interaktion. Zeigt genau den übergebenen Bereich. Esc beendet das Vollbild."""

    def __init__(self, renderer: PlayerRenderer) -> None:
        super().__init__(renderer.scene, "Spieler")
        if QPixmapCache.cacheLimit() < PIXMAP_CACHE_KB:
            QPixmapCache.setCacheLimit(PIXMAP_CACHE_KB)
        self.renderer = renderer
        self.setInteractive(False)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        # Kein Mauszeiger über der Karte (Nachtrag B1, V3-02a): Fährt die Maus des DM auf den
        # Beamer, sehen die Spieler keinen Pfeil. Titelleiste und Rahmen behalten ihn
        self.viewport().setCursor(Qt.CursorShape.BlankCursor)
        # Kein Systemrahmen: Das ganze Fenster hat die Fog-Farbe (N5, E-054)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.set_background(renderer.display.fog_rgb)
        # Rückkanal: nur die Größe der Ansichtsfläche (E-050)
        self.on_viewport_size: Callable[[int, int], None] | None = None
        self.region: tuple[float, float, float, float] | None = None

    def set_renderer(self, renderer: PlayerRenderer) -> None:
        """Neue Spieler-Szene nach Kartenwechsel (startet vollständig zugedeckt, E-040)."""
        self.renderer = renderer
        self.setScene(renderer.scene)
        self.set_background(renderer.display.fog_rgb)
        if self.region is not None:
            self.show_region(*self.region)

    def set_background(self, rgb: str) -> None:
        """Hintergrund außerhalb der Karte in der Fog-Farbe, voll deckend (E-054)."""
        self.setBackgroundBrush(QBrush(QColor.fromRgba(opaque_argb(rgb))))

    def set_display(self, display: PlayerDisplay) -> None:
        """Darstellung ändern (B3): Renderer und Hintergrund zusammen."""
        self.renderer.set_display(display)
        self.set_background(display.fog_rgb)

    # --- Bereich anzeigen (B2) ---

    def show_region(self, x: float, y: float, width: float, height: float) -> None:
        """Zeigt genau diesen Kartenbereich. Er hat bereits das Seitenverhältnis der Ansicht.

        Der Bereich wird als Ansichtsrechteck der View gesetzt, nicht an der Szene
        (E-051). So begrenzt oder zentriert Qt nichts, auch über den Kartenrand hinaus.
        """
        self.region = (x, y, width, height)
        rect = QRectF(x, y, width, height)
        self.setSceneRect(rect)
        viewport = self.viewport().size()
        if viewport.width() <= 0 or width <= 0:
            return
        scale = viewport.width() / width
        self.resetTransform()
        self.scale(scale, scale)
        self.centerOn(rect.center())

    def visible_scene_rect(self) -> QRectF:
        """Tatsächlich sichtbarer Kartenbereich (für Tests und Abnahme)."""
        return self.mapToScene(self.viewport().rect()).boundingRect()

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802 (Qt-Name)
        # Nicht die Größenregel aus CameraView (Variante A): Das Spielerfenster meldet
        # nur seine Größe, der Startpunkt rechnet den Bereich neu (E-050, Prüfbefund P2)
        QGraphicsView.resizeEvent(self, event)
        size = self.viewport().size()
        if self.on_viewport_size is not None:
            self.on_viewport_size(size.width(), size.height())

    # --- passiv (Prüfbefund P5) ---

    def wheelEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        event.ignore()

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        event.ignore()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        event.ignore()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 (Qt-Name)
        event.ignore()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt-Name)
        if event.key() == Qt.Key.Key_Escape and self.isFullScreen():
            self.leave_fullscreen()
            return
        event.ignore()  # Pfeiltasten, Bild auf/ab usw. verschieben nichts

    # --- Fenster und Vollbild (B1) ---

    def _normal_size(self, app: QGuiApplication) -> None:
        available = app.primaryScreen().availableGeometry()
        self.resize(
            int(available.width() * WINDOWED_FRACTION),
            int(available.height() * WINDOWED_FRACTION),
        )

    def show_on(self, app: QGuiApplication) -> bool:
        """Zeigt das Fenster. Rückgabe True, wenn es im Vollbild auf dem zweiten Bildschirm ist."""
        screen = choose_player_screen(app)
        if screen is None:
            self._normal_size(app)
            self.show()
            return False
        self.enter_fullscreen(screen)
        return True

    def enter_fullscreen(self, screen: QScreen) -> None:
        self.setGeometry(screen.geometry())
        self.create()
        self.windowHandle().setScreen(screen)
        self.showFullScreen()

    def leave_fullscreen(self) -> None:
        """Zurück ins normale Fenster, mit normaler Größe (Prüfbefund P4)."""
        self.showNormal()
        app = QGuiApplication.instance()
        if app is not None:
            self._normal_size(app)
