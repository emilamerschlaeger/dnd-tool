"""Tests nach der Prüfung zu 27a bis 27c (Nacharbeiten, Entscheidung Emil 2026-11-24)."""

import math
import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import (  # noqa: E402
    QPointF,  # noqa: E402
    QRectF,
    Qt,
    QTimer,
)
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPixmap, QPolygonF  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import (  # noqa: E402
    PlayerFog,
    PlayerSnapshot,
    PlayerToken,  # noqa: E402
)
from dnd_tool.core.scene import Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.storage.scene_file import autosave_file  # noqa: E402
from dnd_tool.ui_dm.window import CORNER_TOO_CLOSE, OFF_FORGET  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import (  # noqa: E402
    PlayerRenderer,
    erode_blocks,
    outline_loops,
)

S = 4
UP = 4
RED = "#d03030"
LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def to_array(image: QImage) -> np.ndarray:
    image = image.convertToFormat(QImage.Format.Format_RGB32)
    arr = np.frombuffer(image.constBits(), np.uint32).reshape(image.height(), -1)
    return arr[:, : image.width()].copy()


# --- 27c: Umrisse ohne Eckenschnitt sind genau der verkleinerte Bereich ---


@pytest.mark.parametrize("seed", range(10))
def test_outlines_equal_eroded_area(qapp, seed):
    """Fängt verlorene oder doppelte Kanten direkt (fehlender Test 1 der Prüfung)."""
    rng = np.random.default_rng(seed)
    h, w = 30, 40
    coarse = rng.random((h // 4 + 1, w // 4 + 1)) < 0.5
    seen = np.repeat(np.repeat(coarse, 4, 0), 4, 1)[:h, :w]
    seen = (seen | (rng.random((h, w)) < 0.1)) & ~(rng.random((h, w)) < 0.05)
    inside = erode_blocks(seen)
    path = QPainterPath()
    path.setFillRule(Qt.FillRule.OddEvenFill)
    for loop in outline_loops(inside):
        path.addPolygon(QPolygonF([QPointF(x * S, y * S) for x, y in loop.tolist()]))
        path.closeSubpath()
    image = QImage(w * S * UP, h * S * UP, QImage.Format.Format_RGB32)
    image.fill(QColor("black"))
    painter = QPainter(image)
    painter.scale(UP, UP)
    painter.fillPath(path, QColor("white"))
    painter.end()
    got = (to_array(image) & 0xFF) > 0
    want = np.repeat(np.repeat(inside, S * UP, 0), S * UP, 1)
    assert (got == want).all()


# --- 27c: Differenztest mit Kantenglättung und Zoom (M2) ---


def snapshot(levels, tokens, width, height):
    fog = PlayerFog(
        version=1,
        all_covered=False,
        mask_width=levels.shape[1],
        mask_height=levels.shape[0],
        mask=(levels > 0).astype(np.uint8).tobytes(),
        mask_scale=S,
        levels=levels.astype(np.uint8).tobytes(),
    )
    return PlayerSnapshot(width, height, tuple(tokens), fog)


def render_smooth(renderer, width, height, zoom) -> np.ndarray:
    """Wie im Spielerfenster: Kantenglättung und geglättete Bilder."""
    image = QImage(int(width * zoom), int(height * zoom), QImage.Format.Format_RGB32)
    image.fill(QColor("magenta"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    renderer.scene.render(painter, QRectF(image.rect()), QRectF(0, 0, width, height))
    painter.end()
    return to_array(image)


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("zoom", [1.0, 1.7, 3.0])
def test_differential_with_antialiasing(qapp, seed, zoom):
    """Jedes Bildpixel, das Monster verändern, liegt mit seiner ganzen Fläche (plus ein
    Bildpixel Glättung) in der Stufe 2: mindestens 2 px Abstand halten trotz Glättung."""
    rng = np.random.default_rng(seed)
    width, height = 403, 301
    shape = (-(-height // S), -(-width // S))
    white = QImage(width, height, QImage.Format.Format_RGB32)
    white.fill(QColor("white"))
    pixmap = QPixmap.fromImage(white)
    display = PlayerDisplay(fog_rgb="#000000", token_scale=150, fade_ms=0)
    coarse = rng.choice([0, 2], size=(shape[0] // 6 + 1, shape[1] // 6 + 1))
    levels = np.repeat(np.repeat(coarse, 6, 0), 6, 1)[: shape[0], : shape[1]].astype(np.uint8)
    levels = np.maximum(levels, rng.choice([0, 1, 2], size=shape, p=[0.5, 0.3, 0.2]))
    monsters = [
        PlayerToken(
            f"m{i}",
            float(rng.uniform(0, width)),
            float(rng.uniform(0, height)),
            RED,
            float(rng.choice([20, 50, 100])),
        )
        for i in range(10)
    ]
    full = PlayerRenderer(pixmap, display)
    bare = PlayerRenderer(pixmap, display)
    full.apply(snapshot(levels.astype(np.uint8), monsters, width, height))
    bare.apply(snapshot(levels.astype(np.uint8), [], width, height))
    diff = render_smooth(full, width, height, zoom) != render_smooth(bare, width, height, zoom)
    ys, xs = np.nonzero(diff)
    seen = levels == 2
    # Pixelfläche plus ein Bildpixel Glättung, in Kartenpixeln
    margin = 1.0 / zoom
    for dx in (-margin, 0, 1 / zoom + margin):
        for dy in (-margin, 0, 1 / zoom + margin):
            mx = np.clip(((xs / zoom + dx) // S).astype(int), 0, shape[1] - 1)
            my = np.clip(((ys / zoom + dy) // S).astype(int), 0, shape[0] - 1)
            assert seen[my, mx].all(), "Monster-Pixel außerhalb der Stufe 2"
    assert diff.any()


# --- 27c: Zeit über den ganzen Abgleich (M1, nur gemessen, Grenze 15 ms) ---


def test_clip_time_drag_and_large_token(qapp):
    rng = np.random.default_rng(4)
    width, height = 4800, 4000
    shape = (height // S, width // S)
    levels = np.zeros(shape, np.uint8)
    yy, xx = np.mgrid[0 : shape[0], 0 : shape[1]]
    for _ in range(300):  # stark bemalt
        cy, cx, r = rng.integers(0, shape[0]), rng.integers(0, shape[1]), rng.integers(5, 40)
        levels[(yy - cy) ** 2 + (xx - cx) ** 2 <= r * r] = 2
    tokens = [
        PlayerToken(
            f"m{i}",
            float(rng.uniform(0, width)),
            float(rng.uniform(0, height)),
            RED,
            float(rng.choice([100, 200, 300])),
        )
        for i in range(13)
    ]
    big = PlayerToken("big", 2400.0, 2000.0, RED, 600.0)  # großes Token über bemaltem Rand
    pm = QPixmap(64, 64)
    renderer = PlayerRenderer(pm, PlayerDisplay(token_scale=150, fade_ms=0))
    renderer._width, renderer._height = width, height  # nur der Zuschnitt wird gemessen
    times = []
    for step in range(12):  # Ziehen: ein Token bewegt sich pro Bild
        moved = PlayerToken("big", 2400.0 + step * 20, 2000.0, RED, 600.0)
        snap = snapshot(levels, [*tokens, moved if step else big], width, height)
        start = time.perf_counter()
        # Seit 28a mit den verkleinerten Stufen, beim Ziehen aus dem Zwischenspeicher
        renderer._update_clip(snap, renderer._reduce(levels))
        times.append((time.perf_counter() - start) * 1000)
    per_frame = float(np.median(times[2:]))
    print(f"Zuschnitt beim Ziehen (14 Tokens, eines 600 px bei 150 %): {per_frame:.1f} ms")
    assert per_frame < 15


# --- 27c: Wechsel Monster und Spielerfigur über mehrere Abgleiche ---


def test_token_switches_between_monster_and_player(qapp):
    width, height = 400, 300
    white = QImage(width, height, QImage.Format.Format_RGB32)
    white.fill(QColor("white"))
    renderer = PlayerRenderer(QPixmap.fromImage(white), PlayerDisplay(fade_ms=0))
    levels = np.zeros((75, 100), np.uint8)
    levels[:, :50] = 2  # links gesehen, rechts Fog
    for step in range(6):
        player = step % 2 == 1
        token = PlayerToken("x", 300.0, 150.0, RED, 40.0, player=player)  # im Fog
        renderer.apply(snapshot(levels, [token], width, height))
        image = render_smooth(renderer, width, height, 1.0)
        red = image[150, 300] & 0xFFFFFF == 0xD03030
        assert red == player, step  # Spielerfigur ganz, Monster im Fog weg


# --- 27b ---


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


@pytest.fixture
def app(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    s = a.scene
    s.set_grid(Grid(0, 0, 50))
    s.set_walls(ROOMS)
    s.add_token(Token("pc", 175, 175, "#30a040", True, 40, gives_vision=True))
    s.release_to_players()
    s.set_auto_vision(True)
    s.toggle_door("t")
    s.toggle_door("t")  # rechter Raum erkundet, aktuell nur Raum 1
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(200, 150)
    yield a
    a.player_window.close()
    a.dm_window.hide()


@pytest.mark.parametrize("key", [Qt.Key.Key_Escape, Qt.Key.Key_Return])
def test_real_keys_cancel(app, auto_vision_off_answer, monkeypatch, key):
    """Esc und Enter in der echten Abfrage brechen ab (Abbrechen ist Standard)."""
    original = QMessageBox.exec

    def exec_with_key(box):
        QTimer.singleShot(0, lambda: QTest.keyClick(box, key))
        return original(box)

    monkeypatch.setattr(QMessageBox, "exec", exec_with_key)
    real = auto_vision_off_answer["real"]
    assert real(app.dm_window) is None


def test_forget_without_any_player_figure(app, auto_vision_off_answer):
    app.scene.remove_token("pc")
    auto_vision_off_answer["off"] = OFF_FORGET
    app.dm_window.action_auto_vision.trigger()
    assert app.scene.fog.all_covered


def test_forget_in_locked_scene(app, auto_vision_off_answer):
    """Gesperrt (nicht freigegeben): Vergessen wirkt trotzdem, nur Sicht bleibt."""
    app.scene.players_released = False
    sight = app.scene.vision.mask.copy()
    auto_vision_off_answer["off"] = OFF_FORGET
    app.dm_window.action_auto_vision.trigger()
    assert (app.scene.fog.mask_copy() == sight).all()


def test_player_image_after_show_scene_in_pixels(app, auto_vision_off_answer):
    auto_vision_off_answer["off"] = OFF_FORGET
    app.dm_window.action_auto_vision.trigger()
    app.scene.release_to_players()
    renderer = app.player_renderer
    renderer.finish_fades()
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    painter = QPainter(image)
    renderer.scene.render(painter, QRectF(0, 0, 400, 300), QRectF(0, 0, 400, 300))
    painter.end()
    arr = to_array(image)
    fog = QColor(renderer.display.fog_rgb).rgb() & 0xFFFFFF
    assert arr[175, 345] & 0xFFFFFF == fog  # rechter Raum: vergessen, Fog-Farbe
    assert arr[160, 220] & 0xFFFFFF == 0xFFFFFF  # Raum 1: Karte hell (neben Grid-Linien)


def test_autosave_has_reduced_state(app, auto_vision_off_answer):
    import base64  # noqa: F401  (Fog-Daten im Autosave nur über Laden geprüft)

    from dnd_tool.storage.scene_file import load_scene

    auto_vision_off_answer["off"] = OFF_FORGET
    app.dm_window.action_auto_vision.trigger()
    app.autosave_tick()
    file = autosave_file(app.scenes_dir, app.scene_name)
    loaded = load_scene(file, app.base_dir).scene
    assert (loaded.fog.mask_copy() == app.scene.fog.mask_copy()).all()


def test_forget_while_brush_pressed(app, auto_vision_off_answer):
    """N1: Der offene Strich endet vor der Abfrage, Vergessen ist ein eigener Schritt."""
    win = app.dm_window
    win.set_brush_size(0.5)
    win.action_brush.trigger()
    view = win.view
    QTest.mousePress(view.viewport(), LEFT, NO, view.mapFromScene(50, 50))  # Strich offen
    assert not app.scene.fog.is_covered(50, 50)
    auto_vision_off_answer["off"] = OFF_FORGET
    win.action_auto_vision.trigger()  # wie das Kürzel bei gedrückter Taste
    assert app.scene.fog.is_covered(50, 50)  # vergessen
    assert app.scene.undo_fog()  # nimmt nur das Vergessen zurück
    assert not app.scene.fog.is_covered(50, 50)  # Strich steht wieder
    assert not app.scene.fog.is_covered(345, 175)


def test_forget_message_only_on_change(app, auto_vision_off_answer):
    """N3: Ändert das Vergessen nichts, meldet die Statuszeile nur das Ausschalten."""
    app.scene.forget_explored()  # schon nur die Sicht
    auto_vision_off_answer["off"] = OFF_FORGET
    app.dm_window.action_auto_vision.trigger()
    assert "vergessen" not in app.dm_window.statusBar().currentMessage()


# --- 27a: Doppelklick an einer Stelle beim Kalibrieren (N2) ---


def test_calibration_double_click_same_place(app, monkeypatch):
    win = app.dm_window
    monkeypatch.setattr(win, "ask_cells_x", lambda: 2)
    win.action_grid.trigger()
    view = win.view
    viewport = view.viewport()
    pos = view.mapFromScene(100, 50)
    QTest.mouseClick(viewport, LEFT, NO, pos)
    QTest.mouseDClick(viewport, LEFT, NO, pos)
    QTest.mouseRelease(viewport, LEFT, NO, pos)
    assert view.picking  # zweite Ecke ignoriert, wartet weiter
    assert win.statusBar().currentMessage() == CORNER_TOO_CLOSE
    QTest.mouseClick(viewport, LEFT, NO, view.mapFromScene(300, 250))
    assert not view.picking
    assert math.isclose(app.scene.grid.cell_size, 100, abs_tol=2)
