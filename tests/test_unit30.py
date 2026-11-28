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
    # Für jede Test-App, auch ohne Fixture (N7 nach 34). Tests, die eine Meldung erwarten,
    # ersetzen show_error selbst
    a.dm_window.show_error = unexpected_error
    return a


def unexpected_error(title: str, message: str) -> None:
    """Nicht abgefangene Meldung: sofort rot statt modaler Dialog, an dem der Test hängt
    (Sabotage-Lauf 34a, test_replace_asks_and_no_keeps_old hing 35 min)."""
    raise AssertionError(f"Unerwartete Meldung „{title}“: {message}")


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
        '{"format": 1, "templates": [{"name": "A", "size_cells": 1.0, "color": "#ffffff"}]}',
        '{"format": 1, "templates": [{"name": "A", "size_cells": 7, "color": "#ffffff",'
        ' "visible_to_players": true}]}',
        '{"format": 1, "templates": ['
        '{"name": "A", "size_cells": 1, "color": "#ffffff", "visible_to_players": true},'
        '{"name": "a", "size_cells": 1, "color": "#ffffff", "visible_to_players": true}]}',
        '{"format": 1, "templates": [{"name": "A", "size_cells": 1, "color": "rot",'
        ' "visible_to_players": true}]}',
    ],
    ids=["json", "format", "liste", "sichtbar", "groesse", "doppelt", "farbe"],
)
def test_broken_file_raises(tmp_path, text):
    """Jeder Fall nur mit einem einzigen Fehler (gültige Farbe #ffffff sonst, N6 nach 30)."""
    file = library_file(tmp_path)
    file.parent.mkdir(parents=True)
    file.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        load_library(file, tmp_path)


# --- App ---


def close(a: App) -> None:
    a.player_window.close()
    a.dm_window.hide()


def test_save_insert_and_restart(qapp, tmp_path, monkeypatch):
    a = make_app(tmp_path)
    try:  # Fenster auch bei Fehlschlag schließen (T8 nach 30)
        data = png(tmp_path / "assets" / "tokens" / "goblin.png")
        token = a.scene.create_token(100, 100, BLUE, 2.0)
        a.scene.set_token_image(
            token.id, (tmp_path / "assets/tokens/goblin.png").resolve().as_posix(), data
        )
        a.scene.set_visibility(token.id, True)
        monkeypatch.setattr(a.dm_window, "ask_template_name", lambda suggestion: "Goblin")
        a.save_template(token.id)
        assert library_file(tmp_path).is_file() and a.library.names() == ["Goblin"]
        assert "für Spieler sichtbar" in a.dm_window.statusBar().currentMessage()  # M1
        a.scene.mark_saved()
        assert not a.scene.has_unsaved_changes
        a.insert_template("Goblin", 300, 200)
        new = max(a.scene.tokens.values(), key=lambda t: int(t.id[1:]))
        assert (new.size_cells, new.color, new.visible_to_players) == (2.0, BLUE, True)
        assert a.scene.image_data(new) == data
        assert a.scene.has_unsaved_changes  # T5 nach 30
    finally:
        close(a)
    b = make_app(tmp_path)  # Neustart: Bibliothek bleibt
    try:
        assert b.library.names() == ["Goblin"] and b.library_error is None
    finally:
        close(b)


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
        locked = a.library_error
        assert a.rename_template("x", "y") == locked
        assert a.remove_template("x") == locked
        # zweite Sicherung selbst geprüft: Abbruch an der Sperre, nicht erst am Vergleich
        # der Prüfsumme (M3), die Meldung bleibt die ursprüngliche
        assert a._write_library() == locked and a.library_error == locked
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


# --- Nach der Prüfung nach dem Bau (H1, M2, M3, N1, N2, N3, N4) ---


def test_write_error_keeps_memory_and_file_in_step(app, monkeypatch):
    """H1, T1: Schlägt das Schreiben fehl, Meldung, und Menü und Datei bleiben gleich."""
    app.library.put(TokenTemplate("Goblin", 1.0, RED, True))
    assert app._write_library() is None
    before = library_file(app.base_dir).read_bytes()
    import dnd_tool.storage.library as storage

    def failing(file, text):
        raise ValueError("Speichern fehlgeschlagen (vorlagen.json): Datei gesperrt")

    monkeypatch.setattr(storage, "atomic_write_text", failing)
    errors = []
    monkeypatch.setattr(app.dm_window, "show_error", lambda t, m: errors.append(m))
    token = app.scene.create_token(100, 100, BLUE)
    monkeypatch.setattr(app.dm_window, "ask_template_name", lambda s: "Ork")
    app.save_template(token.id)
    assert errors and "nicht gespeichert" in errors[0]
    assert app.library.names() == ["Goblin"]  # nicht im Menü
    assert app.rename_template("Goblin", "Kobold") is not None
    assert app.remove_template("Goblin") is not None
    assert app.library.names() == ["Goblin"]
    assert library_file(app.base_dir).read_bytes() == before
    assert app.library_error is None  # ein Schreibfehler sperrt nicht


