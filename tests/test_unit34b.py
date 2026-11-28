"""Tests für Einheit 34b: Lichtbibliothek (F6, E-123 bis E-125).

Vorlagen sind nur Voreinstellungen (Variante A): Die Szene verweist nie auf die Bibliothek.
Sicherheit der Datei wie T4 über den gemeinsamen Baustein (34a).
"""

import dataclasses
import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialogButtonBox  # noqa: E402

import dnd_tool.storage.library as storage  # noqa: E402
from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.light_library import (  # noqa: E402
    LightLibrary,
    LightTemplate,
    default_templates,
    menu_templates,
)
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import (  # noqa: E402
    LIGHT_DEFAULTS,
    LIGHT_KINDS,
    LightSource,
    Scene,
    Token,
    light_label,
)
from dnd_tool.storage import scene_file as sf  # noqa: E402
from dnd_tool.storage.library import library_file  # noqa: E402
from dnd_tool.storage.light_library import (  # noqa: E402
    light_library_file,
    light_library_path,
    load_light_library_file,
)
from dnd_tool.storage.scene_file import scene_from_dict, scene_to_dict  # noqa: E402
from dnd_tool.ui_dm.light_library_dialog import (  # noqa: E402
    LightLibraryDialog,
    LightTemplateDialog,
)
from dnd_tool.ui_dm.renderer import light_tooltip  # noqa: E402

CELL = 40.0
FIRE = LightTemplate("Lagerfeuer", "fire", 20, 40)


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def unexpected_error(title: str, message: str) -> None:
    raise AssertionError(f"Unerwartete Meldung „{title}“: {message}")


def make_app(base: Path) -> App:
    path = base / "karte.png"
    if not path.exists():
        image = QImage(600, 400, QImage.Format.Format_RGB32)
        image.fill(QColor("gray"))
        image.save(str(path))
    a = App(path, base_dir=base)
    a.scene.set_grid(Grid(0, 0, CELL))
    a.dm_window.show_error = unexpected_error  # nie modal hängen (Merkposten 34a)
    return a


def close(a: App) -> None:
    a.player_window.close()
    a.dm_window.hide()


@pytest.fixture
def app(qapp, tmp_path):
    a = make_app(tmp_path)
    yield a
    close(a)


def titles(menu):
    return [action.text() for action in menu.actions()]


def submenu(menu, title):
    return next(action.menu() for action in menu.actions() if action.text() == title)


def action(menu, title):
    return next(a for a in menu.actions() if a.text() == title)


def grid_scene() -> Scene:
    scene = Scene(600, 400)
    scene.set_grid(Grid(0, 0, CELL))
    return scene


def roundtrip(scene, tmp_path):
    map_path = tmp_path / "karte.png"
    if not map_path.exists():
        map_path.write_bytes(b"x")
    data = json.loads(json.dumps(scene_to_dict(scene, map_path, tmp_path)))
    return data, scene_from_dict(json.loads(json.dumps(data)), tmp_path)


def broken_file(path: Path) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'{"format": 1, "templates": [kaputt')
    return path.read_bytes()


# --- Core: Arten, Vorgaben, Namen ---


def test_kinds_and_defaults():
    """E-116, E-123, E-124: acht feste Arten mit Magie, Vorgaben nur für die fünf
    Regelarten."""
    assert list(LIGHT_KINDS.values()) == [
        "Kerze",
        "Lampe",
        "Laterne mit Kapuze",
        "Laterne, Kapuze unten",
        "Fackel",
        "Feuer",
        "Magie",
        "Sonstiges",
    ]
    assert LIGHT_DEFAULTS == {
        "candle": (5, 5),
        "lamp": (15, 30),
        "lantern_hooded": (30, 30),
        "lantern_hood_down": (0, 5),
        "torch": (20, 20),
    }


def test_add_light_without_values_takes_default():
    scene = grid_scene()
    light = scene.add_light("lamp", 100, 100)
    assert (light.bright, light.dim, light.name) == (15, 30, "")


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"kind": "fire"}, "keine Vorgabe"),
        ({"kind": "torch", "bright": 10}, "zusammen"),
        ({"kind": "torch", "dim": 10}, "zusammen"),
        ({"kind": "torch", "bright": 0, "dim": 0}, "Lichtwerte"),
        ({"kind": "torch", "name": "   "}, "Lichtname ist leer"),
        ({"kind": "torch", "name": "x" * 61}, "Lichtname ist länger"),
        ({"kind": "bonfire"}, "Lichtart"),
    ],
)
def test_add_light_rejects(kwargs, message):
    scene = grid_scene()
    kind = kwargs.pop("kind")
    with pytest.raises(ValueError, match=message):
        scene.add_light(kind, 100, 100, **kwargs)
    assert scene.lights == {}


