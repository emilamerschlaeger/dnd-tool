"""Tests für Einheit 37 (F5 Nachtrag, E-143): Standardsicht neuer Tokens dämmrig unbegrenzt,
dunkel 0 Fuß. Geladene Szenen ohne Sicht bleiben unbegrenzt."""

import dataclasses
import json

from dnd_tool.core.grid import Grid
from dnd_tool.core.library import TokenTemplate
from dnd_tool.core.player_snapshot import PlayerToken, project
from dnd_tool.core.scene import NEW_TOKEN_SIGHT_DARK, NEW_TOKEN_SIGHT_DIM, Scene, Token
from dnd_tool.storage.scene_file import scene_from_dict, scene_to_dict

W, H = 600, 400


def roundtrip(scene, tmp_path):
    map_path = tmp_path / "karte.png"
    map_path.write_bytes(b"x")
    data = json.loads(json.dumps(scene_to_dict(scene, map_path, tmp_path)))
    return data, scene_from_dict(json.loads(json.dumps(data)), tmp_path).scene


def make_scene():
    scene = Scene(W, H)
    scene.set_grid(Grid(0, 0, 50))
    return scene


def test_defaults_are_dim_unlimited_dark_zero():
    assert (NEW_TOKEN_SIGHT_DIM, NEW_TOKEN_SIGHT_DARK) == (None, 0)


def test_new_token_has_default_sight():
    scene = make_scene()
    token = scene.create_token(125, 125, "#d03030")
    assert (token.sight_dim, token.sight_dark) == (None, 0)


def test_token_from_library_has_default_sight():
    scene = make_scene()
    token = scene.create_from_template(125, 125, TokenTemplate("Ork", 1.0, "#2030d0", True), None)
    assert (token.sight_dim, token.sight_dark) == (None, 0)


def test_duplicate_keeps_sight_of_source():
    scene = make_scene()
    source = scene.create_token(125, 125, "#d03030")
    scene.set_token_sight(source.id, 30, None)
    copy = scene.duplicate_token(source.id)
    assert (copy.sight_dim, copy.sight_dark) == (30, None)


def test_model_field_default_stays_unlimited():
    """Das Datenmodell bleibt unbegrenzt: Nur das Anlegen setzt die Standardsicht."""
    token = Token("x", 0, 0, "#000000", True)
    assert (token.sight_dim, token.sight_dark) == (None, None)


def test_loaded_token_without_sight_stays_unlimited(tmp_path):
    """Eine ältere Szene ohne gespeicherte Sicht verhält sich nach dem Laden wie vorher."""
    scene = make_scene()
    token = scene.create_token(125, 125, "#d03030")
    scene.set_token_sight(token.id, None, None)
    data, loaded = roundtrip(scene, tmp_path)
    assert "sight" not in data["tokens"][0]
    assert (loaded.tokens[token.id].sight_dim, loaded.tokens[token.id].sight_dark) == (None, None)


def test_default_sight_survives_save_and_load(tmp_path):
    scene = make_scene()
    token = scene.create_token(125, 125, "#d03030")
    data, loaded = roundtrip(scene, tmp_path)
    assert data["tokens"][0]["sight"] == {"dim": None, "dark": 0}
    assert (loaded.tokens[token.id].sight_dim, loaded.tokens[token.id].sight_dark) == (None, 0)


def test_new_figure_sees_nothing_in_dark_without_light():
    """Akzeptanz: Eine neu gesetzte Spielerfigur sieht im Dunkeln ohne Licht nichts, im
    Dämmrigen unbegrenzt."""
    from dnd_tool.app import vision_provider

    scene = make_scene()
    scene.set_vision_provider(vision_provider(scene))
    token = scene.create_token(125, 125, "#d03030")
    scene.set_gives_vision(token.id, True)
    scene.set_visibility(token.id, True)
    scene.reveal_all()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.set_ambient_light("dunkel")
    dark = int(scene.vision.mask.sum())
    scene.set_ambient_light("dämmrig")
    dim = int(scene.vision.mask.sum())
    assert dim == scene.vision.mask.size  # unbegrenzt: ganze Karte ohne Wände
    assert dark < dim // 10  # nur das eigene Feld


def test_player_snapshot_has_no_sight_fields():
    """Whitelist: Sichtweiten sind DM-Daten und gelangen nicht ins Spielerbild."""
    names = {f.name for f in dataclasses.fields(PlayerToken)}
    assert not any("sight" in name for name in names)
    scene = make_scene()
    token = scene.create_token(125, 125, "#d03030")
    scene.set_visibility(token.id, True)
    scene.reveal_all()
    scene.release_to_players()
    assert all(not hasattr(t, "sight_dark") for t in project(scene).tokens)
