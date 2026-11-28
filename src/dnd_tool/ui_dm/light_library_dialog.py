"""Dialoge für Lichtwerte und Lichtbibliothek (F6, Einheiten 33b und 34b, E-123 bis E-125).

``LightValuesDialog``: hell und dämmrig einer Quelle. ``LightTemplateDialog``: dazu Name und
Art einer Vorlage. ``LightLibraryDialog``: Vorlagen anlegen, ändern, löschen. Die Dialoge
ändern nichts selbst, sie rufen die Funktionen der App, Fehlertexte kommen zurück und werden
angezeigt. Abfragen sind eigene Methoden, damit Tests sie ersetzen können (N5). Am
DM-Fenster, nie auf dem Beamer.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from dnd_tool.core.light_library import NEW_TEMPLATE_VALUES, LightTemplate
from dnd_tool.core.scene import (
    LIGHT_DEFAULTS,
    LIGHT_KINDS,
    LIGHT_RANGE_MAX,
    LIGHT_RANGE_STEP,
    valid_light_values,
)

# Eingaben im Dialog: Name (roh, die App bereinigt), Art, hell, dämmrig
TemplateInput = tuple[str, str, int, int]


class LightValuesDialog(QDialog):
    """Lichtwerte einer Quelle (F6, E-116): hell und dämmrig dahinter in Fuß, 0 bis 120 in
    5er-Schritten. OK ist bei 0 und 0 gesperrt (E-117)."""

    def __init__(self, parent: QWidget | None, bright: int, dim: int) -> None:
        super().__init__(parent)
        self.setWindowTitle("Lichtwerte")
        layout = QVBoxLayout(self)
        self.form = QFormLayout()
        self.bright_box = self._box(bright)
        self.dim_box = self._box(dim)
        self.form.addRow("Hell (Fuß):", self.bright_box)
        self.form.addRow("Dämmrig dahinter (Fuß):", self.dim_box)
        layout.addLayout(self.form)
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self
        )
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        self.bright_box.valueChanged.connect(self._check)
        self.dim_box.valueChanged.connect(self._check)
        self._check()

    def _box(self, value: int) -> QSpinBox:
        box = QSpinBox(self)
        box.setRange(0, LIGHT_RANGE_MAX)
        box.setSingleStep(LIGHT_RANGE_STEP)
        box.setStepType(QSpinBox.StepType.DefaultStepType)
        box.setValue(value)
        return box

    def _valid(self) -> bool:
        return valid_light_values(*self.values())

    def _check(self) -> None:
        ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok.setEnabled(self._valid())

    def values(self) -> tuple[int, int]:
        """Werte auf 5er-Schritte gerundet (eingetippte Zwischenwerte)."""
        step = LIGHT_RANGE_STEP
        return (
            int(round(self.bright_box.value() / step) * step),
            int(round(self.dim_box.value() / step) * step),
        )


def start_values(kind: str) -> tuple[int, int]:
    """Startwerte einer neuen Vorlage: Vorgabe der Art, sonst 20 / 20 Fuß (N6)."""
    return LIGHT_DEFAULTS.get(kind, NEW_TEMPLATE_VALUES)


class LightTemplateDialog(LightValuesDialog):
    """Vorlage anlegen oder ändern: Name, Art, hell, dämmrig. Beim Anlegen folgen die Werte
    der gewählten Art, beim Ändern bleiben sie. OK nur mit gültigen Werten und, für eine
    Vorlage, mit Namen. Als "Neues Licht" (34c, ``name_required=False``) darf der Name leer
    bleiben, das Licht heißt dann wie seine Art."""

    def __init__(
        self,
        parent: QWidget | None,
        template: LightTemplate | None,
        name_required: bool = True,
    ) -> None:
        kind = template.kind if template is not None else "torch"
        bright, dim = (template.bright, template.dim) if template else start_values(kind)
        self.name_edit: QLineEdit | None = None  # die Basisklasse prüft schon im Aufbau
        self._name_required = name_required
        super().__init__(parent, bright, dim)
        if not name_required:
            self.setWindowTitle("Neues Licht")
        else:
            self.setWindowTitle("Lichtvorlage ändern" if template else "Lichtvorlage anlegen")
        self.name_edit = QLineEdit(self)  # nach dem Aufbau der Basisklasse (N8)
        if not name_required:
            self.name_edit.setPlaceholderText("leer: Name der Art")
        self.name_edit.setMaxLength(200)  # bereinigt und geprüft wird in der App
        self.name_edit.setText(template.name if template else "")
        self.kind_box = QComboBox(self)
        for key, label in LIGHT_KINDS.items():
            self.kind_box.addItem(label, key)
        self.kind_box.setCurrentIndex(list(LIGHT_KINDS).index(kind))
        self.form.insertRow(0, "Name:", self.name_edit)
        self.form.insertRow(1, "Art:", self.kind_box)
        self.name_edit.textChanged.connect(self._check)
        if template is None:
            self.kind_box.currentIndexChanged.connect(self._kind_changed)
        self._check()

    def _kind_changed(self) -> None:
        bright, dim = start_values(self.kind())
        self.bright_box.setValue(bright)
        self.dim_box.setValue(dim)

    def kind(self) -> str:
        return self.kind_box.currentData()

    def _valid(self) -> bool:
        name = self.name_edit
        if not self._name_required:
            return super()._valid()
        return super()._valid() and name is not None and bool(name.text().strip())

    def result_input(self) -> TemplateInput:
        assert self.name_edit is not None
        bright, dim = self.values()
        return self.name_edit.text(), self.kind(), bright, dim


class LightLibraryDialog(QDialog):
    """Dialog "Lichtbibliothek verwalten": Liste mit Werten, Anlegen, Ändern, Löschen."""

    def __init__(
        self,
        parent,
        templates: Callable[[], list[LightTemplate]],
        put: Callable[[str | None, TemplateInput], str | None],
        remove: Callable[[str], str | None],
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Lichtbibliothek verwalten")
        self._templates = templates
        self._put = put
        self._remove = remove
        self.list = QListWidget()
        self.add_button = QPushButton("Anlegen …")
        self.edit_button = QPushButton("Ändern …")
        self.delete_button = QPushButton("Löschen")
        close = QPushButton("Schließen")
        self.add_button.clicked.connect(self.add_template)
        self.edit_button.clicked.connect(self.edit_selected)
        self.delete_button.clicked.connect(self.delete_selected)
        close.clicked.connect(self.accept)
        self.list.currentRowChanged.connect(lambda _row: self._update_buttons())
        buttons = QHBoxLayout()
        buttons.addWidget(self.add_button)
        buttons.addWidget(self.edit_button)
        buttons.addWidget(self.delete_button)
        buttons.addStretch()
        buttons.addWidget(close)
        layout = QVBoxLayout(self)
        layout.addWidget(self.list)
        layout.addLayout(buttons)
        self.resize(420, 320)
        self.refresh()

    def refresh(self, select: str | None = None) -> None:
        templates = self._templates()
        self.list.clear()
        row = 0
        for index, t in enumerate(templates):
            kind = LIGHT_KINDS.get(t.kind, t.kind)
            item = QListWidgetItem(f"{t.name} ({kind}, {t.bright} / {t.dim} Fuß)")
            item.setData(Qt.ItemDataRole.UserRole, t.name)
            self.list.addItem(item)
            if select is not None and t.name.casefold() == select.casefold():
                row = index
        if templates:
            self.list.setCurrentRow(row)
        self._update_buttons()

    def selected(self) -> str | None:
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item is not None else None

    def _selected_template(self) -> LightTemplate | None:
        name = self.selected()
        return next((t for t in self._templates() if t.name == name), None)

    def _update_buttons(self) -> None:
        has = self.selected() is not None
        self.edit_button.setEnabled(has)
        self.delete_button.setEnabled(has)

    # Abfragen als eigene Methoden, damit Tests sie ersetzen können
    def ask_template(self, template: LightTemplate | None) -> TemplateInput | None:
        dialog = LightTemplateDialog(self, template)
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        result = dialog.result_input() if accepted else None
        dialog.deleteLater()  # vorsorglich, E-115 betraf nur den Bibliotheksdialog (N1 nach 34)
        return result

    def confirm_delete(self, name: str) -> bool:
        answer = QMessageBox.question(
            self,
            "Lichtvorlage löschen",
            f"Vorlage „{name}“ aus der Lichtbibliothek löschen? Gesetzte Lichter bleiben.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return answer == QMessageBox.StandardButton.Yes

    def show_problem(self, message: str) -> None:
        QMessageBox.warning(self, "Lichtbibliothek", message)

    def add_template(self) -> None:
        self._edit(None)

    def edit_selected(self) -> None:
        template = self._selected_template()
        if template is not None:
            self._edit(template)

    def _edit(self, template: LightTemplate | None) -> None:
        values = self.ask_template(template)
        if values is None:
            return
        problem = self._put(template.name if template else None, values)
        if problem:
            self.show_problem(problem)
            self.refresh(template.name if template else None)
            return
        self.refresh(" ".join(values[0].split()))

    def delete_selected(self) -> None:
        name = self.selected()
        if name is None or not self.confirm_delete(name):
            return
        problem = self._remove(name)
        if problem:
            self.show_problem(problem)
        self.refresh()
