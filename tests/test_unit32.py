"""Tests für Einheit 32 (M1a, E-014): Dialoge werden nach dem Schließen abgeräumt, die
Zwischenspeicher der Sicht bleiben begrenzt."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QTimer  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.ui_dm.window import DmWindow, ask_open_dm_version  # noqa: E402
from dnd_tool.vision.party import Figure, Light, VisionCache  # noqa: E402

# Echte Abfrage, bevor die automatische Antwort aus conftest sie ersetzt
REAL_ASK_AUTO_VISION_OFF = DmWindow.ask_auto_vision_off


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def window(qapp, tmp_path):
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "karte.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    a.scene.set_grid(Grid(0, 0, 50))
    yield a.dm_window
    a.player_window.close()
    a.dm_window.hide()


def close_modal_soon():
    """Schließt das nächste modale Fenster wie Esc (der echte exec läuft)."""

    def close():
        widget = QApplication.activeModalWidget()
        if widget is not None:
            widget.reject()
        else:  # noch nicht offen: gleich noch einmal
            QTimer.singleShot(10, close)

    QTimer.singleShot(0, close)


OPENERS = {
    "Kürzelübersicht": lambda w: w.show_shortcuts(),
    "Anzeige": lambda w: w.edit_display(),
    "Bibliothek": lambda w: w.manage_library(lambda: [], lambda a, b: None, lambda a: None),
    # 34b: Lichtbibliothek (E-115, M5 der zweiten Prüfung des Plans 34)
    "Neues Licht": lambda w: w.ask_new_light(),  # 34c
    "Großer Lichtbereich": lambda w: w.ask_large_area(),  # 36b
    "Lichtbibliothek": lambda w: w.manage_light_library(
        lambda: [], lambda a, b: None, lambda a: None
    ),
    "Notizen": lambda w: w.ask_notes("Text"),
    "DM-Fassung": lambda w: ask_open_dm_version(w, "karte_dm.png"),
    "Sicht aus": lambda w: REAL_ASK_AUTO_VISION_OFF(w),
    "Ungespeichert": lambda w: w.ask_unsaved(),
}


@pytest.mark.parametrize("name", list(OPENERS))
def test_dialog_is_removed_after_close(window, name):
    """Einheit 32: Kein Dialog oder Meldungsfenster bleibt nach dem Schließen am DM-Fenster
    hängen. Die Bibliothek blieb bis zum Programmende im Speicher (behoben, die Gegenprobe
    findet das). Die anderen gibt PySide selbst frei, sobald kein Verweis mehr besteht: Für
    sie prüft der Test nur das Verhalten (Entscheidung Emil 2026-11-27)."""
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    before = len(window.findChildren(QDialog))
    for _ in range(3):
        close_modal_soon()
        OPENERS[name](window)
    # Die Ereignisschleife der App führt das verzögerte Löschen aus, im Test von Hand
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    assert len(window.findChildren(QDialog)) == before


RECORDED = [
    892,
    856,
    853,
    901,
    876,
    852,
    861,
    865,
    867,
    907,
    847,
    873,
    859,
    858,
    865,
    874,
    892,
    936,
    919,
]  # Langfassung mit Sicht nach 33a, Messpunkte in MB


def test_robust_growth_tolerates_spikes_and_finds_even_leak():
    """E-122: Die robuste Steigung bleibt beim aufgezeichneten Lauf (hohe Punkte am Ende)
    unter 50 MB und meldet ein gleichmäßiges Leck von 50 MB (die Mediane der Hälften aus
    E-119 zeigten es nur als +19 MB)."""
    from tests.test_m1a_performance import LIMIT_MEMORY_GROWTH_MB, robust_growth

    assert robust_growth(RECORDED) < LIMIT_MEMORY_GROWTH_MB
    leak = [value + 50 * i / (len(RECORDED) - 1) for i, value in enumerate(RECORDED)]
    assert robust_growth(leak) > LIMIT_MEMORY_GROWTH_MB
    assert robust_growth([900.0] * 19) == 0.0


def test_vision_caches_stay_bounded():
    """Prüfbefund M2 nach dem Bau 31: Die Zwischenspeicher je Figur (Sichtmasken und
    Bereiche) halten nach vielen Rechnungen mit wechselnden Positionen, Lichtstufen und Fuß
    pro Feld höchstens so viele Einträge wie Figuren."""
    cache = VisionCache(600, 400)
    levels = ["hell", "dämmrig", "dunkel"]
    for step in range(50):
        figures = [
            Figure(f"f{i}", 100 + 7 * step + 50 * i, 100 + 3 * step, 40, True, 30, 60)
            for i in range(3)
        ]
        light = Light(
            ambient=levels[step % 3],
            cell=40.0,
            feet_per_cell=(5, 10)[step % 2],
            sources=(),
            areas=None,
            areas_version=0,
        )
        cache.compute([], figures, light)
        assert len(cache._figures) <= 3
        assert len(cache._areas) <= 3
    assert cache.computed >= 50 and cache.areas_computed >= 30  # wirklich neu gerechnet
