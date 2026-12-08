"""Tests zu Plan 53b: Testlücken T1 und T3 der Prüfung nach dem Bau zu 45."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from tests.test_unit45a import GLIDE_MS, press_move_release  # noqa: E402
from tests.test_unit45a import app as app  # noqa: E402, F401  (Fixture)
from tests.test_unit45a import qapp as qapp  # noqa: E402, F401  (Fixture)

from dnd_tool.core.light_library import LIGHT_KINDS  # noqa: E402
from dnd_tool.core.scene import EVENT_DROP  # noqa: E402
from dnd_tool.ui_dm.light_library_dialog import LightLibraryDialog  # noqa: E402

# --- T1: Gleiten mit Mehrfachauswahl, danach ein anderes Token greifen ---


def test_t1_multi_glide_then_grab_other(app, monkeypatch):
    """A und B gleiten per Pfeiltaste, C wird gegriffen: A und B enden exakt im Zielfeld,
    die Bewegungsklammer ist zu, das Gedächtnis schreibt für das Gleiten genau einmal."""
    scene = app.scene
    a = scene.create_token(75, 75, "#ff0000")
    b = scene.create_token(125, 75, "#00ff00")
    c = scene.create_token(275, 225, "#0000ff")
    for token in (a, b):  # Spielerfiguren: ihr Ablegen schreibt das Gedächtnis (E-065)
        scene.set_gives_vision(token.id, True)
    events = []
    real = scene._remember
    monkeypatch.setattr(scene, "_remember", lambda e: (events.append(e), real(e))[1])
    for token in (a, b):
        app.dm_renderer.items[token.id].setSelected(True)
    app.dm_window.step_selected(0, 1)  # ein Feld nach unten, gleitet
    assert app.dm_renderer.gliding
    QTest.qWait(GLIDE_MS // 3)
    press_move_release(app.dm_window.view, (275, 225), (275, 175))
    assert (scene.tokens[a.id].x, scene.tokens[a.id].y) == (75.0, 125.0)
    assert (scene.tokens[b.id].x, scene.tokens[b.id].y) == (125.0, 125.0)
    assert events.count(EVENT_DROP) == 1  # das Gleiten, C ist keine Spielerfigur
    assert scene.moving is None
    QTest.qWait(GLIDE_MS + 200)
    QApplication.processEvents()
    assert (scene.tokens[a.id].x, scene.tokens[a.id].y) == (75.0, 125.0)
    assert (scene.tokens[b.id].x, scene.tokens[b.id].y) == (125.0, 125.0)
    assert (scene.tokens[c.id].x, scene.tokens[c.id].y) == (275.0, 175.0)
    assert scene.moving is None


# --- T3: "Maße" und "Masse" in der Lichtbibliothek (E-164) ---


KIND = next(iter(LIGHT_KINDS))


def test_t3_light_templates_masse_and_masse_distinct(app):
    assert app.put_light_template(None, ("Maße", KIND, 10, 20)) is None
    assert app.put_light_template(None, ("Masse", KIND, 15, 30)) is None
    names = [t.name for t in app.light_library_file.content.templates()]
    assert "Maße" in names and "Masse" in names
    # Gleicher Name in anderer Schreibweise bleibt vergeben
    assert "gibt es schon" in app.put_light_template(None, ("MASSE", KIND, 1, 2))
    # Umbenennen in die eigene Schreibweise geht, in den anderen Namen nicht
    assert app.put_light_template("Maße", ("MAßE", KIND, 10, 20)) is None
    assert "gibt es schon" in app.put_light_template("MAßE", ("masse", KIND, 10, 20))


@pytest.mark.parametrize("select", ["Masse", "masse", "Maße"])
def test_t3_dialog_selects_right_template(app, select):
    app.put_light_template(None, ("Maße", KIND, 10, 20))
    app.put_light_template(None, ("Masse", KIND, 15, 30))
    dialog = LightLibraryDialog(
        app.dm_window,
        lambda: app.light_library_file.content.templates(),
        app.put_light_template,
        app.remove_light_template,
    )
    dialog.refresh(select=select)
    assert dialog.selected().lower() == select.lower()
    dialog.deleteLater()
