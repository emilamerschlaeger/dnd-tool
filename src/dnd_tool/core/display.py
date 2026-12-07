"""Anzeige-Einstellungen des Spielerfensters (B3, E-053 bis E-056). Ohne Qt.

Importiert nichts aus ``dnd_tool``: Die Werte enthalten keine Szeneninhalte. Das
Spielerfenster bekommt sie als eigenen Wertetyp über den Startpunkt (E-054), nie
diesen Typ selbst.

Farben sind feste Schlüssel mit festen RGB-Werten, immer voll deckend (P4).
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, fields, replace
from typing import Any

# Fog-Farbe der Spieler: zugedeckte Pixel, Fog-Fläche und Fensterhintergrund (E-054)
FOG_COLORS: dict[str, str] = {
    "schwarz": "#000000",
    "dunkelgrau": "#1e1e1e",
    "dunkelblau": "#0a1028",
}
GRID_COLORS: dict[str, str] = {
    "schwarz": "#000000",
    "grau": "#808080",
    "weiß": "#ffffff",
}

BRIGHTNESS_RANGE = (-50, 50)  # Prozent
CONTRAST_RANGE = (50, 200)  # Prozent
GRID_WIDTH_RANGE = (1.0, 10.0)  # Prozent der Feldgröße (M3)
TOKEN_SCALE_RANGE = (50, 200)  # Prozent
DEFAULT_CELLS_RANGE = (5, 60)  # Felder waagerecht, None = ganze Karte
EXPLORED_DIM_RANGE = (20, 80)  # Prozent Mischung mit der Fog-Farbe für "erkundet" (F3)
# Überblendung der Karte beim Hellerwerden (F3, 25c, E-083): 0 = aus, sonst 100 bis 1000 ms
FADE_MS_RANGE = (100, 1000)
FADE_MS_STEP = 50
# Später hinzugekommene Felder: fehlen sie in einer alten Datei, gilt still der Standard (N1)
OPTIONAL_FIELDS = frozenset({"explored_dim", "fade_ms"})

PROFILE_NAMES = ("Monitor", "Beamer")  # feste Profile (E-053)


def _finite(value: float) -> bool:
    """Endlich und als float darstellbar: Eine sehr große ganze Zahl wirft sonst
    OverflowError beim Start (B-05 der Analyse)."""
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _clamp(value: float, bounds: tuple[float, float]) -> float:
    return min(max(value, bounds[0]), bounds[1])


def clamp_fade_ms(value: float) -> int:
    """Auf 50er-Schritte runden. Unter 50 heißt aus (0), sonst 100 bis 1000 ms (M6 zu 25c)."""
    stepped = int(round(value / FADE_MS_STEP)) * FADE_MS_STEP
    if stepped <= 0:
        return 0
    return int(_clamp(stepped, FADE_MS_RANGE))


@dataclass(frozen=True, slots=True)
class DisplaySettings:
    """Ein Profil. Standardwerte wie das Spielerfenster vor B3 (E-055)."""

    brightness: int = 0
    contrast: int = 100
    fog_color: str = "schwarz"
    grid_color: str = "schwarz"
    grid_width: float = 2.0
    token_scale: int = 100
    default_cells: int | None = None
    explored_dim: int = 50  # Abdunklung "erkundet" (F3, 25a)
    fade_ms: int = 400  # Überblendung beim Hellerwerden, 0 = aus (F3, 25c, E-083)

    def clamped(self) -> DisplaySettings:
        """Werte auf die Grenzen, unbekannte Farben auf den Standard (M7)."""
        cells = self.default_cells
        if cells is not None:
            cells = int(_clamp(int(cells), DEFAULT_CELLS_RANGE))
        return DisplaySettings(
            brightness=int(_clamp(int(self.brightness), BRIGHTNESS_RANGE)),
            contrast=int(_clamp(int(self.contrast), CONTRAST_RANGE)),
            fog_color=self.fog_color if self.fog_color in FOG_COLORS else "schwarz",
            grid_color=self.grid_color if self.grid_color in GRID_COLORS else "schwarz",
            grid_width=float(_clamp(float(self.grid_width), GRID_WIDTH_RANGE)),
            token_scale=int(_clamp(int(self.token_scale), TOKEN_SCALE_RANGE)),
            default_cells=cells,
            explored_dim=int(_clamp(int(self.explored_dim), EXPLORED_DIM_RANGE)),
            fade_ms=clamp_fade_ms(self.fade_ms),
        )

    @property
    def fog_rgb(self) -> str:
        return FOG_COLORS[self.clamped().fog_color]

    @property
    def grid_rgb(self) -> str:
        return GRID_COLORS[self.clamped().grid_color]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(data: Any) -> tuple[DisplaySettings, list[str]]:
        """Liest ein Profil fehlertolerant. Rückgabe: Werte und Liste der Probleme.
        Fehlende Felder bekommen den Standard, falsche Typen ebenso."""
        problems: list[str] = []
        if not isinstance(data, dict):
            return DisplaySettings(), ["Profil ist kein Objekt"]
        values: dict[str, Any] = {}
        defaults = DisplaySettings()
        for f in fields(DisplaySettings):
            if f.name not in data:
                if f.name not in OPTIONAL_FIELDS:
                    problems.append(f"{f.name} fehlt")
                continue
            value = data[f.name]
            expected = getattr(defaults, f.name)
            if f.name == "default_cells":
                ok = value is None or (isinstance(value, int) and not isinstance(value, bool))
            elif isinstance(expected, str):
                ok = isinstance(value, str)
            else:
                # NaN und Unendlich gelten als ungültig (Prüfbefund N4 nach 25c)
                ok = (
                    isinstance(value, (int, float))
                    and not isinstance(value, bool)
                    and _finite(value)
                )
            if not ok:
                problems.append(f"{f.name} ungültig")
                continue
            values[f.name] = value
        settings = replace(defaults, **values)
        clamped = settings.clamped()
        if clamped != settings:
            problems.append("Werte außerhalb der Grenzen angepasst")
        return clamped, problems


@dataclass(frozen=True, slots=True)
class DisplayProfiles:
    """Beide Profile und das aktive Profil."""

    active: str = PROFILE_NAMES[0]
    profiles: tuple[tuple[str, DisplaySettings], ...] = tuple(
        (name, DisplaySettings()) for name in PROFILE_NAMES
    )

    def get(self, name: str) -> DisplaySettings:
        return dict(self.profiles)[name]

    @property
    def current(self) -> DisplaySettings:
        return self.get(self.active)

    def with_profile(self, name: str, settings: DisplaySettings) -> DisplayProfiles:
        items = dict(self.profiles)
        items[name] = settings.clamped()
        return replace(self, profiles=tuple((n, items[n]) for n in PROFILE_NAMES))

    def with_active(self, name: str) -> DisplayProfiles:
        if name not in PROFILE_NAMES:
            name = PROFILE_NAMES[0]
        return replace(self, active=name)