def test_dialog_refreshes_after_write_error(app, monkeypatch):
    app.library.put(TokenTemplate("Goblin", 1.0, RED, True))
    import dnd_tool.storage.library as storage

    monkeypatch.setattr(
        storage, "atomic_write_text", lambda f, t: (_ for _ in ()).throw(ValueError("weg"))
    )
    dialog = LibraryDialog(
        app.dm_window, lambda: app.library.names(), app.rename_template, app.remove_template
    )
    problems = []
    monkeypatch.setattr(dialog, "show_problem", problems.append)
    monkeypatch.setattr(dialog, "ask_new_name", lambda current: "Kobold")
    dialog.rename_selected()
    monkeypatch.setattr(dialog, "confirm_delete", lambda name: True)
    dialog.delete_selected()
    assert len(problems) == 2
    assert [dialog.list.item(i).text() for i in range(dialog.list.count())] == ["Goblin"]


def test_read_error_locks_instead_of_empty(qapp, tmp_path, monkeypatch):
    """M2, T7: Ist die Datei da, aber nicht lesbar, wird gesperrt, nie "leer" angenommen.
    Das Kartenmenü zeigt die Sperre (N4)."""
    file = library_file(tmp_path)
    save_library(file, TokenLibrary([TokenTemplate("Goblin", 1.0, RED, True)]), tmp_path)
    before = file.read_bytes()
    original = Path.read_bytes

    def denied(self):
        if self.name == "vorlagen.json":
            raise PermissionError("Zugriff verweigert")
        return original(self)

    monkeypatch.setattr(Path, "read_bytes", denied)
    a = make_app(tmp_path)
    try:
        assert a.library_error and len(a.library) == 0
        entries = menu_actions(a.dm_window.map_menu(100, 100))
        assert "Aus Token-Bibliothek" not in entries
        assert not entries["Token-Bibliothek gesperrt (Datei fehlerhaft)"].isEnabled()
        monkeypatch.setattr(Path, "read_bytes", original)
        assert a._write_library() == a.library_error
        assert file.read_bytes() == before
    finally:
        close(a)


def test_external_change_locks_instead_of_overwriting(qapp, tmp_path, monkeypatch):
    """M3: Ein zweites Programmfenster oder eine Änderung von Hand wird nie überschrieben."""
    a = make_app(tmp_path)
    try:
        a.library.put(TokenTemplate("Goblin", 1.0, RED, True))
        assert a._write_library() is None
        other = TokenLibrary([TokenTemplate("Ork", 1.0, BLUE, True)])
        save_library(library_file(tmp_path), other, tmp_path)  # anderes Fenster schreibt
        outside = library_file(tmp_path).read_bytes()
        errors = []
        monkeypatch.setattr(a.dm_window, "show_error", lambda t, m: errors.append(m))
        monkeypatch.setattr(a.dm_window, "ask_template_name", lambda s: "Kobold")
        a.save_template(a.scene.create_token(100, 100, RED).id)
        assert errors and "außerhalb" in errors[0] and a.library_error
        assert library_file(tmp_path).read_bytes() == outside
    finally:
        close(a)


def test_missing_file_created_without_lock(app):
    """Gegenstück zu M3: Fehlte die Datei beim Laden, darf das erste Speichern sie anlegen."""
    assert not library_file(app.base_dir).exists()
    app.library.put(TokenTemplate("Goblin", 1.0, RED, True))
    assert app._write_library() is None and app.library_error is None


def test_changed_image_hint_and_new_checksum(app):
    """N2, T2: geänderte Bilddatei: Hinweis, Token bekommt die neue Prüfsumme, die Vorlage
    behält die alte, bis sie neu gespeichert wird."""
    file = app.base_dir / "assets" / "tokens" / "g.png"
    old = png(file, "red")
    path = file.resolve().as_posix()
    import hashlib

    app.library.put(TokenTemplate("G", 1.0, RED, True, path, hashlib.sha256(old).hexdigest()))
    new = png(file, "blue")
    app.insert_template("G", 100, 100)
    token = max(app.scene.tokens.values(), key=lambda t: int(t.id[1:]))
    assert "geändert" in app.dm_window.statusBar().currentMessage()
    assert token.image_sha256 == hashlib.sha256(new).hexdigest()
    assert app.library.get("G").image_sha256 == hashlib.sha256(old).hexdigest()


