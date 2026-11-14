"""DM-Fenster: Karte mit Werkzeugleiste. Schließen beendet die Anwendung."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QCloseEvent, QKeyEvent
from PySide6.QtWidgets import QApplication, QMainWindow

from dnd_tool.ui_common.camera_view import CameraView
from dnd_tool.ui_dm.renderer import DmRenderer


class DmView(CameraView):
    """Kamera des DM. Taste H schaltet die Sichtbarkeit markierter Tokens (K6, vorläufig bis B2)."""

    def __init__(self, renderer: DmRenderer, on_toggle) -> None:
        super().__init__(renderer.scene, "DM")
        self._on_toggle = on_toggle

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt-Name)
        if event.key() == Qt.Key.Key_H:
            self._on_toggle()
            return
        super().keyPressEvent(event)


class DmWindow(QMainWindow):
    def __init__(self, renderer: DmRenderer) -> None:
        super().__init__()
        self.setWindowTitle("DM")
        self.renderer = renderer
        self.view = DmView(renderer, self.toggle_selected)
        self.setCentralWidget(self.view)

        toolbar = self.addToolBar("Werkzeuge")
        toolbar.setMovable(False)
        self.action_toggle = QAction("Sichtbarkeit umschalten (H)", self)
        self.action_toggle.triggered.connect(self.toggle_selected)
        self.action_reveal = QAction("Alles aufdecken", self)
        self.action_reveal.triggered.connect(renderer.model.reveal_all)
        self.action_cover = QAction("Alles zudecken", self)
        self.action_cover.triggered.connect(renderer.model.cover_all)
        for action in (self.action_toggle, self.action_reveal, self.action_cover):
            toolbar.addAction(action)

    def toggle_selected(self) -> None:
        for token_id in self.renderer.selected_ids():
            self.renderer.model.toggle_visibility(token_id)

    def fit_map(self) -> None:
        self.view.fitInView(self.renderer.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 (Qt-Name)
        QApplication.quit()
        super().closeEvent(event)
