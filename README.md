# dnd-tool

D&D Tool (Python 3.14, PySide6). Module: `core`, `vision`, `storage`, `ui_dm`, `ui_player`.

## Setup (Windows, PowerShell)

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -e ".[dev]"
```

## Starten

DM-Fenster und Spielerfenster. Ohne Kartenpfad fragt beim Start ein Dateidialog nach der Karte (Abbrechen beendet ohne Fehler):

```powershell
.venv\Scripts\python -m dnd_tool [Kartenpfad]
```

Mit zweitem Bildschirm startet das Spielerfenster dort im Vollbild, sonst als normales Fenster. Die Spieler sehen die Karte erst nach dem Aufdecken.

Bedienung:
- Mausrad zoomt, Ziehen auf der Karte verschiebt den Ausschnitt des DM-Fensters.
- Spieler-Ausschnitt (blauer Rahmen im DM-Fenster): mittlere Maustaste oder Umschalt+Linksziehen verschiebt ihn, Umschalt+Mausrad zoomt die Spieler. Knöpfe „Spieler: hierher“, „Spieler: ganze Karte“, „Spieler: Vollbild“. Das Spielerfenster selbst ist nicht bedienbar.
- Die Karte folgt der Fenstergröße, der Ausschnitt bleibt dabei gleich.
- Ziehen am Token bewegt es (nur DM-Fenster). Die Spieler sehen die Bewegung live. Mit Grid rastet es beim Loslassen ein, auch mehrere markierte Tokens gemeinsam.
- Werkzeugleiste im DM-Fenster: „Sichtbarkeit umschalten (H)“ für markierte Tokens, „Alles aufdecken“, „Alles zudecken“.
- `Esc` beendet das Vollbild des Spielerfensters. Schließen des DM-Fensters beendet die Anwendung.

Tokens: Erst „Grid kalibrieren“, dann Rechtsklick auf die Karte → „Token hier anlegen“. Neue Tokens sind für die Spieler zunächst versteckt. Rechtsklick auf ein Token: Größe, Farbe, Bild wählen oder entfernen, Sichtbarkeit, Löschen. Token-Bilder gehören nach `assets\tokens\` und werden rund mit Rand in der Token-Farbe gezeigt. `Entf` löscht markierte Tokens.

Szenen (K7): „Speichern“ (Strg+S) und „Speichern unter …“ legen die Szene unter `szenen/<Name>/scene.json` ab. Die Karte wird nur referenziert, nicht kopiert. „Szene laden …“ zeigt die gespeicherten Szenen. Nach dem Laden bleibt das Spielerfenster schwarz, bis „Szene zeigen“ geklickt wird. Bei ungespeicherten Änderungen fragt das Tool vor Kartenwechsel, Laden und Schließen. Alle 30 Sekunden sichert das Tool ungespeicherte Änderungen automatisch (`autosave.json`, nicht in Git) und bietet die Sicherung beim Laden bzw. beim nächsten Start an.

## Tests und Lint

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check .
```