def test_image_outside_project_roundtrip_and_hint(qapp, tmp_path_factory, monkeypatch):
    """N3, T4: Bild außerhalb des Projektordners: absoluter Pfad, Hinweis "nicht im Backup"."""
    base = tmp_path_factory.mktemp("projekt")
    outside = tmp_path_factory.mktemp("woanders") / "w.png"
    data = png(outside)
    a = make_app(base)
    try:
        token = a.scene.create_token(100, 100, RED)
        a.scene.set_token_image(token.id, outside.resolve().as_posix(), data)
        monkeypatch.setattr(a.dm_window, "ask_template_name", lambda s: "Fremd")
        a.save_template(token.id)
        assert "nicht im Backup" in a.dm_window.statusBar().currentMessage()
        stored = json.loads(library_file(base).read_text(encoding="utf-8"))
        assert Path(stored["templates"][0]["image"]["path"]).is_absolute()
        loaded = load_library(library_file(base), base)
        assert loaded.get("Fremd").image_path == outside.resolve().as_posix()
    finally:
        close(a)


def test_insert_notifies_once():
    """N1: ein Einsetzen, eine Benachrichtigung (wie Duplizieren)."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    calls = []
    scene.subscribe(lambda: calls.append(1))
    template = TokenTemplate("G", 2.0, BLUE, True, "C:/x/g.png", None)
    scene.create_from_template(100, 100, template, b"bild")
    assert len(calls) == 1


# --- Menüs und Dialog ---


def test_map_menu_from_library(app, monkeypatch):
    menu = app.dm_window.map_menu(100, 100)
    entries = menu_actions(menu)
    assert not entries["Aus Token-Bibliothek"].isEnabled()
    # 34c (E-129): Verwalten ganz unten in "Token hier anlegen"
    create = menu_actions(entries["Token hier anlegen"])
    assert not create["Token-Bibliothek verwalten …"].isEnabled()
    assert [a.text() for a in entries["Token hier anlegen"].actions()][-2:] == [
        "",
        "Token-Bibliothek verwalten …",
    ]
    app.library.put(TokenTemplate("Ork", 1.0, BLUE, True))
    app.library.put(TokenTemplate("Goblin", 1.0, RED, False))
    menu = app.dm_window.map_menu(100, 100)
    entries = menu_actions(menu)
    library = entries["Aus Token-Bibliothek"]
    # Sichtbar eingesetzte Vorlagen gekennzeichnet (M1 nach 30, bewusst geändert)
    labels = [a.text() for a in library.actions()]
    assert library.isEnabled() and labels == ["Goblin", "Ork (sichtbar)"]
    before = len(app.scene.tokens)
    library.actions()[1].trigger()
    assert len(app.scene.tokens) == before + 1
    assert max(app.scene.tokens.values(), key=lambda t: int(t.id[1:])).color == BLUE
    called = []
    monkeypatch.setattr(app.dm_window, "manage_library", lambda *a: called.append(a))
    create = menu_actions(entries["Token hier anlegen"])
    assert create["Token-Bibliothek verwalten …"].isEnabled()
    create["Token-Bibliothek verwalten …"].trigger()
    assert len(called) == 1


def test_token_menu_has_save_entry(app, monkeypatch):
    token = app.scene.create_token(100, 100, RED)
    entries = menu_actions(app.dm_window.token_menu(token.id))
    assert entries["In Token-Bibliothek speichern …"].isEnabled()
    monkeypatch.setattr(app.dm_window, "ask_template_name", lambda s: "Rote Wache")
    entries["In Token-Bibliothek speichern …"].trigger()
    assert app.library.names() == ["Rote Wache"]


def test_no_grid_no_library_entries(app):
    app.scene.set_grid(None)
    entries = menu_actions(app.dm_window.map_menu(100, 100))
    assert "Aus Token-Bibliothek" not in entries
    assert "Token-Bibliothek verwalten …" not in entries  # T6 nach 30
    assert "Token hier anlegen" not in entries  # 34c: Verwalten steckt dort


def test_ampersand_in_name_shown_literally(app):
    """N5 nach 30: "&" wäre im Menü ein Kürzelzeichen."""
    app.library.put(TokenTemplate("Tom & Jerry", 1.0, RED, False))
    library = menu_actions(app.dm_window.map_menu(100, 100))["Aus Token-Bibliothek"]
    action = library.actions()[0]
    assert action.text() == "Tom && Jerry"
    before = len(app.scene.tokens)
    action.trigger()
    assert len(app.scene.tokens) == before + 1


def test_library_dialog_rename_delete(app, monkeypatch):
    app.library.put(TokenTemplate("Goblin", 1.0, RED, True))
    app.library.put(TokenTemplate("Ork", 1.0, BLUE, True))
    # Namen vom aktuellen Stand holen wie die App: Schreiben ersetzt das Objekt (H1 nach 30)
    dialog = LibraryDialog(
        app.dm_window, lambda: app.library.names(), app.rename_template, app.remove_template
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
    assert len(snapshot.tokens) == 1  # das Token ist bei den Spielern
    assert snapshot.tokens[0].image == data  # mit Bild, nur Name und Pfad nicht (T3)
    assert "SECRET" not in repr(snapshot)  # das ganze Spielerbild (T3 nach 30)
    assert "SECRET" in app.dm_window.statusBar().currentMessage()  # nur beim DM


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
