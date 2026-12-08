"""Sicherung des Projektordners (S1, E-060, Q-16). Ohne Qt. Die Prüfung nutzt die Loader der
Bibliotheken und die Namen der Autosave-Dateien aus ``storage`` (Einheit 35).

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
from collections.abc import Callable, Iterator
from datetime import datetime, timedelta
from pathlib import Path

from dnd_tool.storage.library import library_file, load_library_file
from dnd_tool.storage.light_library import light_library_path, load_light_library_file
from dnd_tool.storage.scene_file import AUTOSAVE_FILE_NAME, UNSAVED_SCENE_DIR

TARGET_NAME = "dnd-tool-backup"
PREFIX = "dnd-tool_"
NAME_FORMAT = "%Y-%m-%d_%H%M%S"
NAME_PATTERN = re.compile(r"^dnd-tool_(\d{4}-\d{2}-\d{2}_\d{6})\.zip$")
KEEP = 10
MAX_AGE = timedelta(days=7)
LOG_NAME = "backup.log"

# Lässt sich neu erzeugen, gehört nicht in die Sicherung (Nachtrag S1, Plan 40a, B-26):
# Bytecode und Paketdaten in jeder Tiefe, Umgebungen, Caches und Build-Ordner nur oben
EXCLUDED_ANYWHERE = {"__pycache__"}
EXCLUDED_SUFFIXES = (".egg-info",)
EXCLUDED_TOP = {".venv", ".pytest_cache", ".ruff_cache", "build", "dist"}
# Daten von Emil: darin wird nie etwas ausgeschlossen (eine Szene darf "build" heißen)
NEVER_EXCLUDED_IN = {"szenen", "assets", "einstellungen", "bibliothek"}

# Fast alles schon komprimiert: nur ablegen statt ein zweites Mal packen (B8, Plan 49b).
# Bilder nach Endung (Groß- und Kleinschreibung egal), Git-Objekte nach Lage. Unter
# .git/objects liegen auch wenige ungepackte Dateien (info/, .idx), dort kostet das Ablegen
# nur etwas Platz (N4 der Prüfung zu 49)
STORED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
STORED_PREFIX = (".git", "objects")


def default_target() -> Path | None:
    """Zielordner im OneDrive des Benutzers, None ohne OneDrive."""
    onedrive = os.environ.get("OneDrive")
    if not onedrive:
        return None
    return Path(onedrive) / TARGET_NAME


def _excluded(name: str, parts: tuple[str, ...]) -> bool:
    """Wird der Ordner ``name`` ausgelassen? ``parts``: Lage seines Elternordners relativ
    zum Projektordner (leer für die oberste Ebene)."""
    if parts and parts[0] in NEVER_EXCLUDED_IN:
        return False
    if not parts and name in NEVER_EXCLUDED_IN:
        return False
    if name in EXCLUDED_ANYWHERE or name.endswith(EXCLUDED_SUFFIXES):
        return True
    return not parts and name in EXCLUDED_TOP


def project_files(base_dir: Path, skip: Path | None = None) -> Iterator[Path]:
    """Alle zu sichernden Dateien, relativ zum Projektordner. ``skip``: ein Ordner, der
    nie gesichert wird (z. B. der Zielordner, falls er im Projekt liegt)."""
    base = base_dir.resolve()
    skip_resolved = skip.resolve() if skip is not None else None
    for root, dirs, files in os.walk(base):
        root_path = Path(root)
        parts = root_path.relative_to(base).parts
        dirs[:] = sorted(
            d
            for d in dirs
            if not _excluded(d, parts)
            and (skip_resolved is None or (root_path / d).resolve() != skip_resolved)
            and not (root_path / d).is_symlink()
        )
        for name in sorted(files):
            path = root_path / name
            if path.is_symlink():
                continue
            yield path.relative_to(base)


def compression_for(relative: Path) -> int:
    """Packart in der ZIP: ablegen für schon komprimierte Dateien, sonst Deflate."""
    if relative.suffix.lower() in STORED_SUFFIXES:
        return zipfile.ZIP_STORED
    if relative.parts[: len(STORED_PREFIX)] == STORED_PREFIX:
        return zipfile.ZIP_STORED
    return zipfile.ZIP_DEFLATED


def backup_name(now: datetime) -> str:
    return f"{PREFIX}{now.strftime(NAME_FORMAT)}.zip"


def _backup_time(name: str) -> datetime | None:
    """Zeit aus einem Sicherungsnamen, None bei fremdem Namen oder ungültigem Datum (B-23):
    Eine Datei wie dnd-tool_2026-11-31_000000.zip ist keine eigene Sicherung."""
    match = NAME_PATTERN.match(name)
    if match is None:
        return None
    try:
        return datetime.strptime(match.group(1), NAME_FORMAT)
    except ValueError:
        return None


def own_backups(target_dir: Path) -> list[Path]:
    """Eigene Sicherungen im Zielordner, älteste zuerst. Andere Dateien zählen nie, auch
    keine mit Sicherungsnamen und ungültigem Datum: Sie werden nie gelöscht (Nachtrag S1)."""
    if not target_dir.is_dir():
        return []
    found = [p for p in target_dir.iterdir() if p.is_file() and _backup_time(p.name) is not None]
    return sorted(found, key=lambda p: p.name)


def last_backup(target_dir: Path) -> datetime | None:
    backups = own_backups(target_dir)
    if not backups:
        return None
    return _backup_time(backups[-1].name)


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
        # strict_timestamps=False: Dateien von vor 1980 oder nach 2107 bekommen in der ZIP
        # 1980 bzw. 2107, statt die ganze Sicherung abzubrechen (B-07, Nachtrag S1)
        with zipfile.ZipFile(
            tmp,
            "w",
            compression=zipfile.ZIP_DEFLATED,
            compresslevel=6,
            strict_timestamps=False,
        ) as zf:
            for relative in project_files(base_dir, skip=target_dir):
                zf.write(
                    base_dir / relative,
                    relative.as_posix(),
                    compress_type=compression_for(relative),
                )
        os.replace(tmp, final)
    except BaseException as error:
        tmp.unlink(missing_ok=True)
        _log(target_dir, f"FEHLER {final.name}: {error}")
        raise
    _log(target_dir, f"ok {final.name} {final.stat().st_size / 1e6:.1f} MB")
    try:
        prune(target_dir)
    except OSError as error:
        # Die neue Sicherung ist vollständig: Aufräumfehler nur protokollieren (B-27),
        # z. B. wenn OneDrive eine alte Datei beim Hochladen sperrt
        _log(target_dir, f"Aufräumen alter Sicherungen fehlgeschlagen: {error}")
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
                if base_dir is not None:
                    problems.extend(
                        _library_problems(base_dir, restored, set(names), _made(zip_path))
                    )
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
        problems.extend(_missing_user_files(base_dir, set(names), zip_path))
    return problems


def _newer_than(path: Path, made: float | None) -> bool:
    """Datei nach der Sicherung entstanden oder geändert (dann gehört sie nicht hinein)."""
    if made is None:
        return False
    try:
        return path.stat().st_mtime > made
    except OSError:
        return False


def _made(zip_path: Path) -> float | None:
    try:
        return zip_path.stat().st_mtime
    except OSError:
        return None


def _library_problems(
    base_dir: Path, restored: Path, names: set[str], made: float | None
) -> list[str]:
    """Bibliotheken (T4, F6, Einheit 35): Jede, die im Projekt liegt, muss in der Sicherung
    stecken und sich dort mit dem strengen Loader laden lassen. Kein Vergleich der Bytes:
    Bei offenem Tool darf sie sich nach dem Sichern geändert haben (kein Fehlalarm)."""
    loaders: list[tuple[Path, Callable[[Path], object]]] = [
        (library_file(Path()), lambda f: load_library_file(f, restored)),
        (light_library_path(Path()), load_light_library_file),
    ]
    problems = []
    for relative, load in loaders:
        if not (base_dir / relative).is_file():
            continue
        if relative.as_posix() not in names:
            if not _newer_than(base_dir / relative, made):  # erst danach entstanden: kein Fehler
                problems.append(f"Bibliothek fehlt in der Sicherung: {relative.as_posix()}")
            continue
        try:
            load(restored / relative)
        except ValueError as error:
            problems.append(
                f"Bibliothek in der Sicherung nicht ladbar: {relative.as_posix()} ({error})"
            )
    return problems


def _missing_user_files(base_dir: Path, names: set[str], zip_path: Path) -> list[str]:
    """Szenen und Anzeige-Profile (Einheit 35): Jede Datei, die im Projekt liegt, steckt in
    der Sicherung. Ausgenommen Autosave (das offene Tool schreibt es alle 30 Sekunden neu)
    und Dateien, die nach der Sicherung entstanden oder geändert worden sind."""
    made = _made(zip_path)
    missing = []
    for relative in project_files(base_dir):
        parts = relative.parts
        if parts[:1] not in (("szenen",), ("einstellungen",)):
            continue
        if relative.name == AUTOSAVE_FILE_NAME or parts[:2] == ("szenen", UNSAVED_SCENE_DIR):
            continue
        if _newer_than(base_dir / relative, made):
            continue  # neuer als die Sicherung
        if relative.as_posix() not in names:
            missing.append(f"Fehlt in der Sicherung: {relative.as_posix()}")
    return missing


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
