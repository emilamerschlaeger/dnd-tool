"""Tests für Einheit 35 (S1, E-131): Bibliotheken, Szenen und Anzeige-Profile in der
Sicherungsprüfung. Nur in Testordnern."""

import os
import time
import zipfile
from pathlib import Path

import pytest
from tests.test_backup import NOW, make_project

from dnd_tool.core.library import TokenLibrary, TokenTemplate
from dnd_tool.core.light_library import LightLibrary, LightTemplate
from dnd_tool.storage.backup import create_backup, verify_backup
from dnd_tool.storage.library import library_file, save_library
from dnd_tool.storage.light_library import light_library_path, write_light_library

TOKEN_REL = "bibliothek/vorlagen.json"
LIGHT_REL = "bibliothek/licht.json"


@pytest.fixture
def project(tmp_path):
    project = make_project(tmp_path)
    save_library(
        library_file(project),
        TokenLibrary([TokenTemplate("Goblin", 1.0, "#d03030", True)]),
        project,
    )
    write_light_library(
        light_library_path(project), LightLibrary([LightTemplate("Lagerfeuer", "fire", 20, 40)])
    )
    return project


def rewrite(path: Path, drop: set[str] = frozenset(), replace: dict[str, bytes] | None = None):
    """Sicherung neu schreiben, ohne die Dateien in ``drop`` und mit ersetzten Inhalten."""
    replace = replace or {}
    out = path.with_name("neu_" + path.name)
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(out, "w") as dst:
        for info in src.infolist():
            if info.filename in drop:
                continue
            dst.writestr(info, replace.get(info.filename, src.read(info.filename)))
    return out


def backup(project: Path, tmp_path: Path) -> Path:
    return create_backup(project, tmp_path / "ziel", NOW)


def test_complete_backup_has_no_problems(project, tmp_path):
    assert verify_backup(backup(project, tmp_path), project) == []


@pytest.mark.parametrize("missing", [TOKEN_REL, LIGHT_REL])
def test_missing_library_reported(project, tmp_path, missing):
    path = rewrite(backup(project, tmp_path), drop={missing})
    problems = verify_backup(path, project)
    assert problems == [f"Bibliothek fehlt in der Sicherung: {missing}"]


@pytest.mark.parametrize("broken", [TOKEN_REL, LIGHT_REL])
def test_broken_library_reported(project, tmp_path, broken):
    path = rewrite(backup(project, tmp_path), replace={broken: b'{"format": 1, "templ'})
    problems = verify_backup(path, project)
    assert len(problems) == 1
    assert problems[0].startswith(f"Bibliothek in der Sicherung nicht ladbar: {broken} (")


def test_project_without_libraries_no_problem(tmp_path):
    project = make_project(tmp_path)
    assert verify_backup(backup(project, tmp_path), project) == []


def test_library_changed_after_backup_no_alarm(project, tmp_path):
    """Kein Vergleich der Bytes: Bei offenem Tool ändert sich die Bibliothek nach dem
    Sichern, das ist kein Problem der Sicherung."""
    path = backup(project, tmp_path)
    write_light_library(light_library_path(project), LightLibrary())
    save_library(library_file(project), TokenLibrary(), project)
    assert verify_backup(path, project) == []


@pytest.mark.parametrize("missing", ["szenen/probe/scene.json", "einstellungen/anzeige.json"])
def test_missing_scene_or_profile_reported(project, tmp_path, missing):
    path = rewrite(backup(project, tmp_path), drop={missing})
    assert verify_backup(path, project) == [f"Fehlt in der Sicherung: {missing}"]


def test_autosave_and_unsaved_not_required(project, tmp_path):
    unsaved = project / "szenen" / "_ungespeichert"
    unsaved.mkdir()
    (unsaved / "autosave.json").write_text("{}", encoding="utf-8")
    path = backup(project, tmp_path)
    path = rewrite(path, drop={"szenen/probe/autosave.json", "szenen/_ungespeichert/autosave.json"})
    assert verify_backup(path, project) == []


def test_library_created_after_backup_not_required(tmp_path):
    """Eine Bibliothek, die erst nach der Sicherung entstanden ist, fehlt dort zu Recht."""
    project = make_project(tmp_path)
    path = backup(project, tmp_path)
    write_light_library(light_library_path(project), LightLibrary())
    future = time.time() + 60
    os.utime(light_library_path(project), (future, future))
    assert verify_backup(path, project) == []


def test_files_newer_than_backup_not_required(project, tmp_path):
    path = backup(project, tmp_path)
    later = project / "szenen" / "spaeter" / "scene.json"
    later.parent.mkdir()
    later.write_text("{}", encoding="utf-8")
    future = time.time() + 60
    os.utime(later, (future, future))
    assert verify_backup(path, project) == []