def test_name_normalized_against_kind_name():
    """M4 der zweiten Prüfung: Vorlage "Fackel" mit Art Fackel ergibt keinen eigenen Namen,
    ein eigener Name wird bereinigt behalten."""
    scene = grid_scene()
    torch = scene.add_light("torch", 100, 100, 20, 20, "Fackel")
    fire = scene.add_light("fire", 200, 100, 20, 40, "  Großes   Feuer ")
    other = scene.add_light("torch", 300, 100, 20, 20, "fackel")  # andere Schreibweise
    assert (torch.name, fire.name, other.name) == ("", "Großes Feuer", "fackel")
    assert light_label(torch) == "Fackel" and light_label(fire) == "Großes Feuer"


def test_carry_light_with_template_values():
    scene = grid_scene()
    scene.add_token(Token("m", 100, 100, "#202020", True))
    light = scene.carry_light("m", "fire", bright=20, dim=40, name="Lagerfeuer")
    assert (light.kind, light.bright, light.dim, light.name) == ("fire", 20, 40, "Lagerfeuer")
    with pytest.raises(ValueError, match="keine Vorgabe"):
        scene.carry_light("m", "magic", replace=True)
    assert scene.carried_light("m") is light


# --- Core: Lichtbibliothek ---


def test_default_templates_follow_e116():
    names = [(t.name, t.kind, t.bright, t.dim) for t in default_templates()]
    assert names == [
        ("Kerze", "candle", 5, 5),
        ("Lampe", "lamp", 15, 30),
        ("Laterne mit Kapuze", "lantern_hooded", 30, 30),
        ("Laterne, Kapuze unten", "lantern_hood_down", 0, 5),
        ("Fackel", "torch", 20, 20),
    ]


def test_light_library_checks_and_unique_names():
    lib = LightLibrary([FIRE])
    with pytest.raises(ValueError, match="Lichtart"):
        lib.put(LightTemplate("X", "bonfire", 5, 5))
    with pytest.raises(ValueError, match="Lichtwerte"):
        lib.put(LightTemplate("X", "torch", 0, 0))
    lib.put(LightTemplate("LAGERFEUER", "fire", 30, 30))  # derselbe Name, ersetzt
    assert lib.names() == ["LAGERFEUER"] and len(lib) == 1


def test_menu_templates_fallback_only_without_templates():
    """H2, E-125: Ohne geladene Vorlage die Vorgaben, sonst nur die geladenen, alphabetisch."""
    assert [t.name for t in menu_templates([])] == [
        "Fackel",
        "Kerze",
        "Lampe",
        "Laterne mit Kapuze",
        "Laterne, Kapuze unten",
    ]
    own = [LightTemplate("zauber", "magic", 10, 10), FIRE]
    assert [t.name for t in menu_templates(own)] == ["Lagerfeuer", "zauber"]


# --- Speichern und Laden der Lichtbibliothek ---


def test_missing_file_gives_defaults_in_memory_only(tmp_path):
    """M6: Vorbelegung nur im Speicher, die Datei entsteht beim ersten Schreiben."""
    lib = light_library_file(tmp_path)
    assert (
        lib.error is None
        and lib.content.templates() == LightLibrary(default_templates()).templates()
    )
    assert not light_library_path(tmp_path).exists()
    new = LightLibrary([*lib.content.templates(), FIRE])
    assert lib.write(new) is None
    data = json.loads(light_library_path(tmp_path).read_text(encoding="utf-8"))
    assert (
        data["format"] == 1
        and {"name": "Lagerfeuer", "kind": "fire", "bright": 20, "dim": 40} in data["templates"]
    )
    loaded, _ = load_light_library_file(light_library_path(tmp_path))
    assert loaded.get("lagerfeuer") == FIRE


def test_app_start_does_not_write_light_library(app, tmp_path):
    """M6: Die Vorbelegung wird beim Start nicht geschrieben."""
    assert len(app.light_library) == 5 and app.light_library_file.error is None
    assert not light_library_path(tmp_path).exists()


def test_write_after_restart_with_existing_file(tmp_path):
    """Die Prüfsumme der gelesenen Datei gilt: Nach einem Neustart schreibt das Tool weiter,
    statt zu sperren."""
    assert light_library_file(tmp_path).write(LightLibrary([FIRE])) is None
    again = light_library_file(tmp_path)
    assert again.write(LightLibrary([FIRE, LightTemplate("Zauber", "magic", 5, 5)])) is None
    assert again.error is None and len(load_light_library_file(again.path)[0]) == 2


def test_emptied_library_stays_empty_after_restart(tmp_path):
    lib = light_library_file(tmp_path)
    assert lib.write(LightLibrary()) is None
    again = light_library_file(tmp_path)
    assert again.error is None and len(again.content) == 0  # nicht neu befüllt
    assert [t.name for t in menu_templates(again.content.templates())][0] == "Fackel"


def test_broken_file_locked_not_preset_not_written(tmp_path):
    before = broken_file(light_library_path(tmp_path))
    lib = light_library_file(tmp_path)
    assert lib.error.startswith("Lichtbibliothek gesperrt") and len(lib.content) == 0
    assert lib.write(LightLibrary([FIRE])) == lib.error
    assert light_library_path(tmp_path).read_bytes() == before


