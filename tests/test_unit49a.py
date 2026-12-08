"""Tests zu Plan 49a (B10): Fog-Maske mit zlib-Stufe 6 statt 9, ohne Qt."""

import base64
import zlib

import numpy as np
import pytest

import dnd_tool.storage.scene_file as sf
from dnd_tool.core.scene import Scene


def random_scene(width, height, seed, share=0.5):
    scene = Scene(width, height)
    rng = np.random.default_rng(seed)
    scene.fog.set_mask(rng.random((scene.fog.mask_height, scene.fog.mask_width)) < share)
    return scene


def blocky_scene(width, height, seed):
    """Große zusammenhängende Flächen wie ein echtes Erkundungsgedächtnis."""
    scene = Scene(width, height)
    rng = np.random.default_rng(seed)
    mask = np.ones((scene.fog.mask_height, scene.fog.mask_width), bool)
    for _ in range(12):
        r, c = rng.integers(0, mask.shape[0]), rng.integers(0, mask.shape[1])
        mask[r : r + rng.integers(5, 200), c : c + rng.integers(5, 200)] = False
    scene.fog.set_mask(mask)
    return scene


SCENES = [
    lambda: random_scene(4, 4, 1),
    lambda: random_scene(33, 9, 2),
    lambda: random_scene(803, 517, 3, 0.9),
    lambda: blocky_scene(4800, 4000, 4),
    lambda: random_scene(1, 1, 5),
]


@pytest.mark.parametrize("make", SCENES)
def test_fog_written_with_level_6(make):
    scene = make()
    packed = np.packbits(scene.fog.mask_copy(), axis=None).tobytes()
    data = sf.encode_fog(scene)["data"]
    assert base64.b64decode(data) == zlib.compress(packed, 6)


@pytest.mark.parametrize("make", SCENES)
def test_fog_roundtrip_bit_exact(make):
    scene = make()
    decoded = sf.decode_fog(sf.encode_fog(scene), scene)
    assert np.array_equal(decoded, scene.fog.mask_copy())


@pytest.mark.parametrize("level", [9, 1, 0])
@pytest.mark.parametrize("make", SCENES)
def test_older_levels_still_load(make, level):
    """Dateien von vor 49a (Stufe 9) und jede andere Stufe lesen sich gleich."""
    scene = make()
    packed = np.packbits(scene.fog.mask_copy(), axis=None).tobytes()
    entry = dict(sf.encode_fog(scene))
    entry["data"] = base64.b64encode(zlib.compress(packed, level)).decode("ascii")
    assert np.array_equal(sf.decode_fog(entry, scene), scene.fog.mask_copy())


def test_level_6_stays_compact():
    """Großes Gedächtnis mit Flächen: kaum größer als mit Stufe 9."""
    scene = blocky_scene(4800, 4000, 4)
    packed = np.packbits(scene.fog.mask_copy(), axis=None).tobytes()
    size6 = len(base64.b64decode(sf.encode_fog(scene)["data"]))
    size9 = len(zlib.compress(packed, 9))
    assert size6 <= size9 * 1.25 + 64
