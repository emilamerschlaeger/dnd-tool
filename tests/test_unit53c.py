"""Tests zu Plan 53c: Kosmetik aus der Prüfung nach dem Bau zu 45.

N3: Grid-Ursprung beim Laden auf eine Zelle zurückgeführt.
N4: Warnung "steile Ecken" nennt über und unter.
N6: Rückfragen mit Datei- und Szenennamen als reiner Text, Tooltips der gesperrten
Lichtbibliothek zeigen "&" und "<" wörtlich."""

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6 import QtGui  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QTextDocument  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

import dnd_tool.storage.scene_file as sf  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import Scene  # noqa: E402
from dnd_tool.ui_dm import window as W  # noqa: E402
from dnd_tool.ui_dm.messages import text_tooltip  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


# --- N3 ---


def saved_with_origin(tmp_path, ox, oy, cell=50.0):
    map_file = tmp_path / "assets" / "karte.jpg"
    map_file.parent.mkdir(exist_ok=True)
    map_file.write_bytes(b"x" * 100)
    scene = Scene(800, 600)
    scene.set_grid(Grid(10.0, 20.0, cell))
    file = tmp_path / "scene.json"
    sf.save_scene(scene, map_file, file, tmp_path)
    data = json.loads(file.read_text(encoding="utf-8"))
    data["grid"]["origin_x"], data["grid"]["origin_y"] = ox, oy
    file.write_text(json.dumps(data), encoding="utf-8")
    return sf.load_scene(file, tmp_path).scene.grid


@pytest.mark.parametrize(
    ("ox", "oy", "ex", "ey"),
    [(1e6 + 12.5, -1e6 + 7.0, 12.5, 7.0), (-30.0, 260.0, 20.0, 10.0), (1e15, 0.0, None, 0.0)],
)
def test_n3_origin_reduced_to_one_cell(tmp_path, ox, oy, ex, ey):
    grid = saved_with_origin(tmp_path, ox, oy)
    assert 0 <= grid.origin_x < 50 and 0 <= grid.origin_y < 50
    if ex is not None:
        assert grid.origin_x == pytest.approx(ex)
    assert grid.origin_y == pytest.approx(ey)


@pytest.mark.parametrize(
    ("ox", "oy", "cell"),
    [(0.0, 0.0, 100.0), (99.58921163726609, 98.78688163414631, 100.090667889217)],
)
def test_n3_normal_origins_unchanged_exactly(tmp_path, ox, oy, cell):
    """Werte innerhalb einer Zelle (wie in den echten Szenen) bleiben bitgleich."""
    grid = saved_with_origin(tmp_path, ox, oy, cell)
    assert (grid.origin_x, grid.origin_y, grid.cell_size) == (ox, oy, cell)


# --- N4 ---


def test_n4_steep_warning_names_both_directions():
    assert "über oder unter" in W.STEEP_CORNERS


# --- N6 ---


@pytest.fixture
def captured_boxes(qapp, monkeypatch):
    boxes = []

    def fake_exec(self):
        boxes.append(self)
        return QMessageBox.StandardButton.No

    monkeypatch.setattr(QMessageBox, "exec", fake_exec)
    return boxes


NAMES = ["Tom & Jerry", "a &lt; b", "<b>fett</b>"]


@pytest.mark.parametrize("name", NAMES)
def test_n6_dm_version_question_plain(captured_boxes, name):
    W.ask_open_dm_version(None, name)
    box = captured_boxes[0]
    assert box.textFormat() == Qt.TextFormat.PlainText
    assert name in box.text()


@pytest.mark.parametrize("name", [*NAMES, None])
def test_n6_restore_question_plain(captured_boxes, name):
    W.DmWindow.ask_restore(None, "08.12. 20:15", name)
    box = captured_boxes[0]
    assert box.textFormat() == Qt.TextFormat.PlainText
    if name is not None:
        assert name in box.text()


@pytest.mark.parametrize("text", [*NAMES, "Name doppelt: Tom & Jerry", "x < y & z"])
def test_n6_tooltip_shows_text_literally(qapp, text):
    tip = text_tooltip(text)
    assert QtGui.Qt.mightBeRichText(tip)  # Qt wertet ihn als Rich Text, die Maskierung greift
    doc = QTextDocument()
    doc.setHtml(tip)
    assert doc.toPlainText() == text
