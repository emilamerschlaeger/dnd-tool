"""Tests für storage.scene_file (Einheit 6a1, K7), ohne Qt."""

import dataclasses
import json
import os
from pathlib import Path

import numpy as np
import pytest

import dnd_tool.storage.scene_file as sf
from dnd_tool.core.grid import Grid
from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import Scene, Token
from dnd_tool.storage.scene_file import load_scene, map_reference, resolve_map, save_scene

SECRET = "GEHEIM"
DATA = Path(__file__).parent / "data"


@pytest.fixture
def base(tmp_path):
    (tmp_path / "assets").mkdir()
    map_file = tmp_path / "assets" / "Höhle der Goblins.jpg"
    map_file.write_bytes(b"x" * 1234)
    return tmp_path


@pytest.fixture
def map_file(base):
    return base / "assets" / "Höhle der Goblins.jpg"


def full_scene() -> Scene:
    scene = Scene(3200, 2000)
    scene.set_grid(Grid(5.0, 7.5, 100.0))
    scene.set_player_grid_visible(True)
    scene.reveal_all()
    a = scene.create_token(150, 250, "#d03030")
    scene.set_visibility(a.id, True)
    b = scene.create_token(420, 310, "#3050d0", 2.0)
    scene.create_token(600, 600, "#30a040", 0.5)
    scene.remove_token(b.id)  # Zähler läuft weiter
    return scene


def state(scene: Scene):
    return (
        scene.map_width,
        scene.map_height,
        scene.grid,
        scene.player_grid_visible,
        scene.fog.all_covered,
        sorted(
            (t.id, t.x, t.y, t.color, t.visible_to_players, t.size_cells)
            for t in scene.tokens.values()
        ),
        scene.next_token_number,
    )


# --- Rundweg ---


def test_roundtrip_restores_everything(base, map_file):
    scene = full_scene()
    file = base / "szenen" / "Test" / "scene.json"
    save_scene(scene, map_file, file, base)
    loaded = load_scene(file, base)
    assert state(loaded.scene) == state(scene)
    assert loaded.map_path == map_file
    assert loaded.map_file_size == 1234
    assert not loaded.scene.has_unsaved_changes


def test_new_token_ids_continue_after_load(base, map_file):
    scene = full_scene()
    file = base / "scene.json"
    save_scene(scene, map_file, file, base)
    loaded = load_scene(file, base).scene
    assert loaded.create_token(10, 10, "#000000").id == "t4"


def test_file_is_readable_and_stable(base, map_file):
    file = base / "scene.json"
    save_scene(full_scene(), map_file, file, base)
    text = file.read_text(encoding="utf-8")
    data = json.loads(text)
    assert data["format"] == 2  # seit 7a2 (Fog-Maske)
    assert data["map"]["path"] == "assets/Höhle der Goblins.jpg"  # relativ, mit /, Umlaut
    assert "Höhle" in text  # nicht als ö kodiert
    assert [t["id"] for t in data["tokens"]] == sorted(t["id"] for t in data["tokens"])
    assert all("diameter" not in t for t in data["tokens"])


def test_map_outside_base_is_absolute(base, tmp_path_factory):
    other = tmp_path_factory.mktemp("woanders") / "karte.png"
    other.write_bytes(b"x")
    ref = map_reference(other, base)
    assert Path(ref).is_absolute()
    assert "\\" not in ref
    assert resolve_map(ref, base) == other.resolve()


# --- Informationsschutz beim Laden (E-042, Prüfung H1) ---


def test_loaded_scene_is_locked_for_players(base, map_file):
    scene = full_scene()
    scene.release_to_players()
    file = base / "scene.json"
    save_scene(scene, map_file, file, base)
    loaded = load_scene(file, base).scene
    assert not loaded.players_released
    snap = project(loaded)
    assert snap.tokens == () and snap.grid is None and snap.fog.all_covered
    calls = []
    loaded.subscribe(lambda: calls.append(1))
    loaded.release_to_players()
    assert calls == [1]  # Spielerfenster wird benachrichtigt
    snap = project(loaded)
    assert [t.id for t in snap.tokens] == ["t1"]
    assert snap.grid is not None and not snap.fog.all_covered
    assert not loaded.has_unsaved_changes  # Freigabe ist keine inhaltliche Änderung


def test_new_scene_is_locked_by_default():
    scene = Scene(100, 100)
    scene.reveal_all()
    scene.add_token(Token("a", 50, 50, "#000000"))
    assert project(scene).tokens == ()


