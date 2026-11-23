"""Tests für Anzeige-Profile im Spielerfenster, Standard-Zoom und Dialog (Einheit 17, B3)."""

import json
import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QPoint, QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap, QWheelEvent  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.display import FOG_COLORS, DisplayProfiles, DisplaySettings  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import Scene, Token  # noqa: E402
from dnd_tool.storage.display_profiles import profile_file, save_profiles  # noqa: E402
from dnd_tool.ui_player.display import PlayerDisplay  # noqa: E402
from dnd_tool.ui_player.renderer import (  # noqa: E402
    TILE_SIZE,
    PlayerRenderer,
    opaque_argb,
    tone_table,
)
from dnd_tool.ui_player.window import PlayerWindow  # noqa: E402

MAGENTA = "#ff00ff"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def tile_array(renderer, key):
    image = renderer._tiles[key].pixmap().toImage().convertToFormat(QImage.Format.Format_RGB32)
    return (
        np.frombuffer(image.constBits(), dtype=np.uint32)
        .reshape(image.height(), image.bytesPerLine() // 4)[:, : image.width()]
        .copy()
    )


def pixel(renderer, x, y) -> int:
    key = (x // TILE_SIZE, y // TILE_SIZE)
    return int(tile_array(renderer, key)[y - key[1] * TILE_SIZE, x - key[0] * TILE_SIZE])


def covered_full(scene: Scene) -> np.ndarray:
    fog = scene.fog
    mask = fog.mask_copy()
    full = np.repeat(np.repeat(~mask, fog.scale, axis=0), fog.scale, axis=1)
    return full[: scene.map_height, : scene.map_width]


GRID_50 = Grid(0, 0, 50)


def case(color=MAGENTA, size=(1100, 700), display=None, grid=GRID_50):
    pm = QPixmap(*size)
    pm.fill(QColor(color))
    s = Scene(*size)
    s.release_to_players()
    if grid is not None:
        s.set_grid(grid)
        s.set_player_grid_visible(True)
    r = PlayerRenderer(pm, display)
    s.subscribe(lambda: r.apply(project(s)))
    r.apply(project(s))
    return s, r


def argb(rgb: str) -> int:
    return opaque_argb(rgb) & 0xFFFFFFFF


# --- Formel ---


def test_tone_table_identity_and_formula():
    assert (tone_table(0, 100) == np.arange(256)).all()  # N1: nichts verändert
    t = tone_table(0, 50)
    assert t[0] == 64 and t[255] == 191  # Kontrast 50 % hebt Schwarz an
    assert tone_table(50, 100)[0] == 128
    assert tone_table(-50, 200)[255] == 255 and tone_table(-50, 200)[0] == 0


def test_default_display_leaves_map_unchanged(qapp):
    s, r = case(color="#336699")
    s.reveal_all()
    assert pixel(r, 120, 130) == argb("#336699")


# --- Fog bleibt Fog (H2, H3, E-054) ---


@pytest.mark.parametrize("fog", list(FOG_COLORS))
@pytest.mark.parametrize("brightness", [-50, 50])
@pytest.mark.parametrize("contrast", [50, 200])
def test_covered_pixels_exactly_fog_color(qapp, fog, brightness, contrast):
    display = PlayerDisplay(brightness, contrast, FOG_COLORS[fog], "#ffffff", 10.0, 100)
    s, r = case(display=display)
    s.reveal_circle(300, 300, 80)
    s.reveal_circle(560, 500, 60)  # über die Kachelgrenze
    covered = covered_full(s)
    for tx, ty in r._tiles:
        arr = tile_array(r, (tx, ty))
        h, w = arr.shape
        region = covered[ty * TILE_SIZE : ty * TILE_SIZE + h, tx * TILE_SIZE : tx * TILE_SIZE + w]
        assert (arr[region] == argb(FOG_COLORS[fog])).all(), (tx, ty)
    # aufgedeckt: Magenta mit Helligkeit und Kontrast
    table = tone_table(brightness, contrast)
    expected = (0xFF << 24) | (int(table[255]) << 16) | (int(table[0]) << 8) | int(table[255])
    assert pixel(r, 310, 310) == expected


def test_display_change_keeps_lock(qapp):
    """Gegenprobe 5 als Test: Profilwechsel blendet bei gesperrter Szene nichts ein."""
    pm = QPixmap(1100, 700)
    pm.fill(QColor(MAGENTA))
    s = Scene(1100, 700)  # nicht freigegeben (E-042)
    s.reveal_all()
    r = PlayerRenderer(pm)
    r.apply(project(s))
    assert r.covered and not r.map_shown
    for fog in FOG_COLORS.values():
        r.set_display(PlayerDisplay(50, 50, fog, "#ffffff", 10.0, 200))
        assert r.covered and not r.map_shown
        assert r._fog.brush().color().rgba() & 0xFFFFFFFF == argb(fog)
        assert r._fog.brush().color().alpha() == 255


def window_image(window) -> np.ndarray:
    """Fenster als Bild, fertig nach der Überblendung (25c). Zwischenstände: test_fade.py."""
    window.renderer.finish_fades()
    QApplication.processEvents()
    image = window.grab().toImage().convertToFormat(QImage.Format.Format_RGB32)
    return (
        np.frombuffer(image.constBits(), dtype=np.uint32)
        .reshape(image.height(), image.bytesPerLine() // 4)[:, : image.width()]
        .copy()
    )


@pytest.mark.parametrize("fog", ["dunkelblau", "dunkelgrau"])
def test_locked_and_covered_window_is_one_color(qapp, fog):
    """H3: Fog-Fläche, Hintergrund und Rand gleiche Farbe, keine Kartenform erkennbar.
    Geprüft am echten Fenster, nicht über scene.render() (P5)."""
    rgb = FOG_COLORS[fog]
    pm = QPixmap(1000, 2000)  # Hochformat: im Breitbild bleibt Hintergrund sichtbar
    pm.fill(QColor(MAGENTA))
    s = Scene(1000, 2000)
    r = PlayerRenderer(pm, PlayerDisplay(fog_rgb=rgb))
    r.apply(project(s))
    window = PlayerWindow(r)
    window.resize(800, 450)
    window.show()
    QApplication.processEvents()
    window.show_region(-1000, 0, 3000, 2000)
    assert (window_image(window) == argb(rgb)).all()  # gesperrt
    s.release_to_players()
    s.cover_all()
    r.apply(project(s))
    assert (window_image(window) == argb(rgb)).all()  # ganz zugedeckt
    window.set_display(PlayerDisplay(brightness=50, contrast=50, fog_rgb=rgb))
    assert (window_image(window) == argb(rgb)).all()
    window.close()


# --- Grid (M3, N5, N6) ---


def test_grid_color_not_changed_by_tone(qapp):
    display = PlayerDisplay(50, 200, "#000000", "#808080", 10.0, 100)
    s, r = case(color="#ffffff", display=display)
    s.reveal_all()
    assert pixel(r, 100, 120) == argb("#808080")  # Linie bei x=100


def test_wide_grid_line_drawn_into_neighbor_tile(qapp):
    """M3: Zeichenrand aus der Linienstärke. Linie bei x=530 mit 40 px Breite reicht
    bis x=510 in Kachel (0, 0)."""
    display = PlayerDisplay(grid_rgb="#ffffff", grid_width=10.0)
    s, r = case(color="#000000", display=display, grid=Grid(130, 0, 400))
    s.reveal_all()
    assert pixel(r, 512, 100) == argb("#ffffff")
    assert pixel(r, 100, 100) == argb("#000000")


def test_no_seams_with_wide_grid_on_dark_blue_background(qapp):
    rgb = FOG_COLORS["dunkelblau"]
    display = PlayerDisplay(fog_rgb=rgb, grid_rgb="#ffffff", grid_width=10.0)
    s, r = case(color="#c8c8c8", size=(3200, 2000), display=display, grid=None)
    s.reveal_all()
    r.finish_fades()  # fertiges Bild nach der Überblendung (25c)
    bad = []
    for zoom in np.arange(0.20, 2.0, 0.073):
        rect = r.scene.sceneRect()
        image = QImage(
            int(rect.width() * zoom), int(rect.height() * zoom), QImage.Format.Format_RGB32
        )
        image.fill(QColor(rgb))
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


# --- Tokens (M4, N2) ---


def png_bytes() -> bytes:
    image = QImage(40, 40, QImage.Format.Format_ARGB32)
    image.fill(QColor("orange"))
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(data)


def test_token_scale_immediate_centered_and_cache_dropped(qapp):
    s, r = case()
    s.reveal_all()
    s.add_token(Token("a", 300, 300, "#ffffff"))
    s.set_token_image("a", "x.png", png_bytes())
    width = r.items["a"].rect().width()
    assert {k[1] for k in r.images._round} == {round(width)}
    tiles = r.tiles_rendered
    r.set_display(PlayerDisplay(token_scale=200))
    item = r.items["a"]
    assert item.rect().width() == pytest.approx(2 * width)  # ohne neuen Snapshot
    assert (item.pos().x(), item.pos().y()) == (300, 300)
    assert r.tiles_rendered == tiles  # Token-Größe rechnet keine Kacheln neu (M2)
    assert {k[1] for k in r.images._round} == {round(2 * width)}  # alte Größe verworfen


def test_display_change_rerenders_all_tiles(qapp):
    s, r = case()
    s.reveal_all()
    before = r.tiles_rendered
    r.set_display(PlayerDisplay(brightness=10))
    assert r.tiles_rendered - before == len(r._tiles)


def test_big_token_at_fog_edge_shown_when_field_partly_revealed(qapp):
    """Seit E-081 gilt nicht mehr der Mittelpunkt: Ein Teil des Felds genügt, das
    Spielerfenster zeigt nur diesen Teil (F8). Ganz im Fog bleibt ein Token weg."""
    s, r = case(display=PlayerDisplay(token_scale=200))
    s.reveal_circle(300, 300, 60)
    s.add_token(Token("drin", 300, 300, "#ffffff"))
    s.add_token(Token("rand", 375, 300, "#ffffff"))  # Mitte im Fog, Feld ragt hinein
    s.add_token(Token("draussen", 600, 300, "#ffffff"))  # Feld ganz im Fog
    assert set(r.items) == {"drin", "rand"}


# --- Programm: Profil laden, übertragen, Standard-Zoom ---


def make_map(tmp_path, name="karte.png", size=(3200, 2000)):
    image = QImage(*size, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / name
    image.save(str(path))
    return path


BEAMER = DisplaySettings(
    brightness=20,
    contrast=130,
    fog_color="dunkelblau",
    grid_color="weiß",
    grid_width=5.0,
    token_scale=150,
    default_cells=10,
)


def write_profiles(tmp_path, active="Beamer", beamer=BEAMER):
    profiles = DisplayProfiles().with_profile("Beamer", beamer).with_active(active)
    save_profiles(profile_file(tmp_path), profiles)
    return profiles


def show(a, qapp):
    a.dm_window.resize(1200, 800)
    a.dm_window.show()
    a.player_window.resize(1600, 900)
    a.player_window.show()
    qapp.processEvents()
    a.fit_maps()
    qapp.processEvents()


@pytest.fixture
def beamer_app(qapp, tmp_path):
    write_profiles(tmp_path)
    a = App(make_map(tmp_path), base_dir=tmp_path)
    yield a
    a.player_window.close()
    a.dm_window.hide()


def test_app_transfers_every_value(beamer_app):
    """N7: jeder Einstellungswert kommt im Spielerfenster an."""
    d = beamer_app.player_renderer.display
    assert d == PlayerDisplay(20, 130, FOG_COLORS["dunkelblau"], "#ffffff", 5.0, 150)
    brush = beamer_app.player_window.backgroundBrush().color()
    assert brush.rgba() & 0xFFFFFFFF == argb(FOG_COLORS["dunkelblau"])
    assert beamer_app.dm_window.action_display.text() == "Anzeige: Beamer …"


def test_map_switch_keeps_display(beamer_app, tmp_path):
    beamer_app.open_map(make_map(tmp_path, "neu.png", (2000, 1000)))
    assert beamer_app.player_renderer.display.fog_rgb == FOG_COLORS["dunkelblau"]
    assert beamer_app.player_renderer._fog.brush().color().name() == FOG_COLORS["dunkelblau"]


def test_default_zoom_on_fit_with_grid(beamer_app, qapp):
    beamer_app.scene.set_grid(Grid(0, 0, 100))
    show(beamer_app, qapp)
    x, y, w, h = beamer_app.camera.visible()
    assert w == pytest.approx(1000)  # 10 Felder
    shown = beamer_app.player_window.visible_scene_rect()
    assert shown.width() == pytest.approx(1000, abs=2)


def test_default_zoom_without_grid_is_whole_map(beamer_app, qapp):
    show(beamer_app, qapp)
    assert beamer_app.camera.target == pytest.approx((0, 0, 3200, 2000))


def wheel(view, delta, mods):
    vp = view.viewport()
    p = QPointF(vp.rect().center())
    QApplication.sendEvent(
        vp,
        QWheelEvent(
            p,
            QPointF(vp.mapToGlobal(p.toPoint())),
            QPoint(0, 0),
            QPoint(0, delta),
            Qt.MouseButton.NoButton,
            mods,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        ),
    )


def test_player_zoom_after_default_both_ways(beamer_app, qapp):
    """P1 im Programm: Umschalt+Mausrad zoomt nach dem Standard-Zoom in beide Richtungen."""
    beamer_app.scene.set_grid(Grid(0, 0, 100))
    show(beamer_app, qapp)
    view = beamer_app.dm_window.view
    width = beamer_app.camera.visible()[2]
    wheel(view, 120, Qt.KeyboardModifier.ShiftModifier)
    assert beamer_app.camera.visible()[2] < width
    for _ in range(40):
        wheel(view, -120, Qt.KeyboardModifier.ShiftModifier)
    assert beamer_app.camera.target == pytest.approx((0, 0, 3200, 2000))
    frame = beamer_app.dm_renderer.player_frame.rect()
    shown = beamer_app.player_window.visible_scene_rect()
    assert frame.width() == pytest.approx(shown.width(), abs=frame.width() / 1600 + 1e-6)


def test_first_calibration_moves_only_players(beamer_app, qapp):
    show(beamer_app, qapp)
    view = beamer_app.dm_window.view
    view.scale(4, 4)  # Kalibrieren bei mindestens 400 % (E-041)
    dm_zoom = view.zoom()
    dm_center = view.mapToScene(view.viewport().rect().center())
    beamer_app.scene.set_grid(Grid(0, 0, 100))
    assert beamer_app.camera.visible()[2] == pytest.approx(1000)
    assert view.zoom() == pytest.approx(dm_zoom)
    assert view.mapToScene(view.viewport().rect().center()) == dm_center
    # Neu-Kalibrieren: kein Standard-Zoom
    beamer_app.camera.zoom(0.5)
    target = beamer_app.camera.target
    beamer_app.scene.set_grid(Grid(0, 0, 120))
    assert beamer_app.camera.target[2] == pytest.approx(target[2])


def test_map_switch_and_load_use_new_cell_size(beamer_app, qapp, tmp_path):
    show(beamer_app, qapp)
    beamer_app.scene.set_grid(Grid(0, 0, 100))
    beamer_app.dm_window.ask_scene_name = lambda suggestion: "probe"
    assert beamer_app.save_as()
    beamer_app.open_map(make_map(tmp_path, "neu.png", (2000, 1000)))
    qapp.processEvents()
    assert beamer_app.camera.target == pytest.approx((0, 0, 2000, 1000))  # ohne Grid
    beamer_app.load("probe")
    qapp.processEvents()
    assert beamer_app.camera.cell_size == 100
    assert beamer_app.camera.visible()[2] == pytest.approx(1000)


# --- Dialog (M6, P7) ---


def test_dialog_preview_cancel_restores(beamer_app, qapp, monkeypatch):
    win = beamer_app.dm_window
    seen = {}

    def run(dialog):
        dialog.brightness.setValue(-30)
        assert dialog.timer.isActive()  # gebündelt
        dialog._preview()
        seen["preview"] = beamer_app.player_renderer.display.brightness
        dialog.fog_color.setCurrentIndex(dialog.fog_color.findData("schwarz"))  # Timer läuft
        dialog.reject()
        assert not dialog.timer.isActive()
        return False

    monkeypatch.setattr(win, "run_display_dialog", run)
    win.edit_display()
    assert seen["preview"] == -30
    assert beamer_app.player_renderer.display.brightness == 20
    assert beamer_app.player_renderer.display.fog_rgb == FOG_COLORS["dunkelblau"]
    QApplication.processEvents()
    time.sleep(0.2)
    QApplication.processEvents()
    assert beamer_app.player_renderer.display.fog_rgb == FOG_COLORS["dunkelblau"]


def test_dialog_ok_saves_both_profiles_and_active(beamer_app, monkeypatch, tmp_path):
    win = beamer_app.dm_window

    def run(dialog):
        dialog.contrast.setValue(150)  # Beamer
        dialog.profile.setCurrentIndex(0)  # Monitor
        dialog.token_scale.setValue(80)
        dialog.accept()
        return True

    monkeypatch.setattr(win, "run_display_dialog", run)
    win.edit_display()
    data = json.loads(profile_file(tmp_path).read_text(encoding="utf-8"))
    assert data["active"] == "Monitor"
    assert data["profiles"]["Beamer"]["contrast"] == 150
    assert data["profiles"]["Monitor"]["token_scale"] == 80
    assert beamer_app.player_renderer.display.token_scale == 80
    assert win.action_display.text() == "Anzeige: Monitor …"


def test_dialog_standard_resets_only_shown_profile(beamer_app, monkeypatch):
    win = beamer_app.dm_window

    def run(dialog):
        dialog.profile.setCurrentIndex(0)
        dialog.brightness.setValue(10)
        dialog.profile.setCurrentIndex(1)  # Beamer zeigen
        dialog.defaults_button.click()
        dialog.accept()
        return True

    monkeypatch.setattr(win, "run_display_dialog", run)
    win.edit_display()
    profiles = beamer_app.profiles
    assert profiles.get("Beamer") == DisplaySettings()
    assert profiles.get("Monitor").brightness == 10


# --- Leistung (P6) ---


def test_full_rerender_largest_map_within_limit(qapp):
    """Grenze vor der Messung festgelegt: höchstens 600 ms (Plan Einheit 17)."""
    s, r = case(color="#777777", size=(4950, 6750), grid=Grid(0, 0, 150))
    s.reveal_all()
    start = time.perf_counter()
    r.set_display(PlayerDisplay(20, 130, "#000000", "#ffffff", 10.0, 100))
    ms = (time.perf_counter() - start) * 1000
    print(f"4950 × 6750, volle Neuberechnung mit Helligkeit, Kontrast, Grid 10 %: {ms:.0f} ms")
    assert ms <= 600


def test_broken_profile_file_hint_and_untouched(qapp, tmp_path):
    """N4: kaputte Datei: Standardwerte, Hinweis in der Statuszeile, Datei unverändert."""
    file = profile_file(tmp_path)
    file.parent.mkdir(parents=True)
    file.write_text("{kaputt", encoding="utf-8")
    a = App(make_map(tmp_path), base_dir=tmp_path)
    try:
        assert "nicht lesbar" in a.dm_window.statusBar().currentMessage()
        assert a.player_renderer.display == PlayerDisplay()
        assert file.read_text(encoding="utf-8") == "{kaputt"
    finally:
        a.player_window.close()
        a.dm_window.hide()


def test_apply_tone_equals_per_byte_table():
    """Schnelle Umrechnung in Byte-Paaren rechnet genau wie die Tabelle pro Byte."""
    from dnd_tool.ui_player.renderer import apply_tone

    rng = np.random.default_rng(1)
    raw = rng.integers(0, 256, (37, 64 * 4), dtype=np.uint8)
    raw[:, 3::4] = 255
    for brightness, contrast in [(0, 100), (-50, 50), (50, 200), (13, 77)]:
        got = raw.copy()
        apply_tone(got, 64, brightness, contrast)
        want = raw.copy()
        channels = want.reshape(37, 64, 4)
        channels[..., :3] = tone_table(brightness, contrast)[channels[..., :3]]
        assert np.array_equal(got, want), (brightness, contrast)


# --- Grid-Linien bei allen Zoomstufen sichtbar (Abnahme M1b, Rückmeldung 2) ---


def weak_grid_lines(width_pct: float, zoom: float) -> int:
    """Zahl der senkrechten Grid-Linien, die gerendert weniger als 20 % abdunkeln."""
    w, h, cell = 3200, 2000, 100
    s, r = case(
        color="#c8c8c8",
        size=(w, h),
        display=PlayerDisplay(grid_width=width_pct),
        grid=Grid(0, 0, cell),
    )
    s.reveal_all()
    rect = r.scene.sceneRect()
    image = QImage(int(w * zoom), int(h * zoom), QImage.Format.Format_RGB32)
    image.fill(QColor("black"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    r.scene.render(painter, QRectF(image.rect()), rect)
    painter.end()
    arr = np.frombuffer(image.constBits(), dtype=np.uint32).reshape(
        image.height(), image.bytesPerLine() // 4
    )[:, : image.width()]
    band = (arr & 255).astype(float)[int(0.3 * image.height()) : int(0.7 * image.height())]
    column = band.mean(axis=0)
    weak = 0
    for k in range(1, w // cell):
        x = k * cell * zoom
        darkening = 200 - column[max(int(x) - 1, 0) : int(x) + 3].min()
        weak += darkening < 40
    return weak


@pytest.mark.parametrize("zoom", [float(z) for z in np.arange(0.5, 1.01, 0.05)])
def test_thin_grid_lines_visible_from_half_size(qapp, zoom):
    assert weak_grid_lines(2.0, zoom) == 0


@pytest.mark.parametrize("zoom", [float(z) for z in np.arange(0.25, 1.01, 0.05)])
def test_wide_grid_lines_visible_when_zoomed_out(qapp, zoom):
    assert weak_grid_lines(5.0, zoom) == 0


def test_tiles_scale_smoothly(qapp):
    _, r = case()
    assert all(
        t.transformationMode() == Qt.TransformationMode.SmoothTransformation
        for t in r._tiles.values()
    )


# --- Zwischenspeicher der Kacheln im echten Fenster (Abnahme M1b, Rückmeldung 2) ---


def player_window_case(color, size=(1100, 700), display=None):
    s, r = case(color=color, size=size, display=display, grid=None)
    window = PlayerWindow(r)
    window.resize(900, 600)
    window.show()
    QApplication.processEvents()
    return s, r, window


def test_cover_after_cached_reveal_in_window(qapp):
    """Der Zwischenspeicher darf nach dem Zudecken nie den alten Inhalt zeigen."""
    rgb = FOG_COLORS["dunkelblau"]
    s, r, window = player_window_case(MAGENTA, display=PlayerDisplay(fog_rgb=rgb))
    try:
        for zoom_width in (1100, 2200, 600):
            window.show_region(0, 0, zoom_width, zoom_width * 600 / 900)
            s.reveal_all()
            image = window_image(window)  # Zwischenspeicher gefüllt
            assert (image == argb(MAGENTA)).any()
            s.cover_all()
            assert not (window_image(window) == argb(MAGENTA)).any()
            s.reveal_all()
            window_image(window)
            s.cover_circle(300, 300, 150)
            image = window_image(window)
            scale = 900 / zoom_width
            y, x = int(300 * scale), int(300 * scale)
            if y < image.shape[0] and x < image.shape[1]:
                assert image[y, x] == argb(rgb)
            s.cover_all()
    finally:
        window.close()


@pytest.mark.parametrize("width", [600, 1100, 1700, 2300, 2700])  # Ausschnitt ganz auf der Karte
def test_no_seams_in_window_with_cache(qapp, width):
    rgb = FOG_COLORS["dunkelblau"]
    s, r, window = player_window_case(
        "#c8c8c8", size=(3200, 2000), display=PlayerDisplay(fog_rgb=rgb)
    )
    try:
        s.reveal_all()
        window.show_region(100, 100, width, width * 600 / 900)
        image = window_image(window)
        lum = (image & 255).astype(float)
        assert (lum.mean(axis=1) > 190).all() and (lum.mean(axis=0) > 190).all()
    finally:
        window.close()
