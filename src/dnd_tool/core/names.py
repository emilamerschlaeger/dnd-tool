"""Namen von Vorlagen und Lichtquellen bereinigen (T4, F6, E-124). Kein Qt.

Eigenes Modul ohne Abhängigkeiten, damit ``core/scene.py`` es ohne Zirkelimport nutzen kann
(``core/library.py`` importiert ``core/scene.py``, M2 der Prüfung des Plans 34).
"""

from __future__ import annotations

NAME_MAX = 60  # Zeichen, damit das Menü lesbar bleibt


def clean_name(name: str, subject: str = "Der Name der Vorlage") -> str:
    """Leerraum am Rand weg, innen auf ein Leerzeichen. ValueError, wenn leer oder zu lang.
    ``subject`` beginnt den Fehlertext (N5 der zweiten Prüfung: Lichtnamen in der Szene sind
    keine Vorlagen)."""
    cleaned = " ".join(name.split())
    if not cleaned:
        raise ValueError(f"{subject} ist leer.")
    if len(cleaned) > NAME_MAX:
        raise ValueError(f"{subject} ist länger als {NAME_MAX} Zeichen.")
    return cleaned