def test_secret_survives_roundtrip_but_never_reaches_players(base, map_file):
    scene = full_scene()
    scene.add_token(Token(SECRET, 300, 300, SECRET, visible_to_players=False))
    file = base / "scene.json"
    save_scene(scene, map_file, file, base)
    loaded = load_scene(file, base).scene
    assert SECRET in loaded.tokens  # DM-Daten bleiben erhalten
    assert SECRET not in repr(project(loaded))
    loaded.release_to_players()
    assert SECRET not in repr(project(loaded))


# --- Änderungszähler (Prüfung H2) ---


def test_unsaved_changes_tracking():
    scene = Scene(100, 100)
    assert not scene.has_unsaved_changes
    scene.reveal_all()
    assert scene.has_unsaved_changes
    scene.mark_saved()
    assert not scene.has_unsaved_changes
    scene.reveal_all()  # keine Änderung
    assert not scene.has_unsaved_changes
    scene.release_to_players()
    assert not scene.has_unsaved_changes


# --- Vollständigkeit und alte Dateien (Prüfung M1) ---


def test_every_field_is_classified():
    """Neues Feld in Token oder Scene? Dann hier eintragen: gespeichert oder bewusst nicht."""
    token_fields = {f.name for f in dataclasses.fields(Token)}
    assert token_fields == sf.TOKEN_SAVED | sf.TOKEN_NOT_SAVED
    assert not sf.TOKEN_SAVED & sf.TOKEN_NOT_SAVED
    scene_fields = set(vars(Scene(10, 10)))
    assert scene_fields == sf.SCENE_SAVED | sf.SCENE_NOT_SAVED
    assert not sf.SCENE_SAVED & sf.SCENE_NOT_SAVED


def test_format1_example_file_always_loads(base):
    loaded = load_scene(DATA / "scene_format1.json", base)
    s = loaded.scene
    assert (s.map_width, s.map_height) == (3200, 2000)
    assert s.grid == Grid(0.0, 0.0, 100.0)
    assert s.player_grid_visible and not s.fog.all_covered
    assert s.tokens["t2"].size_cells == 2.0 and not s.tokens["t2"].visible_to_players
    assert s.next_token_number == 3
    assert loaded.map_path == base / "assets" / "Höhle der Goblins.jpg"
    assert loaded.map_file_size == 948646


def test_unknown_fields_are_ignored(base):
    data = json.loads((DATA / "scene_format1.json").read_text(encoding="utf-8"))
    data["zukunft"] = {"etwas": 1}
    data["tokens"][0]["notes"] = "kommt mit T6"
    file = base / "scene.json"
    file.write_text(json.dumps(data), encoding="utf-8")
    assert "t1" in load_scene(file, base).scene.tokens


# --- Ablehnung fehlerhafter Dateien (Prüfung N2, N3) ---


def broken(data_change):
    data = json.loads((DATA / "scene_format1.json").read_text(encoding="utf-8"))
    data_change(data)
    return data


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d.update(format=3),  # unbekannte, neuere Version
        lambda d: d.pop("format"),
        lambda d: d.pop("tokens"),
        lambda d: d["map"].pop("width"),
        lambda d: d["map"].update(width=0),
        lambda d: d["map"].update(width="breit"),
        lambda d: d["grid"].update(cell_size=0),
        lambda d: d["grid"].update(cell_size=True),
        lambda d: d["tokens"][0].update(size_cells=5),
        lambda d: d["tokens"][1].update(id="t1"),
        lambda d: d["tokens"][0].update(x="links"),
        lambda d: d["tokens"][0].update(visible_to_players="ja"),
        lambda d: d.update(next_token_number=0),
        lambda d: d.update(tokens={"t1": {}}),
        lambda d: d["tokens"].append("kein Token"),
    ],
)
def test_invalid_content_is_rejected(base, change):
    file = base / "scene.json"
    file.write_text(json.dumps(broken(change)), encoding="utf-8")
    with pytest.raises(ValueError):
        load_scene(file, base)


@pytest.mark.parametrize("content", [b"", b"{kaputt", b"[]", b"\xff\xfe\x00"])
def test_broken_files_are_rejected(base, content):
    file = base / "scene.json"
    file.write_bytes(content)
    with pytest.raises(ValueError):
        load_scene(file, base)


def test_missing_file_is_value_error(base):
    with pytest.raises(ValueError):
        load_scene(base / "fehlt.json", base)


# --- Sicheres Schreiben (Prüfung H3) ---


