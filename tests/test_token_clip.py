"""Tests für F8: Tokens am Fog-Rand abschneiden (Entscheidung Emil, 2026-11-23)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QPointF, QRectF  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.core.walls import DOOR, Wall  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import PlayerRenderer, seen_region  # noqa: E402

RED = "#d03030"
GREEN = "#30a040"
ROOM = [
    Wall("a", 100, 100, 300, 100),
    Wall("b", 300, 100, 300, 150),
    Wall("t", 300, 150, 300, 200, DOOR),
    Wall("c", 300, 200, 300, 250),
    Wall("d", 300, 250, 100, 250),
    Wall("e", 100, 250, 100, 100),
]


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def white_map():
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    return QPixmap.fromImage(image)


def render(renderer):
    image = QImage(400, 300, QImage.Format.Format_ARGB32)
    image.fill(QColor("magenta"))
    painter = QPainter(image)
    renderer.scene.render(painter, QRectF(0, 0, 400, 300), QRectF(0, 0, 400, 300))
    painter.end()
    return image


def color_at(image, x, y):
    return QColor(image.pixel(x, y)).name()


def test_seen_region_inside_levels(qapp):
    """Seit 27c (E-079) eine glatte Teilmenge der Stufe 2, einen Block nach innen versetzt
    (bewusst geändert, vorher gleich der Stufe 2)."""
    levels = np.zeros((12, 20), dtype=np.uint8)
    levels[2:9, 3:15] = 2  # 7 x 12 Blöcke
    levels[9:11, 3:15] = 1  # erkundet gehört nicht dazu
    path = seen_region(levels, 4)
    assert path.contains(QPointF(9 * 4, 5.5 * 4))  # Mitte
    assert path.contains(QPointF(4 * 4 + 1, 5 * 4))  # einen Block hinter der linken Kante
    assert not path.contains(QPointF(3 * 4 + 1, 5 * 4))  # im Randblock: weggenommen
    assert not path.contains(QPointF(15 * 4 + 1, 5 * 4))  # rechts daneben
    assert not path.contains(QPointF(9 * 4, 10 * 4))  # erkundet
    assert not path.contains(QPointF(4 * 4 + 0.5, 3 * 4 + 0.5))  # Ecke abgerundet
    assert seen_region(np.zeros((4, 4), dtype=np.uint8), 4).isEmpty()


def test_monster_cut_at_fog_edge_with_brush(qapp):
    """Pinsel: Mitte aufgedeckt, ein Teil des Monsters im Fog: nur der helle Teil zu sehen."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.add_token(Token("orc", 200, 150, RED, True, 50))
    scene.paint_circles([(170, 150)], 40, reveal=True)  # deckt bis x = 210 auf
    scene.release_to_players()
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(project(scene))
    assert "orc" in renderer.items
    image = render(renderer)
    assert color_at(image, 195, 150) == RED  # im Aufgedeckten
    assert color_at(image, 218, 150) == "#000000"  # im Fog: abgeschnitten


def make_auto_scene():
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.set_vision_provider(vision_provider(scene))
    scene.set_walls(ROOM)
    scene.add_token(Token("pc", 175, 175, GREEN, True, 40, gives_vision=True))
    scene.release_to_players()
    scene.set_auto_vision(True)
    return scene


def test_monster_cut_to_currently_seen_with_auto_vision(qapp):
    """Monster mit Mehrheit im Raum, Rest hinter der geschlossenen Tür (erkundet): nur der
    gesehene Teil ist zu sehen, im nur Erkundeten verschwindet es (Wunsch Emil)."""
    scene = make_auto_scene()
    scene.toggle_door("t")
    scene.toggle_door("t")  # zweiter Raum jetzt erkundet (Stufe 1)
    scene.add_token(Token("orc", 290, 175, RED, True, 50))  # 265..315: Mehrheit im Raum
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000", explored_dim=50))
    renderer.apply(project(scene))
    assert "orc" in renderer.items
    image = render(renderer)
    assert color_at(image, 285, 175) == RED  # im gesehenen Raum
    assert color_at(image, 310, 175) != RED  # hinter der Tür, nur erkundet: abgeschnitten


