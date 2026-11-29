"""Einheit 9a: Leistungs- und Dauertest für die Abnahme von M1a (K2, T3, E-014).

Grenzwerte vor dem Messen festgelegt und von Emil freigegeben (2026-11-15). Nicht
verschieben, sondern Ursachen beheben.

Voraussetzung: Emils Karte "Town Square" in assets/ (nicht in Git). Fehlt sie, werden
die Tests übersprungen. Eine Kurzfassung des Dauertests (2000 Aktionen, nur Whitelist)
läuft in jeder Suite (29c). Die Langfassung mit Speichergrenze läuft nur mit der
Umgebungsvariable DND_LANGTEST=1, weil sie mehrere Minuten dauert, fest vor jeder Abnahme,
vor dem Beamer-Termin und vor dem Commit von Einheiten an Renderer, Spielerbild oder Sicht:

    $env:DND_LANGTEST = "1"; .venv\\Scripts\\python -m pytest tests\\test_m1a_performance.py -s
"""

import ctypes
import gc
import os
import random
import time
from ctypes import wintypes
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QBuffer, QEvent, QIODevice  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import (  # noqa: E402
    FEET_PER_CELL_CHOICES,
    LIGHT_DEFAULTS,
    LIGHT_LEVELS,
    MASK_SCALE,
    SIGHT_RANGES,
    TOKEN_COLORS,
    TOKEN_SIZES,
)
from dnd_tool.core.walls import DOOR, WALL, Wall  # noqa: E402
from dnd_tool.storage.scene_file import save_scene  # noqa: E402
from dnd_tool.vision.party import BRIGHT_NO_GRID, Figure, VisionCache  # noqa: E402
from dnd_tool.vision.polygon import visibility_polygon  # noqa: E402
from dnd_tool.vision.raster import mask_shape, polygon_mask  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
TOWN_SQUARE = REPO / "assets" / "Chapter 2" / "LMoP 2-01 Town Square Day 48x40.jpg"
GOBLIN = REPO / "assets" / "Chapter 1" / "LMoP 1-01 Goblin Ambush 32x20.jpg"

# Grenzwerte (freigegeben)
LIMIT_DRAG_MS = 16
LIMIT_CAMERA_MS = 33
LIMIT_BRUSH_MS = 33
LIMIT_OPEN_S = 2.0
LIMIT_SAVE_MS = 200
LIMIT_MEMORY_GROWTH_MB = 50
WINDOW = (1920, 1080)

