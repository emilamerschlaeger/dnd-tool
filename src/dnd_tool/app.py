"""Startpunkt: verbindet Modell, DM-Fenster und Spielerfenster.

Einzige Stelle, die ``ui_dm`` und ``ui_player`` gemeinsam kennt. Das
Spielerfenster bekommt Daten nur über ``project(scene)`` (E-039).

Start: ``.venv\\Scripts\\python -m dnd_tool [Kartenpfad]``
"""

from __future__ import annotations

import hashlib
import os
import sys
import weakref
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import shiboken6
from PySide6.QtCore import QTimer
from PySide6.QtGui import QGuiApplication, QImageReader, QPixmap, QScreen
from PySide6.QtWidgets import QApplication

from dnd_tool.core import scene as scene_module
from dnd_tool.core.camera import PlayerCamera
from dnd_tool.core.display import DisplayProfiles
from dnd_tool.core.library import TokenLibrary, template_from_token
from dnd_tool.core.light_library import (
    LightLibrary,
    LightTemplate,
    suggested_name,
    template_from_light,
)
from dnd_tool.core.names import clean_name
from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import (
    DEFAULT_FEET_PER_CELL,
    LIGHT_BRIGHT,
    LIGHT_LEVELS,
    TOKEN_COLORS,
    TOKEN_SIZES,
    Scene,
    valid_feet_per_cell,
)
from dnd_tool.storage.backup import backup_hint, create_backup, default_target
from dnd_tool.storage.display_profiles import load_profiles, profile_file, save_profiles
from dnd_tool.storage.library import token_library_file
from dnd_tool.storage.light_library import light_library_file
from dnd_tool.storage.maps import IMAGE_SUFFIXES, looks_like_dm_version
from dnd_tool.storage.scene_file import (
    MAX_MAP_SIDE,
    autosave_file,
    list_scenes,
    load_scene,
    plain_absolute,
    project_relative,
    remove_file,
    save_scene,
    scene_file,
    scenes_for_map,
)
from dnd_tool.ui_common.images import decode_image
from dnd_tool.ui_dm.error_report import LOG_DIR_NAME, ErrorReporter
from dnd_tool.ui_dm.renderer import DmRenderer
from dnd_tool.ui_dm.window import (
    NEW_SCENE,
    DmWindow,
    UnsavedChoice,
    ask_open_dm_version,
    ask_start_map,
    show_start_error,
)
from dnd_tool.ui_player.display import PlayerDisplay
from dnd_tool.ui_player.renderer import PlayerRenderer
from dnd_tool.ui_player.window import PlayerWindow, choose_player_screen
from dnd_tool.vision.party import Figure, Light, LightInput, PartyVision, VisionCache


def vision_provider(scene: Scene) -> Callable[[Scene], PartyVision]:
    """Rechenfunktion der Sicht für genau diese Szene (E-075). Der Zwischenspeicher gehört
    zur Szene, ein Szenenwechsel bringt einen neuen. Die Token-Regel braucht seit E-081
    keine eigene Rechenfunktion mehr, sie liest nur die Stufen."""
    cache = VisionCache(scene.map_width, scene.map_height)

    def compute(target: Scene) -> PartyVision:
        figures = [Figure(**values) for values in target.vision_figures()]  # mit Namen (N4)
        # Mit Namen, nicht über die Reihenfolge (Prüfbefund M2 zu Plan 31b)
        values = target.vision_light()
        sources = tuple(LightInput(**source) for source in values.pop("sources"))
        light = Light(**values, sources=sources)
        return cache.compute(target.walls.values(), figures, light)

    # Beschriftung der Lichtbereiche aus demselben Zwischenspeicher (H4 der Prüfung des
    # Plans 36, E-134): ``core`` und ``ui_dm`` importieren ``vision`` nicht
    scene.set_area_labeler(cache.area_labels)
    return compute


DM_WINDOW_FRACTION = 0.8
AUTOSAVE_INTERVAL_MS = 30_000  # E-043
# Festes Feld der Statuszeile, solange die ungespeicherte Sicherung geschützt ist (E-155)
UNSAVED_BACKUP_PROTECTED = (
    "Ungespeicherte Szenen werden nicht automatisch gesichert (ältere Sicherung geschützt)"
)
PLAYER_SCREEN_LOST = "Beamer getrennt: Spielerfenster als normales Fenster"


def default_base_dir() -> Path:
    """Repo-Root: Bezugsordner für Kartenpfade in Szenendateien (Prüfung M4)."""
    return Path(__file__).resolve().parents[2]


def default_assets_dir() -> Path:
    return default_base_dir() / "assets"


def load_pixmap(map_path: Path) -> QPixmap:
    # Dieselbe Grenze wie beim Laden einer Szene (E-162), vor dem Einlesen der Pixel: Sonst
    # ließe sich die Karte öffnen und speichern, die Szene aber nie wieder laden (M2 der
    # Prüfung zu 45)
    size = QImageReader(str(map_path)).size()
    if max(size.width(), size.height()) > MAX_MAP_SIDE:
        raise ValueError(
            f"Karte {map_path.name} hat {size.width()} × {size.height()} px, "
            f"höchstens {MAX_MAP_SIDE} px je Seite."
        )
    pixmap = QPixmap(str(map_path))
    if pixmap.isNull():
        raise ValueError(f"Karte konnte nicht geladen werden: {map_path}")
    return pixmap


def _missing_light_template(name: str) -> str:
    return f"Eine Lichtvorlage „{name}“ gibt es nicht."


