"""Tests zu Plan 56 (E-168): Datenordner hinter einer Verknüpfung (Junction) nach OneDrive.

Pfade im Projekt bleiben relativ, auch wenn ``assets`` oder ``szenen`` auf einen Ordner
außerhalb zeigen. Probe vorab: ``Path.resolve()`` folgt einer Junction bis an ihr Ziel.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.library import TokenLibrary, TokenTemplate  # noqa: E402
from dnd_tool.core.scene import Scene  # noqa: E402
from dnd_tool.storage.backup import project_files  # noqa: E402
from dnd_tool.storage.library import library_text, load_library, save_library  # noqa: E402
from dnd_tool.storage.scene_file import (  # noqa: E402
    load_scene,
    map_reference,
    project_relative,
    save_scene,
)
from test_backup import make_project  # noqa: E402

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Junctions nur unter Windows")


def junction(link: Path, target: Path) -> None:
    subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(link), str(target)], check=True, capture_output=True
    )
    assert link.is_junction()


def png(path: Path, color: str = "gray") -> bytes:
    image = QImage(40, 30, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(str(path))
    return path.read_bytes()


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def linked(tmp_path, qapp):
    """Projekt, dessen assets und szenen auf einen Ordner "OneDrive" außerhalb zeigen."""
    project = tmp_path / "dnd-tool"
    project.mkdir()
    onedrive = tmp_path / "OneDrive" / "dnd-daten"
    for name in ("assets", "szenen"):
        (onedrive / name).mkdir(parents=True)
        junction(project / name, onedrive / name)
    png(project / "assets" / "Chapter 1" / "karte.png")
    png(project / "assets" / "tokens" / "goblin.png", "green")
    return project, onedrive


# --- Hilfsweg ---


def test_project_relative_through_junction(linked):
    project, onedrive = linked
    map_path = project / "assets" / "Chapter 1" / "karte.png"
    assert map_path.resolve().is_relative_to(onedrive)  # die Falle aus der Probe
    assert project_relative(map_path, project) == Path("assets/Chapter 1/karte.png")
    assert map_reference(map_path, project) == "assets/Chapter 1/karte.png"


def test_project_relative_plain_and_outside(tmp_path):
    project = tmp_path / "p"
    (project / "assets").mkdir(parents=True)
    assert project_relative(project / "assets" / "x.png", project) == Path("assets/x.png")
    assert project_relative(project / "assets" / ".." / "a.png", project) == Path("a.png")
    assert project_relative(tmp_path / "anders" / "x.png", project) is None
    assert map_reference(tmp_path / "anders" / "x.png", project) == (
        (tmp_path / "anders" / "x.png").resolve().as_posix()
    )


def test_link_from_outside_into_project_still_relative(tmp_path):
    """Wie bisher: Ein Pfad über eine Verknüpfung ins Projekt gilt als im Projekt."""
    project = tmp_path / "p"
    (project / "assets").mkdir(parents=True)
    junction(tmp_path / "weg", project / "assets")
    assert project_relative(tmp_path / "weg" / "x.png", project) == Path("assets/x.png")


# --- Szene ---


def test_scene_saved_relative_and_found_on_other_device(linked, tmp_path):
    project, onedrive = linked
    map_path = project / "assets" / "Chapter 1" / "karte.png"
    image = project / "assets" / "tokens" / "goblin.png"
    data = image.read_bytes()
    scene = Scene(40, 30)
    token = scene.create_token(10, 10, "#d03030")
    scene.set_token_image(token.id, image.as_posix(), data)
    file = project / "szenen" / "probe" / "scene.json"
    save_scene(scene, map_path, file, project)
    text = (onedrive / "szenen" / "probe" / "scene.json").read_text(encoding="utf-8")
    assert "OneDrive" not in text
    stored = json.loads(text)
    assert stored["map"]["path"] == "assets/Chapter 1/karte.png"
    assert '"path": "assets/tokens/goblin.png"' in text
    # Anderes Gerät: dieselben Daten an anderem Ort, Verknüpfungen neu gesetzt
    other = tmp_path / "Benutzer2" / "OneDrive" / "dnd-daten"
    shutil.copytree(onedrive, other)
    for name in ("assets", "szenen"):
        os.rmdir(project / name)  # entfernt nur die Verknüpfung
        junction(project / name, other / name)
    loaded = load_scene(project / "szenen" / "probe" / "scene.json", project)
    assert loaded.map_path.is_file()
    assert project_relative(loaded.map_path, project) == Path("assets/Chapter 1/karte.png")
    loaded_token = next(iter(loaded.scene.tokens.values()))
    assert loaded_token.image_path == (project / "assets" / "tokens" / "goblin.png").as_posix()
    assert loaded.scene.image_data(loaded_token) == data
    # Wieder speichern bleibt relativ
    save_scene(loaded.scene, loaded.map_path, file, project)
    assert "Benutzer2" not in file.read_text(encoding="utf-8")


# --- Token-Bibliothek ---


def test_library_image_stays_relative(linked):
    project, _ = linked
    image = project / "assets" / "tokens" / "goblin.png"
    sha = hashlib.sha256(image.read_bytes()).hexdigest()
    library = TokenLibrary()
    library.put(TokenTemplate("Goblin", 1.0, "#30a030", False, image.as_posix(), sha))
    assert '"path": "assets/tokens/goblin.png"' in library_text(library, project)
    file = project / "bibliothek.json"
    save_library(file, library, project)
    loaded = load_library(file, project)
    template = loaded.templates()[0]
    assert template.image_path == image.as_posix()
    assert '"path": "assets/tokens/goblin.png"' in library_text(loaded, project)


# --- App: Bild wählen und Hinweis "außerhalb" ---


def test_app_token_image_behind_junction_no_outside_hint(linked, monkeypatch):
    project, _ = linked
    (project / "einstellungen").mkdir()
    app = App(project / "assets" / "Chapter 1" / "karte.png", base_dir=project)
    try:
        token = app.scene.create_token(10, 10, "#d03030")
        image = project / "assets" / "tokens" / "goblin.png"
        monkeypatch.setattr(app.dm_window, "ask_token_image", lambda folder: image)
        app.choose_token_image(token.id)
        assert app.scene.tokens[token.id].image_path == image.as_posix()
        assert "außerhalb" not in app.dm_window.statusBar().currentMessage()
        assert app._inside_project(image.as_posix())
    finally:
        app.autosave_timer.stop()
        app.player_window.close()
        app.dm_window.hide()  # close() fragt nach ungespeicherten Änderungen (modal)


# --- Sicherung ---


def test_backup_includes_files_behind_junction(linked):
    project, _ = linked
    (project / "szenen" / "probe").mkdir()
    (project / "szenen" / "probe" / "scene.json").write_text("{}", encoding="utf-8")
    files = {p.as_posix() for p in project_files(project)}
    assert "szenen/probe/scene.json" in files


def test_backup_unchanged_without_junction(tmp_path):
    project = make_project(tmp_path)
    files = {p.as_posix() for p in project_files(project)}
    assert "szenen/probe/scene.json" in files
