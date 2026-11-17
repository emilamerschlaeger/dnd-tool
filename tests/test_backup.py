"""Tests für die Sicherung (Einheit 19, S1, E-060). Nur in Testordnern."""

import hashlib
import os
import subprocess
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QCloseEvent, QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.storage import backup as backup_module  # noqa: E402
from dnd_tool.storage.backup import (  # noqa: E402
    KEEP,
    backup_hint,
    create_backup,
    default_target,
    last_backup,
    own_backups,
    prune,
    verify_backup,
)
from dnd_tool.ui_dm.window import DmWindow  # noqa: E402

NOW = datetime(2026, 11, 17, 21, 30, 15)


def make_project(root: Path) -> Path:
    """Kleines Projekt mit Git, Karten, Szenen und Ordnern, die nicht gesichert werden."""
    project = root / "dnd-tool"
    (project / "src").mkdir(parents=True)
    (project / "src" / "code.py").write_text("print('hallo')\n", encoding="utf-8")
    (project / "assets" / "Chapter 1").mkdir(parents=True)
    (project / "assets" / "Chapter 1" / "karte.png").write_bytes(b"\x89PNG" + b"x" * 500)
    (project / "assets" / "tokens").mkdir()
    (project / "assets" / "tokens" / "goblin.png").write_bytes(b"\x89PNG" + b"y" * 50)
    (project / "szenen" / "probe").mkdir(parents=True)
    (project / "szenen" / "probe" / "scene.json").write_text("{}", encoding="utf-8")
    (project / "szenen" / "probe" / "autosave.json").write_text("{}", encoding="utf-8")
    (project / "einstellungen").mkdir()
    (project / "einstellungen" / "anzeige.json").write_text("{}", encoding="utf-8")
    for skipped in (".venv/Lib", "src/__pycache__", ".pytest_cache", ".ruff_cache", "x.egg-info"):
        (project / skipped).mkdir(parents=True, exist_ok=True)
        (project / skipped / "datei.bin").write_bytes(b"0" * 100)
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    subprocess.run(["git", "-C", str(project), "add", "src"], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(project),
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@t",
            "commit",
            "-q",
            "-m",
            "Start",
        ],
        check=True,
    )
    return project


