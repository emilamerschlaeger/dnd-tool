"""Startpunkt: verbindet Modell, DM-Fenster und Spielerfenster.

Einzige Stelle, die ``ui_dm`` und ``ui_player`` gemeinsam kennt. Das
Spielerfenster bekommt Daten nur über ``project(scene)`` (E-039).

Start: ``.venv\\Scripts\\python -m dnd_tool [Kartenpfad]``
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QGuiApplication, QPixmap
from PySide6.QtWidgets import QApplication

from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import Scene, Token
from dnd_tool.storage.maps import IMAGE_SUFFIXES, find_first_map
from dnd_tool.ui_dm.renderer import DmRenderer
from dnd_tool.ui_dm.window import DmWindow
from dnd_tool.ui_player.renderer import PlayerRenderer
from dnd_tool.ui_player.window import PlayerWindow

DM_WINDOW_FRACTION = 0.8


def demo_tokens(map_width: int, map_height: int) -> list[Token]:
    """Gerüst bis T3 (Einheit 5): rot für Spieler sichtbar, blau nur für den DM."""
    diameter = max(map_width, map_height) / 32
    y = map_height * 0.3
    return [
        Token("red", map_width * 0.2, y, "#d03030", True, diameter),
        Token("blue", map_width * 0.3, y, "#3050d0", False, diameter),
    ]


def default_assets_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "assets"


class App:
    """Hält Modell, Renderer und Fenster zusammen."""

    def __init__(self, map_path: Path, with_demo_tokens: bool = True) -> None:
        self._with_demo_tokens = with_demo_tokens
        self.scene, self.dm_renderer, self.player_renderer = self._build(map_path)
        self.map_path = map_path
        self.dm_window = DmWindow(
            self.dm_renderer,
            on_open_map=self.open_map_interactive,
            start_dir=default_assets_dir(),
            suffixes=IMAGE_SUFFIXES,
        )
        self.player_window = PlayerWindow(self.player_renderer)

    def _build(self, map_path: Path) -> tuple[Scene, DmRenderer, PlayerRenderer]:
        """Neue Szene mit Renderern. Wirft ValueError, wenn die Karte nicht lädt."""
        pixmap = QPixmap(str(map_path))
        if pixmap.isNull():
            raise ValueError(f"Karte konnte nicht geladen werden: {map_path}")
        scene = Scene(pixmap.width(), pixmap.height())  # startet zugedeckt (E-040)
        if self._with_demo_tokens:
            for token in demo_tokens(pixmap.width(), pixmap.height()):
                scene.add_token(token)
        dm_renderer = DmRenderer(scene, pixmap)
        player_renderer = PlayerRenderer(pixmap)

        # Einziger Weg zum Spielerfenster. Gebunden an genau diese Szene und diesen
        # Renderer: Eine alte Szene erreicht nach einem Kartenwechsel nichts mehr.
        def update_player() -> None:
            player_renderer.apply(project(scene))

        scene.subscribe(update_player)
        update_player()
        return scene, dm_renderer, player_renderer

    def open_map(self, map_path: Path) -> None:
        """Kartenwechsel (K1). Neue Szene, vollständig zugedeckt. Bei Fehler bleibt die alte."""
        scene, dm_renderer, player_renderer = self._build(map_path)
        self.scene, self.dm_renderer, self.player_renderer = scene, dm_renderer, player_renderer
        self.map_path = map_path
        self.player_window.set_renderer(player_renderer)
        self.dm_window.set_renderer(dm_renderer)
        self.fit_maps()

    def open_map_interactive(self, map_path: Path) -> None:
        try:
            self.open_map(map_path)
        except ValueError as error:
            self.dm_window.show_error(str(error))

    def show(self, app: QGuiApplication) -> bool:
        """Zeigt beide Fenster. Rückgabe True, wenn das Spielerfenster im Vollbild ist."""
        available = app.primaryScreen().availableGeometry()
        self.dm_window.resize(
            int(available.width() * DM_WINDOW_FRACTION),
            int(available.height() * DM_WINDOW_FRACTION),
        )
        self.dm_window.show()
        fullscreen = self.player_window.show_on(app)
        # Einpassen erst, wenn die Fenster ihre endgültige Größe haben
        QTimer.singleShot(0, self.fit_maps)
        return fullscreen

    def fit_maps(self) -> None:
        self.dm_window.fit_map()
        self.player_window.fit_map()


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    qt_app = QApplication.instance() or QApplication(sys.argv)
    map_path = Path(args[0]) if args else find_first_map(default_assets_dir())
    app = App(map_path)
    app.show(qt_app)
    return qt_app.exec()