needs_map = pytest.mark.skipif(not TOWN_SQUARE.is_file(), reason="Town Square fehlt in assets/")


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def image_bytes(color: str, size=(4000, 3000)) -> bytes:
    image = QImage(*size, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(buffer.data())


def private_memory_mb() -> float:
    """Privater Arbeitsspeicher des Prozesses über die Windows-API (kein neues Paket)."""

    class Counters(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
            ("PrivateUsage", ctypes.c_size_t),
        ]

    counters = Counters()
    counters.cb = ctypes.sizeof(Counters)
    # Typen ausdrücklich angeben: Ohne restype wird das 64-Bit-Handle abgeschnitten
    kernel32 = ctypes.WinDLL("kernel32")
    psapi = ctypes.WinDLL("psapi")
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    process = kernel32.GetCurrentProcess()
    ok = psapi.GetProcessMemoryInfo(process, ctypes.byref(counters), counters.cb)
    assert ok, ctypes.get_last_error()
    return counters.PrivateUsage / 1024 / 1024


@pytest.fixture(scope="module")
def table(qapp, tmp_path_factory):
    """Spieltisch wie in der Abnahme: Town Square, 14 Bild-Tokens, teilweise Fog."""
    if not TOWN_SQUARE.is_file():
        pytest.skip("Town Square fehlt in assets/")
    base = tmp_path_factory.mktemp("repo")
    app = App(TOWN_SQUARE, base_dir=base)
    app.dm_window.resize(*WINDOW)
    app.dm_window.show()
    app.player_window.resize(*WINDOW)
    app.player_window.show()
    qapp.processEvents()
    app.fit_maps()
    scene = app.scene
    scene.set_grid(Grid(0, 0, 100))
    colors = list(TOKEN_COLORS.values())
    ids = []
    for i in range(14):
        token = scene.create_token(1200 + 150 * (i % 7), 1500 + 200 * (i // 7), colors[i % 8])
        scene.set_token_image(token.id, f"C:/bild{i}.png", image_bytes(colors[i % 8]))
        scene.set_visibility(token.id, i % 3 != 0)  # einige versteckt
        ids.append(token.id)
    scene.reveal_circle(1700, 1700, 900)
    app.dm_window.refresh_actions()
    qapp.processEvents()
    yield app, ids, base
    app.player_window.close()
    app.dm_window.hide()


def repaint(app):
    app.dm_window.view.viewport().repaint()
    app.player_window.viewport().repaint()


def per_call_ms(fn, count):
    start = time.perf_counter()
    for i in range(count):
        fn(i)
    return (time.perf_counter() - start) * 1000 / count


# --- Leistung (Grenzwerte pro Aktion) ---


@needs_map
def test_drag_token(table):
    app, ids, _ = table
    item = app.dm_renderer.items[ids[1]]

    def move(i):
        item.setPos(1300 + 3 * i, 1500 + 2 * i)
        repaint(app)

    ms = per_call_ms(move, 60)
    print(f"Token ziehen: {ms:.1f} ms (Grenze {LIMIT_DRAG_MS})")
    assert ms < LIMIT_DRAG_MS


@needs_map
@pytest.mark.parametrize("window", ["dm", "player"])
def test_camera_zoom_and_pan(table, window):
    app, _, _ = table
    view = app.dm_window.view if window == "dm" else app.player_window

    def step(i):
        view.zoom_by(1.15 if i % 2 == 0 else 1 / 1.15)
        view.centerOn(1500 + 40 * i, 1500 + 30 * i)
        view.viewport().repaint()

    ms = per_call_ms(step, 40)
    app.fit_maps()
    print(f"Kamera {window}: {ms:.1f} ms (Grenze {LIMIT_CAMERA_MS})")
    assert ms < LIMIT_CAMERA_MS


@needs_map
def test_brush_stroke(table):
    app, _, _ = table
    win = app.dm_window
    win.set_brush_size(2.0)
    win.start_brush()
    win._on_brush_stroke(2600, 1200, False, True)

    def stroke(i):
        win._on_brush_stroke(2600 + 25 * i, 1200 + 15 * i, i % 5 == 4, False)
        repaint(app)

    ms = per_call_ms(stroke, 40)
    win.stop_brush()
    print(f"Pinselstrich: {ms:.1f} ms (Grenze {LIMIT_BRUSH_MS})")
    assert ms < LIMIT_BRUSH_MS


@needs_map
def test_save_and_autosave(table):
    app, _, base = table
    file = base / "szenen" / "Messung" / "scene.json"
    ms = per_call_ms(lambda i: save_scene(app.scene, app.map_path, file, base), 10)
    app.scene.reveal_circle(3000, 3000, 50)
    start = time.perf_counter()
    app.autosave_tick()
    autosave_ms = (time.perf_counter() - start) * 1000
    print(f"Speichern: {ms:.1f} ms, Autosave: {autosave_ms:.1f} ms (Grenze {LIMIT_SAVE_MS})")
    assert ms < LIMIT_SAVE_MS and autosave_ms < LIMIT_SAVE_MS


@needs_map
def test_open_map_until_shown(table):
    app, _, _ = table
    target = GOBLIN if GOBLIN.is_file() else TOWN_SQUARE
    start = time.perf_counter()
    app.open_map(TOWN_SQUARE)
    app.scene.reveal_all()  # erste vollständige Berechnung aller Kacheln
    repaint(app)
    seconds = time.perf_counter() - start
    print(f"Karte öffnen und anzeigen (Town Square): {seconds:.2f} s (Grenze {LIMIT_OPEN_S})")
    assert seconds < LIMIT_OPEN_S
    app.open_map(target)


# --- Dauertest (Ersatz für "3 Stunden stabil") ---

SOAK_ACTIONS = 20_000
SOAK_WARMUP = 2_000
MEMORY_EVERY = 1_000  # Messpunkt Speicher ab dem Einschwingen (Einheit 32)
MEMORY_MIN_SAMPLES = 6  # mindestens so viele Messpunkte für die Steigung (E-122)


def robust_growth(samples: list[float]) -> float:
    """Speicherwachstum über den Lauf als robuste Steigung (E-122, ersetzt die Mediane der
    Hälften aus E-119): Median aller paarweisen Steigungen mal Laufweite. Einzelne hohe
    Punkte zählen kaum, ein gleichmäßiger Anstieg voll (die Mediane zeigten ein Leck von
    50 MB nur als +19 MB)."""
    values = np.asarray(samples, dtype=float)
    n = len(values)
    slopes = [(values[j] - values[i]) / (j - i) for i in range(n) for j in range(i + 1, n)]
    return float(np.median(slopes) * (n - 1))


# Kurzfassung in jeder Suite (29c, Entscheidung Emil 2026-11-26): Whitelist-Prüfung läuft
# immer mit, damit sie nicht unbemerkt veraltet. Ohne Speichergrenze, dafür ist sie zu kurz
SHORT_SOAK_ACTIONS = 2_000
# Kurzfassung mit Sicht in jeder Suite (E-113, Antwort 9): 300 Aktionen, Prüfung sofort
# nach jedem Wechsel. Mit DND_LANGTEST läuft die Fassung mit 20000 Aktionen
SHORT_VISION_SOAK_ACTIONS = 300


SOAK_VISION_WALLS = 200  # Wandstücke im Lauf mit Sicht
SOAK_VISION_FIGURES = 4
SOAK_MAX_LIGHTS = 6  # höchstens so viele Lichtquellen im Lauf mit Sicht (33b)


def reference_seen(scene) -> tuple[np.ndarray, int, int, int]:
    """Eigene Rechnung der aktuellen Sicht für den Lauf mit Sicht (Einheit 31, 31b, 33b):
    Lichtkarte aus `scene.lights`, Tokens, `moving` und `light_moving` direkt gelesen (M6
    der Prüfung zu Plan 33), Polygone ohne Gruppierung und volle Rastermaske, eigene
    Bereiche und eigener Wandabstand (Hilfen aus `test_unit33a`). Je Figur ein frischer
    Zwischenspeicher, unbeschnitten, dann nach Formel aus 31b. Unabhängig vom
    Zwischenspeicher, vom Schlüssel der Neuberechnung, von `sight_area` und der Lichtrechnung
    der Szene. Rückgabe: Maske, Zahl der Punkte, die Licht und Sichtweite weggenommen haben,
    und Zahl der Punkte, die Licht über die Grundhelligkeit hinaus sichtbar macht
    (Positivkontrollen)."""
    from tests.test_unit33a import own_area, own_distance

    width, height = scene.map_width, scene.map_height
    walls = list(scene.walls.values())
    cache = VisionCache(width, height)
    cache.compute(walls, [], BRIGHT_NO_GRID)
    a, b = cache.blocking_segments()
    shape = mask_shape(width, height)
    ambient = {"dunkel": 0, "dämmrig": 1, "hell": 2}[scene.ambient_light]
    # Lichtbereiche (36a): eigene Tabelle, nicht die der Sicht. 0 Grundhelligkeit, 1 hell,
    # 2 dämmrig, 3 dunkel. Jede Zelle hat genau einen Wert (E-135, keine Wandzellen)
    own_table = np.array([ambient, 2, 1, 0])
    level = own_table[scene.light_areas]
    plain = np.full(shape, ambient)  # ohne Bereiche, für die Positivkontrolle
    moving = scene.moving or {}
    light_moving = scene.light_moving or {}
    cell = scene.grid.cell_size if scene.grid is not None else None
    fpc = scene.feet_per_cell
    for light in scene.lights.values():
        if not light.on or cell is None:
            continue
        if light.token_id is not None:
            token = scene.tokens[light.token_id]
            if not token.visible_to_players:
                continue
            x, y = moving.get(token.id, (token.x, token.y))
            diameter = scene.token_diameter(token)
            placement = cache.locate(x, y, diameter, True)
            if placement.origin is None or placement.status != "sieht":
                continue
            origin = placement.origin
        else:
            x, y = light_moving.get(light.id, (light.x, light.y))
            diameter = 0.0
            if own_distance(x, y, a, b) < 2.0:
                continue
            origin = (x, y)
        polygon = visibility_polygon(origin, cache._prepared, cache._blocking, group_size=None)
        lit = polygon_mask(polygon, width, height) & ~cache.near
        bright = lit & own_area(x, y, diameter, light.bright / fpc * cell, shape, False)
        dim = lit & own_area(x, y, diameter, (light.bright + light.dim) / fpc * cell, shape, False)
        stage = np.where(bright, 2, np.where(dim, 1, 0))
        level = np.maximum(level, stage)
        plain = np.maximum(plain, stage)
    union = np.zeros(shape, dtype=bool)
    removed = lit_added = zone_removed = 0
    for token in scene.tokens.values():
        if not token.gives_vision:
            continue
        x, y = moving.get(token.id, (token.x, token.y))
        diameter = scene.token_diameter(token)
        figure = Figure(
            token.id, x, y, diameter, token.visible_to_players, token.sight_dim, token.sight_dark
        )
        full = VisionCache(width, height).compute(walls, [figure], BRIGHT_NO_GRID).mask
        field = cell if cell is not None else diameter

        def allowed_in(lv, token=token, x=x, y=y, diameter=diameter, field=field):
            result = lv == 2
            for stage, feet in ((1, token.sight_dim), (0, token.sight_dark)):
                if feet is None:
                    result |= lv == stage
                else:
                    area = own_area(x, y, diameter, feet / fpc * field, shape, True)
                    result |= (lv == stage) & area
            return result

        allowed = allowed_in(level)
        removed += int((full & ~allowed).sum())
        # Positivkontrolle 36a: Die Bereiche ändern wirklich, was die Figur sieht
        zone_removed += int((full & (allowed != allowed_in(plain))).sum())
        lit_added += int((full & allowed & (plain > ambient)).sum())
        union |= full & allowed
    return union, removed, lit_added, zone_removed


def run_soak(qapp, tmp_path, total: int, check_every: int, vision: bool = False) -> dict:
    """Zufällige Aktionen am Spieltisch, Whitelist alle ``check_every`` Aktionen.
    Rückgabe: Speicher nach dem Einschwingen (nur bei mehr als SOAK_WARMUP Aktionen) und am
    Ende, Dauer, langsamste Aktion.

    ``vision``: Lauf mit Wänden, Spielerfiguren und automatischer Sicht, dazu Wechsel von
    Grundhelligkeit und Sichtweiten (Einheit 31, Entscheidung Emil im Chat 2026-11-26). Die
    Prüfung vergleicht die Sicht der Szene mit einer eigenen Rechnung."""
    base = tmp_path / "repo"
    base.mkdir()
    app = App(TOWN_SQUARE, base_dir=base)
    app.dm_window.resize(*WINDOW)
    app.dm_window.show()
    app.player_window.resize(*WINDOW)
    app.player_window.show()
    qapp.processEvents()
    app.fit_maps()
    scene = app.scene
    scene.set_grid(Grid(0, 0, 100))
    app.dm_window.refresh_actions()
    app.scenes_dir.mkdir(parents=True, exist_ok=True)
    app.scene_name = "Dauertest"
    images = [image_bytes(c, (800, 600)) for c in list(TOKEN_COLORS.values())[:4]]
    rng = random.Random(14)
    sizes = list(TOKEN_SIZES)

    def point():
        return rng.uniform(0, scene.map_width), rng.uniform(0, scene.map_height)

    def ensure_tokens():
        while len(scene.tokens) < 14:
            t = scene.create_token(*point(), rng.choice(list(TOKEN_COLORS.values())))
            if rng.random() < 0.5:
                scene.set_token_image(t.id, f"C:/bild{rng.randrange(4)}.png", rng.choice(images))
            scene.set_visibility(t.id, rng.random() < 0.7)

    def field_seen(t) -> bool:
        """Eigene Rechnung (nicht ``token_seen``): Ist ein Fog-Punkt im Feld des Tokens
        aufgedeckt? Feld: Quadrat in Token-Größe um die Mitte, nach Punktmitten, halboffen
        (E-081). Ohne Punkt im Feld zählt der Punkt unter der Mitte. Der Dauertest läuft
        ohne Wände und Sicht, gesehen heißt hier aufgedeckt."""
        s = MASK_SCALE
        half = scene.token_diameter(t) / 2
        cols = range(int((t.x - half) // s) - 1, int((t.x + half) // s) + 2)
        rows = range(int((t.y - half) // s) - 1, int((t.y + half) // s) + 2)
        found = False
        for r in rows:
            cy = (r + 0.5) * s
            if not (t.y - half <= cy < t.y + half) or not 0 <= r < scene.fog.mask_height:
                continue
            for c in cols:
                cx = (c + 0.5) * s
                if not (t.x - half <= cx < t.x + half) or not 0 <= c < scene.fog.mask_width:
                    continue
                found = True
                if not scene.fog.is_covered(cx, cy):
                    return True
        return not found and not scene.fog.is_covered(t.x, t.y)

    def field_in(t, seen: np.ndarray) -> bool:
        """Wie ``field_seen``, aber gegen eine Maske des Gesehenen (Lauf mit Sicht)."""
        s = MASK_SCALE
        half = scene.token_diameter(t) / 2
        rows, cols = seen.shape
        r = (np.arange(rows) + 0.5) * s
        c = (np.arange(cols) + 0.5) * s
        rs = (r >= t.y - half) & (r < t.y + half)
        cs = (c >= t.x - half) & (c < t.x + half)
        if rs.any() and cs.any():
            return bool(seen[np.ix_(rs, cs)].any())
        mx, my = int(t.x // s), int(t.y // s)
        return 0 <= mx < cols and 0 <= my < rows and bool(seen[my, mx])

    counts = {
        "shown_others": 0,
        "vision_checks": 0,
        "area_removed": 0,
        "lit_added": 0,
        "light_actions": 0,
        "area_actions": 0,
        "zone_removed": 0,
    }

    def area_action() -> None:
        """Lichtbereich füllen (Stufe oder zurück auf Grundhelligkeit) oder zurücknehmen
        (36a). Gedächtnis bleibt unverändert (E-122, E-132)."""
        fog_version = scene.fog.version
        choice = rng.random()
        if choice < 0.25 and scene.can_undo_light_area:
            scene.undo_light_area()
        elif choice < 0.6:
            # Raum einer Spielerfigur dunkel: damit die Positivkontrolle Wirkung sieht
            figure = rng.choice([t for t in scene.tokens.values() if t.gives_vision])
            region = scene.area_region(figure.x, figure.y)
            if region is not None:
                scene.apply_light_area(region, "dunkel")
        else:
            region = scene.area_region(*point())
            if region is not None:
                scene.apply_light_area(region, rng.choice([*LIGHT_LEVELS, None]))
        assert scene.fog.version == fog_version, "Lichtbereich hat Gedächtnis geschrieben"
        counts["area_actions"] += 1

    def ensure_figures():
        """Lauf mit Sicht: immer SOAK_VISION_FIGURES Spielerfiguren mit Sichtweiten."""
        figures = [t for t in scene.tokens.values() if t.gives_vision]
        others = [t for t in scene.tokens.values() if not t.gives_vision]
        while len(figures) < SOAK_VISION_FIGURES and others:
            t = others.pop(rng.randrange(len(others)))
            scene.set_gives_vision(t.id, True)
            scene.set_token_sight(t.id, random_sight(), random_sight())
            figures.append(t)

    def random_sight():
        return rng.choice([None, *SIGHT_RANGES])

    def check_vision() -> np.ndarray:
        """Sicht der Szene gleich der eigenen Rechnung (Lauf mit Sicht)."""
        seen, removed, lit_added, zone_removed = reference_seen(scene)
        assert np.array_equal(scene.vision.mask, seen), (
            f"Sicht weicht ab (Licht {scene.ambient_light}, {scene.feet_per_cell} Fuß pro "
            f"Feld, {len(scene.lights)} Lichter): {int((scene.vision.mask & ~seen).sum())} "
            f"Punkte zu viel, {int((seen & ~scene.vision.mask).sum())} zu wenig"
        )
        counts["vision_checks"] += 1
        counts["area_removed"] += removed  # Positivkontrolle: der Bereich schneidet wirklich
        counts["lit_added"] += lit_added  # Positivkontrolle: Licht macht wirklich sichtbar
        counts["zone_removed"] += zone_removed  # Positivkontrolle: Bereiche schneiden (36a)
        return seen

    def light_action() -> None:
        """Lichtaktion über die Bedienung (33b): setzen, an/aus, Werte, tragen, ablegen,
        abnehmen, Ziehen mit Zwischenstand. Gedächtnis bleibt unverändert (H1, E-117)."""
        window = app.dm_window
        fog_version = scene.fog.version
        free = [lid for lid, li in scene.lights.items() if li.token_id is None]
        choice = rng.random()
        if choice < 0.2 or not scene.lights:
            if len(scene.lights) < SOAK_MAX_LIGHTS:
                window.set_light(rng.choice(list(LIGHT_DEFAULTS)), *point())
        elif choice < 0.35:
            light_id = rng.choice(list(scene.lights))
            scene.set_light_on(light_id, not scene.lights[light_id].on)
        elif choice < 0.5:
            light_id = rng.choice(list(scene.lights))
            bright, dim = rng.choice([(5, 5), (15, 30), (30, 30), (0, 5), (60, 60)])
            scene.set_light_values(light_id, bright, dim)
        elif choice < 0.65:
            others = [t.id for t in scene.tokens.values() if not t.gives_vision]
            if others:
                token_id = rng.choice(others)
                window.ask_replace_light = lambda: True
                window.carry_light(token_id, rng.choice(list(LIGHT_DEFAULTS)))
        elif choice < 0.75:
            carried = [lid for lid, li in scene.lights.items() if li.token_id is not None]
            if carried:
                scene.drop_light(rng.choice(carried))
        elif choice < 0.85:
            scene.remove_light(rng.choice(list(scene.lights)))
        elif free:
            light_id = rng.choice(free)
            renderer = app.dm_renderer
            renderer.light_drag_started(light_id)
            scene.move_light(light_id, *point())
            check_vision()  # Zwischenstand: Licht noch an der Startposition
            scene.move_light(light_id, *point())
            renderer.light_drag_finished()
        assert scene.fog.version == fog_version, "Lichtaktion hat Gedächtnis geschrieben"
        counts["light_actions"] += 1

    def check_whitelist():
        hidden = {t.id for t in scene.tokens.values() if not t.visible_to_players}
        # Seit E-081 (ersetzt die Mittelpunkt-Regel E-040, mit der dieser Test in 9a
        # geschrieben wurde): Ein Token erscheint, sobald ein Punkt seines Felds gesehen
        # wird, das Spielerfenster schneidet es zu (F8). Bewusst geändert in 29c
        if vision:
            # Sicht an: gesehen ist die aktuelle Sicht (E-081). Spielerfiguren erscheinen
            # immer (E-064, E-080). Sicht der Szene muss der eigenen Rechnung gleichen
            seen = check_vision()
            unseen = {
                t.id for t in scene.tokens.values() if not t.gives_vision and not field_in(t, seen)
            }
        else:
            unseen = {t.id for t in scene.tokens.values() if not field_seen(t)}
        shown = set(app.player_renderer.items)
        # Positivkontrolle: gezeigte Tokens, die keine Spielerfiguren sind
        counts["shown_others"] += len(
            shown - {t.id for t in scene.tokens.values() if t.gives_vision}
        )
        assert not shown & hidden, f"versteckte Tokens im Spielerfenster: {shown & hidden}"
        assert not shown & unseen, f"Tokens ohne gesehenen Punkt im Feld: {shown & unseen}"
        for item in app.player_renderer.scene.items():
            assert item.toolTip() == ""
        assert "bild" not in repr([t for t in app.player_renderer.items])

    ensure_tokens()
    if vision:
        from tests.test_vision import town

        # Dazu Wände und Türen genau auf Mittellinien der Maske (≡ 2 mod 4) und unter 45 Grad
        # durch Zellmitten: die schwierigen Lagen der Lichtbereiche (N-D zu Plan 36c)
        special = [
            Wall("m1", 402, 302, 402, 702, WALL),
            Wall("m2", 402, 702, 802, 702, DOOR, True),
            Wall("m3", 1002, 302, 1402, 702, DOOR, True),
            Wall("m4", 1402, 702, 1802, 302, WALL),
        ]
        scene.set_walls(
            town(SOAK_VISION_WALLS, scene.map_width, scene.map_height, seed=14) + special
        )
        ensure_figures()
        # Lichtquellen (F6, 33b): zwei freie und eine getragene zum Start
        app.dm_window.set_light("torch", *point())
        app.dm_window.set_light("lantern_hooded", *point())
        others = [t.id for t in scene.tokens.values() if not t.gives_vision]
        app.dm_window.carry_light(others[0], "lamp")
        scene.release_to_players()
        scene.set_auto_vision(True)
        app.dm_window.refresh_actions()
    actions = 0
    light_changes = sight_changes = feet_changes = 0
    memory_samples: list[float] = []
    started = time.perf_counter()
    slowest = 0.0
    slowest_kind = None  # Zufallswert der langsamsten Aktion, zeigt die Art der Aktion
    while actions < total:
        ids = list(scene.tokens)
        kind = rng.random()
        check_now = False
        t0 = time.perf_counter()
        if kind < 0.40:
            item = app.dm_renderer.items[rng.choice(ids)]
            item.setPos(*point())
        elif kind < 0.55:
            app.dm_window._on_brush_stroke(*point(), rng.random() < 0.3, True)
        elif kind < 0.62:
            scene.toggle_visibility(rng.choice(ids))
        elif kind < 0.67:
            scene.set_token_size(rng.choice(ids), rng.choice(sizes))
        elif kind < 0.72:
            scene.remove_token(rng.choice(ids))
            ensure_tokens()
        elif kind < 0.76:
            tid = rng.choice(ids)
            if rng.random() < 0.5:
                scene.set_token_image(tid, f"C:/bild{rng.randrange(4)}.png", rng.choice(images))
            else:
                scene.clear_token_image(tid)
        elif kind < 0.78:
            scene.reveal_all() if rng.random() < 0.5 else scene.cover_all()
            scene.reveal_circle(*point(), rng.uniform(100, 800))
        elif kind < 0.80:
            app.dm_window.view.zoom_by(rng.choice([1.15, 1 / 1.15]))
            app.player_window.centerOn(*point())
        elif kind < 0.81:
            assert app.save()
        elif vision and kind < 0.85:
            app.dm_window.set_ambient_light(rng.choice(list(LIGHT_LEVELS)))
            light_changes += 1
            check_now = True  # sofort: spätere Bewegungen würden einen Fehler überdecken
        elif vision and kind < 0.89:
            # Über das Rechtsklick-Menü wie der DM (N3 nach dem Bau): Untermenü
            # "Sicht dämmrig" oder "Sicht dunkel", ein Eintrag. Menü danach wieder weg
            figures = [t.id for t in scene.tokens.values() if t.gives_vision]
            menu = app.dm_window.token_menu(rng.choice(figures))
            title = rng.choice(["Sicht dämmrig", "Sicht dunkel"])
            sub = next(x.menu() for x in menu.actions() if x.text() == title)
            rng.choice(sub.actions()).trigger()
            # Wie _show_context_menu abräumen, das verzögerte Löschen führt in der App die
            # Ereignisschleife aus, hier von Hand (Entscheidung Emil 2026-11-27)
            menu.deleteLater()
            QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            sight_changes += 1
            check_now = True
        elif vision and kind < 0.92:
            # Über den Knopf-Handler wie der DM (M4 zu Plan 31b)
            app.dm_window.set_feet_per_cell(rng.choice(FEET_PER_CELL_CHOICES))
            feet_changes += 1
            check_now = True
        elif vision and kind < 0.95:
            light_action()  # F6 (33b)
            check_now = True
        elif vision and kind < 0.97:
            area_action()  # F6 Lichtbereiche (36a)
            check_now = True
        else:
            app.autosave_tick()
        if vision:
            ensure_figures()
        took = (time.perf_counter() - t0) * 1000
        if took > slowest:
            slowest, slowest_kind = took, kind
        if check_now:  # nach der Zeitmessung: die Prüfung zählt nicht zur Aktion
            check_vision()
        actions += 1
        if actions % 50 == 0:
            repaint(app)
            qapp.processEvents()
        if actions % check_every == 0:
            check_whitelist()
        if total > SOAK_WARMUP and actions >= SOAK_WARMUP and actions % MEMORY_EVERY == 0:
            gc.collect()
            memory_samples.append(private_memory_mb())
    gc.collect()
    growth = robust_growth(memory_samples) if len(memory_samples) >= MEMORY_MIN_SAMPLES else None
    result = {
        "warm": memory_samples[0] if memory_samples else None,
        "end": memory_samples[-1] if memory_samples else private_memory_mb(),
        "growth": growth,
        "memory_samples": memory_samples,
        "minutes": (time.perf_counter() - started) / 60,
        "slowest": slowest,
        "checks": actions // check_every,
        "light_changes": light_changes,
        "sight_changes": sight_changes,
        "feet_changes": feet_changes,
        "vision_checks": counts["vision_checks"],
        "area_removed": counts["area_removed"],
        "lit_added": counts["lit_added"],
        "light_actions": counts["light_actions"],
        "area_actions": counts["area_actions"],
        "zone_removed": counts["zone_removed"],
        "shown_others": counts["shown_others"],
        "slowest_kind": slowest_kind,
    }
    app.player_window.close()
    app.dm_window.hide()
    return result


@needs_map
def test_soak_short_whitelist(qapp, tmp_path):
    """Kurzfassung des Dauertests in jeder Suite: Whitelist alle 200 Aktionen (29c)."""
    result = run_soak(qapp, tmp_path, SHORT_SOAK_ACTIONS, 200)
    assert result["checks"] == 10
    print(f"Dauertest kurz: {SHORT_SOAK_ACTIONS} Aktionen in {result['minutes']:.1f} min")


@needs_map
def test_soak_short_vision(qapp, tmp_path):
    """Kurzfassung mit Sicht in jeder Suite (Einheit 31, 31b): Lichtstufen, Sichtweiten und
    Fuß pro Feld wechseln, Sicht sofort nach jedem Wechsel und mit der Whitelist alle 50
    Aktionen gegen die eigene Rechnung. 300 statt 2000 Aktionen (E-113, Antwort 9), die
    Zusicherungen sind auf diese Länge angepasst, keine Abschwächung der Prüfung."""
    result = run_soak(qapp, tmp_path, SHORT_VISION_SOAK_ACTIONS, 50, vision=True)
    assert result["checks"] == 6
    assert result["light_changes"] >= 5 and result["sight_changes"] >= 5
    assert result["feet_changes"] >= 5
    assert result["vision_checks"] >= 20
    assert result["area_removed"] > 0  # der Bereich hat wirklich Punkte weggenommen
    assert result["light_actions"] >= 5  # Lichtaktionen (33b)
    assert result["area_actions"] >= 2 and result["zone_removed"] > 0  # Lichtbereiche (36a)
    assert result["lit_added"] > 0  # Licht hat wirklich Punkte sichtbar gemacht
    assert result["shown_others"] > 0  # die Prüfung sieht wirklich gezeigte Tokens
    print(
        f"Dauertest kurz mit Sicht: {SHORT_VISION_SOAK_ACTIONS} Aktionen in "
        f"{result['minutes']:.1f} min, Wechsel Licht {result['light_changes']}, Sichtweite "
        f"{result['sight_changes']}, Fuß pro Feld {result['feet_changes']}, Sichtprüfungen "
        f"{result['vision_checks']}, vom Bereich entfernte Punkte {result['area_removed']}, "
        f"gezeigte Nicht-Figuren {result['shown_others']}, langsamste Aktion "
        f"{result['slowest']:.0f} ms (Art {result['slowest_kind']:.3f})"
    )


@needs_map
@pytest.mark.skipif(os.environ.get("DND_LANGTEST") != "1", reason="nur mit DND_LANGTEST=1")
def test_soak_vision_twenty_thousand_actions(qapp, tmp_path):
    """Langfassung mit Sicht (Einheit 31, 31b), Speichergrenze wie ohne Sicht."""
    result = run_soak(qapp, tmp_path, SOAK_ACTIONS, 500, vision=True)
    growth = result["growth"]
    # Positivkontrollen wie in der Kurzfassung, auf die Länge angepasst (N2 nach dem Bau)
    assert result["area_removed"] > 0
    assert result["light_actions"] >= 300 and result["lit_added"] > 0  # 33b
    assert result["area_actions"] >= 200 and result["zone_removed"] > 0  # 36a
    assert result["shown_others"] > 0
    assert result["vision_checks"] >= 1000
    assert min(result["light_changes"], result["sight_changes"], result["feet_changes"]) >= 300
    print(
        f"Dauertest mit Sicht: {SOAK_ACTIONS} Aktionen in {result['minutes']:.1f} min, "
        f"Lichtwechsel {result['light_changes']}, Sichtweiten {result['sight_changes']}, "
        f"Fuß pro Feld {result['feet_changes']}, langsamste Aktion {result['slowest']:.0f} ms "
        f"(Art {result['slowest_kind']:.3f}), Lichtaktionen {result['light_actions']}, "
        f"Speicherwachstum (robuste Steigung) {growth:+.0f} MB (Grenze "
        f"{LIMIT_MEMORY_GROWTH_MB}), Messpunkte {memory_text(result)}"
    )
    assert len(result["memory_samples"]) == 19  # Aktionen 2000 bis 20000, je 1000
    assert growth < LIMIT_MEMORY_GROWTH_MB


def memory_text(result) -> str:
    return " ".join(f"{value:.0f}" for value in result["memory_samples"])


@needs_map
@pytest.mark.skipif(os.environ.get("DND_LANGTEST") != "1", reason="nur mit DND_LANGTEST=1")
def test_soak_twenty_thousand_actions(qapp, tmp_path):
    result = run_soak(qapp, tmp_path, SOAK_ACTIONS, 500)
    growth = result["growth"]
    print(
        f"Dauertest: {SOAK_ACTIONS} Aktionen in {result['minutes']:.1f} min, langsamste Aktion "
        f"{result['slowest']:.0f} ms, Speicherwachstum (robuste Steigung) {growth:+.0f} MB "
        f"(Grenze {LIMIT_MEMORY_GROWTH_MB}), Messpunkte {memory_text(result)}"
    )
    assert len(result["memory_samples"]) == 19
    assert growth < LIMIT_MEMORY_GROWTH_MB
