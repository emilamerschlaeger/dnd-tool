"""Tests für Plan 45d (M2 der Prüfung zu 45): Die Grenze von 20 000 px je Kartenseite
(E-162) gilt schon beim Öffnen der Karte. Sonst ließe sich eine Szene speichern, die sich
nie wieder laden lässt."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App, load_pixmap  # noqa: E402
from dnd_tool.storage.scene_file import MAX_MAP_SIDE  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def make_map(folder: Path, name: str, width: int, height: int) -> Path:
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = folder / name
    assert image.save(str(path))
    return path


@pytest.mark.parametrize(("width", "height"), [(MAX_MAP_SIDE + 1, 4), (4, MAX_MAP_SIDE + 1)])
def test_m2_map_over_limit_rejected_on_open(qapp, tmp_path, width, height):
    path = make_map(tmp_path, "gross.png", width, height)
    with pytest.raises(ValueError, match="höchstens 20000 px"):
        load_pixmap(path)


def test_m2_map_at_limit_opens(qapp, tmp_path):
    path = make_map(tmp_path, "grenze.png", MAX_MAP_SIDE, 4)
    assert load_pixmap(path).width() == MAX_MAP_SIDE


def test_m2_open_map_over_limit_keeps_old_scene(qapp, tmp_path):
    """Kartenwechsel auf eine zu große Karte: Fehler, die alte Szene bleibt."""
    a = App(make_map(tmp_path, "klein.png", 400, 300), base_dir=tmp_path)
    try:
        old = a.scene
        with pytest.raises(ValueError, match="höchstens 20000 px"):
            a.open_map(make_map(tmp_path, "gross.png", MAX_MAP_SIDE + 1, 4))
        assert a.scene is old
        assert (a.scene.map_width, a.scene.map_height) == (400, 300)
    finally:
        a.player_window.close()
        a.dm_window.hide()
