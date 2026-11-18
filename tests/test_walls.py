"""Tests für Wände und Türen (Einheit 20, W1a): Modell, Bereinigung, Format 3."""

import json
import math
import time
from pathlib import Path

import pytest

import dnd_tool.storage.scene_file as sf
from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import Scene
from dnd_tool.core.walls import DOOR, WALL, Wall, check_wall, normalize_walls
from dnd_tool.storage.scene_file import load_scene, save_scene

SECRET = "GEHEIM"
DATA = Path(__file__).parent / "data"


def ids():
    counter = iter(range(100, 10_000))
    return lambda: f"n{next(counter)}"


def w(wall_id, x1, y1, x2, y2, kind=WALL, is_open=False):
    return Wall(wall_id, x1, y1, x2, y2, kind, is_open)


def coords(walls):
    return {(x.id, x.x1, x.y1, x.x2, x.y2, x.kind, x.open) for x in walls}


# --- Bereinigung (H4, E-065) ---


def test_untouched_walls_stay_identical():
    walls = [
        w("a", 0, 0, 300, 0),
        w("b", 300, 0, 300, 200),  # Ecke
        w("c", 150, 0, 150, -100),  # T-Stoß auf a
        w("d", 300, 0, 500, 0),  # gerade Fortsetzung, berührt nur
        w("e", 0, 0, 100, 100),  # schräg
    ]
    cleaned, problems = normalize_walls(walls, ids())
    assert cleaned == walls  # gleiche Objekte, gleiche Reihenfolge
    assert problems == []


def test_zero_length_removed():
    cleaned, problems = normalize_walls([w("a", 5, 5, 5, 5), w("b", 0, 0, 10, 0)], ids())
    assert [x.id for x in cleaned] == ["b"]
    assert "a" in problems[0] and "Länge null" in problems[0]


@pytest.mark.parametrize(
    "second",
    [
        (200, 0, 500, 0),  # teilweise
        (500, 0, 200, 0),  # andersherum gezeichnet
        (100, 0, 200, 0),  # ganz enthalten
        (0, 0, 300, 0),  # identisch
    ],
)
def test_overlapping_walls_are_merged(second):
    cleaned, problems = normalize_walls([w("a", 0, 0, 300, 0), w("b", *second)], ids())
    assert len(cleaned) == 1
    merged = cleaned[0]
    assert merged.id == "a"
    assert {(merged.x1, merged.y1), (merged.x2, merged.y2)} == {
        (0, 0),
        (max(300, second[0], second[2]), 0),
    }
    assert "zusammengeführt" in problems[0]


def test_overlap_on_diagonal_and_vertical():
    walls = [w("a", 0, 0, 200, 200), w("b", 100, 100, 300, 300), w("c", 50, 0, 50, 100)]
    walls.append(w("d", 50, 80, 50, 300))
    cleaned, _ = normalize_walls(walls, ids())
    assert coords(cleaned) == {
        ("a", 0, 0, 300, 300, WALL, False),
        ("c", 50, 0, 50, 300, WALL, False),
    }


def test_parallel_walls_close_together_are_not_merged():
    walls = [w("a", 0, 0, 300, 0), w("b", 0, 0.01, 300, 0.01)]
    cleaned, problems = normalize_walls(walls, ids())
    assert cleaned == walls and problems == []


def test_wall_over_door_is_split_and_door_stays():
    """Fall aus der W2-Akzeptanz: Raum 2 grenzt an, seine Westwand deckt die Tür von Raum 1."""
    door = w("t", 300, 100, 300, 200, DOOR, is_open=True)
    room1_east = [w("a", 300, 0, 300, 100), door, w("b", 300, 200, 300, 400)]
    room2_west = w("c", 300, 0, 300, 400)
    cleaned, problems = normalize_walls([*room1_east, room2_west], ids())
    door_out = [x for x in cleaned if x.is_door]
    assert door_out == [door]
    spans = sorted((min(x.y1, x.y2), max(x.y1, x.y2)) for x in cleaned if not x.is_door)
    assert spans == [(0, 100), (200, 400)]  # keine Wand mehr über der Tür
    assert any("Tür t" in p for p in problems)


def test_door_on_door_rejected():
    first = w("t1", 0, 0, 100, 0, DOOR)
    cleaned, problems = normalize_walls([first, w("t2", 50, 0, 150, 0, DOOR)], ids())
    assert cleaned == [first]
    assert "t2" in problems[0] and "t1" in problems[0]


def test_wall_inside_door_disappears():
    door = w("t", 0, 0, 100, 0, DOOR)
    cleaned, problems = normalize_walls([door, w("a", 20, 0, 80, 0)], ids())
    assert cleaned == [door]
    assert "entfernt" in problems[0]


