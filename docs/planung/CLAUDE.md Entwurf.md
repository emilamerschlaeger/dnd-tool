---
zweck: Entwurf der CLAUDE.md für das Code-Repository, enthält Projektkontext, Arbeitsregeln und Workflow für Claude Code
sichtbarkeit: intern - Claude entwirft, Emil gibt frei, nach Freigabe schreibt Claude den Text 1:1 als CLAUDE.md in den Repo-Root (E-030)
---
# CLAUDE.md Entwurf

Der Inhalt unter der Linie ist der Text für die Datei `CLAUDE.md` im Repo-Root. Claude Code liest sie beim Start automatisch. [Sicher] Alles über der Linie gehört nicht in die Repo-Datei.

Wichtig: Seit E-030 überträgt Claude den Text nach deinem Haken selbst in die Repo-`CLAUDE.md` und hakt die Zeile mit `(Claude)` ab. Den Commit machst du.

## Freigabe durch Emil
- [x] Arbeitsregeln und Workflow geprüft
- [x] Pfade in der Pflichtlektüre an die Repo-Struktur angepasst (siehe [[Offene Fragen]] Q-07)
- [x] Sprachregel bestätigt (inhaltlich bereits entschieden über Q-10, E-016)
- [x] Aktuelle Fassung (Stand 2026-11-13, zweite Durchsicht) ins Repo als `CLAUDE.md` kopiert

Anmerkungen Emil:

Umgesetzt (Claude, 2026-11-13): Python 3.14, Quadratraster und Ersatzbildschirm ergänzt. Erklärtiefe nach Q-08 in den Arbeitsstil aufgenommen. Workflow Schritt 7 nach E-015 (Chronik über Git) angepasst.

Umgesetzt (Claude, 2026-11-13, zweite Durchsicht): Modulliste mit `storage` ergänzt (E-021), getrennte Kameras (E-022), Windows 11 (E-023), Fenstermodus als Standard bis Januar (Q-11). Kopier-Haken auf die aktuelle Fassung umgestellt.

## Änderung (Claude, 2026-11-14), noch nicht freigegeben
Nach Regel 6 als eigener Abschnitt. Deine Haken oben gelten für die Fassung vom 2026-11-13.
- Pflichtlektüre: Die Pfade zeigten auf `docs/<Datei>.md`, die Dateien liegen aber im Unterordner. [Sicher] Mit den alten Pfaden findet Claude Code die Pflichtlektüre nicht. Jetzt steht der Planungsordner einmal oben, darunter nur die Dateinamen. Ordner ist `docs/planung/` (E-029).
- Reihenfolge: Diese Fassung erst ins Repo kopieren, wenn der Ordner umbenannt ist. Sonst stimmen die Pfade wieder nicht.
- Pflichtlektüre um `Features und Integrationen.md` ergänzt. Workflow Schritt 1 und die Definition of Done brauchen Feature-IDs und Akzeptanzkriterien aus dieser Datei.
- Regel neu: `.obsidian/` im Planungsordner nie verändern.
- Regel neu: Token-Notizen (T6, E-026) sind DM-Daten.
- Falls du die Pfade in der Repo-Datei schon selbst angepasst hast: Die Fassung unten ersetzt sie vollständig.

- [x] Änderung geprüft
- [x] Neue Fassung ins Repo geschrieben (Claude, 2026-11-14)

Umgesetzt (Claude, 2026-11-14): Repo-`CLAUDE.md` mit der freigegebenen Fassung überschrieben (E-030). Noch nicht committet.

## Änderung (Claude, 2026-11-14, E-030), noch nicht freigegeben
- Regel neu: Claude Code ändert die `CLAUDE.md` nie selbst. Änderungen laufen über diesen Entwurf. [Wahrscheinlich] Sonst laufen Repo-Datei und Entwurf auseinander.
- Text für die Regelliste unter der Linie: `- Die CLAUDE.md nie selbst ändern. Änderungen laufen über docs/planung/CLAUDE.md Entwurf.md und Emils Freigabe.`
- Nach deinem Haken trägt Claude die Regel unten ein und schreibt die Repo-Datei neu.

- [ ] Änderung geprüft
- [ ] Neue Fassung ins Repo geschrieben (Claude)

Umgesetzt (Claude, 2026-11-14, nach dem ersten Commit): Der Kopfbereich dieser Datei (Frontmatter, Freigaben, Änderungsabschnitt) war gelöscht. Die `CLAUDE.md` im Repo ist dagegen noch die alte Fassung mit den Pfaden `docs/<Datei>.md`. [Vermutung] Beim Kopieren wurde der falsche Teil ausgeschnitten. Claude hat den Kopfbereich wiederhergestellt, der Text unter der Linie ist unverändert. Falls das Löschen Absicht war, schreib es in `Anmerkungen Emil:`.

---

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
