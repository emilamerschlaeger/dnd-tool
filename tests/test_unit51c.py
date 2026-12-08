"""Tests zu Plan 51c: Testlücken aus der Prüfung nach dem Bau zu Plan 49 (storage).

N2: Ein gekipptes Byte in einem abgelegten Eintrag (ZIP_STORED) meldet ``verify_backup``.
N3: Die gepackten Einträge der Sicherung haben Stufe 6."""

import struct
import zipfile
import zlib

import pytest

from dnd_tool.storage.backup import create_backup, verify_backup
from test_backup import NOW
from test_unit49b import rich_project

LOCAL_HEADER = 30  # feste Länge des lokalen Kopfs eines ZIP-Eintrags
CHUNK = 1024 * 8  # Stückgröße von zipfile.ZipFile.write (shutil.copyfileobj)


def flip_byte_in(zip_path, name):
    """Kippt ein Byte in der Mitte der Daten des Eintrags ``name``."""
    with zipfile.ZipFile(zip_path) as zf:
        info = zf.getinfo(name)
    data = bytearray(zip_path.read_bytes())
    head = info.header_offset
    name_len, extra_len = struct.unpack("<HH", data[head + 26 : head + 30])
    start = head + LOCAL_HEADER + name_len + extra_len
    assert info.compress_size > 2
    data[start + info.compress_size // 2] ^= 0xFF
    zip_path.write_bytes(bytes(data))


def stored_git_object(zip_path):
    with zipfile.ZipFile(zip_path) as zf:
        return next(
            i.filename
            for i in zf.infolist()
            if i.filename.startswith(".git/objects/") and i.compress_size > 2
        )


@pytest.mark.parametrize("which", ["assets/Groß.JPG", "assets/tokens/elf.webp", "git"])
def test_n2_flipped_byte_in_stored_entry_is_reported(tmp_path, which):
    project = rich_project(tmp_path)
    path = create_backup(project, tmp_path / "ziel", NOW)
    name = stored_git_object(path) if which == "git" else which
    with zipfile.ZipFile(path) as zf:
        assert zf.getinfo(name).compress_type == zipfile.ZIP_STORED
    flip_byte_in(path, name)
    assert verify_backup(path, project) == [f"Datei in der Sicherung beschädigt: {name}"]


def test_n3_deflated_entries_use_level_6(tmp_path):
    project = rich_project(tmp_path)
    path = create_backup(project, tmp_path / "ziel", NOW)
    checked = 0
    with zipfile.ZipFile(path) as zf:
        for info in zf.infolist():
            if info.compress_type != zipfile.ZIP_DEFLATED:
                continue
            raw = (project / info.filename).read_bytes()
            # wie zipfile.write: roher Deflate-Strom, Eingabe in Stücken zu 8 KiB (zlib-ng
            # packt bei anderer Stückelung anders)
            packer = zlib.compressobj(6, zlib.DEFLATED, -15)
            expected = b"".join(
                packer.compress(raw[k : k + CHUNK]) for k in range(0, len(raw), CHUNK)
            )
            expected += packer.flush()
            assert info.compress_size == len(expected), info.filename
            checked += 1
    assert checked >= 5
