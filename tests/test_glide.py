"""Tests für Einheit 13: Gleiten beim Einrasten (Nachtrag T5)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.ui_dm.renderer import GLIDE_MS  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def app(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, 50))
    a.scene.reveal_all()
    ids = []
    for x in (125, 225):
        t = a.scene.create_token(x, 125, "#d03030")
        a.scene.set_visibility(t.id, True)
        ids.append(t.id)
    yield a, ids
    a.player_window.close()
    a.dm_window.hide()


def drop(app, ids, positions):
    """Ziehen simulieren: Grafik versetzen und loslassen."""
    r = app.dm_renderer
    r.drag_started()
    for token_id, (x, y) in zip(ids, positions, strict=True):
        item = r.items[token_id]
        item.setSelected(True)
        item.setPos(x, y)
    r.drag_finished()


def test_glide_ends_exactly_in_cell(app):
    a, ids = app
    drop(a, ids[:1], [(158, 142)])
    assert a.dm_renderer.gliding
    QTest.qWait(GLIDE_MS + 150)
    assert not a.dm_renderer.gliding
    token = a.scene.tokens[ids[0]]
    assert (token.x, token.y) == (175, 125)  # exakt, ohne Rundungsrest
    pos = a.player_renderer.items[ids[0]].pos()
    assert (pos.x(), pos.y()) == (175, 125)


def test_players_see_intermediate_positions(app):
    a, ids = app
    seen = []
    a.scene.subscribe(lambda: seen.append(a.player_renderer.items[ids[0]].pos().x()))
    drop(a, ids[:1], [(160, 125)])
    QTest.qWait(GLIDE_MS + 150)
    assert seen[-1] == 175
    assert any(160 < x < 175 for x in seen)  # Zwischenpositionen kamen bei den Spielern an


def test_save_during_glide_gets_end_position(app, monkeypatch):
    a, ids = app
    drop(a, ids[:1], [(158, 142)])
    assert a.dm_renderer.gliding
    monkeypatch.setattr(a.dm_window, "ask_scene_name", lambda s: "Gleiten")
    assert a.save()
    from dnd_tool.storage.scene_file import load_scene, scene_file

    loaded = load_scene(scene_file(a.scenes_dir, "Gleiten"), a.base_dir).scene
    assert (loaded.tokens[ids[0]].x, loaded.tokens[ids[0]].y) == (175, 125)
    assert not a.dm_renderer.gliding


def test_autosave_during_glide_gets_end_position(app):
    a, ids = app
    drop(a, ids[:1], [(158, 142)])
    a.autosave_tick()
    assert not a.dm_renderer.gliding
    assert (a.scene.tokens[ids[0]].x, a.scene.tokens[ids[0]].y) == (175, 125)


def test_grabbing_during_glide_stops_at_current_place(app):
    a, ids = app
    drop(a, ids[:1], [(160, 125)])
    QTest.qWait(GLIDE_MS // 3)
    a.dm_renderer.drag_started()  # neu gegriffen
    assert not a.dm_renderer.gliding
    x = a.scene.tokens[ids[0]].x
    QTest.qWait(GLIDE_MS + 100)
    assert a.scene.tokens[ids[0]].x == x  # gleitet nicht weiter
    a.dm_renderer.drag_finished()


def test_multiple_tokens_glide_together(app):
    a, ids = app
    drop(a, ids, [(158, 142), (262, 141)])
    QTest.qWait(GLIDE_MS + 150)
    assert (a.scene.tokens[ids[0]].x, a.scene.tokens[ids[0]].y) == (175, 125)
    assert (a.scene.tokens[ids[1]].x, a.scene.tokens[ids[1]].y) == (275, 125)


def test_no_glide_when_already_in_cell_or_without_grid(app):
    a, ids = app
    drop(a, ids[:1], [(125, 125)])
    assert not a.dm_renderer.gliding
    a.scene.set_grid(None)
    drop(a, ids[:1], [(131, 133)])
    assert not a.dm_renderer.gliding
    assert (a.scene.tokens[ids[0]].x, a.scene.tokens[ids[0]].y) == (131, 133)


def test_hidden_token_stays_hidden_while_gliding(app):
    a, ids = app
    a.scene.set_visibility(ids[1], False)
    hits = []
    a.scene.subscribe(lambda: hits.append(ids[1] in a.player_renderer.items))
    drop(a, ids[1:], [(262, 141)])
    QTest.qWait(GLIDE_MS + 150)
    assert hits and not any(hits)


def test_deleted_token_during_glide(app):
    a, ids = app
    drop(a, ids[:1], [(158, 142)])
    a.scene.remove_token(ids[0])
    QTest.qWait(GLIDE_MS + 150)  # kein Fehler
    assert ids[0] not in a.scene.tokens