def test_player_figure_always_whole(qapp):
    """Spielerfiguren immer ganz und hell, auch im Fog (Entscheidung Emil, F8)."""
    scene = make_auto_scene()
    scene.add_token(Token("far", 40, 40, GREEN, True, 40, gives_vision=True))  # außerhalb
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    snapshot = project(scene)
    assert {t.id for t in snapshot.tokens if t.player} == {"pc", "far"}
    renderer.apply(snapshot)
    image = render(renderer)
    assert color_at(image, 40, 40) == GREEN  # im Fog, trotzdem ganz zu sehen
    assert renderer.items["far"].parentItem() is None
    assert renderer.items["pc"].zValue() > renderer.clip_layer.zValue()


def test_clip_follows_level_changes(qapp):
    scene = make_auto_scene()
    scene.add_token(Token("orc", 340, 175, RED, True, 50))
    scene.toggle_door("t")
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(project(scene))
    assert color_at(render(renderer), 335, 175) == RED  # Tür offen: gesehen
    scene.toggle_door("t")
    renderer.apply(project(scene))
    assert "orc" not in renderer.items  # Feld ganz hinter der Tür: weg (E-081)


def test_flag_switch_moves_token_between_layers(qapp):
    scene = make_auto_scene()
    renderer = PlayerRenderer(white_map())
    renderer.apply(project(scene))
    assert renderer.items["pc"].parentItem() is None
    scene.set_gives_vision("pc", False)
    scene.set_gives_vision("pc", True)
    scene.tokens["pc"].gives_vision = False  # direkt, ohne Neuberechnung der Sicht
    renderer.apply(project(scene))
    assert renderer.items["pc"].parentItem() is renderer.clip_layer


def test_covered_scene_shows_no_monster_layer(qapp):
    scene = Scene(400, 300)
    scene.add_token(Token("orc", 200, 150, RED, True, 50))
    scene.reveal_all()
    scene.release_to_players()
    renderer = PlayerRenderer(white_map())
    renderer.apply(project(scene))
    scene.cover_all()
    renderer.apply(project(scene))
    assert renderer.clip_layer.shape().isEmpty()


def test_player_figure_whole_in_fog_with_brush(qapp):
    """E-080 (Praxischeck F8): Auch bei ausgeschalteter Sicht ist eine Spielerfigur im Fog
    ganz zu sehen. Ein Monster mit Feld ganz im Fog bleibt weg (E-081)."""
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    scene.add_token(Token("pc", 60, 60, GREEN, True, 40, gives_vision=True))
    scene.add_token(Token("orc", 340, 60, RED, True, 40))
    scene.add_token(Token("hidden_pc", 340, 240, GREEN, False, 40, gives_vision=True))
    scene.paint_circles([(200, 150)], 60, reveal=True)
    scene.release_to_players()
    snapshot = project(scene)
    assert {t.id for t in snapshot.tokens} == {"pc"}  # versteckte Figur und Monster fehlen
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(snapshot)
    image = render(renderer)
    assert color_at(image, 60, 60) == GREEN and color_at(image, 75, 60) == GREEN


def test_doorway_monster_cut_to_room_part(qapp):
    """E-081 mit F8: Monster in der Türöffnung, Tür zu. Es bleibt im Spielerbild, aber nur
    der Teil im gesehenen Raum ist zu sehen, hinter der Tür nichts."""
    scene = make_auto_scene()
    scene.add_token(Token("orc", 310, 175, RED, True, 50))  # Feld 285 bis 335
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(project(scene))
    assert "orc" in renderer.items
    image = render(renderer)
    assert color_at(image, 292, 175) == RED  # im Raum
    for x in (304, 315, 330):
        assert color_at(image, x, 175) != RED, x  # hinter der geschlossenen Tür


# --- Nach der Prüfung zu F8 und E-081 ---


def test_player_figure_visible_on_fully_covered_released_scene(qapp):
    """M1 (Entscheidung Emil): Freigegeben, aber alles zugedeckt: Spielerfiguren bleiben
    zu sehen, Monster nicht. Gesperrt bleibt das Bild ganz schwarz."""
    scene = Scene(400, 300)
    scene.add_token(Token("pc", 200, 150, GREEN, True, 40, gives_vision=True))
    scene.add_token(Token("orc", 100, 100, RED, True, 40))
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(project(scene))  # gesperrt
    assert color_at(render(renderer), 200, 150) == "#000000"
    scene.release_to_players()  # freigegeben, alles zugedeckt
    snapshot = project(scene)
    assert snapshot.fog.all_covered and {t.id for t in snapshot.tokens} == {"pc"}
    renderer.apply(snapshot)
    image = render(renderer)
    assert renderer.covered and color_at(image, 200, 150) == GREEN
    assert color_at(image, 100, 100) == "#000000"


