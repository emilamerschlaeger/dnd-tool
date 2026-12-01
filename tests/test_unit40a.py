"""Tests für Plan 40a (Analyse 2026-11, Paket 1a, Nachtrag S1, E-154): Sicherung und Start
robust. Übernommen und erweitert aus den Nachweisen der Analyse 2 und 2b (B-02, B-07, B-23,
B-26, B-27)."""

import os
import stat
import time
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtGui import QCloseEvent, QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog, QDialogButtonBox  # noqa: E402

import dnd_tool.app as app_module  # noqa: E402
import dnd_tool.storage.backup as backup  # noqa: E402
from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.display import DisplayProfiles, DisplaySettings  # noqa: E402
from dnd_tool.storage.backup import (  # noqa: E402
    backup_hint,
    backup_name,
    create_backup,
    last_backup,
    own_backups,
    project_files,
    prune,
    verify_backup,
)

NOW = datetime(2026, 11, 29, 12, 0, 0)
INVALID_NAMES = [
    "dnd-tool_2026-11-31_000000.zip",
    "dnd-tool_2026-13-01_000000.zip",
    "dnd-tool_9999-99-99_999999.zip",
]


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def make_map(folder: Path, name: str = "karte.png") -> Path:
    image = QImage(200, 150, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    assert image.save(str(path))
    return path


def make_project(base: Path) -> Path:
    """Kleiner Projektordner mit Git-Kopf, Karte, Szene, Profil und beiden Bibliotheken."""
    (base / ".git").mkdir(parents=True)
    (base / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    (base / "assets").mkdir()
    (base / "assets" / "karte.png").write_bytes(b"png")
    (base / "szenen" / "Akt 1").mkdir(parents=True)
    (base / "szenen" / "Akt 1" / "scene.json").write_text("{}", encoding="utf-8")
    (base / "einstellungen").mkdir()
    (base / "einstellungen" / "anzeige.json").write_text("{}", encoding="utf-8")
    return base


@pytest.fixture
def no_git(monkeypatch):
    """git fsck nicht aufrufen (der Test-.git ist kein echtes Repository)."""
    monkeypatch.setattr(backup.shutil, "which", lambda _name: None)


@pytest.fixture
def app(qapp, tmp_path):
    a = App(make_map(tmp_path / "assets"), base_dir=tmp_path)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def old_file(folder: Path, year: int = 1975) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "alt.webp"
    path.write_bytes(b"RIFF")
    stamp = time.mktime((year, 6, 1, 12, 0, 0, 0, 0, -1))
    os.utime(path, (stamp, stamp))
    return path


# --- B-23: ungültiges Datum im Sicherungsnamen ---


@pytest.mark.parametrize("bad_name", INVALID_NAMES)
def test_b23_invalid_names_are_not_own_backups(tmp_path, bad_name):
    target = tmp_path / "dnd-tool-backup"
    target.mkdir()
    good = target / backup_name(NOW)
    good.write_bytes(b"ok")
    (target / bad_name).write_bytes(b"fremd")
    assert own_backups(target) == [good]
    assert last_backup(target) == NOW
    assert backup_hint(target, NOW) is None


def test_b23_prune_never_deletes_invalid_names(tmp_path):
    target = tmp_path / "dnd-tool-backup"
    target.mkdir()
    for day in range(12):
        (target / backup_name(NOW - timedelta(days=day))).write_bytes(b"z")
    for name in INVALID_NAMES:
        (target / name).write_bytes(b"fremd")
    removed = prune(target)
    assert len(removed) == 2
    assert all((target / name).is_file() for name in INVALID_NAMES)
    assert len(own_backups(target)) == 10


def test_b23_app_starts_with_invalid_backup_name(qapp, tmp_path, isolated_backup_target):
    """Weg über den echten Start (App.__init__ ruft backup_hint)."""
    isolated_backup_target.mkdir(parents=True, exist_ok=True)
    (isolated_backup_target / INVALID_NAMES[0]).write_bytes(b"fremd")
    a = App(make_map(tmp_path / "assets"), base_dir=tmp_path)
    a.player_window.close()
    a.dm_window.hide()


def test_b23_verify_command_takes_newest_valid_backup(tmp_path, monkeypatch, no_git):
    """Der Prüfbefehl nimmt die neueste gültige Sicherung, nicht die mit ungültigem Namen."""
    base = make_project(tmp_path / "projekt")
    target = tmp_path / "onedrive" / "dnd-tool-backup"
    made = create_backup(base, target, NOW)
    (target / INVALID_NAMES[2]).write_bytes(b"kein zip")  # sortiert nach dem Namen zuletzt
    monkeypatch.setattr(backup, "default_target", lambda: target)
    monkeypatch.setattr(backup, "project_dir", lambda: base)
    assert own_backups(target)[-1] == made
    assert backup.main(["--pruefen"]) == 0


# --- B-07: Zeitstempel vor 1980, Meldung, Schließen ---


@pytest.mark.parametrize("year", [1975, 2110])
def test_b07_backup_survives_old_and_future_timestamps(tmp_path, no_git, year):
    base = make_project(tmp_path / "projekt")
    if year > 2107:
        path = base / "assets" / "zukunft.webp"
        path.write_bytes(b"RIFF")
        stamp = datetime(2110, 6, 1).timestamp()
        os.utime(path, (stamp, stamp))
        name = "assets/zukunft.webp"
    else:
        old_file(base / "assets")
        name = "assets/alt.webp"
    target = tmp_path / "onedrive" / "dnd-tool-backup"
    made = create_backup(base, target, NOW)
    with zipfile.ZipFile(made) as zf:
        assert name in zf.namelist()
        assert zf.read(name) == b"RIFF"  # Inhalt vollständig
    assert verify_backup(made, base) == []


def test_b07_app_reports_valueerror_of_backup(app, monkeypatch):
    def fail(*_args, **_kwargs):
        raise ValueError("ZIP does not support timestamps before 1980")

    monkeypatch.setattr(app_module, "create_backup", fail)
    error = app.backup()
    assert error is not None and error.startswith("Sicherung fehlgeschlagen")


def test_b07_close_quits_even_if_backup_raises(app, monkeypatch):
    """Ein unerwarteter Fehler der Sicherung beim Schließen beendet trotzdem das Programm."""
    quits = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))
    monkeypatch.setattr(type(app.dm_window), "ask_backup", lambda self: True)

    def broken_backup():
        raise RuntimeError("unerwartet")

    app.dm_window._on_backup = broken_backup
    app.scene.mark_saved()
    with pytest.raises(RuntimeError):
        app.dm_window.closeEvent(QCloseEvent())
    assert quits == [1]