def test_unreadable_file_locked_not_preset(tmp_path):
    path = light_library_path(tmp_path)
    path.mkdir(parents=True)  # Ordner statt Datei: nicht lesbar, nicht "fehlt"
    lib = light_library_file(tmp_path)
    assert lib.error and "nicht lesbar" in lib.error and len(lib.content) == 0
    assert lib.write(LightLibrary([FIRE])) == lib.error and path.is_dir()


def test_two_windows_with_defaults_second_locks(tmp_path):
    """M6: Zwei Fenster starten ohne Datei mit Vorbelegung. Das erste schreibt, das zweite
    sperrt beim Schreiben statt zu überschreiben."""
    first = light_library_file(tmp_path)
    second = light_library_file(tmp_path)
    assert first.write(LightLibrary([FIRE])) is None
    written = light_library_path(tmp_path).read_bytes()
    problem = second.write(LightLibrary(default_templates()))
    assert problem and "außerhalb" in problem and second.error == problem
    assert light_library_path(tmp_path).read_bytes() == written


@pytest.mark.parametrize(
    "broken",
    [
        lambda d: d["templates"][0].update(extra=1),
        lambda d: d["templates"][0].pop("dim"),
        lambda d: d["templates"][0].update(name=" Fackel"),
        lambda d: d["templates"][0].update(name=""),
        lambda d: d["templates"][0].update(name=5),
        lambda d: d["templates"][0].update(kind="bonfire"),
        lambda d: d["templates"][0].update(bright=True),
        lambda d: d["templates"][0].update(bright=7),
        lambda d: d["templates"][0].update(bright=0, dim=0),
        lambda d: d["templates"].append(dict(d["templates"][0], name="KERZE")),
        lambda d: d.update(format=2),
        lambda d: d.update(extra=1),
        lambda d: d.update(templates={}),
    ],
    ids=[
        "extra",
        "fehlt",
        "unbereinigt",
        "leer",
        "kein_text",
        "art",
        "bool",
        "wert",
        "null",
        "doppelt",
        "format",
        "fremd",
        "keine_liste",
    ],
)
def test_broken_light_library_locks(tmp_path, broken):
    data = {
        "format": 1,
        "templates": [{"name": "Kerze", "kind": "candle", "bright": 5, "dim": 5}],
    }
    broken(data)
    path = light_library_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    lib = light_library_file(tmp_path)
    assert lib.error and len(lib.content) == 0


# --- Szenenformat ---


def test_name_written_only_when_own(tmp_path):
    """H1: Ohne eigenen Namen genau die Schlüssel des Stands 33, so öffnet er die Szene."""
    scene = grid_scene()
    scene.add_token(Token("m", 300, 200, "#202020", True))
    scene.add_light("torch", 100, 100, 20, 20, "Fackel")
    scene.carry_light("m", "fire", bright=20, dim=40, name="Lagerfeuer")
    scene.add_token(Token("n", 400, 200, "#202020", True))
    scene.carry_light("n", "lamp")  # getragen ohne eigenen Namen (N4 nach 34)
    data, loaded = roundtrip(scene, tmp_path)
    assert set(data["lights"][0]) == sf.LIGHT_FREE_KEYS  # kein name
    assert data["lights"][1]["name"] == "Lagerfeuer"
    assert set(data["lights"][2]) == sf.LIGHT_CARRIED_KEYS
    assert loaded.scene.lights == scene.lights


def test_name_equal_to_kind_name_normalized_on_load(tmp_path):
    scene = grid_scene()
    scene.add_light("torch", 100, 100)
    data, _ = roundtrip(scene, tmp_path)
    data["lights"][0]["name"] = "Fackel"
    assert scene_from_dict(data, tmp_path).scene.lights["l1"].name == ""


@pytest.mark.parametrize(
    "name",
    ["", "   ", " Lagerfeuer", "Lager  feuer", "x" * 61, 5, None, True],
    ids=["leer", "leerraum", "rand", "innen", "zu_lang", "zahl", "null", "bool"],
)
def test_broken_light_name_aborts_loading(tmp_path, name):
    scene = grid_scene()
    scene.add_light("fire", 100, 100, 20, 40, "Lagerfeuer")
    data, _ = roundtrip(scene, tmp_path)
    data["lights"][0]["name"] = name
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


@pytest.mark.parametrize("kind", ["fire", "magic", "other"])
def test_new_kinds_roundtrip(tmp_path, kind):
    scene = grid_scene()
    scene.add_light(kind, 100, 100, 10, 15)
    _, loaded = roundtrip(scene, tmp_path)
    assert loaded.scene.lights["l1"] == LightSource("l1", kind, 10, 15, True, 100.0, 100.0)


def test_unknown_extra_key_still_aborts(tmp_path):
    scene = grid_scene()
    scene.add_light("fire", 100, 100, 20, 40, "Lagerfeuer")
    data, _ = roundtrip(scene, tmp_path)
    data["lights"][0]["label"] = "x"
    with pytest.raises(ValueError, match="Aufbau"):
        scene_from_dict(data, tmp_path)