def test_clip_follows_levels_while_token_stays(qapp):
    """M2: Die Stufen ändern sich, das Token bleibt im Bild, der Zuschnitt folgt."""
    scene = make_auto_scene()
    scene.add_token(Token("orc", 300, 175, RED, True, 50))  # Feld 275 bis 325, in der Tür
    renderer = PlayerRenderer(white_map(), PlayerDisplay(fog_rgb="#000000"))
    renderer.apply(project(scene))
    image = render(renderer)
    assert color_at(image, 290, 175) == RED and color_at(image, 315, 175) != RED
    scene.toggle_door("t")  # Tür auf: der Teil im zweiten Raum wird gesehen
    renderer.apply(project(scene))
    assert "orc" in renderer.items
    assert color_at(render(renderer), 315, 175) == RED
    scene.toggle_door("t")  # wieder zu: der Teil verschwindet, das Token bleibt
    renderer.apply(project(scene))
    assert "orc" in renderer.items and color_at(render(renderer), 315, 175) != RED


def png_bytes(color: str) -> bytes:
    from PySide6.QtCore import QBuffer, QByteArray, QIODevice

    image = QImage(32, 32, QImage.Format.Format_ARGB32)
    image.fill(QColor(color))
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(data)


def hand_snapshot(levels, tokens, width, height):
    from dnd_tool.core.player_snapshot import PlayerFog, PlayerSnapshot

    fog = PlayerFog(
        version=1,
        all_covered=not bool((levels > 0).any()),
        all_revealed=bool((levels == 2).all()),
        mask_width=levels.shape[1],
        mask_height=levels.shape[0],
        mask=(levels > 0).astype(np.uint8).tobytes(),
        mask_scale=4,
        levels=levels.astype(np.uint8).tobytes(),
    )
    return PlayerSnapshot(width, height, tuple(tokens), fog)


def render_size(renderer, width, height):
    image = QImage(width, height, QImage.Format.Format_ARGB32)
    image.fill(QColor("magenta"))
    painter = QPainter(image)
    renderer.scene.render(painter, QRectF(0, 0, width, height), QRectF(0, 0, width, height))
    painter.end()
    return image


def shrink_px(mask: np.ndarray, px: int) -> np.ndarray:
    """Nur Pixel, deren Umgebung von ``px`` Pixeln (alle 8 Richtungen) ganz in der Maske
    liegt. Außerhalb des Bildes zählt wie der Rand: Seit 28a (M2, E-093) reicht der
    Zuschnitt bis an den Kartenrand, außerhalb der Karte gibt es nichts zu verbergen
    (bewusst geändert)."""
    out = mask.copy()
    h, w = mask.shape
    padded = np.pad(mask, px, mode="edge")
    for dy in range(2 * px + 1):
        for dx in range(2 * px + 1):
            out &= padded[dy : dy + h, dx : dx + w]
    return out


def assert_only_in_seen(with_monsters, without, levels, width, height):
    """Jedes Pixel, das die Monster verändern, liegt mindestens 1 px innerhalb der Stufe 2.
    Seit 27c (Prüfbefund M2 nach 27c) ohne den früheren 1-px-Spielraum nach außen: Die
    glatte Kante liegt etwa einen halben Block (2 px) innerhalb."""
    a = np.frombuffer(with_monsters.constBits(), dtype=np.uint32).reshape(height, -1)[:, :width]
    b = np.frombuffer(without.constBits(), dtype=np.uint32).reshape(height, -1)[:, :width]
    diff = a != b
    seen = np.repeat(np.repeat(levels == 2, 4, axis=0), 4, axis=1)[:height, :width]
    leaks = diff & ~shrink_px(seen, 1)
    assert not leaks.any(), (
        f"{int(leaks.sum())} Pixel außerhalb der Sicht, zum Beispiel {np.argwhere(leaks)[:3]}"
    )
    return int(diff.sum())


