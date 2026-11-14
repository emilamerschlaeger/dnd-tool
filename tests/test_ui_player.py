"""Tests für ui_common und ui_player (Einheit 1b), offscreen."""

import ast
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QColor, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QGraphicsPixmapItem  # noqa: E402

from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.ui_common.camera_view import CameraView  # noqa: E402
from dnd_tool.ui_player.renderer import (
    FogItem,
    PlayerGridItem,
    PlayerRenderer,
    PlayerTokenItem,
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


def map_item(renderer):
    return next(i for i in renderer.scene.items() if isinstance(i, QGraphicsPixmapItem))


# --- Fog (E-040) ---


def test_starts_covered_before_any_snapshot(pixmap):
    r = PlayerRenderer(pixmap)
    assert r.covered
    assert not map_item(r).isVisible()


def test_covered_scene_shows_no_map_and_no_tokens(renderer):
    assert renderer.covered
    assert not map_item(renderer).isVisible()
    assert renderer.items == {}


def test_reveal_and_cover(renderer, scene):
    scene.reveal_all()
    assert not renderer.covered
    assert map_item(renderer).isVisible()
    assert set(renderer.items) == {"red"}
    scene.cover_all()
    assert renderer.covered
    assert not map_item(renderer).isVisible()
    assert renderer.items == {}


def test_fog_is_opaque_and_on_top(renderer, scene):
    fog = next(i for i in renderer.scene.items() if isinstance(i, FogItem))
    assert fog.brush().color().alpha() == 255
    assert fog.opacity() == 1.0
    scene.reveal_all()
    assert fog.zValue() > max(i.zValue() for i in renderer.items.values())
    assert fog.zValue() > map_item(renderer).zValue()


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
    scene.reveal_all()
    scene.set_visibility("blue", True)
    allowed = (QGraphicsPixmapItem, PlayerTokenItem, FogItem, PlayerGridItem)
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


# --- K4: Grid-Overlay im Spielerfenster (Einheit 4b) ---


def test_player_grid_follows_snapshot(renderer, scene):
    from dnd_tool.core.grid import Grid

    scene.reveal_all()
    assert not renderer.grid_shown
    scene.set_grid(Grid(0, 0, 50))
    assert not renderer.grid_shown  # kalibriert, aber nicht eingeschaltet
    scene.set_player_grid_visible(True)
    assert renderer.grid_shown
    grid_item = next(i for i in renderer.scene.items() if isinstance(i, PlayerGridItem))
    assert grid_item.pen().color().name() == "#000000"  # schwarz (Wunsch Emil)
    assert grid_item.pen().widthF() == pytest.approx(50 * 0.02)  # relativ zur Zelle
    scene.set_player_grid_visible(False)
    assert not renderer.grid_shown


def test_player_grid_below_tokens_and_fog_and_hidden_when_covered(renderer, scene):
    from dnd_tool.core.grid import Grid

    scene.set_grid(Grid(0, 0, 50))
    scene.set_player_grid_visible(True)
    assert not renderer.grid_shown  # zugedeckt: auch das Grid ist weg
    scene.reveal_all()
    grid_item = next(i for i in renderer.scene.items() if isinstance(i, PlayerGridItem))
    fog = next(i for i in renderer.scene.items() if isinstance(i, FogItem))
    assert grid_item.zValue() < fog.zValue()
    assert grid_item.zValue() < min(i.zValue() for i in renderer.items.values())
    scene.cover_all()
    assert not renderer.grid_shown
