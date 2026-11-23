"""Tests für Einheit 25b: Fog-Rückgängig, verzögerte Tür, Schalter speichern."""

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import EVENT_SWITCH_ON, FOG_UNDO_STEPS, Scene, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.storage.scene_file import autosave_file, load_scene, save_scene  # noqa: E402

LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier
CELL = 50
ROOMS = [
    Wall("a", 100, 100, 300, 100),
    Wall("b", 300, 100, 300, 150),
    Wall("t", 300, 150, 300, 200, DOOR),
    Wall("c", 300, 200, 300, 250),
    Wall("d", 300, 250, 100, 250),
    Wall("e", 100, 250, 100, 100),
    Wall("r1", 300, 100, 390, 100),
    Wall("r2", 390, 100, 390, 250),
    Wall("r3", 390, 250, 300, 250),
]

# Zweite Tür "u" in der rechten Wand des rechten Raums (M3 zu 25b)
TWO_DOORS = [
    *(w for w in ROOMS if w.id != "r2"),
    Wall("r2a", 390, 100, 390, 150),
    Wall("u", 390, 150, 390, 200, DOOR),
    Wall("r2c", 390, 200, 390, 250),
]


def known(scene, x, y):
    return not scene.fog.is_covered(x, y)


def stroke(scene, x, y, radius=20, reveal=True):
    scene.begin_fog_step()
    scene.paint_circles([(x, y)], radius, reveal=reveal)
    scene.end_fog_step()


def auto_scene():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    scene.set_vision_provider(vision_provider(scene))
    scene.set_walls(ROOMS)
    scene.add_token(Token("pc", 175, 175, "#30a040", True, 40, gives_vision=True))
    return scene


# --- Fog-Rückgängig nur für die Punkte des Strichs (F7, E-065, E-067) ---


def test_undo_keeps_memory_since_the_stroke():
    scene = auto_scene()
    scene.release_to_players()
    stroke(scene, 50, 50)  # Pinsel außerhalb der Räume
    scene.set_auto_vision(True)  # Gedächtnis des Raums entsteht danach
    assert known(scene, 50, 50) and known(scene, 200, 175)
    assert scene.undo_fog()
    assert not known(scene, 50, 50)  # der Strich ist zurück
    assert known(scene, 200, 175)  # das Gedächtnis seit dem Strich bleibt


def test_undo_covers_overlap_that_memory_did_not_change():
    """Folge der Regel (Plan 25b): Hat der Strich einen Punkt aufgedeckt, den das
    Gedächtnis später auch sieht, ist er unverändert und geht mit zurück."""
    scene = auto_scene()
    scene.release_to_players()
    stroke(scene, 200, 175, radius=20)
    scene.set_auto_vision(True)
    assert scene.undo_fog()
    assert not known(scene, 200, 175)  # Überlappung zurückgenommen
    assert known(scene, 120, 120)  # übriges Gedächtnis bleibt