def test_new_pieces_get_new_ids():
    cleaned, _ = normalize_walls([w("a", 0, 0, 300, 0), w("t", 100, 0, 200, 0, DOOR)], ids())
    walls = [x for x in cleaned if not x.is_door]
    assert sorted(x.id for x in walls) == ["a", "n100"]


def test_endpoints_are_kept_exactly():
    """Keine Rundung über die Projektion: geteilte Endpunkte bleiben exakt (Lichtlecks)."""
    x0, y0 = 12.3, 45.6
    a = w("a", x0, y0, x0 + 300.7, y0 + 100.1)
    t = w("t", x0 + 100.0, y0 + 100.1 * 100.0 / 300.7, x0 + 200.0, y0 + 100.1 * 200.0 / 300.7, DOOR)
    cleaned, _ = normalize_walls([a, t], ids())
    points = {(x.x1, x.y1) for x in cleaned} | {(x.x2, x.y2) for x in cleaned}
    assert {(t.x1, t.y1), (t.x2, t.y2), (a.x1, a.y1), (a.x2, a.y2)} <= points


@pytest.mark.parametrize(
    "bad",
    [
        Wall("a", math.nan, 0, 1, 1),
        Wall("a", 0, math.inf, 1, 1),
        Wall("a", 0, 0, 1, 1, "fenster"),
        Wall("", 0, 0, 1, 1),
        Wall("a", 0, 0, 1, 1, WALL, True),
    ],
)
def test_structure_errors_raise(bad):
    with pytest.raises(ValueError):
        check_wall(bad)
    with pytest.raises(ValueError):
        normalize_walls([bad], ids())


