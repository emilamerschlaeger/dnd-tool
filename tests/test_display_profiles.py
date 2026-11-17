"""Tests für Anzeige-Einstellungen und ihre Speicherung (Einheit 17, B3), ohne Qt."""

import ast
import json
from pathlib import Path

import pytest

from dnd_tool.core.display import (
    FOG_COLORS,
    PROFILE_NAMES,
    DisplayProfiles,
    DisplaySettings,
)
from dnd_tool.storage.display_profiles import (
    FORMAT_VERSION,
    load_profiles,
    profile_file,
    save_profiles,
)

SRC = Path(__file__).resolve().parents[1] / "src" / "dnd_tool"


def test_defaults_match_player_window_before_b3():
    s = DisplaySettings()
    assert (s.brightness, s.contrast, s.fog_color, s.grid_color) == (0, 100, "schwarz", "schwarz")
    assert (s.grid_width, s.token_scale, s.default_cells) == (2.0, 100, None)
    assert s.fog_rgb == "#000000" and s.grid_rgb == "#000000"
    p = DisplayProfiles()
    assert p.active == "Monitor"
    assert all(p.get(name) == DisplaySettings() for name in PROFILE_NAMES)


def test_clamped_limits_and_unknown_colors():
    s = DisplaySettings(
        brightness=99,
        contrast=10,
        fog_color="#80000040",  # freier Text mit Alpha: nie übernommen (P4)
        grid_color="lila",
        grid_width=0,
        token_scale=500,
        default_cells=1,
    ).clamped()
    assert (s.brightness, s.contrast, s.fog_color, s.grid_color) == (50, 50, "schwarz", "schwarz")
    assert (s.grid_width, s.token_scale, s.default_cells) == (1.0, 200, 5)


def test_fog_colors_are_opaque_rgb():
    for value in FOG_COLORS.values():
        assert len(value) == 7 and value.startswith("#")


def test_from_dict_tolerant():
    s, problems = DisplaySettings.from_dict({"brightness": 20, "contrast": "viel"})
    assert s.brightness == 20 and s.contrast == 100
    assert any("contrast" in p for p in problems)
    s, problems = DisplaySettings.from_dict("kaputt")
    assert s == DisplaySettings() and problems


def test_core_display_imports_nothing_from_dnd_tool():
    tree = ast.parse((SRC / "core" / "display.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            assert not (node.module or "").startswith("dnd_tool"), node.module
        if isinstance(node, ast.Import):
            assert not any(a.name.startswith("dnd_tool") for a in node.names)


# --- Speicherung ---


def test_save_and_load_roundtrip(tmp_path):
    file = profile_file(tmp_path)
    beamer = DisplaySettings(brightness=20, contrast=130, fog_color="dunkelblau", default_cells=20)
    profiles = DisplayProfiles().with_profile("Beamer", beamer).with_active("Beamer")
    save_profiles(file, profiles)
    data = json.loads(file.read_text(encoding="utf-8"))
    assert data["format"] == FORMAT_VERSION and data["active"] == "Beamer"
    loaded, hint = load_profiles(file)  # entspricht einem Neustart
    assert hint is None
    assert loaded == profiles


def test_missing_file_gives_defaults_and_hint(tmp_path):
    profiles, hint = load_profiles(profile_file(tmp_path))
    assert profiles == DisplayProfiles() and hint
    assert not profile_file(tmp_path).exists()  # nichts geschrieben


@pytest.mark.parametrize(
    "content",
    ["{kaputt", json.dumps({"format": 99, "active": "Beamer"}), json.dumps([1, 2])],
)
def test_broken_or_unknown_file_stays_untouched(tmp_path, content):
    file = profile_file(tmp_path)
    file.parent.mkdir(parents=True)
    file.write_text(content, encoding="utf-8")
    profiles, hint = load_profiles(file)
    assert profiles == DisplayProfiles() and hint
    assert file.read_text(encoding="utf-8") == content


def test_partly_invalid_values_clamped_unknown_active(tmp_path):
    file = profile_file(tmp_path)
    file.parent.mkdir(parents=True)
    data = {
        "format": FORMAT_VERSION,
        "active": "Wohnzimmer",
        "profiles": {"Monitor": {**DisplaySettings().to_dict(), "contrast": 999}},
    }
    file.write_text(json.dumps(data), encoding="utf-8")
    profiles, hint = load_profiles(file)
    assert profiles.active == "Monitor"
    assert profiles.get("Monitor").contrast == 200
    assert profiles.get("Beamer") == DisplaySettings()  # fehlendes Profil: Standard
    assert hint
