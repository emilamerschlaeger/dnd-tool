"""Tests für Plan 40b (Analyse 2026-11, Paket 1a Teil 2, Nachtrag K7, E-153, E-155):
Lebenszyklus der automatischen Sicherung. Verwerfen löscht erst nach gelungenem Wechsel, der
Takt pausiert im Wechsel, dieselbe Szene bietet die verworfene Sicherung nicht an, die
ungespeicherte Sicherung bleibt nach gescheitertem Wiederherstellen geschützt, Esc und Kreuz
stellen wieder her. Alles mit echtem Dateisystem."""

import json
import os
import zipfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import Qt, QTimer  # noqa: E402
from PySide6.QtGui import QCloseEvent, QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

import dnd_tool.app as app_module  # noqa: E402
from dnd_tool.app import UNSAVED_BACKUP_PROTECTED, App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.storage.scene_file import autosave_file, scene_file  # noqa: E402
from dnd_tool.ui_dm.window import UnsavedChoice  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def make_map(folder: Path, name: str, color: str = "gray") -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    path = folder / name
    assert image.save(str(path))
    return path


def quiet(a: App, errors: list[str]) -> None:
    """Dialoge, die in diesen Abläufen nicht geprüft werden, ohne Fenster beantworten."""
    w = a.dm_window
    w.ask_scene_settings = lambda: ("hell", 5)
    w.ask_load_settings = lambda level: ("hell", 5)
    w.show_warning = lambda title, text: None
    w.show_error = lambda title, text: errors.append(text)
    w.confirm_overwrite = lambda name: True
    w.ask_unsaved = lambda: pytest.fail("ask_unsaved unerwartet")
    w.ask_restore = lambda when, name: pytest.fail("ask_restore unerwartet")


@pytest.fixture
def env(qapp, tmp_path):
    base = tmp_path / "repo"
    karte = make_map(base / "assets", "karte.png")
    andere = make_map(base / "assets", "andere.png", color="green")
    a = App(karte, base_dir=base)
    errors: list[str] = []
    quiet(a, errors)
    a.ask_ambient_light_for_new_scene()
    a.scene.set_grid(Grid(0, 0, 50))
    yield a, karte, andere, base, errors
    a.autosave_timer.stop()
    a.player_window.close()
    a.dm_window.hide()


def change(a: App) -> None:
    a.scene.create_token(175, 125, "#2030d0")
    assert a.scene.has_unsaved_changes


def save_as(a: App, name: str) -> None:
    a.dm_window.ask_scene_name = lambda suggestion: name
    assert a.save_as()


def named_with_backup(a: App, name: str = "A") -> Path:
    """Szene unter ``name`` gespeichert, danach geändert und automatisch gesichert."""
    save_as(a, name)
    change(a)
    a.autosave_tick()
    backup = autosave_file(a.scenes_dir, name)
    assert backup.is_file()
    return backup


def discard(a: App) -> None:
    a.dm_window.ask_unsaved = lambda: UnsavedChoice.DISCARD


def answer_box(action) -> None:
    """Beantwortet die nächste modale Abfrage mit einem echten Ereignis."""

    def run():
        box = QApplication.activeModalWidget()
        assert isinstance(box, QMessageBox)
        action(box)

    QTimer.singleShot(0, run)


# --- B-21 (E-153): Esc und Kreuz heißen wiederherstellen ---


def real_restore_dialog(a: App) -> None:
    from dnd_tool.ui_dm.window import DmWindow

    a.dm_window.ask_restore = lambda when, name: DmWindow.ask_restore(a.dm_window, when, name)


@pytest.mark.parametrize(
    ("action", "expected"),
    [
        (lambda box: QTest.keyClick(box, Qt.Key.Key_Escape), True),
        (lambda box: box.close(), True),
        (lambda box: QTest.keyClick(box, Qt.Key.Key_Return), True),
        (lambda box: box.button(QMessageBox.StandardButton.No).click(), False),
    ],
    ids=["esc", "kreuz", "enter", "nein"],
)
@pytest.mark.parametrize("name", [None, "A"])
def test_b21_restore_question_answers(env, action, expected, name):
    a = env[0]
    real_restore_dialog(a)
    answer_box(action)
    assert a.dm_window.ask_restore("01.12. 10:00", name) is expected


