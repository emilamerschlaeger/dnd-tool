"""Prototyp Phase 0: eine Anwendung, zwei Fenster, zwei Szenen.

Prüft E-004 (eine Anwendung, zwei Fenster), E-005 (PySide6), E-022 (getrennte
Kameras), B1/E-028 (Vollbild auf zweitem Bildschirm) und das Szenenmodell für
den Informationsschutz: Die Spieler-Szene enthält nur Tokens mit
``visible_to_players=True``. Kein Feature-Code für Phase 1.

Start: ``.venv\\Scripts\\python -m dnd_tool.prototype``
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QGuiApplication,
    QKeyEvent,
    QPainter,
    QPen,
    QPixmap,
    QWheelEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsPixmapItem,
    QGraphicsScene,
    QGraphicsView,
)

# --- Modell (ohne Qt) -------------------------------------------------------


@dataclass
class Token:
    id: str
    x: float
    y: float
    color: str
    visible_to_players: bool = True
    radius: float = 50.0


Listener = Callable[[str, Token], None]


class SceneModel:
    """Einfaches Szenenmodell. Meldet Änderungen an registrierte Listener.

    Ereignisse: ``"moved"`` und ``"visibility"``.
    """

    def __init__(self, tokens: list[Token] | None = None) -> None:
        self.tokens: dict[str, Token] = {t.id: t for t in tokens or []}
        self._listeners: list[Listener] = []

    def subscribe(self, listener: Listener) -> None:
        self._listeners.append(listener)

    def _notify(self, event: str, token: Token) -> None:
        for listener in self._listeners:
            listener(event, token)

    def move_token(self, token_id: str, x: float, y: float) -> None:
        token = self.tokens[token_id]
        if (token.x, token.y) == (x, y):
            return
        token.x, token.y = x, y
        self._notify("moved", token)

    def toggle_visibility(self, token_id: str) -> None:
        token = self.tokens[token_id]
        token.visible_to_players = not token.visible_to_players
        self._notify("visibility", token)


IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def find_first_map(assets_dir: Path) -> Path:
    """Erste Bilddatei im Ordner, alphabetisch sortiert."""
    images = sorted(
        p for p in assets_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES
    )
    if not images:
        raise FileNotFoundError(f"Keine Kartendatei in {assets_dir} gefunden.")
    return images[0]


def default_model() -> SceneModel:
    """Zwei Test-Tokens: rot für Spieler sichtbar, blau nur für den DM."""
    return SceneModel(
        [
            Token("red", x=550.0, y=550.0, color="#d03030", visible_to_players=True),
            Token("blue", x=750.0, y=550.0, color="#3050d0", visible_to_players=False),
        ]
    )


# --- Qt-Teil ----------------------------------------------------------------

TOKEN_ID_KEY = 0  # Schlüssel für QGraphicsItem.data()


class TokenItem(QGraphicsEllipseItem):
    """Grafik eines Tokens. Im DM-Fenster verschiebbar, meldet Bewegung ans Modell."""

    def __init__(self, token: Token, on_moved: Callable[[str, float, float], None] | None):
        r = token.radius
        super().__init__(-r, -r, 2 * r, 2 * r)
        self.token_id = token.id
        self._on_moved = on_moved
        self.setData(TOKEN_ID_KEY, token.id)
        self.setBrush(QBrush(QColor(token.color)))
        self.setPen(QPen(QColor("black"), 3))
        self.setZValue(10)
        self.setPos(token.x, token.y)
        if on_moved is not None:
            self.setFlags(
                QGraphicsItem.GraphicsItemFlag.ItemIsMovable
                | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
                | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
            )

    def itemChange(self, change, value):  # noqa: N802 (Qt-Name)
        if (
            change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged
            and self._on_moved is not None
        ):
            pos = self.pos()
            self._on_moved(self.token_id, pos.x(), pos.y())
        return super().itemChange(change, value)


class SceneRenderer:
    """Baut eine QGraphicsScene aus dem Modell und hält sie synchron.

    ``player_view=True``: nur Tokens mit ``visible_to_players``, keine Interaktion.
    """

    def __init__(self, model: SceneModel, pixmap: QPixmap, player_view: bool) -> None:
        self.model = model
        self.player_view = player_view
        self.scene = QGraphicsScene()
        self.scene.addItem(QGraphicsPixmapItem(pixmap))
        self.scene.setSceneRect(pixmap.rect().toRectF())
        self.items: dict[str, TokenItem] = {}
        for token in model.tokens.values():
            if self._shows(token):
                self._add(token)
        model.subscribe(self._on_model_event)

    def _shows(self, token: Token) -> bool:
        return token.visible_to_players or not self.player_view

    def _add(self, token: Token) -> None:
        on_moved = None if self.player_view else self.model.move_token
        item = TokenItem(token, on_moved)
        self.scene.addItem(item)
        self.items[token.id] = item
        self._style(item, token)

    def _remove(self, token_id: str) -> None:
        item = self.items.pop(token_id)
        self.scene.removeItem(item)

    def _style(self, item: TokenItem, token: Token) -> None:
        # Im DM-Fenster sind versteckte Tokens halbtransparent.
        if not self.player_view:
            item.setOpacity(1.0 if token.visible_to_players else 0.5)

    def _on_model_event(self, event: str, token: Token) -> None:
        item = self.items.get(token.id)
        if event == "moved" and item is not None:
            item.setPos(token.x, token.y)  # gleiche Position: Qt tut nichts
        elif event == "visibility":
            if self._shows(token) and item is None:
                self._add(token)
            elif not self._shows(token) and item is not None:
                self._remove(token.id)
            elif item is not None:
                self._style(item, token)


class MapView(QGraphicsView):
    """View mit eigener Kamera: Zoom per Mausrad, Verschieben per Ziehen."""

    ZOOM_STEP = 1.15
    MIN_ZOOM = 0.1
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

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802
        steps = event.angleDelta().y() / 120
        if steps == 0:
            return
        factor = self.ZOOM_STEP**steps
        new_zoom = self.zoom() * factor
        if not self.MIN_ZOOM <= new_zoom <= self.MAX_ZOOM:
            return
        self.scale(factor, factor)


class DmView(MapView):
    """DM-Fenster: H schaltet die Sichtbarkeit markierter Tokens um."""

    def __init__(self, renderer: SceneRenderer) -> None:
        super().__init__(renderer.scene, "DM")
        self.renderer = renderer

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        if event.key() == Qt.Key.Key_H:
            for item in self.scene().selectedItems():
                token_id = item.data(TOKEN_ID_KEY)
                if token_id is not None:
                    self.renderer.model.toggle_visibility(token_id)
            return
        super().keyPressEvent(event)

    def closeEvent(self, event) -> None:  # noqa: N802
        QApplication.quit()
        super().closeEvent(event)


class PlayerView(MapView):
    """Spielerfenster: keine Interaktion mit Tokens. Esc beendet das Vollbild."""

    def __init__(self, renderer: SceneRenderer) -> None:
        super().__init__(renderer.scene, "Spieler")
        self.setInteractive(False)

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        if event.key() == Qt.Key.Key_Escape and self.isFullScreen():
            self.showNormal()
            return
        super().keyPressEvent(event)


def choose_player_screen(app: QGuiApplication):
    """Ersten Bildschirm, der nicht der primäre ist, oder None."""
    primary = app.primaryScreen()
    for screen in app.screens():
        if screen is not primary:
            return screen
    return None


class Prototype:
    """Hält Modell, Szenen und Fenster zusammen."""

    def __init__(self, map_path: Path, model: SceneModel | None = None) -> None:
        self.model = model or default_model()
        pixmap = QPixmap(str(map_path))
        if pixmap.isNull():
            raise ValueError(f"Karte konnte nicht geladen werden: {map_path}")
        self.dm = SceneRenderer(self.model, pixmap, player_view=False)
        self.player = SceneRenderer(self.model, pixmap, player_view=True)
        self.dm_view = DmView(self.dm)
        self.player_view = PlayerView(self.player)

    def show(self, app: QGuiApplication) -> bool:
        """Zeigt beide Fenster. Rückgabe: True, wenn das Spielerfenster im Vollbild ist."""
        self.dm_view.resize(1280, 800)
        self.dm_view.show()
        screen = choose_player_screen(app)
        if screen is None:
            self.player_view.resize(1280, 800)
            self.player_view.show()
            return False
        self.player_view.setGeometry(screen.geometry())
        self.player_view.create()
        self.player_view.windowHandle().setScreen(screen)
        self.player_view.showFullScreen()
        return True


def default_assets_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "assets"


def main() -> int:
    app = QApplication(sys.argv)
    proto = Prototype(find_first_map(default_assets_dir()))
    proto.show(app)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
