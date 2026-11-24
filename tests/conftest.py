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
