"""Lichtbibliothek (F6, Einheit 34b, E-123 bis E-125): Vorlagen mit Name, Art, hell und
dämmrig. Kein Qt.

Eine Vorlage ist nur eine Voreinstellung (Variante A, E-123): Beim Einsetzen übernimmt das
Licht Art, Werte und Namen. Ändern, Umbenennen oder Löschen einer Vorlage ändert kein
gesetztes Licht, die Szene verweist nie auf die Bibliothek.
"""

from __future__ import annotations

from dataclasses import dataclass

from dnd_tool.core.library import NamedLibrary
from dnd_tool.core.names import clean_name
from dnd_tool.core.scene import (
    LIGHT_DEFAULTS,
    LIGHT_KINDS,
    LightSource,
    light_label,
    valid_light_values,
)

# Startwerte im Dialog für eine Art ohne Vorgabe (N6 der zweiten Prüfung)
NEW_TEMPLATE_VALUES = (20, 20)


@dataclass(frozen=True)
class LightTemplate:
    name: str
    kind: str
    bright: int
    dim: int


class LightLibrary(NamedLibrary[LightTemplate]):
    def _check(self, template: LightTemplate) -> None:
        if template.kind not in LIGHT_KINDS:
            raise ValueError(f"Unbekannte Lichtart: {template.kind!r}")
        if not valid_light_values(template.bright, template.dim):
            raise ValueError(f"Unbekannte Lichtwerte: {template.bright!r}, {template.dim!r}")


def default_templates() -> list[LightTemplate]:
    """Vorbelegung nach E-116: die fünf Regelarten mit dem Namen der Art."""
    return [
        LightTemplate(LIGHT_KINDS[kind], kind, bright, dim)
        for kind, (bright, dim) in LIGHT_DEFAULTS.items()
    ]


def default_light_library() -> LightLibrary:
    return LightLibrary(default_templates())


def menu_templates(templates: list[LightTemplate]) -> list[LightTemplate]:
    """Einträge für "Licht hier setzen" und "Licht tragen", alphabetisch (N2): die geladenen
    Vorlagen, auch bei Sperre während der Sitzung (E-125). Die Vorgaben nach E-116 nur, wenn
    keine Vorlage geladen ist (Datei beim Start fehlerhaft oder Bibliothek geleert, H2)."""
    chosen = templates or default_templates()
    return sorted(chosen, key=lambda t: t.name.casefold())


def template_from_light(name: str, light: LightSource) -> LightTemplate:
    """Vorlage aus einem gesetzten Licht: Art und aktuelle Werte, Name von der Abfrage."""
    return LightTemplate(clean_name(name), light.kind, light.bright, light.dim)


def suggested_name(light: LightSource) -> str:
    """Vorschlag für die Namensabfrage beim Speichern: Name des Lichts."""
    return light_label(light)