def fingerprint(folder: Path) -> dict[str, str]:
    return {
        p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


@pytest.fixture
def project(tmp_path):
    return make_project(tmp_path)


def test_backup_contents_and_exclusions(project, tmp_path):
    target = tmp_path / "ziel"
    path = create_backup(project, target, NOW)
    assert path.name == "dnd-tool_2026-11-17_213015.zip"
    names = set(zipfile.ZipFile(path).namelist())
    for wanted in (
        "src/code.py",
        "assets/Chapter 1/karte.png",
        "assets/tokens/goblin.png",
        "szenen/probe/scene.json",
        "szenen/probe/autosave.json",
        "einstellungen/anzeige.json",
        ".git/HEAD",
    ):
        assert wanted in names, wanted
    for name in names:
        top = name.split("/")
        assert not {".venv", "__pycache__", ".pytest_cache", ".ruff_cache"} & set(top), name
        assert not any(part.endswith(".egg-info") for part in top), name
    assert not list(target.glob("*.tmp"))


def test_project_untouched(project, tmp_path):
    before = fingerprint(project)
    create_backup(project, tmp_path / "ziel", NOW)
    assert fingerprint(project) == before


def test_keep_ten_and_never_delete_foreign_files(project, tmp_path):
    target = tmp_path / "ziel"
    target.mkdir()
    foreign = [target / "notizen.txt", target / "dnd-tool_alt.zip", target / "dnd-tool_2020.zip"]
    for f in foreign:
        f.write_text("fremd", encoding="utf-8")
    for i in range(KEEP + 3):
        create_backup(project, target, NOW + timedelta(minutes=i))
    backups = own_backups(target)
    assert len(backups) == KEEP
    assert backups[0].name == "dnd-tool_2026-11-17_213315.zip"  # die drei ältesten weg
    assert all(f.exists() for f in foreign)
    assert last_backup(target) == NOW + timedelta(minutes=KEEP + 2)


def test_prune_only_matches_exact_pattern(tmp_path):
    for name in ("dnd-tool_2026-01-01_000000.zip", "dnd-tool_2026-01-01_000000.zip.bak"):
        (tmp_path / name).write_text("x", encoding="utf-8")
    assert prune(tmp_path, keep=0) == [tmp_path / "dnd-tool_2026-01-01_000000.zip"]
    assert (tmp_path / "dnd-tool_2026-01-01_000000.zip.bak").exists()


def test_no_half_backup_on_error(project, tmp_path, monkeypatch):
    target = tmp_path / "ziel"

    def broken(*args, **kwargs):
        raise OSError("Platte voll")

    monkeypatch.setattr(backup_module.os, "replace", broken)
    with pytest.raises(OSError):
        create_backup(project, target, NOW)
    assert list(target.iterdir()) == [target / "backup.log"]
    assert "FEHLER" in (target / "backup.log").read_text(encoding="utf-8")


def test_verify_restores_completely(project, tmp_path):
    path = create_backup(project, tmp_path / "ziel", NOW)
    assert verify_backup(path, project) == []


def test_verify_detects_damage_and_missing_files(project, tmp_path):
    path = create_backup(project, tmp_path / "ziel", NOW)
    damaged = tmp_path / "kaputt.zip"
    data = bytearray(path.read_bytes())
    data[len(data) // 2 : len(data) // 2 + 200] = b"\0" * 200
    damaged.write_bytes(bytes(data))
    assert verify_backup(damaged, project)
    (project / "assets" / "neu.png").write_bytes(b"neu")  # Karte nach der Sicherung
    assert any("Karten" in p for p in verify_backup(path, project))


def test_hint_old_missing_or_without_onedrive(tmp_path):
    target = tmp_path / "ziel"
    assert "Noch keine" in backup_hint(target, NOW)
    target.mkdir()
    (target / "dnd-tool_2026-11-01_120000.zip").write_text("x", encoding="utf-8")
    assert "älter als 7 Tage" in backup_hint(target, NOW)
    assert backup_hint(target, datetime(2026, 11, 5, 12, 0)) is None
    assert "OneDrive" in backup_hint(None)


def test_default_target_from_onedrive(monkeypatch, tmp_path):
    monkeypatch.setenv("OneDrive", str(tmp_path))
    assert default_target() == tmp_path / "dnd-tool-backup"
    monkeypatch.delenv("OneDrive")
    assert default_target() is None


def test_tests_never_use_real_onedrive(isolated_backup_target):
    assert default_target() == isolated_backup_target
    assert (
        "pytest" in str(isolated_backup_target).lower()
        or "tmp" in str(isolated_backup_target).lower()
    )


# --- Im Programm ---


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def app(qapp, project):
    image = QImage(200, 100, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    map_path = project / "assets" / "Chapter 1" / "start.png"
    image.save(str(map_path))
    a = App(map_path, base_dir=project)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def test_button_creates_backup(app, isolated_backup_target):
    assert app.dm_window.action_backup.isEnabled()
    app.dm_window.action_backup.trigger()
    assert len(own_backups(isolated_backup_target)) == 1
    assert "Sicherung erstellt" in app.dm_window.statusBar().currentMessage()


def test_start_hint_without_backup(app):
    assert "Noch keine Sicherung" in app.dm_window.statusBar().currentMessage()


def test_close_asks_and_backs_up(app, isolated_backup_target, monkeypatch):
    monkeypatch.setattr(DmWindow, "ask_backup", lambda self: True)
    monkeypatch.setattr(QApplication, "quit", lambda: None)
    app.dm_window.closeEvent(QCloseEvent())
    assert len(own_backups(isolated_backup_target)) == 1


def test_close_without_backup_when_no(app, isolated_backup_target, monkeypatch):
    asked = []
    monkeypatch.setattr(DmWindow, "ask_backup", lambda self: asked.append(1) or False)
    monkeypatch.setattr(QApplication, "quit", lambda: None)
    app.dm_window.closeEvent(QCloseEvent())
    assert asked == [1]
    assert own_backups(isolated_backup_target) == []


def test_close_after_backup_error_still_closes(app, monkeypatch):
    errors, quits = [], []
    monkeypatch.setattr(DmWindow, "ask_backup", lambda self: True)
    monkeypatch.setattr(app.dm_window, "show_error", lambda t, m: errors.append(m))
    monkeypatch.setattr(QApplication, "quit", lambda: quits.append(1))
    monkeypatch.setattr(app, "backup_target", None)
    event = QCloseEvent()
    app.dm_window.closeEvent(event)
    assert errors and "OneDrive" in errors[0]
    assert quits == [1] and event.isAccepted()


def test_cancel_unsaved_does_not_ask_backup(app, monkeypatch):
    from dnd_tool.core.grid import Grid
    from dnd_tool.ui_dm.window import UnsavedChoice

    app.scene.set_grid(Grid(0, 0, 10))  # ungespeicherte Änderung
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.CANCEL)
    monkeypatch.setattr(DmWindow, "ask_backup", lambda self: pytest.fail("erst nach Verlassen"))
    event = QCloseEvent()
    app.dm_window.closeEvent(event)
    assert not event.isAccepted()
