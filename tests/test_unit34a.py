"""Tests für Einheit 34a (F6, E-124, E-125): gemeinsame Bausteine der Bibliotheken.

Die Token-Bibliothek (T4) läuft unverändert über ``tests/test_unit30.py`` (Regression). Hier
die gemeinsamen Teile: Namen, Namensammlung und Bibliotheksdatei mit Sperre.
"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import pytest

import dnd_tool.core.library as core_library
import dnd_tool.storage.library as storage
from dnd_tool.core.library import NamedLibrary, TokenLibrary, TokenTemplate
from dnd_tool.core.names import NAME_MAX, clean_name
from dnd_tool.storage.library import (
    LibraryFile,
    library_file,
    library_fingerprint,
    save_library,
    token_library_file,
)

RED = "#d03030"


# --- Namen (core/names.py) ---


def test_clean_name_subject_in_message():
    assert clean_name("  Rote   Wache ") == "Rote Wache"
    with pytest.raises(ValueError, match="^Der Name der Vorlage ist leer"):
        clean_name("   ")
    with pytest.raises(ValueError, match="^Der Lichtname ist länger als 60"):
        clean_name("x" * (NAME_MAX + 1), "Der Lichtname")


def test_core_library_reexports_names():
    """H1 der zweiten Prüfung: Aufrufer und T4-Tests importieren weiter aus core.library."""
    assert core_library.clean_name is clean_name and core_library.NAME_MAX == NAME_MAX
    assert {"NAME_MAX", "clean_name"} <= set(core_library.__all__)


def test_names_module_imports_nothing_from_dnd_tool():
    """Kein Zirkelimport möglich: names.py hängt an keinem anderen Modul des Projekts."""
    import ast

    path = Path(core_library.__file__).with_name("names.py")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    modules += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    assert not any(m.startswith("dnd_tool") for m in modules)


# --- Namensammlung (core/library.py) ---


@dataclass(frozen=True)
class Thing:
    name: str
    value: int


class ThingLibrary(NamedLibrary[Thing]):
    def _check(self, template: Thing) -> None:
        if template.value < 0:
            raise ValueError("negativ")


def test_named_library_case_insensitive_and_sorted():
    lib = ThingLibrary([Thing("ork", 1), Thing("Goblin", 2)])
    assert lib.names() == ["Goblin", "ork"]
    assert "GOBLIN" in lib and lib.get("goblin").value == 2
    lib.put(Thing("ORK", 5))  # gleicher Name ersetzt
    assert len(lib) == 2 and lib.get("ork") == Thing("ORK", 5)


def test_named_library_check_hook_and_unclean_name():
    lib = ThingLibrary()
    with pytest.raises(ValueError, match="negativ"):
        lib.put(Thing("A", -1))
    with pytest.raises(ValueError, match="nicht bereinigt"):
        lib.put(Thing(" A", 1))
    assert len(lib) == 0


def test_named_library_rename_keeps_fields_and_checks_conflict():
    lib = ThingLibrary([Thing("A", 1), Thing("B", 2)])
    with pytest.raises(ValueError, match="gibt es schon"):
        lib.rename("A", "b")
    lib.rename("A", "  C ")
    assert lib.names() == ["B", "C"] and lib.get("C") == Thing("C", 1)
    lib.rename("C", "c")  # nur Schreibweise
    assert lib.names() == ["B", "c"]


class PickyLibrary(NamedLibrary[Thing]):
    def _check(self, template: Thing) -> None:
        if template.name == "Verboten":
            raise ValueError("verboten")


def test_rename_checks_before_removing_old():
    """N6 der Prüfung nach dem Bau 34: Scheitert die Prüfung der umbenannten Vorlage, bleibt
    die alte erhalten."""
    lib = PickyLibrary([Thing("A", 1)])
    with pytest.raises(ValueError, match="verboten"):
        lib.rename("A", "Verboten")
    assert lib.names() == ["A"] and lib.get("A") == Thing("A", 1)


def test_token_library_still_checks_size():
    with pytest.raises(ValueError, match="Token-Größe"):
        TokenLibrary([TokenTemplate("A", 0.7, RED, True)])


# --- Bibliotheksdatei mit Sperre (storage/library.py) ---


def text_file(path: Path, title: str = "Testbibliothek") -> LibraryFile[list]:
    """Einfache Bibliothek: eine JSON-Liste von Namen."""

    def load(file: Path) -> tuple[list, str | None]:
        data, sha = storage.read_library_json(file)
        if sha is None:
            return ["vorbelegt"], None  # fehlt: Vorbelegung nur im Speicher
        if not isinstance(data, list):
            raise ValueError("keine Liste")
        return data, sha

    def save(file: Path, content: list) -> str:
        return storage.write_library_text(file, json.dumps(content) + "\n")

    return LibraryFile(path, title, load, save, list)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_missing_file_not_written_at_start_and_created_on_write(tmp_path):
    path = tmp_path / "bibliothek" / "test.json"
    lib = text_file(path)
    assert lib.content == ["vorbelegt"] and lib.error is None and not path.exists()
    assert lib.write(["a"]) is None
    assert json.loads(path.read_text(encoding="utf-8")) == ["a"] and lib.content == ["a"]


def test_fingerprint_from_written_bytes_matches_file(tmp_path):
    """N7 der zweiten Prüfung: Die Prüfsumme kommt aus den geschriebenen Bytes und stimmt mit
    der Datei überein, ein zweites Schreiben sperrt deshalb nicht."""
    path = tmp_path / "test.json"
    lib = text_file(path)
    assert lib.write(["ä"]) is None
    assert lib._sha == sha(path)
    assert lib.write(["b"]) is None and lib.error is None


def test_external_change_locks_and_keeps_file(tmp_path):
    path = tmp_path / "test.json"
    lib = text_file(path)
    assert lib.write(["a"]) is None
    path.write_text('["von außen"]\n', encoding="utf-8")
    before = path.read_bytes()
    problem = lib.write(["b"])
    assert problem and problem.startswith("Testbibliothek gesperrt") and "außerhalb" in problem
    assert lib.error == problem and lib.content == ["a"] and path.read_bytes() == before


def test_broken_file_locked_never_written(tmp_path, monkeypatch):
    path = tmp_path / "test.json"
    path.write_bytes(b"[kaputt")
    before = path.read_bytes()
    lib = text_file(path)
    assert lib.content == [] and lib.error.startswith("Testbibliothek gesperrt, die Datei")
    locked = lib.error

    def no_fingerprint(file):
        raise AssertionError("Sperre muss vor der Prüfsumme greifen")

    monkeypatch.setattr(storage, "library_fingerprint", no_fingerprint)
    assert lib.write(["b"]) == locked and lib.error == locked
    assert path.read_bytes() == before


def test_unreadable_file_locked_not_treated_as_missing(tmp_path):
    """M6: Eine nicht lesbare Datei ist nie "fehlt", also nie vorbelegt und nie geschrieben.
    Ein Ordner an der Stelle der Datei lässt sich nicht als Datei lesen."""
    path = tmp_path / "test.json"
    path.mkdir()
    lib = text_file(path)
    assert lib.error and "nicht lesbar" in lib.error and lib.content == []
    assert lib.write(["a"]) == lib.error and path.is_dir()


def test_write_error_keeps_content_and_does_not_lock(tmp_path, monkeypatch):
    path = tmp_path / "test.json"
    lib = text_file(path)
    assert lib.write(["a"]) is None
    before = path.read_bytes()

    def failing(file, text):
        raise ValueError("Speichern fehlgeschlagen (test.json): gesperrt")

    monkeypatch.setattr(storage, "atomic_write_text", failing)
    problem = lib.write(["b"])
    assert problem and problem.startswith("Testbibliothek nicht gespeichert")
    assert lib.content == ["a"] and lib.error is None and path.read_bytes() == before


def test_two_library_files_lock_independently(tmp_path):
    """M1 der ersten Prüfung: Eine Sperre betrifft nur ihre eigene Datei."""
    broken = tmp_path / "a.json"
    broken.write_bytes(b"kaputt")
    a = text_file(broken, "A")
    b = text_file(tmp_path / "b.json", "B")
    assert a.error and b.error is None
    assert b.write(["x"]) is None
    c = text_file(tmp_path / "c.json", "C")
    assert c.write(["y"]) is None
    (tmp_path / "c.json").write_text("[]\n", encoding="utf-8")  # von außen
    assert c.write(["z"]) and c.error
    assert b.write(["w"]) is None and b.error is None


def test_token_library_file_uses_shared_block(tmp_path):
    lib = token_library_file(tmp_path)
    assert lib.title == "Token-Bibliothek" and lib.path == library_file(tmp_path)
    assert len(lib.content) == 0 and lib.error is None
    new = TokenLibrary([TokenTemplate("Goblin", 1.0, RED, True)])
    assert lib.write(new) is None
    assert lib._sha == library_fingerprint(lib.path)
    other = TokenLibrary([TokenTemplate("Ork", 1.0, RED, True)])
    save_library(lib.path, other, tmp_path)  # zweites Fenster
    assert lib.write(new) and lib.error.startswith("Token-Bibliothek gesperrt")