def test_failed_replace_keeps_old_file(base, map_file, monkeypatch):
    file = base / "scene.json"
    save_scene(full_scene(), map_file, file, base)
    before = file.read_bytes()

    def locked(src, dst):
        raise PermissionError("gesperrt")

    monkeypatch.setattr(sf.os, "replace", locked)
    monkeypatch.setattr(sf, "REPLACE_DELAY_S", 0)
    scene = full_scene()
    scene.create_token(1, 1, "#ffffff")
    with pytest.raises(ValueError, match="Speichern fehlgeschlagen"):
        save_scene(scene, map_file, file, base)
    assert file.read_bytes() == before
    assert not (base / "scene.json.tmp").exists()


def test_short_lock_is_retried(base, map_file, monkeypatch):
    file = base / "scene.json"
    real_replace = os.replace
    attempts = []

    def flaky(src, dst):
        attempts.append(1)
        if len(attempts) < 3:
            raise PermissionError("kurz gesperrt")
        real_replace(src, dst)

    monkeypatch.setattr(sf.os, "replace", flaky)
    monkeypatch.setattr(sf, "REPLACE_DELAY_S", 0)
    save_scene(full_scene(), map_file, file, base)
    assert len(attempts) == 3
    assert load_scene(file, base).scene.tokens


def test_data_is_forced_to_disk(base, map_file, monkeypatch):
    synced = []
    real_fsync = os.fsync
    monkeypatch.setattr(sf.os, "fsync", lambda fd: (synced.append(fd), real_fsync(fd)))
    save_scene(full_scene(), map_file, base / "scene.json", base)
    assert synced


def test_serialization_error_leaves_no_file(base, map_file):
    scene = full_scene()
    scene.tokens["t1"].color = object()  # nicht serialisierbar
    file = base / "scene.json"
    with pytest.raises(TypeError):
        save_scene(scene, map_file, file, base)
    assert not file.exists()
    assert not (base / "scene.json.tmp").exists()


# --- Szenenordner (E-043) ---


@pytest.mark.parametrize(
    "name", ["", "  ", "a/b", r"a\b", "Höhle?", "x:y", 'Zitat"', "CON", "lpt1", "Punkt.", "a\tb"]
)
def test_invalid_scene_names(name):
    with pytest.raises(ValueError):
        sf.check_scene_name(name)


def test_valid_scene_name_is_trimmed(tmp_path):
    assert sf.check_scene_name("  Goblin-Hinterhalt 1 ") == "Goblin-Hinterhalt 1"
    assert sf.scene_file(tmp_path, " Höhle ") == tmp_path / "Höhle" / "scene.json"


def test_list_scenes(tmp_path, base, map_file):
    assert sf.list_scenes(tmp_path / "fehlt") == []
    scenes = tmp_path / "szenen"
    for name in ["beta", "Alpha"]:
        save_scene(full_scene(), map_file, sf.scene_file(scenes, name), base)
    (scenes / "leer").mkdir()
    assert sf.list_scenes(scenes) == ["Alpha", "beta"]


# --- Format 2: Fog-Maske in scene.json (Einheit 7a2, E-045) ---


def masked_scene(width=3201, height=2001) -> Scene:
    """Breiten, die nicht durch 4 und die Maskenbreite nicht durch 8 teilbar sind."""
    scene = Scene(width, height)
    scene.set_grid(Grid(0.0, 0.0, 100.0))
    scene.reveal_circle(400, 300, 150)
    scene.reveal_circle(width - 3, height - 3, 40)  # Ecke unten rechts
    scene.cover_circle(400, 300, 30)
    t = scene.create_token(400, 400, "#d03030")
    scene.set_visibility(t.id, True)
    return scene


def test_mask_roundtrip_is_exact(base, map_file):
    scene = masked_scene()
    assert scene.fog.mask_width % 8 != 0
    file = base / "scene.json"
    save_scene(scene, map_file, file, base)
    loaded = load_scene(file, base)
    assert loaded.warnings == []
    assert np.array_equal(loaded.scene.fog.mask_copy(), scene.fog.mask_copy())
    assert not loaded.scene.fog.is_covered(400, 200)
    assert loaded.scene.fog.is_covered(400, 300)


@pytest.mark.parametrize("size", [(4, 4), (5, 3), (33, 9), (64, 64), (1, 1)])
def test_mask_roundtrip_small_sizes(base, map_file, size):
    scene = Scene(*size)
    rng = np.random.default_rng(7)
    scene.fog.set_mask(rng.random((scene.fog.mask_height, scene.fog.mask_width)) < 0.5)
    file = base / "scene.json"
    save_scene(scene, map_file, file, base)
    assert np.array_equal(load_scene(file, base).scene.fog.mask_copy(), scene.fog.mask_copy())


