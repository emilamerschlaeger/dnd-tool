"""Tests für Einheit 14: gespeicherte Szenen beim Öffnen einer Karte anbieten (Nachtrag K7)."""

import json
import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.storage.scene_file import scenes_for_map  # noqa: E402
from dnd_tool.ui_dm.window import NEW_SCENE  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def make_map(folder, name, size=(400, 300), color="gray"):
    folder.mkdir(parents=True, exist_ok=True)
    image = QImage(*size, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    path = folder / name
    assert image.save(str(path))
    return path


@pytest.fixture
def setup(qapp, tmp_path):
    base = tmp_path / "repo"
    goblin = make_map(base / "assets", "goblin.png")
    other = make_map(base / "assets", "andere.png", color="green")
    a = App(goblin, base_dir=base)
    a.scene.set_grid(Grid(0, 0, 50))
    a.scene.reveal_all()
    t = a.scene.create_token(125, 125, "#d03030")
    a.scene.set_visibility(t.id, True)
    names = iter(["Hinterhalt", "Zweiter Versuch"])
    a.dm_window.ask_scene_name = lambda s: next(names)
    yield a, goblin, other, base
    a.player_window.close()
    a.dm_window.hide()


# --- Zuordnung Karte -> Szene (Variante a) ---


def test_match_by_path(setup):
    a, goblin, other, base = setup
    a.save()
    assert scenes_for_map(a.scenes_dir, base, goblin) == ["Hinterhalt"]
    assert scenes_for_map(a.scenes_dir, base, other) == []


def test_match_by_name_and_size_after_moving_map(setup):
    a, goblin, _, base = setup
    a.save()
    moved = base / "assets" / "Chapter 1" / "goblin.png"
    moved.parent.mkdir()
    goblin.rename(moved)
    assert scenes_for_map(a.scenes_dir, base, moved) == ["Hinterhalt"]


def test_no_match_with_same_name_but_other_size(setup, tmp_path):
    a, _, _, base = setup
    a.save()
    lookalike = make_map(tmp_path / "anderswo", "goblin.png", size=(500, 300))
    assert scenes_for_map(a.scenes_dir, base, lookalike) == []


def test_newest_scene_first_and_broken_files_skipped(setup):
    a, goblin, _, base = setup
    a.save()
    time.sleep(0.05)
    a.save_as()  # "Zweiter Versuch"
    broken = a.scenes_dir / "Kaputt"
    broken.mkdir()
    (broken / "scene.json").write_text("{kaputt", encoding="utf-8")
    other_map = a.scenes_dir / "Fremd"
    other_map.mkdir()
    (other_map / "scene.json").write_text(json.dumps({"map": {"path": 5}}), encoding="utf-8")
    assert scenes_for_map(a.scenes_dir, base, goblin) == ["Zweiter Versuch", "Hinterhalt"]


# --- Karte öffnen ---


def test_open_map_offers_scene_and_loads_it_locked(setup):
    a, goblin, _, _ = setup
    a.save()
    a.open_map(goblin)  # neue leere Szene, damit nichts ungespeichert ist
    offered = []
    a.dm_window.ask_scene_for_map = lambda names: offered.append(names) or names[0]
    a.open_map_interactive(goblin)
    assert offered == [["Hinterhalt"]]
    assert a.scene_name == "Hinterhalt"
    assert len(a.scene.tokens) == 1
    assert a.player_renderer.covered and a.player_renderer.items == {}  # gesperrt (E-042)


def test_open_map_new_scene_choice(setup):
    a, goblin, _, _ = setup
    a.save()
    a.dm_window.ask_scene_for_map = lambda names: NEW_SCENE
    a.open_map_interactive(goblin)
    assert a.scene_name is None and a.scene.tokens == {}


def test_open_map_cancel_keeps_current(setup):
    a, goblin, _, _ = setup
    a.save()
    old = a.scene
    a.dm_window.ask_scene_for_map = lambda names: None
    a.open_map_interactive(goblin)
    assert a.scene is old


def test_open_map_without_scenes_asks_nothing(setup):
    a, _, other, _ = setup
    a.dm_window.ask_scene_for_map = lambda names: pytest.fail("darf nicht fragen")
    a.open_map_interactive(other)
    assert a.map_path == other


# --- Programmstart ---


def test_start_offers_scenes_for_start_map(setup):
    a, goblin, _, base = setup
    a.save()
    restarted = App(goblin, base_dir=base)
    restarted.dm_window.ask_scene_for_map = lambda names: names[0]
    restarted.offer_start_choices()
    assert restarted.scene_name == "Hinterhalt"
    assert restarted.player_renderer.covered
    restarted.player_window.close()


def test_start_unsaved_backup_comes_first_and_alone(setup):
    a, goblin, _, base = setup
    a.save()
    a.open_map(goblin)
    a.scene.set_grid(Grid(0, 0, 50))
    a.autosave_tick()  # Sicherung einer ungespeicherten Szene
    restarted = App(goblin, base_dir=base)
    restarted.dm_window.ask_restore = lambda when, name: True
    restarted.dm_window.ask_scene_for_map = lambda names: pytest.fail("zweites Angebot")
    restarted.offer_start_choices()
    assert restarted.scene_name is None and restarted.scene.grid is not None
    restarted.player_window.close()


def test_start_backup_declined_then_scenes_offered(setup):
    a, goblin, _, base = setup
    a.save()
    a.open_map(goblin)
    a.scene.set_grid(Grid(0, 0, 50))
    a.autosave_tick()
    restarted = App(goblin, base_dir=base)
    restarted.dm_window.ask_restore = lambda when, name: False
    offered = []
    restarted.dm_window.ask_scene_for_map = lambda names: offered.append(names) or NEW_SCENE
    restarted.offer_start_choices()
    assert offered == [["Hinterhalt"]]
    assert restarted.scene_name is None
    restarted.player_window.close()


def test_dialog_preselects_newest_scene(setup, monkeypatch):
    import dnd_tool.ui_dm.window as w

    a, _, _, _ = setup
    seen = {}

    def fake_get_item(parent, title, label, items, current, editable):
        seen.update(items=items, current=current)
        return items[current], True

    monkeypatch.setattr(w.QInputDialog, "getItem", fake_get_item)
    assert a.dm_window.ask_scene_for_map(["Neu", "Alt"]) == "Neu"
    assert seen["items"][0].startswith("Neu beginnen") and seen["current"] == 1
    monkeypatch.setattr(
        w.QInputDialog, "getItem", lambda *args: ("Neu beginnen (leere Szene)", True)
    )
    assert a.dm_window.ask_scene_for_map(["Neu"]) == NEW_SCENE
    monkeypatch.setattr(w.QInputDialog, "getItem", lambda *args: ("", False))
    assert a.dm_window.ask_scene_for_map(["Neu"]) is None


# --- Nachtrag K7: Hinweis bei gesperrter Szene ---


def test_locked_scene_highlights_release_button_and_hints(setup):
    from dnd_tool.ui_dm.window import LOCKED_HINT

    a, goblin, _, _ = setup
    a.save()
    a.load("Hinterhalt")
    win = a.dm_window
    button = win.toolbar.widgetForAction(win.action_release)
    assert "background-color" in button.styleSheet()
    a.scene.cover_all()
    a.scene.reveal_all()  # Aufdecken in gesperrter Szene
    assert win.statusBar().currentMessage() == LOCKED_HINT
    assert a.player_renderer.covered  # Sperre bleibt
    win.action_release.trigger()
    assert button.styleSheet() == ""
    win.statusBar().clearMessage()
    a.scene.cover_all()
    a.scene.reveal_all()
    assert win.statusBar().currentMessage() != LOCKED_HINT


def test_new_map_not_highlighted(setup):
    a, goblin, _, _ = setup
    a.open_map(goblin)
    button = a.dm_window.toolbar.widgetForAction(a.dm_window.action_release)
    assert button.styleSheet() == ""