def test_every_light_field_is_saved_with_name():
    assert {f.name for f in dataclasses.fields(LightSource)} == sf.LIGHT_SAVED
    assert dataclasses.fields(LightSource)[-1].name == "name"  # positionelle Aufrufe


# --- Szene unabhängig von der Bibliothek (Variante A, E-123) ---


def test_template_change_or_delete_leaves_lights(app, tmp_path):
    assert app.put_light_template(None, ("Lagerfeuer", "fire", 20, 40)) is None
    light_id = app.dm_window.set_light("fire", 200, 200, 20, 40, "Lagerfeuer")
    assert app.put_light_template("Lagerfeuer", ("Lagerfeuer", "magic", 60, 60)) is None
    assert app.remove_light_template("Lagerfeuer") is None
    light = app.scene.lights[light_id]
    assert (light.kind, light.bright, light.dim, light.name) == ("fire", 20, 40, "Lagerfeuer")
    light_library_path(tmp_path).unlink()  # Szene lädt auch ohne Bibliothek
    _, loaded = roundtrip(app.scene, tmp_path)
    assert loaded.scene.lights[light_id] == light


# --- Spielerbild (Whitelist, Kennwort) ---


def test_names_and_kind_never_in_snapshot():
    """N8, N9: Kennwort im Namen eines gesetzten Lichts, Art "fire" und Name nie im
    Spielerbild, und die Sicht bekommt weder Name noch Art (Begründung E-120)."""
    scene = grid_scene()
    scene.set_vision_provider(vision_provider(scene))
    scene.set_ambient_light("dunkel")
    scene.add_token(Token("p", 100, 200, "#d03030", True, gives_vision=True))
    scene.set_token_sight("p", None, 0)
    scene.reveal_all()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.add_light("fire", 150, 200, 20, 40, "KENNWORT")
    text = repr(project(scene))
    for word in ("KENNWORT", "fire", "Feuer", "l1"):
        assert word not in text
    for source in scene.vision_lights():
        assert not {"name", "kind"} & set(source)
        assert "KENNWORT" not in repr(source)


def test_template_name_never_in_snapshot(app):
    app.scene.set_ambient_light("dunkel")
    app.scene.reveal_all()
    app.scene.release_to_players()
    assert app.put_light_template(None, ("GEHEIMVORLAGE", "magic", 20, 20)) is None
    app.dm_window.set_light("magic", 200, 200, 20, 20, "GEHEIMVORLAGE")
    text = repr(project(app.scene))
    assert "GEHEIMVORLAGE" not in text and "magic" not in text


# --- DM-Fenster: Menüs ---


def library_menu(window):
    """Untermenü "Aus Lichtbibliothek" im Kartenmenü (34c, E-129)."""
    return submenu(window.map_menu(150, 120), "Aus Lichtbibliothek")


def create_menu(window):
    """Untermenü "Licht hier anlegen" im Kartenmenü (34c, E-129)."""
    return submenu(window.map_menu(150, 120), "Licht hier anlegen")


def test_map_menu_shows_library_templates_and_sets_light(app):
    assert app.put_light_template(None, ("Lagerfeuer", "fire", 20, 40)) is None
    lights = library_menu(app.dm_window)
    entries = titles(lights)
    assert entries[:2] == ["Fackel (20 / 20 Fuß)", "Kerze (5 / 5 Fuß)"]
    assert "Lagerfeuer (20 / 40 Fuß)" in entries
    assert titles(create_menu(app.dm_window)) == [
        "Neues Licht …",
        "",
        "Lichtbibliothek verwalten …",
    ]
    assert action(create_menu(app.dm_window), "Lichtbibliothek verwalten …").isEnabled()
    action(lights, "Lagerfeuer (20 / 40 Fuß)").trigger()
    light = next(iter(app.scene.lights.values()))
    assert (light.kind, light.bright, light.dim, light.name) == ("fire", 20, 40, "Lagerfeuer")


def test_new_light_entry_places_light_at_click(app, monkeypatch):
    """34c (E-129): "Licht hier anlegen" → "Neues Licht …" öffnet den Dialog, das Licht
    entsteht an der Stelle des Rechtsklicks mit Art, Werten und Namen."""
    window = app.dm_window
    monkeypatch.setattr(window, "ask_new_light", lambda: ("Irrlicht", "magic", 10, 25))
    menu = window.map_menu(170, 130)
    action(submenu(menu, "Licht hier anlegen"), "Neues Licht …").trigger()
    light = next(iter(app.scene.lights.values()))
    assert (light.kind, light.bright, light.dim, light.name) == ("magic", 10, 25, "Irrlicht")
    assert (light.x, light.y) == (170, 130) and light.token_id is None