def test_fog_entry_is_one_compact_line(base, map_file):
    file = base / "scene.json"
    save_scene(masked_scene(), map_file, file, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["format"] == 2
    fog = data["fog"]
    assert fog["encoding"] == "bits+zlib+base64" and fog["scale"] == 4
    assert len(fog["data"]) < 5000  # große gleiche Flächen komprimieren stark
    assert "\n" not in fog["data"]


def broken_fog(change):
    data = json.loads((DATA / "scene_format2.json").read_text(encoding="utf-8"))
    change(data["fog"]) if isinstance(data.get("fog"), dict) else None
    return data


@pytest.mark.parametrize(
    "change",
    [
        lambda f: f.update(data="kein base64 !!!"),
        lambda f: f.update(data="AAAA"),  # gültiges Base64, aber kein zlib
        lambda f: f.update(
            data=__import__("base64").b64encode(__import__("zlib").compress(b"\xff")).decode()
        ),
        lambda f: f.update(scale=2),
        lambda f: f.update(width=f["width"] + 1),
        lambda f: f.update(height=0),
        lambda f: f.update(encoding="png"),
        lambda f: f.pop("data"),
        lambda f: f.update(data=None),
    ],
)
def test_broken_mask_loads_covered_with_warning(base, change):
    file = base / "scene.json"
    file.write_text(json.dumps(broken_fog(change)), encoding="utf-8")
    loaded = load_scene(file, base)
    assert loaded.scene.fog.all_covered  # nie aufgedeckt (E-045)
    assert len(loaded.warnings) == 1 and "zugedeckt" in loaded.warnings[0]
    assert set(loaded.scene.tokens) == {"t1", "t2"}  # Tokens bleiben
    assert loaded.scene.grid is not None  # Grid bleibt


@pytest.mark.parametrize("fog", [None, "text", 5, []])
def test_missing_fog_entry_loads_covered(base, fog):
    data = json.loads((DATA / "scene_format2.json").read_text(encoding="utf-8"))
    if fog is None:
        data.pop("fog")
    else:
        data["fog"] = fog
    file = base / "scene.json"
    file.write_text(json.dumps(data), encoding="utf-8")
    loaded = load_scene(file, base)
    assert loaded.scene.fog.all_covered and loaded.warnings


def test_format2_example_file_always_loads(base):
    loaded = load_scene(DATA / "scene_format2.json", base)
    assert loaded.warnings == []
    fog = loaded.scene.fog
    assert not fog.all_covered and not fog.all_revealed
    assert not fog.is_covered(400, 300)  # aufgedeckter Kreis um (400, 300)
    assert fog.is_covered(2000, 1500)
    assert set(loaded.scene.tokens) == {"t1", "t2"}


def test_format1_still_loads_without_warning(base):
    loaded = load_scene(DATA / "scene_format1.json", base)
    assert loaded.warnings == [] and loaded.scene.fog.all_revealed


def test_secret_with_partial_mask_roundtrip(base, map_file):
    scene = masked_scene()
    scene.add_token(Token(SECRET, 410, 310, SECRET, visible_to_players=False))
    scene.add_token(Token(f"{SECRET}-2", 2000, 1500, SECRET))  # sichtbar, aber unter Fog
    file = base / "scene.json"
    save_scene(scene, map_file, file, base)
    loaded = load_scene(file, base).scene
    loaded.release_to_players()
    snap = project(loaded)
    assert all(SECRET not in t.id for t in snap.tokens)
    assert all(SECRET not in t.color for t in snap.tokens)


def test_large_mask_save_and_load_speed(base, map_file):
    import time

    scene = Scene(8000, 8000)
    for i in range(30):
        scene.reveal_circle(300 + 250 * i, 300 + 200 * i, 350)
    file = base / "scene.json"
    start = time.perf_counter()
    save_scene(scene, map_file, file, base)
    saved_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    loaded = load_scene(file, base)
    loaded_ms = (time.perf_counter() - start) * 1000
    print(
        f"Maske 2000 × 2000: Speichern {saved_ms:.0f} ms, Laden {loaded_ms:.0f} ms, "
        f"Datei {file.stat().st_size / 1024:.0f} KB"
    )
    assert np.array_equal(loaded.scene.fog.mask_copy(), scene.fog.mask_copy())
    assert saved_ms < 500 and loaded_ms < 500
