"""Tests für Plan 45b (Analyse 2026-11, Paket 1c): manipulierte Dateien (B-03 bis B-06,
B-13, E-162). Übernommen und erweitert aus den Nachweisen der Analyse 2."""

import base64
import json
import tracemalloc
import zlib
from pathlib import Path

import pytest

from dnd_tool.core.grid import Grid
from dnd_tool.core.scene import Scene, Token
from dnd_tool.storage.display_profiles import load_profiles
from dnd_tool.storage.library import read_library_json, token_library_file
from dnd_tool.storage.scene_file import (
    MAX_MAP_SIDE,
    decode_fog,
    load_scene,
    save_scene,
    scenes_for_map,
)

MARKER = "123456.789"
DEEP = "[" * 100_000 + "]" * 100_000


def saved_scene_json(tmp_path: Path, scene: Scene | None = None) -> tuple[dict, Path]:
    """Szene normal speichern und die JSON-Daten zurückgeben (Ausgangspunkt für Manipulation)."""
    if scene is None:
        scene = Scene(400, 300)
        scene.set_grid(Grid(0, 0, 50))
        scene.add_token(Token("t1", 75, 75, "#ff0000", True, 50))
    map_path = tmp_path / "karte.png"
    map_path.write_bytes(b"x")  # Inhalt egal, load_scene liest die Karte nicht
    file = tmp_path / "szene.json"
    save_scene(scene, map_path, file, tmp_path)
    return json.loads(file.read_text(encoding="utf-8")), file


def write_with(file: Path, data: dict, literal: str) -> None:
    """JSON schreiben und den Platzhalter durch ein Literal ersetzen (NaN, riesige Zahl)."""
    file.write_text(json.dumps(data).replace(MARKER, literal), encoding="utf-8")


def set_field(data: dict, where: str) -> None:
    part, key = where.split(".")
    target = data["tokens"][0] if part == "token" else data[part]
    target[key] = float(MARKER)


# --- B-03: endliche Zahlen ---


@pytest.mark.parametrize("literal", ["NaN", "Infinity", "-Infinity", "1" + "0" * 400])
@pytest.mark.parametrize(
    "where",
    ["grid.origin_x", "grid.origin_y", "grid.cell_size", "token.x", "token.y"],
)
def test_b03_non_finite_number_aborts_load(tmp_path, where, literal):
    data, file = saved_scene_json(tmp_path)
    set_field(data, where)
    write_with(file, data, literal)
    with pytest.raises(ValueError, match="Keine endliche Zahl"):
        load_scene(file, tmp_path)


@pytest.mark.parametrize("literal", ["NaN", "1" + "0" * 400])
@pytest.mark.parametrize("key", ["width", "height"])
def test_b03_map_size_non_finite_aborts(tmp_path, key, literal):
    data, file = saved_scene_json(tmp_path)
    data["map"][key] = float(MARKER)
    write_with(file, data, literal)
    with pytest.raises(ValueError, match="(Falscher Typ|Keine endliche Zahl)"):
        load_scene(file, tmp_path)


@pytest.mark.parametrize(("cell", "ok"), [(7.9, False), (8, True), (400, True), (400.5, False)])
def test_b03_cell_size_bounds(tmp_path, cell, ok):
    """E-162: Zellgröße aus der Datei zwischen 8 px und der größeren Kartenseite (400)."""
    data, file = saved_scene_json(tmp_path)
    data["grid"]["cell_size"] = cell
    file.write_text(json.dumps(data), encoding="utf-8")
    if ok:
        assert load_scene(file, tmp_path).scene.grid.cell_size == cell
    else:
        with pytest.raises(ValueError, match="Zellgröße"):
            load_scene(file, tmp_path)


def test_b03_huge_finite_cell_rejected(tmp_path):
    """Fall 1e308 aus dem Fuzzing: endlich, aber Licht-Reichweite liefe über."""
    data, file = saved_scene_json(tmp_path)
    data["grid"]["cell_size"] = 1e308
    file.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="Zellgröße"):
        load_scene(file, tmp_path)


def test_b03_normal_scene_still_loads(tmp_path):
    _, file = saved_scene_json(tmp_path)
    loaded = load_scene(file, tmp_path)
    assert loaded.scene.grid.cell_size == 50
    assert loaded.scene.tokens["t1"].x == 75


# --- B-04: tief verschachteltes JSON ---


def test_b04_deep_json_scene_gives_value_error(tmp_path):
    file = tmp_path / "scene.json"
    file.write_text(DEEP, encoding="utf-8")
    with pytest.raises(ValueError, match="verschachtelt"):
        load_scene(file, tmp_path)


def test_b04_deep_json_library_is_locked(tmp_path):
    folder = tmp_path / "bibliothek"
    folder.mkdir()
    (folder / "vorlagen.json").write_text(DEEP, encoding="utf-8")
    with pytest.raises(ValueError):
        read_library_json(folder / "vorlagen.json")
    library = token_library_file(tmp_path)  # sperrt statt zu werfen
    assert library.error is not None


