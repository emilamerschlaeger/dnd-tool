"""Token-Bibliothek (T4, Einheit 30): Vorlagen mit Name, Größe, Farbe, Sichtbarkeit und
Bildverweis. Eine Bibliothek für alle Szenen (Entscheidung Emil, 2026-11-26). Kein Qt.

Eine Vorlage enthält bewusst keine Notiz (T6 gehört zum einzelnen Token) und nie die
Einstellung "Spielerfigur (Sicht)". Der Name gehört nur zur Bibliothek, Tokens haben keinen
Namen und das Spielerbild sieht ihn nie.

Die Namensammlung ``NamedLibrary`` teilen sich Token- und Lichtbibliothek (E-124, Einheit
34a), jede Bibliothek prüft ihre Vorlagen über ``_check``.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Protocol

from dnd_tool.core.names import NAME_MAX, clean_name
from dnd_tool.core.scene import TOKEN_SIZES, Token

# NAME_MAX und clean_name lagen bis 34a hier, Aufrufer und Tests importieren sie weiter von
# hier (H1 der zweiten Prüfung des Plans 34)
__all__ = [
    "NAME_MAX",
    "NamedLibrary",
    "TokenLibrary",
    "TokenTemplate",
    "clean_name",
    "template_from_token",
]


class _Named(Protocol):
    @property
    def name(self) -> str: ...


@dataclass(frozen=True)
class TokenTemplate:
    name: str
    size_cells: float
    color: str
    visible_to_players: bool
    image_path: str | None = None  # absolut mit "/", wie am Token (E-048)
    image_sha256: str | None = None


def template_from_token(name: str, token: Token) -> TokenTemplate:
    """Vorlage aus einem Token: Größe, Farbe, Sichtbarkeit, Bild. Keine Notiz, keine
    Spielerfigur."""
    return TokenTemplate(
        name=clean_name(name),
        size_cells=token.size_cells,
        color=token.color,
        visible_to_players=token.visible_to_players,
        image_path=token.image_path,
        image_sha256=token.image_sha256,
    )


class NamedLibrary[T: _Named]:
    """Vorlagen nach Namen. Gleiche Namen ohne Rücksicht auf Groß- und Kleinschreibung
    (``lower``, E-164) gelten als derselbe Name. Vorlagen sind eingefrorene Dataclasses
    mit Feld ``name``."""

    def __init__(self, templates: list[T] | None = None) -> None:
        self._templates: dict[str, T] = {}
        for template in templates or []:
            self.put(template)

    @staticmethod
    def _key(name: str) -> str:
        # lower statt casefold: "Maße" und "Masse" bleiben verschieden (E-164, B-29)
        return clean_name(name).lower()

    def _check(self, template: T) -> None:
        """Prüfung je Bibliothek, ValueError bei ungültiger Vorlage."""

    def names(self) -> list[str]:
        """Namen, alphabetisch ohne Rücksicht auf Groß- und Kleinschreibung."""
        return sorted((t.name for t in self._templates.values()), key=str.casefold)

    def templates(self) -> list[T]:
        return [self.get(name) for name in self.names()]

    def __len__(self) -> int:
        return len(self._templates)

    def __contains__(self, name: str) -> bool:
        try:
            return self._key(name) in self._templates
        except ValueError:
            return False

    def get(self, name: str) -> T:
        return self._templates[self._key(name)]

    def put(self, template: T) -> None:
        """Vorlage speichern, eine mit gleichem Namen wird ersetzt."""
        self._check(template)
        name = clean_name(template.name)
        if name != template.name:
            raise ValueError(f"Name nicht bereinigt: {template.name!r}")
        self._templates[self._key(name)] = template

    def rename(self, old: str, new: str) -> None:
        """Umbenennen. ValueError, wenn der neue Name schon eine andere Vorlage hat."""
        template = self.get(old)
        new = clean_name(new)
        if self._key(new) != self._key(old) and new in self:
            raise ValueError(f"Eine Vorlage „{new}“ gibt es schon.")
        renamed = replace(template, name=new)  # type: ignore[type-var]
        self._check(renamed)  # vor dem Löschen prüfen (N6 der Prüfung nach dem Bau 34)
        del self._templates[self._key(old)]
        self.put(renamed)

    def remove(self, name: str) -> None:
        del self._templates[self._key(name)]


class TokenLibrary(NamedLibrary[TokenTemplate]):
    def _check(self, template: TokenTemplate) -> None:
        if template.size_cells not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {template.size_cells}")
