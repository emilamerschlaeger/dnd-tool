# dnd-tool

D&D Tool (Python 3.14, PySide6). Module: `core`, `vision`, `storage`, `ui_dm`, `ui_player`.

## Setup (Windows, PowerShell)

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -e ".[dev]"
```

## Starten

Noch kein Startbefehl, weil es noch keinen GUI-Code gibt.

## Tests und Lint

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check .
```