def test_b04_deep_json_skipped_in_scenes_for_map(tmp_path):
    scenes = tmp_path / "szenen" / "kaputt"
    scenes.mkdir(parents=True)
    (scenes / "scene.json").write_text(DEEP, encoding="utf-8")
    map_path = tmp_path / "karte.png"
    map_path.write_bytes(b"x")
    assert scenes_for_map(tmp_path / "szenen", tmp_path, map_path) == []


# --- B-05 und B-04: Anzeige-Profil ---


def write_profile(base: Path, brightness_literal: str) -> Path:
    folder = base / "einstellungen"
    folder.mkdir(parents=True, exist_ok=True)
    profile = {
        "brightness": 0,
        "contrast": 100,
        "fog_color": "schwarz",
        "grid_color": "schwarz",
        "grid_width": 2.0,
        "token_scale": 100,
        "default_cells": None,
        "explored_dim": 50,
        "fade_ms": 400,
    }
    text = json.dumps(
        {"format": 1, "active": "Monitor", "profiles": {"Monitor": profile, "Beamer": profile}}
    ).replace('"brightness": 0', f'"brightness": {brightness_literal}', 1)
    file = folder / "anzeige.json"
    file.write_text(text, encoding="utf-8")
    return file


def test_b05_huge_int_in_profile_gives_defaults(tmp_path):
    file = write_profile(tmp_path, "1" + "0" * 400)
    profiles, hint = load_profiles(file)
    assert hint is not None and "ungültig" in hint
    assert profiles.get("Monitor").brightness == 0  # Standardwert statt Überlauf


def test_b04_deep_json_profile_gives_defaults(tmp_path):
    folder = tmp_path / "einstellungen"
    folder.mkdir()
    (folder / "anzeige.json").write_text(DEEP, encoding="utf-8")
    _, hint = load_profiles(folder / "anzeige.json")
    assert hint is not None


# --- B-06: Fog-Maske mit Obergrenze ---


def fog_payload(scene: Scene, raw: bytes) -> dict:
    return {
        "scale": 4,
        "width": scene.fog.mask_width,
        "height": scene.fog.mask_height,
        "encoding": "bits+zlib+base64",
        "data": base64.b64encode(zlib.compress(raw, 9)).decode("ascii"),
    }


def test_b06_fog_bomb_rejected_without_unpacking(tmp_path):
    """64 MB Nullen als Fog-Daten einer 400 x 300-Karte (Maske 3750 Bytes): abgelehnt, die
    Spitze im Speicher bleibt weit unter dem entpackten Umfang (vorher über 60 MB)."""
    scene = Scene(400, 300)
    fog = fog_payload(scene, bytes(64 * 1024 * 1024))
    tracemalloc.start()
    try:
        with pytest.raises(ValueError, match="falsche Länge"):
            decode_fog(fog, scene)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < 2 * 1024 * 1024


@pytest.mark.parametrize("delta", [-1, 1])
def test_b06_fog_wrong_length_rejected(delta):
    scene = Scene(400, 300)
    expected = (scene.fog.mask_width * scene.fog.mask_height + 7) // 8
    with pytest.raises(ValueError, match="falsche Länge"):
        decode_fog(fog_payload(scene, bytes(expected + delta)), scene)


def test_b06_fog_trailing_bytes_rejected():
    scene = Scene(400, 300)
    expected = (scene.fog.mask_width * scene.fog.mask_height + 7) // 8
    fog = fog_payload(scene, bytes(expected))
    data = base64.b64decode(fog["data"]) + b"xx"
    fog["data"] = base64.b64encode(data).decode("ascii")
    with pytest.raises(ValueError, match="falsche Länge"):
        decode_fog(fog, scene)


def test_b06_fog_round_trip(tmp_path):
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.reveal_all()
    _, file = saved_scene_json(tmp_path, scene)
    assert load_scene(file, tmp_path).scene.fog.mask_copy().all()


# --- B-13: Kartenmaße ---


@pytest.mark.parametrize("side", [MAX_MAP_SIDE + 1, 200_000])
def test_b13_map_size_over_limit_rejected_before_allocation(tmp_path, side):
    data, file = saved_scene_json(tmp_path, Scene(400, 300))
    data["map"]["width"] = side
    data.pop("fog", None)
    file.write_text(json.dumps(data), encoding="utf-8")
    tracemalloc.start()
    try:
        with pytest.raises(ValueError, match="höchstens 20000"):
            load_scene(file, tmp_path)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < 5 * 1024 * 1024


def test_b13_map_size_at_limit_loads(tmp_path):
    data, file = saved_scene_json(tmp_path, Scene(400, 300))
    data["map"]["width"] = MAX_MAP_SIDE
    data["map"]["height"] = 300
    data.pop("fog", None)
    file.write_text(json.dumps(data), encoding="utf-8")
    assert load_scene(file, tmp_path).scene.map_width == MAX_MAP_SIDE
