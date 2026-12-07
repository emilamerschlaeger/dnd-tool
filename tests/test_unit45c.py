"""Tests für Plan 45c (Analyse 2026-11, Paket 1c): Bibliotheken. B-28 fremde Token-Farbe
(E-163), B-29 Vorlagennamen mit lower (E-164), B-30 Namen als reiner Text in Rückfragen."""

import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import Qt, QTimer  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.library import TokenLibrary, TokenTemplate, template_from_token  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.storage.library import library_file, save_library, token_library_file  # noqa: E402
from dnd_tool.storage.scene_file import DEFAULT_TOKEN_COLOR, load_scene, save_scene  # noqa: E402
from dnd_tool.ui_dm.messages import ask_yes_no, show_message  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


# --- B-28: fremde Token-Farbe ---


def scene_with_color(tmp_path: Path, color: str) -> Path:
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.add_token(Token("t1", 75, 75, "#ff0000", True, 50))
    map_path = tmp_path / "karte.png"
    map_path.write_bytes(b"x")
    file = tmp_path / "szene.json"
    save_scene(scene, map_path, file, tmp_path)
    data = json.loads(file.read_text(encoding="utf-8"))
    data["tokens"][0]["color"] = color
    file.write_text(json.dumps(data), encoding="utf-8")
    return file


@pytest.mark.parametrize("color", ["red", "#ff00", "#gggggg", "", "#ff0000 "])
def test_b28_foreign_color_replaced_with_warning(tmp_path, color):
    loaded = load_scene(scene_with_color(tmp_path, color), tmp_path)
    assert loaded.scene.tokens["t1"].color == DEFAULT_TOKEN_COLOR
    assert any("unbekannte Farbe" in w for w in loaded.warnings)


@pytest.mark.parametrize("color", ["#ff0000", "#A0b0C0"])
def test_b28_valid_color_kept(tmp_path, color):
    loaded = load_scene(scene_with_color(tmp_path, color), tmp_path)
    assert loaded.scene.tokens["t1"].color == color
    assert not any("unbekannte Farbe" in w for w in loaded.warnings)


def test_b28_template_from_loaded_token_keeps_library_usable(tmp_path):
    """Folge vorher: Die Vorlage aus dem Token sperrte beim nächsten Start die Bibliothek."""
    token = load_scene(scene_with_color(tmp_path, "red"), tmp_path).scene.tokens["t1"]
    library = TokenLibrary([template_from_token("Goblin", token)])
    save_library(library_file(tmp_path), library, tmp_path)
    reopened = token_library_file(tmp_path)  # wie beim nächsten Start
    assert reopened.error is None
    assert reopened.content.get("Goblin").color == DEFAULT_TOKEN_COLOR


# --- B-29: lower statt casefold ---


def template(name: str) -> TokenTemplate:
    return TokenTemplate(name, 1.0, "#ff0000", True)


def test_b29_sharp_s_and_ss_are_different_names():
    library = TokenLibrary([template("Maße"), template("Masse")])
    assert len(library) == 2
    assert library.get("Maße").name == "Maße"
    assert library.get("Masse").name == "Masse"


def test_b29_case_still_ignored():
    library = TokenLibrary([template("Goblin")])
    assert library.get("GOBLIN").name == "Goblin"
    library.put(template("goblin"))
    assert len(library) == 1


# --- B-30: Namen als reiner Text ---


def run_modal(action, inspect):
    """Öffnet einen modalen Dialog, prüft ihn per Timer und schließt ihn mit echtem Esc."""
    seen = {}

    def check():
        box = QApplication.activeModalWidget()
        assert isinstance(box, QMessageBox)
        seen.update(inspect(box))
        QTest.keyClick(box, Qt.Key.Key_Escape)  # echte Taste

    QTimer.singleShot(0, check)
    result = action()
    return result, seen


def plain(box):
    return {"format": box.textFormat(), "text": box.text()}


NAME = "<b>Fett</b> & <i>x</i>"


def test_b30_question_shows_name_as_plain_text(qapp):
    result, seen = run_modal(lambda: ask_yes_no(None, "Titel", f"Vorlage „{NAME}“ löschen?"), plain)
    assert seen["format"] == Qt.TextFormat.PlainText
    assert NAME in seen["text"]
    assert result is False  # Esc heißt Nein


def test_b30_message_shows_name_as_plain_text(qapp):
    _, seen = run_modal(lambda: show_message(None, "Titel", f"Szene {NAME} fehlt."), plain)
    assert seen["format"] == Qt.TextFormat.PlainText


@pytest.mark.parametrize(
    ("module", "cls", "method"),
    [
        ("dnd_tool.ui_dm.library_dialog", "LibraryDialog", "confirm_delete"),
        ("dnd_tool.ui_dm.light_library_dialog", "LightLibraryDialog", "confirm_delete"),
        ("dnd_tool.ui_dm.window", "DmWindow", "confirm_replace_template"),
        ("dnd_tool.ui_dm.window", "DmWindow", "confirm_replace_light_template"),
        ("dnd_tool.ui_dm.window", "DmWindow", "confirm_overwrite"),
    ],
)
def test_b30_real_questions_plain(qapp, module, cls, method):
    """Die echten Rückfragen mit Namen (ohne Elternfenster aufgerufen): reiner Text, Esc
    heißt Nein."""
    import importlib

    function = getattr(getattr(importlib.import_module(module), cls), method)
    result, seen = run_modal(lambda: function(None, NAME), plain)
    assert seen["format"] == Qt.TextFormat.PlainText
    assert NAME in seen["text"]
    assert result is False
