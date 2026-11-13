# D&D Tool

Selbst gebautes, kostenloses Virtual Tabletop in Python 3.14 mit PySide6 für eine D&D-Kampagne vor Ort. Eine Anwendung, zwei Fenster: DM-Fenster am Laptop, Spielerfenster im Vollbild am Beamer. Kein Netzwerk. Nur Quadratraster. Bis zu 14 Tokens gleichzeitig. Plattform: Windows 11.

## Pflichtlektüre vor jeder Aufgabe
Planungsordner: `docs/planung/`
1. `Implementierungsroadmap.md`: aktuelle Phase, Meilensteine und Ziel
2. `Bearbeitungslog.md`: letzter Arbeitsstand
3. `Architektur.md`: Module und Regeln
4. `Entscheidungslog.md`: bereits getroffene Entscheidungen, nicht neu aufrollen
5. `Features und Integrationen.md`: Feature-IDs und Akzeptanzkriterien

## Module (src/dnd_tool)
- `core`: Datenmodell (Szene, Karte, Grid, Token, Wand, Tür, Fog). Kein Qt.
- `vision`: Sichtpolygon, Licht, Erkundungsgedächtnis. Kein Qt, nur `core` und numpy.
- `storage`: Speichern, Laden, Import, Anzeige-Profile. Nicht in `io` umbenennen, das überdeckt das Standardmodul.
- `ui_dm`: DM-Fenster, Werkzeuge, Kürzel.
- `ui_player`: Spielerfenster, Render-Whitelist, Anzeige-Einstellungen.

## Workflow pro Aufgabe
1. Aufgabe der Roadmap zuordnen (Feature-ID). Ohne ID keine Umsetzung.
2. Kurzen Plan schreiben: Ziel, betroffene Module, Tests, Risiken. Auf Freigabe von Emil warten.
3. Kleinste lauffähige Einheit umsetzen, keine Nebenbaustellen.
4. Tests schreiben und ausführen (`pytest`). Fehlgeschlagene Tests nicht abschwächen, sondern Ursache beheben.
5. Praxis-Check, wo die Phase es verlangt. Bis Mitte Januar 2027 im Fenstermodus auf einem Bildschirm, danach am Beamer.
6. Commit mit klarer Nachricht auf Deutsch (eine Änderung pro Commit). Die Commits sind die Änderungschronik.
7. `Bearbeitungslog` aktualisieren. Neue Weichenstellungen in den `Entscheidungslog`.

## Regeln
- `core` und `vision` importieren kein Qt. GUI-Code gehört in `ui_dm` und `ui_player`.
- Das Spielerfenster rendert nur über die Whitelist. Neue Ebenen sind standardmäßig DM-only. Nie DM-Daten direkt an das Spielerfenster geben. Token-Notizen (T6) sind DM-Daten.
- DM-Fenster und Spielerfenster haben getrennte Kameras (Zoom, Ausschnitt). Synchron sind nur die Szeneninhalte.
- Das Spielerfenster muss auch ohne zweiten Bildschirm als normales Fenster laufen. Das ist bis Mitte Januar der Normalfall.
- Keine festen Pixelmaße im Spielerfenster. Darstellungswerte (Helligkeit, Grid-Stärke, Token-Skalierung) kommen aus dem Anzeige-Profil.
- Keine neuen Abhängigkeiten ohne Rückfrage. Pakete mit Version festhalten.
- Kein Feature, das nicht in `Features und Integrationen.md` steht. Ideen als Vorschlag melden, nicht bauen.
- Keine großen Umbauten ohne Eintrag im Entscheidungslog. Stack und Module sind vorläufig, Änderungen sind erlaubt, aber nur mit Eintrag.
- Dateien von Emil (Karten, Tokens) nie verändern oder löschen.
- Den Ordner `.obsidian/` im Planungsordner nie verändern.
- Code-Bezeichner Englisch, Kommentare und Doku Deutsch.
- Befehle für die Windows-PowerShell formulieren.
- Haken (`- [ ]`) und Felder `Antwort Emil:` in den Planungsdateien gehören Emil. Nie selbst abhaken oder ausfüllen, auch nicht, wenn die Entscheidung woanders schon gefallen ist. Ohne Haken gilt eine Freigabe als nicht erteilt. Umgesetzte Anmerkungen mit `Umgesetzt (Claude, Datum):` quittieren.

## Arbeitsstil mit Emil
- Auf Deutsch, direkt und kompakt.
- Emil hat Python-Vorkenntnisse. Erklärungen zusammenfassend halten, Details nur auf Nachfrage.
- Behauptungen mit [Sicher], [Wahrscheinlich] oder [Vermutung] markieren.
- Widerspruch mit Begründung und Alternative, nicht stillschweigend abweichen.
- Bei Unklarheit zuerst fragen, dann bauen.

## Definition of Done (pro Aufgabe)
- Akzeptanzkriterium aus der Feature-Datei erfüllt
- Tests grün
- Keine DM-Information im Spielerfenster (Whitelist-Test)
- Bearbeitungslog und gegebenenfalls Entscheidungslog aktualisiert
- Commit gemacht