def test_b21_start_with_real_esc_restores_unsaved_scene(env, qapp):
    a, karte, _, base, _ = env
    change(a)
    a.autosave_tick()
    assert autosave_file(a.scenes_dir, None).is_file()
    b = App(karte, base_dir=base)
    errors: list[str] = []
    quiet(b, errors)
    real_restore_dialog(b)
    answer_box(lambda box: QTest.keyClick(box, Qt.Key.Key_Escape))
    try:
        assert b.offer_unsaved_restore()
        assert len(b.scene.tokens) == len(a.scene.tokens) and errors == []
    finally:
        b.player_window.close()
        b.dm_window.hide()


def test_b21_named_scene_with_real_close_restores(env):
    a, _, _, _, _ = env
    backup = named_with_backup(a, "A")
    stored = len(a.scene.tokens)
    save_as(a, "B")  # andere Szene offen, A hat eine neuere Sicherung
    os.utime(backup, (backup.stat().st_mtime + 60,) * 2)
    real_restore_dialog(a)
    answer_box(lambda box: box.close())
    a.dm_window.choose_scene = lambda names: "A"
    a.load_interactive()
    assert a.scene_name == "A" and len(a.scene.tokens) == stored
    assert backup.is_file()  # Quelle des Wiederherstellens bleibt bis Speichern


# --- B-08, B-24: Verwerfen über "Karte öffnen" ---


def test_open_map_discard_success_removes_backup(env):
    a, _, andere, _, _ = env
    backup = named_with_backup(a)
    change(a)
    discard(a)
    old = a.scene
    a.open_map_requested(andere)
    assert a.scene is not old and not backup.exists()


def test_open_map_discard_cancel_in_offer_keeps_backup_and_saving_resumes(env):
    a, karte, _, _, _ = env
    backup = named_with_backup(a)
    change(a)
    before = backup.read_bytes()
    discard(a)
    old = a.scene
    a.dm_window.ask_scene_for_map = lambda names: None
    a.open_map_requested(karte)
    assert a.scene is old and backup.read_bytes() == before
    a.autosave_tick()  # die alte Szene wird weiter gesichert
    assert backup.read_bytes() != before


def test_open_map_discard_failed_load_keeps_backup(env):
    a, karte, _, _, errors = env
    backup = named_with_backup(a)
    change(a)
    discard(a)
    old = a.scene

    def offer_then_break(names):
        # Erst nach dem Angebot unlesbar, sonst böte die Karte die Szene gar nicht an
        scene_file(a.scenes_dir, "A").write_text("{kaputt", encoding="utf-8")
        return "A"

    a.dm_window.ask_scene_for_map = offer_then_break
    before = backup.read_bytes()
    a.open_map_requested(karte)
    assert a.scene is old and errors and backup.read_bytes() == before


def test_open_map_discard_failed_open_keeps_backup(env, tmp_path):
    a, _, _, _, errors = env
    backup = named_with_backup(a)
    change(a)
    broken = tmp_path / "keine_karte.png"
    broken.write_bytes(b"kein bild")
    discard(a)
    old = a.scene
    a.open_map_requested(broken)
    assert a.scene is old and errors and backup.is_file()


# --- B-08: Verwerfen über "Laden" ---


def test_load_discard_failed_keeps_backup(env):
    a, _, _, _, errors = env
    save_as(a, "Kaputt")
    scene_file(a.scenes_dir, "Kaputt").write_text("{kaputt", encoding="utf-8")
    backup = named_with_backup(a, "A")
    change(a)
    discard(a)
    old = a.scene
    a.dm_window.choose_scene = lambda names: "Kaputt"
    a.load_interactive()
    assert a.scene is old and errors and backup.is_file()


def test_load_discard_success_removes_backup(env):
    a, _, _, _, _ = env
    save_as(a, "B")
    backup = named_with_backup(a, "A")
    change(a)
    discard(a)
    a.dm_window.choose_scene = lambda names: "B"
    a.load_interactive()
    assert a.scene_name == "B" and not backup.exists()


# --- H1: dieselbe Szene nach Verwerfen, Quelle des Ladens ---


