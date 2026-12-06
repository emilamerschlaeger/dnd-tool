"""Tests für Plan 43: Nacharbeit nach der Prüfung nach dem Bau zu 41 und 42. H1 Szene
benachrichtigt auch bei gescheiterter Sichtrechnung, M3 Spielerbild deckt bei jedem Abbruch
zu, M1 und N4 fast parallele Strecken, M2 Überstand ist keine Trefferfläche, M4 Ring nur bei
durchsichtigem Außenbereich, N1 Erkennung verkleinert, Testlücken (Rechtsklick und Tür-Klick
auf den Überstand, Token-Größe ungleich 100 Prozent, Rahmenziehen über den Szenenwechsel)."""

import os
import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QPoint, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QContextMenuEvent, QImage, QPainter, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from tests.test_unit42 import png, ring_image  # noqa: E402

import dnd_tool.ui_common.images as images  # noqa: E402
import dnd_tool.vision.areas as areas  # noqa: E402
from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import PlayerFog, PlayerSnapshot, PlayerToken  # noqa: E402
from dnd_tool.core.scene import MASK_SCALE, Scene, Token  # noqa: E402
from dnd_tool.ui_common.images import TokenImageCache, find_ring, trim_transparent  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import PlayerRenderer  # noqa: E402

LEFT = Qt.MouseButton.LeftButton
MIDDLE = Qt.MouseButton.MiddleButton
NO = Qt.KeyboardModifier.NoModifier
S = MASK_SCALE


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def make_map(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    image = QImage(600, 400, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = folder / "karte.png"
    assert image.save(str(path))
    return path


@pytest.fixture
def app(qapp, tmp_path):
    a = App(make_map(tmp_path / "assets"), base_dir=tmp_path)
    a.dm_window.ask_scene_settings = lambda: ("hell", 5)
    a.dm_window.show_warning = lambda title, text: None
    a.ask_ambient_light_for_new_scene()
    a.scene.set_grid(Grid(0, 0, 50))
    a.dm_window.refresh_actions()
    a.dm_window.resize(900, 700)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(300, 200)
    yield a
    a.autosave_timer.stop()
    a.player_window.close()
    a.dm_window.hide()


def level_at(snapshot, x: float, y: float) -> int:
    fog = snapshot.fog
    col, row = int(x // fog.mask_scale), int(y // fog.mask_scale)
    return fog.levels[row * fog.mask_width + col]


# --- H1: gescheiterte Sichtrechnung erreicht alle Listener, auch das Spielerfenster ---


def failing_provider(scene: Scene) -> dict:
    real = vision_provider(scene)
    state = {"fail": False, "calls": 0}

    def provider(target):
        state["calls"] += 1
        if state["fail"]:
            raise MemoryError("simuliert")
        return real(target)

    scene.set_vision_provider(provider)
    return state


def door_scene(scene: Scene) -> tuple[str, str]:
    """Waagerechte Wand bei y = 150 mit offener Tür bei x 100 bis 150, Figur oben."""
    scene.add_wall_segments([(0, 150, 600, 150)])
    assert scene.add_door(100, 150, 150, 150)
    door = next(w.id for w in scene.walls.values() if w.is_door)
    figure = scene.create_token(125, 75, "#00ff00")
    scene.set_visibility(figure.id, True)
    scene.set_gives_vision(figure.id, True)
    scene.set_auto_vision(True)
    scene.release_to_players()
    scene.toggle_door(door)
    return door, figure.id


def test_h1_player_window_gets_no_vision_when_vision_fails(app):
    """Über das echte Spielerfenster: Tür offen, Raum unten sichtbar. Tür zu und Rechnung
    scheitert: Das Spielerbild bekommt den Stand ohne Sicht (nur Gedächtnis), nie den alten
    offenen Stand."""
    scene = app.scene
    state = failing_provider(scene)
    door, _ = door_scene(scene)
    shown = app.player_renderer._last_snapshot
    assert level_at(shown, 125, 250) == 2
    state["fail"] = True
    with pytest.raises(MemoryError):
        scene.toggle_door(door)
    after = app.player_renderer._last_snapshot
    assert after is not shown  # das Spielerfenster wurde benachrichtigt
    assert level_at(after, 125, 250) < 2
    assert level_at(after, 125, 75) < 2  # keine Sicht: auch der eigene Raum nur Gedächtnis
    # Der Fehlerweg verschluckt Fehler der Listener: Jeder echte Listener (Spielerfenster,
    # DM-Renderer, Grid, Titel, Aktionen) muss mit "keine Sicht" selbst fehlerfrei laufen
    assert scene.vision is None and len(scene._listeners) >= 5
    for listener in list(scene._listeners):
        listener()
    state["fail"] = False
    scene.set_player_grid_visible(True)  # nächste Benachrichtigung rechnet neu
    final = app.player_renderer._last_snapshot
    assert level_at(final, 125, 75) == 2 and level_at(final, 125, 250) < 2


def test_h1_end_move_notifies_on_failure(app):
    """Ablegen einer Figur (end_move ruft die Sicht direkt): bei Fehler trotzdem Listener."""
    scene = app.scene
    state = failing_provider(scene)
    _, figure = door_scene(scene)
    shown = app.player_renderer._last_snapshot
    scene.begin_move([figure])
    scene.move_token(figure, 125, 250)  # durch die offene Tür nach unten
    state["fail"] = True
    with pytest.raises(MemoryError):
        scene.end_move()
    after = app.player_renderer._last_snapshot
    assert after is not shown
    assert level_at(after, 125, 75) < 2 and level_at(after, 125, 250) < 2


def test_h1_listener_error_does_not_hide_original_and_no_recursion(qapp):
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    state = failing_provider(scene)
    scene.add_token(Token("pc", 125, 75, "#00ff00", True, 50, gives_vision=True))
    scene.set_auto_vision(True)
    calls = {"again": 0, "broken": 0}

    def notifies_again():
        calls["again"] += 1
        scene.set_player_grid_visible(not scene.player_grid_visible)  # neue Benachrichtigung

    def broken():
        calls["broken"] += 1
        raise ValueError("Listener kaputt")

    scene.subscribe(notifies_again)
    scene.subscribe(broken)
    state["fail"] = True
    with pytest.raises(MemoryError):
        scene.move_token("pc", 175, 75)
    assert scene.vision is None
    assert calls["broken"] >= 1  # Listener nach dem kaputten wurden trotzdem erreicht
    assert calls["again"] < 50  # kein endloser Wiedereintritt


def test_h1_no_memory_written_on_failure(qapp):
    """Bei gescheiterter Sicht kein Gedächtnis (keine Sicht, nichts Neues bekannt)."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    state = failing_provider(scene)
    scene.add_token(Token("pc", 125, 75, "#00ff00", True, 50, gives_vision=True))
    scene.set_auto_vision(True)
    scene.release_to_players()
    known = scene.fog.mask_copy()
    state["fail"] = True
    with pytest.raises(MemoryError):
        scene.move_token("pc", 325, 225)
    assert np.array_equal(scene.fog.mask_copy(), known)


# --- M3: Abbruch an jeder Stelle des Abgleichs deckt zu ---

W, H = 600, 400
MW, MH = W // 4, H // 4


def snapshot(levels: bytes, tokens: tuple = (), version: int = 1) -> PlayerSnapshot:
    return PlayerSnapshot(
        map_width=W,
        map_height=H,
        tokens=tokens,
        fog=PlayerFog(
            version=version,
            all_covered=not any(levels),
            all_revealed=all(v == 2 for v in levels),
            mask_width=MW,
            mask_height=MH,
            mask=bytes(1 if v else 0 for v in levels),
            levels=levels,
        ),
    )


@pytest.mark.parametrize("name", ["_update_clip", "_dirty_tiles", "_levels_of"])
def test_m3_abort_outside_tile_loop_covers(qapp, monkeypatch, name):
    pixmap = QPixmap(W, H)
    pixmap.fill(QColor("#808080"))
    renderer = PlayerRenderer(pixmap)
    renderer.apply(snapshot(bytes([2]) * (MW * MH)))
    renderer.finish_fades()
    assert not renderer.covered
    real = getattr(PlayerRenderer, name)

    def failing(self, *args, **kwargs):
        raise MemoryError("simuliert")

    monkeypatch.setattr(PlayerRenderer, name, failing)
    with pytest.raises(MemoryError):
        renderer.apply(snapshot(bytes([2]) * (MW * MH), version=2))
    assert renderer.covered
    monkeypatch.setattr(PlayerRenderer, name, real)
    renderer.apply(snapshot(bytes([2]) * (MW * MH), version=3))
    renderer.finish_fades()
    assert not renderer.covered


# --- M1 und N4: fast parallele Strecken ---


def brute_blocked(a, b, dr, dc, rows, cols):
    """Jede Verbindung gegen jede Strecke mit der exakten Regel (Referenz)."""
    r, c = np.mgrid[0:rows, 0:cols]
    ok = (r + dr < rows) & (c + dc >= 0) & (c + dc < cols)
    r, c = r[ok], c[ok]
    hit = np.zeros(len(r), dtype=bool)
    for i in range(len(a)):
        hit |= areas.cuts(
            (c + 0.5) * S,
            (r + 0.5) * S,
            (c + dc + 0.5) * S,
            (r + dr + 0.5) * S,
            np.full(len(r), a[i, 0]),
            np.full(len(r), a[i, 1]),
            np.full(len(r), b[i, 0]),
            np.full(len(r), b[i, 1]),
        )
    blocked = np.zeros((rows, cols), dtype=bool)
    blocked[r, c] = hit
    return blocked, ok


def nudge(value: float, steps: int) -> float:
    direction = np.inf if steps > 0 else -np.inf
    for _ in range(abs(steps)):
        value = float(np.nextafter(value, direction))
    return value


def tilted_segments(rng: random.Random, dr: int, dc: int, rows: int, cols: int):
    """Strecken auf einer Linie von Zellmitten in Richtung des Versatzes, Anfang an einer
    krummen Stelle der Linie (dann ist schon die Lage quer zur Linie gerundet), beide Enden
    quer um wenige Rundungsschritte verschoben: fast, aber nicht parallel, und oft über die
    Linie hinweg. Hier rechnete die alte Auswahl den Schnittpunkt an der falschen Stelle."""
    a, b = [], []
    for _ in range(6):
        k = rng.randrange(4, 12)
        c0 = rng.randrange(14, cols - 14)
        r0 = rng.randrange(2, rows - 14)
        lam = rng.random()
        ax, ay = (c0 + 0.5 + lam * dc) * S, (r0 + 0.5 + lam * dr) * S
        bx, by = ax + k * dc * S, ay + k * dr * S
        s1 = rng.choice([-1, 1]) * rng.randrange(1, 40)
        s2 = rng.choice([-1, 1]) * rng.randrange(1, 40)
        if rng.random() < 0.5:
            ay, by = nudge(ay, s1), nudge(by, s2)
        else:
            ax, bx = nudge(ax, s1), nudge(bx, s2)
        a.append((ax, ay))
        b.append((bx, by))
    return np.array(a), np.array(b)


# Fälle, an denen die Auswahl vor Plan 43 von der vollständigen Prüfung abwich
M1_CASES = [
    ((1, -2), (55.13367028003369, 89.43316485998314, 7.133670280033746, 113.43316485998314)),
    ((2, 1), (73.92508948072245, 61.850178961444875, 113.92508948072245, 141.85017896144512)),
    ((1, -1), (80.86808198103728, 11.131918018962658, 44.86808198103728, 47.13191801896297)),
    ((2, -1), (67.98837480154418, 38.0232503969116, 39.98837480154418, 94.02325039691206)),
]


@pytest.mark.parametrize("offset,segment", M1_CASES)
def test_m1_known_cases_match_full_check(offset, segment):
    dr, dc = offset
    a, b = np.array([segment[:2]]), np.array([segment[2:]])
    fast = np.zeros((40, 40), dtype=bool)
    areas._mark(a, b, dr, dc, fast)
    full, ok = brute_blocked(a, b, dr, dc, 40, 40)
    assert full[ok].any()  # die Strecke trennt wirklich etwas
    assert np.array_equal(fast[ok], full[ok])


@pytest.mark.parametrize("offset", areas.OFFSETS)
def test_m1_nearly_parallel_matches_full_check(offset):
    dr, dc = offset
    rows, cols = 40, 40
    rng = random.Random(4300 + 10 * dr + dc)
    for _ in range(4):
        a, b = tilted_segments(rng, dr, dc, rows, cols)
        fast = np.zeros((rows, cols), dtype=bool)
        areas._mark(a, b, dr, dc, fast)
        full, ok = brute_blocked(a, b, dr, dc, rows, cols)
        assert np.array_equal(fast[ok], full[ok])


def test_m1_unstable_segment_found_by_exact_rule():
    """Gezielter Fall: Strecke entlang einer Zeile von Zellmitten, Endpunkt einen
    Rundungsschritt tiefer. Die exakte Regel trennt einige Verbindungen; die Auswahl muss
    sie finden."""
    rows, cols = 20, 40
    y = 10.5 * S
    a = np.array([(2.5 * S, y)])
    b = np.array([(30.5 * S, nudge(y, 1))])
    for dr, dc in areas.OFFSETS:
        fast = np.zeros((rows, cols), dtype=bool)
        areas._mark(a, b, dr, dc, fast)
        full, ok = brute_blocked(a, b, dr, dc, rows, cols)
        assert np.array_equal(fast[ok], full[ok]), (dr, dc)


@pytest.mark.parametrize("far", [1e6, 1e9, 1e12])
def test_m1_unstable_far_wall_candidates_stay_on_map(monkeypatch, far):
    """Sehr lange, fast parallele Wand weit über die Karte hinaus: Der sichere Weg zählt nur
    Verbindungen auf der Karte auf (erster Bau lief hier in den Speicher, Suite mit 19 GB)."""
    sizes = []
    real = areas._nearly_parallel_candidates

    def spy(*args):
        result = real(*args)
        sizes.append(len(result[0]))
        return result

    monkeypatch.setattr(areas, "_nearly_parallel_candidates", spy)
    rows, cols = 40, 40
    y = 10.5 * S
    a = np.array([(-far + 0.3, nudge(y, -3))])
    b = np.array([(far + 0.7, nudge(y, 5))])
    for dr, dc in areas.OFFSETS:
        fast = np.zeros((rows, cols), dtype=bool)
        areas._mark(a, b, dr, dc, fast)
        full, ok = brute_blocked(a, b, dr, dc, rows, cols)
        assert np.array_equal(fast[ok], full[ok]), (dr, dc)
    assert max(sizes) <= 4 * (rows + cols)


def test_on_map_range_matches_brute_force():
    rows, cols = 7, 9
    for dr, dc in areas.OFFSETS:
        for c0 in range(-30, 30, 3):
            for r0 in range(-30, 30, 4):
                expected = [
                    m
                    for m in range(-100, 100)
                    if 0 <= c0 + m * dc < cols and 0 <= r0 + m * dr < rows
                ]
                got = areas._on_map_range(c0, r0, dc, dr, cols, rows)
                if not expected:
                    assert got is None
                else:
                    assert got == (expected[0], expected[-1])


def reference_not_parallel(a, b, candidates, dr, dc):
    keep = []
    for i in candidates.tolist():
        ax, ay, bx, by = (Fraction(float(v)) for v in (a[i, 0], a[i, 1], b[i, 0], b[i, 1]))
        if dc * (by - ay) - dr * (bx - ax) != 0:
            keep.append(i)
    return keep


def test_n4_integral_path_same_as_fractions():
    rng = random.Random(43)
    for dr, dc in areas.OFFSETS:
        a = np.array(
            [(rng.randrange(0, 400), rng.randrange(0, 400)) for _ in range(40)], dtype=float
        )
        b = a + np.array([(dc * k, dr * k) for k in range(40)], dtype=float)
        b[::3, 0] += 1  # einige nicht parallel
        b[1::7, 1] += 0.5  # einige nicht ganzzahlig
        candidates = np.arange(len(a))
        got = sorted(areas._not_exactly_parallel(a, b, candidates, dr, dc).tolist())
        assert got == reference_not_parallel(a, b, candidates, dr, dc)


# --- M2: Überstand ist keine Trefferfläche (Tür-Klick, Rechtsklick) ---


def add_ring_token(a: App, x: float, y: float) -> str:
    token = a.scene.create_token(x, y, "#d03030")
    a.scene.set_token_image(token.id, "monster.png", png(ring_image()))
    a.scene.set_visibility(token.id, True)
    return token.id


def test_m2_door_click_on_overhang_toggles_door(app):
    """Echter Klick auf den Überstand über einer Tür: Die Tür schaltet wie ohne Token."""
    scene, win = app.scene, app.dm_window
    scene.set_grid(Grid(0, 0, 100))
    scene.add_wall_segments([(290, 100, 290, 400)])
    assert scene.add_door(290, 200, 290, 300)
    door = next(w.id for w in scene.walls.values() if w.is_door)
    tid = add_ring_token(app, 350, 250)
    token = scene.tokens[tid]
    r = scene.token_diameter(token) / 2
    assert token.x - r - 10 == 290  # Klickpunkt liegt auf dem Überstand und auf der Tür
    item = app.dm_renderer.items[tid]
    over = win.view.mapFromScene(290, 250)
    assert item.image_item.sceneBoundingRect().contains(290, 250)
    QTest.mouseClick(win.view.viewport(), LEFT, NO, over)
    QTest.qWait(QApplication.doubleClickInterval() + 150)
    assert scene.walls[door].open
    assert (scene.tokens[tid].x, scene.tokens[tid].y) == (350, 250)


def context_target(win, scene_x: float, scene_y: float):
    seen = []
    win.view._on_context = lambda x, y, token_id, event: seen.append(token_id)
    pos = win.view.mapFromScene(scene_x, scene_y)
    global_pos = win.view.viewport().mapToGlobal(pos)
    event = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, pos, global_pos)
    QApplication.sendEvent(win.view.viewport(), event)
    assert len(seen) == 1
    return seen[0]


def test_m2_right_click_on_overhang_is_map_menu(app):
    app.scene.set_grid(Grid(0, 0, 100))
    tid = add_ring_token(app, 350, 250)
    win = app.dm_window
    assert context_target(win, 290, 250) is None  # Überstand: Kartenmenü
    assert context_target(win, 350, 250) == tid  # Kontrolle: Token-Kreis


def test_m2_overhang_has_no_hit_shape(app):
    app.scene.set_grid(Grid(0, 0, 100))
    tid = add_ring_token(app, 350, 250)
    item = app.dm_renderer.items[tid]
    assert item.image_item.shape().isEmpty()
    hits = app.dm_renderer.scene.items(item.mapToScene(-60, 0))
    assert item.image_item not in hits and item not in hits


# --- Testlücke: Token-Größe aus dem Profil ungleich 100 Prozent ---


def render(renderer: PlayerRenderer) -> QImage:
    image = QImage(W, H, QImage.Format.Format_ARGB32)
    image.fill(QColor("white"))
    p = QPainter(image)
    renderer.scene.render(p, QRectF(0, 0, W, H), QRectF(0, 0, W, H))
    p.end()
    return image


def is_overhang(color: QColor) -> bool:
    return color.green() > 150 and color.red() < 100


@pytest.mark.parametrize("scale", [60, 150])
def test_token_scale_overhang_clipped_and_shown(qapp, scale):
    """Token-Größe 60 oder 150 Prozent: Überstand im Ungesehenen nie sichtbar, im
    Gesehenen sichtbar, an der skalierten Stelle."""
    pixmap = QPixmap(W, H)
    pixmap.fill(QColor("#808080"))
    renderer = PlayerRenderer(pixmap, replace(PlayerDisplay(), token_scale=scale))
    token = PlayerToken("m", 300, 200, "#d03030", 100, png(ring_image()), "bild", False)
    r = 50 * scale / 100
    # Überstand im Bild: von 180 bis 90 Bildpixel links der Ringmitte (Radius 120)
    x_over = 300 - r * 150 / 120
    levels = bytearray(MW * MH)
    seen_from = int(x_over + 10) // 4 + 1  # gesehen erst rechts vom Prüfpunkt
    for row in range(MH):
        for col in range(seen_from, MW):
            levels[row * MW + col] = 2
    renderer.apply(snapshot(bytes(levels), (token,)))
    renderer.finish_fades()
    assert not is_overhang(QColor(render(renderer).pixel(round(x_over), 200)))
    renderer.apply(snapshot(bytes([2]) * (MW * MH), (token,), version=2))
    renderer.finish_fades()
    assert is_overhang(QColor(render(renderer).pixel(round(x_over), 200)))


# --- Testlücke B-25: Rahmenziehen über den Szenenwechsel ---


def test_b25_frame_drag_forgotten_on_scene_switch(app):
    win = app.dm_window
    win.ask_scene_name = lambda s: "B"
    assert app.save_as()
    moves = []
    win.view.on_frame_move = lambda dx, dy: moves.append((dx, dy))
    vp = win.view.viewport()
    start = win.view.mapFromScene(300, 200)
    QTest.mousePress(vp, MIDDLE, NO, start)
    assert win.view._frame_drag is not None
    app.load("B")
    win.view.on_frame_move = lambda dx, dy: moves.append((dx, dy))
    QTest.mouseMove(vp, start + QPoint(80, 40))
    QTest.mouseRelease(vp, MIDDLE, NO, start + QPoint(80, 40))
    assert moves == []
    # Kontrolle: ohne Wechsel zieht der Rahmen mit
    QTest.mousePress(vp, MIDDLE, NO, start)
    QTest.mouseMove(vp, start + QPoint(80, 40))
    QTest.mouseRelease(vp, MIDDLE, NO, start + QPoint(80, 40))
    assert moves


# --- M4: Ring nur bei überwiegend durchsichtigem Außenbereich ---


def on_background(image: QImage, color: str, fmt=QImage.Format.Format_ARGB32) -> QImage:
    result = QImage(image.size(), fmt)
    result.fill(QColor(color))
    p = QPainter(result)
    p.drawImage(0, 0, image)
    p.end()
    return result


def test_m4_ring_on_opaque_white_is_no_ring(qapp):
    assert find_ring(on_background(ring_image(), "white")) is None


def test_m4_ring_jpg_like_without_alpha_is_no_ring(qapp):
    image = on_background(ring_image(), "white", QImage.Format.Format_RGB32)
    assert find_ring(image) is None
    cache = TokenImageCache()
    shown = cache.token_pixmap("j", png(image), 100, "#d03030", allow_ring=True)
    assert shown is not None and not shown.ring and shown.pixmap.width() == 100


def test_m4_transparent_ring_still_found(qapp):
    assert find_ring(trim_transparent(ring_image())) is not None


# --- N1: Erkennung auf verkleinerter Kopie ---


def test_n1_large_image_detected_on_small_copy(qapp, monkeypatch):
    sizes = []
    real = images._find_ring

    def spy(image):
        sizes.append(max(image.width(), image.height()))
        return real(image)

    monkeypatch.setattr(images, "_find_ring", spy)
    big = ring_image(size=1600, radius=480, thickness=56)
    ring = find_ring(big)
    assert sizes and max(sizes) <= images.RING_DETECT_MAX_SIDE
    assert ring is not None
    assert abs(ring.radius - 480) <= 480 * 0.01
    assert abs(ring.cx - 800) <= 5 and abs(ring.cy - 800) <= 5


def test_n1_small_image_not_scaled(qapp, monkeypatch):
    sizes = []
    real = images._find_ring

    def spy(image):
        sizes.append(max(image.width(), image.height()))
        return real(image)

    monkeypatch.setattr(images, "_find_ring", spy)
    assert find_ring(ring_image()) is not None
    assert sizes == [400]