@pytest.mark.parametrize("seed", range(6))
def test_differential_monsters_only_change_seen_pixels(qapp, seed):
    """N1 (Prüfung nach F8): Differenztest nur im Renderer, ohne die Regel im Kern. Mit und
    ohne Monster rendern: Unterschiede nur im Gesehenen. Karte 403 x 301 (kein Vielfaches
    von 4 und Maskenbreite kein Vielfaches von 8), Token-Bild, Skalierung 150 Prozent."""
    from dnd_tool.core.player_snapshot import PlayerToken

    rng = np.random.default_rng(seed)
    width, height = 403, 301
    shape = (-(-height // 4), -(-width // 4))
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    pixmap = QPixmap.fromImage(image)
    display = PlayerDisplay(fog_rgb="#000000", token_scale=150)
    monsters = [
        PlayerToken(
            f"m{i}",
            float(rng.uniform(0, width)),
            float(rng.uniform(0, height)),
            RED,
            float(rng.choice([20, 50, 100, 150])),
        )
        for i in range(8)
    ]
    monsters.append(PlayerToken("bild", 200.0, 150.0, RED, 80.0, png_bytes("#2040ff"), "bild-id"))
    players = [PlayerToken("pc", 60.0, 60.0, GREEN, 40.0, player=True)]
    full = PlayerRenderer(pixmap, display)
    bare = PlayerRenderer(pixmap, display)
    changed = 0
    for step in range(3):
        levels = rng.choice([0, 1, 2], size=shape, p=[0.4, 0.3, 0.3]).astype(np.uint8)
        # Zusammenhängende Flächen dazu: Einzelblöcke verschwinden seit 27c beim
        # Verkleinern, ohne Flächen wäre kein Monster mehr zu sehen (bewusst ergänzt)
        coarse = rng.choice([0, 2], size=(shape[0] // 8 + 1, shape[1] // 8 + 1))
        blocks = np.repeat(np.repeat(coarse, 8, axis=0), 8, axis=1)[: shape[0], : shape[1]]
        levels = np.maximum(levels, blocks).astype(np.uint8)
        full.apply(hand_snapshot(levels, players + monsters, width, height))
        bare.apply(hand_snapshot(levels, players, width, height))
        changed += assert_only_in_seen(
            render_size(full, width, height),
            render_size(bare, width, height),
            levels,
            width,
            height,
        )
        if step == 1:  # Anzeige-Änderung
            other = PlayerDisplay(fog_rgb="#000000", token_scale=120, explored_dim=30)
            full.set_display(other)
            bare.set_display(other)
            changed += assert_only_in_seen(
                render_size(full, width, height),
                render_size(bare, width, height),
                levels,
                width,
                height,
            )
    # Kennzeichen wechselt: Ein Monster wird Spielerfigur, danach wieder Monster
    as_player = PlayerToken(
        "m0", monsters[0].x, monsters[0].y, RED, monsters[0].diameter, player=True
    )
    full.apply(hand_snapshot(levels, players + [as_player] + monsters[1:], width, height))
    bare.apply(hand_snapshot(levels, players + [as_player], width, height))
    assert_only_in_seen(
        render_size(full, width, height), render_size(bare, width, height), levels, width, height
    )
    full.apply(hand_snapshot(levels, players + monsters, width, height))
    bare.apply(hand_snapshot(levels, players, width, height))
    assert_only_in_seen(
        render_size(full, width, height), render_size(bare, width, height), levels, width, height
    )
    assert changed > 0  # die Monster sind tatsächlich irgendwo zu sehen


def test_clip_region_time_on_large_map(qapp):
    """N3: Zeit des Zuschnitts bei großer Karte mit vielen Pinselflecken (nur gemessen)."""
    import time

    rng = np.random.default_rng(3)
    levels = np.zeros((1000, 1200), dtype=np.uint8)
    for _ in range(300):
        r, c = int(rng.integers(0, 1000)), int(rng.integers(0, 1200))
        levels[max(0, r - 15) : r + 15, max(0, c - 15) : c + 15] = 2
    start = time.perf_counter()
    path = seen_region(levels, 4)
    elapsed = (time.perf_counter() - start) * 1000
    # 27c: Im Spielerfenster nur in Fenstern um die Tokens, Grenze 15 ms bei 14 Tokens
    boxes = []
    for _ in range(14):
        x, y = float(rng.uniform(0, 4800)), float(rng.uniform(0, 4000))
        half = float(rng.choice([100, 200, 300])) / 2 * 1.06 + 1
        boxes.append((x - half, y - half, x + half, y + half))
    times = []
    for _ in range(5):
        start = time.perf_counter()
        seen_region(levels, 4, tuple(boxes))
        times.append((time.perf_counter() - start) * 1000)
    windows = sorted(times)[2]
    print(
        f"Zuschnitt-Region 4800 x 4000 mit 300 Flecken: ganze Karte {elapsed:.0f} ms, "
        f"14 Token-Fenster {windows:.1f} ms"
    )
    assert not path.isEmpty() and elapsed < 1000
    assert windows < 15
