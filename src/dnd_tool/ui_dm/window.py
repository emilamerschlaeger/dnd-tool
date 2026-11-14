"""DM-Fenster: Karte mit Werkzeugleiste. Schließen beendet die Anwendung."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QAction,
    QActionGroup,
    QCloseEvent,
    QContextMenuEvent,
    QKeyEvent,
    QMouseEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QInputDialog,
    QMainWindow,
    QMenu,
    QMessageBox,
)

from dnd_tool.core.grid import Calibration, grid_from_corners
from dnd_tool.core.scene import TOKEN_COLORS, TOKEN_SIZES
from dnd_tool.ui_common.camera_view import CameraView
from dnd_tool.ui_dm.renderer import DmRenderer, DmTokenItem

# Ab diesem Zoom sind 2 px Zittern auf dem Bildschirm nur 0,5 px auf der Karte.
# Grundlage der Akzeptanz von K3 (Entscheidung Emil, Variante A).
PRECISE_ZOOM = 4.0
ZOOM_HINT = "Hinweis: Für genaue Ecken auf mindestens 400 % zoomen."


class DmView(CameraView):
    """Kamera des DM. Taste H schaltet die Sichtbarkeit markierter Tokens (K6, vorläufig bis B2)."""

    def __init__(
        self,
        renderer: DmRenderer,
        on_toggle: Callable[[], None],
        on_delete: Callable[[], None] = lambda: None,
        on_context: Callable[[float, float, str | None, QContextMenuEvent], None] | None = None,
    ) -> None:
        super().__init__(renderer.scene, "DM")
        self._on_toggle = on_toggle
        self._on_delete = on_delete
        self._on_context = on_context
        self._on_pick: Callable[[float, float], None] | None = None
        self._on_pick_cancel: Callable[[], None] | None = None

    # --- Punktwahl (z. B. Grid-Kalibrierung, K3) ---

    @property
    def picking(self) -> bool:
        return self._on_pick is not None

    def start_picking(
        self, on_pick: Callable[[float, float], None], on_cancel: Callable[[], None]
    ) -> None:
        """Linksklick liefert Kartenkoordinaten. Tokens sind solange nicht ziehbar."""
        self._on_pick = on_pick
        self._on_pick_cancel = on_cancel
        self.setInteractive(False)
        self.setDragMode(CameraView.DragMode.NoDrag)
        self.viewport().setCursor(Qt.CursorShape.CrossCursor)

    def stop_picking(self) -> None:
        self._on_pick = None
        self._on_pick_cancel = None
        self.setInteractive(True)
        self.setDragMode(CameraView.DragMode.ScrollHandDrag)
        self.viewport().unsetCursor()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt-Name)
        if self._on_pick is not None and event.button() == Qt.MouseButton.LeftButton:
            point = self.mapToScene(event.position().toPoint())
            self._on_pick(point.x(), point.y())
            return
        super().mousePressEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt-Name)
        if event.key() == Qt.Key.Key_Escape and self._on_pick_cancel is not None:
            cancel = self._on_pick_cancel
            self.stop_picking()
            cancel()
            return
        if event.key() == Qt.Key.Key_H and not self.picking:
            self._on_toggle()
            return
        if event.key() == Qt.Key.Key_Delete and not self.picking:
            self._on_delete()
            return
        super().keyPressEvent(event)

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:  # noqa: N802 (Qt-Name)
        """Rechtsklick: Menü für Token oder Karte (T3, T2)."""
        if self.picking or self._on_context is None:
            return
        point = self.mapToScene(event.pos())
        token_id = None
        for item in self.items(event.pos()):
            if isinstance(item, DmTokenItem):
                token_id = item.token_id
                break
        self._on_context(point.x(), point.y(), token_id, event)


def image_filter(suffixes: Iterable[str]) -> str:
    """Filter für den Dateidialog, z. B. ``Bilder (*.jpg *.png)``."""
    patterns = " ".join(f"*{s}" for s in sorted(suffixes))
    return f"Bilder ({patterns})"


class DmWindow(QMainWindow):
    """Hauptfenster des DM.

    ``on_open_map`` bekommt den im Dialog gewählten Pfad (K1). Was danach mit
    dem Spielerfenster passiert, entscheidet der Startpunkt, nicht ``ui_dm``.
    """

    def __init__(
        self,
        renderer: DmRenderer,
        on_open_map: Callable[[Path], None] | None = None,
        start_dir: Path | None = None,
        suffixes: Iterable[str] = (),
    ) -> None:
        super().__init__()
        self.setWindowTitle("DM")
        self.renderer = renderer
        self._on_open_map = on_open_map
        self._start_dir = start_dir
        self._filter = image_filter(suffixes) if suffixes else ""
        self.view = DmView(
            renderer, self.toggle_selected, self.delete_selected, self._show_context_menu
        )
        self.setCentralWidget(self.view)

        toolbar = self.addToolBar("Werkzeuge")
        toolbar.setMovable(False)
        self.action_open = QAction("Karte öffnen …", self)
        self.action_open.triggered.connect(self.choose_map)
        self.action_open.setEnabled(on_open_map is not None)
        self.action_toggle = QAction("Sichtbarkeit umschalten (H)", self)
        self.action_toggle.triggered.connect(self.toggle_selected)
        self.action_reveal = QAction("Alles aufdecken", self)
        self.action_reveal.triggered.connect(lambda: self.renderer.model.reveal_all())
        self.action_cover = QAction("Alles zudecken", self)
        self.action_cover.triggered.connect(lambda: self.renderer.model.cover_all())
        self.action_grid = QAction("Grid kalibrieren", self)
        self.action_grid.triggered.connect(self.start_calibration)
        # K4: zwei getrennte Schalter (Entscheidung Emil, Variante a)
        self.action_grid_dm = QAction("Grid DM", self)
        self.action_grid_dm.setCheckable(True)
        self.action_grid_dm.toggled.connect(lambda on: self.renderer.set_grid_visible(on))
        self.action_grid_player = QAction("Grid Spieler", self)
        self.action_grid_player.setCheckable(True)
        self.action_grid_player.toggled.connect(
            lambda on: self.renderer.model.set_player_grid_visible(on)
        )
        for action in (
            self.action_open,
            self.action_grid,
            self.action_grid_dm,
            self.action_grid_player,
            self.action_toggle,
            self.action_reveal,
            self.action_cover,
        ):
            toolbar.addAction(action)
        self._corners: list[tuple[float, float]] = []
        self._imprecise = False
        self.last_calibration: Calibration | None = None
        self._update_grid_actions()

    def _update_grid_actions(self) -> None:
        """Schalter nur nutzbar, wenn die Szene kalibriert ist. Zustand aus der Szene."""
        has_grid = self.renderer.model.grid is not None
        for action, checked in (
            (self.action_grid_dm, self.renderer.grid_shown),
            (self.action_grid_player, self.renderer.model.player_grid_visible),
        ):
            action.blockSignals(True)
            action.setChecked(checked)
            action.blockSignals(False)
            action.setEnabled(has_grid)

    def set_renderer(self, renderer: DmRenderer) -> None:
        """Neue Szene nach Kartenwechsel. Die Kamera wird danach neu eingepasst."""
        if self.view.picking:
            self.view.stop_picking()
            self._corners = []
            self.statusBar().clearMessage()
        self.renderer = renderer
        self.view.setScene(renderer.scene)
        self._update_grid_actions()

    # --- Grid-Kalibrierung (K3) ---

    def start_calibration(self) -> None:
        self._corners = []
        self._imprecise = False
        self.view.start_picking(self._on_corner, self._on_calibration_cancelled)
        self.statusBar().showMessage(
            "Grid: Klicke eine Rasterecke oben links. Tipp: vorher hineinzoomen, "
            "Ecken weit auseinander wählen. Esc bricht ab."
        )

    def _on_calibration_cancelled(self) -> None:
        self._corners = []
        self.statusBar().showMessage("Grid-Kalibrierung abgebrochen.", 5000)

    def _on_corner(self, x: float, y: float) -> None:
        self._corners.append((x, y))
        if self.view.zoom() < PRECISE_ZOOM:
            self._imprecise = True
        if len(self._corners) == 1:
            text = "Grid: Klicke eine Rasterecke unten rechts. Esc bricht ab."
            if self._imprecise:
                text += f" {ZOOM_HINT}"
            self.statusBar().showMessage(text)
            return
        self.view.stop_picking()
        a, b = self._corners
        self._corners = []
        cells_x = self.ask_cells_x()
        if cells_x is None:
            self._on_calibration_cancelled()
            return
        try:
            calibration = grid_from_corners(a, b, cells_x)
        except ValueError as error:
            self.statusBar().showMessage(f"Grid nicht gesetzt: {error}", 8000)
            return
        self.last_calibration = calibration
        self.renderer.model.set_grid(calibration.grid)
        # Nach dem Kalibrieren nur das DM-Grid einschalten, zur Kontrolle
        self.renderer.set_grid_visible(True)
        self._update_grid_actions()
        text = (
            f"Grid gesetzt: {calibration.grid.cell_size:.1f} px pro Feld, "
            f"{calibration.cells_x} × {calibration.cells_y} Felder zwischen den Ecken."
        )
        if calibration.is_suspicious:
            text += (
                f" Achtung: waagerecht und senkrecht weichen um "
                f"{calibration.deviation:.1%} ab. Ecken oder Feldzahl prüfen."
            )
        if self._imprecise:
            text += f" {ZOOM_HINT}"
        self.statusBar().showMessage(text)

    def ask_cells_x(self) -> int | None:
        value, ok = QInputDialog.getInt(
            self,
            "Grid kalibrieren",
            "Wie viele Felder liegen waagerecht zwischen den Ecken?",
            10,
            1,
            1000,
        )
        return value if ok else None

    def choose_map(self) -> None:
        if self._on_open_map is None:
            return
        start = str(self._start_dir) if self._start_dir else ""
        path, _ = QFileDialog.getOpenFileName(self, "Karte öffnen", start, self._filter)
        if not path:
            return  # Abbruch im Dialog: keine Abfrage
        if not self.confirm_leave_map():
            return
        self._on_open_map(Path(path))

    def confirm_leave_map(self) -> bool:
        """Sicherheitsabfrage vor dem Kartenwechsel (Nachtrag K1). Standard ist "Nein"."""
        answer = QMessageBox.question(
            self,
            "Karte wechseln",
            "Aktuelle Karte verlassen? Fog und Tokens gehen verloren.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return answer == QMessageBox.StandardButton.Yes

    def show_error(self, message: str) -> None:
        QMessageBox.warning(self, "Karte öffnen", message)

    # --- Tokens (T3, T2) ---

    def _show_context_menu(
        self, x: float, y: float, token_id: str | None, event: QContextMenuEvent
    ) -> None:
        menu = self.token_menu(token_id) if token_id else self.map_menu(x, y)
        menu.exec(event.globalPos())

    def map_menu(self, x: float, y: float) -> QMenu:
        """Rechtsklick auf die Karte: Token anlegen (nur mit Grid, T2)."""
        menu = QMenu(self)
        if self.renderer.model.grid is None:
            hint = menu.addAction("Token anlegen: erst Grid kalibrieren")
            hint.setEnabled(False)
            return menu
        create = menu.addMenu("Token hier anlegen")
        for name, color in TOKEN_COLORS.items():
            action = create.addAction(name)
            action.triggered.connect(lambda _=False, c=color: self.create_token(x, y, c))
        return menu

    def token_menu(self, token_id: str) -> QMenu:
        """Rechtsklick auf ein Token: Größe, Farbe, Sichtbarkeit, Löschen."""
        model = self.renderer.model
        token = model.tokens[token_id]
        menu = QMenu(self)
        sizes = menu.addMenu("Größe")
        size_group = QActionGroup(sizes)
        for size, name in TOKEN_SIZES.items():
            label = f"{name} ({size:g} Feld{'er' if size > 1 else ''})"
            action = sizes.addAction(label)
            action.setCheckable(True)
            action.setChecked(token.size_cells == size)
            size_group.addAction(action)
            action.triggered.connect(
                lambda _=False, s=size: self.renderer.model.set_token_size(token_id, s)
            )
        colors = menu.addMenu("Farbe")
        for name, color in TOKEN_COLORS.items():
            action = colors.addAction(name)
            action.setCheckable(True)
            action.setChecked(token.color == color)
            action.triggered.connect(
                lambda _=False, c=color: self.renderer.model.set_token_color(token_id, c)
            )
        visible = menu.addAction("Für Spieler sichtbar")
        visible.setCheckable(True)
        visible.setChecked(token.visible_to_players)
        visible.triggered.connect(
            lambda checked: self.renderer.model.set_visibility(token_id, checked)
        )
        menu.addSeparator()
        delete = menu.addAction("Löschen (Entf)")
        delete.triggered.connect(lambda: self.renderer.model.remove_token(token_id))
        return menu

    def create_token(self, x: float, y: float, color: str) -> str:
        token = self.renderer.model.create_token(x, y, color)
        self.statusBar().showMessage(
            "Token angelegt, für Spieler noch versteckt (Rechtsklick oder H zum Zeigen).", 5000
        )
        return token.id

    def delete_selected(self) -> None:
        for token_id in self.renderer.selected_ids():
            self.renderer.model.remove_token(token_id)

    def toggle_selected(self) -> None:
        for token_id in self.renderer.selected_ids():
            self.renderer.model.toggle_visibility(token_id)

    def fit_map(self) -> None:
        self.view.fitInView(self.renderer.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 (Qt-Name)
        QApplication.quit()
        super().closeEvent(event)
