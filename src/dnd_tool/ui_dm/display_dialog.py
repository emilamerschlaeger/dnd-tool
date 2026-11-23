"""Dialog "Anzeige" (B3, E-053 bis E-055): Profile des Spielerfensters einstellen.

Der Dialog bearbeitet beide Profile. Änderungen wirken sofort (gebündelt), OK
übernimmt beide Profile und das gewählte aktive Profil, Abbrechen und das
Schließkreuz stellen den Stand beim Öffnen wieder her. "Standard" setzt nur das
gezeigte Profil zurück.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from dnd_tool.core.display import (
    BRIGHTNESS_RANGE,
    CONTRAST_RANGE,
    DEFAULT_CELLS_RANGE,
    EXPLORED_DIM_RANGE,
    FADE_MS_RANGE,
    FADE_MS_STEP,
    FOG_COLORS,
    GRID_COLORS,
    GRID_WIDTH_RANGE,
    PROFILE_NAMES,
    TOKEN_SCALE_RANGE,
    DisplayProfiles,
    DisplaySettings,
    clamp_fade_ms,
)

PREVIEW_DELAY_MS = 150  # Bündelung der Neuberechnung (Plan Einheit 17)
COLOR_LABELS = {"schwarz": "Schwarz", "dunkelgrau": "Dunkelgrau", "dunkelblau": "Dunkelblau"}
GRID_LABELS = {"schwarz": "Schwarz", "grau": "Grau", "weiß": "Weiß"}


def _slider(bounds: tuple[int, int]) -> QSlider:
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setRange(*bounds)
    return slider


class FadeSpinBox(QSpinBox):
    """Überblendung in ms: "aus" (0) oder 100 bis 1000 in 50er-Schritten. Zeigt immer den
    wirksamen Wert (Prüfbefund N3 nach 25c): Pfeile springen zwischen "aus" und 100,
    Eingaben rasten nach Abschluss ein."""

    def __init__(self) -> None:
        super().__init__()
        self.setRange(0, FADE_MS_RANGE[1])
        self.setSingleStep(FADE_MS_STEP)
        self.setSuffix(" ms")
        self.setSpecialValueText("aus")
        self.setKeyboardTracking(False)  # erst nach Abschluss der Eingabe einrasten
        self.valueChanged.connect(self._snap)

    def stepBy(self, steps: int) -> None:  # noqa: N802 (Qt-Name)
        # Pfeil runter von 100: sonst 50, das wieder auf 100 einrastet. Pfeil hoch aus "aus"
        # ergibt 50 und rastet auf 100 ein, dafür reicht _snap.
        if self.value() <= FADE_MS_RANGE[0] and steps < 0:
            self.setValue(0)
        else:
            super().stepBy(steps)

    def _snap(self, value: int) -> None:
        snapped = clamp_fade_ms(value)
        if snapped != value:
            self.setValue(snapped)


def _combo(labels: dict[str, str], keys) -> QComboBox:
    combo = QComboBox()
    for key in keys:
        combo.addItem(labels.get(key, key), key)
    return combo


class DisplayDialog(QDialog):
    def __init__(
        self,
        parent,
        profiles: DisplayProfiles,
        on_change: Callable[[DisplayProfiles], None],
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Anzeige des Spielerfensters")
        self.setModal(True)
        self.original = profiles
        self.profiles = profiles
        self._on_change = on_change
        self._loading = False
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(PREVIEW_DELAY_MS)
        self.timer.timeout.connect(self._preview)

        self.profile = QComboBox()
        for name in PROFILE_NAMES:
            self.profile.addItem(name, name)
        self.brightness = _slider(BRIGHTNESS_RANGE)
        self.contrast = _slider(CONTRAST_RANGE)
        self.fog_color = _combo(COLOR_LABELS, FOG_COLORS)
        self.grid_color = _combo(GRID_LABELS, GRID_COLORS)
        self.grid_width = QDoubleSpinBox()
        self.grid_width.setRange(*GRID_WIDTH_RANGE)
        self.grid_width.setSingleStep(0.5)
        self.grid_width.setSuffix(" % der Feldgröße")
        self.token_scale = _slider(TOKEN_SCALE_RANGE)
        self.explored_dim = _slider(EXPLORED_DIM_RANGE)  # Abdunklung "erkundet" (F3)
        # Überblendung (25c): 0 = aus, angezeigt als "aus"
        self.fade_ms = FadeSpinBox()
        self.whole_map = QCheckBox("Ganze Karte")
        self.cells = QSpinBox()
        self.cells.setRange(*DEFAULT_CELLS_RANGE)
        self.cells.setSuffix(" Felder waagerecht")
        self.value_labels: dict[QSlider, tuple[QLabel, str]] = {}

        form = QFormLayout()
        form.addRow("Profil (aktiv)", self.profile)
        form.addRow("Helligkeit Karte", self._with_value(self.brightness, " %"))
        form.addRow("Kontrast Karte", self._with_value(self.contrast, " %"))
        form.addRow("Fog-Farbe", self.fog_color)
        form.addRow("Grid-Farbe", self.grid_color)
        form.addRow("Grid-Stärke", self.grid_width)
        form.addRow("Token-Größe", self._with_value(self.token_scale, " %"))
        form.addRow("Abdunklung erkundet", self._with_value(self.explored_dim, " %"))
        form.addRow("Überblendung", self.fade_ms)
        zoom = QHBoxLayout()
        zoom.addWidget(self.whole_map)
        zoom.addWidget(self.cells)
        zoom_box = QWidget()
        zoom_box.setLayout(zoom)
        form.addRow("Standard-Zoom", zoom_box)
        hint = QLabel(
            "Standard-Zoom wirkt beim nächsten Start, Kartenwechsel oder Laden. "
            "Die Überblendung ist erst beim nächsten Ablegen oder Türöffnen zu sehen."
        )
        hint.setWordWrap(True)

        self.defaults_button = QPushButton("Standard")
        self.defaults_button.clicked.connect(self.reset_shown_profile)
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttons.addButton(self.defaults_button, QDialogButtonBox.ButtonRole.ResetRole)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(hint)
        layout.addWidget(self.buttons)

        self.profile.setCurrentIndex(PROFILE_NAMES.index(profiles.active))
        self._load(profiles.current)
        self.profile.currentIndexChanged.connect(self._profile_changed)
        for slider in (self.brightness, self.contrast, self.token_scale, self.explored_dim):
            slider.valueChanged.connect(self._changed)
        for combo in (self.fog_color, self.grid_color):
            combo.currentIndexChanged.connect(self._changed)
        self.grid_width.valueChanged.connect(self._changed)
        self.fade_ms.valueChanged.connect(self._changed)
        self.cells.valueChanged.connect(self._changed)
        self.whole_map.toggled.connect(self._changed)

    def _with_value(self, slider: QSlider, suffix: str) -> QWidget:
        label = QLabel()
        label.setMinimumWidth(48)
        self.value_labels[slider] = (label, suffix)
        slider.valueChanged.connect(lambda v: label.setText(f"{v}{suffix}"))
        row = QHBoxLayout()
        row.addWidget(slider)
        row.addWidget(label)
        box = QWidget()
        box.setLayout(row)
        return box

    # --- Werte ---

    @property
    def shown(self) -> str:
        return self.profile.currentData()

    def _load(self, s: DisplaySettings) -> None:
        self._loading = True
        try:
            self.brightness.setValue(s.brightness)
            self.contrast.setValue(s.contrast)
            self.fog_color.setCurrentIndex(self.fog_color.findData(s.fog_color))
            self.grid_color.setCurrentIndex(self.grid_color.findData(s.grid_color))
            self.grid_width.setValue(s.grid_width)
            self.token_scale.setValue(s.token_scale)
            self.explored_dim.setValue(s.explored_dim)
            self.fade_ms.setValue(s.fade_ms)
            self.whole_map.setChecked(s.default_cells is None)
            self.cells.setValue(s.default_cells or 20)
            self.cells.setEnabled(s.default_cells is not None)
            for slider, (label, suffix) in self.value_labels.items():
                label.setText(f"{slider.value()}{suffix}")
        finally:
            self._loading = False

    def read(self) -> DisplaySettings:
        return DisplaySettings(
            brightness=self.brightness.value(),
            contrast=self.contrast.value(),
            fog_color=self.fog_color.currentData(),
            grid_color=self.grid_color.currentData(),
            grid_width=self.grid_width.value(),
            token_scale=self.token_scale.value(),
            default_cells=None if self.whole_map.isChecked() else self.cells.value(),
            explored_dim=self.explored_dim.value(),
            fade_ms=self.fade_ms.value(),
        ).clamped()

    def _changed(self, *_args) -> None:
        if self._loading:
            return
        self.cells.setEnabled(not self.whole_map.isChecked())
        self.profiles = self.profiles.with_profile(self.shown, self.read())
        self.timer.start()

    def _profile_changed(self, *_args) -> None:
        self.profiles = self.profiles.with_active(self.shown)
        self._load(self.profiles.current)
        self.timer.start()

    def reset_shown_profile(self) -> None:
        """Nur das gezeigte Profil auf die Standardwerte (P7)."""
        self.profiles = self.profiles.with_profile(self.shown, DisplaySettings())
        self._load(self.profiles.current)
        self.timer.start()

    def _preview(self) -> None:
        self._on_change(self.profiles)

    # --- Abschluss ---

    def accept(self) -> None:
        self.timer.stop()
        self._on_change(self.profiles)
        super().accept()

    def reject(self) -> None:
        """Abbrechen und Schließkreuz: Timer stoppen, Stand beim Öffnen wiederherstellen."""
        self.timer.stop()
        self.profiles = self.original
        self._on_change(self.original)
        super().reject()