@pytest.mark.parametrize(("raw", "name"), [("", ""), ("   ", ""), ("Fackel", "")])
def test_new_light_without_own_name(app, monkeypatch, raw, name):
    monkeypatch.setattr(app.dm_window, "ask_new_light", lambda: (raw, "torch", 20, 20))
    light_id = app.dm_window.new_light(100, 100)
    assert app.scene.lights[light_id].name == name
    assert light_label(app.scene.lights[light_id]) == "Fackel"


def test_new_light_cancel_and_error(app, monkeypatch):
    window = app.dm_window
    monkeypatch.setattr(window, "ask_new_light", lambda: None)
    assert window.new_light(100, 100) is None and app.scene.lights == {}
    errors = []
    monkeypatch.setattr(window, "show_error", lambda t, m: errors.append(m))
    monkeypatch.setattr(window, "ask_new_light", lambda: ("x" * 61, "torch", 20, 20))
    assert window.new_light(100, 100) is None and app.scene.lights == {}
    assert errors and "länger als 60" in errors[0]


def test_new_light_dialog_name_optional(qapp):
    dialog = LightTemplateDialog(None, None, name_required=False)
    ok = dialog.buttons.button(QDialogButtonBox.StandardButton.Ok)
    assert dialog.windowTitle() == "Neues Licht" and ok.isEnabled()  # ohne Namen erlaubt
    assert dialog.result_input() == ("", "torch", 20, 20)
    dialog.bright_box.setValue(0)
    dialog.dim_box.setValue(0)
    assert not ok.isEnabled()  # 0/0 weiter abgelehnt
    dialog.deleteLater()


def test_map_menu_structure_uniform(app):
    """34c (E-129): Token und Licht je "… hier anlegen" mit Verwalten ganz unten und
    "Aus …-Bibliothek"."""
    menu = app.dm_window.map_menu(150, 120)
    assert [t for t in titles(menu) if t] == [
        "Token hier anlegen",
        "Aus Token-Bibliothek",
        "Licht hier anlegen",
        "Aus Lichtbibliothek",
    ]
    assert titles(submenu(menu, "Token hier anlegen"))[-2:] == ["", "Token-Bibliothek verwalten …"]
    assert titles(submenu(menu, "Licht hier anlegen")) == [
        "Neues Licht …",
        "",
        "Lichtbibliothek verwalten …",
    ]


def test_carry_menu_from_library(app):
    assert app.put_light_template(None, ("Lagerfeuer", "fire", 20, 40)) is None
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    carry = submenu(app.dm_window.token_menu("m"), "Licht tragen")
    assert "Lichtbibliothek verwalten …" not in titles(carry)  # nur unter Karte (N2)
    action(carry, "Lagerfeuer (20 / 40 Fuß)").trigger()
    light = app.scene.carried_light("m")
    assert (light.kind, light.name) == ("fire", "Lagerfeuer")


def test_locked_at_start_shows_defaults_and_reason(qapp, tmp_path):
    """H2: Gesperrt beim Start: Vorgaben setzbar, ausgegrauter Eintrag mit Grund, Verwalten
    gesperrt. Gilt auch für "Licht tragen"."""
    broken_file(light_library_path(tmp_path))
    a = make_app(tmp_path)
    try:
        for menu in (
            library_menu(a.dm_window),
            submenu(
                a.dm_window.token_menu(a.scene.create_token(300, 200, "#202020").id), "Licht tragen"
            ),
        ):
            entries = titles(menu)
            assert "Fackel (20 / 20 Fuß)" in entries and "Kerze (5 / 5 Fuß)" in entries
            locked = action(menu, "Lichtbibliothek gesperrt")
            assert not locked.isEnabled() and "gesperrt" in locked.toolTip()
        assert not action(create_menu(a.dm_window), "Lichtbibliothek verwalten …").isEnabled()
        action(library_menu(a.dm_window), "Fackel (20 / 20 Fuß)").trigger()
        assert next(iter(a.scene.lights.values())).kind == "torch"
    finally:
        close(a)


def test_emptied_library_shows_defaults_and_manage_stays(app):
    for name in list(app.light_library.names()):
        assert app.remove_light_template(name) is None
    lights = library_menu(app.dm_window)
    assert "Fackel (20 / 20 Fuß)" in titles(lights)
    # Anlegen möglich
    assert action(create_menu(app.dm_window), "Lichtbibliothek verwalten …").isEnabled()
    assert "Lichtbibliothek gesperrt" not in titles(lights)


def test_lock_during_session_keeps_loaded_templates(app, tmp_path):
    """E-125: Sperre während der Sitzung (zweites Fenster): Die geladenen Vorlagen bleiben
    setzbar, auch Feuer, nur lesbar."""
    assert app.put_light_template(None, ("Lagerfeuer", "fire", 20, 40)) is None
    light_library_path(tmp_path).write_text('{"format": 1, "templates": []}\n', encoding="utf-8")
    problem = app.put_light_template(None, ("Zauber", "magic", 10, 10))
    assert problem and "außerhalb" in problem
    lights = library_menu(app.dm_window)
    entries = titles(lights)
    assert "Lagerfeuer (20 / 40 Fuß)" in entries and "Zauber (10 / 10 Fuß)" not in entries
    assert "Lichtbibliothek gesperrt" in entries
    assert not action(create_menu(app.dm_window), "Lichtbibliothek verwalten …").isEnabled()
    action(lights, "Lagerfeuer (20 / 40 Fuß)").trigger()
    assert next(iter(app.scene.lights.values())).kind == "fire"


