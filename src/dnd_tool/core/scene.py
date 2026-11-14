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

# D&D-Größen in Feldern (T2): Winzig, Mittel, Groß, Riesig, Gigantisch
TOKEN_SIZES: dict[float, str] = {
    0.5: "Winzig",
    1.0: "Mittel",
    2.0: "Groß",
    3.0: "Riesig",
    4.0: "Gigantisch",
}

# Feste Palette bis T1 (eigene Bilder)
TOKEN_COLORS: dict[str, str] = {
    "Rot": "#d03030",
    "Blau": "#3050d0",
    "Grün": "#30a040",
    "Gelb": "#e0c020",
    "Orange": "#e07020",
    "Lila": "#8040c0",
    "Weiß": "#f0f0f0",
    "Schwarz": "#202020",
}


@dataclass
class Token:
    """Token in der Szene. Position in Bildpixeln der Karte (Mittelpunkt).

    Die Größe zählt in Feldern (``size_cells``). ``diameter`` in Pixeln gilt nur,
    solange die Szene kein Grid hat.
    """

    id: str
    x: float
    y: float
    color: str
    visible_to_players: bool = True
    diameter: float = 100.0
    size_cells: float = 1.0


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
        self._next_token_number = 1
        # Spielerfenster bleibt schwarz, bis ausdrücklich freigegeben (E-042, Prüfung H1).
        # Standard ist bewusst False: Wer vergisst freizugeben, zeigt zu wenig, nie zu viel.
        self.players_released = False
        # Änderungszähler für "ungespeicherte Änderungen" (Prüfung H2) und Autosave (6b)
        self.revision = 0
        self.saved_revision = 0

    # --- Benachrichtigung ---

    def subscribe(self, listener: Listener) -> None:
        self._listeners.append(listener)

    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()

    def _changed(self) -> None:
        """Inhalt geändert: Zähler erhöhen und benachrichtigen."""
        self.revision += 1
        self._notify()

    # --- Freigabe und Speicherstand ---

    def release_to_players(self) -> None:
        """Spielerfenster zeigt ab jetzt die Spielersicht ("Szene zeigen", E-042).

        Keine inhaltliche Änderung, deshalb kein neuer Speicherstand.
        """
        if self.players_released:
            return
        self.players_released = True
        self._notify()

    @property
    def has_unsaved_changes(self) -> bool:
        return self.revision != self.saved_revision

    def mark_saved(self) -> None:
        self.saved_revision = self.revision

    def mark_unsaved(self) -> None:
        """Z. B. nach dem Wiederherstellen einer automatischen Sicherung (6b)."""
        self.saved_revision = self.revision - 1

    @property
    def next_token_number(self) -> int:
        return self._next_token_number

    def set_next_token_number(self, number: int) -> None:
        """Für das Laden (K7): IDs neuer Tokens setzen nach dem gespeicherten Stand fort."""
        if number < 1:
            raise ValueError("Token-Zähler muss mindestens 1 sein.")
        self._next_token_number = number

    # --- Tokens ---

    def add_token(self, token: Token) -> None:
        if token.id in self.tokens:
            raise ValueError(f"Token-ID existiert bereits: {token.id}")
        self.tokens[token.id] = token
        self._changed()

    def create_token(self, x: float, y: float, color: str, size_cells: float = 1.0) -> Token:
        """Neues Token (T3). Immer zuerst nur für den DM sichtbar (Entscheidung Emil)."""
        if size_cells not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {size_cells}")
        x, y = self.snapped(x, y, size_cells)
        while f"t{self._next_token_number}" in self.tokens:
            self._next_token_number += 1
        token = Token(
            id=f"t{self._next_token_number}",
            x=x,
            y=y,
            color=color,
            visible_to_players=False,
            size_cells=size_cells,
        )
        self._next_token_number += 1
        self.add_token(token)
        return token

    def remove_token(self, token_id: str) -> None:
        if self.tokens.pop(token_id, None) is not None:
            self._changed()

    def set_token_size(self, token_id: str, size_cells: float) -> None:
        if size_cells not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {size_cells}")
        token = self.tokens[token_id]
        if token.size_cells == size_cells:
            return
        token.size_cells = size_cells
        # Gerade und ungerade Größen rasten an verschiedenen Punkten ein
        token.x, token.y = self.snapped(token.x, token.y, size_cells)
        self._changed()

    def set_token_color(self, token_id: str, color: str) -> None:
        token = self.tokens[token_id]
        if token.color == color:
            return
        token.color = color
        self._changed()

    def token_diameter(self, token: Token) -> float:
        """Durchmesser in Kartenpixeln: Felder mal Zellgröße, ohne Grid der Pixelwert."""
        if self.grid is None:
            return token.diameter
        return token.size_cells * self.grid.cell_size

    def snapped(self, x: float, y: float, size_cells: float) -> tuple[float, float]:
        """Position nach dem Einrasten (T5). Ohne Grid unverändert."""
        if self.grid is None:
            return (x, y)
        return self.grid.snap(x, y, size_cells)

    def place_token(self, token_id: str, x: float, y: float) -> None:
        """Token absetzen: einrasten und bewegen (Ende eines Ziehvorgangs)."""
        token = self.tokens[token_id]
        self.move_token(token_id, *self.snapped(x, y, token.size_cells))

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