def test_h1_reload_same_scene_after_discard_offers_nothing(env):
    a, _, _, _, _ = env
    save_as(a, "A")
    stored = len(a.scene.tokens)
    change(a)
    a.autosave_tick()
    backup = autosave_file(a.scenes_dir, "A")
    assert backup.is_file()
    change(a)
    discard(a)
    a.dm_window.choose_scene = lambda names: "A"
    a.load_interactive()  # ask_restore wäre ein Fehler (quiet)
    assert a.scene_name == "A" and len(a.scene.tokens) == stored
    assert not backup.exists()


def test_h1_restoring_other_scene_keeps_its_backup(env):
    a, _, _, _, _ = env
    save_as(a, "B")
    change(a)
    a.autosave_tick()
    backup_b = autosave_file(a.scenes_dir, "B")
    backup_a = named_with_backup(a, "A")  # speichert unter A, B bleibt mit Sicherung
    os.utime(backup_b, (scene_file(a.scenes_dir, "B").stat().st_mtime + 60,) * 2)
    change(a)
    discard(a)
    a.dm_window.ask_restore = lambda when, name: True
    a.dm_window.choose_scene = lambda names: "B"
    a.load_interactive()
    assert a.scene_name == "B" and a.scene.has_unsaved_changes
    assert not backup_a.exists() and backup_b.is_file()


# --- Takt während modaler Dialoge nach Verwerfen (B-24) ---


def fast_timer(a: App) -> None:
    a.autosave_timer.setInterval(20)
    a.autosave_timer.start()


def waiting(answer, checks: list, check):
    def dialog(*_args):
        QTest.qWait(120)  # Ereignisse wie in einem modalen Dialog
        checks.append(check())
        return answer

    return dialog


def test_tick_does_not_write_in_offer_dialog(env):
    a, karte, _, _, _ = env
    backup = named_with_backup(a)
    change(a)
    before = backup.read_bytes()
    discard(a)
    fast_timer(a)
    checks: list = []
    a.dm_window.ask_scene_for_map = waiting(None, checks, lambda: backup.read_bytes() == before)
    a.open_map_requested(karte)
    assert checks == [True]
    assert a.autosave_timer.isActive()


def test_tick_does_not_write_in_restore_dialog(env):
    a, _, _, _, _ = env
    save_as(a, "B")
    change(a)
    a.autosave_tick()
    backup_b = autosave_file(a.scenes_dir, "B")
    os.utime(backup_b, (scene_file(a.scenes_dir, "B").stat().st_mtime + 60,) * 2)
    backup_a = named_with_backup(a, "A")
    change(a)
    before = backup_a.read_bytes()
    discard(a)
    fast_timer(a)
    checks: list = []
    a.dm_window.ask_restore = waiting(False, checks, lambda: backup_a.read_bytes() == before)
    a.dm_window.choose_scene = lambda names: "B"
    a.load_interactive()
    assert checks == [True] and a.scene_name == "B"


def test_tick_does_not_write_in_map_location_dialog(env):
    a, _, andere, base, errors = env
    a.dm_window.ask_scene_name = lambda s: "Woanders"
    a.open_map_interactive(andere)
    assert a.save_as()
    andere.rename(base / "assets" / "weg.png")  # Karte von "Woanders" fehlt
    a2_backup = named_with_backup(a, "A")
    change(a)
    before = a2_backup.read_bytes()
    discard(a)
    fast_timer(a)
    checks: list = []
    a.dm_window.ask_map_location = waiting(None, checks, lambda: a2_backup.read_bytes() == before)
    a.dm_window.choose_scene = lambda names: "Woanders"
    a.load_interactive()
    assert checks == [True] and errors and a2_backup.is_file()


def test_tick_does_not_write_in_load_settings_dialog(env):
    a, _, _, _, _ = env
    save_as(a, "B")
    file_b = scene_file(a.scenes_dir, "B")
    data = json.loads(file_b.read_text(encoding="utf-8"))
    data.pop("feet_per_cell", None)
    file_b.write_text(json.dumps(data), encoding="utf-8")
    backup = named_with_backup(a, "A")
    change(a)
    before = backup.read_bytes()
    discard(a)
    fast_timer(a)
    checks: list = []
    a.dm_window.ask_load_settings = waiting(
        ("hell", 5), checks, lambda: backup.read_bytes() == before
    )
    a.dm_window.choose_scene = lambda names: "B"
    a.load_interactive()
    assert checks == [True] and a.scene_name == "B" and not backup.exists()