def test_b07_close_with_backup_error_shows_message_and_quits(app, monkeypatch, tmp_path):
    quits, errors = [], []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))
    monkeypatch.setattr(type(app.dm_window), "ask_backup", lambda self: True)
    monkeypatch.setattr(app.dm_window, "show_error", lambda title, text: errors.append(text))

    def fail(*_args, **_kwargs):
        raise ValueError("kaputt")

    monkeypatch.setattr(app_module, "create_backup", fail)
    app.scene.mark_saved()
    app.dm_window.closeEvent(QCloseEvent())
    assert quits == [1] and errors and "Sicherung fehlgeschlagen" in errors[0]


def test_b07_cancel_on_close_does_not_quit(app, monkeypatch):
    """Gegenprobe zu den Grenzen: Bricht der DM das Schließen ab, wird nichts beendet."""
    from dnd_tool.ui_dm.window import UnsavedChoice

    quits = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))
    monkeypatch.setattr(app.dm_window, "ask_unsaved", lambda: UnsavedChoice.CANCEL)
    app.scene.create_token(75, 75, "#ff0000")
    assert app.scene.has_unsaved_changes
    event = QCloseEvent()
    app.dm_window.closeEvent(event)
    assert quits == [] and not event.isAccepted()


# --- B-02: Speichern der Anzeige-Profile scheitert nicht still ---


def readonly_profile(app) -> Path:
    file = app.profile_path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text("{}", encoding="utf-8")
    os.chmod(file, stat.S_IREAD)
    return file


def beamer_profiles() -> DisplayProfiles:
    return (
        DisplayProfiles()
        .with_profile("Beamer", DisplaySettings(brightness=20))
        .with_active("Beamer")
    )


def test_b02_save_display_reports_failure(app, monkeypatch):
    file = readonly_profile(app)
    errors = []
    monkeypatch.setattr(app.dm_window, "show_error", lambda title, text: errors.append(text))
    try:
        ok = app.save_display(beamer_profiles())
    finally:
        os.chmod(file, stat.S_IWRITE | stat.S_IREAD)
    assert ok is False and errors and "Nicht gespeichert" in errors[0]


def test_b02_real_ok_click_in_display_dialog_reports_failure(app, monkeypatch):
    """Weg über den Knopf "Anzeige" mit echtem Klick auf OK im Dialog."""
    file = readonly_profile(app)
    errors = []
    monkeypatch.setattr(app.dm_window, "show_error", lambda title, text: errors.append(text))

    def press_ok():
        dialog = QApplication.activeModalWidget()
        assert isinstance(dialog, QDialog)
        box = dialog.findChild(QDialogButtonBox)
        box.button(QDialogButtonBox.StandardButton.Ok).click()

    QTimer.singleShot(0, press_ok)
    try:
        app.dm_window.edit_display()
    finally:
        os.chmod(file, stat.S_IWRITE | stat.S_IREAD)
    assert errors and "Nicht gespeichert" in errors[0]