class App:
    """Hält Modell, Renderer und Fenster zusammen."""

    def __init__(self, map_path: Path, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or default_base_dir()
        self.scenes_dir = self.base_dir / "szenen"
        self.scene_name: str | None = None
        # Anzeige-Profile (B3): vor dem ersten Spieler-Renderer laden (M6)
        self.profile_path = profile_file(self.base_dir)
        self.profiles, self._profile_hint = load_profiles(self.profile_path)
        # Sicherung (S1, E-060): Zielordner im OneDrive
        self.backup_target = default_target()
        # Token-Bibliothek (T4): eine für alle Szenen. Lässt sich die Datei nicht lesen,
        # bleibt sie unangetastet und die Bibliothek für diese Sitzung gesperrt. Gemeinsamer
        # Baustein für jede Bibliotheksdatei (E-124, 34a)
        self.token_library_file = token_library_file(self.base_dir)
        # Lichtbibliothek (F6, E-123 bis E-125): eigener Baustein, eigene Sperre (M1). Fehlt
        # die Datei, gilt die Vorbelegung nur im Speicher (M6)
        self.light_library_file = light_library_file(self.base_dir)
        pixmap = load_pixmap(map_path)
        self.scene, self.dm_renderer, self.player_renderer = self._build(
            self._new_scene(pixmap), pixmap
        )
        self.map_path = map_path
        # Spieler-Kamera (B2, E-050): ein Schreiber, das DM-Fenster
        self.camera = PlayerCamera(self.scene.map_width, self.scene.map_height)
        self.dm_window = DmWindow(
            self.dm_renderer,
            on_open_map=self.open_map_requested,
            start_dir=self.base_dir / "assets",
            suffixes=IMAGE_SUFFIXES,
            on_before_leave=self.confirm_close,
            on_save=self.save,
            on_save_as=self.save_as,
            on_load=self.load_interactive,
            on_choose_token_image=self.choose_token_image,
            is_dm_version=looks_like_dm_version,
            camera=self.camera,
            on_toggle_player_fullscreen=self.toggle_player_fullscreen,
            can_player_fullscreen=self.can_player_fullscreen,
            display_profiles=self.profiles,
            on_display_preview=self.apply_display,
            on_display_save=self.save_display,
            on_backup=self.backup,
            on_save_template=self.save_template,
            template_entries=self.library_entries,
            library_problem=lambda: self.library_error,
            on_insert_template=self.insert_template,
            on_manage_library=self.manage_library,
            light_templates=lambda: self.light_library_file.content.templates(),
            light_library_problem=lambda: self.light_library_file.error,
            on_save_light_template=self.save_light_template,
            on_manage_light_library=self.manage_light_library,
        )
        # Starthinweis nennt beide Bibliotheken (M1 der Prüfung des Plans 34)
        hints = [
            h
            for h in (
                self._profile_hint,
                backup_hint(self.backup_target),
                self.library_error,
                self.light_library_file.error,
            )
            if h
        ]
        if hints:
            self.dm_window.statusBar().showMessage("  ".join(hints), 15000)
        self.player_window = PlayerWindow(self.player_renderer)
        self.player_window.on_viewport_size = self.camera.set_view_size
        self.camera.subscribe(self._apply_camera)
        self._autosaved_revision = self.scene.revision
        # Lebenszyklus der automatischen Sicherung (Plan 40b, E-155):
        # - verworfene Sicherung eines laufenden Wechsels (erst nach Gelingen gelöscht)
        # - Datei, aus der die aktuelle Szene geladen wurde (wird nie als verworfen gelöscht)
        # - Schutz der ungespeicherten Sicherung nach gescheitertem Wiederherstellen beim
        #   Start: bis Programmende kein Schreiben und kein Löschen dieser Datei
        self._discarded: Path | None = None
        self._switching = False
        self._loaded_from: Path | None = None
        self._unsaved_backup_protected = False
        self.autosave_timer = QTimer()
        self.autosave_timer.setInterval(AUTOSAVE_INTERVAL_MS)
        self.autosave_timer.timeout.connect(self.autosave_tick)
        self._update_title()
        self._watch_screens()

    # --- Aufbau ---

    @staticmethod
    def _new_scene(pixmap: QPixmap) -> Scene:
        scene = Scene(pixmap.width(), pixmap.height())  # startet zugedeckt (E-040)
        scene.release_to_players()  # neue Karte: ausdrücklich freigeben, Fog deckt ohnehin alles
        return scene

    def _build(self, scene: Scene, pixmap: QPixmap) -> tuple[Scene, DmRenderer, PlayerRenderer]:
        # Sicht (E-075): Rechenfunktion mit Zwischenspeicher, gebunden an genau diese Szene
        scene.set_vision_provider(vision_provider(scene))
        dm_renderer = DmRenderer(scene, pixmap)
        player_renderer = PlayerRenderer(pixmap, self.player_display())

        # Einziger Weg zum Spielerfenster. Gebunden an genau diese Szene und diesen
        # Renderer: Eine alte Szene erreicht nach einem Wechsel nichts mehr.
        def update_player() -> None:
            # Im Zweifel zu bei jedem Fehler, auch wenn schon der Snapshot scheitert, etwa
            # bei vollem Speicher (Mittel der Prüfung nach dem Bau zu 43)
            try:
                snapshot = project(scene)
            except BaseException:
                player_renderer.cover_after_error()
                raise
            player_renderer.apply(snapshot)

        scene.subscribe(update_player)

        # Grid-Änderung begrenzt die Spieler-Kamera neu. Gebunden an genau diese Szene (P7)
        def grid_changed() -> None:
            if getattr(self, "scene", None) is not scene or not hasattr(self, "camera"):
                return
            first_grid = self.camera.cell_size is None and scene.grid is not None
            self.camera.set_cell_size(scene.grid.cell_size if scene.grid else None)
            cells = self.profiles.current.default_cells
            if first_grid and cells:
                # Erste Kalibrierung: nur die Spieler springen auf den Standard-Zoom,
                # das DM-Fenster bleibt (E-054, Prüfbefund P2). Bei "ganze Karte"
                # bleibt der Ausschnitt, wie er ist.
                self.camera.show_default(cells)

        scene.subscribe(grid_changed)
        scene.subscribe(lambda: self._update_title() if self.scene is scene else None)
        update_player()
        return scene, dm_renderer, player_renderer

    def _attach(self, scene: Scene, pixmap: QPixmap, map_path: Path, name: str | None) -> None:
        scene, dm_renderer, player_renderer = self._build(scene, pixmap)
        self.scene, self.dm_renderer, self.player_renderer = scene, dm_renderer, player_renderer
        self.map_path = map_path
        self.scene_name = name
        self._autosaved_revision = scene.revision
        # Neue Szene: keine Quelle des Ladens, _load_file setzt sie danach (H1 der Prüfung
        # nach dem Bau 40b: sonst schützte eine alte Quelle die verworfene Sicherung)
        self._loaded_from = None
        old_player = self.player_window.renderer
        self.player_window.set_renderer(player_renderer)
        if old_player is not player_renderer:
            old_player.dispose()  # Taktgeber der Überblendung stoppen (M7 zu 25c)
        self.dm_window.set_renderer(dm_renderer)
        # Neue Karte: Spieler sehen die ganze Karte, Rahmen in der neuen DM-Szene (P7)
        self.camera.reset(
            scene.map_width, scene.map_height, scene.grid.cell_size if scene.grid else None
        )
        self._apply_camera()
        self._update_title()
        self.fit_maps()

    def _update_title(self) -> None:
        if hasattr(self, "dm_window"):
            self.dm_window.show_scene_state(self.scene_name, self.scene.has_unsaved_changes)

    # --- Karte wechseln (K1) ---

    def open_map(self, map_path: Path) -> None:
        """Kartenwechsel. Neue Szene, vollständig zugedeckt. Bei Fehler bleibt die alte."""
        pixmap = load_pixmap(map_path)
        self._attach(self._new_scene(pixmap), pixmap, map_path, None)

    def open_map_requested(self, map_path: Path) -> None:
        """ "Karte öffnen" im DM-Fenster: Abfrage bei ungespeicherten Änderungen und Wechsel
        als ein Vorgang (Plan 40b, E-155)."""
        self._switch(lambda: self.open_map_interactive(map_path))

    def open_map_interactive(self, map_path: Path) -> None:
        """Karte öffnen (K1), ohne Abfrage. Gibt es gespeicherte Szenen zur Karte, werden sie
        angeboten (K7)."""
        names = scenes_for_map(self.scenes_dir, self.base_dir, map_path)
        if names:
            choice = self.dm_window.ask_scene_for_map(names)
            if choice is None:
                return  # Abbrechen: Karte nicht öffnen
            if choice != NEW_SCENE:
                try:
                    self.load(choice)
                except ValueError as error:
                    self.dm_window.show_error("Szene laden", str(error))
                return
        try:
            self.open_map(map_path)
        except ValueError as error:
            self.dm_window.show_error("Karte öffnen", str(error))
            return
        self.ask_ambient_light_for_new_scene()  # neue Szene bleibt (E-110, M-d)

    def offer_start_choices(self) -> None:
        """Programmstart: zuerst die Sicherung einer ungespeicherten Szene, sonst
        gespeicherte Szenen zur Startkarte (nie zwei Angebote hintereinander). Bleibt die
        neue Szene, fragt das Tool nach der Grundhelligkeit (F5, E-110, Prüfbefunde H-a,
        M-d zu Plan 31): auch ohne gespeicherte Szenen, nach abgelehnter oder gescheiterter
        Wiederherstellung, bei Abbrechen, "Neue Szene" und gescheitertem Laden."""
        if self.offer_unsaved_restore():
            return
        names = scenes_for_map(self.scenes_dir, self.base_dir, self.map_path)
        if names:
            choice = self.dm_window.ask_scene_for_map(names)
            if choice:  # None (Abbrechen) und NEW_SCENE behalten die neue Szene
                try:
                    self.load(choice)
                    return
                except ValueError as error:
                    self.dm_window.show_error("Szene laden", str(error))
        self.ask_ambient_light_for_new_scene()

    def ask_ambient_light_for_new_scene(self) -> None:
        """Grundhelligkeit und Fuß pro Feld einer neuen Szene abfragen (F5, E-113), ein
        Dialog. Abbrechen und Esc heißen hell und 5 Fuß (N1, M6 zu Plan 31b). Die frische
        Karte gilt danach nicht als ungespeichert (M2, H-a): erst beide Werte setzen, dann
        Stand als gespeichert markieren und den Autosave-Zähler nachziehen."""
        level, feet = self.dm_window.ask_scene_settings()
        self.scene.set_ambient_light(level if level in LIGHT_LEVELS else LIGHT_BRIGHT)
        self.scene.set_feet_per_cell(feet if valid_feet_per_cell(feet) else DEFAULT_FEET_PER_CELL)
        self.scene.mark_saved()
        self._autosaved_revision = self.scene.revision
        self.dm_window.refresh_actions()
        self.dm_window.hint_unlimited_sight()  # M1 nach dem Bau (E-114)

    # --- Token-Bilder (T1, E-048) ---

    def token_images_dir(self) -> Path:
        folder = self.base_dir / "assets" / "tokens"
        return folder if folder.is_dir() else self.base_dir / "assets"

    def choose_token_image(self, token_id: str) -> None:
        path = self.dm_window.ask_token_image(self.token_images_dir())
        if path is None:
            return
        try:
            data = path.read_bytes()
        except OSError as error:
            self.dm_window.show_error("Token-Bild", f"Datei nicht lesbar: {error}")
            return
        if decode_image(data) is None:  # Bildprüfung auf der Qt-Seite (Prüfung M1)
            self.dm_window.show_error("Token-Bild", f"{path.name} ist kein lesbares Bild.")
            return
        # Nicht durch Verknüpfungen auflösen (E-168): assets kann nach OneDrive zeigen
        self.scene.set_token_image(token_id, plain_absolute(path).as_posix(), data)
        if project_relative(path, self.base_dir) is None:
            # Bilder außerhalb des Repos fallen aus dem Backup (Prüfung N5, Q-16)
            self.dm_window.statusBar().showMessage(
                "Hinweis: Das Bild liegt außerhalb von C:\\dnd-tool und ist nicht im Backup. "
                "Besser nach assets\\tokens kopieren.",
                8000,
            )

    # --- Token-Bibliothek (T4, Einheit 30) ---

    # Bisherige Namen als Weiterleitung an den Baustein: Die T4-Tests laufen unverändert
    # (H1 der zweiten Prüfung des Plans 34)
    @property
    def library(self) -> TokenLibrary:
        return self.token_library_file.content

    @property
    def library_error(self) -> str | None:
        return self.token_library_file.error

    @property
    def library_path(self) -> Path:
        return self.token_library_file.path

    def _write_library(self, new: TokenLibrary | None = None) -> str | None:
        """Neuen Stand der Bibliothek schreiben und erst nach Erfolg übernehmen (H1 und M3
        nach 30, Ablauf in ``LibraryFile.write``). Fehlertext oder None."""
        return self.token_library_file.write(new)

    def _library_copy(self) -> TokenLibrary:
        return TokenLibrary(self.library.templates())

    def library_entries(self) -> list[tuple[str, bool]]:
        """Name und Sichtbarkeit je Vorlage für das Menü (M1 nach 30)."""
        return [(t.name, t.visible_to_players) for t in self.library.templates()]

    def save_template(self, token_id: str) -> None:
        if self.library_error is not None:
            self.dm_window.show_error("Token-Bibliothek", self.library_error)
            return
        token = self.scene.tokens[token_id]
        color_name = next((n for n, c in TOKEN_COLORS.items() if c == token.color), "Token")
        name = self.dm_window.ask_template_name(f"{color_name} {TOKEN_SIZES[token.size_cells]}")
        if name is None:
            return
        try:
            template = template_from_token(name, token)
        except ValueError as error:
            self.dm_window.show_error("Token-Bibliothek", str(error))
            return
        if template.name in self.library and not self.dm_window.confirm_replace_template(
            self.library.get(template.name).name
        ):
            return
        new = self._library_copy()
        new.put(template)
        problem = self._write_library(new)
        if problem:
            self.dm_window.show_error("Token-Bibliothek", problem)
            return
        state = "für Spieler sichtbar" if template.visible_to_players else "versteckt"
        message = f"Vorlage „{template.name}“ gespeichert, wird {state} eingesetzt."
        if template.image_path is not None and not self._inside_project(template.image_path):
            # wie bei "Bild wählen" (Prüfbefund N3 nach 30)
            message += " Hinweis: Das Bild liegt außerhalb von C:\\dnd-tool, nicht im Backup."
        self.dm_window.statusBar().showMessage(message, 8000)

    def _inside_project(self, path: str) -> bool:
        return project_relative(Path(path), self.base_dir) is not None

    def insert_template(self, name: str, x: float, y: float) -> None:
        """Token aus einer Vorlage anlegen. Fehlt das Bild, Farbkreis mit Hinweis."""
        template = self.library.get(name)
        data = None
        message = f"Token aus „{template.name}“ angelegt."
        if template.image_path is not None:
            try:
                data = Path(template.image_path).read_bytes()
            except OSError:
                message += " Bild nicht gefunden, das Token wird als Farbkreis gezeigt."
            else:
                if template.image_sha256 and hashlib.sha256(data).hexdigest() != (
                    template.image_sha256
                ):
                    message += " Hinweis: Das Bild wurde seit dem Speichern geändert."
        self.scene.create_from_template(x, y, template, data)
        self.dm_window.statusBar().showMessage(message, 6000)

    def rename_template(self, old: str, new: str) -> str | None:
        if self.library_error is not None:  # gesperrt: nichts ändern, nichts schreiben
            return self.library_error
        changed = self._library_copy()
        try:
            changed.rename(old, new)
        except ValueError as error:
            return str(error)
        return self._write_library(changed)

    def remove_template(self, name: str) -> str | None:
        if self.library_error is not None:
            return self.library_error
        changed = self._library_copy()
        changed.remove(name)
        return self._write_library(changed)

    def manage_library(self) -> None:
        if self.library_error is not None:
            self.dm_window.show_error("Token-Bibliothek", self.library_error)
            return
        # Namen immer vom aktuellen Stand holen: _write_library ersetzt das Objekt
        self.dm_window.manage_library(
            lambda: self.library.names(), self.rename_template, self.remove_template
        )

    # --- Lichtbibliothek (F6, Einheit 34b, E-123 bis E-125) ---
    # Vorlagen sind nur Voreinstellungen: Nichts hier ändert ein gesetztes Licht (E-123)

    @property
    def light_library(self) -> LightLibrary:
        return self.light_library_file.content

    def _light_library_copy(self) -> LightLibrary:
        return LightLibrary(self.light_library.templates())

    def save_light_template(self, light_id: str) -> None:
        """Gesetztes Licht als Vorlage speichern: Art und aktuelle Werte, Name abgefragt.
        Ein vorhandener Name fragt vor dem Ersetzen."""
        problem = self.light_library_file.error
        if problem is not None:
            self.dm_window.show_error("Lichtbibliothek", problem)
            return
        light = self.scene.lights[light_id]
        name = self.dm_window.ask_light_template_name(suggested_name(light))
        if name is None:
            return
        try:
            template = template_from_light(name, light)
        except ValueError as error:
            self.dm_window.show_error("Lichtbibliothek", str(error))
            return
        library = self.light_library
        if template.name in library and not self.dm_window.confirm_replace_light_template(
            library.get(template.name).name
        ):
            return
        new = self._light_library_copy()
        new.put(template)
        problem = self.light_library_file.write(new)
        if problem:
            self.dm_window.show_error("Lichtbibliothek", problem)
            return
        self.dm_window.statusBar().showMessage(f"Lichtvorlage „{template.name}“ gespeichert.", 6000)

    def put_light_template(self, old: str | None, values: tuple[str, str, int, int]) -> str | None:
        """Vorlage anlegen (``old`` None) oder ändern (Name, Art, Werte). Fehlertext oder
        None. Ein vergebener Name wird hier nicht ersetzt, sondern gemeldet."""
        problem = self.light_library_file.error
        if problem is not None:
            return problem
        raw_name, kind, bright, dim = values
        changed = self._light_library_copy()
        if old is not None and old not in changed:
            return _missing_light_template(old)  # N5 der Prüfung nach dem Bau 34
        try:
            template = LightTemplate(clean_name(raw_name), kind, bright, dim)
            taken = template.name in changed and (
                old is None or template.name.lower() != old.lower()  # E-164
            )
            if taken:
                return f"Eine Lichtvorlage „{template.name}“ gibt es schon."
            if old is not None:
                changed.remove(old)
            changed.put(template)
        except ValueError as error:
            return str(error)
        return self.light_library_file.write(changed)

    def remove_light_template(self, name: str) -> str | None:
        problem = self.light_library_file.error
        if problem is not None:
            return problem
        changed = self._light_library_copy()
        if name not in changed:
            return _missing_light_template(name)
        changed.remove(name)
        return self.light_library_file.write(changed)

    def manage_light_library(self) -> None:
        problem = self.light_library_file.error
        if problem is not None:
            self.dm_window.show_error("Lichtbibliothek", problem)
            return
        # Vorlagen immer vom aktuellen Stand holen: write ersetzt das Objekt
        self.dm_window.manage_light_library(
            lambda: self.light_library.templates(),
            self.put_light_template,
            self.remove_light_template,
        )

    # --- Ungespeicherte Änderungen (Prüfung H2) ---

    def _ask_leave(self) -> UnsavedChoice | None:
        """Darf die aktuelle Szene verlassen werden? None: nein (Abbrechen oder Speichern
        gescheitert). DISCARD: ja, Änderungen verwerfen. SAVE: ja (gespeichert oder nichts
        Ungespeichertes)."""
        if not self.scene.has_unsaved_changes:
            return UnsavedChoice.SAVE
        choice = self.dm_window.ask_unsaved()
        if choice is UnsavedChoice.SAVE:
            return choice if self.save() else None
        if choice is UnsavedChoice.DISCARD:
            return choice
        return None

    def _own_autosave(self) -> Path | None:
        """Sicherung der aktuellen Szene, die verworfen werden darf. None für die geschützte
        Sicherung einer ungespeicherten Szene (E-155)."""
        if self.scene_name is None and self._unsaved_backup_protected:
            return None
        return autosave_file(self.scenes_dir, self.scene_name)

    def _switch(self, action: Callable[[], None]) -> None:
        """Ein Szenenwechsel (Karte öffnen, Laden) mit Abfrage bei Änderungen (Plan 40b,
        E-155). Bei "Verwerfen" pausiert der Takt, damit der verworfene Stand nicht neu
        gesichert wird. Am Ende jedes Wechsels, auch nach einer Ausnahme: Hat sich die Szene
        geändert, wird die verworfene Sicherung gelöscht (nie die Quelle des Ladens), sonst
        bleibt sie. Der Takt läuft danach wieder, wenn er vorher lief."""
        if self._switching:
            return  # kein zweiter Wechsel mitten im ersten (N2)
        choice = self._ask_leave()
        if choice is None:
            return
        old = self.scene
        timer_was_active = self.autosave_timer.isActive()
        self._switching = True
        if choice is UnsavedChoice.DISCARD:
            self._discarded = self._own_autosave()
            self.autosave_timer.stop()
        try:
            action()
        finally:
            discarded, self._discarded = self._discarded, None
            self._switching = False
            if (
                discarded is not None
                and self.scene is not old
                and not _same_file(discarded, self._loaded_from)
            ):
                remove_file(discarded)
            if timer_was_active and not self.autosave_timer.isActive():
                self.autosave_timer.start()

    def confirm_close(self) -> bool:
        """Schließen (K7): True, wenn das Programm enden darf. Bei "Verwerfen" endet der Takt
        und die Sicherung wird sofort gelöscht, noch vor der Frage nach der Sicherung des
        Projekts (M1 der Prüfung des Plans 40b): der verworfene Stand gehört nicht ins ZIP."""
        if self._switching:
            return False  # nicht mitten in einem Wechsel schließen (N3 nach dem Bau 40b)
        choice = self._ask_leave()
        if choice is None:
            return False
        if choice is UnsavedChoice.DISCARD:
            self.autosave_timer.stop()
            own = self._own_autosave()
            if own is not None:
                remove_file(own)
        return True

    # --- Autosave (K7, E-043) ---

    def autosave_tick(self) -> None:
        """Schreibt nur, wenn sich seit dem letzten Autosave etwas geändert hat.
        Fehler erscheinen in der Statuszeile, nie als Dialog mitten im Spiel."""
        self.dm_renderer.finish_glide()  # nur Endpositionen speichern (Nachtrag T5)
        scene = self.scene
        if not scene.has_unsaved_changes or scene.revision == self._autosaved_revision:
            return
        if self.scene_name is None and self._unsaved_backup_protected:
            return  # geschützte Sicherung nie überschreiben (E-155), Hinweis steht fest
        try:
            save_scene(
                scene,
                self.map_path,
                autosave_file(self.scenes_dir, self.scene_name),
                self.base_dir,
            )
        except ValueError as error:
            self.dm_window.statusBar().showMessage(
                f"Automatische Sicherung fehlgeschlagen, neuer Versuch in 30 s: {error}"
            )
            return
        self._autosaved_revision = scene.revision

    # --- Speichern (K7) ---

    def _write(self, name: str) -> bool:
        self.dm_renderer.finish_glide()  # nur Endpositionen speichern (Nachtrag T5)
        try:
            save_scene(self.scene, self.map_path, scene_file(self.scenes_dir, name), self.base_dir)
        except ValueError as error:
            self.dm_window.show_error("Speichern", str(error))
            return False
        self.scene.mark_saved()
        # Sicherungen sind jetzt überholt: die der Szene und die ohne Namen
        remove_file(autosave_file(self.scenes_dir, name))
        if self.scene_name is None and not self._unsaved_backup_protected:
            remove_file(autosave_file(self.scenes_dir, None))  # geschützte bleibt (E-155)
        self.scene_name = name
        self._update_title()
        self.dm_window.statusBar().showMessage(f"Szene „{name}“ gespeichert.", 5000)
        return True

    def save(self) -> bool:
        if self.scene_name is None:
            return self.save_as()
        return self._write(self.scene_name)

    def save_as(self) -> bool:
        suggestion = self.scene_name or self.map_path.stem
        while True:
            name = self.dm_window.ask_scene_name(suggestion)
            if name is None:
                return False
            try:
                file = scene_file(self.scenes_dir, name)
            except ValueError as error:
                self.dm_window.show_error("Speichern unter", str(error))
                suggestion = name
                continue
            name = file.parent.name
            break
        if file.exists() and name != self.scene_name and not self.dm_window.confirm_overwrite(name):
            return False
        return self._write(name)

    # --- Laden (K7, E-042) ---

    def load_interactive(self) -> None:
        names = list_scenes(self.scenes_dir)
        if not names:
            self.dm_window.show_error("Szene laden", "Es gibt noch keine gespeicherten Szenen.")
            return
        name = self.dm_window.choose_scene(names)
        if name is None:
            return

        def load_reporting() -> None:
            try:
                self.load(name)
            except ValueError as error:
                self.dm_window.show_error("Szene laden", str(error))

        self._switch(load_reporting)

    def load(self, name: str) -> None:
        """Lädt eine Szene. Spielerfenster bleibt gesperrt bis "Szene zeigen" (E-042).

        Ist die automatische Sicherung neuer als die Speicherung, fragt das Tool nach.
        """
        file = scene_file(self.scenes_dir, name)
        backup = autosave_file(self.scenes_dir, name)
        if _same_file(backup, self._discarded):
            # Eben verworfen (H1 der Prüfung des Plans 40): nicht anbieten, gespeicherten
            # Stand laden. Gelöscht wird sie am Ende des Wechsels
            self._load_file(file, name, restored=False)
            return
        if backup.is_file() and (
            not file.is_file() or backup.stat().st_mtime > file.stat().st_mtime
        ):
            if self.dm_window.ask_restore(_time_of(backup), name):
                self._load_file(backup, name, restored=True)
                return
            # Abgelehnte Sicherung erst nach erfolgreichem Laden löschen (M6, E-065):
            # Scheitert das Laden, ist sie vielleicht die einzige gute Fassung.
            self._load_file(file, name, restored=False)
            remove_file(backup)
            return
        self._load_file(file, name, restored=False)

    def offer_unsaved_restore(self) -> bool:
        """Programmstart: Gibt es eine Sicherung einer Szene ohne Namen? (Variante a)
        Rückgabe True, wenn sie wiederhergestellt wurde."""
        backup = autosave_file(self.scenes_dir, None)
        if not backup.is_file():
            return False
        # Schutz vor dem Versuch, aufgehoben erst nach Erfolg oder ausdrücklichem Nein: so
        # schützt er auch bei unerwarteten Fehlern (M1 der Prüfung nach dem Bau 40b, E-155)
        self._unsaved_backup_protected = True
        try:
            if not self.dm_window.ask_restore(_time_of(backup), None):
                self._unsaved_backup_protected = False
                remove_file(backup)
                return False
            self._load_file(backup, None, restored=True)
            self._unsaved_backup_protected = False
            return True
        except ValueError as error:
            # Die Datei bleibt bis Programmende geschützt, ungespeicherte Szenen werden so
            # lange nicht automatisch gesichert (H2 der Prüfung des Plans 40, E-155)
            self.dm_window.show_error(
                "Automatische Sicherung",
                f"{error}\n\nDie Sicherung bleibt erhalten und wird beim nächsten Start wieder "
                "angeboten. „Nein“ verwirft sie dann. Bis dahin werden ungespeicherte Szenen "
                "nicht automatisch gesichert, bitte „Speichern unter“.",
            )
            return False
        finally:
            if self._unsaved_backup_protected:
                self.dm_window.set_backup_warning(UNSAVED_BACKUP_PROTECTED)

    def _load_file(self, file: Path, name: str | None, restored: bool) -> None:
        loaded = load_scene(file, self.base_dir)
        scene = loaded.scene
        map_path = loaded.map_path
        moved = False
        if not map_path.is_file():
            new_path = self.dm_window.ask_map_location(map_path.name)
            if new_path is None:
                raise ValueError(f"Karte nicht gefunden: {map_path}. Laden abgebrochen.")
            if not self.dm_window.confirm_map_file(new_path):  # Warnung DM-Fassung (K1)
                raise ValueError("Laden abgebrochen.")
            map_path, moved = new_path, True
        pixmap = load_pixmap(map_path)
        if (pixmap.width(), pixmap.height()) != (scene.map_width, scene.map_height):
            raise ValueError(
                f"Die Karte hat {pixmap.width()} × {pixmap.height()} px, gespeichert waren "
                f"{scene.map_width} × {scene.map_height} px. Laden abgebrochen."
            )
        warnings = list(loaded.warnings)  # z. B. kaputte Fog-Maske (E-045)
        for token in scene.tokens.values():  # Bildprüfung auf der Qt-Seite (M1)
            data = scene.image_data(token)
            if data is not None and decode_image(data) is None:
                warnings.append(
                    f"Token-Bild {Path(token.image_path or '').name} ist kein lesbares "
                    "Bild. Das Token wird als Farbkreis gezeigt."
                )
        if loaded.map_file_size is not None and map_path.stat().st_size != loaded.map_file_size:
            warnings.append(
                "Die Kartendatei hat eine andere Größe als beim Speichern. "
                "Ist es noch dieselbe Karte?"
            )
        if restored:
            scene.mark_unsaved()  # Sicherung ist kein gespeicherter Stand
        self._attach(scene, pixmap, map_path, name)
        self._loaded_from = file  # Quelle des Ladens, nie als verworfen löschen (H1)
        if restored:
            # Die Sicherung bleibt gültig, bis gespeichert oder verworfen wird
            self._autosaved_revision = scene.revision
        unconfirmed = False
        if not scene.feet_per_cell_known:
            # Datei ohne Fuß pro Feld (vor 31b oder von einem älteren Stand gespeichert):
            # nachfragen, mit Grundhelligkeit (M4 nach dem Bau). Die Szene gilt danach als
            # geändert (H1 zu Plan 31b, E-113). Abbrechen lässt den Wert unbestätigt, das
            # nächste Laden fragt wieder (M3 nach dem Bau, E-114)
            answer = self.dm_window.ask_load_settings(scene.ambient_light)
            if answer is None:
                unconfirmed = True
            else:
                level, feet = answer
                scene.set_ambient_light(level if level in LIGHT_LEVELS else scene.ambient_light)
                scene.set_feet_per_cell(
                    feet if valid_feet_per_cell(feet) else DEFAULT_FEET_PER_CELL
                )
            self.dm_window.refresh_actions()
        if scene.grid is not None:
            self.dm_renderer.set_grid_visible(True)
            self.dm_window.refresh_actions()
        text = (
            "Automatische Sicherung wiederhergestellt" if restored else "Szene geladen"
        ) + ", für Spieler gesperrt. Prüfen, dann „Szene zeigen“."
        if moved:
            text += " Neuer Kartenort wird beim nächsten Speichern übernommen."
        if unconfirmed:
            text += " Fuß pro Feld noch offen (Knopf „Feld“)."
        # Hinweis auf unbegrenzte Sicht an die Ladezeile angehängt (M1 nach dem Bau, E-114)
        if not self.dm_window.hint_unlimited_sight(prefix=text):
            self.dm_window.statusBar().showMessage(text)
        if warnings:
            self.dm_window.show_warning("Szene laden", "\n\n".join(warnings))

    # --- Fenster ---

    def show(self, app: QGuiApplication) -> bool:
        """Zeigt beide Fenster. Rückgabe True, wenn das Spielerfenster im Vollbild ist."""
        available = app.primaryScreen().availableGeometry()
        self.dm_window.resize(
            int(available.width() * DM_WINDOW_FRACTION),
            int(available.height() * DM_WINDOW_FRACTION),
        )
        self.dm_window.show()
        fullscreen = self.player_window.show_on(app)
        # Einpassen erst, wenn die Fenster ihre endgültige Größe haben
        QTimer.singleShot(0, self.fit_maps)
        self.autosave_timer.start()
        return fullscreen

    # --- Zentraler Fehlerfang (B4, E-157, E-166) ---

    def install_error_report(self) -> ErrorReporter:
        """Fehler aus Klicks, Tasten, Takten und Listenern erscheinen im DM-Fenster und in
        protokoll/fehler.log. Rückbau mit ``uninstall_error_report``. Ein zweiter Aufruf
        gibt den eingebauten Fehlerfang zurück (N5 der Prüfung zu 52a)."""
        reporter = getattr(self, "error_reporter", None)
        if reporter is not None:
            return reporter
        reporter = ErrorReporter(
            self.dm_window, self.base_dir / LOG_DIR_NAME, self.dm_window.set_error_count
        )
        reporter.install()
        scene_module.error_sink = reporter.report
        self.error_reporter = reporter
        return reporter

    def uninstall_error_report(self) -> None:
        reporter = getattr(self, "error_reporter", None)
        if reporter is None:
            return
        reporter.uninstall()
        if scene_module.error_sink == reporter.report:
            scene_module.error_sink = None
        self.error_reporter = None

    def fit_maps(self) -> None:
        """DM-Fenster einpassen, Spieler auf den Standard-Zoom (ohne Grid ganze Karte)."""
        self.dm_window.fit_map()
        self.camera.show_default(self.profiles.current.default_cells)
        self._apply_camera()

    # --- Sicherung (S1) ---

    def backup(self) -> str | None:
        """Sichert den Projektordner. Rückgabe: Fehlertext oder None."""
        if self.backup_target is None:
            return "OneDrive ist nicht eingerichtet, keine Sicherung möglich."
        self.dm_renderer.finish_glide()
        try:
            create_backup(self.base_dir, self.backup_target)
        except (OSError, ValueError) as error:  # ValueError z. B. aus zipfile (B-07)
            return f"Sicherung fehlgeschlagen: {error}"
        return None

    # --- Anzeige-Profile (B3) ---

    def player_display(self) -> PlayerDisplay:
        """Überträgt das aktive Profil in den Wertetyp des Spielerfensters (E-054)."""
        s = self.profiles.current
        return PlayerDisplay(
            brightness=s.brightness,
            contrast=s.contrast,
            fog_rgb=s.fog_rgb,
            grid_rgb=s.grid_rgb,
            grid_width=s.grid_width,
            token_scale=s.token_scale,
            explored_dim=s.explored_dim,
            fade_ms=s.fade_ms,
        )

    def apply_display(self, profiles: DisplayProfiles) -> None:
        """Vorschau aus dem Dialog: wirkt sofort, speichert nichts."""
        self.profiles = profiles
        self.player_window.set_display(self.player_display())

    def save_display(self, profiles: DisplayProfiles) -> bool:
        self.apply_display(profiles)
        try:
            save_profiles(self.profile_path, profiles)
        except (OSError, ValueError) as error:  # atomic_write_text meldet ValueError (B-02)
            self.dm_window.show_error("Anzeige speichern", f"Nicht gespeichert: {error}")
            return False
        return True

    # --- Spieler-Kamera (B2) und Vollbild (B1) ---

    def _apply_camera(self) -> None:
        """Einziger Weg Kamera -> Spielerfenster und Rahmen. Ohne gemeldete Größe kein
        Rahmen (Prüfbefund P2)."""
        region = self.camera.visible()
        self.dm_renderer.set_player_frame(region)
        if region is not None:
            self.player_window.show_region(*region)

    def _watch_screens(self) -> None:
        """Beamer abgezogen oder angesteckt (B-15 der Analyse 2). Über eine schwache
        Referenz: Die Signale gehören der QApplication und überleben diese App."""
        app = QGuiApplication.instance()
        if app is None:
            return
        me = weakref.ref(self)

        def removed(screen: QScreen) -> None:
            target = me()
            if target is not None and shiboken6.isValid(target.player_window):
                target.on_screen_removed(screen)

        def added(_screen: QScreen) -> None:
            target = me()
            if target is not None and shiboken6.isValid(target.dm_window):
                target.dm_window.refresh_actions()

        app.screenRemoved.connect(removed)
        app.screenAdded.connect(added)

    def on_screen_removed(self, screen: QScreen) -> None:
        """Verschwindet der Bildschirm des Spielerfensters im Vollbild oder bleibt kein
        zweiter, wird es ein normales Fenster auf dem Hauptbildschirm. Sonst läge das
        Spielerbild im Vollbild über dem DM-Fenster. Zurück ins Vollbild nur per Knopf."""
        window = self.player_window
        app = QGuiApplication.instance()
        if window.isFullScreen() and app is not None:
            remaining = choose_player_screen(app)
            if window.screen() is screen or remaining is None or remaining is screen:
                window.leave_fullscreen()
                primary = app.primaryScreen()
                if window.windowHandle() is not None and primary is not None:
                    window.windowHandle().setScreen(primary)
                    window.move(primary.availableGeometry().topLeft())
                self.dm_window.statusBar().showMessage(PLAYER_SCREEN_LOST, 15000)
        self.dm_window.refresh_actions()

    def can_player_fullscreen(self) -> bool:
        app = QGuiApplication.instance()
        return app is not None and choose_player_screen(app) is not None

    def toggle_player_fullscreen(self) -> bool:
        """Vollbild auf dem zweiten Bildschirm ein oder aus (Nachtrag B1). Der Bildschirm
        wird bei jedem Klick neu gesucht, der Fokus bleibt beim DM-Fenster (P4)."""
        app = QGuiApplication.instance()
        if self.player_window.isFullScreen():
            self.player_window.leave_fullscreen()
        else:
            screen = choose_player_screen(app) if app is not None else None
            if screen is None:
                return False
            self.player_window.enter_fullscreen(screen)
        self.dm_window.activateWindow()
        self.dm_window.raise_()
        return True


def start_app(
    args: list[str],
    ask_map: Callable[[], Path | None],
    confirm_dm: Callable[[str], bool],
    show_error: Callable[[str], None],
) -> App | None:
    """Startkarte bestimmen und App bauen. None, wenn der DM den Start abbricht.

    Mit Kartenpfad wird dieser genommen. Ohne Kartenpfad fragt ein Dateidialog
    (Entscheidung Emil, 2026-11-15). DM-Fassungen werden wie beim Öffnen gewarnt,
    unlesbare Dateien gemeldet, danach wird erneut gefragt.
    """
    given = Path(args[0]) if args else None
    while True:
        map_path = given if given is not None else ask_map()
        given = None
        if map_path is None:
            return None
        if looks_like_dm_version(map_path) and not confirm_dm(map_path.name):
            continue
        try:
            return App(map_path)
        except ValueError as error:
            show_error(str(error))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    qt_app = QApplication.instance() or QApplication(sys.argv)
    app = start_app(
        args,
        ask_map=lambda: ask_start_map(default_assets_dir(), IMAGE_SUFFIXES),
        confirm_dm=lambda name: ask_open_dm_version(None, name),
        show_error=show_start_error,
    )
    if app is None:
        return 0  # Start abgebrochen, kein Absturz
    app.install_error_report()
    try:
        app.show(qt_app)
        QTimer.singleShot(0, app.offer_start_choices)
        return qt_app.exec()
    finally:
        app.uninstall_error_report()


def _same_file(a: Path | None, b: Path | None) -> bool:
    """Gleicher Pfad unter Windows, ohne Groß- und Kleinschreibung (N1 der Prüfung 40b)."""
    if a is None or b is None:
        return False
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def _time_of(file: Path) -> str:
    return datetime.fromtimestamp(file.stat().st_mtime).strftime("%d.%m. %H:%M")
