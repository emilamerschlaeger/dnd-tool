"""Tests zu Plan 53a: gesammelte Fehlerwege, Korrekturen.

47 N5: ``VisionCache._update_walls`` merkt Wandform und Türzustand erst nach allen
Rechnungen. Ein Abbruch lässt keinen halben Stand, der nächste Aufruf rechnet neu.
45 M1: Riesige ganze Zahl in der Token-Bibliothek sperrt sie, statt jeden Start abzubrechen.
45 N2: Fog-Maße als Kommazahl laden zugedeckt (E-045), statt die Szene abzubrechen."""

import json

import numpy as np
import pytest

import dnd_tool.storage.scene_file as sf
import dnd_tool.vision.party as P
from dnd_tool.core.scene import Scene
from dnd_tool.core.walls import DOOR, WALL, Wall
from dnd_tool.storage.library import token_library_file
from dnd_tool.vision.party import BRIGHT_NO_GRID, Figure, VisionCache

W, H = 400, 300
FIGURE = Figure("f", 100.0, 150.0, 40.0, True, None, None)
# Raum links, rechts dahinter eine Tür in der Trennwand
SPLIT = [
    Wall("w1", 200.0, 0.0, 200.0, 120.0, WALL),
    Wall("d", 200.0, 120.0, 200.0, 180.0, DOOR, False),
    Wall("w2", 200.0, 180.0, 200.0, 300.0, WALL),
]


def with_door(opened):
    return [
        Wall(w.id, w.x1, w.y1, w.x2, w.y2, w.kind, opened if w.kind == DOOR else False)
        for w in SPLIT
    ]


def fresh(walls):
    return VisionCache(W, H).compute(walls, [FIGURE], BRIGHT_NO_GRID).mask.copy()


class FailOnce:
    """Ersetzt eine Funktion: der ``fail_at``-te Aufruf wirft MemoryError."""

    def __init__(self, real, fail_at=1):
        self.real, self.fail_at, self.calls = real, fail_at, 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        if self.calls == self.fail_at:
            raise MemoryError("Probe")
        return self.real(*args, **kwargs)


@pytest.mark.parametrize(
    ("target", "fail_at"),
    [("prepare", 1), ("near_wall_mask", 1), ("near_wall_mask", 2)],
)
def test_n5_failed_wall_change_leaves_no_half_state(monkeypatch, target, fail_at):
    """Erst ohne Wände, dann mit geschlossener Trennwand. Scheitert die Rechnung, rechnet
    der nächste Aufruf neu: Die Sicht endet an der Wand wie bei einem frischen Cache."""
    cache = VisionCache(W, H)
    open_mask = cache.compute([], [FIGURE], BRIGHT_NO_GRID).mask.copy()
    walls = with_door(False)
    expected = fresh(walls)
    assert not np.array_equal(open_mask, expected)  # die Wand wirkt wirklich
    failing = FailOnce(getattr(P, target), fail_at)
    monkeypatch.setattr(P, target, failing)
    with pytest.raises(MemoryError):
        cache.compute(walls, [FIGURE], BRIGHT_NO_GRID)
    assert failing.calls == fail_at
    again = cache.compute(walls, [FIGURE], BRIGHT_NO_GRID).mask
    assert np.array_equal(again, expected)


def test_n5_failed_door_change_leaves_no_half_state(monkeypatch):
    """Tür offen, dann zu. Scheitert die Türmaske, gilt beim nächsten Aufruf die Tür zu."""
    cache = VisionCache(W, H)
    opened = cache.compute(with_door(True), [FIGURE], BRIGHT_NO_GRID).mask.copy()
    closed = with_door(False)
    expected = fresh(closed)
    assert not np.array_equal(opened, expected)
    monkeypatch.setattr(P, "near_wall_mask", FailOnce(P.near_wall_mask))
    with pytest.raises(MemoryError):
        cache.compute(closed, [FIGURE], BRIGHT_NO_GRID)
    assert np.array_equal(cache.compute(closed, [FIGURE], BRIGHT_NO_GRID).mask, expected)


def test_n5_unchanged_walls_compute_once(monkeypatch):
    """Ohne Fehler bleibt der Zwischenspeicher wirksam: gleiche Wände rechnen nicht neu."""
    cache = VisionCache(W, H)
    walls = with_door(False)
    cache.compute(walls, [FIGURE], BRIGHT_NO_GRID)
    counting = FailOnce(P.prepare, fail_at=0)
    monkeypatch.setattr(P, "prepare", counting)
    cache.compute(walls, [FIGURE], BRIGHT_NO_GRID)
    cache.compute(with_door(True), [FIGURE], BRIGHT_NO_GRID)
    assert counting.calls == 0


# --- 45 M1 ---


@pytest.mark.parametrize("size", ["1" + "0" * 400, "-" + "9" * 400])
def test_m1_huge_int_size_locks_library(tmp_path, size):
    good = {"name": "Goblin", "size_cells": 1, "color": "#d03030", "visible_to_players": True}
    raw = json.dumps({"format": 1, "templates": [good]})
    raw = raw.replace('"size_cells": 1', f'"size_cells": {size}')
    target = token_library_file(tmp_path).path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(raw, encoding="utf-8")
    # Gegenprobe der Probe: mit Größe 1 lädt dieselbe Datei ohne Sperre
    ok = tmp_path / "ok"
    ok_target = token_library_file(ok).path
    ok_target.parent.mkdir(parents=True)
    ok_target.write_text(json.dumps({"format": 1, "templates": [good]}), encoding="utf-8")
    assert token_library_file(ok).error is None
    library = token_library_file(tmp_path)  # kein OverflowError
    assert library.error
    assert target.read_text(encoding="utf-8") == raw  # Datei unangetastet


# --- 45 N2 ---


@pytest.mark.parametrize("field", ["width", "height"])
@pytest.mark.parametrize("value", ["float", "bool", "str"])
def test_n2_fog_size_not_int_loads_covered(tmp_path, field, value):
    """Ganze Ladung: Szene lädt mit Warnung, alles zugedeckt (E-045), kein Abbruch."""
    map_file = tmp_path / "assets" / "karte.jpg"
    map_file.parent.mkdir()
    map_file.write_bytes(b"x" * 100)
    scene = Scene(100, 4)  # Maske 25 x 1: True passt dann zur Höhe 1
    scene.reveal_all()
    file = tmp_path / "scene.json"
    sf.save_scene(scene, map_file, file, tmp_path)
    data = json.loads(file.read_text(encoding="utf-8"))
    original = data["fog"][field]
    data["fog"][field] = {"float": float(original), "bool": True, "str": str(original)}[value]
    file.write_text(json.dumps(data), encoding="utf-8")
    loaded = sf.load_scene(file, tmp_path)
    assert loaded.warnings
    assert loaded.scene.fog.all_covered