def test_undo_of_cover_keeps_points_memory_reopened():
    scene = auto_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)  # Raum im Gedächtnis
    stroke(scene, 200, 175, radius=30, reveal=False)  # DM deckt im Raum zu
    assert not known(scene, 200, 175)
    scene.begin_move(["pc"])
    scene.move_token("pc", 150, 160)
    scene.end_move()  # Ablegen: Gedächtnis deckt den Bereich wieder auf
    assert known(scene, 200, 175)
    before = scene.fog.mask_copy()
    # Rückgängig: die Punkte sind seit dem Strich verändert, nichts passiert an ihnen
    scene.undo_fog()
    changed = scene.fog.mask_copy() != before
    assert not changed[int(175 // 4), int(200 // 4)]


def test_redo_and_undo_keep_memory_from_in_between():
    """Größtes Risiko 25b: Wiederholen und erneutes Rückgängig ändern nur die Punkte, die
    sie selbst gesetzt haben. Gedächtnis dazwischen übersteht beides."""
    scene = Scene(400, 300)
    stroke(scene, 100, 100, radius=30)  # A aufdecken
    scene.undo_fog()  # A wieder zu
    scene.reveal_circle(100, 100, 10)  # Mitte ohne Verlauf auf (wie Gedächtnis)
    assert scene.redo_fog()  # A erneut: der Ring wird aufgedeckt, die Mitte ist schon auf
    assert known(scene, 100, 100) and known(scene, 125, 100)
    assert scene.undo_fog()  # nimmt nur den Ring zurück, den Wiederholen gesetzt hat
    assert known(scene, 100, 100)  # Mitte bleibt: sie kam aus dem Gedächtnis
    assert not known(scene, 125, 100)


def test_redo_skips_points_revealed_meanwhile_and_does_not_cover():
    scene = Scene(400, 300)
    stroke(scene, 100, 100, radius=30, reveal=True)
    stroke(scene, 100, 100, radius=30, reveal=False)  # Schritt 2: wieder zu
    scene.undo_fog()  # Schritt 2 zurück: A offen
    scene.cover_circle(100, 100, 10)  # Mitte seitdem zu (ohne Verlauf)
    scene.redo_fog()  # Schritt 2 erneut: deckt nur zu, was noch offen war
    assert not known(scene, 100, 100) and not known(scene, 125, 100)


def test_cover_all_and_reveal_all_are_steps_with_limit():
    scene = Scene(400, 300)
    scene.reveal_all()
    scene.cover_all()
    assert scene.undo_fog() and scene.fog.all_revealed
    assert scene.undo_fog() and scene.fog.all_covered
    assert not scene.undo_fog()
    for i in range(FOG_UNDO_STEPS + 5):
        stroke(scene, 10 + i * 12, 150, radius=5)
    count = 0
    while scene.undo_fog():
        count += 1
    assert count == FOG_UNDO_STEPS


def test_step_memory_is_packed_bits():
    scene = Scene(4800, 4000)
    scene.reveal_all()
    changed, after = scene._fog_undo[-1]
    assert isinstance(changed, bytes) and len(changed) == (1200 * 1000 + 7) // 8


def test_stroke_there_and_back_undo_keeps_it_covered():
    """H1 zu 25b: Aufdecken und mit Umschalt im selben Zug wieder zudecken. Strg+Z darf
    den Punkt nicht aufdecken, er war vor dem Strich zu."""
    scene = Scene(400, 300)
    scene.begin_fog_step()
    scene.paint_circles([(100, 100)], 20, reveal=True)
    scene.paint_circles([(100, 100)], 20, reveal=False)  # zurück mit Umschalt
    scene.paint_circles([(250, 100)], 20, reveal=True)  # der Schritt bleibt nicht leer
    scene.end_fog_step()
    assert scene.undo_fog()
    assert not known(scene, 100, 100)
    assert scene.fog.all_covered


def test_memory_during_stroke_survives_undo():
    """N1 zu 25b: Strich deckt im Raum zu, das Gedächtnis deckt im selben Zug wieder
    auf. Der Punkt war vor dem Strich offen und bleibt es nach Strg+Z."""
    scene = auto_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)  # Raum im Gedächtnis
    scene.begin_fog_step()
    scene.paint_circles([(200, 175)], 30, reveal=False)
    assert not known(scene, 200, 175)
    scene.begin_move(["pc"])
    scene.move_token("pc", 150, 160)
    scene.end_move()  # Ablegen mitten im Strich: Gedächtnis deckt wieder auf
    scene.paint_circles([(50, 50)], 10, reveal=True)  # weiterer Tupfer desselben Strichs
    scene.end_fog_step()
    assert known(scene, 200, 175)
    assert scene.undo_fog()
    assert known(scene, 200, 175)
    assert not known(scene, 50, 50)


def test_memory_outside_the_stroke_is_not_part_of_it():
    """N1 zu 25b, Gegenstück: Gedächtnis mitten im Strich an Punkten, die der Strich nie
    berührt, gehört nicht zum Schritt (Schnittmenge, nicht nur Anfang gegen Ende)."""
    scene = auto_scene()
    scene.release_to_players()
    scene.begin_fog_step()
    scene.paint_circles([(50, 50)], 10, reveal=True)
    scene.set_auto_vision(True)  # Gedächtnis des Raums entsteht mitten im Strich
    scene.paint_circles([(60, 50)], 10, reveal=True)
    scene.end_fog_step()
    assert scene.undo_fog()
    assert not known(scene, 50, 50)
    assert known(scene, 200, 175)


def test_redo_during_stroke_keeps_rest_one_step():
    scene = Scene(400, 300)
    stroke(scene, 60, 150)
    scene.undo_fog()
    scene.begin_fog_step()
    assert scene.redo_fog()  # vor dem ersten Tupfer
    scene.paint_circles([(150, 150)], 20, reveal=True)
    scene.paint_circles([(250, 150)], 20, reveal=True)
    scene.end_fog_step()
    assert scene.undo_fog()
    assert not known(scene, 150, 150) and not known(scene, 250, 150)
    assert known(scene, 60, 150)


def test_undo_during_stroke_keeps_rest_one_step():
    """N4 zu 25b: Strg+Z mitten im Zug, der Rest des Zugs ist ein Schritt."""
    scene = Scene(400, 300)
    scene.begin_fog_step()
    scene.paint_circles([(60, 150)], 20, reveal=True)
    assert scene.undo_fog()
    assert not known(scene, 60, 150)
    scene.paint_circles([(150, 150)], 20, reveal=True)
    scene.paint_circles([(250, 150)], 20, reveal=True)
    scene.end_fog_step()
    assert scene.undo_fog()
    assert not known(scene, 150, 150) and not known(scene, 250, 150)
    assert scene.redo_fog()
    assert known(scene, 150, 150) and known(scene, 250, 150)


def test_undo_finishes_open_stroke_first():
    scene = Scene(400, 300)
    scene.begin_fog_step()
    scene.paint_circles([(100, 100)], 20, reveal=True)
    assert scene.can_undo_fog
    assert scene.undo_fog()
    assert scene.fog.all_covered


# --- Schalter speichern (E-076) ---


@pytest.fixture
def base(tmp_path):
    (tmp_path / "karte.png").write_bytes(b"x")
    return tmp_path


def test_auto_vision_saved_loaded_without_memory(base, monkeypatch):
    scene = auto_scene()
    scene.set_auto_vision(True)
    assert scene.keeps_format3
    file = base / "s" / "scene.json"
    save_scene(scene, base / "karte.png", file, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["format"] == 3 and data["auto_vision"] is True
    # Laden setzt direkt, ohne set_auto_vision und ohne Ereignis (Prüfbefund zu :163)
    events = []
    original = Scene._remember
    monkeypatch.setattr(Scene, "_remember", lambda s, e: (events.append(e), original(s, e)))

    def forbidden(self, on):
        raise AssertionError("Laden darf set_auto_vision nicht aufrufen")

    monkeypatch.setattr(Scene, "set_auto_vision", forbidden)
    loaded = load_scene(file, base).scene
    assert loaded.auto_vision and not loaded.players_released
    assert loaded.fog.all_covered  # Laden schreibt kein Gedächtnis
    assert EVENT_SWITCH_ON not in events


def test_format2_ignores_auto_vision(base):
    scene = Scene(400, 300)  # ohne Wände und Spielerfigur: Format 2
    file = base / "s2" / "scene.json"
    save_scene(scene, base / "karte.png", file, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["format"] == 2
    data["auto_vision"] = True
    file.write_text(json.dumps(data), encoding="utf-8")
    assert not load_scene(file, base).scene.auto_vision


def test_auto_vision_off_not_written_and_wrong_type_rejected(base):
    scene = auto_scene()
    file = base / "s" / "scene.json"
    save_scene(scene, base / "karte.png", file, base)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert "auto_vision" not in data
    assert not load_scene(file, base).scene.auto_vision
    data["auto_vision"] = "ja"
    file.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="auto_vision"):
        load_scene(file, base)


# --- Verzögerte Tür (W3, E-067, M-B) ---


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
    a.scene.set_grid(Grid(0, 0, CELL))
    a.scene.set_walls(ROOMS)
    a.scene.add_token(Token("pc", 175, 175, "#30a040", True, 40, gives_vision=True))
    a.scene.release_to_players()
    a.scene.set_auto_vision(True)
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(200, 150)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def vp(win, x, y) -> QPoint:
    return win.view.mapFromScene(x, y)


def wait_for_door():
    QTest.qWait(QApplication.doubleClickInterval() + 100)


def test_open_is_delayed_then_memory(app):
    win = app.dm_window
    QTest.mouseClick(win.view.viewport(), LEFT, NO, vp(win, 300, 175))
    assert not app.scene.walls["t"].open and not known(app.scene, 345, 175)
    assert "öffnet" in win.statusBar().currentMessage()
    wait_for_door()
    assert app.scene.walls["t"].open and known(app.scene, 345, 175)


def test_real_double_click_keeps_door_closed_without_memory(app):
    """E-067, M2 und N-D: Ein versehentlicher Doppelklick schreibt nichts."""
    win = app.dm_window
    viewport = win.view.viewport()
    # Folge eines echten Doppelklicks unter Windows: Drücken, Loslassen, Doppelklick,
    # Loslassen (QTest.mouseDClick schickt nur das Doppelklick-Ereignis)
    QTest.mouseClick(viewport, LEFT, NO, vp(win, 300, 175))
    QTest.mouseDClick(viewport, LEFT, NO, vp(win, 300, 175))
    QTest.mouseRelease(viewport, LEFT, NO, vp(win, 300, 175))
    wait_for_door()
    assert not app.scene.walls["t"].open
    assert not known(app.scene, 345, 175)
    assert "bleibt zu" in win.statusBar().currentMessage()


def test_close_is_immediate(app):
    app.scene.toggle_door("t")  # direkt offen
    win = app.dm_window
    QTest.mouseClick(win.view.viewport(), LEFT, NO, vp(win, 300, 175))
    assert not app.scene.walls["t"].open


def test_menu_acts_immediately(app):
    """Entscheidung Emil im Chat (2026-11-23, M2 zu 25b): Das Menü wartet nicht mehr."""
    win = app.dm_window
    menu = win.context_menu(300, 175, None)
    assert menu.actions()[0].text() == "Tür öffnen"
    menu.actions()[0].trigger()
    assert app.scene.walls["t"].open and known(app.scene, 345, 175)


def test_menu_during_wait_opens_not_cancels(app):
    win = app.dm_window
    win.toggle_door("t")  # wartet
    win.context_menu(300, 175, None).actions()[0].trigger()  # "Tür öffnen"
    assert app.scene.walls["t"].open
    assert "bleibt zu" not in win.statusBar().currentMessage()
    wait_for_door()
    assert app.scene.walls["t"].open  # kein zweites Umschalten aus dem Timer


def test_menu_open_then_close_during_wait_stays_closed(app):
    """Das Menü verwirft die wartende Tür, sonst öffnet der Timer sie später wieder."""
    win = app.dm_window
    win.toggle_door("t")  # wartet
    win.context_menu(300, 175, None).actions()[0].trigger()  # "Tür öffnen"
    win.context_menu(300, 175, None).actions()[0].trigger()  # "Tür schließen"
    assert not app.scene.walls["t"].open
    wait_for_door()
    assert not app.scene.walls["t"].open


def test_menu_label_wins_if_door_opened_meanwhile(app):
    win = app.dm_window
    menu = win.context_menu(300, 175, None)  # zeigt "Tür öffnen"
    win.toggle_door("t")
    wait_for_door()  # Tür geht im Hintergrund auf
    assert app.scene.walls["t"].open
    menu.actions()[0].trigger()
    assert app.scene.walls["t"].open  # "Tür öffnen" schließt nicht


def test_double_click_on_open_door_closes_without_reopening(app):
    """M1 zu 25b: Erster Klick schließt, der Doppelklick danach öffnet nicht wieder."""
    app.scene.toggle_door("t")
    win = app.dm_window
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, vp(win, 300, 175))
    assert not app.scene.walls["t"].open
    mask = app.scene.fog.mask_copy()
    QTest.mouseDClick(viewport, LEFT, NO, vp(win, 300, 175))
    QTest.mouseRelease(viewport, LEFT, NO, vp(win, 300, 175))
    wait_for_door()
    assert not app.scene.walls["t"].open
    assert (app.scene.fog.mask_copy() == mask).all()  # Gedächtnis unverändert


def test_three_fast_clicks_keep_door_closed(app):
    """N3 zu 25b: Der dritte Klick kommt als normales Drücken und wird geschluckt."""
    win = app.dm_window
    viewport = win.view.viewport()
    QTest.mouseClick(viewport, LEFT, NO, vp(win, 300, 175))
    QTest.mouseDClick(viewport, LEFT, NO, vp(win, 300, 175))
    QTest.mouseRelease(viewport, LEFT, NO, vp(win, 300, 175))
    QTest.mouseClick(viewport, LEFT, NO, vp(win, 300, 175))
    wait_for_door()
    assert not app.scene.walls["t"].open and not known(app.scene, 345, 175)


def test_click_after_block_time_works_again(app):
    app.scene.toggle_door("t")
    win = app.dm_window
    win.toggle_door("t")  # schließt, Sperre beginnt
    wait_for_door()
    win.toggle_door("t")  # nach der Doppelklick-Zeit: normales Öffnen
    wait_for_door()
    assert app.scene.walls["t"].open


def test_other_door_opens_pending_one_immediately(app):
    """M3 zu 25b: Ein Klick auf eine andere Tür ist kein Doppelklick auf die erste."""
    app.scene.set_walls(TWO_DOORS)
    win = app.dm_window
    win.toggle_door("t")
    win.toggle_door("u")
    assert app.scene.walls["t"].open and not app.scene.walls["u"].open
    wait_for_door()
    assert app.scene.walls["u"].open


def test_pending_door_turned_into_wall(app):
    """N2 zu 25b: kein Fehler im Timer, die Wand bleibt Wand."""
    win = app.dm_window
    win.toggle_door("t")
    app.scene.remove_wall("t")
    win._door_timer.stop()
    win._open_pending_door()  # wie der Timer, Fehler käme hier direkt
    assert not app.scene.walls["t"].is_door


def test_wall_tool_discards_pending_door(app):
    win = app.dm_window
    win.toggle_door("t")
    win.action_walls_select.trigger()
    assert win._pending_door is None
    win.stop_wall_tool()
    wait_for_door()
    assert not app.scene.walls["t"].open


def test_autosave_writes_auto_vision(app):
    app.scene.reveal_circle(50, 50, 10)  # Änderung seit dem letzten Autosave
    app.autosave_tick()
    file = autosave_file(app.scenes_dir, app.scene_name)
    assert json.loads(file.read_text(encoding="utf-8"))["auto_vision"] is True


def test_door_click_finishes_glide_first(app):
    app.dm_renderer.items["pc"].setSelected(True)
    app.dm_window.step_selected(1, 0)  # gleitet
    assert app.dm_renderer.gliding
    app.dm_window.toggle_door("t")
    assert not app.dm_renderer.gliding and app.scene.moving is None


def test_scene_switch_discards_pending_door(app, tmp_path):
    win = app.dm_window
    old = app.scene
    win.toggle_door("t")
    image = QImage(200, 100, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    other = tmp_path / "neu.png"
    image.save(str(other))
    app.open_map(other)
    wait_for_door()
    assert not old.walls["t"].open


def test_switch_on_in_format2_asks(app, format3_answer, auto_vision_off_answer):
    win = app.dm_window
    app.scene.set_auto_vision(False)
    app.scene.keeps_format3 = False
    format3_answer["format3"] = False
    win.action_auto_vision.trigger()
    assert not app.scene.auto_vision and format3_answer["asked"] == 1
    format3_answer["format3"] = True
    win.action_auto_vision.trigger()
    assert app.scene.auto_vision and app.scene.keeps_format3


def test_whole_stroke_is_one_step():
    scene = Scene(400, 300)
    scene.begin_fog_step()
    for x in (60, 120, 180):
        scene.paint_circles([(x, 150)], 20, reveal=True)
    scene.end_fog_step()
    assert scene.undo_fog()
    assert scene.fog.all_covered  # alle drei Tupfer mit einem Rückgängig
    assert not scene.undo_fog()


def test_new_step_clears_redo():
    scene = Scene(400, 300)
    stroke(scene, 100, 100)
    scene.undo_fog()
    stroke(scene, 300, 200)  # neuer Schritt
    assert not scene.can_redo_fog and not scene.redo_fog()
    assert not known(scene, 100, 100)
