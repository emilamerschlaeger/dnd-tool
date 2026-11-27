"""Dialog für Grundhelligkeit und Fuß pro Feld einer Szene (F5, E-113, Prüfbefund M6 zu
Plan 31b). Bei neuer Szene mit beiden Auswahlen, beim Laden einer Szene ohne gespeicherte
Fuß pro Feld nur mit dieser (H1). Abbrechen, Esc und das Schließkreuz heißen hell und
5 Fuß."""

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


def feet_label(feet: int) -> str:
    return f"{feet} Fuß"


class SceneSettingsDialog(QDialog):
    def __init__(self, parent: QWidget | None, with_light: bool, text: str) -> None:
        super().__init__(parent)
        self.setWindowTitle("Szene einrichten" if with_light else "Fuß pro Feld")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(text))
        form = QFormLayout()
        self.light_box: QComboBox | None = None
        if with_light:
            self.light_box = QComboBox(self)
            self.light_box.addItems(list(LIGHT_LEVELS))
            self.light_box.setCurrentIndex(LIGHT_LEVELS.index(LIGHT_BRIGHT))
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

    def chosen(self) -> tuple[str, int]:
        """Gewählte Werte. Nach Abbrechen gelten hell und 5 Fuß (N1, E-113)."""
        if self.result() != QDialog.DialogCode.Accepted:
            return LIGHT_BRIGHT, DEFAULT_FEET_PER_CELL
        level = self.light_box.currentText() if self.light_box is not None else LIGHT_BRIGHT
        return level, int(self.feet_box.currentData())