# --- Takt nach jedem Weg, Ausnahmen, Wechsel ohne Änderungen ---


@pytest.mark.parametrize("running", [True, False])
def test_timer_state_restored_after_each_path(env, running, tmp_path):
    a, karte, andere, _, _ = env
    named_with_backup(a)
    paths = [
        lambda: a.open_map_requested(andere),  # gelingt
        lambda: a.open_map_requested(karte),  # Angebot abgebrochen
        lambda: a.load_interactive(),  # Laden gelingt
    ]
    a.dm_window.ask_scene_for_map = lambda names: None
    a.dm_window.choose_scene = lambda names: "A"
    for path in paths:
        if running:
            a.autosave_timer.start()
        else:
            a.autosave_timer.stop()
        change(a)
        discard(a)
        path()
        assert a.autosave_timer.isActive() is running


def test_runtime_error_mid_switch_keeps_backup_and_restarts_timer(env, monkeypatch):
    a, _, andere, _, _ = env
    backup = named_with_backup(a)
    change(a)
    discard(a)
    a.autosave_timer.start()

    def boom(_path):
        raise RuntimeError("mitten im Wechsel")

    monkeypatch.setattr(a, "open_map_interactive", boom)
    with pytest.raises(RuntimeError):
        a.open_map_requested(andere)
    assert backup.is_file() and a.autosave_timer.isActive() and not a._switching


def test_switch_without_changes_asks_nothing(env):
    a, _, andere, _, _ = env
    save_as(a, "A")
    a.autosave_timer.start()
    a.open_map_requested(andere)  # ask_unsaved wäre ein Fehler (quiet)
    assert a.scene_name is None and a.autosave_timer.isActive()


def test_second_switch_inside_first_is_ignored(env):
    a, _, andere, _, _ = env
    backup = named_with_backup(a)
    change(a)
    discard(a)
    inner = []

    def offer(names):
        inner.append(1)
        a.open_map_requested(andere)  # zweiter Wechsel mitten im ersten
        return None

    a.dm_window.ask_scene_for_map = offer
    a.open_map_requested(a.map_path)
    assert inner == [1] and backup.is_file() and a.scene_name == "A"


# --- Schließen (M1 der Prüfung des Plans 40b) ---


def test_close_discard_deletes_before_backup_and_zip_lacks_it(
    env, monkeypatch, isolated_backup_target
):
    a, _, _, base, _ = env
    backup = named_with_backup(a)
    change(a)
    discard(a)
    a.autosave_timer.setInterval(20)
    a.autosave_timer.start()
    quits, seen = [], []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))

    def ask_backup(_self):
        QTest.qWait(120)  # Takt hätte Gelegenheit
        seen.append(backup.exists())
        return True

    monkeypatch.setattr(type(a.dm_window), "ask_backup", ask_backup)
    a.dm_window.closeEvent(QCloseEvent())
    assert quits == [1] and seen == [False] and not backup.exists()
    assert not a.autosave_timer.isActive()
    made = sorted(isolated_backup_target.glob("dnd-tool_*.zip"))
    with zipfile.ZipFile(made[-1]) as zf:
        assert "szenen/A/autosave.json" not in zf.namelist()
        assert "szenen/A/scene.json" in zf.namelist()


def test_close_discard_with_failing_backup_still_quits(env, monkeypatch):
    a, _, _, _, errors = env
    backup = named_with_backup(a)
    change(a)
    discard(a)
    quits = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))
    monkeypatch.setattr(type(a.dm_window), "ask_backup", lambda self: True)

    def fail(*_args, **_kwargs):
        raise ValueError("kaputt")

    monkeypatch.setattr(app_module, "create_backup", fail)
    a.dm_window.closeEvent(QCloseEvent())
    assert quits == [1] and not backup.exists() and errors


def test_close_cancel_keeps_backup_and_timer(env, monkeypatch):
    a, _, _, _, _ = env
    backup = named_with_backup(a)
    change(a)
    a.autosave_timer.start()
    quits = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))
    a.dm_window.ask_unsaved = lambda: UnsavedChoice.CANCEL
    event = QCloseEvent()
    a.dm_window.closeEvent(event)
    assert quits == [] and not event.isAccepted()
    assert backup.is_file() and a.autosave_timer.isActive()


