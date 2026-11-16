"""Tests für Einheit 12b: Token-Notizen (T6, E-032) mit den Befunden der Prüfung."""

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QHelpEvent, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialogButtonBox  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import NOTES_MAX, Scene  # noqa: E402
from dnd_tool.storage.scene_file import load_scene, save_scene  # noqa: E402
from dnd_tool.ui_dm.renderer import DmNotesMark, notes_tooltip  # noqa: E402
from dnd_tool.ui_dm.window import NotesDialog  # noqa: E402

SECRET = "GEHEIM"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def scene_with_token(visible=True):
    s = Scene(400, 300)
    s.release_to_players()
    s.set_grid(Grid(0, 0, 50))
    s.reveal_all()
    t = s.create_token(125, 125, "#d03030")
    s.set_visibility(t.id, visible)
    return s, t.id


# --- Modell ---


def test_set_and_clear_notes():
    s, tid = scene_with_token()
    s.mark_saved()
    s.set_token_notes(tid, "Taktik: flieht bei halben TP\n")
    assert s.tokens[tid].notes == "Taktik: flieht bei halben TP"  # Leerraum am Ende weg
    assert s.has_unsaved_changes
    s.set_token_notes(tid, "   \n\n ")
    assert s.tokens[tid].notes == ""  # nur Leerraum heißt keine Notiz


def test_notes_length_limit_counts_like_python():
    s, tid = scene_with_token()
    s.set_token_notes(tid, "🐉" * NOTES_MAX)  # Emoji zählt als ein Zeichen
    with pytest.raises(ValueError, match="zu lang"):
        s.set_token_notes(tid, "x" * (NOTES_MAX + 1))
    assert s.tokens[tid].notes == "🐉" * NOTES_MAX  # abgelehnt, nicht gekürzt


def test_duplicate_copies_notes():
    s, tid = scene_with_token()
    s.set_token_notes(tid, "Beute: 12 GM")
    copy = s.duplicate_token(tid)
    assert copy.notes == "Beute: 12 GM"


# --- Informationsschutz (Kennwort-Tests) ---


def test_notes_never_in_snapshot_on_any_path(tmp_path):
    s, tid = scene_with_token(visible=False)
    s.set_token_notes(tid, f"{SECRET} Falle im Gang")
    assert SECRET not in repr(project(s))
    s.set_visibility(tid, True)  # sichtbar schalten
    assert SECRET not in repr(project(s))
    copy = s.duplicate_token(tid)
    s.set_visibility(copy.id, True)
    assert SECRET not in repr(project(s))
    file = tmp_path / "scene.json"
    save_scene(s, tmp_path / "karte.png", file, tmp_path)
    loaded = load_scene(file, tmp_path).scene
    assert loaded.tokens[tid].notes.startswith(SECRET)  # DM behält sie
    loaded.release_to_players()
    assert SECRET not in repr(project(loaded))


# --- Speichern und Laden (Befunde H2, H3) ---


def test_notes_roundtrip_and_absent_when_empty(tmp_path):
    s, tid = scene_with_token()
    other = s.create_token(225, 125, "#3050d0").id
    s.set_token_notes(tid, "Zeile 1\nZeile 2 <b>kein HTML</b>")
    file = tmp_path / "scene.json"
    save_scene(s, tmp_path / "karte.png", file, tmp_path)
    data = {t["id"]: t for t in json.loads(file.read_text(encoding="utf-8"))["tokens"]}
    assert data[tid]["notes"] == "Zeile 1\nZeile 2 <b>kein HTML</b>"
    assert "notes" not in data[other]
    loaded = load_scene(file, tmp_path)
    assert loaded.scene.tokens[tid].notes == "Zeile 1\nZeile 2 <b>kein HTML</b>"
    assert loaded.warnings == []


def test_too_long_notes_load_fully_with_warning(tmp_path):
    s, tid = scene_with_token()
    file = tmp_path / "scene.json"
    save_scene(s, tmp_path / "karte.png", file, tmp_path)
    data = json.loads(file.read_text(encoding="utf-8"))
    data["tokens"][0]["notes"] = "x" * (NOTES_MAX + 50)
    file.write_text(json.dumps(data), encoding="utf-8")
    loaded = load_scene(file, tmp_path)
    assert len(loaded.scene.tokens[tid].notes) == NOTES_MAX + 50
    assert len(loaded.warnings) == 1 and "länger" in loaded.warnings[0]


@pytest.mark.parametrize("notes", [5, None, ["a"], {"a": 1}])
def test_notes_wrong_type_rejected(tmp_path, notes):
    s, _ = scene_with_token()
    file = tmp_path / "scene.json"
    save_scene(s, tmp_path / "karte.png", file, tmp_path)
    data = json.loads(file.read_text(encoding="utf-8"))
    data["tokens"][0]["notes"] = notes
    file.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_scene(file, tmp_path)


# --- DM-Fenster ---


@pytest.fixture
def app(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, 50))
    a.scene.reveal_all()
    t = a.scene.create_token(125, 125, "#d03030")
    a.scene.set_visibility(t.id, True)
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    qapp.processEvents()
    yield a, t.id
    a.player_window.close()
    a.dm_window.hide()


def find_action(menu, text):
    return next(a for a in menu.actions() if a.text() == text)