def test_light_entries_survive_locked_token_library(qapp, tmp_path):
    """M1: Kaputte Token-Bibliothek sperrt die Lichtbibliothek nicht, und umgekehrt."""
    broken_file(library_file(tmp_path))
    a = make_app(tmp_path)
    try:
        assert a.library_error and a.light_library_file.error is None
        menu = a.dm_window.map_menu(150, 120)
        assert "Token-Bibliothek gesperrt (Datei fehlerhaft)" in titles(menu)
        assert "Aus Lichtbibliothek" in titles(menu)
        assert action(create_menu(a.dm_window), "Lichtbibliothek verwalten …").isEnabled()
        assert a.put_light_template(None, ("Lagerfeuer", "fire", 20, 40)) is None
    finally:
        close(a)


def test_locked_light_library_leaves_token_library(qapp, tmp_path):
    broken_file(light_library_path(tmp_path))
    a = make_app(tmp_path)
    try:
        assert a.light_library_file.error and a.library_error is None
        menu = a.dm_window.map_menu(150, 120)
        assert "Aus Token-Bibliothek" in titles(menu)
        token = a.scene.create_token(100, 100, "#d03030")
        a.dm_window.ask_template_name = lambda s: "Wache"
        a.save_template(token.id)
        assert a.library.names() == ["Wache"]
    finally:
        close(a)


def test_start_hint_names_both_libraries(qapp, tmp_path):
    broken_file(library_file(tmp_path))
    broken_file(light_library_path(tmp_path))
    a = make_app(tmp_path)
    try:
        message = a.dm_window.statusBar().currentMessage()
        assert "Token-Bibliothek gesperrt" in message and "Lichtbibliothek gesperrt" in message
    finally:
        close(a)


def test_files_not_cross_wired(app, tmp_path):
    """Sabotage-Ziel Querverdrahtung: Licht schreibt nur licht.json, Token nur vorlagen.json,
    jede mit ihrer eigenen Prüfsumme."""
    assert app.put_light_template(None, ("Lagerfeuer", "fire", 20, 40)) is None
    assert light_library_path(tmp_path).exists() and not library_file(tmp_path).exists()
    light_bytes = light_library_path(tmp_path).read_bytes()
    token = app.scene.create_token(100, 100, "#d03030")
    app.dm_window.ask_template_name = lambda s: "Wache"
    app.save_template(token.id)
    assert library_file(tmp_path).exists()
    assert light_library_path(tmp_path).read_bytes() == light_bytes
    assert app.put_light_template(None, ("Zauber", "magic", 10, 10)) is None  # nicht gesperrt
    assert app.library_error is None and app.light_library_file.error is None


def test_light_write_error_keeps_menu_and_file(app, tmp_path, monkeypatch):
    assert app.put_light_template(None, ("Lagerfeuer", "fire", 20, 40)) is None
    before = light_library_path(tmp_path).read_bytes()

    def failing(file, text):
        raise ValueError("Speichern fehlgeschlagen (licht.json): Datei gesperrt")

    monkeypatch.setattr(storage, "atomic_write_text", failing)
    problem = app.put_light_template(None, ("Zauber", "magic", 10, 10))
    assert problem and problem.startswith("Lichtbibliothek nicht gespeichert")
    assert "Zauber" not in app.light_library and app.light_library_file.error is None
    assert light_library_path(tmp_path).read_bytes() == before
    assert "Zauber (10 / 10 Fuß)" not in titles(library_menu(app.dm_window))


def test_light_lock_checked_before_fingerprint(qapp, tmp_path, monkeypatch):
    """Wie test_unit30.py: Bei Sperre bricht das Schreiben vor der Prüfsumme ab, die Meldung
    bleibt die ursprüngliche."""
    broken_file(light_library_path(tmp_path))
    a = make_app(tmp_path)
    try:
        locked = a.light_library_file.error

        def no_fingerprint(file):
            raise AssertionError("Sperre muss vor der Prüfsumme greifen")

        monkeypatch.setattr(storage, "library_fingerprint", no_fingerprint)
        assert a.put_light_template(None, ("Zauber", "magic", 10, 10)) == locked
        assert a.remove_light_template("Kerze") == locked
        assert a.light_library_file.error == locked
    finally:
        close(a)


# --- DM-Fenster: Speichern aus einem Licht ---


