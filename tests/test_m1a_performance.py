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

import pytest  # noqa: E402
from PySide6.QtCore import QBuffer, QIODevice  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import MASK_SCALE, TOKEN_COLORS, TOKEN_SIZES  # noqa: E402
from dnd_tool.storage.scene_file import save_scene  # noqa: E402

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
# Kurzfassung in jeder Suite (29c, Entscheidung Emil 2026-11-26): Whitelist-Prüfung läuft
# immer mit, damit sie nicht unbemerkt veraltet. Ohne Speichergrenze, dafür ist sie zu kurz
SHORT_SOAK_ACTIONS = 2_000


def run_soak(qapp, tmp_path, total: int, check_every: int) -> dict:
    """Zufällige Aktionen am Spieltisch, Whitelist alle ``check_every`` Aktionen.
    Rückgabe: Speicher nach dem Einschwingen (nur bei mehr als SOAK_WARMUP Aktionen) und am
    Ende, Dauer, langsamste Aktion."""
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

    def check_whitelist():
        hidden = {t.id for t in scene.tokens.values() if not t.visible_to_players}
        # Seit E-081 (ersetzt die Mittelpunkt-Regel E-040, mit der dieser Test in 9a
        # geschrieben wurde): Ein Token erscheint, sobald ein Punkt seines Felds gesehen
        # wird, das Spielerfenster schneidet es zu (F8). Bewusst geändert in 29c
        unseen = {t.id for t in scene.tokens.values() if not field_seen(t)}
        shown = set(app.player_renderer.items)
        assert not shown & hidden, f"versteckte Tokens im Spielerfenster: {shown & hidden}"
        assert not shown & unseen, f"Tokens ohne gesehenen Punkt im Feld: {shown & unseen}"
        for item in app.player_renderer.scene.items():
            assert item.toolTip() == ""
        assert "bild" not in repr([t for t in app.player_renderer.items])

    ensure_tokens()
    actions = 0
    memory_after_warmup = None
    started = time.perf_counter()
    slowest = 0.0
    while actions < total:
        ids = list(scene.tokens)
        kind = rng.random()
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
        else:
            app.autosave_tick()
        slowest = max(slowest, (time.perf_counter() - t0) * 1000)
        actions += 1
        if actions % 50 == 0:
            repaint(app)
            qapp.processEvents()
        if actions % check_every == 0:
            check_whitelist()
        if actions == SOAK_WARMUP and total > SOAK_WARMUP:
            gc.collect()
            memory_after_warmup = private_memory_mb()
    gc.collect()
    result = {
        "warm": memory_after_warmup,
        "end": private_memory_mb(),
        "minutes": (time.perf_counter() - started) / 60,
        "slowest": slowest,
        "checks": actions // check_every,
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
@pytest.mark.skipif(os.environ.get("DND_LANGTEST") != "1", reason="nur mit DND_LANGTEST=1")
def test_soak_twenty_thousand_actions(qapp, tmp_path):
    result = run_soak(qapp, tmp_path, SOAK_ACTIONS, 500)
    growth = result["end"] - result["warm"]
    print(
        f"Dauertest: {SOAK_ACTIONS} Aktionen in {result['minutes']:.1f} min, langsamste Aktion "
        f"{result['slowest']:.0f} ms, Speicher nach Einschwingen {result['warm']:.0f} MB, "
        f"am Ende {result['end']:.0f} MB, Wachstum {growth:+.0f} MB "
        f"(Grenze {LIMIT_MEMORY_GROWTH_MB})"
    )
    assert growth < LIMIT_MEMORY_GROWTH_MB
