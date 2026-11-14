# dnd-tool

D&D Tool (Python 3.14, PySide6). Module: `core`, `vision`, `storage`, `ui_dm`, `ui_player`.

## Setup (Windows, PowerShell)

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -e ".[dev]"
```

## Starten

Prototyp Phase 0 (DM-Fenster und Spielerfenster, Karte = erste Bilddatei in `assets/`):

```powershell
.venv\Scripts\python -m dnd_tool.prototype
```

Bedienung: Mausrad zoomt, Ziehen auf der Karte verschiebt den Ausschnitt, Ziehen am Token bewegt es (nur DM-Fenster). `H` schaltet die Spieler-Sichtbarkeit des markierten Tokens um. `Esc` beendet das Vollbild des Spielerfensters.

## Tests und Lint

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check .
```
