"""Tests für Einheit 30: Token-Bibliothek (T4)."""

import ast
import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.library import (  # noqa: E402
    NAME_MAX,
    TokenLibrary,
    TokenTemplate,
    clean_name,
    template_from_token,
)
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import TOKEN_COLORS, Scene  # noqa: E402
from dnd_tool.storage.library import library_file, load_library, save_library  # noqa: E402
from dnd_tool.ui_dm.library_dialog import LibraryDialog  # noqa: E402

CELL = 50
SRC = Path(__file__).resolve().parents[1] / "src" / "dnd_tool"
RED, BLUE = TOKEN_COLORS["Rot"], TOKEN_COLORS["Blau"]


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def png(path: Path, color: str = "red") -> bytes:
    image = QImage(20, 20, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(str(path))
    return path.read_bytes()


def make_app(base: Path) -> App:
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = base / "karte.png"
    if not path.exists():
        image.save(str(path))
    a = App(path, base_dir=base)
    a.scene.set_grid(Grid(0, 0, CELL))
    a.dm_window.refresh_actions()
    return a


@pytest.fixture
def app(qapp, tmp_path):
    a = make_app(tmp_path)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def menu_actions(menu) -> dict:
    out = {}
    for action in menu.actions():
        if action.menu() is not None:
            out[action.text()] = action.menu()
        elif action.text():
            out[action.text()] = action
    return out


# --- core ---


def test_clean_name():
    assert clean_name("  Goblin   Bogen ") == "Goblin Bogen"
    with pytest.raises(ValueError):
        clean_name("   ")
    with pytest.raises(ValueError):
        clean_name("x" * (NAME_MAX + 1))


def test_library_names_replace_rename_remove():
    lib = TokenLibrary()
    lib.put(TokenTemplate("goblin", 1.0, RED, False))
    lib.put(TokenTemplate("Ork", 2.0, BLUE, True))
    lib.put(TokenTemplate("Goblin", 0.5, BLUE, True))  # gleicher Name, anders geschrieben
    assert lib.names() == ["Goblin", "Ork"]
    assert lib.get("GOBLIN").size_cells == 0.5
    with pytest.raises(ValueError):
        lib.rename("Goblin", "ork")
    lib.rename("Goblin", "goblin")  # nur Schreibweise
    assert lib.names() == ["goblin", "Ork"]
    lib.rename("goblin", " Kobold ")
    assert lib.names() == ["Kobold", "Ork"] and lib.get("kobold").color == BLUE
    lib.remove("ork")
    assert lib.names() == ["Kobold"]
    with pytest.raises(ValueError):
        lib.put(TokenTemplate("Riese", 5.0, RED, True))  # unbekannte Größe


def test_template_has_no_notes_and_no_player_figure():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    token = scene.create_token(100, 100, RED, 2.0)
    scene.set_token_notes(token.id, "Geheime Taktik")
    token.gives_vision = True
    template = template_from_token("Wache", token)
    assert not hasattr(template, "notes") and not hasattr(template, "gives_vision")
    new = scene.create_from_template(300, 200, template, None)
    assert new.notes == "" and not new.gives_vision
    assert (new.size_cells, new.color) == (2.0, RED)


@pytest.mark.parametrize("visible", [True, False])
def test_create_from_template_snaps_and_sets_fields(visible, tmp_path):
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    data = png(tmp_path / "g.png")
    path = (tmp_path / "g.png").resolve().as_posix()
    template = TokenTemplate("Goblin", 1.0, BLUE, visible, path, None)
    token = scene.create_from_template(112, 87, template, data)
    assert (token.x, token.y) == scene.snapped(112, 87, 1.0)
    assert token.visible_to_players is visible
    assert token.image_path == path and scene.image_data(token) == data


def test_create_from_template_missing_image_keeps_reference():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    template = TokenTemplate("Goblin", 1.0, BLUE, True, "C:/fehlt/g.png", "ab" * 32)
    token = scene.create_from_template(100, 100, template, None)
    assert token.image_path == "C:/fehlt/g.png" and token.image_sha256 == "ab" * 32
    assert scene.image_data(token) is None


# --- storage ---


def test_save_load_roundtrip_with_relative_image(tmp_path):
    png(tmp_path / "assets" / "tokens" / "g.png")
    path = (tmp_path / "assets" / "tokens" / "g.png").resolve().as_posix()
    lib = TokenLibrary(
        [
            TokenTemplate("Goblin", 1.0, BLUE, True, path, "cd" * 32),
            TokenTemplate("Ork", 2.0, RED, False),
        ]
    )
    file = library_file(tmp_path)
    save_library(file, lib, tmp_path)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["templates"][0]["image"]["path"] == "assets/tokens/g.png"  # relativ
    loaded = load_library(file, tmp_path)
    assert loaded.templates() == lib.templates()


def test_missing_file_is_empty_library(tmp_path):
    assert len(load_library(library_file(tmp_path), tmp_path)) == 0


@pytest.mark.parametrize(
    "text",
    [
        "{kaputt",
        '{"format": 2, "templates": []}',
        '{"format": 1}',
        '{"format": 1, "templates": [{"name": "A", "size_cells": 1.0, "color": "#fff"}]}',
        '{"format": 1, "templates": [{"name": "A", "size_cells": 7, "color": "#f",'
        ' "visible_to_players": true}]}',
        '{"format": 1, "templates": ['
        '{"name": "A", "size_cells": 1, "color": "#f", "visible_to_players": true},'
        '{"name": "a", "size_cells": 1, "color": "#f", "visible_to_players": true}]}',
    ],
    ids=["json", "format", "liste", "sichtbar", "groesse", "doppelt"],
)
def test_broken_file_raises(tmp_path, text):
    file = library_file(tmp_path)
    file.parent.mkdir(parents=True)
    file.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        load_library(file, tmp_path)


# --- App ---


def test_save_insert_and_restart(qapp, tmp_path, monkeypatch):
    a = make_app(tmp_path)
    data = png(tmp_path / "assets" / "tokens" / "goblin.png")
    token = a.scene.create_token(100, 100, BLUE, 2.0)
    a.scene.set_token_image(
        token.id, (tmp_path / "assets/tokens/goblin.png").resolve().as_posix(), data
    )
    a.scene.set_visibility(token.id, True)
    monkeypatch.setattr(a.dm_window, "ask_template_name", lambda suggestion: "Goblin")
    a.save_template(token.id)
    assert library_file(tmp_path).is_file() and a.library.names() == ["Goblin"]
    a.insert_template("Goblin", 300, 200)
    new = max(a.scene.tokens.values(), key=lambda t: int(t.id[1:]))
    assert (new.size_cells, new.color, new.visible_to_players) == (2.0, BLUE, True)
    assert a.scene.image_data(new) == data
    a.player_window.close()
    a.dm_window.hide()
    b = make_app(tmp_path)  # Neustart: Bibliothek bleibt
    assert b.library.names() == ["Goblin"] and b.library_error is None
    b.player_window.close()
    b.dm_window.hide()


def test_replace_asks_and_no_keeps_old(app, monkeypatch):
    first = app.scene.create_token(100, 100, RED)
    second = app.scene.create_token(200, 100, BLUE, 2.0)
    monkeypatch.setattr(app.dm_window, "ask_template_name", lambda s: "Wache")
    app.save_template(first.id)
    asked = []
    monkeypatch.setattr(
        app.dm_window, "confirm_replace_template", lambda n: asked.append(n) or False
    )
    monkeypatch.setattr(app.dm_window, "ask_template_name", lambda s: "wache")
    app.save_template(second.id)
    assert asked == ["Wache"] and app.library.get("Wache").color == RED
    monkeypatch.setattr(app.dm_window, "confirm_replace_template", lambda n: True)
    app.save_template(second.id)
    assert app.library.get("Wache").color == BLUE


def test_cancel_and_invalid_name_change_nothing(app, monkeypatch):
    token = app.scene.create_token(100, 100, RED)
    errors = []
    monkeypatch.setattr(app.dm_window, "show_error", lambda t, m: errors.append(m))
    monkeypatch.setattr(app.dm_window, "ask_template_name", lambda s: None)
    app.save_template(token.id)
    monkeypatch.setattr(app.dm_window, "ask_template_name", lambda s: "   ")
    app.save_template(token.id)
    assert len(app.library) == 0 and len(errors) == 1
    assert not library_file(app.base_dir).exists()


def test_insert_missing_image_shows_color_circle(app, monkeypatch):
    path = (app.base_dir / "assets" / "tokens" / "weg.png").resolve().as_posix()
    app.library.put(TokenTemplate("Weg", 1.0, RED, True, path, "ef" * 32))
    app.insert_template("Weg", 100, 100)
    token = max(app.scene.tokens.values(), key=lambda t: int(t.id[1:]))
    assert token.image_path == path and app.scene.image_data(token) is None
    assert "Farbkreis" in app.dm_window.statusBar().currentMessage()


def test_broken_file_is_never_overwritten(qapp, tmp_path, monkeypatch):
    """Größtes Risiko des Plans: Eine beschädigte Bibliothek wird gesperrt, nie überschrieben."""
    file = library_file(tmp_path)
    file.parent.mkdir(parents=True)
    file.write_bytes(b'{"format": 1, "templates": [kaputt')
    before = file.read_bytes()
    a = make_app(tmp_path)
    try:
        assert a.library_error and "gesperrt" in a.library_error
        token = a.scene.create_token(100, 100, RED)
        errors = []
        monkeypatch.setattr(a.dm_window, "show_error", lambda t, m: errors.append(m))
        monkeypatch.setattr(a.dm_window, "ask_template_name", lambda s: "Goblin")
        a.save_template(token.id)
        a.manage_library()
        assert a.rename_template("x", "y") == a.library_error
        assert a.remove_template("x") == a.library_error
        assert a._write_library() == a.library_error  # zweite Sicherung selbst geprüft
        assert len(errors) == 2 and file.read_bytes() == before
    finally:
        a.player_window.close()
        a.dm_window.hide()


def test_rename_and_remove_write_file(app):
    app.library.put(TokenTemplate("Goblin", 1.0, RED, True))
    app.library.put(TokenTemplate("Ork", 1.0, BLUE, True))
    assert app.rename_template("Goblin", "Ork") is not None  # Name schon vergeben
    assert app.rename_template("Goblin", "Kobold") is None
    assert load_library(app.library_path, app.base_dir).names() == ["Kobold", "Ork"]
    assert app.remove_template("Ork") is None
    assert load_library(app.library_path, app.base_dir).names() == ["Kobold"]


# --- Menüs und Dialog ---


def test_map_menu_from_library(app, monkeypatch):
    menu = app.dm_window.map_menu(100, 100)
    entries = menu_actions(menu)
    assert not entries["Aus Bibliothek"].isEnabled()
    assert not entries["Bibliothek verwalten …"].isEnabled()
    app.library.put(TokenTemplate("Ork", 1.0, BLUE, True))
    app.library.put(TokenTemplate("Goblin", 1.0, RED, False))
    menu = app.dm_window.map_menu(100, 100)
    entries = menu_actions(menu)
    library = entries["Aus Bibliothek"]
    assert library.isEnabled() and [a.text() for a in library.actions()] == ["Goblin", "Ork"]
    before = len(app.scene.tokens)
    library.actions()[1].trigger()
    assert len(app.scene.tokens) == before + 1
    assert max(app.scene.tokens.values(), key=lambda t: int(t.id[1:])).color == BLUE
    called = []
    monkeypatch.setattr(app.dm_window, "manage_library", lambda *a: called.append(a))
    entries["Bibliothek verwalten …"].trigger()
    assert len(called) == 1


def test_token_menu_has_save_entry(app, monkeypatch):
    token = app.scene.create_token(100, 100, RED)
    entries = menu_actions(app.dm_window.token_menu(token.id))
    assert entries["In Bibliothek speichern …"].isEnabled()
    monkeypatch.setattr(app.dm_window, "ask_template_name", lambda s: "Rote Wache")
    entries["In Bibliothek speichern …"].trigger()
    assert app.library.names() == ["Rote Wache"]


def test_no_grid_no_library_entries(app):
    app.scene.set_grid(None)
    entries = menu_actions(app.dm_window.map_menu(100, 100))
    assert "Aus Bibliothek" not in entries


def test_library_dialog_rename_delete(app, monkeypatch):
    app.library.put(TokenTemplate("Goblin", 1.0, RED, True))
    app.library.put(TokenTemplate("Ork", 1.0, BLUE, True))
    dialog = LibraryDialog(
        app.dm_window, app.library.names, app.rename_template, app.remove_template
    )
    problems = []
    monkeypatch.setattr(dialog, "show_problem", problems.append)
    assert dialog.selected() == "Goblin"
    monkeypatch.setattr(dialog, "ask_new_name", lambda current: "Ork")
    dialog.rename_selected()
    assert problems and app.library.names() == ["Goblin", "Ork"]
    monkeypatch.setattr(dialog, "ask_new_name", lambda current: " Kobold ")
    dialog.rename_selected()
    assert app.library.names() == ["Kobold", "Ork"] and dialog.selected() == "Kobold"
    monkeypatch.setattr(dialog, "confirm_delete", lambda name: False)
    dialog.delete_selected()
    assert app.library.names() == ["Kobold", "Ork"]
    monkeypatch.setattr(dialog, "confirm_delete", lambda name: True)
    dialog.delete_selected()
    assert app.library.names() == ["Ork"]
    assert load_library(app.library_path, app.base_dir).names() == ["Ork"]


# --- Informationsschutz und Modulregeln ---


def test_template_name_never_reaches_players(app):
    secret = "SECRETNAME"
    data = png(app.base_dir / "assets" / "tokens" / "SECRETBILD.png")
    path = (app.base_dir / "assets/tokens/SECRETBILD.png").resolve().as_posix()
    app.library.put(TokenTemplate(secret, 1.0, RED, True, path, None))
    app.scene.reveal_all()
    app.scene.release_to_players()
    app.insert_template(secret, 100, 100)
    snapshot = project(app.scene)
    assert snapshot.tokens  # das Token ist bei den Spielern
    text = repr(snapshot.tokens) + repr(snapshot.fog.mask_width)
    assert "SECRET" not in text
    assert data  # Bild ist da, nur Name und Pfad nicht


@pytest.mark.parametrize("path", [SRC / "core" / "library.py", SRC / "storage" / "library.py"])
def test_modules_without_qt(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""]
        assert not any(n.startswith("PySide6") for n in names), path
