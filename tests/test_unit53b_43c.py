"""Tests zu Plan 53b: Testlücken T2 und T4 der Prüfung nach dem Bau zu 43c."""

import os
from dataclasses import replace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from tests.test_unit43 import app as app  # noqa: E402, F401  (Fixture)
from tests.test_unit43 import door_scene, level_at  # noqa: E402
from tests.test_unit43 import qapp as qapp  # noqa: E402, F401  (Fixture)
from tests.test_unit43c import fail_with_snapshot, token_items  # noqa: E402

from dnd_tool.core import scene as scene_module  # noqa: E402


def test_t2_memory_and_listener_fail_together(app, monkeypatch):
    """Gedächtnis und ein Listener scheitern beim Ablegen. Der Gedächtnisfehler geht
    weiter, der Listenerfehler an den Fehlerfang (error_sink), das Spielerfenster bekommt
    trotzdem den neuen Stand."""
    scene = app.scene
    _, figure = door_scene(scene)
    sunk = []
    monkeypatch.setattr(scene_module, "error_sink", sunk.append)

    def failing_memory(event):
        raise MemoryError("Gedächtnis simuliert")

    def failing_listener():
        raise RuntimeError("Listener simuliert")

    monkeypatch.setattr(scene, "_remember", failing_memory)
    scene.begin_move([figure])
    scene.move_token(figure, 550, 300)
    scene.subscribe(failing_listener)
    with pytest.raises(MemoryError, match="Gedächtnis"):
        scene.end_move()
    assert [type(e) for e in sunk] == [RuntimeError]
    assert "Listener simuliert" in str(sunk[0])
    assert level_at(app.player_renderer._last_snapshot, 550, 350) == 2


def test_t4_new_display_values_apply_after_uncover(app, monkeypatch):
    """Nach dem Wiederaufdecken gelten die während des Fehlers gesetzten Anzeige-Werte."""
    renderer = app.player_renderer
    display = app.player_display()
    state, figure = fail_with_snapshot(app, monkeypatch)
    changed = replace(display, brightness=20, token_scale=150)
    app.player_window.set_display(changed)
    renderer.finish_fades()
    state["fail"] = False
    state["project_fails"] = False
    app.scene.set_player_grid_visible(True)
    renderer.finish_fades()
    assert not renderer.covered
    assert renderer._display.brightness == 20
    assert renderer._display.token_scale == 150
    assert renderer.items[figure] in token_items(renderer)
    after_uncover = renderer.items[figure].rect().width()
    # Zum Vergleich dasselbe Bild mit der alten Token-Größe
    app.player_window.set_display(display)
    renderer.finish_fades()
    normal = renderer.items[figure].rect().width()
    assert after_uncover == pytest.approx(normal * 1.5, rel=0.02)