def test_edit_notes_via_menu(app, monkeypatch):
    a, tid = app
    seen = []
    monkeypatch.setattr(a.dm_window, "ask_notes", lambda cur: seen.append(cur) or "Goblin-Boss")
    find_action(a.dm_window.token_menu(tid), "Notiz bearbeiten …").trigger()
    assert seen == [""]
    assert a.scene.tokens[tid].notes == "Goblin-Boss"
    monkeypatch.setattr(a.dm_window, "ask_notes", lambda cur: None)  # Abbrechen
    find_action(a.dm_window.token_menu(tid), "Notiz bearbeiten …").trigger()
    assert a.scene.tokens[tid].notes == "Goblin-Boss"


def test_mark_and_tooltip_only_with_notes(app):
    a, tid = app
    item = a.dm_renderer.items[tid]
    assert item.notes_mark is None and item.toolTip() == ""
    a.scene.set_token_notes(tid, "Taktik")
    assert isinstance(item.notes_mark, DmNotesMark)
    assert "Taktik" in item.toolTip()
    a.scene.set_token_notes(tid, "")
    assert item.notes_mark is None and item.toolTip() == ""
    assert not any(isinstance(i, DmNotesMark) for i in a.dm_renderer.scene.items())


@pytest.mark.parametrize("size", [0.5, 1.0, 4.0])
def test_mark_inside_token_and_ignores_clicks(app, size):
    a, tid = app
    a.scene.set_token_size(tid, size)
    a.scene.set_token_notes(tid, "x")
    item = a.dm_renderer.items[tid]
    mark = item.notes_mark
    assert mark.acceptedMouseButtons() == Qt.MouseButton.NoButton
    r = item.rect().width() / 2
    m = mark.rect()
    for corner in (m.topLeft(), m.topRight(), m.bottomLeft(), m.bottomRight()):
        assert (corner.x() ** 2 + corner.y() ** 2) ** 0.5 <= r + 1e-6  # ganz im Kreis
    assert m.width() > 0


def test_notes_never_in_player_window(app):
    a, tid = app
    a.scene.set_token_notes(tid, f"{SECRET} Falle")
    for item in a.player_renderer.scene.items():
        assert item.toolTip() == ""
        assert not isinstance(item, DmNotesMark)
        for key in range(4):
            assert item.data(key) is None


def test_tooltip_is_escaped_and_short():
    tip = notes_tooltip("<Goblin-Anführer> <b>x</b>")
    assert "&lt;Goblin-Anführer&gt;" in tip and "<b>x</b>" not in tip
    long_tip = notes_tooltip("q" * 500)  # "q" kommt im HTML-Rahmen nicht vor
    assert long_tip.count("q") == 200 and "…" in long_tip
    assert notes_tooltip("") == ""


def test_no_tooltip_while_brushing_or_calibrating(app):
    a, _ = app
    view = a.dm_window.view
    event = QHelpEvent(QEvent.Type.ToolTip, QPoint(10, 10), QPoint(10, 10))
    a.dm_window.start_brush()
    assert view.viewportEvent(event) is True and not event.isAccepted()
    a.dm_window.stop_brush()
    a.dm_window.start_calibration()
    event = QHelpEvent(QEvent.Type.ToolTip, QPoint(10, 10), QPoint(10, 10))
    assert view.viewportEvent(event) is True and not event.isAccepted()


def test_right_click_on_mark_opens_token_menu(app, monkeypatch):
    from PySide6.QtGui import QContextMenuEvent

    a, tid = app
    a.scene.set_token_notes(tid, "x")
    view = a.dm_window.view
    mark = a.dm_renderer.items[tid].notes_mark
    center = mark.mapToScene(mark.rect().center())
    seen = []
    # Ersatz direkt in der View: Sie hält die Menüfunktion seit dem Start fest
    monkeypatch.setattr(view, "_on_context", lambda x, y, t, e: seen.append(t))
    pos = view.mapFromScene(QPointF(center))
    global_pos = view.viewport().mapToGlobal(pos)
    view.contextMenuEvent(QContextMenuEvent(QContextMenuEvent.Reason.Mouse, pos, global_pos))
    assert seen == [tid]


# --- Dialog (Befund M1) ---


def test_dialog_counts_and_blocks_ok_when_too_long(qapp):
    dialog = NotesDialog(None, "abc")
    ok = dialog.buttons.button(QDialogButtonBox.StandardButton.Ok)
    assert ok.isEnabled() and "3 / 2000" in dialog.counter.text()
    dialog.editor.setPlainText("🐉" * NOTES_MAX)
    assert ok.isEnabled()  # Emoji zählt wie im Modell als ein Zeichen
    dialog.editor.setPlainText("x" * (NOTES_MAX + 1))
    assert not ok.isEnabled() and "zu lang" in dialog.counter.text()
    assert dialog.text() == "x" * (NOTES_MAX + 1)  # nichts geht verloren
    dialog.editor.setPlainText("x" * NOTES_MAX + "   \n")  # Leerraum am Ende zählt nicht
    assert ok.isEnabled()


def test_dialog_has_dm_window_as_parent(app, monkeypatch):
    import dnd_tool.ui_dm.window as w

    a, tid = app
    parents = []
    monkeypatch.setattr(w.NotesDialog, "exec", lambda self: parents.append(self.parent()) or 0)
    a.dm_window.edit_notes(tid)
    assert parents == [a.dm_window]
