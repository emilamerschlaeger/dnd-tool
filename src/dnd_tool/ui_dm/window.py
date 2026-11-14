"""DM-Fenster: Karte mit Werkzeugleiste. Schließen beendet die Anwendung."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QCloseEvent, QKeyEvent
from PySide6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox

from dnd_tool.ui_common.camera_view import CameraView
from dnd_tool.ui_dm.renderer import DmRenderer


class DmView(CameraView):
    """Kamera des DM. Taste H schaltet die Sichtbarkeit markierter Tokens (K6, vorläufig bis B2)."""

    def __init__(self, renderer: DmRenderer, on_toggle: Callable[[], None]) -> None:
        super().__init__(renderer.scene, "DM")
        self._on_toggle = on_toggle

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt-Name)
        if event.key() == Qt.Key.Key_H:
            self._on_toggle()
            return
        super().keyPressEvent(event)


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
        self.view = DmView(renderer, self.toggle_selected)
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
        for action in (self.action_open, self.action_toggle, self.action_reveal, self.action_cover):
            toolbar.addAction(action)

    def set_renderer(self, renderer: DmRenderer) -> None:
        """Neue Szene nach Kartenwechsel. Die Kamera wird danach neu eingepasst."""
        self.renderer = renderer
        self.view.setScene(renderer.scene)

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

    def toggle_selected(self) -> None:
        for token_id in self.renderer.selected_ids():
            self.renderer.model.toggle_visibility(token_id)

    def fit_map(self) -> None:
        self.view.fitInView(self.renderer.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 (Qt-Name)
        QApplication.quit()
        super().closeEvent(event)
