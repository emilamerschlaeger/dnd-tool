"""Gemeinsame Test-Einstellungen."""

import pytest


@pytest.fixture(autouse=True)
def isolated_base_dir(tmp_path_factory, monkeypatch):
    """Kein Test darf den echten Repo-Ordner berühren (szenen/, Autosave).

    Ohne ausdrückliches ``base_dir`` landet die App in einem leeren Testordner.
    Anlass: Tests mit Standard-Basisordner hätten eine echte automatische
    Sicherung in ``szenen/_ungespeichert/`` löschen können.
    """
    import dnd_tool.app as app_module

    base = tmp_path_factory.mktemp("repo")
    monkeypatch.setattr(app_module, "default_base_dir", lambda: base)
    return base


@pytest.fixture(autouse=True)
def isolated_backup_target(tmp_path_factory, monkeypatch):
    """Kein Test darf in das echte OneDrive sichern (S1, E-060). Die Abfrage beim
    Schließen ist standardmäßig "Nein", sonst hängt der Testlauf an einem Dialog."""
    from dnd_tool.ui_dm.window import DmWindow

    onedrive = tmp_path_factory.mktemp("onedrive")
    monkeypatch.setenv("OneDrive", str(onedrive))
    monkeypatch.setattr(DmWindow, "ask_backup", lambda self: False)
    return onedrive / "dnd-tool-backup"


@pytest.fixture(autouse=True)
def auto_vision_off_answer(monkeypatch):
    """Frage beim Ausschalten der automatischen Sicht (25a) ohne Dialog. Standard "nur
    ausschalten". ``answers["off"]``: True (nur aus), False (Abbrechen) oder "vergessen"
    (27b, E-066)."""
    from dnd_tool.ui_dm.window import OFF_FORGET, OFF_ONLY, DmWindow

    # "real": die echte Abfrage, für Tests der Knöpfe selbst
    answers = {"off": True, "asked": 0, "real": DmWindow.ask_auto_vision_off}

    def ask(self):
        answers["asked"] += 1
        off = answers["off"]
        if off == OFF_FORGET:
            return OFF_FORGET
        return OFF_ONLY if off else None

    monkeypatch.setattr(DmWindow, "ask_auto_vision_off", ask)
    return answers


@pytest.fixture(autouse=True)
def format3_answer(monkeypatch):
    """Frage vor der ersten Wand (E-065) ohne Dialog. Standard "Ja", Tests setzen
    ``answers["format3"]`` auf False und lesen ``answers["asked"]``."""
    from dnd_tool.ui_dm.window import DmWindow

    answers = {"format3": True, "asked": 0}

    def ask(self):
        answers["asked"] += 1
        return answers["format3"]

    monkeypatch.setattr(DmWindow, "ask_format3", ask)
    return answers


@pytest.fixture(autouse=True)
def ambient_light_answer(monkeypatch):
    """Abfragen bei neuer Szene (Grundhelligkeit und Fuß pro Feld, F5, E-110, E-113) und
    beim Laden einer Szene ohne Fuß pro Feld (H1 zu Plan 31b, E-114) ohne Dialog. Standard
    hell und 5 Fuß, beim Laden die geladene Grundhelligkeit. Tests setzen
    ``answers["level"]``, ``answers["feet"]``, ``answers["load_level"]`` und
    ``answers["load_cancel"]`` und lesen ``answers["asked"]`` (neue Szene),
    ``answers["feet_asked"]`` (Laden) und ``answers["load_light"]`` (Vorbelegung)."""
    from dnd_tool.ui_dm.window import DmWindow

    answers = {
        "level": "hell",
        "feet": 5,
        "asked": 0,
        "feet_asked": 0,
        "load_level": None,
        "load_cancel": False,
        "load_light": None,
    }

    def ask(self):
        answers["asked"] += 1
        return answers["level"], answers["feet"]

    def ask_load(self, light):
        answers["feet_asked"] += 1
        answers["load_light"] = light
        if answers["load_cancel"]:
            return None
        return answers["load_level"] or light, answers["feet"]

    monkeypatch.setattr(DmWindow, "ask_scene_settings", ask)
    monkeypatch.setattr(DmWindow, "ask_load_settings", ask_load)
    return answers


# Prüfschalter Winkelfilter (27e, E-096): in diesen Testdateien vergleicht jeder Aufruf
# von visibility_polygon das Ergebnis mit der Prüfung gegen alle Strecken. Zeit- und
# Abnahmetests sind ausgenommen, der doppelte Aufruf würde die Messung verfälschen.
VISION_CHECK_MODULES = {"test_vision", "test_player_sight"}
VISION_CHECK_SKIP = ("performance", "acceptance")


@pytest.fixture(autouse=True)
def vision_filter_check(request, monkeypatch):
    """Zählt die verglichenen Aufrufe in ``calls["checked"]``."""
    calls = {"checked": 0}
    module = request.module.__name__.rsplit(".", 1)[-1]
    if module not in VISION_CHECK_MODULES or any(
        word in request.node.name for word in VISION_CHECK_SKIP
    ):
        return calls
    import numpy as np

    import dnd_tool.vision.party as party
    from dnd_tool.vision.polygon import visibility_polygon

    def checked(origin, prepared, blocking):
        result = visibility_polygon(origin, prepared, blocking)
        expected = visibility_polygon(origin, prepared, blocking, group_size=None)
        assert np.array_equal(result, expected), f"Winkelfilter weicht ab bei {origin}"
        calls["checked"] += 1
        return result

    monkeypatch.setattr(party, "visibility_polygon", checked)
    return calls
