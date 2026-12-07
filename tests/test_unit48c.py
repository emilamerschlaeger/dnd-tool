"""Tests für Plan 48c (B6 der Analyse 1): Masken im DM-Bild als Indexed8 mit Farbtabelle.
Pflicht: Jedes Pixmap Byte für Byte gleich dem aus dem alten ARGB32-Weg."""

import os
from types import SimpleNamespace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtGui import QImage, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.core.scene import Scene  # noqa: E402
from dnd_tool.ui_dm.renderer import (  # noqa: E402
    AREA_PREVIEW_ARGB,
    DM_FOG_ALPHA,
    LIGHT_AREA_TINTS,
    VISION_RGBA,
    DmRenderer,
)

W, H = 1000, 700


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def old_pixmap(argb: np.ndarray) -> QPixmap:
    """Weg vor Plan 48c: vier Bytes je Punkt als ARGB32, kopiert, dann fromImage."""
    argb = argb.astype(np.uint32)
    h, w = argb.shape
    image = QImage(argb.tobytes(), w, h, w * 4, QImage.Format.Format_ARGB32).copy()
    return QPixmap.fromImage(image)


def raw(pixmap: QPixmap) -> tuple:
    image = pixmap.toImage()
    return image.format(), image.width(), image.height(), image.constBits().tobytes()


def masks(seed, shape):
    rng = np.random.default_rng(seed)
    noise = rng.random(shape) < rng.uniform(0.1, 0.9)
    block = np.zeros(shape, bool)
    block[shape[0] // 4 : shape[0] // 2, shape[1] // 3 :] = True
    return [noise, block, np.zeros(shape, bool), np.ones(shape, bool)]


@pytest.fixture
def renderer(qapp):
    model = Scene(W, H)
    return DmRenderer(model, QPixmap(W, H))


def test_b6_fog_same_bytes(renderer):
    shape = renderer.model.fog.mask_copy().shape
    for k, mask in enumerate(masks(1, shape)):
        levels = np.where(mask, 0, 2).astype(np.uint8)
        renderer._draw_fog(levels)
        covered = levels == 0
        expected = old_pixmap(np.where(covered, np.uint32(DM_FOG_ALPHA) << 24, np.uint32(0)))
        assert raw(renderer._fog.pixmap()) == raw(expected), k
    renderer.model.reveal_all()
    renderer._draw_fog()
    covered = ~renderer.model.fog.mask_copy()
    expected = old_pixmap(np.where(covered, np.uint32(DM_FOG_ALPHA) << 24, np.uint32(0)))
    assert raw(renderer._fog.pixmap()) == raw(expected)


def test_b6_vision_same_bytes(renderer, monkeypatch):
    shape = renderer.model.fog.mask_copy().shape
    r, g, b, a = VISION_RGBA
    color = np.uint32((a << 24) | (r << 16) | (g << 8) | b)
    for k, mask in enumerate(masks(2, shape)[:2]):
        monkeypatch.setattr(renderer, "model", SimpleNamespace(vision=SimpleNamespace(mask=mask)))
        renderer._draw_vision()
        expected = old_pixmap(np.where(mask, color, np.uint32(0)))
        assert raw(renderer._vision_item.pixmap()) == raw(expected), k


def test_b6_light_areas_same_bytes(renderer):
    shape = renderer.model.fog.mask_copy().shape
    rng = np.random.default_rng(3)
    for k in range(3):
        areas = rng.integers(0, len(LIGHT_AREA_TINTS), shape).astype(np.uint8)
        if k == 2:
            areas[:, : shape[1] // 2] = 0  # große leere Fläche
        renderer.model.set_light_areas_loaded(areas)
        renderer._draw_light_areas()
        expected = old_pixmap(np.array(LIGHT_AREA_TINTS, dtype=np.uint32)[areas])
        assert raw(renderer._areas_item.pixmap()) == raw(expected), k


def test_b6_area_preview_same_bytes(renderer):
    shape = renderer.model.fog.mask_copy().shape
    for k, region in enumerate(masks(4, shape)):
        renderer.show_area_preview(region)
        expected = old_pixmap(np.where(region, np.uint32(AREA_PREVIEW_ARGB), np.uint32(0)))
        assert raw(renderer._area_preview.pixmap()) == raw(expected), k
        assert renderer.area_preview_visible


def test_b6_non_contiguous_mask(renderer):
    """Ausschnitt einer größeren Maske (nicht zusammenhängend im Speicher)."""
    shape = renderer.model.fog.mask_copy().shape
    big = np.random.default_rng(5).random((shape[0], shape[1] * 2)) < 0.5
    region = big[:, ::2]
    renderer.show_area_preview(region)
    expected = old_pixmap(np.where(region, np.uint32(AREA_PREVIEW_ARGB), np.uint32(0)))
    assert raw(renderer._area_preview.pixmap()) == raw(expected)


def test_b6_unknown_area_code_raises_like_before(renderer):
    """Ein Bereichscode ohne Farbe bricht ab wie vorher (IndexError), kein stilles Bild."""
    shape = renderer.model.fog.mask_copy().shape
    areas = np.zeros(shape, np.uint8)
    areas[3, 4] = len(LIGHT_AREA_TINTS)
    with pytest.raises(IndexError):
        DmRenderer._mask_pixmap(areas, LIGHT_AREA_TINTS)
    with pytest.raises(IndexError):
        np.array(LIGHT_AREA_TINTS, dtype=np.uint32)[areas]


def test_b6_covered_at_unchanged(renderer):
    """Testhelfer lesen weiter das Pixmap: zugedeckt dunkel, aufgedeckt durchsichtig."""
    assert renderer.covered_at(10, 10)
    renderer.model.reveal_all()
    renderer._draw_fog()
    assert not renderer.covered_at(10, 10)
