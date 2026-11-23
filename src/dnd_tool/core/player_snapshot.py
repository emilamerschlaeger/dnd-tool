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

from dnd_tool.core.grid import Line, grid_lines

if TYPE_CHECKING:  # nur für die Typprüfung, kein Laufzeit-Import des Modells
    from dnd_tool.core.scene import Scene


@dataclass(frozen=True, slots=True)
class PlayerToken:
    id: str
    x: float
    y: float
    color: str
    diameter: float
    # T1 (E-048): Bilddaten als unveränderliche bytes und ihre Prüfsumme. Nie der Pfad.
    image: bytes | None = None
    image_id: str | None = None
    # F8 (Entscheidung Emil, 2026-11-23): Spielerfigur, immer ganz zeigen. Andere Tokens
    # schneidet das Spielerfenster auf den aktuell gesehenen Bereich zu.
    player: bool = False


@dataclass(frozen=True, slots=True)
class PlayerFog:
    """Fog der Spieler. ``mask`` sind Bytes (1 = aufgedeckt), Zeile für Zeile,
    ``mask_width`` × ``mask_height`` (E-039: unveränderlich, kein numpy-Objekt)."""

    version: int
    all_covered: bool
    all_revealed: bool = False
    mask_width: int = 0
    mask_height: int = 0
    mask: bytes = b""
    mask_scale: int = 4  # Kartenpixel pro Maskenpunkt
    # Stufen (25a, E-065 M4): 0 unbekannt, 1 erkundet, 2 sichtbar, wie ``mask`` Zeile
    # für Zeile. Regel: mask ist 1 genau dann, wenn levels größer 0 ist.
    levels: bytes = b""


@dataclass(frozen=True, slots=True)
class PlayerGrid:
    """Grid-Overlay für die Spieler. Nur im Snapshot, wenn es eingeschaltet ist (K4)."""

    origin_x: float
    origin_y: float
    cell_size: float

    def lines(self, width: float, height: float) -> list[Line]:
        return grid_lines(self.origin_x, self.origin_y, self.cell_size, width, height)


@dataclass(frozen=True, slots=True)
class PlayerSnapshot:
    map_width: int
    map_height: int
    tokens: tuple[PlayerToken, ...]
    fog: PlayerFog
    grid: PlayerGrid | None = None


def project(scene: Scene) -> PlayerSnapshot:
    """Erzeugt die Spielersicht aus der Szene.

    Gefiltert werden Tokens mit ``visible_to_players=False`` und Tokens, von deren Feld
    kein Punkt gesehen wird (E-081). Spielerfiguren werden nicht gefiltert (E-080).
    Solange die Szene nicht für die Spieler freigegeben ist, ist die Sicht leer und
    zugedeckt (E-042).
    """
    fog = scene.fog
    if not scene.players_released:
        # Noch nicht freigegeben (E-042): leere, vollständig zugedeckte Spielersicht
        return PlayerSnapshot(
            map_width=int(scene.map_width),
            map_height=int(scene.map_height),
            tokens=(),
            fog=PlayerFog(
                version=int(fog.version),
                all_covered=True,
                all_revealed=False,
                mask_width=fog.mask_width,
                mask_height=fog.mask_height,
                mask=bytes(fog.size),  # alles zugedeckt
                mask_scale=fog.scale,
                levels=bytes(fog.size),  # überall 0 (Whitelist-Test, 25a)
            ),
            grid=None,
        )
    mask_bytes, level_bytes, all_covered, all_revealed = scene.player_level_bytes()

    def shown(t) -> bool:
        if not t.visible_to_players:
            return False
        # Spielerfiguren ungefiltert, bei Sicht an und aus (E-064, E-080): ihre Position
        # ist kein DM-Wissen, die Spieler sollen ihre Figuren nie verlieren
        if t.gives_vision:
            return True
        # Alle anderen, sobald ein Punkt ihres Felds gesehen wird, in beiden Modi (E-081).
        # Das Spielerfenster schneidet sie auf den gesehenen Teil zu (F8).
        return scene.token_seen(t)

    tokens = tuple(
        PlayerToken(
            id=str(t.id),
            x=float(t.x),
            y=float(t.y),
            color=str(t.color),
            diameter=float(scene.token_diameter(t)),
            image=scene.image_data(t),
            image_id=t.image_sha256 if scene.image_data(t) is not None else None,
            player=bool(t.gives_vision),
        )
        for t in sorted(scene.tokens.values(), key=lambda t: t.id)
        if shown(t)
    )
    grid = None
    if scene.grid is not None and scene.player_grid_visible:
        grid = PlayerGrid(
            origin_x=float(scene.grid.origin_x),
            origin_y=float(scene.grid.origin_y),
            cell_size=float(scene.grid.cell_size),
        )
    return PlayerSnapshot(
        map_width=int(scene.map_width),
        map_height=int(scene.map_height),
        tokens=tokens,
        fog=PlayerFog(
            version=int(fog.version),
            # aus den Stufen, nicht aus der Fog-Maske (Prüfbefund M1 zu 25a)
            all_covered=all_covered,
            all_revealed=all_revealed,
            mask_width=fog.mask_width,
            mask_height=fog.mask_height,
            mask=mask_bytes,
            mask_scale=fog.scale,
            levels=level_bytes,
        ),
        grid=grid,
    )
