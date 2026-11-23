"""Tests für ui_common und ui_player (Einheit 1b), offscreen."""

import ast
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.ui_common.camera_view import CameraView  # noqa: E402
from dnd_tool.ui_player.renderer import (  # noqa: E402
    TILE_OVERLAP,
    TILE_SIZE,
    CoverFadeItem,
    FogItem,
    PlayerFadeItem,
    PlayerRenderer,
    PlayerTileItem,
    PlayerTokenImageItem,
    PlayerTokenItem,
    TokenClipLayer,
)  # noqa: E402
from dnd_tool.ui_player.window import PlayerWindow, choose_player_screen  # noqa: E402

SECRET = "GEHEIM"
SRC = Path(__file__).resolve().parents[1] / "src" / "dnd_tool"


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def pixmap(app):
    pm = QPixmap(400, 300)
    pm.fill(QColor("gray"))
    return pm


@pytest.fixture
def scene():
    s = Scene(400, 300)
    s.release_to_players()  # Spielersicht freigeben (E-042)
    s.add_token(Token("red", 100, 100, "#d03030"))
    s.add_token(Token("blue", 200, 100, "#3050d0", visible_to_players=False))
    return s


@pytest.fixture
def renderer(pixmap, scene):
    r = PlayerRenderer(pixmap)
    scene.subscribe(lambda: r.apply(project(scene)))  # so verbindet der Startpunkt ab 1c
    r.apply(project(scene))
    return r


def map_visible(renderer) -> bool:
    return renderer.map_shown


# --- Fog (E-040) ---


def test_starts_covered_before_any_snapshot(pixmap):
    r = PlayerRenderer(pixmap)
    assert r.covered
    assert not map_visible(r)


def test_covered_scene_shows_no_map_and_no_tokens(renderer):
    assert renderer.covered
    assert not map_visible(renderer)
    assert renderer.items == {}


def test_reveal_and_cover(renderer, scene):
    scene.reveal_all()
    assert not renderer.covered
    assert map_visible(renderer)
    assert set(renderer.items) == {"red"}
    scene.cover_all()
    assert renderer.covered
    assert not map_visible(renderer)
    assert renderer.items == {}


def test_fog_is_opaque_and_on_top(renderer, scene):
    fog = next(i for i in renderer.scene.items() if isinstance(i, FogItem))
    assert fog.brush().color().alpha() == 255
    assert fog.opacity() == 1.0
    scene.reveal_all()
    assert fog.zValue() > max(i.zValue() for i in renderer.items.values())
    assert fog.zValue() > max(t.zValue() for t in renderer._tiles.values())


# --- Abgleich über IDs ---


def test_sync_add_move_remove(renderer, scene):
    scene.reveal_all()
    scene.move_token("red", 150, 120)
    pos = renderer.items["red"].pos()
    assert (pos.x(), pos.y()) == (150, 120)
    scene.toggle_visibility("blue")
    assert set(renderer.items) == {"red", "blue"}
    scene.toggle_visibility("red")
    assert set(renderer.items) == {"blue"}
    assert sum(isinstance(i, PlayerTokenItem) for i in renderer.scene.items()) == 1


def test_hidden_token_moved_then_shown(renderer, scene):
    scene.reveal_all()
    scene.move_token("blue", 222, 111)
    assert "blue" not in renderer.items
    scene.set_visibility("blue", True)
    pos = renderer.items["blue"].pos()
    assert (pos.x(), pos.y()) == (222, 111)


# --- Informationsschutz ---


def test_inventory_of_player_scene(renderer, scene):
    """Bestandsliste (H3): nur Karte, Tokens, Fog, Grid. Keine Texte, Tooltips, Item-Daten."""
    scene.reveal_all()  # aus "zugedeckt": Fog-Fläche blendet aus
    scene.cover_circle(100, 100, 30)
    scene.reveal_circle(100, 100, 30)  # heller: Überblendungsbild an der Kachel
    scene.set_visibility("blue", True)
    # F8: Zuschnitt-Ebene, zeichnet nichts, trägt keine Daten. 25c (M8): Überblendung,
    # nur Bildpunkte der alten Stufe bzw. Fog-Farbe, ohne Text und Tooltip
    allowed = (
        PlayerTileItem,
        PlayerTokenItem,
        PlayerTokenImageItem,
        FogItem,
        TokenClipLayer,
        PlayerFadeItem,
        CoverFadeItem,
    )
    kinds = {type(item) for item in renderer.scene.items()}
    assert {PlayerFadeItem, CoverFadeItem} <= kinds  # beide Arten sind dabei
    for item in renderer.scene.items():
        assert type(item) in allowed, type(item)
        assert item.toolTip() == ""
        assert item.data(0) is None
        assert not item.flags() & item.GraphicsItemFlag.ItemIsMovable
        assert not item.flags() & item.GraphicsItemFlag.ItemIsSelectable


