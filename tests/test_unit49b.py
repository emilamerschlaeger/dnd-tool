"""Tests zu Plan 49b (B8): Sicherung legt schon komprimierte Dateien nur ab. Nur in
Testordnern."""

import zipfile
from pathlib import Path

import numpy as np
import pytest

from dnd_tool.storage.backup import compression_for, create_backup, verify_backup
from test_backup import NOW, fingerprint, make_project

STORED = zipfile.ZIP_STORED
DEFLATED = zipfile.ZIP_DEFLATED


@pytest.mark.parametrize(
    ("relative", "expected"),
    [
        ("assets/Chapter 1/karte.png", STORED),
        ("assets/karte.jpg", STORED),
        ("assets/karte.JPG", STORED),
        ("assets/karte.Jpeg", STORED),
        ("assets/tokens/goblin.webp", STORED),
        ("assets/tokens/GOBLIN.PNG", STORED),
        (".git/objects/ab/cdef0123", STORED),
        (".git/objects/pack/pack-1.pack", STORED),
        (".git/objects/pack/pack-1.idx", STORED),
        (".git/HEAD", DEFLATED),
        (".git/index", DEFLATED),
        (".git/refs/heads/main", DEFLATED),
        ("src/dnd_tool/objects/x.py", DEFLATED),
        ("objects/.git/x", DEFLATED),
        ("szenen/probe/scene.json", DEFLATED),
        ("szenen/probe/fog.json", DEFLATED),
        ("src/code.py", DEFLATED),
        ("docs/planung/Bearbeitungslog.md", DEFLATED),
        ("assets/karte.png.txt", DEFLATED),
        ("assets/png", DEFLATED),
        ("assets/karte.gif", DEFLATED),
        ("assets/karte.bmp", DEFLATED),
    ],
)
def test_compression_for(relative, expected):
    assert compression_for(Path(relative)) == expected


def rich_project(root: Path) -> Path:
    """Projekt wie in test_backup, dazu Bilder mit großen Endungen und Text, der gut packt."""
    project = make_project(root)
    rng = np.random.default_rng(49)
    (project / "assets" / "Groß.JPG").write_bytes(rng.bytes(20_000))
    (project / "assets" / "tokens" / "elf.webp").write_bytes(rng.bytes(3000))
    (project / "docs").mkdir()
    (project / "docs" / "lang.md").write_text("Zeile mit Text\n" * 4000, encoding="utf-8")
    return project


def test_entries_have_expected_compression(tmp_path):
    project = rich_project(tmp_path)
    path = create_backup(project, tmp_path / "ziel", NOW)
    with zipfile.ZipFile(path) as zf:
        infos = zf.infolist()
    kinds = {info.filename: info.compress_type for info in infos}
    assert kinds["assets/Chapter 1/karte.png"] == STORED
    assert kinds["assets/Groß.JPG"] == STORED
    assert kinds["assets/tokens/elf.webp"] == STORED
    assert kinds["docs/lang.md"] == DEFLATED
    assert kinds["src/code.py"] == DEFLATED
    assert kinds[".git/HEAD"] == DEFLATED
    objects = [n for n in kinds if n.startswith(".git/objects/")]
    assert objects  # der Start-Commit hat Objekte
    assert all(kinds[n] == STORED for n in objects)
    for info in infos:  # jede Datei nach der Regel, keine vergessen
        assert info.compress_type == compression_for(Path(info.filename)), info.filename
    lang = next(i for i in infos if i.filename == "docs/lang.md")
    assert lang.compress_size < lang.file_size // 20  # Text wird weiter gepackt


def test_content_identical_after_unpacking(tmp_path):
    project = rich_project(tmp_path)
    before = fingerprint(project)
    path = create_backup(project, tmp_path / "ziel", NOW)
    assert fingerprint(project) == before  # Projekt nur gelesen
    out = tmp_path / "entpackt"
    with zipfile.ZipFile(path) as zf:
        assert zf.testzip() is None
        zf.extractall(out)
    assert fingerprint(out) == {
        name: digest
        for name, digest in before.items()
        if not name.startswith((".venv/", ".pytest_cache/", ".ruff_cache/", "x.egg-info/"))
        and "__pycache__/" not in name
    }


def test_verify_still_clean(tmp_path):
    project = rich_project(tmp_path)
    path = create_backup(project, tmp_path / "ziel", NOW)
    assert verify_backup(path, project) == []
