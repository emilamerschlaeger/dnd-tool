"""Tests für core: Modell, Spielersicht, Informationsschutz (Einheit 1a)."""

import ast
import dataclasses
from pathlib import Path

import pytest

from dnd_tool.core.player_snapshot import PlayerSnapshot, PlayerToken, project
from dnd_tool.core.scene import Scene, Token

SECRET = "GEHEIM"
CORE_DIR = Path(__file__).resolve().parents[1] / "src" / "dnd_tool" / "core"


def make_scene(reveal: bool = True) -> Scene:
    scene = Scene(3200, 2000)
    scene.add_token(Token("red", 550, 550, "#d03030"))
    scene.add_token(Token("blue", 750, 550, "#3050d0", visible_to_players=False))
    if reveal:
        scene.reveal_all()
    return scene


# --- Modell ---


def test_scene_rejects_invalid_size():
    with pytest.raises(ValueError):
        Scene(0, 100)


def test_duplicate_token_id_rejected():
    scene = make_scene()
    with pytest.raises(ValueError):
        scene.add_token(Token("red", 0, 0, "#000000"))


def test_listeners_notified_only_on_real_changes():
    scene = make_scene()
    calls = []
    scene.subscribe(lambda: calls.append(1))
    scene.move_token("red", 10, 20)
    scene.move_token("red", 10, 20)  # keine Änderung
    scene.set_visibility("red", True)  # keine Änderung
    scene.toggle_visibility("red")
    scene.reveal_all()  # schon aufgedeckt
    scene.cover_all()
    assert len(calls) == 3


# --- Fog-Grundsätze (E-040) ---


def test_new_scene_is_fully_covered():
    scene = Scene(100, 100)
    assert scene.fog.all_covered
    assert scene.fog.is_covered(50, 50)
    assert project(scene).fog.all_covered


def test_fog_version_counts_changes():
    scene = Scene(100, 100)
    v0 = scene.fog.version
    scene.reveal_all()
    scene.reveal_all()
    scene.cover_all()
    assert scene.fog.version == v0 + 2
    assert project(scene).fog.version == v0 + 2


def test_tokens_under_fog_are_filtered():
    scene = make_scene(reveal=False)
    assert project(scene).tokens == ()
    scene.reveal_all()
    assert [t.id for t in project(scene).tokens] == ["red"]


# --- Spielersicht ---


def test_hidden_token_not_in_snapshot():
    snap = project(make_scene())
    assert [t.id for t in snap.tokens] == ["red"]


def test_toggle_visibility_changes_snapshot():
    scene = make_scene()
    scene.toggle_visibility("blue")
    scene.toggle_visibility("red")
    assert [t.id for t in project(scene).tokens] == ["blue"]


def test_hidden_moved_then_shown_appears_at_new_position():
    scene = make_scene()
    scene.move_token("blue", 222, 111)
    assert "blue" not in {t.id for t in project(scene).tokens}
    scene.set_visibility("blue", True)
    blue = next(t for t in project(scene).tokens if t.id == "blue")
    assert (blue.x, blue.y) == (222, 111)


def test_snapshot_is_immutable():
    snap = project(make_scene())
    with pytest.raises(dataclasses.FrozenInstanceError):
        snap.tokens[0].x = 1  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        snap.map_width = 1  # type: ignore[misc]
    assert isinstance(snap.tokens, tuple)


def test_snapshot_detached_from_model():
    scene = make_scene()
    snap = project(scene)
    scene.move_token("red", 999, 999)
    scene.tokens["red"].color = "#ffffff"
    red = snap.tokens[0]
    assert (red.x, red.y, red.color) == (550, 550, "#d03030")


def test_snapshot_holds_no_model_objects():
    """Kein Feld des Snapshots verweist auf Modellobjekte (H1)."""
    scene = make_scene()
    snap = project(scene)
    allowed = (int, float, str, bool, tuple, type(None), PlayerToken, PlayerSnapshot)

    def walk(value):
        if dataclasses.is_dataclass(value):
            assert type(value).__module__ == "dnd_tool.core.player_snapshot"
            for field in dataclasses.fields(value):
                walk(getattr(value, field.name))
        elif isinstance(value, tuple):
            for item in value:
                walk(item)
        else:
            assert isinstance(value, allowed), type(value)

    walk(snap)


def test_secret_never_reaches_snapshot():
    """Kennwort-Test (H3): DM-Daten tauchen in keiner Form im Snapshot auf."""
    scene = make_scene()
    scene.add_token(Token(SECRET, 100, 100, SECRET, visible_to_players=False))
    scene.add_token(Token(f"{SECRET}-2", 200, 200, "#000000", visible_to_players=False))
    for _ in range(2):
        snap = project(scene)
        assert SECRET not in repr(snap)
        scene.cover_all()
    # sichtbares Token unter Fog: ebenfalls nicht im Snapshot
    scene.add_token(Token(f"{SECRET}-3", 300, 300, SECRET))
    assert SECRET not in repr(project(scene))


# --- Modulregeln ---


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


@pytest.mark.parametrize("path", sorted(CORE_DIR.glob("*.py")), ids=lambda p: p.name)
def test_core_imports_no_qt(path: Path):
    for name in _imported_modules(path):
        assert not name.startswith(("PySide6", "PyQt", "shiboken")), f"{path.name}: {name}"