# --- H2: Schutz der ungespeicherten Sicherung nach gescheitertem Wiederherstellen ---


@pytest.fixture
def protected(env):
    """Start mit einer ungespeicherten Sicherung, deren Karte fehlt: Wiederherstellen
    scheitert (Kartendialog abgebrochen)."""
    a, karte, andere, base, _ = env
    change(a)
    a.autosave_tick()
    unsaved = autosave_file(a.scenes_dir, None)
    assert unsaved.is_file()
    data = json.loads(unsaved.read_text(encoding="utf-8"))
    data["map"]["path"] = "assets/fehlt.png"
    unsaved.write_text(json.dumps(data), encoding="utf-8")
    content = unsaved.read_bytes()
    b = App(karte, base_dir=base)
    errors: list[str] = []
    quiet(b, errors)
    b.dm_window.ask_restore = lambda when, name: True
    b.dm_window.ask_map_location = lambda name: None
    assert not b.offer_unsaved_restore()
    b.ask_ambient_light_for_new_scene()
    b.scene.set_grid(Grid(0, 0, 50))
    yield b, karte, andere, base, unsaved, content, errors
    b.autosave_timer.stop()
    b.player_window.close()
    b.dm_window.hide()


def test_h2_failed_restore_is_protected_and_shown(protected):
    b, _, _, _, unsaved, content, errors = protected
    assert b._unsaved_backup_protected
    assert b.dm_window.backup_warning == UNSAVED_BACKUP_PROTECTED
    assert errors and "bleibt erhalten" in errors[0]
    change(b)
    b.autosave_tick()
    b.dm_window.statusBar().showMessage("andere Meldung")
    assert unsaved.read_bytes() == content
    assert b.dm_window.backup_warning == UNSAVED_BACKUP_PROTECTED


def test_h2_save_as_does_not_delete_protected(protected):
    b, _, _, _, unsaved, content, _ = protected
    change(b)
    save_as(b, "Neu")
    assert unsaved.read_bytes() == content
    change(b)
    b.autosave_tick()  # benannte Szenen werden weiter gesichert
    assert autosave_file(b.scenes_dir, "Neu").is_file()


def test_h2_discard_with_new_map_does_not_delete_protected(protected):
    b, _, andere, _, unsaved, content, _ = protected
    change(b)
    discard(b)
    b.open_map_requested(andere)
    assert unsaved.read_bytes() == content
    change(b)
    b.autosave_tick()
    assert unsaved.read_bytes() == content


def test_h2_named_scene_then_new_map_still_protected(protected):
    b, _, andere, _, unsaved, content, _ = protected
    save_as(b, "Benannt")
    b.open_map_requested(andere)
    assert b.scene_name is None
    change(b)
    b.autosave_tick()
    assert unsaved.read_bytes() == content


def test_h2_next_start_offers_again_and_no_deletes(protected):
    b, karte, _, base, unsaved, content, _ = protected
    asked = []
    c = App(karte, base_dir=base)
    errors: list[str] = []
    quiet(c, errors)
    c.dm_window.ask_restore = lambda when, name: asked.append(name) or False
    try:
        assert not c.offer_unsaved_restore()
        assert asked == [None] and not unsaved.exists()
        assert not c._unsaved_backup_protected
    finally:
        c.player_window.close()
        c.dm_window.hide()


# --- Nacharbeit 40c nach der Prüfung nach dem Bau ---


def test_40c_h1_restored_scene_then_discard_new_map_removes_backup(env):
    """H1: Quelle des Ladens war nach einem Wiederherstellen noch gesetzt und schützte die
    verworfene Sicherung. Benannte Szene."""
    a, _, andere, _, _ = env
    backup = named_with_backup(a, "A")
    save_as(a, "B")
    os.utime(backup, (backup.stat().st_mtime + 60,) * 2)
    a.dm_window.ask_restore = lambda when, name: True
    a.dm_window.choose_scene = lambda names: "A"
    a.load_interactive()  # A wiederhergestellt, Quelle ist die Sicherung
    assert a.scene_name == "A" and backup.is_file()
    change(a)
    discard(a)
    a.open_map_requested(andere)
    assert a.scene_name is None and not backup.exists()


