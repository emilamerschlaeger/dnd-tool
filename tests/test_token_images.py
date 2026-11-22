"""Tests für Token-Bilder ohne Qt (Einheit 8a, T1, E-047, E-048)."""

import hashlib
import json

import pytest

from dnd_tool.core.grid import Grid
from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import Scene
from dnd_tool.storage.scene_file import load_scene, save_scene

SECRET = "GEHEIM"
PNG_LIKE = b"\x89PNG\r\n\x1a\n" + b"Bilddaten" * 50  # Inhalt egal: core prüft keine Bilder


def scene_with_token(visible=True) -> tuple[Scene, str]:
    scene = Scene(400, 300)
    scene.release_to_players()
    scene.set_grid(Grid(0, 0, 50))
    scene.reveal_all()
    token = scene.create_token(125, 125, "#d03030")
    scene.set_visibility(token.id, visible)
    return scene, token.id


# --- Modell ---


def test_set_image_stores_bytes_and_checksum():
    scene, tid = scene_with_token()
    data = bytearray(PNG_LIKE)
    scene.set_token_image(tid, "C:/bilder/goblin.png", data)
    token = scene.tokens[tid]
    assert token.image_path == "C:/bilder/goblin.png"
    assert token.image_sha256 == hashlib.sha256(PNG_LIKE).hexdigest()
    stored = scene.image_data(token)
    assert type(stored) is bytes  # nie bytearray (N1)
    data[0] = 0  # Änderung am Original wirkt nicht aufs Modell
    assert scene.image_data(token) == PNG_LIKE


def test_image_change_notifies_once_and_marks_unsaved():
    scene, tid = scene_with_token()
    scene.mark_saved()
    calls = []
    scene.subscribe(lambda: calls.append(1))
    scene.set_token_image(tid, "C:/a.png", PNG_LIKE)
    scene.set_token_image(tid, "C:/a.png", PNG_LIKE)  # unverändert
    assert calls == [1] and scene.has_unsaved_changes
    scene.clear_token_image(tid)
    scene.clear_token_image(tid)
    assert calls == [1, 1]
    assert scene.tokens[tid].image_path is None


def test_unused_image_data_is_dropped():
    scene, tid = scene_with_token()
    other = scene.create_token(175, 125, "#3050d0").id
    scene.set_token_image(tid, "C:/a.png", PNG_LIKE)
    scene.set_token_image(other, "C:/b.png", PNG_LIKE)  # gleicher Inhalt, anderer Pfad
    assert len(scene.images) == 1
    assert scene.tokens[other].image_path == "C:/b.png"  # Pfad pro Token (N2)
    scene.clear_token_image(tid)
    assert len(scene.images) == 1  # noch von other benutzt
    scene.remove_token(other)
    assert scene.images == {}


def test_reference_without_data_keeps_path():
    scene, tid = scene_with_token()
    scene.set_token_image_ref(tid, "C:/fehlt.png", "abc")
    token = scene.tokens[tid]
    assert (token.image_path, token.image_sha256) == ("C:/fehlt.png", "abc")
    assert scene.image_data(token) is None


# --- Spielersicht (E-039, E-048) ---


def test_snapshot_carries_bytes_but_never_path():
    scene, tid = scene_with_token()
    scene.set_token_image(tid, f"C:/bilder/{SECRET}_Falle.png", PNG_LIKE)
    snap = project(scene)
    token = snap.tokens[0]
    assert token.image == PNG_LIKE and token.image_id == scene.tokens[tid].image_sha256
    assert SECRET not in repr(snap)
    assert "bilder" not in repr(snap)


def test_snapshot_reuses_same_bytes_object():
    scene, tid = scene_with_token()
    scene.set_token_image(tid, "C:/a.png", PNG_LIKE)
    first = project(scene).tokens[0].image
    scene.move_token(tid, 175, 175)
    assert project(scene).tokens[0].image is first  # keine Kopie beim Ziehen


def test_hidden_token_image_never_reaches_snapshot():
    scene, tid = scene_with_token(visible=False)
    scene.set_token_image(tid, f"C:/{SECRET}.png", PNG_LIKE + SECRET.encode())
    snap = project(scene)
    assert snap.tokens == ()
    assert SECRET not in repr(snap)


def test_token_under_fog_image_never_reaches_snapshot():
    scene, tid = scene_with_token()
    scene.set_token_image(tid, "C:/a.png", PNG_LIKE + SECRET.encode())
    scene.cover_all()
    assert project(scene).tokens == ()
    scene.reveal_all()
    # Seit E-081 zählt das ganze Feld, nicht die Mitte: erst ganz zugedeckt fehlt das Token
    scene.cover_circle(125, 125, 80)
    assert project(scene).tokens == ()


def test_missing_data_gives_no_image():
    scene, tid = scene_with_token()
    scene.set_token_image_ref(tid, "C:/fehlt.png", "abc")
    token = project(scene).tokens[0]
    assert token.image is None and token.image_id is None