def test_secret_never_reaches_player_scene(renderer, scene):
    """Kennwort-Test (H3) über project() und apply()."""
    scene.add_token(Token(SECRET, 50, 50, "#123456", visible_to_players=False))
    scene.reveal_all()
    assert SECRET not in renderer.items
    colors = {i.brush().color().name() for i in renderer.items.values()}
    assert "#123456" not in colors
    assert len(renderer.items) == 1


# --- Modulregeln (E-038, E-039) ---


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, f"{path.name}: relativer Import nicht erlaubt"
            names.add(node.module or "")
    return names


@pytest.mark.parametrize("path", sorted((SRC / "ui_player").glob("*.py")), ids=lambda p: p.name)
def test_ui_player_imports_only_player_types(path: Path):
    allowed_prefixes = ("dnd_tool.ui_player", "dnd_tool.ui_common")
    for name in imported_modules(path):
        if name.startswith("dnd_tool"):
            assert name == "dnd_tool.core.player_snapshot" or name.startswith(allowed_prefixes), (
                f"{path.name}: {name}"
            )


@pytest.mark.parametrize("path", sorted((SRC / "ui_common").glob("*.py")), ids=lambda p: p.name)
def test_ui_common_imports_nothing_from_dnd_tool(path: Path):
    for name in imported_modules(path):
        if name.startswith("dnd_tool"):
            assert name.startswith("dnd_tool.ui_common"), f"{path.name}: {name}"


# --- Fenster und Kamera ---


def test_window_not_interactive(renderer):
    window = PlayerWindow(renderer)
    assert not window.isInteractive()
    assert window.scene() is renderer.scene


def test_cameras_independent(renderer, pixmap):
    window = PlayerWindow(renderer)
    other = CameraView(PlayerRenderer(pixmap).scene, "andere")
    assert other.zoom_by(2)
    assert other.zoom() == 2
    assert window.zoom() == 1


def test_zoom_limits(renderer):
    window = PlayerWindow(renderer)
    assert not window.zoom_by(CameraView.MAX_ZOOM * 2)
    assert window.zoom() == 1
    assert not window.zoom_by(CameraView.MIN_ZOOM / 2)


def test_escape_leaves_fullscreen(app, renderer):
    window = PlayerWindow(renderer)
    window.showFullScreen()
    assert window.isFullScreen()
    QTest.keyClick(window, Qt.Key.Key_Escape)
    assert not window.isFullScreen()
    window.close()


def test_single_screen_runs_windowed(app, renderer):
    if len(app.screens()) > 1:
        pytest.skip("Mehrere Bildschirme vorhanden")
    window = PlayerWindow(renderer)
    assert choose_player_screen(app) is None
    assert window.show_on(app) is False
    assert not window.isFullScreen()
    available = app.primaryScreen().availableGeometry()
    assert window.width() < available.width()
    window.close()


# --- Karte folgt der Fenstergröße (K2, B1, Variante A) ---


@pytest.fixture
def shown_view(renderer):
    view = CameraView(renderer.scene, "Test")
    view.show()
    view.resize(400, 300)
    QApplication.processEvents()
    view.fitInView(renderer.scene.sceneRect())
    yield view
    view.close()


def relative_zoom(view) -> float:
    """Zoom im Verhältnis zur eingepassten Karte (1.0 = ganze Karte passt genau)."""
    return view.zoom() / view._fit_zoom(view.viewport().size())


