"""Dialog "Token-Bibliothek verwalten" (T4, Einheit 30): Vorlagen umbenennen und löschen.

Der Dialog ändert nichts selbst, er ruft die Funktionen der App. Fehlertexte kommen zurück
und werden angezeigt. Am DM-Fenster, nie auf dem Beamer.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QInputDialog,
    QListWidget,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)


class LibraryDialog(QDialog):
    def __init__(
        self,
        parent,
        names: Callable[[], list[str]],
        rename: Callable[[str, str], str | None],
        remove: Callable[[str], str | None],
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Token-Bibliothek verwalten")
        self._names = names
        self._rename = rename
        self._remove = remove
        self.list = QListWidget()
        self.rename_button = QPushButton("Umbenennen …")
        self.delete_button = QPushButton("Löschen")
        close = QPushButton("Schließen")
        self.rename_button.clicked.connect(self.rename_selected)
        self.delete_button.clicked.connect(self.delete_selected)
        close.clicked.connect(self.accept)
        self.list.currentRowChanged.connect(lambda _row: self._update_buttons())
        buttons = QHBoxLayout()
        buttons.addWidget(self.rename_button)
        buttons.addWidget(self.delete_button)
        buttons.addStretch()
        buttons.addWidget(close)
        layout = QVBoxLayout(self)
        layout.addWidget(self.list)
        layout.addLayout(buttons)
        self.resize(360, 320)
        self.refresh()

    def refresh(self, select: str | None = None) -> None:
        names = self._names()
        self.list.clear()
        self.list.addItems(names)
        if names:
            self.list.setCurrentRow(names.index(select) if select in names else 0)
        self._update_buttons()

    def selected(self) -> str | None:
        item = self.list.currentItem()
        return item.text() if item is not None else None

    def _update_buttons(self) -> None:
        has = self.selected() is not None
        self.rename_button.setEnabled(has)
        self.delete_button.setEnabled(has)

    # Abfragen als eigene Methoden, damit Tests sie ersetzen können
    def ask_new_name(self, current: str) -> str | None:
        name, ok = QInputDialog.getText(self, "Vorlage umbenennen", "Neuer Name:", text=current)
        return name if ok else None

    def confirm_delete(self, name: str) -> bool:
        answer = QMessageBox.question(
            self,
            "Vorlage löschen",
            f"Vorlage „{name}“ aus der Bibliothek löschen? Tokens in Szenen bleiben.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return answer == QMessageBox.StandardButton.Yes

    def show_problem(self, message: str) -> None:
        QMessageBox.warning(self, "Token-Bibliothek", message)

    def rename_selected(self) -> None:
        old = self.selected()
        if old is None:
            return
        new = self.ask_new_name(old)
        if new is None:
            return
        problem = self._rename(old, new)
        if problem:
            self.show_problem(problem)
            self.refresh(old)
            return
        self.refresh(" ".join(new.split()))

    def delete_selected(self) -> None:
        name = self.selected()
        if name is None or not self.confirm_delete(name):
            return
        problem = self._remove(name)
        if problem:
            self.show_problem(problem)
        self.refresh()
