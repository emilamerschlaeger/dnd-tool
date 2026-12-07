"""Tests für Plan 43c: Nacharbeit nach der Prüfung nach dem Bau zu 43b. H1 neue
Anzeige-Werte decken nach einem Fehler nicht wieder auf, M1 nach einem Fehler keine Tokens
(auch keine Spielerfiguren über der Fog-Fläche) und leerer Zuschnitt, M2 jeder Listener wird
erreicht, auch nach einem Fehler eines früheren Listeners oder des Gedächtnisses."""

import os
from dataclasses import replace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from tests.test_unit43 import app as app  # noqa: E402, F401  (Fixture)
from tests.test_unit43 import door_scene, failing_provider, level_at  # noqa: E402
from tests.test_unit43 import qapp as qapp  # noqa: E402, F401  (Fixture)
from tests.test_unit43b import (  # noqa: E402
    MH,
    MW,
    assert_fully_covered,
    failing_project,
    renderer_with_fades,
    snapshot,
)

from dnd_tool.core.player_snapshot import PlayerToken  # noqa: E402
from dnd_tool.ui_player.renderer import PlayerRenderer, PlayerTokenItem  # noqa: E402


def token_items(renderer: PlayerRenderer) -> list:
    return [i for i in renderer.scene.items() if isinstance(i, PlayerTokenItem)]


def fail_with_snapshot(app, monkeypatch) -> tuple[dict, str]:
    """Tür offen, Figur sieht den Raum unten. Dann scheitern Sicht und Snapshot beim
    Schließen der Tür: Das Spielerfenster ist zugedeckt."""
    scene = app.scene
    state = failing_provider(scene)
    failing_project(monkeypatch, state)
    door, figure = door_scene(scene)
    assert token_items(app.player_renderer)  # die Spielerfigur ist zu sehen
    state["fail"] = True
    state["project_fails"] = True
    with pytest.raises(MemoryError, match="^simuliert$"):  # der Fehler der Sicht gewinnt
        scene.toggle_door(door)
    assert app.player_renderer.covered
    return state, figure


# --- H1: Anzeige-Werte nach einem Fehler ---


def test_h1_display_change_after_error_stays_covered(app, monkeypatch):
    """Über das echte Spielerfenster: Helligkeit und Token-Größe ändern zeichnet nicht den
    alten Stand mit offener Tür wieder."""
    state, _ = fail_with_snapshot(app, monkeypatch)
    renderer = app.player_renderer
    display = app.player_display()
    app.player_window.set_display(replace(display, brightness=20, token_scale=150))
    renderer.finish_fades()
    assert_fully_covered(renderer)
    assert not token_items(renderer)
    # Nächste gelungene Benachrichtigung: wieder offen, mit dem neuen Stand (Tür zu)
    state["fail"] = False
    state["project_fails"] = False
    app.scene.set_player_grid_visible(True)
    renderer.finish_fades()
    assert not renderer.covered
    assert level_at(renderer._last_snapshot, 125, 250) < 2
    assert token_items(renderer)


# --- M1: keine Tokens und leerer Zuschnitt nach einem Fehler ---


def test_m1_no_tokens_after_snapshot_error(app, monkeypatch):
    """Mit sichtbarem Monster, damit der Zuschnitt vor dem Fehler wirklich belegt ist
    (T1 der Prüfung nach dem Bau zu 43c)."""
    scene = app.scene
    state = failing_provider(scene)
    failing_project(monkeypatch, state)
    door, _ = door_scene(scene)
    monster = scene.create_token(300, 75, "#d03030")
    scene.set_visibility(monster.id, True)
    renderer = app.player_renderer
    assert monster.id in renderer.items
    assert not renderer.clip_layer.shape().isEmpty()
    state["fail"] = True
    state["project_fails"] = True
    with pytest.raises(MemoryError):
        scene.toggle_door(door)
    assert not renderer.items and not token_items(renderer)
    assert renderer.clip_layer.shape().isEmpty()


def test_43d_failed_token_cleanup_leaves_no_orphans(qapp, monkeypatch):
    """Plan 43d (M1 der Prüfung nach dem Bau zu 43c): Scheitert das Entfernen der Tokens
    mitten im Zudecken, bleibt jedes übrige Token bekannt. Der nächste gelungene Abgleich
    räumt es weg, kein verwaistes Token bleibt in der Szene."""
    renderer, levels = renderer_with_fades()
    tokens = (
        PlayerToken("p", 100, 100, "#00ff00", 100, b"", "", True),
        PlayerToken("m1", 300, 200, "#d03030", 100, b"", "", False),
        PlayerToken("m2", 400, 200, "#d03030", 100, b"", "", False),
    )
    renderer.apply(snapshot(levels, tokens, version=2))
    renderer.finish_fades()
    assert len(token_items(renderer)) == 3
    real_remove = renderer.scene.removeItem
    calls = {"n": 0}

    def remove(item):
        calls["n"] += 1
        if calls["n"] == 2:
            raise MemoryError("Entfernen simuliert")
        return real_remove(item)

    def failing(self, *args, **kwargs):
        raise MemoryError("simuliert")

    monkeypatch.setattr(renderer.scene, "removeItem", remove)
    monkeypatch.setattr(PlayerRenderer, "_dirty_tiles", failing)
    with pytest.raises(MemoryError):
        renderer.apply(snapshot(levels, tokens, version=3))
    assert renderer.covered
    # Jedes Token, das noch in der Szene liegt, ist bekannt
    known = set(map(id, renderer.items.values()))
    assert token_items(renderer) and all(id(i) in known for i in token_items(renderer))
    monkeypatch.undo()
    renderer.apply(snapshot(levels, (), version=4))
    renderer.finish_fades()
    assert not token_items(renderer)
    assert not renderer.covered