def test_fitted_map_stays_fitted_on_resize(shown_view):
    r1 = relative_zoom(shown_view)
    z1 = shown_view.zoom()
    shown_view.resize(800, 600)
    QApplication.processEvents()
    assert shown_view.zoom() > 1.9 * z1  # Karte ist mitgewachsen
    assert relative_zoom(shown_view) == pytest.approx(r1, rel=1e-6)
    shown_view.resize(400, 300)
    QApplication.processEvents()
    assert shown_view.zoom() == pytest.approx(z1, rel=1e-6)


def test_zoomed_view_keeps_center_and_relative_zoom(shown_view):
    shown_view.zoom_by(3)
    shown_view.centerOn(120, 90)
    r = relative_zoom(shown_view)
    shown_view.resize(800, 600)
    QApplication.processEvents()
    assert relative_zoom(shown_view) == pytest.approx(r, rel=1e-6)
    center = shown_view.mapToScene(shown_view.viewport().rect().center())
    assert center.x() == pytest.approx(120, abs=2)
    assert center.y() == pytest.approx(90, abs=2)


def test_resize_back_and_forth_does_not_drift(shown_view):
    z1 = shown_view.zoom()
    for w, h in [(900, 300), (300, 700), (640, 480), (400, 300)]:
        shown_view.resize(w, h)
        QApplication.processEvents()
    assert shown_view.zoom() == pytest.approx(z1, rel=1e-6)


# --- K4: Grid im Spielerbild (Einheit 4b, seit 7b1 in die Kacheln eingerechnet) ---


