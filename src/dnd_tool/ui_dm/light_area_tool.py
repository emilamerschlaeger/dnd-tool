"""Werkzeug "Lichtbereich" (F6, Einheit 36b, E-132 bis E-135). Nur im DM-Fenster.

Ein Klick zeigt die Vorschau des Bereichs bis zu den Wänden und Türen (auch offen), ein
zweiter Klick in die Vorschau übernimmt die gewählte Stufe, ein Klick daneben zeigt die
Vorschau der neuen Stelle (N4, E-134). Esc verwirft zuerst die Vorschau, das zweite Esc
beendet das Werkzeug. Die Vorschau verfällt, sobald sich Wände, Szene oder Bereiche ändern
(M5). Die Beschriftung der Bereiche kommt über die Szene aus ``vision`` (H4), ``ui_dm``
importiert ``vision`` nicht.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.ui_dm.shortcuts import LIGHT_AREA

# Füllt die Vorschau mehr als diesen Anteil der Karte, fragt der zweite Klick nach (N8)
LARGE_AREA_SHARE = 0.9
LEVEL_LABELS = {"hell": "hell", "dämmrig": "dämmrig", "dunkel": "dunkel", None: "Grundhelligkeit"}
HINT = (
    "Lichtbereich ({level}): Klick zeigt den Bereich bis zu Wänden und Türen, zweiter Klick "
    "übernimmt, Strg+Z nimmt zurück, Esc beendet."
)


class LightAreaTool:
    """Zustand des Werkzeugs. ``level``: hell, dämmrig, dunkel oder None (zurück auf
    Grundhelligkeit)."""

    mode = LIGHT_AREA

    def __init__(
        self,
        renderer,
        level: str | None,
        confirm_large: Callable[[], bool],
        on_applied: Callable[[str | None], None],
    ) -> None:
        self.renderer = renderer
        self.level = level
        self.message: str | None = None
        self._confirm_large = confirm_large
        self._on_applied = on_applied
        self._region: np.ndarray | None = None
        self._stamp: tuple | None = None

    @property
    def model(self):
        return self.renderer.model

    @property
    def hint(self) -> str:
        return HINT.format(level=LEVEL_LABELS[self.level])

    @property
    def has_preview(self) -> bool:
        return self._region is not None

    def _current_stamp(self) -> tuple:
        model = self.model
        return (id(model), model.walls_version, model.light_areas_version)

    def check_stale(self) -> None:
        """Vorschau verfällt bei Änderung von Wänden, Szene oder Bereichen (M5)."""
        if self._region is not None and self._stamp != self._current_stamp():
            self.finish()

    def set_level(self, level: str | None) -> None:
        self.level = level

    def _cell(self, x: float, y: float) -> tuple[int, int] | None:
        rows, cols = self.model.light_areas.shape
        row, col = int(y // MASK_SCALE), int(x // MASK_SCALE)
        if 0 <= row < rows and 0 <= col < cols and x >= 0 and y >= 0:
            return row, col
        return None

    def press(self, x: float, y: float, alt: bool, px: float) -> None:
        self.message = None
        self.check_stale()
        cell = self._cell(x, y)
        if cell is None:
            self.finish()
            return
        if self._region is not None and self._region[cell]:
            self._apply()
            return
        region = self.model.area_region(x, y)
        if region is None or not region.any():
            self.finish()
            self.message = "Kein Bereich an dieser Stelle."
            return
        self._region = region
        self._stamp = self._current_stamp()
        self.renderer.show_area_preview(region)
        if region.mean() > LARGE_AREA_SHARE:
            self.message = (
                "Der Bereich füllt fast die ganze Karte. Hat eine Wand eine Lücke? Zweiter "
                "Klick übernimmt nach Rückfrage."
            )

    def _apply(self) -> None:
        region = self._region
        assert region is not None
        if region.mean() > LARGE_AREA_SHARE and not self._confirm_large():
            return
        self.finish()
        if self.model.apply_light_area(region, self.level):
            self._on_applied(self.level)

    def double_click(self, x: float, y: float, alt: bool, px: float) -> None:
        self.press(x, y, alt, px)  # Qt meldet den zweiten Klick als Doppelklick

    # Gleiche Signaturen wie WallTool: Die Kartenansicht ruft beide Werkzeuge gleich auf
    # (Fehler im Livetest 36: release ohne px)
    def move(
        self, x: float, y: float, alt: bool, px: float, button: bool, ctrl: bool = False
    ) -> None:
        pass

    def release(self, x: float, y: float, alt: bool, px: float, ctrl: bool = False) -> None:
        pass

    def delete_selected(self) -> bool:
        return False

    def finish(self) -> bool:
        """Vorschau verwerfen. True, wenn es eine gab (dann beendet Esc das Werkzeug nicht)."""
        had = self._region is not None
        self._region = None
        self._stamp = None
        self.renderer.hide_area_preview()
        return had
