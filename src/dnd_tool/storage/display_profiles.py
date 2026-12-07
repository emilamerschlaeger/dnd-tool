"""Anzeige-Profile speichern und laden (B3, E-053, E-055).

Datei ``einstellungen/anzeige.json`` unter dem Projektordner, versioniert. Getrennt
von den Szenen. Gelesen wird fehlertolerant: Eine kaputte Datei liefert
Standardwerte und einen Hinweis, wird aber nie automatisch überschrieben (M7).
Geschrieben wird nur, wenn der DM im Dialog OK drückt.
"""

from __future__ import annotations

import json
from pathlib import Path

from dnd_tool.core.display import PROFILE_NAMES, DisplayProfiles, DisplaySettings
from dnd_tool.storage.scene_file import ENCODING, atomic_write_text

PROFILE_FILE = Path("einstellungen") / "anzeige.json"
FORMAT_VERSION = 1


def profile_file(base_dir: Path) -> Path:
    return base_dir / PROFILE_FILE


def profiles_to_dict(profiles: DisplayProfiles) -> dict:
    return {
        "format": FORMAT_VERSION,
        "active": profiles.active,
        "profiles": {name: profiles.get(name).to_dict() for name in PROFILE_NAMES},
    }


def save_profiles(file: Path, profiles: DisplayProfiles) -> None:
    text = json.dumps(profiles_to_dict(profiles), ensure_ascii=False, indent=2) + "\n"
    atomic_write_text(file, text)


def load_profiles(file: Path) -> tuple[DisplayProfiles, str | None]:
    """Rückgabe: Profile und ein Hinweis für die Statuszeile (None, wenn alles stimmt)."""
    defaults = DisplayProfiles()
    if not file.is_file():
        return defaults, "Noch keine Anzeige-Profile gespeichert, Standardwerte aktiv."
    try:
        data = json.loads(file.read_text(encoding=ENCODING))
    except OSError, UnicodeDecodeError, ValueError, RecursionError:  # B-04
        return defaults, "Anzeige-Profile nicht lesbar, Standardwerte aktiv (Datei unverändert)."
    if not isinstance(data, dict) or data.get("format") != FORMAT_VERSION:
        return defaults, "Anzeige-Profile in unbekanntem Format, Standardwerte aktiv."
    stored = data.get("profiles")
    if not isinstance(stored, dict):
        stored = {}
    problems: list[str] = []
    profiles = defaults
    for name in PROFILE_NAMES:
        if name not in stored:
            problems.append(f"Profil {name} fehlt")
            continue
        settings, issues = DisplaySettings.from_dict(stored[name])
        problems.extend(f"{name}: {issue}" for issue in issues)
        profiles = profiles.with_profile(name, settings)
    active = data.get("active")
    if active not in PROFILE_NAMES:
        problems.append("aktives Profil unbekannt, Monitor aktiv")
    profiles = profiles.with_active(active if isinstance(active, str) else "")
    if problems:
        return profiles, "Anzeige-Profile teilweise ungültig, Standardwerte eingesetzt."
    return profiles, None