def test_normalize_1500_walls_fast():
    walls = [
        w(f"w{i}", (i % 40) * 100, (i // 40) * 100, (i % 40) * 100 + 100, (i // 40) * 100)
        for i in range(1500)
    ]
    start = time.perf_counter()
    cleaned, problems = normalize_walls(walls, ids())
    assert time.perf_counter() - start < 0.5
    assert len(cleaned) == 1500 and problems == []


# --- Szene ---


def test_scene_set_walls_counts_version_and_keeps_format3():
    scene = Scene(1000, 1000)
    calls = []
    scene.subscribe(lambda: calls.append(1))
    problems = scene.set_walls([w("a", 0, 0, 100, 0), w("b", 50, 0, 200, 0)])
    assert len(problems) == 1 and list(scene.walls) == ["a"]
    assert scene.walls_version == 1 and calls == [1]
    assert scene.keeps_format3 and scene.has_unsaved_changes
    scene.set_walls([w("a", 0, 0, 200, 0)])  # gleiches Ergebnis: keine Änderung
    assert scene.walls_version == 1
    scene.set_walls([])
    assert scene.walls == {} and scene.keeps_format3  # nie zurück


def test_scene_rejects_duplicate_ids_unchanged():
    scene = Scene(1000, 1000)
    scene.set_walls([w("a", 0, 0, 100, 0)])
    before = dict(scene.walls)
    with pytest.raises(ValueError):
        scene.set_walls([w("x", 0, 0, 1, 0), w("x", 0, 5, 1, 5)])
    with pytest.raises(ValueError):
        scene.set_walls([w("y", math.nan, 0, 1, 0)])
    assert scene.walls == before and scene.walls_version == 1


def test_split_ids_do_not_collide():
    scene = Scene(1000, 1000)
    scene.set_next_wall_number(1)
    scene.set_walls([w("w1", 0, 0, 300, 0), w("w2", 100, 0, 200, 0, DOOR)])
    assert len(scene.walls) == 3 and "w3" in scene.walls
    assert scene.next_wall_number == 4


def test_walls_never_reach_snapshot():
    """Kennwort-Test: Wände und Türen sind DM-Daten (Whitelist, E-039)."""
    scene = Scene(1000, 1000)
    scene.reveal_all()
    scene.release_to_players()
    scene.set_walls([w(SECRET, 0, 0, 100, 0), w(f"{SECRET}-t", 200, 0, 300, 0, DOOR, True)])
    snap = project(scene)
    assert SECRET not in repr(snap)
    assert "wall" not in repr(snap).lower()


# --- Speichern und Laden (Format 3) ---


@pytest.fixture
def base(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "karte.png").write_bytes(b"x" * 10)
    return tmp_path


def save_load(scene, base):
    file = base / "szenen" / "probe" / "scene.json"
    save_scene(scene, base / "assets" / "karte.png", file, base)
    return file, load_scene(file, base)


def test_format3_roundtrip(base):
    scene = Scene(1000, 800)
    walls = [
        w("w1", 0, 0, 300, 0),
        w("w2", 300, 0, 300, 300),
        w("w5", 0.5, 7.25, 0.5, 90, DOOR, True),
    ]
    scene.set_walls(walls)
    scene.set_next_wall_number(9)
    file, loaded = save_load(scene, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["format"] == 3
    assert loaded.scene.walls == scene.walls
    assert list(loaded.scene.walls) == list(scene.walls)  # Reihenfolge bleibt
    assert loaded.scene.next_wall_number == 9
    assert loaded.scene.keeps_format3 and loaded.warnings == []
    assert not loaded.scene.has_unsaved_changes
    assert "open" not in data["walls"][0] and data["walls"][2]["open"] is True


def test_without_walls_stays_format2_without_new_fields(base):
    file, loaded = save_load(Scene(1000, 800), base)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["format"] == 2
    assert "walls" not in data and "next_wall_number" not in data
    assert not loaded.scene.keeps_format3


def test_format3_stays_after_all_walls_deleted(base):
    scene = Scene(1000, 800)
    scene.set_walls([w("w1", 0, 0, 300, 0)])
    file, loaded = save_load(scene, base)
    loaded.scene.set_walls([])
    save_scene(loaded.scene, base / "assets" / "karte.png", file, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["format"] == 3 and data["walls"] == []
    assert load_scene(file, base).scene.keeps_format3


def test_format2_example_still_loads_without_walls(base):
    loaded = load_scene(DATA / "scene_format2.json", base)
    assert loaded.scene.walls == {} and not loaded.scene.keeps_format3


def write_format3(base, walls, **extra):
    scene = Scene(1000, 800)
    scene.set_walls([w("w1", 0, 0, 300, 0)])
    file, _ = save_load(scene, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    data["walls"] = walls
    data.update(extra)
    file.write_text(json.dumps(data), encoding="utf-8")
    return file


@pytest.mark.parametrize(
    ("walls", "number"),
    [
        ([{"id": "w1", "x1": 0, "y1": 0, "x2": 1, "kind": "wall"}], 1),  # Feld fehlt
        ([{"id": "w1", "x1": 0, "y1": 0, "x2": 1, "y2": 1, "kind": "wall"}, "kaputt"], 2),
        ([{"id": "w1", "x1": "0", "y1": 0, "x2": 1, "y2": 1, "kind": "wall"}], 1),
        ([{"id": "w1", "x1": True, "y1": 0, "x2": 1, "y2": 1, "kind": "wall"}], 1),
        ([{"id": "w1", "x1": float("nan"), "y1": 0, "x2": 1, "y2": 1, "kind": "wall"}], 1),
        ([{"id": "w1", "x1": 0, "y1": 0, "x2": 1, "y2": 1, "kind": "fenster"}], 1),
        ([{"id": "w1", "x1": 0, "y1": 0, "x2": 1, "y2": 1, "kind": "door"}], 1),  # open fehlt
        ([{"id": "w1", "x1": 0, "y1": 0, "x2": 1, "y2": 1, "kind": "wall", "open": False}], 1),
    ],
)
def test_structure_error_aborts_with_wall_number_and_file_unchanged(base, walls, number):
    file = write_format3(base, walls)
    before = file.read_bytes()
    with pytest.raises(ValueError) as error:
        load_scene(file, base)
    message = str(error.value)
    assert f"Wand Nr. {number}" in message and "OneDrive" in message
    assert file.read_bytes() == before


def test_duplicate_wall_ids_abort(base):
    item = {"id": "w1", "x1": 0, "y1": 0, "x2": 1, "y2": 1, "kind": "wall"}
    file = write_format3(base, [item, dict(item, y1=5, y2=5)])
    with pytest.raises(ValueError, match="OneDrive"):
        load_scene(file, base)


def test_missing_wall_list_aborts(base):
    file = write_format3(base, [])
    data = json.loads(file.read_text(encoding="utf-8"))
    del data["walls"]
    file.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="walls"):
        load_scene(file, base)


def test_rule_violations_are_cleaned_with_warning(base):
    walls = [
        {"id": "w1", "x1": 0, "y1": 0, "x2": 300, "y2": 0, "kind": "wall"},
        {"id": "w2", "x1": 100, "y1": 0, "x2": 400, "y2": 0, "kind": "wall"},
        {"id": "w3", "x1": 9, "y1": 9, "x2": 9, "y2": 9, "kind": "wall"},
    ]
    file = write_format3(base, walls, next_wall_number=4)
    before = file.read_bytes()
    loaded = load_scene(file, base)
    assert list(loaded.scene.walls) == ["w1"]
    assert len(loaded.warnings) == 2
    assert all(text.startswith("Wandliste bereinigt") for text in loaded.warnings)
    assert file.read_bytes() == before  # erst beim Speichern des DM geschrieben


def test_every_scene_field_still_classified():
    fields = set(vars(Scene(10, 10)))
    assert fields == sf.SCENE_SAVED | sf.SCENE_NOT_SAVED