# --- Speichern und Laden (Format 2, optionales Feld) ---


@pytest.fixture
def base(tmp_path):
    (tmp_path / "assets" / "tokens").mkdir(parents=True)
    return tmp_path


def make_image(base, name="goblin.png", data=PNG_LIKE):
    path = base / "assets" / "tokens" / name
    path.write_bytes(data)
    return path


def test_roundtrip_with_image(base):
    scene, tid = scene_with_token()
    img = make_image(base)
    scene.set_token_image(tid, img.resolve().as_posix(), img.read_bytes())
    file = base / "scene.json"
    save_scene(scene, base / "assets" / "karte.png", file, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    entry = data["tokens"][0]["image"]
    assert entry == {
        "path": "assets/tokens/goblin.png",
        "sha256": hashlib.sha256(PNG_LIKE).hexdigest(),
    }
    assert data["format"] == 2
    loaded = load_scene(file, base)
    assert loaded.warnings == []
    token = loaded.scene.tokens[tid]
    assert token.image_path == img.resolve().as_posix()
    assert loaded.scene.image_data(token) == PNG_LIKE


def test_missing_image_keeps_reference_and_warns(base):
    scene, tid = scene_with_token()
    img = make_image(base)
    scene.set_token_image(tid, img.resolve().as_posix(), img.read_bytes())
    file = base / "scene.json"
    save_scene(scene, base / "assets" / "karte.png", file, base)
    img.unlink()
    loaded = load_scene(file, base)
    assert len(loaded.warnings) == 1 and "goblin.png" in loaded.warnings[0]
    token = loaded.scene.tokens[tid]
    assert token.image_path is not None and loaded.scene.image_data(token) is None
    save_scene(loaded.scene, base / "assets" / "karte.png", file, base)  # kein stiller Verlust (H2)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["tokens"][0]["image"]["path"] == "assets/tokens/goblin.png"
    assert data["tokens"][0]["image"]["sha256"] == hashlib.sha256(PNG_LIKE).hexdigest()


def test_changed_image_loads_new_and_warns(base):
    scene, tid = scene_with_token()
    img = make_image(base)
    scene.set_token_image(tid, img.resolve().as_posix(), img.read_bytes())
    file = base / "scene.json"
    save_scene(scene, base / "assets" / "karte.png", file, base)
    img.write_bytes(b"ganz anderes Bild")
    loaded = load_scene(file, base)
    assert len(loaded.warnings) == 1 and "geändert" in loaded.warnings[0]
    token = loaded.scene.tokens[tid]
    assert loaded.scene.image_data(token) == b"ganz anderes Bild"
    assert token.image_sha256 == hashlib.sha256(b"ganz anderes Bild").hexdigest()
    assert not loaded.scene.players_released  # Sperre bis "Szene zeigen" schützt (E-042)


@pytest.mark.parametrize(
    "image",
    ["text", 5, {"sha256": "x"}, {"path": 5}, {"path": "a.png", "sha256": 7}],
)
def test_invalid_image_entry_is_rejected(base, image):
    scene, tid = scene_with_token()
    file = base / "scene.json"
    save_scene(scene, base / "assets" / "karte.png", file, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    data["tokens"][0]["image"] = image
    file.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_scene(file, base)


def test_token_without_image_has_no_image_entry(base):
    scene, _ = scene_with_token()
    file = base / "scene.json"
    save_scene(scene, base / "assets" / "karte.png", file, base)
    assert "image" not in json.loads(file.read_text(encoding="utf-8"))["tokens"][0]


def test_image_outside_repo_saved_absolute(base, tmp_path_factory):
    outside = tmp_path_factory.mktemp("woanders") / "drache.png"
    outside.write_bytes(PNG_LIKE)
    scene, tid = scene_with_token()
    scene.set_token_image(tid, outside.resolve().as_posix(), outside.read_bytes())
    file = base / "scene.json"
    save_scene(scene, base / "assets" / "karte.png", file, base)
    ref = json.loads(file.read_text(encoding="utf-8"))["tokens"][0]["image"]["path"]
    assert ref == outside.resolve().as_posix() and "\\" not in ref
    loaded = load_scene(file, base)
    assert loaded.scene.image_data(loaded.scene.tokens[tid]) == PNG_LIKE


def test_secret_filename_through_save_and_load(base):
    scene, tid = scene_with_token()
    img = make_image(base, f"{SECRET}_Boss.png")
    scene.set_token_image(tid, img.resolve().as_posix(), img.read_bytes())
    file = base / "scene.json"
    save_scene(scene, base / "assets" / "karte.png", file, base)
    loaded = load_scene(file, base).scene
    loaded.release_to_players()
    assert SECRET in loaded.tokens[tid].image_path  # DM kennt den Pfad
    assert SECRET not in repr(project(loaded))
