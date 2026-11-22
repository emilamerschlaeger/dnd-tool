"""Feste Feldliste der Spielersicht (Einheit 12a, Prüfbefund H1 zu T6).

Alles, was das Spielerfenster bekommt, steht in diesen Listen. Ein neues Feld in einem
Snapshot-Typ oder ein neuer Snapshot-Typ lässt diesen Test fehlschlagen. Erst nach der
Prüfung, ob das Feld DM-Wissen enthalten kann (Notizen, Pfade, versteckte Tokens),
darf es hier eingetragen werden (E-039, Regel "neue Ebenen sind DM-only").
"""

import dataclasses

import dnd_tool.core.player_snapshot as ps

ALLOWED_FIELDS = {
    # F8 (Entscheidung Emil, 2026-11-23): "player" kennzeichnet Spielerfiguren. Geprüft: nur
    # ja/nein an Tokens, die die Spieler ohnehin sehen, ihre eigenen Figuren sind kein DM-Wissen
    "PlayerToken": {"id", "x", "y", "color", "diameter", "image", "image_id", "player"},
    "PlayerFog": {
        "version",
        "all_covered",
        "all_revealed",
        "mask_width",
        "mask_height",
        "mask",
        "mask_scale",
        # 25a (E-065 M4, E-076): Stufen 0 unbekannt, 1 erkundet, 2 sichtbar. Geprüft: nur
        # Zahlen je Maskenpunkt, nicht freigegeben überall 0 (test_player_sight.py)
        "levels",
    },
    "PlayerGrid": {"origin_x", "origin_y", "cell_size"},
    "PlayerSnapshot": {"map_width", "map_height", "tokens", "fog", "grid"},
}


def snapshot_types() -> dict[str, type]:
    return {
        name: obj
        for name, obj in vars(ps).items()
        if isinstance(obj, type) and dataclasses.is_dataclass(obj) and obj.__module__ == ps.__name__
    }


def test_no_unknown_snapshot_types():
    assert set(snapshot_types()) == set(ALLOWED_FIELDS)


def test_snapshot_fields_are_exactly_the_allowed_ones():
    for name, cls in snapshot_types().items():
        fields = {f.name for f in dataclasses.fields(cls)}
        assert fields == ALLOWED_FIELDS[name], f"{name}: {sorted(fields ^ ALLOWED_FIELDS[name])}"


def test_snapshot_types_are_frozen():
    for name, cls in snapshot_types().items():
        assert cls.__dataclass_params__.frozen, f"{name} ist nicht unveränderlich"
