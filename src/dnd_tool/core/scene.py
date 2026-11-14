"""Szenenmodell ohne Qt: Karte, Tokens, Fog.

Das Modell ist die einzige Wahrheit (E-034). Änderungen laufen nur über die
Methoden von ``Scene``. Danach werden alle Listener ohne Argumente benachrichtigt.
Die Spielersicht entsteht daraus nur über ``project()`` (E-039).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from dnd_tool.core.grid import Grid

Listener = Callable[[], None]


@dataclass
class Token:
    """Token in der Szene. Position in Bildpixeln der Karte (Mittelpunkt)."""

    id: str
    x: float
    y: float
    color: str
    visible_to_players: bool = True
    diameter: float = 100.0


class Fog:
    """Fog der Spielersicht.

    Einheit 1a: nur "alles zugedeckt" oder "alles aufgedeckt". Der Pinsel (F1)
    ersetzt den Inhalt später durch eine Maske, die Schnittstelle bleibt:
    ``is_covered(x, y)`` und ``version``.
    Startzustand ist immer vollständig zugedeckt (E-040).
    """

    def __init__(self) -> None:
        self._all_covered = True
        self.version = 0

    @property
    def all_covered(self) -> bool:
        return self._all_covered

    def is_covered(self, x: float, y: float) -> bool:
        return self._all_covered

    def _set(self, covered: bool) -> bool:
        if self._all_covered == covered:
            return False
        self._all_covered = covered
        self.version += 1
        return True


class Scene:
    """Karte mit Tokens und Fog. Meldet jede Änderung an die Listener."""

    def __init__(self, map_width: int, map_height: int) -> None:
        if map_width <= 0 or map_height <= 0:
            raise ValueError("Kartengröße muss positiv sein.")
        self.map_width = map_width
        self.map_height = map_height
        self.tokens: dict[str, Token] = {}
        self.fog = Fog()
        self.grid: Grid | None = None  # erst nach Kalibrierung (K3)
        self.player_grid_visible = False  # Grid-Overlay im Spielerfenster (K4)
        self._listeners: list[Listener] = []

    # --- Benachrichtigung ---

    def subscribe(self, listener: Listener) -> None:
        self._listeners.append(listener)

    def _changed(self) -> None:
        for listener in list(self._listeners):
            listener()

    # --- Tokens ---

    def add_token(self, token: Token) -> None:
        if token.id in self.tokens:
            raise ValueError(f"Token-ID existiert bereits: {token.id}")
        self.tokens[token.id] = token
        self._changed()

    def move_token(self, token_id: str, x: float, y: float) -> None:
        token = self.tokens[token_id]
        if (token.x, token.y) == (x, y):
            return
        token.x, token.y = x, y
        self._changed()

    def set_visibility(self, token_id: str, visible: bool) -> None:
        token = self.tokens[token_id]
        if token.visible_to_players == visible:
            return
        token.visible_to_players = visible
        self._changed()

    def toggle_visibility(self, token_id: str) -> None:
        token = self.tokens[token_id]
        self.set_visibility(token_id, not token.visible_to_players)

    # --- Grid ---

    def set_grid(self, grid: Grid | None) -> None:
        if self.grid == grid:
            return
        self.grid = grid
        self._changed()

    def set_player_grid_visible(self, visible: bool) -> None:
        if self.player_grid_visible == visible:
            return
        self.player_grid_visible = visible
        self._changed()

    # --- Fog ---

    def cover_all(self) -> None:
        if self.fog._set(True):
            self._changed()

    def reveal_all(self) -> None:
        if self.fog._set(False):
            self._changed()
