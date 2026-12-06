"""Tests für die automatische Sicht bei den Spielern (Einheit 25a, F3, F4, E-062 bis E-077)."""

import json
import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QMouseEvent, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.display import DisplaySettings  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import MASK_SCALE, Scene, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import PlayerRenderer  # noqa: E402

S = MASK_SCALE
CELL = 50
SECRET = "GEHEIM"
LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier

# Raum 100..300 x 100..250, Tür rechts (300, 150..200), dahinter ein zweiter Raum bis 390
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


def make_scene(walls=ROOMS):
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    scene.set_vision_provider(vision_provider(scene))
    scene.set_walls(walls)
    scene.add_token(Token("pc", 175, 175, "#d03030", True, gives_vision=True))
    return scene


def levels_of(snapshot):
    fog = snapshot.fog
    return np.frombuffer(fog.levels, dtype=np.uint8).reshape(fog.mask_height, fog.mask_width)


def level_at(snapshot, x, y):
    return int(levels_of(snapshot)[int(y // S), int(x // S)])


def ids(snapshot):
    return {t.id for t in snapshot.tokens}


def known_at(scene, x, y):
    return not scene.fog.is_covered(x, y)


# --- Snapshot und Whitelist ---


@pytest.mark.parametrize("auto", [False, True])
def test_levels_all_zero_when_not_released(auto):
    scene = make_scene()
    scene.reveal_all()
    scene.set_auto_vision(auto)
    assert not scene.players_released
    snapshot = project(scene)
    assert snapshot.fog.levels == bytes(len(snapshot.fog.levels)) and snapshot.tokens == ()


def test_secret_never_reaches_players_with_auto_vision():
    """Kennwort-Test über den ganzen Weg: Wände, Türen, Spielerfiguren, Monster."""
    scene = make_scene([*ROOMS, Wall(SECRET, 10, 10, 50, 10)])
    scene.add_token(Token(f"{SECRET}-monster", 345, 175, "#3050d0", True))  # hinter der Tür
    scene.add_token(Token(f"{SECRET}-versteckt", 150, 150, "#3050d0", False))
    scene.tokens["pc"].notes = SECRET
    scene.set_auto_vision(True)
    scene.release_to_players()
    text = repr(project(scene))
    assert SECRET not in text and "gives_vision" not in text and "notes" not in text


def test_levels_auto_off_is_like_today():
    scene = make_scene()
    scene.reveal_circle(150, 150, 30)
    scene.release_to_players()
    snapshot = project(scene)
    lv = levels_of(snapshot)
    assert set(np.unique(lv)) <= {0, 2}
    assert level_at(snapshot, 150, 150) == 2 and level_at(snapshot, 350, 50) == 0
    mask = np.frombuffer(snapshot.fog.mask, dtype=np.uint8).reshape(lv.shape)
    assert ((mask > 0) == (lv > 0)).all()  # Regel mask = levels > 0


def test_three_levels_with_auto_vision():
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)  # Ereignis: Gedächtnis des Raums
    scene.toggle_door("t")  # Ereignis: Gedächtnis des zweiten Raums
    scene.toggle_door("t")  # wieder zu: zweiter Raum nur noch erkundet
    snapshot = project(scene)
    assert level_at(snapshot, 200, 175) == 2  # im Raum, sichtbar
    assert level_at(snapshot, 345, 175) == 1  # hinter der geschlossenen Tür, erkundet
    assert level_at(snapshot, 50, 50) == 0  # nie gesehen


def test_all_covered_comes_from_levels():
    """Prüfbefund M1: Nach "Alles zudecken" sehen die Spieler die aktuelle Sicht."""
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.cover_all()
    snapshot = project(scene)
    assert not snapshot.fog.all_covered and level_at(snapshot, 200, 175) == 2
    assert level_at(snapshot, 345, 175) == 0


# --- Gedächtnis: nur vier Ereignisse, nur Sicht an und freigegeben ---


def test_memory_only_when_released_and_auto_on():
    scene = make_scene()
    scene.set_auto_vision(True)  # gesperrt: kein Gedächtnis
    assert not known_at(scene, 200, 175)
    scene.begin_move(["pc"])
    scene.move_token("pc", 225, 175)
    scene.end_move()  # Ablegen in gesperrter Szene: kein Gedächtnis
    assert not known_at(scene, 200, 175)
    scene.release_to_players()  # Ereignis "Szene zeigen"
    assert known_at(scene, 200, 175)


def test_memory_not_written_when_auto_off():
    scene = make_scene()
    scene.release_to_players()
    scene.begin_move(["pc"])
    scene.move_token("pc", 225, 175)
    scene.end_move()
    scene.toggle_door("t")
    assert scene.fog.all_covered


def test_walls_grid_and_wall_undo_write_no_memory():
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    before = scene.fog.mask_copy()
    scene.remove_wall("e")  # linke Wand weg: aktuelle Sicht wächst, Gedächtnis nicht
    assert (scene.fog.mask_copy() == before).all()
    assert level_at(project(scene), 50, 175) == 2  # aber die Spieler sehen es jetzt
    scene.undo_walls()
    scene.set_grid(Grid(0, 0, 60))
    assert (scene.fog.mask_copy() == before).all()


def test_wall_undo_never_opens_a_door_and_writes_no_memory():
    """Pflichttest: Ein Stand mit offener Tür im Verlauf öffnet die Tür beim Rückgängig
    nicht (E-151, B-01 der Analyse): Die Tür kommt geschlossen zurück, kein Gedächtnis."""
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.remove_wall("t")  # Tür wird Wand (Rückgängig-Schritt im Wand-Werkzeug)
    walls = dict(scene.walls)
    opened = {
        k: (Wall(k, w.x1, w.y1, w.x2, w.y2, DOOR, True) if k == "t" else w)
        for k, w in walls.items()
    }
    scene._wall_undo.append(opened)  # ein Stand mit offener Tür im Verlauf
    before = scene.fog.mask_copy()
    scene.undo_walls()
    assert scene.walls["t"].is_door and not scene.walls["t"].open
    assert (scene.fog.mask_copy() == before).all()


def test_listener_sees_memory_on_drop():
    """Pflichttest: Reihenfolge Sicht, Gedächtnis, Listener auch beim Ablegen (H3)."""
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    # Ecke des zweiten Raums hinter Wand b: von (175, 175) aus nicht zu sehen
    assert not known_at(scene, 310, 110)
    seen = []
    scene.subscribe(lambda: seen.append(known_at(scene, 310, 110)))
    scene.begin_move(["pc"])
    scene.move_token("pc", 325, 175)  # durch die offene Tür in den zweiten Raum
    scene.end_move()
    assert seen and seen[-1]


def test_release_with_new_memory_marks_unsaved():
    """Pflichttest (M3): Gedächtnis bei "Szene zeigen" ist eine Änderung."""
    scene = make_scene()
    scene.set_auto_vision(True)
    scene.mark_saved()
    scene.release_to_players()
    assert known_at(scene, 200, 175) and scene.has_unsaved_changes


def test_brush_cover_removes_memory_not_current_sight():
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.cover_circle(200, 175, 30)
    assert not known_at(scene, 200, 175)
    assert level_at(project(scene), 200, 175) == 2  # aktuelle Sicht bleibt (E-062)


def test_switch_off_locks_switch_on_does_not_unlock():
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.set_auto_vision(False)
    assert not scene.players_released
    scene.set_auto_vision(True)
    assert not scene.players_released  # Einschalten hebt die Sperre nicht auf (E-067)


# --- Token-Regel bei den Spielern ---


def test_token_rule_for_players():
    scene = make_scene()
    scene.add_token(Token("orc", 250, 150, "#3050d0", True))  # im Raum
    scene.add_token(Token("goblin", 345, 175, "#3050d0", True))  # hinter der Tür
    scene.add_token(Token("hidden_pc", 150, 220, "#30a040", False, gives_vision=True))
    scene.add_token(Token("far_pc", 50, 50, "#30a040", True, gives_vision=True))
    scene.release_to_players()
    scene.set_auto_vision(True)
    shown = ids(project(scene))
    assert {"pc", "orc", "far_pc"} <= shown  # Spielerfiguren ungefiltert
    assert "goblin" not in shown and "hidden_pc" not in shown


def test_monster_disappears_when_door_closes():
    """Pflichttest (H1): Monster bleibt stehen, die Tür geht zu, es verschwindet."""
    scene = make_scene()
    scene.add_token(Token("goblin", 345, 175, "#3050d0", True))
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    assert "goblin" in ids(project(scene))
    scene.toggle_door("t")
    assert "goblin" not in ids(project(scene))


def test_monster_dragged_into_unknown_vanishes_during_drag():
    """Pflichttest (H2): aktuelle Position, schon während des Ziehens."""
    scene = make_scene()
    scene.add_token(Token("orc", 250, 150, "#3050d0", True))
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.begin_move(["orc"])
    scene.move_token("orc", 345, 175)  # hinter die geschlossene Tür
    assert "orc" not in ids(project(scene))
    scene.end_move()


def test_monster_disappears_when_figure_walks_away():
    scene = make_scene()
    scene.add_token(Token("orc", 250, 150, "#3050d0", True))
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    scene.begin_move(["pc"])
    scene.move_token("pc", 345, 175)
    scene.end_move()
    scene.toggle_door("t")  # Tür zu, Figur im zweiten Raum
    assert "orc" not in ids(project(scene))


def test_fallback_without_vision_shows_memory_only():
    """Prüfbefund M2: Sicht an, aber keine Berechnung: nur Gedächtnis, keine Monster."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    scene.add_token(Token("pc", 175, 175, "#d03030", True, gives_vision=True))
    scene.add_token(Token("orc", 180, 180, "#3050d0", True))
    scene.reveal_circle(175, 175, 50)
    scene.release_to_players()
    scene.set_auto_vision(True)
    snapshot = project(scene)
    assert set(np.unique(levels_of(snapshot))) <= {0, 1}
    assert ids(snapshot) == {"pc"}


# --- Spieler-Renderer ---


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def white_map(width=400, height=300):
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    return QPixmap.fromImage(image)


def tile_pixel(renderer, x, y):
    tile = renderer._tiles[(x // 512, y // 512)]
    return QColor(tile.pixmap().toImage().pixel(x % 512, y % 512))


def test_renderer_three_levels_and_mix_with_fog_color(qapp):
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    scene.toggle_door("t")
    display = PlayerDisplay(fog_rgb="#1e1e1e", explored_dim=80)
    renderer = PlayerRenderer(white_map(), display)
    renderer.apply(project(scene))
    visible = tile_pixel(renderer, 202, 174)
    explored = tile_pixel(renderer, 346, 174)
    unknown = tile_pixel(renderer, 50, 50)
    assert visible.name() == "#ffffff"
    assert unknown.name() == "#1e1e1e"
    expected = round(255 * 0.2 + 0x1E * 0.8)
    assert abs(explored.red() - expected) <= 1
    assert explored.red() > unknown.red()  # erkundet nie dunkler als unbekannt (M5)


def test_renderer_recomputes_tile_when_level_goes_1_to_2(qapp):
    """Pflichttest (M6): Wechsel 1 auf 2 ohne Änderung der Maske."""
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    scene.toggle_door("t")
    renderer = PlayerRenderer(white_map())
    renderer.apply(project(scene))
    assert tile_pixel(renderer, 346, 174).name() != "#ffffff"
    rendered = renderer.tiles_rendered
    scene.toggle_door("t")  # zweiter Raum wieder sichtbar
    renderer.apply(project(scene))
    assert renderer.tiles_rendered > rendered
    assert tile_pixel(renderer, 346, 174).name() == "#ffffff"


def test_renderer_recomputes_when_dim_changes(qapp):
    """Pflichttest (M4): Die Abdunklung gehört zum Kachelstand."""
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    scene.toggle_door("t")
    renderer = PlayerRenderer(white_map(), PlayerDisplay(explored_dim=30))
    renderer.apply(project(scene))
    light = tile_pixel(renderer, 346, 174).red()
    renderer.set_display(PlayerDisplay(explored_dim=70))
    assert tile_pixel(renderer, 346, 174).red() < light


# --- Anzeige-Profil ---


def test_explored_dim_in_profile_and_old_file_without_field():
    settings, problems = DisplaySettings.from_dict(
        {**DisplaySettings().to_dict(), "explored_dim": 95}
    )
    assert settings.explored_dim == 80 and problems  # begrenzt
    old = DisplaySettings().to_dict()
    del old["explored_dim"]
    settings, problems = DisplaySettings.from_dict(old)
    assert settings.explored_dim == 50 and problems == []  # still Standard (N1)


# --- DM-Fenster ---


@pytest.fixture
def app(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, CELL))
    a.scene.set_walls(ROOMS)
    a.scene.add_token(Token("pc", 175, 175, "#d03030", True, gives_vision=True))
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(200, 150)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def press(win, key, modifiers=NO):
    win.activateWindow()
    QApplication.processEvents()
    QTest.keyClick(win.view, key, modifiers)
    QApplication.processEvents()


CTRL_SHIFT = Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier


def test_shortcut_switches_and_question_on_off(app, auto_vision_off_answer):
    win = app.dm_window
    app.scene.release_to_players()
    press(win, Qt.Key.Key_U, CTRL_SHIFT)
    assert app.scene.auto_vision and win.action_auto_vision.isChecked()
    assert "Gedächtnis entsteht" in win.statusBar().currentMessage()
    auto_vision_off_answer["off"] = False
    press(win, Qt.Key.Key_U, CTRL_SHIFT)
    assert app.scene.auto_vision and win.action_auto_vision.isChecked()  # abgebrochen
    auto_vision_off_answer["off"] = True
    press(win, Qt.Key.Key_U, CTRL_SHIFT)
    assert not app.scene.auto_vision and not app.scene.players_released
    assert win.action_release.isEnabled()  # Szene zeigen wieder nutzbar (N2)
    assert auto_vision_off_answer["asked"] == 2


def test_dm_fog_shows_what_players_cannot_see(app):
    """Prüfbefund M9: Bei Sicht an ist im DM-Fenster dunkel, was für die Spieler 0 ist."""
    app.scene.release_to_players()
    app.scene.set_auto_vision(True)
    renderer = app.dm_renderer
    assert not renderer.covered_at(200, 175)  # sichtbar
    assert renderer.covered_at(345, 175)  # hinter der Tür
    app.scene.remove_wall("e")
    assert not renderer.covered_at(50, 175)  # aktuelle Sicht ohne Gedächtnis: nicht dunkel


def test_button_follows_loaded_scene(app, tmp_path):
    app.scene.set_auto_vision(True)
    app.dm_window.refresh_actions()
    assert app.dm_window.action_auto_vision.isChecked()
    image = QImage(200, 100, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    other = tmp_path / "neu.png"
    image.save(str(other))
    app.open_map(other)
    assert not app.dm_window.action_auto_vision.isChecked()


def drag(view, start, end, steps=5):
    vp = view.viewport()
    a = view.mapFromScene(*start)
    b = view.mapFromScene(*end)
    QTest.mousePress(vp, LEFT, pos=a)
    for i in range(1, steps + 1):
        p = QPointF(a.x() + (b.x() - a.x()) * i / steps, a.y() + (b.y() - a.y()) * i / steps)
        QApplication.sendEvent(
            vp,
            QMouseEvent(
                QEvent.Type.MouseMove, p, vp.mapToGlobal(p), Qt.MouseButton.NoButton, LEFT, NO
            ),
        )
    QTest.mouseRelease(vp, LEFT, pos=b)
    QApplication.processEvents()
    QTest.qWait(300)


def test_real_drag_writes_memory_and_players_see_it(app):
    app.scene.release_to_players()
    app.scene.set_auto_vision(True)
    app.scene.toggle_door("t")
    app.scene.toggle_door("t")
    drag(app.dm_window.view, (175, 175), (275, 175))
    assert app.scene.tokens["pc"].x == 275
    assert app.player_renderer.covered is False
    assert known_at(app.scene, 200, 175)


# F2: Ablegen bis fertiges Spielerbild, bei 1000 Stücken (E-074, 25c). Die Abnahme bleibt
# 200 ms. Im Testlauf seit 28a 210 ms Spielraum für Last auf dem Rechner, am Beamer im
# Januar neu messen (Entscheidung Emil im Chat 2026-11-24, E-095)
LIMIT_DROP_MS = 210
# Teilgrenze Spielerfenster (Prüfbefund M4 zu 25c). Seit 28a 125 statt 100 ms (glatte
# Kante ohne Hilfsfäden, E-095)
LIMIT_PLAYER_MS = 125
LIMIT_FADE_FRAME_MS = 33  # ein Bild der laufenden Überblendung


def test_drop_to_image_acceptance(qapp, tmp_path):
    """Abnahme 25c (H1, H2 der Prüfung): Uhr vor dem letzten move_token, Überblendung an,
    Spielerfenster gezeigt, Ende nach dem Neuzeichnen. 2 Aufwärmläufe, Median aus 10.
    "Ohne Überblendung" nimmt nur die Laufzeit der 400 ms aus, nicht das Anlegen."""
    from tests.test_vision import town

    width, height = 4800, 4000
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "gross.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    try:
        a.player_window.resize(1280, 800)
        a.player_window.show()
        a.scene.set_grid(Grid(0, 0, 100))
        a.scene.set_walls(town(1000, width, height, seed=7))
        for i, (x, y) in enumerate([(1450, 1250), (3350, 1250), (1450, 2850), (3350, 2850)]):
            a.scene.add_token(Token(f"p{i}", x, y, "#d03030", True, gives_vision=True))
        a.scene.release_to_players()
        a.scene.set_auto_vision(True)
        QApplication.processEvents()
        renderer = a.player_renderer
        assert renderer.display.fade_ms > 0  # Überblendung an
        player_ms: list[float] = []
        original_apply = renderer.apply

        def timed_apply(snapshot):
            start = time.perf_counter()
            original_apply(snapshot)
            player_ms.append((time.perf_counter() - start) * 1000)

        renderer.apply = timed_apply
        spots = [(3250, 2850), (3350, 2750), (3150, 2950), (3350, 2850)]
        totals, players, tiles = [], [], []
        for run in range(12):
            renderer.finish_fades()
            x, y = spots[run % len(spots)]
            before = renderer.tiles_rendered
            player_ms.clear()
            a.scene.begin_move(["p3"])
            start = time.perf_counter()
            a.scene.move_token("p3", x, y)
            a.scene.end_move()
            a.player_window.viewport().repaint()  # wirklich zeichnen, nicht nur den Rahmen
            QApplication.processEvents()
            if run >= 2:  # Aufwärmläufe nicht werten
                totals.append((time.perf_counter() - start) * 1000)
                players.append(sum(player_ms))
                tiles.append(renderer.tiles_rendered - before)
        # Bilder der laufenden Überblendung mit fester Uhr, unabhängig von der Wanduhr
        # (Prüfbefund N7 nach 25c)
        renderer.finish_fades()
        renderer.clock = lambda: 0.0
        a.scene.begin_move(["p3"])
        a.scene.move_token("p3", 3250, 2850)
        a.scene.end_move()
        assert renderer.fading
        frames = []
        for step in range(1, 6):
            renderer.clock = lambda s=step: s * 0.03
            start = time.perf_counter()
            renderer._tick_fades()
            a.player_window.viewport().repaint()
            frames.append((time.perf_counter() - start) * 1000)
        assert renderer.fading  # noch nicht zu Ende: gemessen wurde die Überblendung
        total, player = float(np.median(totals)), float(np.median(players))
        frame = float(np.median(frames))
        print(
            f"Ablegen bis Spielerbild (1000 Stücke): Median {total:.0f} ms, höchstens "
            f"{max(totals):.0f} ms, Spielerfenster {player:.0f} ms, Kacheln {min(tiles)} bis "
            f"{max(tiles)}, Bild der Überblendung {frame:.1f} ms"
        )
        assert min(tiles) >= 10  # die Messung rechnet wirklich viele Kacheln
        # Gemessen wird der Weg mit Teil-Update (29b, Prüfbefund P-N3): bewusst ergänzt
        assert renderer.partial_tiles > 0
        assert total < LIMIT_DROP_MS
        assert player < LIMIT_PLAYER_MS
        assert frame < LIMIT_FADE_FRAME_MS
    finally:
        a.player_window.close()
        a.dm_window.hide()


def test_profile_value_reaches_player_window(app, tmp_path):
    profiles = app.profiles.with_profile(app.profiles.active, DisplaySettings(explored_dim=70))
    app.apply_display(profiles)
    assert app.player_renderer.display.explored_dim == 70
    json.dumps(profiles.current.to_dict())  # speicherbar


def test_monster_in_doorway_with_door_closed_still_partly_seen():
    """E-081: Seit "sichtbar ist, was zu sehen ist" bleibt ein Monster in der Türöffnung
    im Spielerbild, solange ein Teil seines Felds im Raum liegt. F8 zeigt nur diesen Teil
    (Pixeltest in test_token_clip.py)."""
    scene = make_scene()
    scene.add_token(Token("orc", 310, 175, "#3050d0", True))  # Feld 285 bis 335
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    assert "orc" in ids(project(scene))
    scene.toggle_door("t")
    assert "orc" in ids(project(scene))  # 285 bis 298 liegt weiter im gesehenen Raum


# --- E-081: sichtbar, was zu sehen ist (beide Modi) ---


def test_brush_shows_token_with_any_part_revealed():
    """Sicht aus: Die Mittelpunkt-Regel gilt nicht mehr. Ein Punkt des Felds genügt."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, CELL))
    scene.add_token(Token("orc", 200, 150, "#3050d0", True, CELL))  # Feld 175 bis 225
    scene.release_to_players()
    scene.paint_circles([(160, 150)], 20, reveal=True)  # deckt bis x = 180 auf
    assert scene.fog.is_covered(200, 150)  # Mitte im Fog
    assert "orc" in ids(project(scene))
    scene.cover_all()
    scene.paint_circles([(120, 150)], 20, reveal=True)  # bis x = 140, das Feld bleibt zu
    assert "orc" not in ids(project(scene))


def test_auto_shows_token_with_any_part_seen_and_hides_in_explored():
    scene = make_scene()
    scene.add_token(Token("orc", 115, 125, "#3050d0", True, CELL))  # Feld 90 bis 140
    scene.add_token(Token("goblin", 345, 175, "#3050d0", True, CELL))
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    scene.toggle_door("t")  # zweiter Raum nur erkundet
    shown = ids(project(scene))
    assert "orc" in shown  # zum größten Teil im Raum, ein Rand hinter der Wand
    assert "goblin" not in shown  # nur im Erkundeten: verschwindet (Wunsch Emil)


def test_tiny_token_uses_point_under_center():
    """Ein Token ohne Punkt in seinem Feld zählt mit dem Punkt unter seiner Mitte."""
    scene = Scene(400, 300)
    scene.add_token(Token("mouse", 201, 151, "#3050d0", True, 2))
    scene.release_to_players()
    assert "mouse" not in ids(project(scene))
    scene.paint_circles([(201, 151)], 3, reveal=True)
    assert "mouse" in ids(project(scene))


def test_drop_reveals_new_memory():
    scene = make_scene()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.toggle_door("t")
    assert not known_at(scene, 310, 110)
    scene.begin_move(["pc"])
    scene.move_token("pc", 345, 175)
    assert not known_at(scene, 310, 110)  # während der Bewegung kein Gedächtnis
    scene.end_move()
    assert known_at(scene, 310, 110)


def test_field_edge_exactly():
    """E-081, Kante: Feld 40 px um x = 200 umfasst die Punktspalten 45 bis 54 (Mitten 182
    bis 218). Nur die Spalte daneben aufgedeckt: nicht sichtbar. Spalte 54: sichtbar."""
    scene = Scene(400, 300)
    scene.add_token(Token("orc", 200, 150, "#3050d0", True, 40))
    scene.release_to_players()
    for column, expected in [(55, False), (44, False), (54, True), (45, True)]:
        revealed = np.zeros((scene.fog.mask_height, scene.fog.mask_width), dtype=bool)
        revealed[:, column] = True
        scene.fog.set_mask(revealed)
        scene.reveal_circle(-100, -100, 1)  # Benachrichtigung ohne Änderung im Feld
        assert ("orc" in ids(project(scene))) is expected, column


def test_vision_filter_check_is_active(vision_filter_check):
    """Der Prüfschalter (27e) vergleicht hier wirklich (Prüfung nach dem Bau, N1)."""
    from dnd_tool.vision.party import BRIGHT_NO_GRID, Figure, VisionCache

    cache = VisionCache(400, 300)
    cache.compute(
        [Wall("w", 100, 50, 300, 50, "wall", False)],
        [Figure("f", 200, 150, 40, True, None, None)],
        BRIGHT_NO_GRID,
    )
    assert vision_filter_check["checked"] > 0