def test_save_from_light_in_all_three_places(app, monkeypatch):
    """N6: Lichtsymbol, getragenes Licht, Untermenü "Licht hier: …"."""
    window = app.dm_window
    free = window.set_light("fire", 300, 220, 20, 40, "Lagerfeuer")
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    carried = app.scene.carry_light("m", "torch", bright=25, dim=10)
    app.scene.add_token(Token("n", 500, 300, "#202020", True))
    QApplication.processEvents()
    names = iter(["Aus Symbol", "Getragen", "Unter Token"])
    monkeypatch.setattr(window, "ask_light_template_name", lambda s: next(names))
    action(window.light_menu(free), "In Lichtbibliothek speichern …").trigger()
    token_menu = window.context_menu(300, 220, "m")
    action(token_menu, "In Lichtbibliothek speichern …").trigger()  # getragenes Licht
    sub = submenu(token_menu, "Licht hier: Lagerfeuer")
    action(sub, "In Lichtbibliothek speichern …").trigger()
    lib = app.light_library
    assert lib.get("Aus Symbol") == LightTemplate("Aus Symbol", "fire", 20, 40)
    assert lib.get("Getragen") == LightTemplate("Getragen", "torch", 25, 10)
    assert lib.get("Unter Token") == LightTemplate("Unter Token", "fire", 20, 40)
    assert carried.id in app.scene.lights


def test_save_from_light_suggests_name_and_asks_before_replace(app, monkeypatch):
    window = app.dm_window
    light_id = window.set_light("fire", 300, 220, 30, 30, "Lagerfeuer")
    suggested = []
    monkeypatch.setattr(window, "ask_light_template_name", lambda s: suggested.append(s) or "kerze")
    asked = []
    monkeypatch.setattr(
        window, "confirm_replace_light_template", lambda n: asked.append(n) or False
    )
    app.save_light_template(light_id)
    assert suggested == ["Lagerfeuer"] and asked == ["Kerze"]
    assert app.light_library.get("Kerze").kind == "candle"  # Nein: bleibt
    monkeypatch.setattr(window, "confirm_replace_light_template", lambda n: True)
    app.save_light_template(light_id)
    assert app.light_library.get("Kerze") == LightTemplate("kerze", "fire", 30, 30)


def test_save_entry_disabled_when_locked(qapp, tmp_path):
    broken_file(light_library_path(tmp_path))
    a = make_app(tmp_path)
    try:
        light_id = a.dm_window.set_light("torch", 300, 220)
        entry = action(a.dm_window.light_menu(light_id), "In Lichtbibliothek speichern …")
        assert not entry.isEnabled() and "gesperrt" in entry.toolTip()
    finally:
        close(a)


# --- Anzeige: "&" und Tooltip ---


def test_ampersand_masked_in_light_menus(app):
    assert app.put_light_template(None, ("Tom & Jerry", "magic", 10, 10)) is None
    lights = library_menu(app.dm_window)
    assert "Tom && Jerry (10 / 10 Fuß)" in titles(lights)
    app.dm_window.set_light("magic", 300, 220, 10, 10, "Tom & Jerry")
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    QApplication.processEvents()
    assert "Licht hier: Tom && Jerry" in titles(app.dm_window.context_menu(300, 220, "m"))


def test_tooltip_escaped_with_name_and_kind(app):
    light_id = app.dm_window.set_light("magic", 300, 220, 10, 10, "<b>Irrlicht</b>")
    QApplication.processEvents()
    tip = app.dm_renderer.light_items[light_id].toolTip()
    assert "&lt;b&gt;Irrlicht&lt;/b&gt; (Magie): 10 / 10 Fuß" in tip and "<b>" not in tip
    plain = LightSource("l9", "torch", 20, 20)
    assert "Fackel (Fackel): 20 / 20 Fuß, an" in light_tooltip(plain, "an")


def test_light_symbol_menu_label_uses_name_not_letter(app):
    """M1 der zweiten Prüfung: nie nur der erste Buchstabe ("Licht hier: F")."""
    app.dm_window.set_light("torch", 300, 220)
    app.scene.add_token(Token("m", 300, 220, "#202020", True))
    QApplication.processEvents()
    assert "Licht hier: Fackel" in titles(app.dm_window.context_menu(300, 220, "m"))


# --- Verwalten-Dialog ---


def test_manage_dialog_add_edit_delete(app, monkeypatch):
    dialog = LightLibraryDialog(
        app.dm_window,
        lambda: app.light_library.templates(),
        app.put_light_template,
        app.remove_light_template,
    )
    problems = []
    monkeypatch.setattr(dialog, "show_problem", problems.append)
    monkeypatch.setattr(dialog, "ask_template", lambda t: ("  Lagerfeuer ", "fire", 20, 40))
    dialog.add_template()
    assert app.light_library.get("Lagerfeuer") == FIRE and dialog.selected() == "Lagerfeuer"
    monkeypatch.setattr(dialog, "ask_template", lambda t: ("Kerze", "fire", 20, 40))
    dialog.edit_selected()  # Name schon vergeben
    assert problems and "gibt es schon" in problems[-1]
    assert app.light_library.get("Lagerfeuer") == FIRE
    monkeypatch.setattr(dialog, "ask_template", lambda t: ("Großfeuer", "magic", 60, 60))
    dialog.edit_selected()
    assert "Lagerfeuer" not in app.light_library
    assert app.light_library.get("Großfeuer") == LightTemplate("Großfeuer", "magic", 60, 60)
    monkeypatch.setattr(dialog, "confirm_delete", lambda name: name == "Großfeuer")
    dialog.delete_selected()
    assert "Großfeuer" not in app.light_library
    assert json.loads(light_library_path(app.base_dir).read_text(encoding="utf-8"))
    dialog.deleteLater()