def test_40c_h1_restored_unsaved_then_discard_new_map_removes_backup(env, qapp):
    a, karte, andere, base, _ = env
    change(a)
    a.autosave_tick()
    unsaved = autosave_file(a.scenes_dir, None)
    b = App(karte, base_dir=base)
    errors: list[str] = []
    quiet(b, errors)
    b.dm_window.ask_restore = lambda when, name: True
    try:
        assert b.offer_unsaved_restore() and not b._unsaved_backup_protected
        change(b)
        discard(b)
        b.open_map_requested(andere)
        assert not unsaved.exists()
    finally:
        b.player_window.close()
        b.dm_window.hide()


def test_40c_m1_unexpected_error_keeps_protection(env, qapp, monkeypatch):
    a, karte, _, base, _ = env
    change(a)
    a.autosave_tick()
    unsaved = autosave_file(a.scenes_dir, None)
    content = unsaved.read_bytes()
    b = App(karte, base_dir=base)
    errors: list[str] = []
    quiet(b, errors)
    b.dm_window.ask_restore = lambda when, name: True

    def broken(*_args, **_kwargs):
        raise IndexError("unerwartet")

    monkeypatch.setattr(b, "_load_file", broken)
    try:
        with pytest.raises(IndexError):
            b.offer_unsaved_restore()
        assert b._unsaved_backup_protected
        assert b.dm_window.backup_warning == UNSAVED_BACKUP_PROTECTED
        change(b)
        b.autosave_tick()
        assert unsaved.read_bytes() == content
    finally:
        b.player_window.close()
        b.dm_window.hide()


def test_40c_m2_control_tick_writes_in_dialog_without_discard(env):
    """Kontrolllauf zu den Takt-Tests: Ohne Verwerfen schreibt der Takt während des Dialogs
    tatsächlich (sonst wären die Tests oben leer grün)."""
    a, karte, _, _, _ = env
    backup = named_with_backup(a)
    change(a)
    before = backup.read_bytes()
    fast_timer(a)
    checks: list = []
    a.dm_window.ask_scene_for_map = waiting(None, checks, lambda: backup.read_bytes() != before)
    a.open_map_interactive(karte)  # ohne Abfrage, ohne Pause
    assert checks == [True]


def test_40c_n1_warning_stays_after_load_and_new_map(protected):
    b, _, andere, _, _, _, _ = protected
    save_as(b, "Benannt")
    b.dm_window.choose_scene = lambda names: "Benannt"
    b.load_interactive()
    assert b.dm_window.backup_warning == UNSAVED_BACKUP_PROTECTED
    b.open_map_requested(andere)
    assert b.dm_window.backup_warning == UNSAVED_BACKUP_PROTECTED


def test_40c_n2_menu_open_map_runs_switch(env, monkeypatch):
    """Echter Weg über das Menü "Karte öffnen" (Dateidialog ersetzt)."""
    from PySide6.QtWidgets import QFileDialog

    a, _, andere, _, _ = env
    backup = named_with_backup(a)
    change(a)
    discard(a)
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args, **kw: (str(andere), ""))
    a.dm_window.action_open.trigger()
    assert a.map_path == andere and not backup.exists()


def test_40c_n5_discard_then_open_map_offering_same_scene(env):
    a, karte, _, _, _ = env
    save_as(a, "A")
    stored = len(a.scene.tokens)
    change(a)
    a.autosave_tick()
    backup = autosave_file(a.scenes_dir, "A")
    change(a)
    discard(a)
    a.dm_window.ask_scene_for_map = lambda names: "A"
    a.open_map_requested(karte)  # ask_restore wäre ein Fehler (quiet)
    assert a.scene_name == "A" and len(a.scene.tokens) == stored and not backup.exists()


def test_40c_n3_close_during_switch_is_refused(env, monkeypatch):
    a, karte, _, _, _ = env
    named_with_backup(a)
    change(a)
    discard(a)
    quits, results = [], []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))

    def offer(names):
        results.append(a.confirm_close())
        return None

    a.dm_window.ask_scene_for_map = offer
    a.open_map_requested(karte)
    assert results == [False] and quits == []