def test_m1_no_tokens_after_failed_switch_to_monster(qapp, monkeypatch):
    """Wechsel Spielerfigur zu Monster, update_from scheitert: Das Token bleibt nicht
    ungeschnitten über der Fog-Fläche stehen."""
    renderer, levels = renderer_with_fades()
    figure = PlayerToken("t", 100, 100, "#00ff00", 100, b"", "", True)
    other = PlayerToken("o", 400, 200, "#d03030", 100, b"", "", False)  # Zuschnitt nicht leer
    renderer.apply(snapshot(levels, (figure, other), version=2))
    renderer.finish_fades()
    assert token_items(renderer)
    assert not renderer.clip_layer.shape().isEmpty()

    def failing(self, *args, **kwargs):
        raise MemoryError("simuliert")

    monkeypatch.setattr(PlayerTokenItem, "update_from", failing)
    monster = replace(figure, player=False)
    with pytest.raises(MemoryError):
        renderer.apply(snapshot(levels, (monster, other), version=3))
    assert_fully_covered(renderer)
    assert not token_items(renderer)
    assert renderer.clip_layer.shape().isEmpty()
    monkeypatch.undo()
    renderer.apply(snapshot(levels, (monster,), version=4))
    renderer.finish_fades()
    assert not renderer.covered
    assert renderer.items["t"].parentItem() is renderer.clip_layer


def test_t2_abort_in_token_loop_clears_running_fades(qapp, monkeypatch):
    """Testlücke T2: Beim Abbruch in der Token-Schleife laufen echte Überblendungen."""
    renderer, levels = renderer_with_fades()
    renderer.apply(snapshot(levels, version=2))  # Aufdecken startet Überblendungen
    assert renderer._fades

    def failing(self, *args, **kwargs):
        raise MemoryError("simuliert")

    monkeypatch.setattr(PlayerTokenItem, "__init__", failing)
    token = PlayerToken("m", 100, 100, "#d03030", 100, b"", "", False)
    half = bytearray(MW * MH)
    with pytest.raises(MemoryError):
        renderer.apply(snapshot(bytes(half), (token,), version=3))
    assert_fully_covered(renderer)


# --- M2: jeder Listener wird erreicht ---


def test_m2_earlier_listener_error_still_reaches_player_window(app, capsys):
    """Ein Listener vor dem Spielerfenster scheitert (wie ein Fehler im DM-Renderer): Das
    Spielerfenster bekommt trotzdem den neuen Stand, Tür zu."""
    scene = app.scene
    door, _ = door_scene(scene)
    assert level_at(app.player_renderer._last_snapshot, 125, 250) == 2
    calls = []

    def broken():
        calls.append("broken")
        raise ValueError("DM-Renderer kaputt")

    def second():
        calls.append("second")
        raise RuntimeError("noch einer")

    scene._listeners[:0] = [broken, second]
    with pytest.raises(ValueError, match="DM-Renderer kaputt"):  # der erste Fehler
        scene.toggle_door(door)
    assert calls == ["broken", "second"]
    assert level_at(app.player_renderer._last_snapshot, 125, 250) < 2
    assert "noch einer" in capsys.readouterr().err  # der zweite auf der Konsole


def test_m2_memory_error_still_notifies(app, monkeypatch):
    """Scheitert das Schreiben des Gedächtnisses (Ablegen einer Figur), erfährt das
    Spielerfenster trotzdem den neuen Stand."""
    scene = app.scene
    _, figure = door_scene(scene)

    def failing(event):
        raise MemoryError("Gedächtnis simuliert")

    monkeypatch.setattr(scene, "_remember", failing)
    scene.begin_move([figure])
    scene.move_token(figure, 550, 300)  # Sicht rechnet bis zum Ablegen mit dem Start
    assert level_at(app.player_renderer._last_snapshot, 550, 350) < 2
    with pytest.raises(MemoryError, match="Gedächtnis"):
        scene.end_move()
    # Die neue Sicht am Ablageort kommt beim Spielerfenster an
    assert level_at(app.player_renderer._last_snapshot, 550, 350) == 2
