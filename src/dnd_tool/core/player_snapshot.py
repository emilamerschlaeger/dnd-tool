"""Spielersicht als Momentaufnahme (E-039).

Einziger Weg, auf dem Daten aus dem Modell zum Spielerfenster gelangen.
``ui_player`` importiert aus ``core`` nur dieses Modul.

Whitelist: Ein ``PlayerSnapshot`` enthält nur die hier ausdrücklich
aufgeführten Felder, als unveränderliche Kopien ohne Referenz auf das Modell.
Neue Modellfelder erscheinen damit nie von selbst bei den Spielern.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # nur für die Typprüfung, kein Laufzeit-Import des Modells
    from dnd_tool.core.scene import Scene


@dataclass(frozen=True, slots=True)
class PlayerToken:
    id: str
    x: float
    y: float
    color: str
    diameter: float


@dataclass(frozen=True, slots=True)
class PlayerFog:
    version: int
    all_covered: bool


@dataclass(frozen=True, slots=True)
class PlayerSnapshot:
    map_width: int
    map_height: int
    tokens: tuple[PlayerToken, ...]
    fog: PlayerFog


def project(scene: Scene) -> PlayerSnapshot:
    """Erzeugt die Spielersicht aus der Szene.

    Gefiltert werden Tokens mit ``visible_to_players=False`` und Tokens, deren
    Mittelpunkt unter Fog liegt (E-040).
    """
    fog = scene.fog
    tokens = tuple(
        PlayerToken(
            id=str(t.id),
            x=float(t.x),
            y=float(t.y),
            color=str(t.color),
            diameter=float(t.diameter),
        )
        for t in sorted(scene.tokens.values(), key=lambda t: t.id)
        if t.visible_to_players and not fog.is_covered(t.x, t.y)
    )
    return PlayerSnapshot(
        map_width=int(scene.map_width),
        map_height=int(scene.map_height),
        tokens=tokens,
        fog=PlayerFog(version=int(fog.version), all_covered=bool(fog.all_covered)),
    )
