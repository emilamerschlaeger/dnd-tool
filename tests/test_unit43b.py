"""Tests für Plan 43b: Nacharbeit nach der Prüfung nach dem Bau zu 43. Übergabe ans
Spielerfenster deckt bei jedem Fehler zu (auch Snapshot), Fehlerweg zuerst zudecken, neues
Monster-Token gleich im Zuschnitt, Listener-Fehler auf der Konsole, M4 mit Streifen außerhalb
des Rings, N1 mit einem Beispielbild von Emil."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap  # noqa: E402
from tests.test_unit42 import png, ring_image  # noqa: E402
from tests.test_unit43 import (  # noqa: E402
    MH,
    MW,
    door_scene,
    failing_provider,
    level_at,
    snapshot,
)
from tests.test_unit43 import app as app  # noqa: E402, F401  (Fixture)
from tests.test_unit43 import qapp as qapp  # noqa: E402, F401  (Fixture)

import dnd_tool.app as app_module  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import PlayerToken  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.ui_common.images import decode_image, find_ring, trim_transparent  # noqa: E402
from dnd_tool.ui_player.renderer import PlayerRenderer, PlayerTokenItem  # noqa: E402

W, H = 600, 400
ASSETS = Path(__file__).resolve().parents[1] / "assets" / "tokens"


# --- Mittel: Übergabe ans Spielerfenster deckt auch bei scheiterndem Snapshot zu ---


def failing_project(monkeypatch, state: dict) -> None:
    real = app_module.project

    def project(scene):
        if state.get("project_fails"):
            raise MemoryError("Snapshot simuliert")
        return real(scene)

    monkeypatch.setattr(app_module, "project", project)


def test_snapshot_fails_in_failure_path_covers(app, monkeypatch):
    """Sicht und Snapshot scheitern zusammen (voller Speicher): Das Spielerfenster zeigt
    nicht den alten, offenen Stand, sondern ist zugedeckt."""
    scene = app.scene
    state = failing_provider(scene)
    failing_project(monkeypatch, state)
    door, _ = door_scene(scene)
    assert level_at(app.player_renderer._last_snapshot, 125, 250) == 2
    assert not app.player_renderer.covered
    state["fail"] = True
    state["project_fails"] = True
    with pytest.raises(MemoryError, match="^simuliert$"):  # der Fehler der Sicht gewinnt
        scene.toggle_door(door)
    assert app.player_renderer.covered
    assert not any(t.isVisible() for t in app.player_renderer._tiles.values())
    # Danach wieder normal: nächste Benachrichtigung deckt auf, Tür zu
    state["fail"] = False
    state["project_fails"] = False
    scene.set_player_grid_visible(True)
    app.player_renderer.finish_fades()
    assert not app.player_renderer.covered
    assert level_at(app.player_renderer._last_snapshot, 125, 250) < 2


def test_snapshot_fails_alone_covers_and_raises(app, monkeypatch):
    scene = app.scene
    state = {}
    failing_project(monkeypatch, state)
    door_scene(scene)
    assert not app.player_renderer.covered
    state["project_fails"] = True
    with pytest.raises(MemoryError, match="Snapshot"):
        scene.set_player_grid_visible(True)
    assert app.player_renderer.covered


# --- Niedrig: Listener-Fehler auf der Konsole, Nachfolger erreicht ---


def test_listener_after_broken_one_is_reached_and_error_printed(qapp, capsys):
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    state = failing_provider(scene)
    scene.add_token(Token("pc", 125, 75, "#00ff00", True, 50, gives_vision=True))
    scene.set_auto_vision(True)
    reached = []

    def broken():
        raise ValueError("Listener kaputt")

    scene.subscribe(broken)
    scene.subscribe(lambda: reached.append(scene.vision))
    state["fail"] = True
    with pytest.raises(MemoryError):
        scene.move_token("pc", 175, 75)
    assert reached == [None]  # nach dem kaputten Listener erreicht, mit "keine Sicht"
    assert "Listener kaputt" in capsys.readouterr().err


# --- Niedrig und Testlücke M3: zuerst zudecken, Kacheln aus, Überblendungen weg ---


def renderer_with_fades() -> tuple[PlayerRenderer, bytes]:
    pixmap = QPixmap(W, H)
    pixmap.fill(QColor("#808080"))
    renderer = PlayerRenderer(pixmap)
    half = bytearray(MW * MH)
    for row in range(MH):
        for col in range(MW // 2):
            half[row * MW + col] = 2
    renderer.apply(snapshot(bytes(half)))
    renderer.finish_fades()
    return renderer, bytes([2]) * (MW * MH)  # Aufdecken: blendet über


def assert_fully_covered(renderer: PlayerRenderer) -> None:
    assert renderer.covered
    assert not any(t.isVisible() for t in renderer._tiles.values())
    assert not renderer._fades


@pytest.mark.parametrize("place", ["token_loop", "late_tile"])
def test_abort_covers_tiles_and_clears_fades(qapp, monkeypatch, place):
    renderer, levels = renderer_with_fades()
    token = PlayerToken("m", 100, 100, "#d03030", 100, b"", "", False)
    if place == "token_loop":

        def failing(self, *args, **kwargs):
            raise MemoryError("simuliert")

        monkeypatch.setattr(PlayerTokenItem, "__init__", failing)
    else:
        real = PlayerRenderer._mix_tile
        calls = {"n": 0}

        def failing(self, *args, **kwargs):
            calls["n"] += 1
            if calls["n"] == 2:  # Überblendung der ersten Kachel läuft schon
                assert self._fades
                raise MemoryError("simuliert")
            return real(self, *args, **kwargs)

        monkeypatch.setattr(PlayerRenderer, "_mix_tile", failing)
        renderer.partial_updates = False
    with pytest.raises(MemoryError):
        renderer.apply(snapshot(levels, (token,), version=2))
    assert_fully_covered(renderer)


def test_cover_after_error_covers_even_if_cleanup_fails(qapp, monkeypatch):
    renderer, _ = renderer_with_fades()
    assert not renderer.covered

    def broken(self):
        raise RuntimeError("Aufräumen kaputt")

    monkeypatch.setattr(PlayerRenderer, "_clear_fades", broken)
    with pytest.raises(RuntimeError):
        renderer.cover_after_error()
    assert renderer.covered
    assert not any(t.isVisible() for t in renderer._tiles.values())


def test_new_monster_token_never_added_without_clip(qapp, monkeypatch):
    pixmap = QPixmap(W, H)
    pixmap.fill(QColor("#808080"))
    renderer = PlayerRenderer(pixmap)
    added = []
    real_add = renderer.scene.addItem

    def add(item):
        added.append((item, item.parentItem()))
        return real_add(item)

    monkeypatch.setattr(renderer.scene, "addItem", add)
    monster = PlayerToken("m", 300, 200, "#d03030", 100, png(ring_image()), "bild", False)
    figure = PlayerToken("p", 100, 100, "#00ff00", 100, b"", "", True)
    renderer.apply(snapshot(bytes([2]) * (MW * MH), (monster, figure)))
    tokens = [i for i, _ in added if isinstance(i, PlayerTokenItem)]
    assert tokens == [renderer.items["p"]]  # nur die Spielerfigur direkt in die Szene
    assert renderer.items["m"].parentItem() is renderer.clip_layer
    assert renderer.items["p"].parentItem() is None


# --- M4: Streifen direkt außerhalb des Rings ---


def ring_on(size: int, r: float, background=None, rects=(), thickness=14) -> QImage:
    """Ring mit Radius r mittig, Überstände als Rechtecke in Vielfachen von r um die Mitte."""
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(QColor(background) if background else Qt.GlobalColor.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    c = size / 2
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(60, 80, 140))
    p.drawEllipse(QPointF(c, c), r - thickness / 2, r - thickness / 2)
    p.setBrush(QColor(0, 220, 0))
    for x0, y0, x1, y1 in rects:
        p.drawRect(QRectF(c + x0 * r, c + y0 * r, (x1 - x0) * r, (y1 - y0) * r))
    p.setPen(QPen(QColor(200, 25, 25), thickness))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawEllipse(QPointF(c, c), r - thickness / 2, r - thickness / 2)
    p.end()
    return image


R = 120
OVERHANGS = {
    "voll_breit_0_3R": (400, [(-1.3, -1, -0.5, 1)]),
    "voll_breit_beidseitig": (400, [(-1.3, -1, -0.5, 1), (0.5, -1, 1.3, 1)]),
    "halbe_breite_lang": (600, [(-2.5, -0.6, -0.5, 0.6)]),
    "fluegel": (500, [(-1.6, -1.6, 1.6, -0.5), (-1.6, -1, -0.5, 0.5), (0.5, -1, 1.6, 0.5)]),
}


@pytest.mark.parametrize("name", list(OVERHANGS))
def test_m4_wide_overhang_keeps_ring(qapp, name):
    """Fälle der Prüfung: Die alte Regel lehnte breite Überstände ab."""
    size, rects = OVERHANGS[name]
    ring = find_ring(trim_transparent(ring_on(size, R, rects=rects)))
    assert ring is not None
    assert abs(ring.radius - R) <= 1.5


@pytest.mark.parametrize(
    "size,background,rects",
    [(400, "white", ()), (2 * R, "white", ()), (400, None, [(-1.5, -1.5, 1.5, 1.5)])],
    ids=["weisser_grund", "weiss_ring_am_rand", "aura_rundum"],
)
def test_m4_background_around_ring_is_no_ring(qapp, size, background, rects):
    assert find_ring(trim_transparent(ring_on(size, R, background, rects))) is None


# --- N1 mit einem Beispielbild von Emil (nur gelesen), hochskaliert ---


@pytest.mark.skipif(not ASSETS.is_dir(), reason="Beispielbilder von Emil fehlen")
def test_n1_example_upscaled_found_on_small_copy(qapp):
    path = ASSETS / "Aarakocra Aeromancer.webp"
    if not path.is_file():
        pytest.skip("Beispielbild fehlt")
    image = trim_transparent(decode_image(path.read_bytes()))
    small = find_ring(image)
    big_image = image.scaled(
        1024, 1024, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
    )
    big = find_ring(big_image)
    assert small is not None and big is not None
    factor = big_image.width() / image.width()
    assert abs(big.radius - small.radius * factor) <= 0.01 * big.radius
    assert abs(big.cx - small.cx * factor) <= 3 and abs(big.cy - small.cy * factor) <= 3