def tile_pixel(renderer, x, y):
    """Farbe eines Kartenpixels im Spielerbild (aus der Kachel, nicht aus dem Original)."""
    tile = renderer._tiles[(x // TILE_SIZE, y // TILE_SIZE)]
    return QColor(tile.pixmap().toImage().pixel(x % TILE_SIZE, y % TILE_SIZE))


def test_player_grid_follows_snapshot(renderer, scene):
    from dnd_tool.core.grid import Grid

    scene.reveal_all()
    assert not renderer.grid_shown
    assert tile_pixel(renderer, 50, 25).name() == "#808080"  # grau, noch kein Grid
    scene.set_grid(Grid(0, 0, 50))
    assert not renderer.grid_shown  # kalibriert, aber nicht eingeschaltet
    scene.set_player_grid_visible(True)
    assert renderer.grid_shown
    assert tile_pixel(renderer, 50, 25).name() == "#000000"  # schwarze Linie (Wunsch Emil)
    assert tile_pixel(renderer, 75, 25).name() == "#808080"  # zwischen den Linien
    scene.set_player_grid_visible(False)
    assert not renderer.grid_shown
    assert tile_pixel(renderer, 50, 25).name() == "#808080"


def test_player_grid_hidden_when_covered(renderer, scene):
    from dnd_tool.core.grid import Grid

    scene.set_grid(Grid(0, 0, 50))
    scene.set_player_grid_visible(True)
    assert not renderer.grid_shown  # zugedeckt: auch das Grid ist weg
    scene.reveal_all()
    assert renderer.grid_shown
    scene.cover_all()
    assert not renderer.grid_shown


# --- Spielerbild in Kacheln mit echter Schwärzung (Einheit 7b1, F1) ---

MAGENTA = "#ff00ff"


@pytest.fixture
def magenta_case(app):
    """Karte 1100 × 700 (mehrere Kacheln, Rand nicht durch 512 teilbar), ganz Magenta.
    Aufgedeckt wird nur ein Kreis. Magenta darf außerhalb davon nie erscheinen."""
    pm = QPixmap(1100, 700)
    pm.fill(QColor(MAGENTA))
    s = Scene(1100, 700)
    s.release_to_players()
    r = PlayerRenderer(pm)
    s.subscribe(lambda: r.apply(project(s)))
    r.apply(project(s))
    return s, r


def render_scene(renderer, zoom: float) -> QImage:
    """Spieler-Szene wie im Fenster mit Glättung rendern, als fertiges Bild nach der
    Überblendung (25c). Zwischenstände prüft tests/test_fade.py."""
    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QPainter

    renderer.finish_fades()
    rect = renderer.scene.sceneRect()
    image = QImage(int(rect.width() * zoom), int(rect.height() * zoom), QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.scene.render(painter, QRectF(image.rect()), rect)
    painter.end()
    return image


def magenta_share(image: QImage, x0=0, y0=0, x1=None, y1=None) -> np.ndarray:
    arr = np.frombuffer(image.constBits(), dtype=np.uint32).reshape(
        image.height(), image.bytesPerLine() // 4
    )[:, : image.width()]
    region = arr[y0:y1, x0:x1]
    r = (region >> 16) & 0xFF
    g = (region >> 8) & 0xFF
    b = region & 0xFF
    return (r > 40) & (b > 40) & (g < r) & (g < b)  # jeder Hauch von Magenta


@pytest.mark.parametrize("zoom", [0.13, 0.5, 1.0, 1.7, 3.0])
def test_no_covered_map_content_at_any_zoom(magenta_case, zoom):
    s, r = magenta_case
    s.reveal_circle(300, 300, 80)
    image = render_scene(r, zoom)
    hits = magenta_share(image)
    # Magenta nur im aufgedeckten Kreis plus Glättungssaum
    ys, xs = np.nonzero(hits)
    cx, cy = xs / zoom, ys / zoom
    dist = np.hypot(cx - 300, cy - 300)
    assert dist.size > 0
    assert dist.max() <= 80 + 4 + 2 / zoom + 2


def test_cover_after_reveal_leaves_only_black(magenta_case):
    """Kritische Richtung (Prüfung M3): Zudecken muss den Inhalt wirklich entfernen."""
    s, r = magenta_case
    s.reveal_all()
    s.cover_circle(600, 400, 150)  # über die Kachelgrenze bei x=512
    image = render_scene(r, 1.0)
    inner = magenta_share(image, 600 - 140, 400 - 140, 600 + 140, 400 + 140)
    yy, xx = np.mgrid[-140:140, -140:140]
    inside = np.hypot(xx, yy) <= 140
    assert not inner[inside].any()


def test_only_changed_tiles_are_rerendered(magenta_case):
    s, r = magenta_case
    s.reveal_circle(100, 100, 30)  # erster Aufruf: alle Kacheln
    assert r.tiles_rendered == 6  # 3 × 2 Kacheln
    before = r.tiles_rendered
    s.reveal_circle(100, 100, 50)  # nur Kachel (0, 0)
    assert r.tiles_rendered - before == 1
    before = r.tiles_rendered
    s.reveal_circle(512, 512, 20)  # Ecke von vier Kacheln
    assert r.tiles_rendered - before == 4
    before = r.tiles_rendered
    s.add_token(Token("x", 50, 50, "#ffffff"))  # Token ändert keine Kachel
    assert r.tiles_rendered == before


def test_lock_shows_black_area_and_hides_tiles(magenta_case):
    s, r = magenta_case
    s.reveal_all()
    assert r.map_shown and not r.covered
    s.cover_all()
    assert r.covered and not r.map_shown
    image = render_scene(r, 1.0)
    assert not magenta_share(image).any()


def test_original_map_never_in_player_scene(magenta_case):
    from PySide6.QtWidgets import QGraphicsPixmapItem

    s, r = magenta_case
    s.reveal_circle(300, 300, 60)
    s.reveal_circle(300, 300, 80)  # heller: Überblendungsbilder laufen und werden geprüft
    assert any(isinstance(i, PlayerFadeItem) for i in r.scene.items())
    for item in r.scene.items():
        if isinstance(item, QGraphicsPixmapItem):
            assert type(item) in (PlayerTileItem, PlayerFadeItem)
            # Kachel plus Überlappungsstreifen, nie das ganze Original
            limit = TILE_SIZE + TILE_OVERLAP
            assert item.pixmap().width() <= limit and item.pixmap().height() <= limit


def test_grid_lines_not_in_black(app):
    from dnd_tool.core.grid import Grid

    pm = QPixmap(600, 400)
    pm.fill(QColor("white"))
    s = Scene(600, 400)
    s.release_to_players()
    s.set_grid(Grid(0, 0, 50))
    s.set_player_grid_visible(True)
    r = PlayerRenderer(pm)
    s.subscribe(lambda: r.apply(project(s)))
    s.reveal_circle(100, 100, 60)
    assert tile_pixel(r, 100, 120).name() == "#000000"  # Linie bei x=100 im Aufgedeckten
    assert tile_pixel(r, 120, 120).name() == "#ffffff"
    # Im Zugedeckten: alles schwarz, Linien nicht unterscheidbar
    image = r._tiles[(0, 0)].pixmap().toImage()
    for x, y in [(300, 300), (350, 320), (310, 350), (400, 300)]:
        assert QColor(image.pixel(x, y)).name() == "#000000"


def test_partial_mask_shows_map_and_tokens(magenta_case):
    s, r = magenta_case
    s.add_token(Token("a", 300, 300, "#ffffff"))
    s.add_token(Token("b", 900, 600, "#ffffff"))
    s.reveal_circle(300, 300, 80)
    assert r.map_shown and not r.covered
    assert set(r.items) == {"a"}
    assert tile_pixel(r, 300, 300).name() == MAGENTA
    assert tile_pixel(r, 900, 600).name() == "#000000"


def test_large_map_brush_update_is_fast(app):
    import time

    pm = QPixmap(8000, 8000)
    pm.fill(QColor("gray"))
    s = Scene(8000, 8000)
    s.release_to_players()
    r = PlayerRenderer(pm)
    s.subscribe(lambda: r.apply(project(s)))
    start = time.perf_counter()
    s.reveal_circle(4000, 4000, 300)  # erster Aufruf: alle 256 Kacheln
    full_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    for i in range(20):
        s.reveal_circle(4000 + 30 * i, 4000, 200)
    stroke_ms = (time.perf_counter() - start) * 1000 / 20
    print(f"8000 × 8000: komplett {full_ms:.0f} ms, Pinseltupfer {stroke_ms:.1f} ms")
    assert stroke_ms < 60


# --- Fehler aus der Probesession (2026-11-16): Linien an Kachelgrenzen ---


def test_no_seams_at_tile_borders_on_black_background(app):
    """Auf SCHWARZEM Hintergrund wie im Fenster rendern. Der erste Nahttest lief auf
    Weiß und konnte durchscheinendes Schwarz deshalb nicht finden."""
    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QPainter

    pm = QPixmap(3200, 2000)
    pm.fill(QColor(200, 200, 200))
    s = Scene(3200, 2000)
    s.release_to_players()
    r = PlayerRenderer(pm)
    s.subscribe(lambda: r.apply(project(s)))
    s.reveal_all()
    r.finish_fades()  # fertiges Bild nach der Überblendung (25c)
    bad = []
    for zoom in np.arange(0.20, 2.0, 0.037):
        rect = r.scene.sceneRect()
        image = QImage(
            int(rect.width() * zoom), int(rect.height() * zoom), QImage.Format.Format_RGB32
        )
        image.fill(QColor("black"))
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        r.scene.render(painter, QRectF(image.rect()), rect)
        painter.end()
        arr = np.frombuffer(image.constBits(), dtype=np.uint32).reshape(
            image.height(), image.bytesPerLine() // 4
        )[2:-2, 2 : image.width() - 2]
        lum = ((arr >> 16) & 255) * 0.3 + ((arr >> 8) & 255) * 0.59 + (arr & 255) * 0.11
        if (lum.mean(axis=1) < 190).any() or (lum.mean(axis=0) < 190).any():
            bad.append(round(float(zoom), 3))
    assert bad == [], f"Nähte bei Zoom {bad}"


def test_overlap_strip_follows_mask_changes(app):
    """Ändert sich die Maske im Überlappungsstreifen, muss auch die linke Kachel neu."""
    pm = QPixmap(1100, 700)
    pm.fill(QColor(MAGENTA))
    s = Scene(1100, 700)
    s.release_to_players()
    r = PlayerRenderer(pm)
    s.subscribe(lambda: r.apply(project(s)))
    s.reveal_all()
    # Maskenpunkt (128, 50) mit Mittelpunkt (514, 202): erster Punkt rechts der
    # Kachelgrenze bei x=512, liegt im Überlappungsstreifen der linken Kachel
    s.cover_circle(514, 202, 1)
    left = r._tiles[(0, 0)].pixmap().toImage()
    assert left.width() == TILE_SIZE + 4
    assert QColor(left.pixel(513, 202)).name() == "#000000"  # Überlappung mitgeschwärzt
    image = render_scene(r, 1.0)
    assert not magenta_share(image, 512, 200, 516, 204).any()