@pytest.mark.parametrize("name", ["Kerze", "KERZE", "  kerze "])
def test_add_with_taken_name_reports_and_keeps_template(app, tmp_path, name):
    """M1 der Prüfung nach dem Bau 34: Anlegen mit vergebenem Namen (jede Schreibweise)
    ersetzt die vorhandene Vorlage nie still."""
    problem = app.put_light_template(None, (name, "fire", 60, 60))
    assert problem == f"Eine Lichtvorlage „{name.strip()}“ gibt es schon."
    assert app.light_library.get("Kerze") == LightTemplate("Kerze", "candle", 5, 5)
    assert not light_library_path(tmp_path).exists()  # nichts geschrieben


def test_edit_only_case_of_name(app):
    """M1: Ändern nur in der Schreibweise ist kein Konflikt mit sich selbst."""
    assert app.put_light_template(None, ("Lagerfeuer", "fire", 20, 40)) is None
    assert app.put_light_template("Lagerfeuer", ("lagerfeuer", "fire", 30, 40)) is None
    assert app.light_library.names().count("lagerfeuer") == 1
    assert app.light_library.get("LAGERFEUER") == LightTemplate("lagerfeuer", "fire", 30, 40)


def test_missing_template_reported_readably(app):
    """N5: unbekannte Vorlage beim Ändern und Löschen als lesbare Meldung."""
    assert (
        app.remove_light_template("Gibtsnicht") == "Eine Lichtvorlage „Gibtsnicht“ gibt es nicht."
    )
    assert app.put_light_template("Gibtsnicht", ("X", "fire", 5, 5)) == (
        "Eine Lichtvorlage „Gibtsnicht“ gibt es nicht."
    )
    assert len(app.light_library) == 5


def test_manage_dialog_shows_kind_and_values(app):
    dialog = LightLibraryDialog(app.dm_window, lambda: [FIRE], lambda a, b: None, lambda a: None)
    assert dialog.list.item(0).text() == "Lagerfeuer (Feuer, 20 / 40 Fuß)"
    dialog.deleteLater()


def test_template_dialog_start_values_and_checks(qapp):
    """N6: Startwerte nach Art, ohne Vorgabe 20 / 20. OK nur mit Namen und nicht 0/0."""
    dialog = LightTemplateDialog(None, None)
    ok = dialog.buttons.button(QDialogButtonBox.StandardButton.Ok)
    assert dialog.kind() == "torch" and dialog.values() == (20, 20) and not ok.isEnabled()
    dialog.name_edit.setText("Irrlicht")
    assert ok.isEnabled()
    dialog.kind_box.setCurrentIndex(list(LIGHT_KINDS).index("lamp"))
    assert dialog.values() == (15, 30)
    dialog.kind_box.setCurrentIndex(list(LIGHT_KINDS).index("magic"))
    assert dialog.values() == (20, 20)
    dialog.bright_box.setValue(0)
    dialog.dim_box.setValue(0)
    assert not ok.isEnabled()
    dialog.deleteLater()
    edit = LightTemplateDialog(None, FIRE)
    edit.kind_box.setCurrentIndex(list(LIGHT_KINDS).index("lamp"))
    assert edit.values() == (20, 40)  # Ändern: Werte bleiben
    assert edit.result_input() == ("Lagerfeuer", "lamp", 20, 40)
    edit.deleteLater()


def test_template_dialog_removed_after_close(app):
    """E-115: Der Vorlagen-Dialog bleibt nach dem Schließen nicht am Verwalten-Dialog hängen
    (in test_unit32 nicht prüfbar, er hängt am äußeren Dialog)."""
    from tests.test_unit32 import close_modal_soon

    outer = LightLibraryDialog(app.dm_window, lambda: [], lambda a, b: None, lambda a: None)
    for _ in range(3):
        close_modal_soon()
        assert outer.ask_template(None) is None
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    assert not outer.findChildren(LightTemplateDialog)
    outer.deleteLater()


def test_manage_entry_opens_app_dialog(app, monkeypatch):
    opened = []
    monkeypatch.setattr(app.dm_window, "manage_light_library", lambda *a: opened.append(a))
    action(create_menu(app.dm_window), "Lichtbibliothek verwalten …").trigger()
    assert len(opened) == 1
    templates, put, remove = opened[0]
    assert [t.name for t in templates()] == sorted(
        (t.name for t in default_templates()), key=str.casefold
    )
