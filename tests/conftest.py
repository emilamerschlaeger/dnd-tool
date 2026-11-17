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