# --- B-26: Ausschlüsse der Sicherung ---


def test_b26_excludes_only_where_they_belong(tmp_path):
    base = make_project(tmp_path / "projekt")
    for scene in ("build", "dist", "__pycache__"):
        (base / "szenen" / scene).mkdir()
        (base / "szenen" / scene / "scene.json").write_text("{}", encoding="utf-8")
    (base / "assets" / "dist").mkdir()
    (base / "assets" / "dist" / "karte2.png").write_bytes(b"png")
    (base / "bibliothek" / "build").mkdir(parents=True)
    (base / "bibliothek" / "build" / "x.png").write_bytes(b"png")
    for folder in ("src/dnd_tool/__pycache__", "tests/__pycache__", "src/dnd_tool.egg-info"):
        (base / folder).mkdir(parents=True)
        (base / folder / "x.pyc").write_bytes(b"x")
    for folder in (".venv", "build", "dist", ".pytest_cache", ".ruff_cache"):
        (base / folder).mkdir()
        (base / folder / "x").write_bytes(b"x")
    (base / "src" / "dnd_tool" / "build").mkdir()
    (base / "src" / "dnd_tool" / "build" / "modul.py").write_text("", encoding="utf-8")
    files = {p.as_posix() for p in project_files(base)}
    for kept in (
        "szenen/build/scene.json",
        "szenen/dist/scene.json",
        "szenen/__pycache__/scene.json",
        "assets/dist/karte2.png",
        "bibliothek/build/x.png",
        "src/dnd_tool/build/modul.py",  # build nur oben ausgeschlossen
    ):
        assert kept in files, kept
    for dropped in (
        "src/dnd_tool/__pycache__/x.pyc",
        "tests/__pycache__/x.pyc",
        "src/dnd_tool.egg-info/x.pyc",
        ".venv/x",
        "build/x",
        "dist/x",
        ".pytest_cache/x",
        ".ruff_cache/x",
    ):
        assert dropped not in files, dropped


def test_b26_verify_reports_missing_scene_named_build(tmp_path, no_git):
    """Der Prüfbefehl zählt mit derselben Regel: Fehlt szenen/build in der ZIP, meldet er es."""
    base = make_project(tmp_path / "projekt")
    (base / "szenen" / "build").mkdir()
    (base / "szenen" / "build" / "scene.json").write_text("{}", encoding="utf-8")
    target = tmp_path / "onedrive" / "dnd-tool-backup"
    made = create_backup(base, target, NOW)
    assert verify_backup(made, base) == []
    stripped = made.with_name("ohne.zip")
    with zipfile.ZipFile(made) as src, zipfile.ZipFile(stripped, "w") as dst:
        for item in src.infolist():
            if item.filename != "szenen/build/scene.json":
                dst.writestr(item, src.read(item.filename))
    os.utime(stripped, (made.stat().st_mtime, made.stat().st_mtime))
    assert "Fehlt in der Sicherung: szenen/build/scene.json" in verify_backup(stripped, base)


# --- B-27: Aufräumfehler ---


def _locked_unlink(monkeypatch, locked_name: str):
    real_unlink = Path.unlink

    def unlink(self, missing_ok=False):
        if self.name == locked_name:
            raise PermissionError(13, "gesperrt", str(self))
        return real_unlink(self, missing_ok=missing_ok)

    monkeypatch.setattr(Path, "unlink", unlink)


def test_b27_locked_old_backup_does_not_fail_backup(app, isolated_backup_target, monkeypatch):
    target = isolated_backup_target
    target.mkdir(parents=True, exist_ok=True)
    oldest = backup_name(datetime(2026, 1, 1))
    for day in range(10):
        (target / backup_name(datetime(2026, 1, 1) + timedelta(days=day))).write_bytes(b"z")
    with pytest.MonkeyPatch.context() as mp:
        _locked_unlink(mp, oldest)
        error = app.backup()
    assert error is None
    new = [p for p in own_backups(target) if not p.name.startswith("dnd-tool_2026-01")]
    assert len(new) == 1
    log = (target / backup.LOG_NAME).read_text(encoding="utf-8")
    assert f" ok {new[0].name}" in log and "Aufräumen alter Sicherungen fehlgeschlagen" in log
