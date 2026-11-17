"""Sicherung des Projektordners (S1, E-060, Q-16). Ohne Qt, nur Standardbibliothek.

Eine Sicherung ist eine datierte ZIP-Datei des ganzen Projektordners mit Git-Historie,
Karten, Token-Bildern, Szenen und Anzeige-Profilen, abgelegt in
``%OneDrive%\\dnd-tool-backup``. Der Projektordner wird nur gelesen. Im Zielordner
werden nur eigene Sicherungen (genaues Namensmuster) gelöscht, die 10 neuesten bleiben.

Aufruf per Hand: ``.venv\\Scripts\\python -m dnd_tool.storage.backup`` (sichern) oder
``... --pruefen`` (neueste Sicherung probeweise wiederherstellen und prüfen).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

TARGET_NAME = "dnd-tool-backup"
PREFIX = "dnd-tool_"
NAME_FORMAT = "%Y-%m-%d_%H%M%S"
NAME_PATTERN = re.compile(r"^dnd-tool_(\d{4}-\d{2}-\d{2}_\d{6})\.zip$")
KEEP = 10
MAX_AGE = timedelta(days=7)
LOG_NAME = "backup.log"

# Lässt sich neu erzeugen, gehört nicht in die Sicherung
EXCLUDED_DIRS = {".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "build", "dist"}
EXCLUDED_SUFFIXES = (".egg-info",)


def default_target() -> Path | None:
    """Zielordner im OneDrive des Benutzers, None ohne OneDrive."""
    onedrive = os.environ.get("OneDrive")
    if not onedrive:
        return None
    return Path(onedrive) / TARGET_NAME


def _excluded(name: str) -> bool:
    return name in EXCLUDED_DIRS or name.endswith(EXCLUDED_SUFFIXES)


def project_files(base_dir: Path, skip: Path | None = None) -> Iterator[Path]:
    """Alle zu sichernden Dateien, relativ zum Projektordner. ``skip``: ein Ordner, der
    nie gesichert wird (z. B. der Zielordner, falls er im Projekt liegt)."""
    base = base_dir.resolve()
    skip_resolved = skip.resolve() if skip is not None else None
    for root, dirs, files in os.walk(base):
        root_path = Path(root)
        dirs[:] = sorted(
            d
            for d in dirs
            if not _excluded(d)
            and (skip_resolved is None or (root_path / d).resolve() != skip_resolved)
            and not (root_path / d).is_symlink()
        )
        for name in sorted(files):
            path = root_path / name
            if path.is_symlink():
                continue
            yield path.relative_to(base)


def backup_name(now: datetime) -> str:
    return f"{PREFIX}{now.strftime(NAME_FORMAT)}.zip"


def own_backups(target_dir: Path) -> list[Path]:
    """Eigene Sicherungen im Zielordner, älteste zuerst. Andere Dateien zählen nie."""
    if not target_dir.is_dir():
        return []
    found = [p for p in target_dir.iterdir() if p.is_file() and NAME_PATTERN.match(p.name)]
    return sorted(found, key=lambda p: p.name)


def last_backup(target_dir: Path) -> datetime | None:
    backups = own_backups(target_dir)
    if not backups:
        return None
    match = NAME_PATTERN.match(backups[-1].name)
    assert match is not None
    return datetime.strptime(match.group(1), NAME_FORMAT)


def backup_hint(target_dir: Path | None, now: datetime | None = None) -> str | None:
    """Hinweis für die Statuszeile beim Start (None, wenn die Sicherung aktuell ist)."""
    if target_dir is None:
        return "Keine Sicherung möglich: OneDrive ist nicht eingerichtet."
    newest = last_backup(target_dir)
    if newest is None:
        return "Noch keine Sicherung vorhanden. Knopf „Sicherung“ oder beim Schließen."
    now = now or datetime.now()
    if now - newest > MAX_AGE:
        return f"Letzte Sicherung vom {newest:%d.%m.%Y}, älter als 7 Tage."
    return None


def _log(target_dir: Path, text: str) -> None:
    try:
        with open(target_dir / LOG_NAME, "a", encoding="utf-8") as handle:
            handle.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}\n")
    except OSError:
        pass  # Protokoll ist Zusatz, keine Bedingung


def prune(target_dir: Path, keep: int = KEEP) -> list[Path]:
    """Löscht ältere eigene Sicherungen, die ``keep`` neuesten bleiben."""
    backups = own_backups(target_dir)
    removed = backups[: max(len(backups) - keep, 0)]
    for path in removed:
        path.unlink()
    return removed


def create_backup(base_dir: Path, target_dir: Path, now: datetime | None = None) -> Path:
    """Schreibt eine Sicherung. Erst unter ``.tmp``, dann umbenennen: Bei Fehlern bleibt
    keine halbe Sicherung liegen. Der Projektordner wird nur gelesen."""
    now = now or datetime.now()
    target_dir.mkdir(parents=True, exist_ok=True)
    final = target_dir / backup_name(now)
    tmp = final.with_name(final.name + ".tmp")
    try:
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for relative in project_files(base_dir, skip=target_dir):
                zf.write(base_dir / relative, relative.as_posix())
        os.replace(tmp, final)
    except BaseException as error:
        tmp.unlink(missing_ok=True)
        _log(target_dir, f"FEHLER {final.name}: {error}")
        raise
    prune(target_dir)
    _log(target_dir, f"ok {final.name} {final.stat().st_size / 1e6:.1f} MB")
    return final


def verify_backup(zip_path: Path, base_dir: Path | None = None) -> list[str]:
    """Probeweise Wiederherstellung in einen Testordner. Rückgabe: Liste der Probleme
    (leer, wenn alles stimmt). Der Testordner wird danach entfernt."""
    problems: list[str] = []
    try:
        with zipfile.ZipFile(zip_path) as zf:
            broken = zf.testzip()
            if broken is not None:
                return [f"Datei in der Sicherung beschädigt: {broken}"]
            names = zf.namelist()
            with tempfile.TemporaryDirectory(prefix="dnd-tool-pruefen_") as tmp:
                zf.extractall(tmp)
                restored = Path(tmp)
                if not (restored / ".git" / "HEAD").is_file():
                    problems.append("Git-Historie fehlt (.git/HEAD)")
                elif shutil.which("git"):
                    result = subprocess.run(
                        ["git", "-C", str(restored), "fsck", "--no-progress"],
                        capture_output=True,
                        text=True,
                    )
                    if result.returncode != 0:
                        problems.append("Git-Historie fehlerhaft (git fsck)")
    except (OSError, zipfile.BadZipFile) as error:
        return [f"Sicherung nicht lesbar: {error}"]
    if base_dir is not None:
        expected = sum(1 for p in project_files(base_dir) if p.parts[:1] == ("assets",))
        stored = sum(1 for n in names if n.startswith("assets/"))
        if stored != expected:
            problems.append(f"Karten und Bilder: {stored} gesichert, {expected} im Projekt")
    return problems


def project_dir() -> Path:
    return Path(__file__).resolve().parents[3]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    target = default_target()
    if target is None:
        print("Keine Sicherung möglich: OneDrive ist nicht eingerichtet.")
        return 1
    base = project_dir()
    if "--pruefen" in args:
        backups = own_backups(target)
        if not backups:
            print(f"Keine Sicherung in {target}.")
            return 1
        problems = verify_backup(backups[-1], base)
        if problems:
            print(f"Prüfung von {backups[-1].name} fehlgeschlagen:")
            for problem in problems:
                print(f"- {problem}")
            return 1
        print(f"Prüfung von {backups[-1].name} bestanden: vollständig wiederherstellbar.")
        return 0
    path = create_backup(base, target)
    print(f"Sicherung geschrieben: {path} ({path.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
