"""Spielerfenster: Vollbild auf dem zweiten Bildschirm, sonst normales Fenster (B1)."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QKeyEvent, QScreen

from dnd_tool.ui_common.camera_view import CameraView
from dnd_tool.ui_player.renderer import PlayerRenderer

# Anteil des Bildschirms im Fenstermodus, statt fester Pixelmaße
WINDOWED_FRACTION = 0.6


def choose_player_screen(app: QGuiApplication) -> QScreen | None:
    """Erster Bildschirm, der nicht der primäre ist, oder None."""
    primary = app.primaryScreen()
    for screen in app.screens():
        if screen is not primary:
            return screen
    return None


class PlayerWindow(CameraView):
    """Keine Interaktion mit Tokens. Esc beendet das Vollbild."""

    def __init__(self, renderer: PlayerRenderer) -> None:
        super().__init__(renderer.scene, "Spieler")
        self.renderer = renderer
        self.setInteractive(False)

    def set_renderer(self, renderer: PlayerRenderer) -> None:
        """Neue Spieler-Szene nach Kartenwechsel (startet vollständig zugedeckt, E-040)."""
        self.renderer = renderer
        self.setScene(renderer.scene)

    def fit_map(self) -> None:
        self.fitInView(self.renderer.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt-Name)
        if event.key() == Qt.Key.Key_Escape and self.isFullScreen():
            self.showNormal()
            return
        super().keyPressEvent(event)

    def show_on(self, app: QGuiApplication) -> bool:
        """Zeigt das Fenster. Rückgabe True, wenn es im Vollbild auf dem zweiten Bildschirm ist."""
        screen = choose_player_screen(app)
        if screen is None:
            available = app.primaryScreen().availableGeometry()
            self.resize(
                int(available.width() * WINDOWED_FRACTION),
                int(available.height() * WINDOWED_FRACTION),
            )
            self.show()
            return False
        self.setGeometry(screen.geometry())
        self.create()
        self.windowHandle().setScreen(screen)
        self.showFullScreen()
        return True
