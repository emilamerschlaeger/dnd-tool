"""Darstellungswerte des Spielerfensters (B3), als eigener Wertetyp (E-054).

``ui_player`` importiert die Anzeige-Profile aus ``core`` nicht (E-039). Der
Startpunkt überträgt die Werte hierher. Nur Zahlen und volle RGB-Farbtexte.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PlayerDisplay:
    brightness: int = 0  # Prozent, −50 bis +50
    contrast: int = 100  # Prozent, 50 bis 200
    fog_rgb: str = "#000000"  # voll deckend: zugedeckte Pixel, Fog-Fläche, Hintergrund
    grid_rgb: str = "#000000"
    grid_width: float = 2.0  # Prozent der Feldgröße
    token_scale: int = 100  # Prozent
    explored_dim: int = 50  # Prozent Mischung mit der Fog-Farbe für "erkundet" (F3)
    # Überblendung beim Hellerwerden in ms, 0 = aus (25c). Nicht im Kachelstand: Ändern
    # rechnet keine Kachel neu und bricht keine laufende Überblendung ab (M6 zu 25c)
    fade_ms: int = 400

    @property
    def adjusts_map(self) -> bool:
        """Bei 0 % / 100 % entfällt die Umrechnung ganz (P6)."""
        return self.brightness != 0 or self.contrast != 100

    @property
    def tile_state(self) -> tuple:
        """Alles, was in die Kacheln eingerechnet wird (nicht die Token-Größe, M2).
        Die Abdunklung gehört dazu (Prüfbefund M4 zu 25a)."""
        return (
            self.brightness,
            self.contrast,
            self.fog_rgb,
            self.grid_rgb,
            self.grid_width,
            self.explored_dim,
        )
