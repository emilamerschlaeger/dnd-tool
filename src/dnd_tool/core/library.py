"""Token-Bibliothek (T4, Einheit 30): Vorlagen mit Name, Größe, Farbe, Sichtbarkeit und
Bildverweis. Eine Bibliothek für alle Szenen (Entscheidung Emil, 2026-11-26). Kein Qt.

Eine Vorlage enthält bewusst keine Notiz (T6 gehört zum einzelnen Token) und nie die
Einstellung "Spielerfigur (Sicht)". Der Name gehört nur zur Bibliothek, Tokens haben keinen
Namen und das Spielerbild sieht ihn nie.
"""

from __future__ import annotations

from dataclasses import dataclass

from dnd_tool.core.scene import TOKEN_SIZES, Token

NAME_MAX = 60  # Zeichen, damit das Menü lesbar bleibt


@dataclass(frozen=True)
class TokenTemplate:
    name: str
    size_cells: float
    color: str
    visible_to_players: bool
    image_path: str | None = None  # absolut mit "/", wie am Token (E-048)
    image_sha256: str | None = None


def clean_name(name: str) -> str:
    """Name einer Vorlage: Leerraum am Rand weg, innen auf ein Leerzeichen. ValueError, wenn
    leer oder zu lang."""
    cleaned = " ".join(name.split())
    if not cleaned:
        raise ValueError("Der Name der Vorlage ist leer.")
    if len(cleaned) > NAME_MAX:
        raise ValueError(f"Der Name der Vorlage ist länger als {NAME_MAX} Zeichen.")
    return cleaned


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


class TokenLibrary:
    """Vorlagen nach Namen. Gleiche Namen ohne Rücksicht auf Groß- und Kleinschreibung
    gelten als derselbe Name."""

    def __init__(self, templates: list[TokenTemplate] | None = None) -> None:
        self._templates: dict[str, TokenTemplate] = {}
        for template in templates or []:
            self.put(template)

    @staticmethod
    def _key(name: str) -> str:
        return clean_name(name).casefold()

    def names(self) -> list[str]:
        """Namen, alphabetisch ohne Rücksicht auf Groß- und Kleinschreibung."""
        return sorted((t.name for t in self._templates.values()), key=str.casefold)

    def templates(self) -> list[TokenTemplate]:
        return [self.get(name) for name in self.names()]

    def __len__(self) -> int:
        return len(self._templates)

    def __contains__(self, name: str) -> bool:
        try:
            return self._key(name) in self._templates
        except ValueError:
            return False

    def get(self, name: str) -> TokenTemplate:
        return self._templates[self._key(name)]

    def put(self, template: TokenTemplate) -> None:
        """Vorlage speichern, eine mit gleichem Namen wird ersetzt."""
        if template.size_cells not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {template.size_cells}")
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
        del self._templates[self._key(old)]
        self.put(TokenTemplate(new, *_fields_without_name(template)))

    def remove(self, name: str) -> None:
        del self._templates[self._key(name)]


def _fields_without_name(template: TokenTemplate) -> tuple:
    return (
        template.size_cells,
        template.color,
        template.visible_to_players,
        template.image_path,
        template.image_sha256,
    )
