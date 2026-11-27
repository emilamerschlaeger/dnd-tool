"""Dialog für Grundhelligkeit und Fuß pro Feld einer Szene (F5, E-113, E-114, Prüfbefund
M6 zu Plan 31b). Bei neuer Szene vorbelegt mit hell und 5 Fuß, Abbrechen, Esc und das
Schließkreuz heißen hell und 5 Fuß. Beim Laden einer Szene ohne gespeicherte Fuß pro Feld
(H1) vorbelegt mit der geladenen Grundhelligkeit, Abbrechen lässt den Wert unbestätigt
(M3 nach dem Bau, E-114)."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from dnd_tool.core.scene import (
    DEFAULT_FEET_PER_CELL,
    FEET_PER_CELL_CHOICES,
    LIGHT_BRIGHT,
    LIGHT_LEVELS,
)

NEW_SCENE_TEXT = "Neue Szene: Wie hell ist es, und wie viel Fuß ist ein Gridfeld?"
# M4 nach dem Bau (E-114): Fehlt die Angabe, hat vermutlich ein älterer Stand gespeichert
LOAD_TEXT = (
    "Diese Szene enthält keine Angabe, wie viel Fuß ein Gridfeld entspricht. Vermutlich "
    "wurde sie mit einem älteren Stand gespeichert. Dabei gehen auch Grundhelligkeit und "
    "Sichtweiten der Spielerfiguren verloren: bitte die Grundhelligkeit hier wählen und die "
    "Sichtweiten per Rechtsklick auf die Figuren prüfen.\n\n"
    "Abbrechen: vorerst 5 Fuß, die Angabe bleibt offen und wird beim nächsten Laden wieder "
    "erfragt."
)


def feet_label(feet: int) -> str:
    return f"{feet} Fuß"


class SceneSettingsDialog(QDialog):
    def __init__(self, parent: QWidget | None, text: str, light: str = LIGHT_BRIGHT) -> None:
        super().__init__(parent)
        self.setWindowTitle("Szene einrichten")
        layout = QVBoxLayout(self)
        label = QLabel(text)
        label.setWordWrap(True)
        layout.addWidget(label)
        form = QFormLayout()
        self.light_box = QComboBox(self)
        for level in LIGHT_LEVELS:
            self.light_box.addItem(level, level)  # Wert über itemData (N6 nach dem Bau)
        self.light_box.setCurrentIndex(LIGHT_LEVELS.index(light) if light in LIGHT_LEVELS else 0)
        form.addRow("Grundhelligkeit:", self.light_box)
        self.feet_box = QComboBox(self)
        for feet in FEET_PER_CELL_CHOICES:
            self.feet_box.addItem(feet_label(feet), feet)
        self.feet_box.setCurrentIndex(FEET_PER_CELL_CHOICES.index(DEFAULT_FEET_PER_CELL))
        form.addRow("Ein Gridfeld entspricht:", self.feet_box)
        layout.addLayout(form)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def chosen(self) -> tuple[str, int] | None:
        """Gewählte Werte, None nach Abbrechen, Esc oder Schließkreuz."""
        if self.result() != QDialog.DialogCode.Accepted:
            return None
        return str(self.light_box.currentData()), int(self.feet_box.currentData())
