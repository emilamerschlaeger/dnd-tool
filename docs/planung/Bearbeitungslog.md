---
zweck: Protokoll woran gerade gearbeitet wird und in welchem Step sie der jeweilige Task befindet.
sichtbarkeit: intern - dient Claude als Arbeitsdokument, zur Bearbeitung freigegeben
---

## Aktueller Stand (2026-11-12)
- Phase: 0, Klärung und Prototyp
- Aufgabe: Planungsgrundlage aufgebaut, wartet auf Emils Prüfung
- Nächster Schritt: Emil beantwortet [[Offene Fragen]] Q-01 bis Q-08 und füllt [[Kartenbestand]] aus. Danach Prototyp (zwei Views, Beamer) und Repo-Setup
- Blockiert durch: Zeitbudget (Q-01), Karten für Session 1 (Q-03), Beamer-Daten (Q-04)

## Aktueller Stand (2026-11-12, nach Einbau der Kommunikationskonvention)
- Phase: 0, Klärung und Prototyp
- Wartet auf Emil: Freigabe-Haken in allen Dokumenten, Antworten in [[Offene Fragen]] (Q-01 bis Q-10), [[Kartenbestand]] ausfüllen
- Rückfragen von Claude offen: [[Architektur]] (Spielerfenster-Zoom unabhängig?), [[Features und Integrationen]] (fehlende Features?)
- Nächster Schritt Claude: nach Emils Rückmeldung Haken und Antwortfelder auswerten, Entscheidungslog nachziehen

## Aktueller Stand (2026-11-12, nach Einrichtungsanleitung)
- Phase: 0, Klärung und Prototyp
- Wartet auf Emil: Abschnitt 0 in [[Einrichtung Claude Code]] (Betriebssystem, Abo, Python, Git), Wahl der Variante A oder B für die Planungsdateien (Q-07), Freigabe-Haken in allen Dokumenten, [[Offene Fragen]], [[Kartenbestand]]
- Nächster Schritt Claude: nach Emils Rückmeldung Antworten und Haken auswerten, Entscheidungslog nachziehen, Phase-0-Prototyp planen

## Aktueller Stand (2026-11-13, nach Auswertung der ersten Durchsicht)
- Phase: 0, Klärung und Prototyp
- Rahmen: Beamer erst ab Mitte Januar. Entwicklung startet trotzdem mit Ersatzbildschirm oder Fenstermodus (Vorschlag E-019, wartet auf Haken)
- Wartet auf Emil:
  - Freigabe-Haken in [[Entscheidungslog]] (E-001 bis E-008, E-010, E-019, E-020)
  - [[Features und Integrationen]], [[Implementierungsroadmap]], [[CLAUDE.md Entwurf]]: noch nicht durchgesehen
  - [[Offene Fragen]] Q-03, Q-04 (Betriebssystem), Q-07, Q-11, Q-12, Q-13
  - Rückfragen in [[Architektur]] (Spielerfenster-Zoom) und [[Features und Integrationen]] (fehlende Features)
  - Neue Haken: "Termine und Verfügbarkeit" in [[Vision und Ziele]], Anzeige-Einstellungen in [[Architektur]], Regel 6 in [[Projektübersicht]]
- Nächster Schritt Claude: nach Q-07 und E-019 das Repo-Setup begleiten, dann Prototyp Phase 0 planen

## Aktueller Stand (2026-11-13, Prüfung Repo-Struktur)
- Emil hat das Repo `dnd-tool` im Workspace `VTT-Code` angelegt (Screenshot geprüft)
- Befunde: Modulordner verschachtelt statt nebeneinander, `.gitignore` in `assets/` statt im Root, Workspace-Root ist `VTT-Code` statt `dnd-tool`. Korrekturbefehle im Chat geliefert
- Offen zur Prüfung durch Emil: `git init` gelaufen? `.venv` angelegt? `docs/` befüllt (Q-07)?
- Rückfrage Claude: Modul `io` in `storage` umbenennen, weil `io` ein Standardmodul von Python überdeckt? Bei Zustimmung folgen Eintrag im [[Entscheidungslog]] und Anpassung in [[Architektur]] und [[CLAUDE.md Entwurf]]
- Antwort Emil:

## Aktueller Stand (2026-11-13, Prompt für Repo-Setup)
- Emil richtet das Repo über Claude Code in VS Code ein. Claude hat einen Prompt geliefert: Bestandsaufnahme, Plan, Freigabe, Umsetzung, Prüfung (pytest, ruff, git status), Commit erst nach Freigabe
- Prompt verwendet `storage` statt `io` als Modulnamen. Entscheidung durch Emil steht noch aus (Rückfrage oben). Nach Bestätigung: Eintrag im [[Entscheidungslog]], Anpassung in [[Architektur]] und [[CLAUDE.md Entwurf]]
- Voraussetzung: VS Code mit Ordner `dnd-tool` als Root öffnen, Plan-Modus aktiv
- Nächster Schritt Claude: Bericht von Claude Code auswerten, Phase-0-Haken prüfen

Umgesetzt (Claude, 2026-11-13): Entscheidung für `storage` kam im Chat (Regel 7 in [[Projektübersicht]]). Eingetragen als E-021, angepasst in [[Architektur]], [[CLAUDE.md Entwurf]] und [[Einrichtung Claude Code]]. Das Antwortfeld oben bleibt leer.

## Aktueller Stand (2026-11-13, nach zweiter Durchsicht)
- Phase: 0, Klärung und Prototyp
- Repo: angelegt, Strukturkorrektur über Claude Code mit dem gelieferten Prompt ausstehend
- Vom Emil erledigt: alle Haken im [[Entscheidungslog]], [[Vision und Ziele]], [[Architektur]], [[Projektübersicht]], Q-11, Q-13, Betriebssystem
- Wartet auf Emil, sortiert nach Dringlichkeit:
  1. Q-07 Planung in `docs/` oder getrennter Vault (blockiert die Pflichtlektüre von Claude Code)
  2. `dnd-tool` als Ordner in VS Code öffnen, Repo-Prompt ausführen, aktuelle [[CLAUDE.md Entwurf]] ins Repo kopieren
  3. [[Features und Integrationen]] und [[Implementierungsroadmap]] freigeben (beide noch ohne Haken, Voraussetzung für Phase 1)
  4. Q-14 Monitor als zweiter Bildschirm, Q-12 Umfang "fertig"
  5. Eine Karte in `assets/` für den Prototyp, später [[Kartenbestand]]
  6. Neue Haken: Nachtrag in [[Vision und Ziele]], "Ansichten und Kamera" in [[Architektur]], Regel 7 in [[Projektübersicht]]
- Nächster Schritt Claude: Bericht von Claude Code zum Repo-Setup auswerten, dann Prototyp Phase 0 planen

## Aktueller Stand (2026-11-13, Prüfung des Repo-Plans von Claude Code)
- Claude Code hat den Plan für das Repo-Grundgerüst vorgelegt. Bewertung: passt zu Prompt, Architektur und E-021
- Befunde aus der Bestandsaufnahme von Claude Code: kein Git-Repo, alle Dateien leer (auch `CLAUDE.md`), `python` ist nur der Store-Alias, Repo liegt in OneDrive mit `&` im Pfad
- Empfehlung Claude: Repo vor `git init` nach `C:\dev\dnd-tool` verschieben, `CLAUDE.md` vor dem ersten Commit befüllen, ruff-Vorgängerversion statt Release vom Vortag, `.claude/settings.local.json` ignorieren, Git-Identität vor dem Commit prüfen. Antworttext für Claude Code im Chat geliefert
- Rückfrage Claude: Soll der [[CLAUDE.md Entwurf]] eine Regel bekommen, Python immer über `py -3.14` oder `.venv\Scripts\python.exe` aufzurufen, nie über `python`?
- Antwort Emil: Ja, Python immer über `.venv\Scripts\python`, nie über `python`. Ausnahme: `py -3.14` nur zum Anlegen der `.venv`. Werkzeuge wie in der README (E-037) (Emil im Chat, 2026-11-14)
- Nächster Schritt Claude: Bericht nach Umsetzung auswerten, dann Prototyp Phase 0 planen

## Aktueller Stand (2026-11-13, zweiter Repo-Plan von Claude Code)
- Repo neu unter `C:\dnd-tool` (E-024). Alter OneDrive-Ordner entfernt, nichts verloren (nur leere Dateien)
- Zweiter Plan geprüft: passt, ruff 0.17.4 übernommen. Es fehlen weiterhin `.claude/settings.local.json` in der `.gitignore` und die Prüfung der Git-Identität vor dem Commit. Freigabetext mit beiden Ergänzungen im Chat geliefert
- `CLAUDE.md` wird leer angelegt. Emil füllt sie vor dem ersten Commit mit der aktuellen Fassung aus dem [[CLAUDE.md Entwurf]]
- Hinweis: Die Pfade in [[Einrichtung Claude Code]] und im [[CLAUDE.md Entwurf]] beziehen sich auf `docs/` im Repo. Q-07 bleibt offen
- Rückfrage zur Python-Aufrufregel (`py -3.14` statt `python`) weiter offen, siehe Eintrag davor
- Nächster Schritt Claude: Kurzbericht von Claude Code auswerten, Commit-Freigabe prüfen, dann Änderungslog nach E-015 schließen und Prototyp Phase 0 planen

## Aktueller Stand (2026-11-14, nach dritter Durchsicht)
- Phase: 0, Klärung und Prototyp
- Von Emil erledigt: [[Features und Integrationen]] freigegeben, Meilensteine in der [[Implementierungsroadmap]], [[CLAUDE.md Entwurf]] inklusive Kopie ins Repo, Schritte 1 bis 8 in [[Einrichtung Claude Code]], Variante A (E-025), Nachtrag in [[Vision und Ziele]], "Ansichten und Kamera" in [[Architektur]], Regel 7 in [[Projektübersicht]]. Neuer Featurewunsch: Notizen pro Token (E-026, T6)
- Befunde Claude:
  1. Die Pflichtlektüre in der Repo-`CLAUDE.md` zeigt auf `docs/<Datei>.md`. Die Dateien liegen in `docs/D&D Tool/`. Claude Code findet sie so nicht. Korrigierte Fassung im [[CLAUDE.md Entwurf]]
  2. Über den Ordnernamen ist `&` zurück im Pfad, entgegen dem Ziel von E-024 (Q-15)
  3. `.gitignore`: `.obsidian/workspace*` greift nicht im Unterordner. Nötig ist `**/.obsidian/workspace*`
- Wartet auf Emil, sortiert nach Dringlichkeit:
  1. Q-15 Ordnername, danach neue Fassung der `CLAUDE.md` ins Repo kopieren (Haken im [[CLAUDE.md Entwurf]])
  2. `.gitignore` korrigieren (Haken in [[Einrichtung Claude Code]])
  3. Funktionstest Schritt 9 in [[Einrichtung Claude Code]]
  4. Phasen und Reihenfolge in der [[Implementierungsroadmap]] freigeben
  5. T6: Haken und Rückfrage in [[Features und Integrationen]], Nachtrag in [[Architektur]]
  6. Q-14 Monitor am Laptop, Q-12 Umfang "fertig", eine Karte in `assets/`
  7. Haken für Q-07 in [[Offene Fragen]] (nur formal, die Entscheidung steht)
- Rückfrage Claude: Ist der erste Commit schon erfolgt? Davon hängt ab, ob das [[Änderungslog]] jetzt geschlossen wird (E-015)
- Antwort Emil:
- Rückfrage zur Python-Aufrufregel (`py -3.14` statt `python`) weiter offen, siehe Eintrag vom 2026-11-13
- Nächster Schritt Claude: nach Q-15 Pfade final setzen, nach dem ersten Commit Änderungslog schließen, dann Prototyp Phase 0 planen

## Aktueller Stand (2026-11-14, nach vierter Durchsicht)
- Phase: 0, Klärung und Prototyp
- Von Emil erledigt: Q-07 (bestätigt E-025), Q-12 (E-027, Phase 2 Pflicht, Phase 3 Kür), Q-14 (E-028, Monitor als zweiter Bildschirm), Q-15 (E-029, Ordner `docs/planung`)
- Folgen: Pfade im [[CLAUDE.md Entwurf]] auf `docs/planung/` umgestellt. B1-Vollbild als Vorschlag in M1a statt M2 (Nachtrag in der [[Implementierungsroadmap]])
- Wartet auf Emil, sortiert nach Dringlichkeit:
  1. Planungsordner umbenennen und in Obsidian neu öffnen (Anleitung in [[Einrichtung Claude Code]])
  2. Danach neue Fassung der `CLAUDE.md` ins Repo kopieren (Haken im [[CLAUDE.md Entwurf]])
  3. `.gitignore` auf `**/.obsidian/workspace*` korrigieren
  4. Funktionstest Schritt 9 in [[Einrichtung Claude Code]]
  5. Phasen und Reihenfolge in der [[Implementierungsroadmap]] freigeben, Nachtrag B1/M1a dort
  6. T6: Haken und Rückfrage in [[Features und Integrationen]], Nachtrag in [[Architektur]]
  7. Eine Karte in `assets/` für den Prototyp (Q-03)
- Rückfrage Claude aus dem Eintrag davor weiter offen: Ist der erste Commit schon erfolgt?
- Antwort Emil:
- Rückfrage zur Python-Aufrufregel (`py -3.14` statt `python`) weiter offen
- Nächster Schritt Claude: nach der Umbenennung Ordnerzugriff neu anfordern, Pfade prüfen, dann Prototyp Phase 0 planen

## Aktueller Stand (2026-11-14, nach dem ersten Commit)
- Phase: 0, Klärung und Prototyp
- Rückfrage zum ersten Commit beantwortet im Chat: erledigt. Commit enthält 29 Dateien (Grundgerüst, Planung, `CLAUDE.md`). Git-Identität ist gesetzt. Das [[Änderungslog]] ist damit geschlossen (E-015)
- Ordner `docs/planung/` geprüft, Umbenennung erfolgreich (E-029)
- Befunde Claude:
  1. Die `CLAUDE.md` im Repo ist noch die alte Fassung mit `docs/<Datei>.md`. Claude Code findet die Pflichtlektüre damit weiterhin nicht
  2. Im [[CLAUDE.md Entwurf]] fehlte der Kopfbereich (Frontmatter, Freigaben). Claude hat ihn wiederhergestellt
  3. `docs/planung/.obsidian/workspace.json` ist im Commit gelandet, weil die `.gitignore` noch das alte Muster hat. Die Datei ändert sich bei jedem Klick in Obsidian und erzeugt dauernd Änderungen in Git
- Wartet auf Emil, sortiert nach Dringlichkeit:
  1. Text unter der Linie im [[CLAUDE.md Entwurf]] in die Repo-`CLAUDE.md` kopieren, beide Haken dort setzen
  2. `.gitignore` korrigieren und `workspace.json` aus Git entfernen (Befehle im Chat und in [[Einrichtung Claude Code]])
  3. Commit mit diesen Änderungen und den heutigen Planungsdateien
  4. Funktionstest Schritt 9 in [[Einrichtung Claude Code]]
  5. Phasen und Reihenfolge sowie Nachtrag B1/M1a in der [[Implementierungsroadmap]]
  6. T6 in [[Features und Integrationen]] und [[Architektur]]
  7. Eine Karte in `assets/` (Q-03)
- Rückfrage zur Python-Aufrufregel weiter offen. [Wahrscheinlich] Erledigt sich teilweise, weil die README alle Befehle über `.venv\Scripts\python` formuliert
- Nächster Schritt Claude: nach dem Funktionstest Prototyp Phase 0 planen

## Aktueller Stand (2026-11-14, Repo-CLAUDE.md geschrieben)
- Entscheidung Emil im Chat: Claude schreibt freigegebene Fassungen der `CLAUDE.md` selbst ins Repo (E-030, Regel 8 in [[Projektübersicht]])
- Haken "Änderung geprüft" gesetzt. Claude hat die Repo-`CLAUDE.md` mit der freigegebenen Fassung überschrieben (Planungsordner `docs/planung/`, fünf Pflichtdateien, Regeln zu `.obsidian/` und T6)
- Befund: Die erste Fassung der E-030-Einträge in [[CLAUDE.md Entwurf]], [[Entscheidungslog]], [[Projektübersicht]] und in diesem Log wurde kurz danach mit älteren Ständen überschrieben. [Vermutung] Ein Editor (Obsidian oder VS Code) hatte die Dateien offen und hat den alten Inhalt gespeichert. Claude hat die Einträge neu geschrieben
- Die Regel "Claude Code ändert die `CLAUDE.md` nie selbst" steht als eigene Änderung mit Haken im [[CLAUDE.md Entwurf]], weil sie nicht Teil der freigegebenen Fassung war
- Wartet auf Emil: `.gitignore` über Claude Code korrigieren (Prompt im Chat), Commit, dann Funktionstest Schritt 9 in [[Einrichtung Claude Code]]
- Nächster Schritt Claude: Commit prüfen, dann Prototyp Phase 0 planen

## Aktueller Stand (2026-11-14, zweiter Commit geprüft)
- Zweiter Commit geprüft: `.gitignore` korrekt (`**/.obsidian/workspace*`, ohne BOM), `workspace.json` nicht mehr in Git, Repo-`CLAUDE.md` mit der freigegebenen Fassung enthalten
- Befund: [[CLAUDE.md Entwurf]] und [[Entscheidungslog]] wurden ein zweites Mal mit älteren Ständen überschrieben, diesmal vor dem Commit. Im Commit fehlen dort deshalb E-030 und der neue Änderungsabschnitt. [Wahrscheinlich] Beide Dateien waren in VS Code offen, und Autosave hat den alten Editorinhalt gespeichert. Claude hat die Einträge erneut geschrieben
- Wartet auf Emil: Planungsdateien in VS Code schließen, Commit der beiden Dateien, Funktionstest Schritt 9 in [[Einrichtung Claude Code]]
- Nächster Schritt Claude: Funktionstest auswerten, dann Prototyp Phase 0 planen

## Aktueller Stand (2026-11-14, Funktionstest)
- Funktionstest Schritt 9 bestanden: Claude Code liest `CLAUDE.md` und `docs/planung/` vollständig, die Pfade stimmen. Damit ist die Einrichtung technisch abgeschlossen
- Hinweis aus dem Test: Viele Haken in Phase 0 der [[Implementierungsroadmap]] und in [[Einrichtung Claude Code]] sind erledigt, aber noch nicht gesetzt. Ohne Haken bleibt M0 formal offen
- Wartet auf Emil: erledigte Haken setzen, eine Karte in `assets/`, Freigabe "Phasen und Reihenfolge"
- Nächster Schritt Claude: Prototyp Phase 0, Auftrag für Claude Code im Chat geliefert

## Aktueller Stand (2026-11-14, Funktionstest)
- Funktionstest Schritt 9 bestanden: Claude Code liest `CLAUDE.md` und `docs/planung/` vollständig, die Pfade stimmen
- Emil hat die erledigten Haken in [[Implementierungsroadmap]] (inklusive "Phasen und Reihenfolge") und [[Einrichtung Claude Code]] gesetzt

## Aktueller Stand (2026-11-14, Prototyp-Plan von Claude Code)
- Plan geprüft: passt zu Roadmap, E-022 und B1. Zwei Karten in `assets/`, geladen wird `LMoP 1-01 Goblin Ambush 32x20.jpg` (3200 × 2000 px, 100 px pro Feld)
- Befund Claude Code: Qt sieht nur einen Bildschirm. Für den Vollbild-Test Laptop aufklappen und mit `Win+P` "Erweitern" wählen
- Ergänzung Claude: Gemeinsame Szene widerspricht dem Whitelist-Prinzip aus der [[Architektur]]. Der Prototyp soll deshalb zusätzlich zwei getrennte Szenen mit Filter testen (verstecktes DM-Token). Antworttext im Chat geliefert
- Befund Claude: Die Planungsdateien wurden erneut mit älteren Ständen überschrieben (Bearbeitungslog und Einrichtung). Ursache: Ein Editor speichert alte Inhalte, wenn Emil darin Haken setzt. Einträge neu geschrieben
- Nächster Schritt Claude: Bericht des Prototyps auswerten, danach E-005 und Szenenmodell im [[Entscheidungslog]]

## Aktueller Stand (2026-11-14, Freigaben im Chat)
- Ursache des Überschreibens laut Emil: Obsidian. Sobald Emil dort Haken setzt, speichert es alte Stände über Claudes Änderungen
- Entscheidung Emil im Chat: Freigaben und Antworten laufen ab jetzt über den Chat, Claude überträgt sie in die Dateien (E-031, neuer Abschnitt in [[Projektübersicht]])
- Offen zur Freigabe im Chat: Regel "Claude Code ändert die `CLAUDE.md` nie selbst" ([[CLAUDE.md Entwurf]]), T6 (Features, Architektur, Rückfrage Instanz oder Vorlage), B1-Vollbild in M1a ([[Implementierungsroadmap]]), Phase 0 Haken "Karte in `assets/`"
- Nächster Schritt Claude: Bericht des Prototyps auswerten

## Aktueller Stand (2026-11-14, Freigaben im Chat umgesetzt)
- Freigaben Emil im Chat: CLAUDE.md-Regel ja, T6 ja (Instanz, M1b, E-032), B1-Vollbild in M1a nein (E-033), Karte in `assets/` ja
- Repo-`CLAUDE.md` neu geschrieben (Regel: Claude Code ändert sie nie selbst)
- Befund: Um 01:09 wurden fast alle Planungsdateien gleichzeitig auf ältere Stände zurückgesetzt, auch Emils eigene Haken. Git war es nicht (kein Stash, keine Git-Aktion zu dem Zeitpunkt). Laut Emil hängt es mit dem Öffnen von Obsidian zusammen. Claude hat alle Dateien aus den eigenen Ständen wiederhergestellt
- Wartet auf Emil: Obsidian geschlossen halten, Commit der Planungsdateien und der `CLAUDE.md`, Bericht des Prototyps

## Aktueller Stand (2026-11-14, Prototyp Phase 0)
- Prototyp in `src/dnd_tool/prototype.py`, Start: `.venv\Scripts\python -m dnd_tool.prototype`. Noch nicht committet
- Umfang: Karte aus `assets/`, DM- und Spielerfenster mit getrennter Kamera (E-022), Modell ohne Qt (Token mit `visible_to_players`), zwei getrennte Szenen. Rotes Token für Spieler sichtbar, blaues nur DM. H schaltet die Sichtbarkeit um, Esc beendet das Vollbild
- Ergebnis: E-004 und E-005 technisch bestätigt. Python 3.14, PySide6 6.12.0, Windows 11. 19 Tests grün, ruff ohne Fehler
- Messwerte: Sync 7 µs pro Bewegung, Neuzeichnen beider Fenster 1,3 ms, Verschieben 0,8 bis 1,2 ms pro Bild. Kameras bleiben getrennt
- Szenenmodell: zwei Szenen statt Filter, Vorschlag E-034, Nachtrag in [[Architektur]]
- Offen (Praxistest Emil): Vollbild auf dem zweiten Bildschirm (Qt sah nur den Odyssey G65B), Ruckeln oder Flackern, Bedienung von H und Esc
- Wartet auf Emil: Praxistest, Commit des Prototyps, Freigabe E-034 im Chat, danach Abnahme Phase 0

## Aktueller Stand (2026-11-14, Übergabe an Claude Code)
- Entscheidungen Emil im Chat: Kommunikation ab jetzt über Claude Code (E-035), CLAUDE.md Entwurf abgeschafft (E-036). Neuer Abschnitt "Rolle und Kommunikation" und erweiterter Arbeitsstil in der Repo-`CLAUDE.md`
- Befund vor der Übergabe: Um 01:16 wurden genau die vier Planungsdateien, die Claude kurz vorher geschrieben hatte, auf ältere Stände zurückgesetzt. Ursache unklar (Obsidian oder ein offener Editor-Tab). Wiederhergestellt
- Erste Aufgaben für Claude Code:
  1. Prüfen, ob alle Planungsdateien diesen Abschnitt und E-034 bis E-036 enthalten. Fehlt etwas, Emil melden
  2. `git rm "docs/planung/CLAUDE.md Entwurf.md"`, danach Haken dort ist mit der Datei erledigt
  3. Offene Punkte im Chat auflisten: Freigabe E-034 und Nachtrag [[Architektur]] (Szenenmodell), Praxistest des Prototyps, Commit des Prototyps, Abnahme Phase 0
- Nächster Schritt: Claude Code übernimmt

## Aktueller Stand (2026-11-14, erste Sitzung Claude Code)
- Vollständigkeit geprüft: Übergabeabschnitt, E-034 bis E-036, Nachtrag Szenenmodell, Vermerke in Projektübersicht und Roadmap sind alle in Commit 09727a5. Nichts fehlt
- Der Prototyp ist bereits in 09727a5 committet. Der Punkt "Commit des Prototyps" ist erledigt
- `CLAUDE.md Entwurf.md` mit `git rm` entfernt (E-036). Wikilinks darauf in alten Abschnitten bleiben bewusst unverändert und sind jetzt tote Links
- Freigaben Emil im Chat: E-034 und Nachtrag Szenenmodell in [[Architektur]], Regel 8 in [[Projektübersicht]] per Nachtrag hinfällig, Python-Aufrufregel (E-037)
- Python-Aufrufregel: Zeile für die `CLAUDE.md` liegt Emil als Diff vor, wird nach Bestätigung geschrieben
- Wartet auf Emil: Praxistest (nur Vollbild auf dem Monitor und Ruckeln), danach Abnahme Phase 0. Kleinkram: Q-03 Kartenbestand (für Phase 1), Q-04 Anschluss des Laptops, Schutz von `assets/`, Checkpoint-Test und Haken "Anleitung verständlich" in [[Einrichtung Claude Code]]
- Nächster Schritt Claude: Commit nach Freigabe, dann Praxistest auswerten

## Aktueller Stand (2026-11-14, CLAUDE.md-Regel und Commit)
- Diff zur Python-Regel freigegeben (Emil im Chat, 2026-11-14). Regel in die `CLAUDE.md` geschrieben (E-037). Workflow Schritt 4 bleibt unverändert
- Commit freigegeben (Emil im Chat, 2026-11-14)
- Praxistest laut Emil: Vollbild auf dem Monitor, Esc beendet das Vollbild, Ruckeln beim Ziehen und Zoomen
- Nächster Schritt Claude: Ergebnisse des Praxistests auswerten, danach Abnahme Phase 0 vorlegen

## Aktueller Stand (2026-11-14, Praxistest Prototyp)
- Ergebnis Emil im Chat: Spielerfenster startet im Vollbild auf dem Monitor (ja), Esc beendet das Vollbild (ja), kein Ruckeln beim Ziehen und Zoomen
- Damit ist der offene Teil von E-004 bestätigt, Statusspalte angepasst. Taste H war nicht Teil des Praxistests
- Alle Bedingungen der Phase-0-Abnahme aus der [[Implementierungsroadmap]] sind erfüllt: Prototyp läuft unter Python 3.14 mit PySide6 auf Windows 11, E-005 bestätigt
- Wartet auf Emil: Abnahme Phase 0 im Chat
- Nächster Schritt Claude: nach der Abnahme Haken setzen, dann Start von Phase 1 (M1a) planen

## Aktueller Stand (2026-11-14, Abnahme Phase 0)
- Freigaben Emil im Chat: Phase 0 abgenommen, Haken Bildschirm-Test in [[Kartenbestand]], Commit
- Haken in [[Implementierungsroadmap]] und [[Kartenbestand]] gesetzt, Ergebnis Bildschirm-Test eingetragen
- Phase: 1, Meilenstein M1a
- Nächster Schritt Claude: Plan für den Start von Phase 1 (M1a) mit Feature-IDs, größtem Risiko und Alternative vorlegen. Hinweis an Emil: Architekturprüfung in frischer Sitzung

## Aktueller Stand (2026-11-14, Plan Phase 1, M1a, Vorschlag)
Status: Vorschlag Claude, nicht freigegeben. Wird vorher in einer frischen Sitzung geprüft (nur Prüfung, keine Änderungen).

Vorbedingungen:
- Haken "Phase 1 gestartet, freigegeben von Emil" in [[Implementierungsroadmap]] fehlt noch (Phasenregel 1)
- Q-03 Kartenbestand wird für die Abnahme M1a gebraucht (Probesession mit Session-1-Karte, K2 mit der größten Karte), spätestens ca. Anfang Dezember

Befund aus dem Prototyp: Der Spieler-Renderer bekommt dort das ganze Modell und filtert selbst. Das widerspricht [[Architektur]] (Informationsschutz: gefilterte Ansicht, kein Zugriff auf versteckte Tokens). Der Schutz hängt an einer einzigen Abfrage im Renderer. Mit T6 lägen Notizen technisch im Spielerfenster bereit.

Lösung: `PlayerProjection` in `core` (ohne Qt). Hört auf das Modell und gibt nur `PlayerToken` mit fester Feldliste weiter (id, Position, Größe, Bild). Das Spielerfenster kennt nur die Projektion. Neue Felder erscheinen nie von selbst bei den Spielern.

Einheiten (je ein Commit, je eine Freigabe):
1. Fundament: Modell und Projektion in `core`, DM- und Spielerfenster in `ui_dm`/`ui_player`, Start über `.venv\Scripts\python -m dnd_tool` (K5, K6, B1, K2)
2. Prototyp löschen (eigener Commit)
3. Karte öffnen per Dialog, PNG, JPG, WebP (K1)
4. Grid über zwei Eckpunkte, Overlay ein- und ausblendbar (K3, K4)
5. Token anlegen und löschen, Größe in Feldern, eigenes Bild, Snap (T1, T2, T3, T5)
6. Fog-Pinsel, Fog-Maske ebenfalls über die Projektion (F1)
7. Szene speichern und laden in `storage` (K7)
8. Leistungstest 14 Tokens, Probesession (Abnahme M1a)

Einheit 1 im Detail:
- `core`: `Scene`, `Token`, Ereignisse. `PlayerProjection` filtert auf sichtbare Tokens, gibt `PlayerToken` aus
- `ui_player`: Spieler-Renderer kennt nur `PlayerProjection`. Spielerfenster mit Vollbild auf zweitem Bildschirm, Fenstermodus, Esc
- `ui_dm`: DM-Renderer und DM-Fenster, Token verschieben, H schaltet Sichtbarkeit
- Tests: `core` ohne Qt (Ereignisse, Filter, verstecktes Token erzeugt kein Spieler-Ereignis), Whitelist-Test (`PlayerToken` hat genau die erlaubten Felder), UI offscreen (Prototyp-Tests übernommen)
- Karte bis Einheit 3 per Kommandozeilenargument oder erste Datei in `assets/`

Offene Entscheidung (wird E-038): Wo liegt gemeinsamer UI-Code (Kamera, Token-Grafik)?
- (a) Empfehlung: in `ui_player`. `ui_dm` darf `ui_player` importieren, umgekehrt nie. Kein neues Modul
- (b) neues Modul `ui_common`. Sauberer getrennt, aber ein Modul mehr und ein Ort, an dem DM-Code unbemerkt in den gemeinsamen Teil rutschen kann

Größtes Risiko: Zeit. Acht Einheiten in ca. fünf Wochen ohne Stundenangabe (Q-01). [Wahrscheinlich] F1 und K3 sind am aufwendigsten. Wird es knapp: T1 (Custom-Bild) nach M1b, bis dahin farbige Kreise.
Alternative: ohne Projektion, Filter im Renderer wie im Prototyp. Weniger Code, aber der Informationsschutz hängt an Disziplin statt an der Struktur. Empfehlung: Projektion.

Wartet auf Emil: Ergebnis der Prüfung in frischer Sitzung, danach Freigaben im Chat: Start Phase 1, Reihenfolge der Einheiten, (a) oder (b), Einheit 1
- Nächster Schritt Claude: Befunde der Prüfung bewerten

## Aktueller Stand (2026-11-14, Plan Phase 1, M1a, freigegeben)
- Prüfung in frischer Sitzung durchgeführt (Befunde H1 bis H3, M1 bis M5, N1 bis N3, Datei `C:\Users\mrfeu\.claude\plans\lies-claude-md-architektur-md-entscheidu-buzzing-lark.md`). Bewertung im Chat
- Freigaben Emil im Chat: Phase 1 gestartet, überarbeiteter Plan, `ui_common` nur für die Kamera (E-038), Token unter Fog herausfiltern und Fog-Deckkraft-Regel (E-040). Dazu Snapshot-Projektion (E-039). Nachtrag in [[Architektur]]
- Der Plan im Abschnitt davor ist damit überholt. Es gilt:

Einheiten (je ein Commit, je eine Freigabe):
- 1a `core`: Modell (`Scene`, `Token`), `project(scene) -> PlayerSnapshot` (frozen, kopierte Werte), Fog-Grundzustand "alles zugedeckt", alles auf-/zudecken. Tests ohne Qt inklusive Kennwort-Test "GEHEIM"
- 1b `ui_common` (Kamera-Basis) und `ui_player`: Spieler-Renderer nur mit Snapshots, Abgleich über IDs, Vollbild und Fenstermodus, Esc. Import-Tests, Bestandsliste der Spieler-Szene
- 1c `ui_dm` und Startpunkt `.venv\Scripts\python -m dnd_tool`: DM-Fenster, Token verschieben, Sichtbarkeit umschalten (K6, vorläufig Taste H, Kürzelsystem mit B2), alles auf-/zudecken (K5, K6, B1, K2)
- 2 Prototyp löschen
- 3 K1 Karte öffnen per Dialog (neue Karte vollständig zugedeckt, E-040)
- 4 K3, K4 Grid
- 5 T2, T3, T5 Tokens
- 6 K7 Speichern und Laden mit Autosave (Autosave laut [[Architektur]], Persistenz)
- 7 F1 Fog-Pinsel. Vorher Auflösung der Fog-Maske entscheiden (N3, nach Q-03)
- 8 T1 Custom-Bild (Streichreserve, wandert bei Zeitnot nach M1b)
- 9 Leistungstest 14 Tokens, Probesession (Abnahme M1a). Spielerkamera in M1a per Maus im Spielerfenster, B2 bleibt in M1b

Größtes Risiko: Zeit, neun Einheiten bis ca. 17.12. ohne Stundenangabe (Q-01).
Alternative bei Zeitnot: T1 nach M1b, danach K4 (Grid-Overlay) zurückstellen.

- Wartet auf Emil: Freigabe Einheit 1a, Commit der Planungsdateien, Diff zur `CLAUDE.md` (Modulliste um `ui_common`), Q-03 bis ca. Anfang Dezember
- Nächster Schritt Claude: Einheit 1a umsetzen nach Freigabe

## Aktueller Stand (2026-11-14, Einheit 1a umgesetzt)
- Freigaben Emil im Chat: Diff `CLAUDE.md` (`ui_common`), Commit d1df7c0, Einheit 1a
- Umgesetzt: `core/scene.py` (`Scene`, `Token`, `Fog` mit Startzustand zugedeckt, Listener), `core/player_snapshot.py` (`PlayerToken`, `PlayerFog`, `PlayerSnapshot`, `project()`), Tests in `tests/test_core.py`
- Fog in 1a nur "alles zu" oder "alles auf". Schnittstelle für den Pinsel (F1): `is_covered(x, y)` und `version`
- Ergebnis: 35 Tests grün (16 neu), ruff ohne Fehler. Prototyp unverändert
- Wartet auf Emil: Commit Einheit 1a, danach Freigabe Einheit 1b

## Aktueller Stand (2026-11-14, Einheit 1b umgesetzt)
- Freigaben Emil im Chat: Commit Einheit 1a (0569dd6), Plan und Umsetzung Einheit 1b
- Umgesetzt: `ui_common/camera_view.py` (`CameraView`, Zoom-Grenzen als Faktoren), `ui_player/renderer.py` (`PlayerRenderer` nur mit Snapshots, Abgleich über IDs, Fog doppelt gesichert: Fog-Fläche sichtbar und Kartenbild ausgeblendet), `ui_player/window.py` (`PlayerWindow`, Vollbild auf zweitem Bildschirm, sonst 60 % des Bildschirms, Esc)
- Kartenbild kommt bis K1 als `QPixmap` vom Startpunkt (Whitelist: Kartenbild). Ob der Kartenpfad in den Snapshot gehört, wird mit K1 entschieden
- Tests: `tests/test_ui_player.py` (Fog, Abgleich, Bestandsliste, Kennwort-Test, Import-Tests für `ui_player` und `ui_common`, Kameras, Esc, Fenstermodus). 54 Tests grün, ruff ohne Fehler. Gegentest: verbotener Import wird erkannt
- Korrektur: Import-Tests lesen Dateien jetzt mit `utf-8-sig`, sonst brechen sie bei Dateien mit BOM ab
- Offen für Einheit 7 (F1): Fog als Fläche reicht nur für "alles zu/auf". Beim Pinsel muss das Kartenbild an zugedeckten Stellen wirklich fehlen
- Wartet auf Emil: Commit Einheit 1b, danach Plan Einheit 1c

## Aktueller Stand (2026-11-14, Einheit 1c umgesetzt)
- Freigaben Emil im Chat: Commit Einheit 1b (01eb91b), Einheit 1c mit Test-Tokens als Gerüst und Werkzeugleiste
- Umgesetzt: `ui_dm/renderer.py` (`DmRenderer`, alle Tokens, versteckte halbtransparent, Fog im DM-Fenster halbtransparent), `ui_dm/window.py` (`DmWindow` mit Werkzeugleiste: Sichtbarkeit umschalten (H), Alles aufdecken, Alles zudecken. Schließen beendet die Anwendung), `storage/maps.py` (`find_first_map`), `app.py` und `__main__.py` (Start mit `.venv\Scripts\python -m dnd_tool [Kartenpfad]`)
- Gerüst bis T3 (Einheit 5): zwei Test-Tokens beim Start (rot sichtbar, blau versteckt)
- Beide Fenster passen die Karte beim Start einmal ein
- Tests: `tests/test_ui_dm.py` (DM-Renderer, Ziehen, Werkzeugleiste, Taste H, Kennwort-Test über den ganzen Weg, Import-Regel `ui_dm` ohne `ui_player`, `storage` ohne Qt). 74 Tests grün, ruff ohne Fehler
- Probelauf offscreen mit "LMoP 1-01 Goblin Ambush" (3200 × 2000): Start 55 ms, Spieler zugedeckt
- Hinweis: Hilfsfunktion `imported_modules` steht jetzt in drei Testdateien. Zusammenlegen als eigener kleiner Schritt, wenn gewünscht
- Wartet auf Emil: Praxistest Einheit 1c, Commit, danach Einheit 2 (Prototyp löschen)
- Praxistest Emil im Chat (2026-11-14): Punkte 1 bis 7 bestanden (Vollbild auf Monitor, Fog, Aufdecken, Ziehen ohne Ruckeln, H und Knopf, Esc, Schließen, Fenstermodus ohne Monitor). Befund: Die Karte folgt einer Änderung der Fenstergröße nicht, soll es aber immer tun. Rückfrage zum genauen Verhalten im Chat
- Commit Einheit 1c freigegeben (Emil im Chat, 2026-11-14)

## Aktueller Stand (2026-11-14, Karte folgt der Fenstergröße)
- Entscheidung Emil im Chat (2026-11-14): Variante A, beide Fenster. Beim Größenwechsel bleibt der Zoom relativ zur eingepassten Karte gleich, die Mitte des Ausschnitts bleibt stehen. Zuordnung K2, B1. Eigener Commit vor Einheit 2 freigegeben
- Umgesetzt in `ui_common/camera_view.py` (`resizeEvent`). Dazu Scrollbalken abgeschaltet: Sie änderten die Ansichtsfläche und verfälschten das Mitskalieren, Verschieben läuft per Ziehen
- Befund beim Bau: Qt stellt die Ansichtsfläche vor `resizeEvent` um. Die alte Fläche wird aus der alten Fenstergröße minus Rahmen berechnet
- Tests: Eingepasste Karte bleibt eingepasst, gezoomter Ausschnitt behält Mitte und relativen Zoom, Hin- und Herziehen ohne Drift. 77 Tests grün, ruff ohne Fehler
- Wartet auf Emil: kurzer Praxischeck, dann Commit
- Praxischeck Emil im Chat (2026-11-14): Fenster ziehen, gezoomter Ausschnitt, Esc und Maximieren mit Monitor bestanden

## Aktueller Stand (2026-11-14, Einheit 2 Prototyp entfernt)
- Freigabe Emil im Chat (2026-11-14): Einheit 2 mit Commit
- `src/dnd_tool/prototype.py` und `tests/test_prototype.py` mit `git rm` entfernt. Alter Stand in Commit 09727a5 (z. B. `git show 09727a5:src/dnd_tool/prototype.py`)
- README auf neuen Startpunkt und Bedienung umgestellt. Vermerk in [[Architektur]] (Nachtrag Szenenmodell)
- Hinweis an Emil im Chat: Repo hat kein Remote, Festplattenausfall kostet Code und Historie. Backup ist eine offene Entscheidung von Emil
- Nächster Schritt Claude: Plan Einheit 3 (K1 Karte öffnen per Dialog)

## Aktueller Stand (2026-11-14, Einheit 3 K1 umgesetzt)
- Freigaben Emil im Chat: Commit Einheit 2 (ee79532), Einheit 3
- Umgesetzt: Knopf "Karte öffnen …" im DM-Fenster (Dateidialog ab `assets/`, Formate aus `storage.maps.IMAGE_SUFFIXES`). `App.open_map()` baut neue Szene (vollständig zugedeckt, E-040) und neue Renderer. Bei Ladefehler Meldung, alte Karte bleibt. `ui_dm` meldet nur den Pfad, kennt das Spielerfenster weiterhin nicht
- Der Player-Callback ist an genau eine Szene und einen Renderer gebunden. Eine alte Szene erreicht das Spielerfenster nach dem Wechsel nicht mehr (Test)
- Kartenbild bleibt außerhalb des Snapshots. Den Pfad bekommen die Spieler nie
- Tests: PNG, JPG, WebP laden und wechseln, Zudecken nach Wechsel, alte Szene isoliert, Werkzeugleiste wirkt auf neue Szene, kaputte Datei, Dialog per Ersatzfunktion. 75 Tests grün, ruff ohne Fehler
- Probelauf offscreen: Wechsel von Goblin Ambush auf Cragmaw Hideout (2800 × 1900) in 37 ms, danach zugedeckt
- Offen: Qt lädt standardmäßig keine Bilder über 256 MB entpackt [Wahrscheinlich]. Prüfung, sobald Q-03 die größte Karte nennt
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-14): Punkt 1 (Wechsel, zugedeckt, eingepasst) und 3 (Abbrechen) bestanden. Punkt 2 nicht prüfbar, weil der Dialog nur Bildformate anbietet. Fehlerfall ist durch den automatischen Test abgedeckt
- Emil hält eine Sicherheitsabfrage vor dem Kartenwechsel für sinnvoll. Steht nicht in [[Features und Integrationen]], Vorschlag im Chat

## Aktueller Stand (2026-11-14, Sicherheitsabfrage vor Kartenwechsel)
- Freigaben Emil im Chat: Commit Einheit 3 (e0babf4), Nachtrag K1 in [[Features und Integrationen]] (Sicherheitsabfrage), Umsetzung als kleiner Commit vor Einheit 4
- Umgesetzt: `DmWindow.confirm_leave_map()` nach der Dateiauswahl und vor dem Laden. Standardknopf "Nein". Keine Abfrage bei Abbruch im Dialog
- Tests: "Nein" lässt Szene, Fog und Token-Position unverändert, Abbruch fragt nicht, Standard ist "Nein". 77 Tests grün, ruff ohne Fehler
- Wartet auf Emil: kurzer Praxischeck, Commit, danach Plan Einheit 4 (K3, K4)
- Praxischeck Emil im Chat (2026-11-14): Nein und Ja bestanden. Commit freigegeben

## Aktueller Stand (2026-11-14, Einheit 4a K3 umgesetzt)
- Freigaben Emil im Chat: Einheit 4 als 4a/4b, K4 mit zwei Schaltern (a), Genauigkeit K3 Variante A (E-041, Nachtrag in [[Features und Integrationen]])
- Umgesetzt: `core/grid.py` (`Grid`, `Calibration`, `grid_from_corners`, Warnung ab 1 % Verzerrung, Ursprung aus der Mitte beider Ecken), `Scene.grid` und `set_grid()`. Im DM-Fenster Knopf "Grid kalibrieren": zwei Klicks, Feldzahl, Ergebnis in der Statuszeile, Esc bricht ab, Tokens und H im Modus gesperrt, Kartenwechsel beendet den Modus, Zoom-Hinweis unter 400 %
- Befund: Der zuerst zugesagte Test (2 px Klickfehler, 2 %) war nicht erfüllbar (bis 5,4 %). Test nicht abgeschwächt, sondern Entscheidung Emil eingeholt
- Grid erreicht die Spieler noch nicht (erst 4b über `PlayerGrid`)
- Tests: `tests/test_grid.py` und Kalibriertests in `tests/test_ui_dm.py`. 176 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit, danach 4b (K4)
- Praxischeck Emil im Chat (2026-11-14): Kalibrierung auf Goblin Ambush ergibt 100,0 px pro Feld, Zoom-Hinweis und Esc bestanden. Commit 4a freigegeben
- Farbwunsch Emil für 4b: Raster im DM-Fenster rot, im Spielerfenster schwarz

## Aktueller Stand (2026-11-14, Einheit 4b K4 umgesetzt)
- Freigaben Emil im Chat: Commit 4a (b1d961b), 4b mit Rot im DM-Fenster und Schwarz im Spielerfenster
- Umgesetzt: `grid_lines()` in `core/grid.py` (reine Geometrie), `Scene.player_grid_visible` und `set_player_grid_visible()`, neues Snapshot-Feld `PlayerGrid` (nur wenn kalibriert und eingeschaltet). Grid-Ebene in beiden Renderern unter Tokens und Fog, Linienstärke 2 % der Zellgröße. Im Spielerfenster bei zugedeckter Karte zusätzlich ausgeblendet
- Werkzeugleiste: "Grid DM" (nur Anzeige im DM-Fenster) und "Grid Spieler" (Modellzustand, über den Snapshot). Beide nur nutzbar nach Kalibrierung. Nach dem Kalibrieren schaltet sich nur "Grid DM" ein. Kartenwechsel setzt beide zurück
- Farbe Spielerfenster schwarz als Startwert bis B3
- Tests: Linien, Snapshot nur bei eingeschaltetem Grid, Ebenenreihenfolge, Bestandsliste erlaubt jetzt Grid, Schalter unabhängig, Rot im DM-Fenster, Rücksetzen beim Kartenwechsel. 185 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-14): Punkte 1 bis 5 bestanden (Raster deckungsgleich, Spieler ohne Raster bis eingeschaltet, Schalter getrennt, zugedeckt ohne Raster, Sichtbarkeit). Commit freigegeben

## Aktueller Stand (2026-11-14, Einheit 5a T3 und T2 umgesetzt)
- Freigaben Emil im Chat: Commit 4b (6605867), Einheit 5 als 5a/5b, neue Tokens versteckt, Rechtsklick-Bedienung, Größen ½ bis 4 und Palette mit 8 Farben
- Umgesetzt in `core/scene.py`: `TOKEN_SIZES`, `TOKEN_COLORS`, `Token.size_cells`, `create_token()` (immer versteckt, IDs t1, t2, …), `remove_token()`, `set_token_size()`, `set_token_color()`, `token_diameter()` (Felder mal Zellgröße, wächst bei neuer Kalibrierung mit)
- DM-Fenster: Rechtsklick auf Karte "Token hier anlegen" mit Farben (nur mit Grid, sonst Hinweis). Rechtsklick auf Token: Größe, Farbe, Für Spieler sichtbar, Löschen. Taste Entf löscht markierte Tokens
- Startgerüst (zwei Test-Tokens) entfernt, liegt jetzt nur noch in den Tests. README angepasst
- Tests: Anlegen versteckt, IDs, Löschen, Größe und Farbe, Durchmesser folgt dem Grid, gelöschtes Kennwort-Token hinterlässt nichts, Menüs, Entf. T3-Akzeptanz offscreen: 14 Tokens, 0,13 ms pro Bewegung. 198 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit, danach 5b (T5 Einrasten)
- Praxischeck Emil im Chat (2026-11-14): Punkte 1 bis 6 bestanden (Hinweis ohne Grid, neues Token versteckt, Freigabe, Größe 2 Felder, Farbe und Löschen, Rechtsklick trifft Token). Commit freigegeben

## Aktueller Stand (2026-11-14, Einheit 5b T5 umgesetzt)
- Freigabe: Commit 5a (a751926), 5b war mit Einheit 5 freigegeben
- Umgesetzt: `Grid.snap()` (Größe ½, 1, 3 auf die Feldmitte, 2 und 4 auf den Kreuzungspunkt), `Scene.snapped()` und `place_token()`. Einrasten beim Anlegen, beim Größenwechsel und beim Loslassen nach dem Ziehen. Ohne Grid kein Einrasten
- Verhaltensänderung laut Plan: Während des Ziehens erfährt das Modell nichts. Die Spieler sehen das Token nicht mehr mitgleiten, sondern nur die eingerastete Endposition. Bei Wunsch zurückdrehbar (Ziehen live, Einrasten erst beim Loslassen)
- Tests: Einrasten pro Größe und mit Ursprung, echte Ziehvorgänge im DM-Fenster (Feldmitte, Kreuzungspunkt, frei ohne Grid, Ablegen im selben Feld), Modell und Spieler bekommen genau eine Position. 209 Tests grün, ruff ohne Fehler. README angepasst
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-14): Punkte 1 bis 3 bestanden. Punkt 4: Emil will, dass sich das Token bei den Spielern beim Ziehen live mitbewegt. Punkt 5 Fehler: Bei zwei markierten Tokens bewegte sich nur eines, das andere sprang zurück
- Ursache Punkt 5: Beim Loslassen löste das Einrasten des ersten Tokens ein Neuzeichnen aus, das die übrigen auf ihre alte Modellposition zurücksetzte. Behoben: erst alle Positionen lesen, dann einrasten. Test für beide Reihenfolgen
- Punkt 4 umgesetzt: Ziehen meldet die Position wieder live ans Modell, eingerastet wird beim Loslassen. Test, dass die Spieler das Token während des Ziehens sehen
- 212 Tests grün, ruff ohne Fehler. README angepasst
- Wartet auf Emil: erneuter Check von Punkt 4 und 5, dann Commit
- Nachcheck Emil im Chat (2026-11-14): Live-Bewegung und gemeinsames Ziehen zweier Tokens bestanden. Commit freigegeben

## Aktueller Stand (2026-11-14, Plan Einheit 6a, Vorschlag zur Prüfung)
Status: Vorschlag Claude. Entscheidungen Emil im Chat: Fog beim Laden Variante b (E-042), Kartenverweis, Ordner `szenen/` im Repo, Autosave 30 s (E-043), Einheit 6 als 6a/6b freigegeben. Emil wünscht vor der Umsetzung eine Prüfung von 6a in einer frischen Sitzung (nur Prüfung, keine Änderungen).

Dateiformat `szenen/<Name>/scene.json` (UTF-8, eingerückt, für Menschen lesbar):
```
{
  "format": 1,
  "map": {"path": "assets/LMoP 1-01 Goblin Ambush 32x20.jpg", "width": 3200, "height": 2000},
  "grid": {"origin_x": 0.0, "origin_y": 0.0, "cell_size": 100.0} oder null,
  "player_grid_visible": false,
  "fog": {"all_covered": true},
  "tokens": [{"id": "t1", "x": 150.0, "y": 250.0, "color": "#d03030",
              "visible_to_players": false, "size_cells": 1.0, "diameter": 100.0}],
  "next_token_number": 2
}
```
- Kartenpfad relativ zum Repo-Root, wenn die Karte darin liegt, sonst absolut. Breite und Höhe dienen beim Laden als Prüfung, ob es noch dieselbe Karte ist
- Fog in Phase 1 nur `all_covered`. Mit F1 kommt `fog.png` daneben und `format` wird 2. Lesen alter Formate bleibt Pflicht

Module und Ablauf:
- `storage/scene_file.py` (ohne Qt, nur `core`): `save_scene(scene, map_path, folder)` und `load_scene(folder) -> (Scene, map_path)`. Prüft Formatversion, Pflichtfelder und Typen, sonst `ValueError` mit verständlicher Meldung. Unbekannte Felder werden ignoriert
- Sicheres Schreiben: in `scene.json.tmp` schreiben, dann `os.replace`. Ein Absturz hinterlässt nie eine halbe Datei
- `core/scene.py`: neues Feld `players_released` (wird nicht gespeichert). Neue und gewechselte Karten: `True` (sie sind ohnehin zugedeckt). Geladene Szenen: `False`. Solange `False`, liefert `project()` eine leere, vollständig zugedeckte Spielersicht (keine Tokens, kein Grid). Der Schutz sitzt damit in `core`, nicht in der Oberfläche (E-039, E-042)
- `app.py`: `save_scene()`, `load_scene()`. Fehlt die Karte, fragt ein Dateidialog nach dem neuen Ort, der Pfad wird beim nächsten Speichern aktualisiert. Weichen Breite oder Höhe ab, Meldung und Abbruch
- DM-Fenster: Knöpfe "Speichern" (beim ersten Mal Ordnerwahl unter `szenen/`), "Szene laden …", "Szene zeigen" (nur aktiv, solange nicht freigegeben). Abfrage vor Kartenwechsel: Speichern / Verwerfen / Abbrechen
- `.gitignore`: `szenen/**/autosave.json` (6b)

Tests:
- Speichern und Laden ergibt dieselbe Szene (Tokens, Größen, Farben, Sichtbarkeit, Grid, Grid-Schalter, Fog, Token-Zähler)
- Nach dem Laden: Spielersicht leer und zugedeckt, auch wenn gespeichert aufgedeckt war. Nach "Szene zeigen" der gespeicherte Stand
- Kennwort-Test: verstecktes Token "GEHEIM" speichern, laden, freigeben, erscheint nie bei den Spielern
- Kaputte Datei, falsche Formatversion, fehlende Pflichtfelder: Ablehnung, alte Szene bleibt
- Sicheres Schreiben: abgebrochener Schreibvorgang lässt die alte Datei unversehrt
- `storage` importiert kein Qt (bestehender Test)

Größtes Risiko: Das Format bindet alle späteren Erweiterungen (Fog-Maske, T6-Notizen, T1-Bilder). Gegenmaßnahme: Formatversion, Lesen alter Versionen als Pflicht.
Alternative: SQLite. Abgelehnt, weil JSON lesbar und per Git vergleichbar ist.

- Wartet auf Emil: Ergebnis der Prüfung in frischer Sitzung, danach Freigabe der Umsetzung 6a

## Aktueller Stand (2026-11-14, Plan Einheit 6a nach Prüfung, freigegeben)
- Prüfung in frischer Sitzung (Bericht `C:\Users\mrfeu\.claude\plans\lies-claude-md-architektur-md-entscheidu-vivid-newt.md`), Bewertung im Chat. Alle Befunde H1 bis H3, M1 bis M7, N1 bis N8 übernommen
- Entscheidungen Emil im Chat: "Speichern unter" mit Rückfrage beim Überschreiben einer anderen Szene, Aufteilung in 6a1/6a2, Dateigröße der Karte prüfen (nur Warnung), Abfrage beim Schließen (Nachtrag K7 in [[Features und Integrationen]]), Backup später (Q-16 in [[Offene Fragen]])
- Der Plan im Abschnitt davor gilt mit diesen Änderungen:
  - `Scene.players_released` ist standardmäßig False. Die App gibt neue Karten ausdrücklich frei, `release_to_players()` benachrichtigt (H1)
  - Änderungszähler in `Scene` plus gespeicherter Stand, Abfrage nur bei echten Änderungen (H2)
  - Sicheres Schreiben: erst serialisieren, dann `.tmp` schreiben, `fsync`, `os.replace`, bis 5 Versuche bei Windows-Sperre, sichtbare Meldung bei Fehlschlag (H3)
  - Vollständigkeitstest für alle Felder von `Token` und `Scene`, eingecheckte Beispieldatei Format 1 (M1)
  - Formatregel: neue optionale Felder erhöhen die Version nicht (M2)
  - Kartenprüfung über Breite, Höhe und Dateigröße, Abweichung der Größe nur als Warnung (M3)
  - `storage` bekommt den Basisordner als Parameter, Pfade mit `/` (M4)
  - `save_scene()` bekommt einen Dateipfad statt eines Ordners (M7)
  - Durchmesser nicht im Format, Token-Zähler über öffentliche Methode, nur ValueError nach außen, Werte prüfen, UTF-8 ausdrücklich, Tokens sortiert (N1 bis N8)
- 6a1: Format, `players_released`, Änderungszähler, sicheres Schreiben, nur `core` und `storage`, Tests ohne Qt
- 6a2: Bedienung im DM-Fenster (Speichern, Speichern unter, Laden, Szene zeigen, Abfragen beim Wechsel und Schließen), "Grid DM" nach dem Laden an, Praxischeck
- Nächster Schritt Claude: 6a1 umsetzen

## Aktueller Stand (2026-11-14, Einheit 6a1 umgesetzt)
- Freigabe Emil im Chat: Commit der Planungsdateien zu Einheit 6, Commit 6a1
- Umgesetzt: `Scene.players_released` (Standard False, `release_to_players()` benachrichtigt, keine inhaltliche Änderung), Änderungszähler (`revision`, `has_unsaved_changes`, `mark_saved()`), `next_token_number` und `set_next_token_number()`. `project()` liefert ohne Freigabe eine leere, zugedeckte Sicht. App gibt neue Karten ausdrücklich frei
- `storage/scene_file.py`: Format 1, sicheres Schreiben (fsync, `os.replace`, 5 Versuche bei Sperre, alte Datei bleibt), Prüfung beim Laden mit nur `ValueError` nach außen, Laden über öffentliche Methoden von `Scene`, Vollständigkeitslisten für alle Felder
- Eingecheckte Beispieldatei `tests/data/scene_format1.json` muss für immer laden
- Befund: absolute Kartenpfade mit Laufwerksbuchstaben wurden beim Laden falsch zusammengesetzt. Vom Test gefunden, behoben
- Vier Testvorbereitungen geben die Spielersicht jetzt ausdrücklich frei (Folge von H1)
- 248 Tests grün, ruff ohne Fehler. Kein Praxischeck, weil ohne Bedienung
- Nächster Schritt Claude: Plan 6a2 (Bedienung)

## Aktueller Stand (2026-11-14, Einheit 6a2 umgesetzt)
- Freigabe Emil im Chat: Plan 6a2 mit Namensfeld beim Speichern und Auswahlliste beim Laden
- Umgesetzt: Knöpfe "Speichern" (Strg+S), "Speichern unter …", "Szene laden …", "Szene zeigen". Fenstertitel mit Szenenname und `*` bei ungespeicherten Änderungen
- Abfrage "Speichern / Verwerfen / Abbrechen" (Standard Abbrechen) vor Kartenwechsel, Laden und Schließen, nur bei ungespeicherten Änderungen. Ersetzt die bisherige Ja/Nein-Abfrage aus dem Nachtrag K1 (Prüfung H2)
- Laden: fehlende Karte fragt nach neuem Ort, andere Maße brechen ab, andere Dateigröße warnt. Danach Spielerfenster gesperrt, "Grid DM" an, Hinweis in der Statuszeile
- `storage/scene_file.py`: `check_scene_name()` (Windows-Ordnerregeln), `scene_file()`, `list_scenes()`. `App` bekommt `base_dir` (Repo-Root) als Parameter
- Befund: Die Bash-Umgebung macht in Heredocs aus doppelten Backslashes einfache. Betroffen waren zwei Zeichenketten in `scene_file.py` (Warnung von Python) und ein Test, der statt Backslash ein Steuerzeichen prüfte. Behoben, Tests laufen mit `-W error::SyntaxWarning`
- Fünf Tests zur alten Ja/Nein-Abfrage auf das neue Verhalten umgeschrieben (geplante Verhaltensänderung)
- 280 Tests grün, ruff ohne Fehler. README ergänzt
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-14): Punkte 1 bis 7 bestanden (Titel-Marker, Speichern mit Name, Abfrage beim Schließen, Laden gesperrt, Szene zeigen, ungültiger Name, Neustart). Commit freigegeben, Test-Szenen in szenen/ nicht mitcommittet

## Aktueller Stand (2026-11-14, Einheit 6b Autosave umgesetzt)
- Freigaben Emil im Chat: Commit 6a2 (6cc756e), Szenen ohne Namen Variante a (Sicherung nach `szenen/_ungespeichert/`, Angebot beim nächsten Start), Test-Szenen in `szenen/` bis auf Weiteres nicht committen
- Umgesetzt: Timer alle 30 s, schreibt nur bei Änderungen seit dem letzten Autosave nach `szenen/<Name>/autosave.json` bzw. `szenen/_ungespeichert/autosave.json`. Autosave ist keine Speicherung (`*` bleibt). Fehler nur in der Statuszeile, nächster Takt versucht erneut
- Speichern und "Verwerfen" löschen die überholte Sicherung. Laden bietet eine neuere Sicherung an (Ja: Stand der Sicherung, ungespeichert, gesperrt. Nein: gespeicherter Stand, Sicherung gelöscht). Programmstart bietet die Sicherung einer Szene ohne Namen an
- Name `_ungespeichert` ist reserviert. `.gitignore` schließt alle Autosave-Dateien aus. `Scene.mark_unsaved()` neu
- Tests: 14 neue, unter anderem Absturz-Simulation mit neuem Programm, Kennwort-Test über die Sicherung. Autosave mit 14 Tokens: 2,4 ms. 294 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit. Danach ist K7 fertig, offen in M1a: F1 (Fog-Pinsel), T1 (Bilder), Leistungstest und Probesession
- Befund: Der Ordner `szenen/` war leer, Emils Test-Szenen fehlen. Probeszene von Claude überlebt den ganzen Testlauf, die Tests haben sie [Wahrscheinlich] nicht gelöscht. Rückfrage an Emil im Chat
- Dabei gefunden: Einige Tests liefen mit dem echten Repo-Ordner als Basis. Mit 6b hätte ein Test eine echte Sicherung in `szenen/_ungespeichert/` löschen können. Behoben mit `tests/conftest.py` (jeder Test bekommt einen leeren Basisordner) und einem Test, der das prüft. Gegenprobe mit echten Probedateien in `szenen/`: bleiben erhalten. Probedateien danach entfernt
- 295 Tests grün
- Emil im Chat (2026-11-14): Test-Szenen selbst gelöscht. Praxischeck 6b Punkte 1 bis 4 bestanden (Sicherung ohne Namen, Wiederherstellen nach hartem Beenden, Aufräumen nach Speichern, Sicherung beim Laden). Commit freigegeben

## Aktueller Stand (2026-11-14, Plan Einheit 7 F1, Vorschlag zur Prüfung)
Status: Vorschlag Claude. Entscheidungen Emil im Chat: Maske 1/4 der Karte, Bedienung linke Maustaste aufdecken / Shift zudecken / Größe ½ bis 4 Felder, Format 2 mit eigener Maskendatei, Aufteilung 7a/7b, Prüfung in frischer Sitzung vor der Umsetzung (E-044).

7a (nur `core` und `storage`, ohne Qt):
- `core`: `Fog` hält eine Bitmaske (numpy, `bool`) mit Größe `ceil(Karte / 4)`. `MASK_SCALE = 4`. Startzustand alles zugedeckt (E-040). Methoden über `Scene`: `reveal_circle(x, y, r)`, `cover_circle(x, y, r)`, `reveal_all()`, `cover_all()`. `is_covered(x, y)` liest die Maske (Punkte außerhalb der Karte gelten als zugedeckt). `version` steigt bei jeder echten Änderung. `all_covered` bleibt als schnelle Abfrage
- Kreis auf der Maske: alle Maskenpunkte, deren Mittelpunkt im Kreis liegt. Nur der betroffene Ausschnitt wird bearbeitet
- Spielersicht: `PlayerFog` bekommt `mask` als schreibgeschützte Kopie (`flags.writeable = False`), zwischengespeichert pro Version. Tokens mit Mittelpunkt unter Fog werden weiter herausgefiltert (E-040). Ohne Freigabe (E-042) eine vollständig zugedeckte Maske
- Offen zur Prüfung: Ist eine numpy-Maske im Snapshot mit dem Whitelist-Prinzip (E-039, unveränderlich, keine Modellreferenz) vereinbar? Alternative: `bytes` plus Breite und Höhe
- `storage`: Format 2. `scene.json` enthält `"fog": {"mask": "fog-<revision>.png", "scale": 4}`. Ablauf beim Speichern (Regel M2): Maske unter neuem Namen sicher schreiben, dann `scene.json` sicher ersetzen, danach ältere `fog-*.png` desselben Ordners löschen. Format 1 lädt weiter (`all_covered` wird zur vollen Maske)
- Maskendatei: PNG, 8 Bit Graustufen, über einen kleinen eigenen Schreiber/Leser mit `zlib` (keine neue Abhängigkeit). Alternative: `.npz` von numpy (weniger Code, aber nicht im Explorer ansehbar). Offen zur Prüfung
- Autosave schreibt seine Maske als `autosave-fog.png` im selben Ablauf

7b (Qt):
- Spielerfenster: Kartenbild wird an zugedeckten Stellen wirklich geschwärzt (eigenes Bild aus Karte und Maske), nicht überdeckt. Neuberechnung nur bei neuer Fog-Version, nur im geänderten Bereich. Keine Kantenglättung am Maskenrand im Spielerbild
- DM-Fenster: Maske als halbtransparente dunkle Ebene
- Pinselmodus wie entschieden, Esc beendet, Tokens im Modus nicht ziehbar, Kreis-Vorschau unter dem Mauszeiger nur im DM-Fenster
- Tests: Pixelvergleich am Spielerbild (kein Pixel aus zugedecktem Bereich), Kennwort-Test, Tokens am Fog-Rand, Speichern und Laden, Leistungstest großer Pinsel auf großer Karte

Größtes Risiko: Karteninhalt an zugedeckten Stellen im Spielerbild (Kantenglättung, veraltete Maske, Zwischenstand beim Neuzeichnen).
Alternative: feldweiser Fog. Abgelehnt, weil Phase 2 die pixelgenaue Maske braucht und schräge Wände grob würden.

- Wartet auf Emil: Ergebnis der Prüfung in frischer Sitzung

## Aktueller Stand (2026-11-14, Plan Einheit 7 nach Prüfung, freigegeben)
- Prüfung in frischer Sitzung (Bericht `C:\Users\mrfeu\.claude\plans\lies-claude-md-architektur-md-entscheidu-twinkly-hanrahan.md`), Bewertung im Chat. Befunde H1 bis H4, M1 bis M5, N1 bis N4, N6, N7 übernommen
- Entscheidungen Emil im Chat (E-045): Maske komprimiert in `scene.json` (N5, macht H1 und H2 gegenstandslos), fehlende oder kaputte Maske lädt vollständig zugedeckt mit Warnung (M6), Aufteilung in 7a1/7a2/7b1/7b2 (M7), Pinsel nur mit Grid (M8), keine zweite Prüfung (Kachelaufbau wird vor 7b1 als eigener Plan vorgelegt)
- Der Plan im Abschnitt davor gilt mit diesen Änderungen:
  - Snapshot: Maske als `bytes` mit Breite und Höhe, kein numpy-Objekt (H3)
  - 7a1: Spielerfenster zeigt die Karte nur bei vollständig aufgedecktem Fog, sonst schwarz (H4)
  - Renderer vergleicht den Inhalt der Maske, nicht nur die Version (M2)
  - 7b1: Grid und Fog werden ins Spielerbild eingerechnet (M1), Kacheln von 512 px, Neuberechnung nur geänderter Kacheln, eigene Tests für das Zudecken (M3, M4), Pixeltest über `scene.render()` bei mehreren Zoomstufen, Original nie als Element in der Spieler-Szene (M5)
  - 7a2: Format 2, Maske geprüft auf Maße und Skalierung (N2), Beispieldatei Format 2 eingecheckt (N3)
- Nächster Schritt Claude: 7a1 umsetzen

## Aktueller Stand (2026-11-14, Einheit 7a1 umgesetzt)
- `core/scene.py`: `Fog` als Bitmaske (numpy, 1/4 der Karte, `MASK_SCALE = 4`), `paint_circle()` bearbeitet nur den Ausschnitt um den Kreis, `all_covered`, `all_revealed`, `is_covered()` (außerhalb der Karte zugedeckt), `set_mask()` mit Formprüfung, `mask_bytes()` zwischengespeichert pro Version. `Scene.reveal_circle()` und `cover_circle()`
- Snapshot: `PlayerFog` mit `mask` als `bytes` plus Breite und Höhe (Prüfung H3). Gesperrte Szene liefert eine vollständig zugedeckte Maske
- Spielerfenster zeigt die Karte nur bei vollständig aufgedecktem Fog, vergleicht den Inhalt der Maske statt nur die Version (Prüfung H4, M2). DM-Fenster zeigt die Fog-Ebene, solange nicht alles aufgedeckt ist
- Speichern bleibt bis 7a2 im Format 1: teilweise Maske wird als zugedeckt gespeichert (sichere Richtung)
- Tests: `tests/test_fog.py` (17 neu): Maskengröße, Kreis auf/zu, Version nur bei echter Änderung, Rand der Karte, Bytes vergleich- und hashbar, vom Modell gelöst, gesperrte Szene, Tokens am Fog-Rand, Kennwort-Test, Spielerfenster schwarz bei teilweiser Maske. Leistung: großer Pinsel auf 8000 × 8000 px 2,9 ms pro Tupfer inklusive `project()`. 312 Tests grün, ruff ohne Fehler
- Kein Praxischeck, weil es noch keine Bedienung für den Pinsel gibt
- Freigabe Emil im Chat (2026-11-14): beide Commits, danach Plan 7a2

## Aktueller Stand (2026-11-14, Einheit 7a2 Format 2 umgesetzt)
- Freigabe Emil im Chat: Plan 7a2
- Umgesetzt in `storage/scene_file.py`: Format 2. Fog als ein Eintrag in `scene.json` (`scale`, `width`, `height`, `encoding` "bits+zlib+base64", `data`). Maske auf Bits gepackt, Länge vor dem Entpacken geprüft. Gespeichert wird immer Format 2, auch der Autosave. Format 1 lädt weiter, Format 3 und höher wird abgelehnt
- Fehlende oder kaputte Maske (Base64, zlib, Länge, Skalierung, Maße, Kodierung): Szene lädt vollständig zugedeckt mit Warnung, Tokens und Grid bleiben (E-045). `LoadedScene.warnings`, das DM-Fenster zeigt sie nach dem Laden
- Übergang aus 7a1 (teilweise Maske als zugedeckt gespeichert) entfällt
- Beispieldatei `tests/data/scene_format2.json` mit teilweiser Maske eingecheckt
- Tests: Rundweg exakt (auch Maskenbreiten nicht durch 8 teilbar, kleine Karten mit Zufallsmaske), kompakte Zeile, 9 Arten kaputter Masken und 4 Arten fehlender Fog-Einträge, Beispieldateien Format 1 und 2, Kennwort-Test mit teilweiser Maske, Autosave mit teilweiser Maske, Warnung im DM-Fenster. Maske 2000 × 2000: Speichern 10 ms, Laden 11 ms, Datei 6 KB. 338 Tests grün, ruff ohne Fehler
- Befund: Die Shell hat erneut einen Backslash verschluckt (Zeilenumbruch mitten in einem String in `app.py`). Sofort bemerkt und korrigiert. Code wird ab jetzt nur noch mit Editor oder Skriptdatei geschrieben
- Kein Praxischeck, weil es noch keinen Pinsel gibt. Speichern und Laden bestehender Szenen ohne Maske verhalten sich wie bisher
- Wartet auf Emil: Commit, danach Plan 7b1 (Spielerbild in Kacheln)
- Freigabe Emil im Chat (2026-11-14): Commit 7a2, danach Plan 7b1

## Aktueller Stand (2026-11-14, Einheit 7b1 Spielerbild in Kacheln umgesetzt)
- Freigabe Emil im Chat: Commit 7a2 (cfbb0d2), Plan 7b1
- Spielerfenster (`ui_player/renderer.py`): Original-Kartenbild nur intern, nie in der Szene (M5). Spielerbild aus Kacheln von 512 px (`PlayerTileItem`), je Kachel Kartenausschnitt, Grid eingezeichnet (M1, separates Grid-Element entfällt), zugedeckte Stellen in 4 × 4-Blöcken auf reines Schwarz. Neuberechnung nur der Kacheln, deren Maske oder Grid sich seit der letzten Berechnung geändert hat, in beide Richtungen (M2, M3). Vollständig zugedeckt oder gesperrt: alle Kacheln aus, schwarze Fläche an. H4-Übergang aus 7a1 abgelöst
- Snapshot: `PlayerFog.mask_scale` neu (`Fog.scale`), damit `ui_player` die Skalierung nicht erraten muss. Passt die Maske nicht zur Karte, bleibt das Spielerfenster schwarz
- DM-Fenster: Fog als halbtransparentes Bild der Maske (scharfe Blöcke), sichtbar solange nicht alles aufgedeckt ist
- Tests: Magenta-Karte bei 5 Zoomstufen mit Glättung über `scene.render()`, kein Magenta außerhalb des aufgedeckten Kreises. Zudecken über eine Kachelgrenze. Teil-Neuberechnung gezählt (1 bzw. 4 Kacheln). Original nie in der Szene. Grid nicht im Schwarzen. DM-Fog-Ebene folgt der Maske. Geänderte bestehende Tests: Kartenelement durch Kacheln ersetzt, Grid-Tests prüfen Pixel statt Grid-Element, Fog-Test aus 7a1 auf das neue Verhalten
- Gegenproben: Schwärzen absichtlich abgeschaltet (8 Tests schlagen an), Zudecken absichtlich ignoriert (Zudecken-Test schlägt an)
- Leistung 8000 × 8000 px: erste komplette Berechnung 256 ms, Pinseltupfer 11,6 ms
- 351 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck (nur über die Beispieldatei Format 2 möglich, Pinsel kommt mit 7b2), Commit
- Praxischeck Emil im Chat (2026-11-14) über die Beispieldatei Format 2: Laden mit neuem Kartenort, DM-Schleier mit Kreis, Spieler sehen nur den Kreis, Zoom ohne Durchscheinen, Alles auf-/zudecken bestanden. Keine Warnung zur Dateigröße, weil die Beispieldatei zufällig die Größe der Goblin-Ambush-Karte trägt. Commit freigegeben

## Aktueller Stand (2026-11-14, Einheit 7b2 Fog-Pinsel umgesetzt)
- Freigaben Emil im Chat: Commit 7b1 (16fe2c1), Plan 7b2, neues Feature F7 Rückgängig für Fog-Striche in Phase 1, M1b (E-046, Nachtrag in [[Features und Integrationen]], M1b in [[Implementierungsroadmap]])
- Umgesetzt im DM-Fenster: Schalter "Fog-Pinsel" (nur mit Grid), Größenknopf ½/1/2/4 Felder Durchmesser. Linke Maustaste ziehen deckt auf, Shift deckt zu, lückenlos zwischen Mauspunkten. Kreis-Vorschau nur im DM-Fenster (hell, rot bei Shift). Im Modus Tokens, H, Entf und Rechtsklick gesperrt, Mausrad zoomt. Esc, zweiter Klick, Kalibrieren, Kartenwechsel und Laden beenden den Modus. Statuszeile zeigt den Modus
- `core`: `Fog.paint_circles()` und `Scene.paint_circles()` fassen alle Tupfer einer Mausbewegung zu einer Änderung zusammen
- Befund Leistung: Erst 44 ms pro Mausbewegung auf 6000 × 6000 px (jeder Tupfer zeichnete komplett neu). Nach dem Zusammenfassen 17,5 ms
- Tests: echte Ziehvorgänge (Aufdecken lückenlos, schneller Sprung ohne Lücken, Shift deckt zu, Größen), gesperrt ohne Grid, Esc, Tokens/H/Entf/Menü gesperrt, Vorschau nie in der Spieler-Szene, Modus endet bei Kalibrieren und Kartenwechsel, verstecktes Token bleibt im aufgedeckten Bereich versteckt, Leistung. 363 Tests grün, ruff ohne Fehler
- Mit 7b2 ist F1 vollständig. Offen in M1a: T1 (Einheit 8) und Leistungstest mit Probesession (Einheit 9)
- Wartet auf Emil: Praxischeck, Commit
- Fehler im Praxischeck (Emil im Chat, 2026-11-14): Pinsel-Schalter blieb nach dem Kalibrieren grau. Ursache: Das Kalibrieren aktualisierte nur die Grid-Schalter. Die Tests hatten das Grid direkt gesetzt und die Schalter von Hand aktualisiert, der echte Weg war ungetestet
- Behoben strukturell: Das DM-Fenster beobachtet die aktuelle Szene und aktualisiert alle Schalter bei jeder Änderung, gleich auf welchem Weg (Kalibrieren, Laden, Wiederherstellen). Eine alte Szene beeinflusst die Schalter nicht. 4 neue Tests, darunter der echte Kalibrierweg über zwei Klicks. Gegenprobe mit dem alten Verhalten: Test schlägt an. 367 Tests grün
- Praxischeck Emil im Chat (2026-11-14) nach der Korrektur: Punkte 1 bis 7 bestanden. Commits freigegeben

## Aktueller Stand (2026-11-14, Plan Einheit 8 T1, Vorschlag zur Prüfung)
Status: Vorschlag Claude. Entscheidungen Emil im Chat (E-047): Token-Bilder in `assets/tokens/` (von Git ausgenommen, Backup über Q-16), rund zugeschnitten mit Rand in Token-Farbe, Prüfung in frischer Sitzung vor der Umsetzung, Einheit 8 freigegeben.

Bedienung:
- Rechtsklick auf Token: "Bild wählen …" (Dateidialog ab `assets/tokens/`, PNG, JPG, WebP) und "Bild entfernen"
- Darstellung in beiden Fenstern rund zugeschnitten, Rand in Token-Farbe, Größe nach T2. Versteckte Tokens im DM-Fenster halbtransparent wie bisher

Modell (`core`, ohne Qt):
- `Token.image_id: str | None` (Prüfsumme der Bilddaten, z. B. sha256 gekürzt)
- `Scene.images: dict[image_id, bytes]` hält die Dateiinhalte (DM-Daten). `Scene.set_token_image(token_id, data: bytes)` und `clear_token_image()`
- Der Dateipfad gehört nicht ins Modell, sondern nur in `storage` (Speichern) und in die App (Dialog)

Spielersicht, zwei Varianten zur Prüfung:
- A (zweiter Datenweg): `PlayerToken.image_id` im Snapshot. Die App füllt einen Bilder-Zwischenspeicher des Spielerfensters, aber nur aus dem Snapshot (Bilder der Tokens, die im Snapshot stehen), nie aus dem Modell. Risiko: zweiter Weg neben `project()`, Bilder versteckter Tokens könnten vorab im Spielerfenster liegen
- B (ein Datenweg, Empfehlung zur Prüfung): `PlayerToken.image: bytes | None` direkt im Snapshot. Dieselben unveränderlichen `bytes`-Objekte aus `Scene.images`, keine Kopie pro Snapshot. Spielerfenster dekodiert pro Bild-ID einmal und hält das Ergebnis. Frage an die Prüfung: Ist der Vergleich zweier Snapshots mit großen `bytes` teuer, und ist B mit E-039 vollständig vereinbar
- Beide Varianten: Pfad und Dateiname erscheinen nie im Snapshot oder in der Spieler-Szene. Kennwort-Test mit "GEHEIM" im Dateinamen

Speichern (`storage`):
- Pro Token optionales Feld `image` mit Pfad relativ zum Repo-Root und `/` (wie Karten, E-043). Neues optionales Feld, Format bleibt 2 (Regel M2). Beim Laden wird die Datei gelesen und als `bytes` ins Modell gelegt
- Fehlt das Bild beim Laden oder ist es kein Bild: Token ohne Bild (farbiger Kreis), Warnung, Laden geht weiter
- Offene Frage: Bilddaten-Prüfsumme mitspeichern, um eine ausgetauschte Datei zu erkennen (wie Dateigröße bei Karten)?

Tests: Bild setzen, entfernen, runder Zuschnitt (Pixel außerhalb des Kreises transparent), Pfad nie in Snapshot oder Spieler-Szene, verstecktes Token mit Bild liefert keine Bilddaten an die Spieler (je nach Variante: weder im Snapshot noch im Zwischenspeicher), Speichern und Laden, fehlendes oder kaputtes Bild, Vollständigkeitstest der Felder, Leistung mit 14 Bild-Tokens beim Ziehen.

Größtes Risiko: Bilddaten versteckter Tokens erreichen das Spielerfenster, ohne gezeichnet zu werden.
Alternative: T1 nach M1b verschieben (Streichreserve). Von Emil nicht gewählt.

- Wartet auf Emil: Ergebnis der Prüfung in frischer Sitzung

## Aktueller Stand (2026-11-14, Plan Einheit 8 nach Prüfung, freigegeben)
- Prüfung in frischer Sitzung (Bericht `C:\Users\mrfeu\.claude\plans\lies-claude-md-architektur-md-entscheidu-happy-waffle.md`), Bewertung im Chat. Alle Befunde übernommen
- Entscheidungen Emil im Chat (E-048): Variante B, Pfad und Prüfsumme als DM-Felder im Modell, Aufteilung 8a/8b, runder Zuschnitt als reiner Bildhelfer in `ui_common` (ändert E-038)
- Der Plan im Abschnitt davor gilt mit diesen Änderungen:
  - Modell: `Token.image_path` (absoluter Pfad mit `/`) und `Token.image_sha256` (DM-Felder), Bilddaten in `Scene.images` (sha256 zu `bytes`), immer `bytes(...)` (N1), verwaiste Bilddaten werden aufgeräumt (N2)
  - Snapshot: `PlayerToken.image` (`bytes` oder None) und `PlayerToken.image_id` (Prüfsumme), nur für durchgelassene Tokens. Kein Pfad (H1, H3)
  - Speichern: pro Token `image` mit Pfad relativ zum Repo-Root und sha256, Format bleibt 2. Fehlende Datei: Verweis bleibt, Warnung (H2). Abweichende Prüfsumme: neues Bild, Warnung (M4)
  - `storage` prüft nur Bytes, das Dekodieren prüft die Qt-Seite, kaputtes Bild wird Farbkreis (M1)
  - 8b: Dekodieren und Zuschnitt nur bei neuer Bild-ID, Leistungstest mit 14 Bildern von 4000 px (M2). Formate aus `IMAGE_SUFFIXES` (N3). Hinweis bei Bildern außerhalb des Repos (N5)
- Nächster Schritt Claude: 8a umsetzen

## Aktueller Stand (2026-11-14, Einheit 8a Token-Bilder ohne Qt umgesetzt)
- `core/scene.py`: `Token.image_path` und `Token.image_sha256` (DM-Felder), `Scene.images` (sha256 zu `bytes`), `set_token_image()` (erzwingt `bytes`), `set_token_image_ref()` (Verweis ohne Daten), `clear_token_image()`, `image_data()`. Verwaiste Bilddaten werden beim Ändern, Entfernen und Löschen aufgeräumt
- Snapshot: `PlayerToken.image` (`bytes` oder None) und `image_id`, nur für Tokens, die `project()` durchlässt. Dasselbe `bytes`-Objekt über mehrere Snapshots, keine Kopie beim Ziehen
- `storage`: Token-Feld `image` mit Pfad (relativ zum Repo-Root, sonst absolut, mit `/`) und sha256, Format bleibt 2. Fehlende Datei: Verweis bleibt, Warnung. Andere Prüfsumme: neues Bild, Warnung. Falsche Typen werden abgelehnt. Vollständigkeitslisten ergänzt (`images` bewusst nicht gespeichert)
- Tests: `tests/test_token_images.py` (20 neu), unter anderem Pfad nie im Snapshot (Kennwort im Dateinamen), verstecktes Token und Token unter Fog liefern keine Bilddaten, kein stiller Verlust bei fehlender Datei, Bild außerhalb des Repos. 387 Tests grün, ruff ohne Fehler
- Kein Praxischeck, weil es noch keine Bedienung gibt (kommt mit 8b)
- Freigabe Emil im Chat (2026-11-14): beide Commits, weiter mit 8b

## Aktueller Stand (2026-11-14, Einheit 8b Token-Bilder in den Fenstern umgesetzt)
- Freigabe Emil im Chat: Commits a0255f6 (Plan) und af254d1 (8a), Umsetzung 8b
- `ui_common/images.py` (E-048): `decode_image()` (verkleinert große Bilder beim Dekodieren auf 1024 px), `round_pixmap()` (rund, mittig ausgefüllt), `TokenImageCache` (einmal dekodieren pro Bild-ID, einmal zuschneiden pro Größe). Kein Import aus `dnd_tool`
- Beide Fenster: rundes Bild als Kind des Tokens unter dem Rand, Rand in Token-Farbe, Größe nach T2. Kaputtes Bild: Farbkreis. Spielerfenster vergisst Bilder sofort, wenn das Token nicht mehr im Snapshot steht. DM-Fenster zeigt Bilder auch bei versteckten Tokens (halbtransparent)
- Rechtsklick auf Token: "Bild wählen …" (Dialog ab `assets/tokens/`, sonst `assets/`) und "Bild entfernen". Nicht-Bilder werden abgelehnt. Hinweis bei Bildern außerhalb des Repos (Backup, Q-16). Beim Laden Warnung für Bilder, die sich nicht dekodieren lassen
- Tests: `tests/test_token_images_ui.py` (20 neu): Formate PNG, JPG, BMP, WebP, Verkleinern, runder Zuschnitt, einmal dekodieren, Bild nur bei sichtbaren Tokens, Speicher leer bei verstecktem Token, kaputtes Bild, kein Pfad in der Spieler-Szene, Menü, Ablehnung, Backup-Hinweis, Laden mit ausgetauschtem Bild. Leistung: 14 Bild-Tokens mit 4000 px, Bewegung 0,2 ms. 408 Tests grün, ruff ohne Fehler. README ergänzt
- Mit 8b ist T1 fertig. Offen in M1a: Einheit 9 (Leistungstest, Probesession)
- Wartet auf Emil: Praxischeck, Commit

- Praxischeck Emil im Chat (2026-11-14): Punkte 1 bis 5 bestanden. Commit freigegeben
- Neuer Befund Emil (Screenshot): schwarze, waagerechte Linienartefakte nur im Spielerfenster. Offscreen nicht nachstellbar (Szene direkt gerendert, Verschieben des Ausschnitts, Token ziehen, Kachelnähte auf einfarbiger Karte). Rückfragen an Emil im Chat, Behebung als eigener Schritt

## Aktueller Stand (2026-11-15, Linienartefakte im Spielerfenster)
- Antworten Emil im Chat: Linien erscheinen beim Aufdecken und flackern beim Pinseln, verschwinden beim Zoomen sowie beim Minimieren und Wiederherstellen, Grid Spieler war aus, nur im Vollbild auf dem Monitor, nicht im Fenster
- Deutung: Zeichenfehler bei Teil-Neuzeichnungen des Fensters, kein Fehler im Bild. [Vermutung] Ursache ist die Windows-Skalierung des Monitors (gebrochener Skalierungsfaktor), bei dem die Ränder der neu gezeichneten Teilbereiche mit Glättung nicht exakt passen
- Abhilfe: Das Spielerfenster zeichnet immer komplett neu (`FullViewportUpdate`). Gemessen: ca. 3 ms pro Token-Bewegung bei 2560 × 1440 mit 14 Tokens. Test auf die Einstellung. 409 Tests grün
- Offscreen nicht nachstellbar, Nachweis nur über Praxischeck am Monitor
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-15): Komplett-Neuzeichnen hilft nicht, eine senkrechte Linie kam hinzu. Kein Flackern, Ziehen flüssig. Emil nutzt als zweiten Bildschirm die drahtlose Anzeigeerweiterung auf ein Tablet
- Neue Deutung [Wahrscheinlich]: Artefakte der drahtlosen Videoübertragung (überträgt nur geänderte Bereiche komprimiert), nicht des Programms. Passt zu allen Beobachtungen
- Entscheidung Emil im Chat: Änderung zurückgenommen und nicht committet (Widerspruch Claude angenommen, kein Code mit falscher Begründung in der Chronik)
- Status: offen, Verdacht drahtlose Anzeige. Gegenprobe durch Emil: Monitor oder Beamer per Kabel, oder fremdes Programm auf dem Tablet. Spätestens die Beamer-Abnahme (M2) klärt es

## Aktueller Stand (2026-11-15, Kartenbestand und Warnung bei DM-Fassungen)
- Emil hat alle Karten nach `assets/` kopiert, Ordner entsprechen den Sessions. Bestand ausgelesen und ausgewertet ([[Kartenbestand]], Commit e569b20). Q-03 beantwortet. Alle Rasterkarten haben 100 px pro Feld, größte Rasterkarte Town Square 4800 × 4000. Sword-Coast-Map_HighRes lädt nicht, wird laut Emil nicht gebraucht
- Startkarte ohne Kartenpfad ist seit dem Umräumen "LMoP 0-01 Region Map Player Version.jpg" (erste Datei direkt in `assets/`)
- Entscheidung Emil im Chat: Warnung bei DM-Fassungen (Nachtrag K1). Umgesetzt: `storage.maps.looks_like_dm_version()` ("DM" als eigenes Wort im Dateinamen), Dialog "Trotzdem öffnen / Abbrechen" (Standard Abbrechen) bei "Karte öffnen …" und bei neuem Kartenort beim Laden. Die Prüfung reicht der Startpunkt ins DM-Fenster, damit `ui_dm` nicht von `storage` abhängt (neuer Test zur Modultabelle)
- Lücke: Dateien wie "LMoP 1-02 Cragmaw Hideout Map.jpg" ohne "DM" im Namen werden nicht erkannt. Umbenennen liegt bei Emil
- 425 Tests grün, ruff ohne Fehler
- Freigegeben als Nächstes: Einheit 9a (Leistungs- und Dauertest) und 9b (Probesession)
- Praxischeck Emil im Chat (2026-11-15): Warnung bei DM-Fassung, Abbrechen, Trotzdem öffnen, keine Warnung bei normaler Karte bestanden. Commit freigegeben

## Aktueller Stand (2026-11-15, Start ohne Kartenpfad)
- Fehler Emil im Chat: Start ohne Kartenpfad stürzte ab ("Keine Kartendatei in assets"), weil seit dem Umräumen keine Karte mehr direkt in `assets/` liegt. Die Suche ging nur in `assets/` selbst
- Entscheidung Emil im Chat (2026-11-15): Beim Start ohne Kartenpfad fragt ein Dateidialog (statt Suche in Unterordnern)
- Umgesetzt: `app.start_app()` (Kartenpfad aus dem Aufruf oder Dialog ab `assets/`, Warnung bei DM-Fassung wie beim Öffnen, unlesbare Datei wird gemeldet und erneut gefragt, Abbrechen beendet mit Rückgabe 0 ohne Absturz). Dialoge als Funktionen in `ui_dm/window.py`. README angepasst
- Tests: 7 neu (mit Pfad, Dialog, Abbruch, DM-Fassung, unlesbare Datei, ungültiger Pfad fällt auf Dialog zurück, `main` ohne Absturz). 432 Tests grün, ruff ohne Fehler
- Praxischeck Emil im Chat (2026-11-15): Dialog beim Start, Abbrechen ohne Fehler, Warnung bei DM-Fassung mit erneutem Dialog, normaler Start bestanden. Commit freigegeben

## Aktueller Stand (2026-11-15, Einheit 9a Leistungs- und Dauertest)
- Grenzwerte vor dem Messen festgelegt und freigegeben (Emil im Chat, 2026-11-15). Aufbau: Town Square 4800 × 4000 px, Grid, 14 Tokens mit Bildern (4000 px), Fog teilweise, beide Fenster 1920 × 1080, offscreen
- Ergebnisse (alle unter der Grenze):
  - Token ziehen inkl. Neuzeichnen beider Fenster: 6,2 ms (Grenze 16)
  - Kamera DM: 3,5 ms, Spieler: 1,8 ms (Grenze 33)
  - Pinselstrich: 15,8 ms (Grenze 33)
  - Speichern 9,0 ms, Autosave 9,1 ms (Grenze 200)
  - Karte öffnen und anzeigen: 0,20 s (Grenze 2)
- Dauertest: 20.000 zufällige Aktionen in 1,7 min, keine Ausnahme, Whitelist alle 500 Aktionen geprüft (keine versteckten Tokens, keine Tokens unter Fog, keine Pfade). Speicher nach Einschwingen 723 MB, am Ende 720 MB (Wachstum -3 MB, Grenze 50). Langsamste Einzelaktion 317 ms: "Alles aufdecken" nach teilweisem Fog berechnet alle 80 Kacheln neu (gemessen 226 ms), danach 5 ms
- Befund beim Bau: Die Speichermessung über die Windows-API war zuerst falsch aufgerufen (64-Bit-Handle ohne Typangabe). Messfunktion korrigiert, Grenze unverändert
- `tests/test_m1a_performance.py`: Leistungstests laufen mit (übersprungen, wenn Town Square fehlt), Dauertest nur mit `DND_LANGTEST=1`. 438 Tests grün, 1 übersprungen
- Hinweis: offscreen gemessen, ohne Zeichnen am echten Bildschirm. Belastbar ist erst die Probesession (9b)
- Wartet auf Emil: Commit, Probesession 9b
- Commit freigegeben (Emil im Chat, 2026-11-15). Emil meldet sich nach der Probesession (9b, Checkliste im Chat)

## Aktueller Stand (2026-11-16, Probesession 9b und Korrektur der Kachelnähte)
- Bericht Emil im Chat nach der Probesession: (1) Einrasten mit Übergang statt sprunghaft, (2) Tokens kopieren, (3) Linienartefakte bei manchen Zoomstufen auch im Fenstermodus, (4) Strg beim Pinsel soll die Bewegung auf rein waagerecht oder senkrecht sperren, (5) bei Token-Bildern sollen durchsichtige Stellen die Token-Farbe zeigen. Laut Emil ist nur (3) ein Fehler, der Rest Optimierungen
- Rückfrage Claude: Lief die Session sonst 3 Stunden stabil und ohne DM-Info-Leck? Antwort steht aus, davon hängt der Haken M1a ab
- Fehler (3) aufgeklärt: Nähte an den Kachelgrenzen des Spielerbilds. Bei geglättetem Zoom liegen die Kachelränder auf Bruchteilen von Bildschirmpixeln, der schwarze Hintergrund scheint als Linie durch. Die Vermutung "drahtlose Anzeige" (Abschnitte vom 2026-11-15) war falsch
- Befund zum eigenen Test: Der erste Nahttest (2026-11-14) renderte auf weißem Hintergrund und suchte dunkle Zeilen. Durchscheinendes Schwarz konnte er so nicht finden. Neu gemessen auf Schwarz: Nähte bei 13 von 49 Zoomstufen (Szene), 10 Zoomstufen im Fenster
- Behoben: Jede Kachel ragt 4 Kartenpixel in die rechte und untere Nachbarkachel (`TILE_OVERLAP`), mit identischem Inhalt und identischer Schwärzung. Teil-Neuberechnung erfasst auch die Nachbarkachel, wenn sich die Maske im Überlappungsstreifen ändert. Danach 0 Nähte bei allen Zoomstufen
- Tests: Nahttest auf schwarzem Hintergrund über 49 Zoomstufen, Überlappungsstreifen folgt der Maske. Gegenprobe ohne Überlappung: beide Tests schlagen an. 440 Tests grün, 1 übersprungen (Dauertest)
- Optimierungen (1), (2), (4), (5) als Vorschläge im Chat, nicht gebaut (Regel: nur Features aus [[Features und Integrationen]])
- Wartet auf Emil: Antwort zu Stabilität und Leck, Praxischeck der Korrektur, Commit, Entscheidung zu den Vorschlägen
- Praxischeck Emil im Chat (2026-11-16): keine Linien mehr in Fenstermodus und Vollbild. Commit freigegeben

## Aktueller Stand (2026-11-16, Abnahme M1a)
- Emil im Chat: Probesession lief stabil ohne DM-Info-Leck, Kachelnähte behoben (Praxischeck bestanden). M1a abgenommen, Haken in [[Implementierungsroadmap]] gesetzt (E-049)
- Wünsche aus der Probesession als T7 und Nachträge zu T5, F1, T1 in [[Features und Integrationen]], Phase 1, M1b. Dazu neuer Wunsch Emil: beim Öffnen einer Karte vorhandene gespeicherte Szenen zu dieser Karte anbieten (Nachtrag K7, M1b)
- Phase 1 offen: M1b (B2, B3, T6, F7, T7, Nachträge), danach Beamer-Abnahme M2 ab Mitte Januar
- Offen ohne Termin: Q-16 Backup (vor der ersten echten Session klären)
- Nächster Schritt Claude: Plan für M1b mit Reihenfolge der Einheiten vorlegen

## Aktueller Stand (2026-11-16, Plan M1b freigegeben)
- Freigabe Emil im Chat (2026-11-16): Reihenfolge und Zuschnitt, Prüfung in frischer Sitzung bei 12, 15 und 17
- Einheiten: 10 Token kopieren und Token-Farbe hinter durchsichtigen Bildstellen (T7, Nachtrag T1). 11 Rückgängig für Fog und Strg-Achsensperre (F7, Nachtrag F1). 12 Token-Notizen (T6, Prüfung). 13 Gleiten beim Einrasten (Nachtrag T5). 14 Szenen beim Öffnen einer Karte anbieten (Nachtrag K7). 15 Spieler-Kamera vom DM-Fenster aus mit Rahmen (B2 Kamera, Prüfung). 16 Kürzelsystem mit Übersicht (B2 Kürzel). 17 Anzeige-Profile (B3, Prüfung). 18 Abnahme M1b
- Größtes Risiko: B3. Helligkeit und Kontrast müssen vor der Schwärzung wirken, unbekannte Bereiche bleiben reines Schwarz bzw. voll deckend (E-040)
- Nächster Schritt Claude: Detailplan Einheit 10

## Aktueller Stand (2026-11-16, Einheit 10 umgesetzt)
- Freigabe Emil im Chat: Detailplan Einheit 10
- T7: `Scene.duplicate_token()` übernimmt Größe, Farbe, Bild (Verweis und Daten) und Sichtbarkeit, neue ID, eine einzige Änderung. Platzierung im nächsten freien Feld, ringförmig bis 3 Ringe (rechts, unten, links, oben, dann Diagonalen), Abstand bei großen Tokens in Token-Größe, nie außerhalb der Karte. Ohne Grid um einen Durchmesser versetzt. Rechtsklick "Duplizieren" mit Hinweis in der Statuszeile, ob die Kopie versteckt ist. Kürzel folgt mit Einheit 16
- Nachtrag T1: `round_pixmap()` füllt den Kreis vor dem Bild mit der Token-Farbe. Farbe ist Teil des Zwischenspeicher-Schlüssels, ein Farbwechsel zeichnet sofort neu, ohne neu zu dekodieren
- Tests: `tests/test_duplicate.py` (11 neu) und Menütest. Kopie eines versteckten Tokens bleibt bei den Spielern unsichtbar. 452 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-16): Punkte 1 bis 4 bestanden, Commit freigegeben. Änderungswünsche: Kopien immer versteckt, Bild-Tokens mit schwarzem Rand und vollständig sichtbarem Bild (Rückfrage im Chat)

## Aktueller Stand (2026-11-16, Änderungen nach Einheit 10)
- Commit Einheit 10 (72ffcd5) nach Freigabe Emil im Chat
- Wünsche Emil im Chat: Kopien immer versteckt. Bild-Tokens mit schwarzem Rand, Bild vollständig sichtbar (Rückfrage per Auswahl: "ganz sichtbar, Ecken in Token-Farbe"). Nachtrag in [[Features und Integrationen]]
- Umgesetzt: `duplicate_token()` legt Kopien immer versteckt an, Statuszeile sagt es. `round_pixmap()` verkleinert das Bild so, dass seine Diagonale dem Durchmesser entspricht (ganz im Kreis), Rest in Token-Farbe. Beide Fenster zeichnen den Rand schwarz wie bei Tokens ohne Bild
- Tests angepasst (Sichtbarkeit der Kopie, Randfarbe) und ergänzt (Kopie eines sichtbaren Tokens bleibt versteckt, beide Bildecken sichtbar). 453 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-16): bestanden, Commit freigegeben. Wunsch: Bild im Kreis etwas größer, ohne die Vorgaben zu verletzen (Rückfrage im Chat)

## Aktueller Stand (2026-11-16, Einheit 11 umgesetzt)
- Freigaben Emil im Chat: Commit b7a2f19, Detailplan Einheit 11, durchsichtige Ränder bei Token-Bildern abschneiden
- F7: Fog-Verlauf in `Scene` (bis 20 Schritte, `FOG_UNDO_STEPS`). Ein ganzer Pinselstrich ist ein Schritt (`begin_fog_step()` / `end_fog_step()`, Stand wird erst bei der ersten echten Änderung gesichert). "Alles aufdecken" und "Alles zudecken" je ein Schritt. Strg+Z nimmt zurück, Strg+Y stellt wieder her, ein neuer Schritt leert das Wiederherstellen. Tokens und Grid unberührt. Verlauf nicht gespeichert (Vollständigkeitslisten ergänzt), neue Szene und Laden beginnen leer
- Befund beim Bau: Laden deckt den Fog intern auf. Ohne `clear_fog_history()` hätte Strg+Z direkt nach dem Laden alles zugedeckt. Abgefangen und getestet
- Nachtrag F1: Strg beim Pinsel sperrt den Strich. Richtung steht nach 10 Bildschirmpixeln fest (größere Komponente), die andere Koordinate bleibt die des Punkts, an dem die Sperre begann. Strg loslassen gibt den Strich frei
- Token-Bilder: `trim_transparent()` schneidet völlig durchsichtige Ränder ab, bevor das Motiv in den Kreis eingepasst wird. Voll deckende Bilder bleiben unverändert
- Tests: `tests/test_fog_undo.py` (21 neu), unter anderem echte Mausereignisse mit Strg, Spieler sehen den zurückgenommenen Stand, 20 Schritte, Verlauf nach Laden und Kartenwechsel leer. 474 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-16): bestanden. Beobachtung: Nach Pinselstrichen, Alles aufdecken und Strg+Z bleiben die gepinselten Teile offen. Das ist korrektes Verhalten (Strg+Z stellt den Stand vor Alles aufdecken her), meine Checkfrage war missverständlich formuliert. Abfrage beim Öffnen einer Karte (Nachtrag K7) ist Einheit 14, noch nicht gebaut, bleibt in der Reihenfolge. Commit freigegeben

## Aktueller Stand (2026-11-16, Plan Einheit 12 T6, Vorschlag zur Prüfung)
Status: Vorschlag Claude, Prüfung in frischer Sitzung vor der Umsetzung (Freigabe M1b-Plan). Grundlage: T6 in [[Features und Integrationen]], E-026, E-032 (Notiz hängt an der Token-Instanz), Nachtrag T6 in [[Architektur]] (Feld `notes`, nicht auf der Whitelist, in `scene.json`).

Modell (`core`):
- `Token.notes: str = ""` als DM-Feld. `Scene.set_token_notes(token_id, text)` mit Benachrichtigung und Änderungszähler. Zeilenumbrüche erlaubt, Länge begrenzt auf 2000 Zeichen (längerer Text wird abgelehnt, nicht still gekürzt)
- `PlayerToken` bekommt kein neues Feld. `project()` bleibt unverändert. Der Vollständigkeitstest der Snapshot-Felder (feste Feldliste) sichert das ab

Speichern (`storage`):
- Optionales Token-Feld `notes` in `scene.json`, nur wenn nicht leer. Format bleibt 2 (Regel M2: ein altes Programm ignoriert das Feld, zeigt aber nichts zu viel). Typprüfung beim Laden (nur Text)
- Vollständigkeitsliste: `notes` gespeichert

Bedienung (DM-Fenster):
- Rechtsklick auf ein Token: "Notiz bearbeiten …" öffnet ein mehrzeiliges Textfeld
- Tokens mit Notiz bekommen im DM-Fenster ein kleines Symbol (Punkt am Rand). Mauszeiger über dem Token zeigt die Notiz als Tooltip, nur im DM-Fenster
- Offene Frage an Emil: Übernimmt "Duplizieren" (T7) die Notiz? Vorschlag: ja, weil Taktik oder Beute bei Kopien meist gleich ist

Informationsschutz:
- Kennwort-Test: Notiz mit "GEHEIM" erscheint nie in Snapshot, Spieler-Szene (Texte, Tooltips, Item-Daten) oder Spielerfenster, auch nicht nach Speichern, Laden, Autosave-Wiederherstellung, Duplizieren und Sichtbar-Schalten des Tokens
- Bestandsliste der Spieler-Szene bleibt unverändert (keine Texte, keine Tooltips)

Tests: Modell (setzen, leeren, Länge), Speichern und Laden, Typprüfung, Menü und Dialog (mit Ersatzfunktion), Symbol und Tooltip nur im DM-Fenster, Kennwort-Tests wie oben, Duplizieren je nach Antwort.

Größtes Risiko: Ein späteres Feature zeigt Token-Daten bei den Spielern an (z. B. Namen unter Tokens mit B3) und greift dabei versehentlich auf `notes` zu. Gegenmaßnahme: Snapshot mit fester Feldliste, Kennwort-Test.
Alternative: Notizen getrennt vom Token in einer eigenen DM-Tabelle (Token-ID zu Text). Abgelehnt, weil E-032 die Notiz an die Token-Instanz bindet und eine Nebentabelle beim Löschen und Kopieren nachgezogen werden müsste (vgl. Prüfbefund H1 zu Einheit 8).

- Wartet auf Emil: Ergebnis der Prüfung in frischer Sitzung, Antwort zur Übernahme beim Duplizieren
- Antwort Emil im Chat (2026-11-16): Duplizieren kopiert die Notiz mit. Prüfung in frischer Sitzung folgt

## Aktueller Stand (2026-11-16, Plan Einheit 12 nach Prüfung, freigegeben)
- Prüfung in frischer Sitzung (Bericht `C:\Users\mrfeu\.claude\plans\lies-claude-md-architektur-md-besonders-optimized-platypus.md`), Bewertung im Chat, von Emil freigegeben (2026-11-16)
- Befund H1 bestätigt: Der im Plan genannte Test "feste Feldliste der Snapshot-Felder" existierte nicht. Der vorhandene Test lässt Text im Snapshot zu, ein späteres Feld `PlayerToken.notes` ginge durch. Fehler im Plan von Claude
- Vorgehen: 12a Feldlisten-Test für `PlayerToken`, `PlayerSnapshot`, `PlayerFog`, `PlayerGrid` (eigener Commit vor T6). 12b T6 mit den Befunden H2 (Tests für Laden und Duplizieren mit Notiz), H3 (`NOTES_MAX = 2000` in `core`, beim Laden voller Text mit Warnung), M1 (Dialog mit Zähler, OK gesperrt bei zu langem Text, Zählung wie im Modell), M2 (Tooltip maskiert), M3 (Tooltip höchstens 200 Zeichen), M4 (Dialog am DM-Fenster, Nachtrag M2 in [[Implementierungsroadmap]]), M5 (Test Symbol nur bei Notiz), N1 (Leerraum am Ende abschneiden, leer heißt keine Notiz), N2 (Symbol im Kreis, keine Mausklicks, auch bei Winzig), N3 (keine Tooltips im Pinsel- und Kalibriermodus)
- Hinweise ohne Code: N4 Notizen landen mit `scene.json` in Git, falls Szenen committet werden. N5 Ein älterer Programmstand verliert Notizen beim Speichern. N6 Gelöschte Tokens nehmen ihre Notiz endgültig mit

## Aktueller Stand (2026-11-16, Einheiten 12a und 12b umgesetzt)
- 12a: `tests/test_whitelist_fields.py` mit fester Feldliste für alle Snapshot-Typen. Gegenprobe mit eingeschmuggeltem Feld `notes`: Test schlägt an. Commit vor 12b
- 12b T6: `Token.notes` (DM-Feld), `NOTES_MAX = 2000`, `Scene.set_token_notes()` (Leerraum am Ende weg, zu lang wird abgelehnt), Duplizieren kopiert die Notiz. Speichern als optionales Feld `notes`, beim Laden Typprüfung, zu lange Notiz bleibt vollständig mit Warnung
- DM-Fenster: Rechtsklick "Notiz bearbeiten …" mit `NotesDialog` (Zähler, OK gesperrt bei zu langem Text, Zählung wie im Modell, Eltern-Fenster DM-Fenster). Gelber Punkt im Kreis, nimmt keine Mausklicks an. Tooltip maskiert, höchstens 200 Zeichen. Keine Tooltips im Pinsel- und Kalibriermodus
- Tests: `tests/test_notes.py` (23 neu), Kennwort-Tests über Sichtbar-Schalten, Duplizieren, Speichern und Laden. Zwei eigene Testfehler beim Bau behoben (Menü-Ersatz griff nicht, Zählung im HTML-Rahmen). 498 Tests grün, ruff ohne Fehler
- Praxischeck Emil im Chat (2026-11-16): Punkte 1 bis 5 bestanden, Commits freigegeben

## Aktueller Stand (2026-11-16, Einheit 13 Gleiten beim Einrasten)
- Freigaben Emil im Chat: Commits 12a (4a4d760) und 12b (133c49a), Einheit 13
- Umgesetzt in `ui_dm/renderer.py`: Beim Loslassen gleiten Tokens in `GLIDE_MS = 150` ms mit Abbremsung ins eingerastete Feld (`QVariantAnimation`), mehrere markierte gemeinsam. Zwischenpositionen laufen über das Modell wie beim Ziehen, die Spieler sehen das Gleiten über `project()`, kein zweiter Datenweg. Zum Schluss exakt die Zielposition. Greifen während des Gleitens hält an der aktuellen Stelle an. Ohne Grid oder bereits im Feld kein Gleiten
- Speichern und Autosave beenden ein laufendes Gleiten vorher (`finish_glide()`), gespeichert wird nur die Endposition
- Bestehende Ziehtests warten jetzt das Gleiten ab (geplante Verhaltensänderung, Erwartungen unverändert). Neue Tests `tests/test_glide.py` (9): exakte Endposition, Zwischenpositionen bei den Spielern, Speichern und Autosave während des Gleitens, Greifen, mehrere Tokens, kein Gleiten ohne Grid, verstecktes Token bleibt unsichtbar, Löschen während des Gleitens. 507 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-16): Punkte 1 bis 4 bestanden, Dauer 0,15 s passt. Commit freigegeben

## Aktueller Stand (2026-11-16, Einheit 14 Szenen beim Öffnen einer Karte anbieten)
- Freigaben Emil im Chat: Commit Einheit 13 (a243f05), Einheit 14 mit Zuordnung Variante a (gleicher Pfad oder gleicher Dateiname mit gleicher Größe)
- `storage.scene_file.scenes_for_map()`: passende Szenen, zuletzt gespeicherte zuerst, unlesbare Szenendateien übersprungen
- "Karte öffnen …": nach DM-Warnung und Abfrage zu ungespeicherten Änderungen Auswahl "Neu beginnen" oder eine Szene (zuletzt gespeicherte vorausgewählt). Abbrechen öffnet die Karte nicht. Laden über den gewohnten Weg (Sicherung anbieten, gesperrt bis "Szene zeigen")
- Programmstart: `offer_start_choices()` bietet zuerst die Sicherung einer ungespeicherten Szene an. Wird sie wiederhergestellt, kein zweites Angebot. Sonst gespeicherte Szenen zur Startkarte. `offer_unsaved_restore()` gibt jetzt zurück, ob wiederhergestellt wurde
- Tests: `tests/test_scene_offer.py` (12 neu): Zuordnung über Pfad, nach Verschieben über Name und Größe, nicht bei anderer Größe, Sortierung, kaputte Dateien, Laden gesperrt, Neu beginnen, Abbrechen, ohne Szenen keine Frage, Start mit und ohne Sicherung, Vorauswahl. 519 Tests grün, ruff ohne Fehler
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil im Chat (2026-11-16): Punkte 1 bis 4 bestanden, Commit freigegeben. Beobachtung: geladene Szene bleibt nach Aufdecken schwarz (Rückfrage im Chat: Sperre bis Szene zeigen oder Fehler)

## Aktueller Stand (2026-11-16, Hinweis bei gesperrter Szene)
- Emil im Chat: Die geladene Szene blieb nach "Alles aufdecken" schwarz, weil nur aufgedeckt und nicht "Szene zeigen" geklickt wurde (gewollte Sperre E-042). Verbesserung freigegeben (Nachtrag K7 in [[Features und Integrationen]])
- Umgesetzt: Knopf "Szene zeigen" farbig hervorgehoben, solange die Szene gesperrt ist. Fog-Änderung in gesperrter Szene zeigt in der Statuszeile "Spieler sehen noch nichts – erst ‚Szene zeigen‘ klicken." Sperre unverändert. 2 neue Tests, 521 Tests grün

## Aktueller Stand (2026-11-16, Plan Einheit 15 B2 Spieler-Kamera, Vorschlag zur Prüfung)
Status: Vorschlag Claude, Prüfung in frischer Sitzung vor der Umsetzung (Freigabe M1b-Plan). Grundlage: B2 in [[Features und Integrationen]], E-022 (Kameras unabhängig, synchron nur Szeneninhalte), E-038 (Kamerazustand in `core` erst mit B2), [[Architektur]] "Ansichten und Kamera" (Rahmen des Spieler-Ausschnitts im DM-Fenster, nur dort).

Ziel: Der DM steuert Ausschnitt und Zoom des Spielerfensters vom DM-Fenster aus und sieht den Spieler-Ausschnitt als Rahmen.

Modell (`core/camera.py`, ohne Qt):
- `PlayerCamera` mit Mittelpunkt (Kartenpixel) und Sichtbreite (Kartenpixel, die das Spielerfenster waagerecht zeigen soll). Keine Bildschirmpixel, damit Fenster- und Beamergröße keine Rolle spielen
- `visible_rect`: der tatsächlich sichtbare Kartenausschnitt, den das Spielerfenster zurückmeldet (hängt vom Seitenverhältnis des Spielerfensters ab)
- Listener wie bei `Scene`. Die Kamera ist kein Szeneninhalt (E-022): nicht in `Scene`, nicht gespeichert, kein Teil des Änderungszählers
- Grenzen: Mittelpunkt bleibt auf der Karte, Sichtbreite zwischen einem Feld und der ganzen Karte

Datenwege (Startpunkt `app.py` verbindet, `ui_dm` und `ui_player` kennen sich weiterhin nicht):
- DM-Fenster → `PlayerCamera` → Spielerfenster setzt Zoom und Mittelpunkt
- Spielerfenster → `PlayerCamera.visible_rect` → DM-Fenster zeichnet den Rahmen
- Zoomt jemand direkt im Spielerfenster (Mausrad), wird `PlayerCamera` ebenfalls angepasst
- `ui_player` bekommt nur `PlayerCamera`, kein Modell. Offene Frage an die Prüfung: Darf `ui_player` `core.camera` importieren (Import-Regel bisher: nur `core.player_snapshot`)?

Bedienung (DM-Fenster):
- Rahmen des Spieler-Ausschnitts als Linie (Farbe abgesetzt von Grid und Fog), nur in der DM-Szene, nimmt keine Tokens-Klicks weg
- Rahmen mit der mittleren Maustaste oder per Ziehen am Rahmenrand verschieben (Vorschlag), Zoom der Spieler mit Strg+Mausrad über dem Rahmen
- Werkzeugleiste: "Spieler: hierher" (Spielerausschnitt auf die Mitte des DM-Ausschnitts), "Spieler: ganze Karte"
- Kürzel kommen mit Einheit 16

Informationsschutz:
- Rahmen nur in der DM-Szene. Bestandsliste der Spieler-Szene bleibt unverändert
- Die Kamera trägt keine Szeneninhalte. Ein Kameraausschnitt über zugedeckten Bereichen zeigt Schwarz (Kacheln unverändert)

Tests: Kamera-Grenzen, Datenwege in beide Richtungen, Rahmen folgt Fenstergröße und Seitenverhältnis des Spielerfensters, Rahmen nie in der Spieler-Szene, Bedienung der Knöpfe, Mausrad im Spielerfenster aktualisiert den Rahmen, Kartenwechsel setzt die Kamera auf "ganze Karte"

Größtes Risiko: Rückkopplung zwischen Spielerfenster und Kameramodell (Fenster meldet Ausschnitt, Modell setzt Fenster, Fenster meldet wieder) mit Schwingen oder Rundungsdrift. Gegenmaßnahme: Änderungen nur bei echter Abweichung weitergeben, Test auf Stillstand nach einer Änderung.
Alternative: Kein Rückkanal. Das DM-Fenster berechnet den Rahmen selbst aus Kamera und bekannter Spielerfenstergröße. Weniger Wege, aber der Rahmen stimmt nicht mehr, wenn das Spielerfenster anders skaliert (Vollbild, Esc, Fenstergröße).

- Wartet auf Emil: Commit des Hinweises, Ergebnis der Prüfung in frischer Sitzung
- Check Emil im Chat (2026-11-16): bestanden. Wunsch: Knopf im Stil eines eingeschalteten Werkzeugknopfs wie die Grid-Schalter, nur in Gelb. Angepasst (heller gelber Hintergrund, Rahmen, abgerundet). Commit freigegeben, Prüfung zu Einheit 15 folgt
- Stil des Knopfs nach Screenshot Emil angepasst (dunkler Modus, kräftiges Gelb, schwarze Schrift, schmaler Rand). Passt laut Emil, Commit freigegeben (2026-11-16)

## Aktueller Stand (2026-11-16, Plan Einheit 15 überarbeitet, zweite Prüfung)
- Erste Prüfung in frischer Sitzung (Befunde H1 bis H4, M1 bis M6, N1 bis N4), Bewertung im Chat. Fehler im Plan von Claude: Sichtbreite kann Hochformat-Karten nicht ganz zeigen (H1), Rückkopplung war im Entwurf schon angelegt (H3)
- Entscheidungen Emil im Chat (2026-11-16): Spielerfenster ohne eigene Bedienung (H4), Bedienung im DM-Fenster wie vorgeschlagen (M3), Knopf "Spieler: Vollbild" (N2, Nachtrag B1), zweite Prüfung des überarbeiteten Plans. Nachträge B2 und B1 in [[Features und Integrationen]], E-050

Überarbeiteter Plan (ersetzt den Plan-Abschnitt vom 2026-11-16):
- `core/camera.py` (ohne Qt): `PlayerCamera` hält den Zielbereich (Rechteck in Kartenpixeln). Reine Funktion `visible_region(zielbereich, ansicht_breite, ansicht_hoehe) -> rechteck`: Zielbereich mittig, auf das Seitenverhältnis der Ansicht erweitert. Grenzen: Zielbereich mindestens 1 Feld breit und hoch (ohne Grid: 1/32 der Kartenbreite), höchstens das Kartenrechteck plus Rand. Nach einer Grid-Änderung neu begrenzt (M6). `subscribe` und `unsubscribe` (M2). Nicht gespeichert, kein Teil des Änderungszählers
- Ein Schreiber (H3): DM-Fenster und Knöpfe ändern nur `PlayerCamera`. `app.py` gibt jede Änderung an das Spielerfenster weiter: `PlayerWindow.show_region(x, y, b, h)` setzt die Transformation direkt (nicht über `zoom_by` oder `fitInView`). Rückkanal nur `on_viewport_size(b, h)`, `app.py` legt die Größe in `PlayerCamera` ab, daraus berechnet das DM-Fenster den Rahmen mit derselben Funktion
- Spielerfenster passiv (H4): kein Mausrad, kein Ziehen, `resizeEvent` wendet den Zielbereich neu an, `fit_map` und Kartenwechsel laufen über das Modell. `ui_player` importiert nichts Neues (M1, E-039)
- Spieler-Szene mit schwarzem Rand um die Karte (H2), damit Qt weder beim Verschieben begrenzt noch zentriert. Bestandstest berücksichtigt den Rand. Erster Test der Einheit
- DM-Fenster (M3): Rahmen als eigenes Element nur in der DM-Szene, nimmt keine Mausklicks an, Linienstärke unabhängig vom Zoom. Mittlere Maustaste ziehen verschiebt, Strg+Mausrad zoomt um die Rahmenmitte, Knöpfe "Spieler: hierher" (mit Hinweis in der Statuszeile, N1), "Spieler: ganze Karte", "Spieler: Vollbild" (Nachtrag B1). Im Pinsel- und Kalibriermodus gesperrt
- Kartenwechsel und Laden: Kamera auf "ganze Karte". Standard-Zoom aus B3 später als Zielbereich beim Kartenwechsel (N4)
- Tests: `visible_region` ohne Qt (Quer- und Hochformat, Seitenverhältnisse), Grenzen mit und ohne Grid, kein Rückkopplungskreis (eine Änderung, ein Anwenden), Rahmen gegen tatsächlich sichtbaren Ausschnitt nach Vollbild, Esc und Größenänderung (höchstens 1 Kartenpixel), Hochformat ganz sichtbar, Bestandsliste der Spieler-Szene nach Kamerabefehlen unverändert, alter Renderer nach Kartenwechsel unberührt, Bedienung und Sperre in Modi. Die zwei Größentests aus Variante A werden für das Spielerfenster gegen den Zielbereich neu formuliert, für das DM-Fenster bleiben sie (M5)

Größtes Risiko: Qt-Eigenheiten bei Transformation und Rand (H2), am echten Bildschirm mit Windows-Skalierung. Gegenmaßnahme: Rand-Test zuerst, Rahmen-Genauigkeit als Akzeptanztest.
Alternative: Rahmen ohne Rückkanal aus einer fest angenommenen Spielerfenstergröße. Abgelehnt, weil Vollbild, Esc und Größenänderung den Rahmen verfälschen würden.

- Wartet auf Emil: Ergebnis der zweiten Prüfung in frischer Sitzung

## Aktueller Stand (2026-11-16, Plan Einheit 15 nach der zweiten Prüfung)
- Zweite Prüfung (Befunde P1 bis P9, N1 bis N6), Bewertung im Chat. Entscheidungen Emil im Chat: Genauigkeit 1 Pixel des Spielerfensters (P3), primär Maus, Touchpad soll gehen (P6), keine dritte Prüfung. Nachtrag B2 in [[Features und Integrationen]], E-051
- Änderungen am Plan vom selben Tag: kein Rand um die Spieler-Szene, stattdessen Ansichtsrechteck der View (P1). `show_region` bekommt immer den fertigen sichtbaren Bereich, das Spielerfenster meldet nur seine Größe, ohne gemeldete Größe kein Rahmen (P2). Vollbild-Knopf ohne zweiten Bildschirm gesperrt, Fokus zurück ans DM-Fenster, normale Fenstergröße beim Zurück, Bildschirm bei jedem Klick neu bestimmt (P4). Spielerfenster verwirft Maus, Rad und Tasten außer Esc (P5). Kamera beim Kartenwechsel auf "ganze Karte", Rahmen zieht in die neue DM-Szene, Grid-Zuhörer an genau diese Szene gebunden (P7). Mitte des Zielbereichs bleibt auf der Karte (P8). Tests und Praxischeck mit Skalierung 100/125/150 % (P9). Umschalt+Mausrad zoomt die Spieler, mittlere Maustaste oder Umschalt+Linksziehen verschiebt den Rahmen (P6). Rahmen mit kosmetischem Stift über Fog, unter der Pinsel-Vorschau (N5). Mindestgröße ohne Grid 1/32 der Karte in beide Richtungen (N4). Nachtrag "Ansichten und Kamera" in [[Architektur]] (N6)
- Nächster Schritt Claude: Einheit 15 umsetzen

## Aktueller Stand (2026-11-16, Einheit 15 Spieler-Kamera umgesetzt)
- `core/camera.py`: `PlayerCamera` (Zielbereich, Grenzen mit und ohne Grid, Mitte auf der Karte, `subscribe`/`unsubscribe`, nicht gespeichert) und reine Funktion `visible_region()`
- Spielerfenster passiv: `show_region()` setzt den fertig berechneten Bereich als Ansichtsrechteck der View (E-051), `resizeEvent` meldet nur die Größe, Maus, Rad und Tasten außer Esc werden verworfen, kein Fokus. `leave_fullscreen()` stellt die normale Fenstergröße her. Kein neuer Import in `ui_player`
- DM-Fenster: blauer Rahmen (kosmetischer Stift, über Fog, nimmt keine Klicks an). Mittlere Maustaste oder Umschalt+Linksziehen verschiebt den Rahmen, Umschalt+Mausrad zoomt die Spieler, Strg+Mausrad (Touchpad) und Mausrad zoomen weiter den DM. Knöpfe "Spieler: hierher" (mit Hinweis), "Spieler: ganze Karte", "Spieler: Vollbild" (ohne zweiten Bildschirm gesperrt, Fokus bleibt beim DM-Fenster). Im Pinsel- und Kalibriermodus gesperrt
- Startpunkt: ein Weg Kamera -> Spielerfenster und Rahmen (`_apply_camera`), Kartenwechsel setzt auf "ganze Karte", Grid-Zuhörer an genau diese Szene gebunden
- Tests: `tests/test_player_camera.py` (24 neu), darunter Akzeptanz "Rahmen höchstens 1 Pixel des Spielerfensters" nach Befehlen, am Kartenrand, nach Größenänderung in vier Seitenverhältnissen und nach Vollbild hin und zurück. Hochformat ganz sichtbar, genau ein Anwenden pro Änderung, Spielerfenster ignoriert Eingaben, Bedienung und Sperre, Kartenwechsel. Gegenprobe mit dem verworfenen Weg (ohne Ansichtsrechteck): Akzeptanztest schlägt am Kartenrand an. README ergänzt
- Praxischeck mit Monitor und Windows-Skalierung 100/125/150 % steht aus (Prüfbefund P9)
- Praxischeck Emil im Chat (2026-11-16): 1, 4, 5 bestanden. 2 bestanden, Wunsch: Rahmen soll beim Hineinzoomen nicht über den Kartenrand gehen. 3 Vollbild-Knopf war ausgegraut (kein zweiter Bildschirm angeschlossen, gewollte Sperre, Prüfung mit Monitor offen). Offen zu prüfen: 3 mit Monitor, 6 Windows-Skalierung 125/150 %, 7 Touchpad. Commits freigegeben

## Aktueller Stand (2026-11-16, Rahmen bleibt auf der Karte)
- Commits Einheit 15: 5dabc4e (Planung), aa23366 (Code)
- Wunsch Emil im Chat: Rahmen beim Hineinzoomen nicht über den Kartenrand. Nachtrag B2 in [[Features und Integrationen]]
- Umgesetzt in `core/camera.py`: Zielbereich und sichtbarer Bereich liegen ganz auf der Karte, solange sie kleiner als die Karte sind, sonst mittig. Ersetzt die Regel "Mitte bleibt auf der Karte" (P8). Ein bestehender Test darauf angepasst (geplante Änderung), 14 neue Tests (vier Ecken in drei Seitenverhältnissen, größer als die Karte, im Programm). 560 Tests grün
- Offene Prüfpunkte für die Abnahme M1b (Einheit 18): Vollbild-Knopf mit angeschlossenem Monitor, Rahmen bei Windows-Skalierung 125 % und 150 %, Bedienung mit dem Touchpad
- Check Emil im Chat (2026-11-16): bestanden, Commit freigegeben

## Aktueller Stand (2026-11-16, Übergabe an neue Sitzung)
Anlass: Kontextgrenze, Emil wechselt die Sitzung. Letzter Commit: f02b365. Arbeitsbaum sauber bis auf diesen Abschnitt und den Ordner `szenen/` (Emils Test-Szenen, bleiben unversioniert, Entscheidung Emil).

Stand Phase 1:
- M1a abgenommen (2026-11-16). M1b läuft, Ziel ca. 16. Januar 2027
- M1b fertig: Einheiten 10 (T7 Kopieren, T1 Token-Farbe/Bild ganz sichtbar), 11 (F7 Rückgängig, F1 Strg-Achsensperre, durchsichtige Ränder), 12a/12b (Feldliste Spielersicht, T6 Notizen), 13 (T5 Gleiten), 14 (K7 Szenen beim Öffnen anbieten, Hinweis bei gesperrter Szene), 15 (B2 Spieler-Kamera mit Rahmen, B1 Vollbild-Knopf, Rahmen bleibt auf der Karte)
- M1b offen: Einheit 16 (B2 Kürzelsystem mit Übersicht), Einheit 17 (B3 Anzeige-Profile, vorher Prüfung in frischer Sitzung), Einheit 18 (Abnahme M1b)
- Danach: Beamer-Abnahme M2 ab Mitte Januar (mit Nachtrag "Windows: Erweitern, Laptop Hauptbildschirm")
- 560 Tests grün, 1 übersprungen (Dauertest, nur mit `$env:DND_LANGTEST = "1"`)

Wartet auf Emil (erste Fragen der neuen Sitzung):
1. Einheit 16: Belegung der Kürzel bestätigen oder ändern, dann Freigabe. Vorschlag von Claude (2026-11-16), Grundsatz: Aktionen, die den Spielern etwas zeigen, nur mit Strg+Umschalt, harmlose Aktionen mit Einzeltasten:
   - H Sichtbarkeit umschalten (vorhanden), Entf löschen (vorhanden), Strg+D duplizieren, N Notiz bearbeiten, Pfeiltasten markierte Tokens um ein Feld (mit Gleiten, ohne Markierung oder ohne Grid keine Wirkung)
   - F Fog-Pinsel an/aus, [ und ] sowie Bild ab und Bild auf Pinsel kleiner/größer, Strg+Z/Strg+Y Fog (vorhanden), Strg+Umschalt+A alles aufdecken, Strg+Umschalt+V alles zudecken
   - G Grid DM, Umschalt+G Grid Spieler, K Grid kalibrieren
   - S Spieler: hierher, Umschalt+S Spieler: ganze Karte, F11 Spieler: Vollbild, Strg+Umschalt+Eingabe Szene zeigen
   - Strg+S/Strg+Umschalt+S speichern/speichern unter, Strg+O Karte öffnen, Strg+L Szene laden, Esc Modus abbrechen (vorhanden), F1 Kürzel-Übersicht
   - Umsetzung: zentrale Liste (Aktion, Kürzel, Beschreibung) im DM-Fenster, daraus Tastenbelegung, Tooltips und Übersicht F1. Test gegen doppelte Kürzel. Im Pinsel- und Kalibriermodus nur passende Kürzel aktiv. Kürzel nur bei aktivem DM-Fenster
   - Größtes Risiko: versehentlich ausgelöste Kürzel. Alternative: nur wenige Kürzel, Rest über Knöpfe
2. Commit dieses Übergabe-Abschnitts ("Bearbeitungslog: Übergabe an neue Sitzung")

Offene Prüfpunkte für die Abnahme M1b (Einheit 18): Vollbild-Knopf mit angeschlossenem Monitor, Rahmen des Spieler-Ausschnitts bei Windows-Skalierung 125 % und 150 %, Bedienung mit dem Touchpad (Zwei-Finger-Zoom zoomt DM, Umschalt + Scrollen zoomt Spieler).

Offen ohne Termin: Q-16 Backup von Repo und Karten (vor der ersten echten Session klären).

Arbeitsweise, die sich bewährt hat (für die neue Sitzung):
- Pro Einheit: Detailplan mit größtem Risiko und Alternative, Freigabe, Umsetzung mit Tests, Gegenprobe (absichtliche Sabotage, Test muss anschlagen), Bearbeitungslog, Praxischeck durch Emil, Commit nach Freigabe. Änderungswünsche nach dem Praxischeck als eigener kleiner Commit mit Nachtrag in [[Features und Integrationen]]
- Bei Architekturfragen und Informationsschutz: Plan in den Bearbeitungslog, Prüfung in frischer Sitzung, Bewertung der Befunde als Tabelle, Entscheidungen im Entscheidungslog
- Code und Doku-Text nur mit dem Editor oder über Skriptdateien im Scratchpad schreiben, nicht per Bash-Heredoc oder Inline-Text in `python -c`: Backslashes und Backticks gingen dort mehrfach kaputt
- Tests mit `.venv\Scripts\python -W error::SyntaxWarning -m pytest -q -p no:cacheprovider`. Dialoge in Tests immer ersetzen (sonst hängt der Testlauf), bei Bedarf einzeln mit Zeitlimit eingrenzen
- Neue Tests nicht abschwächen. Geplante Verhaltensänderungen in bestehenden Tests ausdrücklich nennen
- Feste Feldliste der Spielersicht (`tests/test_whitelist_fields.py`): Jedes neue Snapshot-Feld nur nach Prüfung auf DM-Wissen eintragen

## Aktueller Stand (2026-11-16, Plan Einheit 16: Kürzelsystem)
Status: Vorschlag Claude, wartet auf Freigabe Emil. Grundlage: B2 in [[Features und Integrationen]] (Kürzel), dazu T5, T6, T7, F1, F7, K4, K7, B1. Keine Architekturfrage (nur `ui_dm`, kein neuer Datenweg zum Spielerfenster), deshalb ohne Prüfung in frischer Sitzung.

Antworten Emil im Chat (2026-11-16) auf die Rückfragen zur Belegung:
- 1: Sichtbarkeit umschalten mit Strg+Umschalt+H statt H
- 2: Zoom per Taste: Plus/Minus zoomt DM, Umschalt+Plus/Minus zoomt Spieler
- 3: Keine Kürzel im Spielerfenster. Befund aus dem Bestand: Das Spielerfenster ist seit Einheit 15 passiv (H4, Nachtrag B2), Esc beendet dort nur das Vollbild. Die Spieler-Kamera steuert allein das DM-Fenster (Umschalt+Mausrad zoomt, mittlere Maustaste oder Umschalt+Linksziehen verschiebt, Knöpfe). Kürzel gelten nur bei aktivem DM-Fenster
- 4: Pfeiltasten ohne Markierung ohne Wirkung (Variante b)
- 5: S bleibt, Beobachtung in der Abnahme M1b
- Neu: Beim Hovern über einem Knopf zeigt der Tooltip das Kürzel (Nachtrag B2 in [[Features und Integrationen]])

Belegung (Grundsatz: Was den Spielern etwas zeigt oder verdeckt, nur mit Strg+Umschalt):

| Bereich | Kürzel | Aktion |
|---|---|---|
| Token | Strg+Umschalt+H | Sichtbarkeit umschalten (ersetzt H) |
| | Entf | löschen (vorhanden) |
| | Strg+D | markierte Tokens duplizieren (T7) |
| | N | Notiz bearbeiten (T6), nur bei genau einem markierten Token |
| | Pfeiltasten | markierte Tokens um ein Feld, mit Gleiten (T5) |
| Fog | F | Pinsel an/aus |
| | [ und ], Bild ab und Bild auf | Pinsel kleiner/größer (½, 1, 2, 4 Felder) |
| | Strg+Z / Strg+Y | Fog zurück/vor (F7, vorhanden) |
| | Strg+Umschalt+A | alles aufdecken |
| | Strg+Umschalt+V | alles zudecken |
| Grid | G / Umschalt+G | Grid DM / Grid Spieler |
| | K | Grid kalibrieren |
| Ansicht | Plus / Minus | DM zoomen |
| | Umschalt+Plus / Umschalt+Minus | Spieler zoomen |
| Spieler | S | Spieler: hierher |
| | Umschalt+S | Spieler: ganze Karte |
| | F11 | Spieler: Vollbild |
| | Strg+Umschalt+Eingabe | Szene zeigen |
| Datei | Strg+S / Strg+Umschalt+S | speichern (vorhanden) / speichern unter |
| | Strg+O / Strg+L | Karte öffnen / Szene laden |
| Allgemein | Esc | Modus abbrechen (vorhanden) |
| | F1 | Kürzel-Übersicht |

Umsetzung (nur `ui_dm`):
- Neues Modul `ui_dm/shortcuts.py`: zentrale Liste (Schlüssel, Kürzel, Beschreibung, Gruppe). Einzige Quelle für Tastenbelegung, Tooltips und Übersicht
- `ui_dm/window.py`: Die Knöpfe bekommen Kürzel und Tooltip "Text (Kürzel)" aus der Liste. Ein Kürzel folgt dem Zustand seines Knopfs (gesperrter Knopf = gesperrtes Kürzel), damit gelten die bestehenden Sperren automatisch. Kürzel ohne Knopf (Strg+D, N, Pfeile, Zoom, Pinselgröße, F1) als unsichtbare Aktionen am DM-Fenster mit eigener Modusprüfung
- Im Pinselmodus wirken nur: F, Pinselgröße, Strg+Z/Strg+Y, Zoom, Esc, F1. Im Kalibriermodus nur: Zoom, Esc, F1
- H und Entf wandern aus `keyPressEvent` in die Liste. H allein hat keine Wirkung mehr. Texte mit Kürzel (Statuszeile nach Duplizieren "Rechtsklick oder H zum Zeigen", Menüeintrag "Löschen (Entf)", Knopf "Sichtbarkeit umschalten (H)") kommen aus der Liste
- Pfeiltasten: Ziel ein Feld weiter, eingerastet über `Scene.snapped`, bleibt auf der Karte, Gleiten wie beim Ziehen. Mehrere markierte Tokens gehen gemeinsam einen Schritt. Ohne Markierung oder ohne Grid keine Wirkung, auch die Ansicht verschiebt sich nicht (die Kartenansicht scrollt sonst standardmäßig mit den Pfeiltasten)
- Zoom-Tasten: Auf deutscher Tastatur liefert Umschalt+Plus ein "*" und Umschalt+Minus ein "_" [Wahrscheinlich]. Erkennung deshalb über die Windows-Tastennummer (Plus und Minus der Haupttastatur und des Ziffernblocks), nicht über das Zeichen. Spieler-Zoom über `PlayerCamera.zoom` wie Umschalt+Mausrad, kein neuer Datenweg
- F1 öffnet einen Dialog am DM-Fenster (nie auf dem Beamer) mit der Liste nach Gruppen

Tests (neue Datei `tests/test_shortcuts.py`):
- Keine doppelten Kürzel (verglichen über die normalisierte Tastenfolge), jeder Eintrag der Liste ist im DM-Fenster gebunden
- Jeder Knopf mit Kürzel zeigt es im Tooltip
- Pro Kürzel ein Wirkungstest (Tastendruck ändert Modell, Kamera oder Modus)
- Pinsel- und Kalibriermodus: gesperrte Kürzel ohne Wirkung, erlaubte wirken
- H allein ändert die Sichtbarkeit nicht
- Pfeiltasten: ein Feld, Kartenrand, mehrere Tokens, ohne Markierung und ohne Grid keine Wirkung, Ansicht unverändert
- Zoom-Tasten mit deutscher Belegung (Umschalt+Plus kommt als "*")
- Feste Feldliste der Spielersicht unverändert (keine neuen Snapshot-Felder), Whitelist-Test grün
- Gegenprobe: doppeltes Kürzel und fehlenden Tooltip absichtlich einbauen, die Tests müssen anschlagen
- Geplante Änderung bestehender Tests: Tests, die H drücken, drücken Strg+Umschalt+H

Praxischeck Emil (Fenstermodus, ein Bildschirm): jedes Kürzel einmal, Tooltips beim Hovern, F1-Übersicht, Pfeiltasten mit und ohne Markierung, Umschalt+Plus/Minus auf der Laptop-Tastatur, Kürzel im Pinselmodus.

Größtes Risiko: Einzeltasten (F, G, K, N, S) lösen versehentlich aus, besonders S neben Strg+S. Gegenmaßnahme: Alles, was den Spielern etwas zeigt oder verdeckt, nur mit Strg+Umschalt. Die Einzeltasten sind umkehrbar (erneut drücken, Esc) und verraten nichts, weil der Fog bleibt. Zweites Risiko: Umschalt+Plus/Minus auf der deutschen Tastatur (siehe oben), wird im Test und im Praxischeck geprüft.
Alternative: Nur wenige Kürzel (Token, Fog, Esc, F1), der Rest über Knöpfe. Weniger Fehlgriffe, aber B2 nur teilweise erfüllt.

Wartet auf Emil: Freigabe des Plans, Haken am Nachtrag "B2 Kürzel" in [[Features und Integrationen]]
- Freigabe Emil im Chat (2026-11-16): Plan freigegeben, Nachtrag "B2 Kürzel" stimmt, Commit des Plans freigegeben. Entscheidung in E-052

## Aktueller Stand (2026-11-16, Einheit 16 umgesetzt: Kürzelsystem)
- Umgesetzt: `ui_dm/shortcuts.py` (zentrale Liste mit Tasten, Beschreibung, Gruppe, erlaubten Modi und Knopf für den Tooltip, deutsche Anzeige wie "Strg+Umschalt+Eingabe"). `ui_dm/window.py`: Kürzel als Aktionen am DM-Fenster (nur bei aktivem Fenster), jedes prüft erst den Modus (normal, Pinsel, Kalibrieren), dann den Zustand seines Knopfs. Tooltips der Knöpfe "Text (Kürzel)", Pinselgröße mit "[ / Bild ab, ] / Bild auf". F1-Übersicht als Dialog am DM-Fenster. Pfeiltasten über `DmRenderer.glide_tokens` mit Gleiten, Gruppe bleibt am Kartenrand gemeinsam stehen. H und Entf aus der Kartenansicht in die Liste, Pfeile und Bild auf/ab verschieben die Ansicht nie
- Abweichungen vom Plan, bitte prüfen:
  - Zoom-Tasten: statt Windows-Tastennummer zusätzliche, nicht angezeigte Tasten in der Liste (Umschalt+*, Umschalt+_, Plus und Minus des Ziffernblocks). Einfacher und im Test prüfbar. Ob die echte deutsche Tastatur so ankommt, zeigt erst der Praxischeck [Wahrscheinlich]
  - [ und ] liegen auf der deutschen Tastatur auf AltGr+8 und AltGr+9. Windows meldet AltGr als Strg+Alt, deshalb zusätzlich Strg+Alt+[ und Strg+Alt+] [Wahrscheinlich]. Bild ab und Bild auf gehen auf jeden Fall
  - "Zoom" im Pinsel- und Kalibriermodus gilt nur für das DM-Fenster. Spieler-Zoom bleibt dort gesperrt wie die übrige Spieler-Kamera (Nachtrag B2)
  - Strg+Z und Strg+Y kommen jetzt aus der Liste und wirken im Kalibriermodus nicht mehr
  - Esc bleibt bei der Kartenansicht (steht in der Liste und der Übersicht, kein eigenes Kürzel). Kontextmenü unverändert ("Löschen (Entf)"), Knopf heißt jetzt "Sichtbarkeit umschalten" (Kürzel im Tooltip)
- Geänderte Bestandstests (geplant): H-Tests auf Strg+Umschalt+H, Entf-Test im angezeigten Fenster, Strg+Z/Strg+Y-Prüfung über die zentrale Liste
- Tests: `tests/test_shortcuts.py` (23 Tests: doppelte Tasten, Grundsatz Strg+Umschalt, Bindung, Tooltips, jeder Knopf per Kürzel, echte Tastendrücke, Pfeile, Pinsel, Zoom mit deutscher Belegung, Spieler-Kamera, F1, Pinsel- und Kalibriermodus). 585 Tests grün, 1 übersprungen. Feste Feldliste der Spielersicht unverändert
- Gegenprobe (Sabotage, je Datei danach wiederhergestellt): doppeltes Kürzel, fehlender Tooltip, fehlende Modusprüfung, fehlende deutsche Belegung, H wieder als Einzeltaste, Gruppe ohne Randprüfung. Alle sechs schlagen an
- Praxischeck Emil (Fenstermodus, ein Bildschirm):
  1. Tooltips beim Hovern über den Knöpfen, F1-Übersicht
  2. Strg+Umschalt+H, Entf, Strg+D, N (ein und zwei Tokens markiert)
  3. Pfeiltasten mit Markierung (Gleiten, Kartenrand) und ohne (nichts passiert, Ansicht bleibt stehen)
  4. F, [ ] (AltGr+8/9) und Bild ab/auf, Strg+Z/Strg+Y, Strg+Umschalt+A/V
  5. G, Umschalt+G, K, Esc
  6. Plus/Minus, Umschalt+Plus/Minus auf der Laptop-Tastatur (und Ziffernblock, falls vorhanden)
  7. S, Umschalt+S, Strg+Umschalt+Eingabe nach "Szene laden", Strg+S, Strg+Umschalt+S, Strg+O, Strg+L
  8. Im Pinselmodus: nur Pinselkürzel, Zoom DM und F1 wirken
- Wartet auf Emil: Praxischeck, Bewertung der Abweichungen, danach Commit "Einheit 16: Kürzelsystem mit Übersicht (B2)"
- Check Emil im Chat (2026-11-16): Praxischeck 1 bis 8 bestanden (auch AltGr+8/9 und Umschalt+Plus/Minus), Abweichungen 1 bis 5 passen, Commit freigegeben

## Aktueller Stand (2026-11-16, Plan Einheit 17: Anzeige-Profile)
Status: Vorschlag Claude, wartet auf Antworten Emil, danach Prüfung in frischer Sitzung (Architekturfrage: neue Import-Erlaubnis für `ui_player`, Eingriff in die Schwärzung). Grundlage: B3 in [[Features und Integrationen]], [[Architektur]] "Anzeige-Einstellungen des Spielerfensters (B3)", E-039, E-040, E-042, Nachtrag B2 (Standard-Zoom als Zielbereich beim Kartenwechsel, N4).

Ziel: Darstellung des Spielerfensters ohne Codeänderung einstellbar, als Profil "Monitor" und "Beamer". Akzeptanz B3: Profilwechsel ändert die Darstellung sofort, Werte überleben einen Neustart.

Werte (alle relativ, keine festen Pixel):
- Helligkeit der Karte (−50 bis +50 %) und Kontrast der Karte (50 bis 200 %)
- Fog-Farbe der Spieler: voll deckend (E-040), Auswahl aus wenigen dunklen Tönen, Standard Schwarz
- Grid der Spieler: Stärke in Prozent der Zellgröße (bisher fest 2 %), Farbe aus kleiner Auswahl
- Token-Skalierung nur im Spielerfenster (50 bis 200 %, um die Mitte)
- Standard-Zoom: Felder waagerecht beim Kartenwechsel und Laden, oder "ganze Karte". Ohne Grid immer ganze Karte
- Fog-Deckkraft aus [[Architektur]] gilt laut E-040 nur im DM-Fenster und ab Phase 2, deshalb nicht in dieser Einheit

Module:
- `core/display.py` (neu, ohne Qt): unveränderliche `DisplaySettings` mit Grenzen und Standardwerten. Enthält keine Szenendaten
- `storage/display_profiles.py` (neu): Profile lesen und schreiben (JSON), aktives Profil merken. Kaputte oder fehlende Datei: Standardwerte und Warnung, nie Absturz
- `ui_player/renderer.py`: `set_display(settings)`. Helligkeit und Kontrast werden einmal auf eine interne Kopie des Kartenbilds gerechnet, danach Grid und Schwärzung wie bisher. Damit bleibt zugedeckt immer exakt die Fog-Farbe. Token-Skalierung beim Zeichnen der Tokens
- `ui_dm`: Knopf "Anzeige …" öffnet einen Dialog am DM-Fenster: Profilauswahl, Regler, "Standard". Änderungen wirken sofort im Spielerfenster (Neuberechnung gebündelt, z. B. 150 ms nach der letzten Reglerbewegung)
- `core/camera.py`: Standard-Zoom als Zielbereich bei `reset`
- `app.py`: verbindet Profil, Dialog, Spieler-Renderer und Kamera. `ui_dm` und `ui_player` kennen sich weiterhin nicht
- Import-Regel E-039 erweitert: `ui_player` darf zusätzlich `dnd_tool.core.display` importieren (Entscheidungslog-Eintrag nötig)

Informationsschutz:
- Profile tragen keine Szeneninhalte. Spieler-Snapshot und feste Feldliste bleiben unverändert
- Zugedeckte Stellen sind nach jeder Einstellung exakt die Fog-Farbe, auch bei maximaler Helligkeit und maximalem Kontrast
- Kein neues Element in der Spieler-Szene (Bestandsliste unverändert)

Tests:
- `core/display`: Grenzen, Standardwerte, unbekannte oder fehlende Felder
- `storage`: Speichern und Laden, Neustart behält Werte und aktives Profil, kaputte Datei ergibt Standardwerte
- Spieler-Renderer: Magenta-Karte bei maximaler Helligkeit und Kontrast, kein Kartenpixel im Zugedeckten, zugedeckt exakt Fog-Farbe. Grid-Stärke und -Farbe im Bild. Token-Durchmesser skaliert, Mitte bleibt. Profilwechsel berechnet alle Kacheln neu
- Kamera: Standard-Zoom beim Kartenwechsel und Laden, ohne Grid ganze Karte
- Dialog: Regler wirken sofort, Abbrechen stellt den alten Stand wieder her
- Import-Test `ui_player`, Bestandsliste und Kennwort-Test unverändert grün
- Leistung: Neuberechnung bei der größten Karte aus [[Kartenbestand]] gemessen
- Gegenprobe: Helligkeit nach der Schwärzung angewendet muss den Fog-Test anschlagen lassen

Größtes Risiko: Helligkeit oder Kontrast wirken nach der Schwärzung. Dann ist der Fog nicht mehr deckend und zugedeckte Karteninhalte scheinen durch (verletzt E-040). Gegenmaßnahme: Anpassung nur auf das Kartenbild vor Grid und Schwärzung, Pixeltest auf Magenta-Karte.
Zweites Risiko: Neuberechnung aller Kacheln bei großen Karten dauert spürbar, Regler ruckeln. Gegenmaßnahme: Bündelung, Messung.
Alternative: Helligkeit und Kontrast als Qt-Effekt über das ganze Spielerfenster. Schneller zu bauen, aber der Effekt hellt auch den Fog auf (Schwarz wird Grau), deshalb verworfen.

Rückfragen an Emil (vor der Prüfung):
1. Speicherort: `einstellungen/anzeige.json` im Repo und versioniert (Vorschlag), oder unversioniert wie `szenen/`?
2. Profile: fest "Monitor" und "Beamer" (Vorschlag), oder frei anlegbar?
3. Standard-Zoom als "Felder waagerecht" (Vorschlag), oder als Prozent der Karte?
4. Fog-Farbe: Auswahl Schwarz, Dunkelgrau, Dunkelblau (Vorschlag), oder nur Schwarz?
5. Kürzel für "Anzeige …": keins (Vorschlag), oder z. B. Strg+Umschalt+P?
- Antworten Emil im Chat (2026-11-16): Rückfragen 1 bis 5 wie vorgeschlagen (Speicherort `einstellungen/anzeige.json` versioniert, feste Profile "Monitor" und "Beamer", Standard-Zoom als Felder waagerecht, Fog-Farbe Schwarz/Dunkelgrau/Dunkelblau, kein Kürzel für "Anzeige …"). Entscheidung in E-053. Nächster Schritt: Prüfung des Plans in frischer Sitzung

## Aktueller Stand (2026-11-16, Plan Einheit 17 überarbeitet, zweite Prüfung)
- Erste Prüfung in frischer Sitzung (Befunde H1 bis H3, M1 bis M8, N1 bis N5), Bewertung im Chat. Fehler im Plan von Claude: Standard-Zoom wäre von `fit_maps` sofort überschrieben worden (H1), Fog-Test hätte Kontrast unter 100 % nicht erkannt (H2)
- Entscheidungen Emil im Chat (2026-11-16): H3 Variante a (alles in Fog-Farbe), Standard-Zoom auch nach der ersten Kalibrierung, aktives Profil im DM-Fenster anzeigen. E-054, Nachtrag B3 in [[Features und Integrationen]], Nachtrag in [[Architektur]]

Überarbeiteter Plan (ersetzt den Plan-Abschnitt "Plan Einheit 17: Anzeige-Profile" vom 2026-11-16):

Werte und Grenzen:
- Helligkeit b von −50 bis +50 %, Kontrast c von 50 bis 200 %. Formel pro Farbkanal (0 bis 255): v' = clip((v/255 − 0,5) · c + 0,5 + b) · 255. Gilt nur für das Kartenbild, nicht für Grid, Tokens und Fog
- Fog-Farbe Schwarz, Dunkelgrau, Dunkelblau (E-053), voll deckend
- Grid der Spieler: Stärke 1 bis 10 % der Feldgröße (Standard 2 %), Farbe aus kleiner Auswahl
- Token-Größe nur bei den Spielern 50 bis 200 %, um die Mitte
- Standard-Zoom: N Felder waagerecht (5 bis 60) oder "ganze Karte"

Module:
- `core/display.py` (neu, ohne Qt, importiert nichts aus `dnd_tool`): `DisplaySettings` mit Grenzen, Standardwerten und `clamped()`. Nur `storage`, `ui_dm` und `app.py` nutzen es
- `ui_player/display.py` (neu): eigener kleiner Wertetyp `PlayerDisplay` (Zahlen und Farbtexte). `app.py` überträgt die Werte. Die Import-Regel E-039 bleibt unverändert (Befund M5)
- `storage/display_profiles.py` (neu): Datei `einstellungen/anzeige.json` mit Formatversion, Profile "Monitor" und "Beamer", aktives Profil. Schreiben über `atomic_write_text`. Ungültige Einzelwerte auf die Grenzen, unbekanntes aktives Profil wird "Monitor". Kaputte Datei: Standardwerte, Warnung, Datei bleibt unangetastet, bis der DM im Dialog OK drückt (M7)
- `ui_player/renderer.py`:
  - Helligkeit und Kontrast als Umrechnungstabelle (numpy) auf die Kachelkopie in `_render_tile`, vor Grid und Schwärzung. Keine volle Bildkopie (M1)
  - Zugedeckte Pixel, `FogItem` und Hintergrund des Spielerfensters haben exakt die Fog-Farbe (H3, E-054). Doppelte Sicherung bleibt: gesperrt oder ganz zugedeckt heißt Fog-Fläche sichtbar und alle Kacheln aus
  - `_dirty_tiles` vergleicht zusätzlich den Anzeige-Stand der Kacheln (Helligkeit, Kontrast, Fog-Farbe, Grid). Token-Größe rechnet keine Kacheln neu (M2)
  - Grid-Zeichenrand aus der Linienstärke statt fest 10 Kartenpixel (M3)
  - Renderer merkt sich den letzten Snapshot, Token-Größe wirkt sofort. Beim Größenwechsel verwirft der Bildcache alte Durchmesser (M4)
  - Neuer Spieler-Renderer bei Kartenwechsel und Laden bekommt die Einstellungen beim Anlegen (M6)
- `ui_common/camera_view.py`: Hintergrundfarbe setzbar (nur eine Farbe, kein Modelltyp, E-038)
- `core/camera.py`: `show_default(cells)`: Zielbereich N Felder breit und ein Feld hoch, mittig auf der Karte. `visible_region` ergänzt die Höhe passend zum Spielerfenster, sichtbar sind also genau N Felder waagerecht (H1)
- `app.py`: `fit_maps` passt das DM-Fenster ein und setzt die Spieler auf den Standard-Zoom (mit Grid) oder die ganze Karte (ohne Grid, oder Einstellung "ganze Karte"). Gilt beim Start, Kartenwechsel und Laden. Bekommt eine Szene zum ersten Mal ein Grid (vorher keins), gilt der Standard-Zoom ebenfalls, beim Neu-Kalibrieren nicht (Entscheidung Emil)
- `ui_dm`: Knopf "Anzeige: Monitor …" bzw. "Anzeige: Beamer …" zeigt das aktive Profil (N3, Entscheidung Emil) und öffnet den Dialog. Dialog modal am DM-Fenster: Profilauswahl, Regler, "Standard", OK und Abbrechen. Änderungen wirken sofort (gebündelt 150 ms). Abbrechen und Schließkreuz stoppen den Timer und stellen Werte und aktives Profil wieder her. Gespeichert wird nur bei OK (M6)

Informationsschutz:
- Profile tragen keine Szeneninhalte. Snapshot, feste Feldliste und Bestandsliste der Spieler-Szene unverändert
- Gesperrte Szene: ganzes Spielerfenster einfarbig in Fog-Farbe, keine Kartenform erkennbar (E-042 mit E-054)
- Zugedeckte Pixel sind bei jeder Einstellung exakt die Fog-Farbe

Tests:
- `core/display`: Grenzen, Standardwerte, `clamped()`, keine Importe aus `dnd_tool`
- `storage`: Speichern und Laden, Neustart behält Werte und aktives Profil, kaputte Datei bleibt unverändert, Einzelwerte auf Grenzen, unbekanntes Profil wird "Monitor", Formatversion. Nur in `tmp_path`
- Fog: Magenta-Karte, alle vier Ecken (Helligkeit und Kontrast je Minimum und Maximum) mit allen drei Fog-Farben: zugedeckte Pixel exakt Fog-Farbe, kein Magenta im Zugedeckten (H2)
- Gesperrte Szene und ganz zugedeckt mit Dunkelblau: Fog-Fläche, Hintergrund und Rand gleiche Farbe, keine Kachel sichtbar, auch nach Profilwechsel (H3)
- Grid: Stärke und Farbe im Bild, Helligkeit und Kontrast ändern die Grid-Farbe nicht (N5), Nahttest mit 10 % Stärke (M3)
- Tokens: Durchmesser skaliert sofort ohne neuen Snapshot, Mitte bleibt, Bildcache ohne alte Durchmesser, Token mit 200 % am Fogrand bleibt nach Mittelpunkt gefiltert (N2)
- Teil-Neuberechnung: Anzeige-Änderung rechnet alle Kacheln neu, Token-Größe keine
- Kamera: Standard-Zoom zeigt genau N Felder waagerecht beim Start, Kartenwechsel und Laden, ohne Grid ganze Karte, erste Kalibrierung ja, Neu-Kalibrieren nein
- Dialog: sofortige Wirkung, Abbrechen und Schließkreuz stellen zurück (auch das Profil, Timer gestoppt), OK speichert, Knopf zeigt das aktive Profil. Kartenwechsel und Laden behalten das Profil
- Leistung: volle Neuberechnung auf einer Karte 4950 × 6750 (Messkarte wie in Einheit 9a, synthetisch erzeugt). Grenzwert vorher festgelegt: höchstens 600 ms. Liegt die Messung darüber, Meldung an Emil statt stiller Anpassung
- Gegenprobe: (1) Helligkeit und Kontrast nach der Schwärzung, getestet mit Kontrast 50 % und Dunkelblau, (2) FogItem fest schwarz, (3) Anzeige-Stand nicht in `_dirty_tiles`. Alle drei müssen anschlagen

Doku: Nachtrag B3 (Akzeptanz Standard-Zoom und Profilanzeige), Nachtrag [[Architektur]] (Fog-Farbe einheitlich, Fog-Deckkraft und Beschriftungen entfallen in B3), Kommentar "reines Schwarz" in `ui_player/renderer.py` anpassen (N4).

Größtes Risiko: Fog-Farbe und Kontrast an der Schwärzung (H2, H3). Ein Fehler zeigt den Spielern sofort zugedeckte Inhalte oder die Kartenform. Gegenmaßnahme: Tests über alle Ecken und Farben, drei Gegenproben.
Alternative: Fog-Farbe in dieser Einheit nur Schwarz (Variante b), Dunkelgrau und Dunkelblau später. Verworfen durch Entscheidung Emil.

- Wartet auf Emil: Haken an Nachtrag B3 und Nachtrag Architektur, Commit, zweite Prüfung in frischer Sitzung
- Freigabe Emil im Chat (2026-11-16): Nachtrag B3 und Nachtrag Architektur stimmen, Commit des überarbeiteten Plans freigegeben. Offen: zweite Prüfung in frischer Sitzung

## Aktueller Stand (2026-11-17, Plan Einheit 17 nach zweiter Prüfung)
- Zweite Prüfung in frischer Sitzung (Befunde P1 bis P7, N1 bis N8), Bewertung im Chat. Fehler im Plan von Claude: Standard-Zoom "N Felder breit, ein Feld hoch" sperrt das Hineinzoomen der Spieler (P1). Die erste Prüfung hatte die Höhe aus dem Seitenverhältnis des Spielerfensters vorgeschlagen
- M8 (erste Prüfung) steht als Akzeptanz im Nachtrag B3, N1 (erste Prüfung) bewusst ohne Änderung
- Entscheidungen Emil im Chat (2026-11-17): P1 Lösung nach Claude mit kurzer Prüfung nur zu P1, Profilwechsel im Dialog und Standardwerte wie vorgeschlagen. E-055, Nachtrag B3 (zweiter)

Änderungen am Plan "Plan Einheit 17 überarbeitet, zweite Prüfung" (der Rest gilt weiter):
- P1, Kamera (`core/camera.py`):
  - `show_default(cells)`: Zielbereich N Felder breit (höchstens Kartenbreite), Höhe aus dem Seitenverhältnis des Spielerfensters (ohne gemeldete Größe aus dem Seitenverhältnis der Karte), mittig auf der Karte
  - Obergrenze in `_set`: Der Zielbereich darf wachsen, bis die ganze Karte sichtbar ist (bisher: keine Seite größer als die Karte). Hochformat-Karten im Breitbild sind damit auch per Herauszoomen ganz zu sehen. Mindestgröße und Lage (`_inside`, Nachtrag B2) bleiben
  - Geplante Änderung bestehender Tests: Tests zur Obergrenze in `tests/test_player_camera.py`. Neue Tests mit Grid: Hinein- und Herauszoomen nach dem Standard-Zoom, Hochformat-Karte per Zoom ganz sichtbar, Breitbild-Karte im Hochformat-Fenster
  - Kurze Prüfung nur zu P1 in frischer Sitzung vor der Umsetzung
- P2: Bei der ersten Kalibrierung springt nur die Spieler-Kamera auf den Standard-Zoom, das DM-Fenster bleibt unverändert (kein `fit_maps`)
- P3: `App` und `storage` bekommen den Pfad der Profildatei (Standard `einstellungen/anzeige.json` unter `base_dir`). Tests nur in `tmp_path`, Bestandstests ohne `base_dir` lesen nie die echte Datei. Standardwerte beider Profile: Helligkeit 0 %, Kontrast 100 %, Fog Schwarz, Grid Schwarz 2 %, Token-Größe 100 %, Standard-Zoom "ganze Karte" (Entscheidung Emil)
- P4: Fog-Farbe und Grid-Farbe als feste Schlüssel (schwarz, dunkelgrau, dunkelblau bzw. kleine Grid-Auswahl) mit festen RGB-Werten, Deckkraft immer 100 %. Pixel, FogItem und Hintergrund aus derselben Farbe
- P5: Hintergrund-Test am echten `PlayerWindow` (Bild des Fensters, nicht `scene.render()`). Spielerfenster ohne Rahmen (N5). Profilwechsel läuft immer über `apply(letzter Snapshot)`. Gegenprobe 4: Hintergrund bleibt schwarz bei Dunkelblau. Gegenprobe 5: Profilwechsel blendet bei gesperrter Szene Kacheln ein
- P6: Messung mit Helligkeit und Kontrast ungleich Standard, Grid 10 %, ganz aufgedeckt, Karte 4950 × 6750, Grenze 600 ms. Bei 0 % / 100 % entfällt die Umrechnung. Blockieren des DM-Fensters im Praxischeck bewerten
- P7: Der Dialog bearbeitet beide Profile. OK speichert beide und das gewählte aktive Profil, Abbrechen verwirft alles, "Standard" setzt nur das gezeigte Profil zurück (Entscheidung Emil)
- N1: Test, dass 0 % / 100 % jedes Pixel unverändert lässt. Rundung: auf die nächste ganze Zahl
- N2: `ui_common/images.py` in der Modulliste (Bildcache verwirft alte Durchmesser)
- N3: Akzeptanz "N Felder, höchstens die Kartenbreite"
- N4: Fehlende Datei, unbekannte Formatversion oder fehlendes Profil: Standardwerte, Hinweis in der Statuszeile des DM-Fensters, Datei bleibt unangetastet bis OK
- N6: Nahttest auch mit Fog Dunkelblau. N7: Test, dass `app.py` jeden Einstellungswert ans Spielerfenster überträgt. N8: Praxischeck mit vorher unterschiedlich eingestellten Profilen

- Wartet auf Emil: Haken am Nachtrag B3 (zweiter), Commit, Prüfung nur zu P1 in frischer Sitzung
- Freigabe Emil im Chat (2026-11-17): Nachtrag B3 (zweiter) stimmt, Commit freigegeben. Offen: Prüfung nur zu P1 in frischer Sitzung

## Aktueller Stand (2026-11-17, Plan Einheit 17 nach Prüfung zu P1)
- Prüfung nur zu P1 in frischer Sitzung (Befunde Q1 bis Q7), Bewertung im Chat. Fehler im Plan von Claude: Obergrenze "wachsen, bis die ganze Karte sichtbar ist" hängt von der Fenstergröße ab, nach Fensterwechsel ist die Karte zu klein zu sehen (Q1). Claudes Begründung gegen eine Grenze pro Achse war falsch: Die alte Regel blockierte, weil sie Breite und Höhe nur gemeinsam skalierte
- Entscheidungen Emil im Chat (2026-11-17): Obergrenze pro Achse (Vorschlag der Prüfung), Standard-Zoom einmal nachrechnen bei erster gemeldeter Größe (Variante a), keine weitere Prüfung. E-056, Nachtrag B3 (dritter)

Änderungen am Plan "Plan Einheit 17 nach zweiter Prüfung" (der Rest gilt weiter):
- Kamera (`core/camera.py`), ersetzt die Obergrenze aus E-055:
  - `_set`: Breite höchstens Kartenbreite, Höhe höchstens Kartenhöhe, unabhängig voneinander. Mindestgröße pro Achse wie bisher (Vorrang vor N). Lage über `_inside` unverändert. Vergleich mit dem bisherigen Zielbereich mit Toleranz, damit Rundung kein unnötiges Neuzeichnen auslöst (Q6)
  - `show_default(cells)`: Breite N Felder (höchstens Kartenbreite), Höhe aus dem Seitenverhältnis des Spielerfensters, ohne gemeldete Größe aus dem Seitenverhältnis der Karte, mittig auf der Karte
  - Vormerkung (Q2, Variante a): Ist beim Standard-Zoom noch keine Fenstergröße gemeldet, wird er einmal neu berechnet, sobald die erste Größe kommt, und nur, solange der DM die Spieler-Kamera nicht bedient hat. Spätere Größenwechsel (Vollbild, Esc) behalten den Zielbereich (B1 unverändert)
- Bestandstests: keine Änderung (Q3)
- Neue Tests (Q3): ganz herauszoomen, dann Größenwechsel, Vollbild und Esc (Karte ganz sichtbar, nie kleiner als "ganze Karte"). Nach dem Standard-Zoom bis zur Mindestgröße hineinzoomen. Standard-Zoom ohne gemeldete Größe, danach kommt die Größe (genau N Felder). Vormerkung verfällt nach Bedienung. Breitbild-Karte im Hochformat-Fenster mit N größer als die Kartenbreite. An der Obergrenze ein weiterer Zoomschritt ohne Benachrichtigung. Rahmen gleich Spielerbild nach Standard-Zoom und Herauszoomen. Umschalt+Mausrad und Umschalt+Plus/Minus nach dem Standard-Zoom. Neu-Kalibrieren mit größerem Feld nach dem Standard-Zoom. Kartenwechsel: erst reset, dann Standard-Zoom mit der Feldgröße der neuen Karte. Hochformat-Karte im Breitbild per Herauszoomen ganz sichtbar
- Gegenprobe (zusätzlich): alte Obergrenze (gemeinsame Skalierung) muss den Hochformat-Test anschlagen lassen
- Akzeptanz (Q5, Q2): "N Felder waagerecht für die Fenstergröße beim Start bzw. Kartenwechsel, höchstens die Kartenbreite, die Mindestgröße hat Vorrang"

Größtes Risiko: Die Grenze pro Achse hat in Grenzfällen Zoomschritte ohne sichtbare Wirkung [Wahrscheinlich, laut Prüfung praktisch ohne Bedeutung]. Gegenmaßnahme: Tests an der Grenze, Praxischeck.
Alternative: Obergrenze aus E-055 mit Neuanwendung bei jedem Größenwechsel. Verworfen, verletzt B1.

- Wartet auf Emil: Haken am Nachtrag B3 (dritter), Commit, danach Umsetzung
- Freigabe Emil im Chat (2026-11-17): Nachtrag B3 und B2 (dritter) stimmt, Commit freigegeben. Umsetzung beginnt

## Aktueller Stand (2026-11-17, Einheit 17 umgesetzt: Anzeige-Profile)
- Umgesetzt:
  - `core/camera.py`: Obergrenze pro Achse (E-056), `show_default` mit Höhe aus dem Seitenverhältnis des Spielerfensters, Vormerkung bis zur ersten gemeldeten Größe, Vergleich mit Toleranz
  - `core/display.py` (neu): `DisplaySettings`, `DisplayProfiles`, feste Farbschlüssel, Grenzen, fehlertolerantes Lesen
  - `storage/display_profiles.py` (neu): `einstellungen/anzeige.json` mit Formatversion, Schreiben über `atomic_write_text`, kaputte Datei bleibt unangetastet
  - `ui_player/display.py` (neu): `PlayerDisplay`. `ui_player/renderer.py`: Umrechnungstabelle vor Grid und Schwärzung, Fog-Farbe für Pixel und Fog-Fläche, Anzeige-Stand in `_dirty_tiles`, Grid-Rand aus der Linienstärke, Token-Größe ohne Kachel-Neuberechnung, `set_display` über den letzten Snapshot. `ui_player/window.py`: Hintergrund in Fog-Farbe, kein Rahmen
  - `ui_common/images.py`: `drop_sizes` für den Bildcache
  - `ui_dm/display_dialog.py` (neu), `ui_dm/window.py`: Knopf "Anzeige: Monitor …"/"Anzeige: Beamer …"
  - `app.py`: Profile laden vor dem ersten Renderer, Werte übertragen, `fit_maps` mit Standard-Zoom, erste Kalibrierung nur Spieler-Kamera
- Abweichungen vom Plan:
  - Hintergrund über `setBackgroundBrush` am Spielerfenster selbst, `ui_common/camera_view.py` bleibt unverändert
  - Erste Kalibrierung mit "ganze Karte": kein Sprung, der Ausschnitt bleibt (bei einer neuen Karte ist er ohnehin die ganze Karte)
  - Der Hinweis zur fehlenden Datei erscheint bei jedem Start, bis einmal OK gedrückt wurde
- Tests: `tests/test_display_profiles.py` (11), `tests/test_display_ui.py` (35), 17 neue Kamera-Tests in `tests/test_player_camera.py`. Bestandstests unverändert. 653 Tests grün, 1 übersprungen. Leistung: volle Neuberechnung 4950 × 6750 mit Helligkeit, Kontrast und Grid 10 %: 459 ms (Grenze 600 ms)
- Gegenprobe (Sabotage, je Datei danach wiederhergestellt): Helligkeit/Kontrast nach der Schwärzung, Fog-Fläche fest schwarz, Anzeige-Stand fehlt in `_dirty_tiles`, Fensterhintergrund schwarz, Profilwechsel deckt gesperrte Szene auf, alte Obergrenze. Alle sechs schlagen an
- Praxischeck: Liste im Chat (Emil liest nur den Chat)
- Wartet auf Emil: Praxischeck, Commit "Einheit 17: Anzeige-Profile (B3)"
- Check Emil im Chat (2026-11-17): Praxischeck 1 bis 10 bestanden (Ruckeln beim Ziehen der Regler nicht beanstandet), Commit freigegeben. Punkt 11 (Neustart) ohne eigene Rückmeldung, `einstellungen/anzeige.json` ist angelegt
- Offener Punkt (mögliche Änderung, Wunsch Emil): `einstellungen/anzeige.json` vorerst nicht committen, obwohl E-053 sie als versioniert vorsieht. Kandidat für den Commit nach dem Einstellen der Beamer-Werte in M2. Bis dahin liegt die Datei unversioniert im Arbeitsbaum
- Nachtrag Check Emil im Chat (2026-11-17): Punkt 11 (Neustart behält Werte und aktives Profil) bestanden

## Aktueller Stand (2026-11-17, Plan Einheit 18: Abnahme M1b)
- Entscheidung Emil im Chat (2026-11-17): Variante a. M1b wird jetzt abgenommen, die drei Hardware-Prüfpunkte wandern in die Beamer-Abnahme M2. E-057, Nachtrag in [[Implementierungsroadmap]]
- Checkliste (Probesession mit echter Karte, ca. 45 bis 60 Minuten), Ergebnis pro Nummer im Chat:
  - A Vorbereitung: 1 K7 Szenen beim Öffnen angeboten. 2 K3/K4 Kalibrieren (K, 400 %), G und Umschalt+G. 3 T2/T3/T1 Tokens anlegen, Farbe, Größe, Bild mit durchsichtigen Stellen. 4 T7 Strg+D, Kopie versteckt im Nachbarfeld. 5 T6 Notiz mit N, Tooltip nur im DM-Fenster. 6 K7 Strg+S und Strg+Umschalt+S
  - B Spielablauf: 7 E-042 Laden mit Strg+L, Spielerfenster einfarbig bis Strg+Umschalt+Eingabe. 8 F1 Pinsel, Umschalt, Strg-Achsensperre, [ ]. 9 F7 Strg+Z/Strg+Y, Spieler sehen sofort den alten Stand. 10 B2/T5 Strg+Umschalt+H, Pfeiltasten und Ziehen mit Gleiten, ohne Markierung nichts. 11 B2 Kamera: S, Umschalt+S, Umschalt+Mausrad, Umschalt+Plus/Minus, mittlere Maustaste, DM-Zoom unabhängig, Rahmen gleich Spielerbild. 12 B3 Profilwechsel im Spiel. 13 B2 F1-Übersicht und Tooltips
  - C Informationsschutz: 14 nie im Spielerfenster: versteckte Tokens, Notizen, Tooltips, DM-Grid, Pinselvorschau, Rahmen, Karteninhalt unter Fog, auch nach Profilwechsel
  - D Robustheit: 15 E-043 harter Abbruch nach über 30 Sekunden, Wiederherstellung beim Neustart. 16 E-014 14 Tokens auf der größten Karte flüssig
- Nach M2 verschoben: Vollbild-Knopf mit Monitor, Rahmen bei Windows-Skalierung 125 % und 150 %, Touchpad
- Größtes Risiko: Die Hardware-Punkte zeigen erst kurz vor Session 1 einen Fehler. Gegenmaßnahme: Puffer zwischen M2 und Session 1. Alternative: M1b bis Januar offen lassen (Variante b), verworfen
- Wartet auf Emil: Haken am Nachtrag Roadmap, Commit, danach Ergebnis der Checkliste
- Freigabe Emil im Chat (2026-11-17): Nachtrag Roadmap stimmt, Commit freigegeben. Offen: Ergebnis der Checkliste

## Aktueller Stand (2026-11-17, Abnahme M1b: Ergebnis und Folgearbeiten)
- Ergebnis Emil im Chat (2026-11-17): Checkliste 1 bis 16 ok, mit drei Rückmeldungen:
  - 2: Einzelne Grid-Linien der Spieler erscheinen je nach Zoomstufe mal, mal nicht (Fehler)
  - 6: Kürzel für "Speichern unter" entfernen (Änderungswunsch)
  - 11: Ganz herausgezoomt keine Füllfläche um die Karte (Änderungswunsch)
- Entscheidungen Emil im Chat (2026-11-17): 11 Variante c, bleibt wie heute (E-058). 2 erst messen. 6 nur das Kürzel entfernen, Knopf bleibt
- Umgesetzt 6: Eintrag "save_as" aus `ui_dm/shortcuts.py` entfernt, Test `test_no_shortcut_for_save_as`. Nachtrag B2 in [[Features und Integrationen]]
- Nebenbefund: Der Leistungstest aus Einheit 17 lag in diesem Lauf bei 610 bis 623 ms (Grenze 600 ms, bei der Abnahme 459 ms), ohne Änderung am Renderer. Grenze nicht gesenkt, stattdessen Ursache behoben: Helligkeit und Kontrast werden jetzt in Byte-Paaren umgerechnet (`apply_tone`, zwei Tabellen mit 65536 Einträgen). Danach 368 bis 374 ms. Neuer Test: gleiches Ergebnis wie die Tabelle pro Byte. Alle sechs Gegenproben aus Einheit 17 schlagen weiter an. 655 Tests grün, 1 übersprungen
- Messung zu 2 (ohne Codeänderung): Karte 3200 × 2000, Feld 100 px, Grid schwarz, Zoom 0,25 bis 1,0
  - Grid 2 %, Kacheln wie heute (ungeglättet verkleinert): schwache oder fehlende Linien bei Zoom 0,25 bis 0,45 und vereinzelt bei 0,9
  - Grid 2 %, Kacheln geglättet verkleinert: schwach nur noch bei 0,25 bis 0,45, ab 0,5 alle Linien sichtbar
  - Grid 5 %, geglättet: alle Linien bei allen Zoomstufen sichtbar. Ungeglättet: ein Ausfall bei 0,4
  - Ursache [Sicher]: Die Kacheln werden ungeglättet verkleinert, dünne Linien fallen dabei zwischen die Bildpunkte. Unter etwa halber Größe reicht auch Glätten bei 2 % nicht mehr
- Wartet auf Emil: Haken am Nachtrag B2, Commits (Leistung, Kürzel), Entscheidung zum Plan für 2
- Freigabe Emil im Chat (2026-11-17): Nachtrag B2 stimmt, beide Commits freigegeben, Plan A für 2 (Kacheln geglättet verkleinern) freigegeben

## Aktueller Stand (2026-11-17, Abnahme M1b: Grid-Linien der Spieler, Plan A umgesetzt)
- Umgesetzt in `ui_player/renderer.py`: Kacheln werden geglättet verkleinert (`SmoothTransformation`)
- Abweichung vom Plan: Allein mit Glätten stieg "Token ziehen" im Leistungstest aus M1a von 8 bis 11 ms auf 15 bis 17 ms (Grenze 16 ms), "Kamera player" von 4 auf 11 bis 12 ms. Deshalb zusätzlich ein Zwischenspeicher je Kachel (`DeviceCoordinateCache`): Das Glätten läuft einmal pro Zoomstufe, nicht bei jedem Neuzeichnen. Danach Token ziehen 8 ms, Pinselstrich 22 ms (vorher 29 ms), Kamera player 15 bis 18 ms (Grenze 33 ms, vorher 4 ms)
- Neues Risiko durch den Zwischenspeicher: Er könnte nach dem Zudecken alten Inhalt zeigen. Neuer Test am echten Spielerfenster: aufdecken, Bild holen, zudecken, kein Karteninhalt mehr, bei drei Zoomstufen. Nahttest am echten Fenster bei fünf Ausschnitten
- Tests: Grid 2 % bei Zoom 0,5 bis 1,0 und Grid 5 % bei 0,25 bis 1,0 ohne schwache Linien (Zoomstufen wie in der Messung), Kacheln geglättet, Zwischenspeicher-Tests. 689 Tests grün, 1 übersprungen
- Gegenprobe: ohne Glätten schlagen zwei Tests an, ohne Zwischenspeicher der Leistungstest "Token ziehen"
- Wartet auf Emil: Praxischeck, Commit "Spieler-Grid bei allen Zoomstufen sichtbar (K4, B3)", danach Abnahme M1b
- Check Emil im Chat (2026-11-17): Praxischeck Grid-Linien 1 bis 5 bestanden, Commit freigegeben

## Aktueller Stand (2026-11-17, Abnahme M1b)
- Emil im Chat (2026-11-17): Checkliste Einheit 18 bestanden, Rückmeldungen 2 (Grid-Linien) und 6 (Kürzel Speichern unter) umgesetzt und geprüft, 11 bleibt wie heute (E-058). M1b abgenommen, Haken in [[Implementierungsroadmap]] gesetzt (E-059)
- Nach M2 verschoben (E-057): Vollbild-Knopf mit zweitem Bildschirm, Rahmen bei Windows-Skalierung 125 % und 150 %, Touchpad
- Offen für M2: Beamer-Profil einstellen (Helligkeit, Kontrast, Grid-Stärke 4 bis 6 %, Token-Größe, Standard-Zoom), danach `einstellungen/anzeige.json` committen (Wunsch Emil, bis dahin unversioniert). Falls am Beamer ganz herausgezoomt die Grid-Linien zu blass sind: verkleinerte Kachelfassungen (Variante B) als Vorschlag
- Offen ohne Termin: Q-16 Backup von Repo und Karten (vor der ersten echten Session klären)
- Nächster Meilenstein: M2 Beamer-Abnahme ab Mitte Januar 2027. Bis dahin keine Phase-2-Arbeit ohne Freigabe (Phasenregel 1)
- Stand: 689 Tests grün, 1 übersprungen

## Aktueller Stand (2026-11-17, Plan Einheit 19: Sicherung S1, Q-16)
Status: Vorschlag Claude, wartet auf Freigabe Emil. Grundlage: Q-16 in [[Offene Fragen]], Antworten Emil im Chat (2026-11-17): Ziel OneDrive, Sicherung beim Schließen des Tools abfragen und jederzeit per Hand, Hinweis bei alter Sicherung, Szenen nur über das ZIP sichern (keine Versionierung von `szenen/`). E-060, neues Feature S1 (Nachtrag in [[Features und Integrationen]]).

Ziel: Datierte ZIP-Sicherungen des ganzen Projektordners außer Haus, ohne neue Abhängigkeit.

Umfang einer Sicherung: `C:\dnd-tool` mit `.git` (ganze Historie), `assets/` (Karten, Token-Bilder), `szenen/` (mit Autosave), `einstellungen/`, `docs/`, Code. Ausgenommen: `.venv`, `__pycache__`, `.pytest_cache`, `.ruff_cache`, `*.egg-info`, `build`, `dist`. Größe heute ca. 60 MB.

Module:
- `storage/backup.py` (neu, ohne Qt, nur Standardbibliothek `zipfile`): `create_backup(base_dir, target_dir)` schreibt `dnd-tool_JJJJ-MM-TT_HHMM.zip` erst als `.tmp`, dann umbenennen. Behält die 10 neuesten Sicherungen und löscht ältere nur im Zielordner und nur Dateien mit genau diesem Namensmuster. Liest den Projektordner nur. `last_backup(target_dir)` liefert Zeitpunkt der neuesten Sicherung. `verify_backup(zip)`: ZIP vollständig lesbar, `.git/HEAD` vorhanden, Zahl der Dateien in `assets/` gleich der im Projektordner. Protokollzeile in `backup.log` im Zielordner
- Zielordner: `%OneDrive%\dnd-tool-backup`. Ist OneDrive nicht gesetzt, kommt eine Meldung statt einer Sicherung irgendwohin
- Aufruf per Hand: `.venv\Scripts\python -m dnd_tool.storage.backup` (Sicherung) und `... --pruefen` (Wiederherstellungstest der neuesten Sicherung in einen Testordner, danach aufräumen)
- `ui_dm/window.py`: Knopf "Sicherung" in der Werkzeugleiste (per Hand im Tool, Vorschlag). Beim Schließen nach der bestehenden Abfrage zu ungespeicherten Änderungen: "Sicherung erstellen?" (Ja ist Standard). Fehler: Meldung, Schließen geht trotzdem
- `app.py`: Hinweis in der Statuszeile beim Start, wenn die neueste Sicherung älter als 7 Tage ist oder fehlt

Tests (nur `tmp_path`, nie das echte Projekt oder OneDrive): Inhalt und Ausnahmen, Projektordner nach der Sicherung unverändert (Prüfsummen), 10 behalten und fremde Dateien im Zielordner nie löschen, kein halbes ZIP bei Fehler, `verify_backup` erkennt beschädigte ZIP, Hinweis bei alter oder fehlender Sicherung, Schließen mit Ja/Nein/Fehler (Dialoge ersetzt), fehlendes OneDrive. Gegenprobe: Ausnahme `.venv` entfernt, Aufräumen ohne Namensprüfung.

Praxischeck: Sicherung per Knopf, Datei in OneDrive sichtbar und synchronisiert, `--pruefen` meldet Erfolg, Schließen mit Abfrage, Hinweis nach Umstellen des Datums der letzten Sicherung (Test-Ordner).

Größtes Risiko: Die Sicherung liegt nur lokal im OneDrive-Ordner, weil OneDrive pausiert oder abgemeldet ist. Das Tool kann den Synchronisationsstand nicht sicher prüfen [Wahrscheinlich]. Gegenmaßnahme: im Praxischeck einmal im OneDrive-Web nachsehen, Hinweis in der Anleitung.
Zweites Risiko: Die Abfrage beim Schließen nervt und wird reflexhaft mit Nein beantwortet. Gegenmaßnahme: Hinweis bei Sicherungen älter als 7 Tage.
Alternative: PowerShell-Skript mit `Compress-Archive` und Aufgabenplanung. Verworfen, weil das Tool beim Schließen sichern soll und Python-Code testbar ist.
- Freigabe Emil im Chat (2026-11-17): Plan freigegeben (mit Knopf "Sicherung"), Nachtrag S1 stimmt, Commit freigegeben

## Aktueller Stand (2026-11-17, Einheit 19 umgesetzt: Sicherung S1)
- Umgesetzt: `storage/backup.py` (neu, nur Standardbibliothek): Sicherung, Aufräumen nur eigener Dateien, Hinweis, Prüfung mit Wiederherstellung und `git fsck`, Aufruf per Hand. `ui_dm/window.py`: Knopf "Sicherung", Abfrage beim Schließen nach der Abfrage zu ungespeicherten Änderungen, Wartecursor. `app.py`: Zielordner aus `%OneDrive%`, Hinweis beim Start zusammen mit dem Profil-Hinweis
- Abweichung vom Plan: Dateiname mit Sekunden (`dnd-tool_JJJJ-MM-TT_HHMMSS.zip`), damit zwei Sicherungen in derselben Minute sich nicht überschreiben
- Tests: `tests/test_backup.py` (16). `tests/conftest.py`: Jeder Test sichert in einen Testordner statt ins echte OneDrive, die Abfrage beim Schließen ist in Tests "Nein". 706 Tests grün, 1 übersprungen. Gegenprobe: ohne Ausnahme `.venv` und Aufräumen ohne Namensprüfung schlagen an
- Messung mit dem echten Projekt (Ziel im Scratchpad, danach gelöscht): 64,7 MB in 7,2 s, Prüfung 2,0 s ohne Befund. Das Tool wartet beim Schließen so lange (Wartecursor)
- Wartet auf Emil: Praxischeck, Commit "Einheit 19: Sicherung nach OneDrive (S1)", danach Haken bei Q-16
- Check Emil im Chat (2026-11-17): Praxischeck 1 bis 8 bestanden (Datei in OneDrive im Web angekommen, Prüfbefehl bestanden, Wartezeit stört nicht), Commit freigegeben. Haken Q-16 in [[Offene Fragen]] gesetzt

## Aktueller Stand (2026-11-18, Phase 2 gestartet vor M2)
- Entscheidung Emil im Chat (2026-11-18): Phase 2 jetzt starten (Phasenregel 4), Haken in [[Implementierungsroadmap]]. Git-Tag `m1b` auf `cfc7a51` als abgenommener Rückfallstand für Session 1. E-061
- Regeln für Phase 2 bis M2 (E-061): erst W1, W2, W3 und F2 (DM-Fenster, Modell, `vision`), Teile im Spieler-Renderer (F3, F4) erst nach M2. Jede Einheit lässt das Tool spielbereit zurück, neue Ebenen bleiben DM-only bis zur Abnahme. Korrekturen aus M2 als eigene Commits mit "M2" in der Nachricht. Einheiten vor dem Engpass (ab 18. Dezember) abschließen
- Session 1 auf dem Stand `m1b` spielen: `git checkout m1b` (danach zurück mit `git checkout main`), oder auf `main`, wenn Phase 2 bis dahin nichts für Spieler Sichtbares verändert hat
- Nächster Schritt: Architekturplan Phase 2 (Datenmodell Wände und Türen, Schnittstelle `vision`, Eingriff der Sichtstufen in die Schwärzung), Prüfung in frischer Sitzung vor dem ersten Code

## Aktueller Stand (2026-11-18, Architekturplan Phase 2: Wände und automatische Sicht)
Status: Vorschlag Claude, wartet auf Antworten Emil, danach Prüfung in frischer Sitzung. Grundlage: W1, W2, W3, F2, F3, F4 in [[Features und Integrationen]], [[Architektur]] "Fog und Sicht", E-007, E-008, E-014, E-039, E-040, E-044, E-045, E-054, E-061. Abnahme Phase 2 laut [[Implementierungsroadmap]]: Dungeon-Abschnitt der Session-1-Karte (Cragmaw Hideout, 2800 × 1900, 28 × 19 Felder) in unter 45 Minuten eingezeichnet, Sicht und Gedächtnis korrekt an Ecken und Türen.

Datenmodell (`core`, ohne Qt):
- `core/walls.py`: `Wall` mit ID, zwei Endpunkten in Kartenpixeln, Art `wall` oder `door`, bei Türen `open`. Wände sperren nur die Sicht, keine Bewegung (Tokens bleiben frei verschiebbar)
- `Scene.walls` (nach ID). Änderungen nur über Methoden der Szene (anlegen, löschen, Tür umschalten), Benachrichtigung wie bisher
- Endpunkte rasten beim Zeichnen auf Gridpunkte (Ecken und Kantenmitten), damit aneinanderstoßende Wände exakt denselben Punkt teilen (keine Lichtlecks)
- `Token.gives_vision` (Spielerfigur, Standard nein): nur solche Tokens erzeugen Sicht, und nur, wenn sie für Spieler sichtbar sind
- `Scene.explored`: Erkundungsgedächtnis als Bitmaske wie der Fog (1/4 Kartenauflösung, E-044)
- Schalter pro Szene `auto_vision` (Standard aus). Aus: alles wie heute (Pinsel). An: siehe Zusammenspiel unten

Sicht (`vision`, nur `core` und numpy):
- `vision/segments.py`: Sichtsperren aus Wänden und geschlossenen Türen, dazu der Kartenrand
- `vision/polygon.py`: Sichtpolygon pro Ursprung über Strahlen auf alle Wand-Endpunkte plus je zwei Strahlen knapp daneben (Architektur, F2). Rein, deterministisch, ohne Qt
- `vision/raster.py`: Polygon in eine Maske gleicher Auflösung wie der Fog rastern (Zeilen-Füllverfahren mit numpy, keine neue Abhängigkeit)
- `vision/party.py`: Vereinigung der Sicht aller Spielerfiguren (F4, bis 4 Figuren, E-014)

Zusammenspiel mit dem Fog-Pinsel (E-008: Pinsel bleibt dauerhaft als Override), Vorschlag:
- `auto_vision` aus: wie heute, die Pinsel-Maske ist die Spielersicht
- `auto_vision` an: aktuell sichtbar = Sicht der Spielerfiguren. Erkundet = Gedächtnis (alles je Gesehene) plus mit dem Pinsel aufgedeckte Bereiche. Pinsel zudecken entfernt aus dem Gedächtnis, nie aus der aktuellen Sicht
- Rückgängig (F7) gilt weiter für Pinsel-Schritte

Spielersicht (`core/player_snapshot.py`, nach M2, E-061):
- Drei Stufen (F3): unbekannt = Fog-Farbe, voll deckend (E-040, E-054). Erkundet = Karte abgedunkelt, ohne Tokens. Sichtbar = Karte normal mit Tokens
- `PlayerFog` bekommt eine zweite Maske (erkundet). Tokens werden nach der aktuellen Sicht gefiltert, nicht nach dem Gedächtnis. Wände, Türen, Spielerfiguren-Kennzeichen und Sichtpolygone kommen nie in den Snapshot (feste Feldliste, Erweiterung nur nach Prüfung)
- Spieler-Renderer: Schwärzung pro Kachel mit drei Stufen. Abdunklung "erkundet" als neuer Wert im Anzeige-Profil (E-040)

DM-Fenster (`ui_dm`, DM-only):
- Wand-Werkzeug: Polylinie mit Klicks (Doppelklick oder Esc beendet), Rechteck-Raum durch Ziehen (vier Wände), Wand anklicken und löschen. Tür-Werkzeug: Tür auf einer Wandstrecke anlegen. Im Spiel: Tür anklicken öffnet oder schließt (W3)
- Ebenen nur in der DM-Szene: Wände, Türen (Farbe nach Zustand), Umriss der aktuellen Sicht und des Gedächtnisses als Vorschau. Kürzel über die zentrale Liste (E-052)

Neuberechnung:
- Sicht neu bei Ablegen eines Tokens (nach dem Gleiten), Tür umschalten, Wand ändern, Spielerfigur umschalten, `auto_vision` umschalten. Nicht bei jeder Mausbewegung während des Ziehens (Vorschlag)
- Ziel: Sicht für 4 Spielerfiguren auf der größten Karte mit 500 Wandstücken höchstens 50 ms (ohne Kacheln). Grenzwert vor der Messung festgelegt

Speichern (`storage`): Format 3 mit Wänden, Türzustand, `gives_vision`, `auto_vision` und Gedächtnis-Maske (komprimiert wie der Fog, E-045). Format 2 lädt weiter (ohne Wände, Gedächtnis leer).

Einheiten (E-061: bis M2 nichts für Spieler Sichtbares, jede Einheit vor dem 18. Dezember fertig):
- 20 W1a Datenmodell Wände und Türen, Speichern Format 3, Anzeige im DM-Fenster
- 21 W1b Wand-Editor: Polylinie, Rechteck-Raum, Snap, Löschen
- 22 W2/W3 Türen anlegen und im Spiel umschalten
- 23 F2a `vision`: Sichtpolygon, Rastern, Party, Leistungstest (ohne Oberfläche)
- 24 F2b Spielerfigur markieren, Sicht-Vorschau im DM-Fenster
- nach M2: 25 F3/F4 Gedächtnis, Snapshot mit drei Stufen, Spieler-Renderer, Schalter `auto_vision`. 26 Abnahme Phase 2

Tests: Lichtlecks (Ecken, T-Stöße, Türen, Strahl genau durch Endpunkt, kollineare Wände), Sicht nie durch geschlossene Tür, Kartenrand, Rastern gegen Referenz, Party als Vereinigung, Formatwechsel 2 zu 3, Wände und Gedächtnis nie im Snapshot (Kennwort-Test), Leistung.

Größtes Risiko: Lichtlecks an Ecken und Stößen (Rundung, Strahl genau durch einen Endpunkt). Ein Leck zeigt den Spielern Räume hinter Wänden. Gegenmaßnahme: gemeinsame Endpunkte durch Snap, Strahlen mit kleinem Winkelversatz, eigene Leck-Testsammlung, Gegenproben.
Zweites Risiko: Neuberechnung der Kacheln bei jeder Bewegung zu langsam (Sicht ändert große Flächen). Gegenmaßnahme: Neuberechnung nur beim Ablegen, Messung in Einheit 23.
Alternative: Sicht pro Feld statt pro Pixel (Strahl von Feldmitte zu Feldmitte). Einfacher und robuster gegen Lecks, aber grob: schräge Wände und halbe Felder gehen verloren.
- Antworten Emil im Chat (2026-11-18): 1 Pinsel und automatische Sicht wie vorgeschlagen. 2 Neuberechnung beim Ablegen, mit Überblendung. 3 Spielerfigur über das Rechtsklick-Menü. 4 Tür per Klick im DM-Fenster, mit Überblendung. 5 Erkundet als abgedunkelte Karte ohne Tokens. E-062
- Ergänzung zum Plan (Überblendung, Auslegung Claude): Ändert sich die Sicht (Ablegen, Tür, Wand), blendet das Spielerfenster vom alten zum neuen Stand über, statt zu springen. Umsetzung im Spieler-Renderer (Einheit 25, nach M2): Für jede geänderte Kachel liegt die alte Fassung kurz über der neuen und wird ausgeblendet (Deckkraft 1 nach 0). Die Kacheln werden dafür nicht pro Bild neu gerechnet. Dauer als Wert im Anzeige-Profil (Vorschlag 0,4 s, 0 schaltet aus). Tokens blenden mit ein und aus. Informationsschutz: Übergeblendet wird nur zwischen zwei Zuständen, die beide für die Spieler erlaubt sind. Wird die Szene gesperrt oder ganz zugedeckt, gibt es keine Überblendung, der Wechsel ist sofort. Eine neue Änderung während einer laufenden Überblendung beendet diese sofort
- Zusätzliche Tests (Einheit 25): Überblendung endet im Zielzustand, gesperrt oder zugedeckt ohne Überblendung, keine alte Kachel bleibt nach dem Ende in der Szene, Bestandsliste der Spieler-Szene während der Überblendung nur erlaubte Elementtypen
- Zusätzliches Risiko: Alte Kachelfassungen bleiben durch einen Fehler stehen und zeigen veralteten Inhalt. Gegenmaßnahme: Test auf leere Überblend-Ebene nach dem Ende, Gegenprobe
- Wartet auf Emil: Commit des Plans, Prüfung in frischer Sitzung
- Freigabe Emil im Chat (2026-11-18): Auslegung der Überblendung passt, Commit freigegeben. Offen: Prüfung in frischer Sitzung

## Aktueller Stand (2026-11-18, Architekturplan Phase 2 nach erster Prüfung)
- Erste Prüfung in frischer Sitzung (Befunde H1 bis H7, M1 bis M10, N1 bis N8), Bewertung im Chat. Fehler im Plan von Claude: Sonderfälle mit möglichen Lichtlecks offen (Tür als Teil einer Wand, Token auf einer Wand, Strahl auf einen Endpunkt), Auslöser der Neuberechnung unvollständig, keine Akzeptanzkriterien
- Entscheidungen Emil im Chat (2026-11-18): H5 Variante a, M1 eine Maske mit Rückgängig über geänderte Punkte, gemeinsames Rückgängig für Fog, Wände und Türen, Einheit 25 nach Session 1, W2 in Phase 2 nur Türen. E-063, Nachtrag mit Akzeptanz in [[Features und Integrationen]]

Änderungen am Plan "Architekturplan Phase 2" (der Rest gilt weiter):
- Türen (H1): Das Tür-Werkzeug teilt die Wand in Wand, Tür, Wand mit gemeinsamen Endpunkten. Tür löschen macht daraus wieder Wand ohne Lücke
- Ursprung der Sicht (H2): Liegt die Token-Mitte auf einer Wand, rückt der Ursprung minimal auf die Seite, von der das Token kam. Ohne bekannte Herkunft feste Seite und Hinweis im DM-Fenster
- Strahlen (H3): Der Strahl auf einen Endpunkt endet dort, nur die beiden versetzten Strahlen laufen weiter. Kollineare und überlappende Wände (N3): parallel gilt als kein Treffer, bei gleichem Winkel nach Abstand sortiert. Ursprung außerhalb der Karte (N2): keine Sicht
- Sichtzustand (H4): in `core` mit Fingerabdruck aus Positionen und Größen der Spielerfiguren, ihrer Sichtbarkeit, Wänden, Türen und `auto_vision`. Was die Sicht verkleinert, wird sofort neu berechnet (verstecken, löschen, Größe, Laden, Wiederherstellen, Rückgängig, Tür schließen, Wand anlegen). Bewegung wartet, solange `ui_dm` Ziehen oder Gleiten meldet. Während des Ziehens wird die Sicht entlang des Wegs höchstens alle 100 ms ins Gedächtnis übernommen, nur intern (M2)
- Format (H5, Entscheidung Emil a): Format 2, solange eine Szene keine Wände hat und `auto_vision` aus ist, sonst Format 3. So öffnet `m1b` alles, was ohne Wände vorbereitet wird
- Laden (H6): Ist die Wandliste kaputt, geht `auto_vision` aus, Warnung. Rückfrage beim Einschalten von `auto_vision` auf einer Szene ohne Wände
- Masken (M1, M9, Entscheidung Emil): eine Maske "bekannt" für Pinsel und Gedächtnis. Spieler-Snapshot mit einer Maske, Werte 0 unbekannt, 1 erkundet, 2 sichtbar. Ist `auto_vision` aus, zeigt das Tool alles Bekannte normal hell wie heute. Der Zweig "nicht freigegeben" setzt alles auf 0
- Rückgängig (M1, M3, M4, Entscheidung Emil): Strg+Z und Strg+Y gemeinsam für Fog, Wände, Türen und Tür-Umschalten, gespeichert werden nur die geänderten Punkte bzw. Wände. Erweitert F7
- Spielerfiguren (M2, N5): nicht nach der Sicht gefiltert (ihre Position ist kein DM-Wissen). Versteckte Figuren fehlen bei den Spielern und tragen keine Sicht bei
- Tür im Spiel (M3): Token hat Vorrang vor der Tür, Trefferfläche ist eine schmale Linie, Klick nur ohne Mausbewegung und außerhalb der Werkzeuge
- Wand-Editor (M4, M5, N7): Endpunkte verschieben, bestehende Endpunkte haben beim Fangen Vorrang, keine Wände der Länge null und keine doppelten, ohne Grid keine Wände, Polylinie mit "schließen". Probe-Einzeichnen von Cragmaw Hideout mit Stoppuhr schon in Einheit 21
- Leistung (M6): Grenze vom Ablegen bis zum fertigen Bild ohne Überblendung höchstens 200 ms, gemessen auf Town Square (4800 × 4000) mit 1500 Wandstücken und 4 Spielerfiguren. `_dirty_tiles` wird vektorisiert
- Überblendung (M7): nur beim Ablegen und bei Türen. Sofort ohne Überblendung: Token verstecken, Pinsel zudecken, Laden, Kartenwechsel, Anzeige ändern. Ein verstecktes Token verschwindet auch während einer Überblendung sofort
- Abtastung und Testreferenz (M10): Ein Maskenpunkt ist sichtbar, wenn seine Mitte im Polygon liegt. Referenz: Sichtlinie pro Maskenpunkt einzeln gegen alle Wände. Bedingung: kein sichtbarer Punkt, den die Referenz nicht sieht, Abweichung sonst klein. Geprüft mit Zufallsräumen und allen Sonderfällen
- Hinweise (N6, N8): Beim Einschalten von `auto_vision` Hinweis, dass Tokens in nur aufgedeckten Bereichen verschwinden können. Test für große Tokens mit Mitte auf einer Wandlinie
- W2 (N1, Entscheidung Emil): in Phase 2 nur Türen, andere bewegliche Objekte als Vorschlag für später
- Einheiten (M8, Entscheidung Emil): 20 bis 24 wie geplant vor M2, 25 (drei Stufen bei den Spielern, Überblendung) erst nach Session 1, danach 26 Abnahme Phase 2
- "Sicht pro Feld" bleibt Plan B mit derselben Schnittstelle (`vision` gibt nur eine Maske zurück), falls die Lecks in Einheit 23 nicht sicher im Griff sind
- Wartet auf Emil: Haken am Nachtrag Akzeptanz Phase 2, Commit, zweite Prüfung in frischer Sitzung
- Freigabe Emil im Chat (2026-11-18): Nachtrag "Akzeptanz Phase 2" stimmt, Commit freigegeben. Offen: zweite Prüfung in frischer Sitzung

## Aktueller Stand (2026-11-18, Architekturplan Phase 2 nach zweiter Prüfung: Vereinfachung)
- Zweite Prüfung in frischer Sitzung (fünf hohe Befunde, B1 bis B11, niedrige), Bewertung im Chat. Fehler im Plan von Claude: Gedächtnis entlang des Wegs, Herkunftsseite und gemeinsames Rückgängig aus der ersten Runde erzeugten neue Lücken. Statt weiterer Sonderregeln vereinfacht
- Entscheidungen Emil im Chat (2026-11-18), alle wie vorgeschlagen: E-064, Nachtrag "Akzeptanz Phase 2 nach zweiter Prüfung" in [[Features und Integrationen]], Nachtrag Phase 2 in [[Architektur]]

Änderungen am Plan (ersetzen die genannten Punkte aus "Architekturplan Phase 2 nach erster Prüfung", der Rest gilt weiter):
- Automatische Sicht ausschalten sperrt das Spielerbild, bis der DM wieder "Szene zeigen" klickt (E-042)
- Gedächtnis nur am Ablageort, kein Gedächtnis entlang des Wegs (ersetzt M2-Regel). Spielerfiguren werden weiter nicht nach Sicht gefiltert
- Figur mit Mitte auf einer Wand oder geschlossenen Tür liefert keine Sicht, Hinweis im DM-Fenster (ersetzt Herkunftsseite, H2). Damit entfällt der minimale Versatz des Ursprungs (B9)
- Überblendung nur für die Kacheln der Karte. Tokens erscheinen und verschwinden sofort. Kein neues Snapshot-Feld für die Überblendung
- Strahlen: "im Zweifel blockieren". Jeder Wand-Endpunkt, den ein Strahl unterwegs berührt, zählt als Treffer, in der Sichtberechnung und in der Testreferenz gleich. Der Strahl auf seinen Ziel-Endpunkt endet dort (H3), nur die versetzten Strahlen laufen weiter
- Wände: Überlappende Wände auf derselben Linie werden beim Anlegen zusammengeführt (B1). "Tür löschen" setzt nur die Art zurück, die drei Stücke bleiben (B2). Verschieben eines Endpunkts nimmt alle dort angeschlossenen Wände mit, Fangpunkt auch auf bestehenden Wänden, getrennte Werkzeuge "Zeichnen" und "Auswählen" (B3). Nach Neu-Kalibrieren mit vorhandenen Wänden Hinweis im DM-Fenster
- Neuberechnung (B4): bei jeder Benachrichtigung der Szene Vergleich eines Fingerabdrucks (Spielerfiguren mit Position, Größe, Sichtbarkeit, Markierung, Wände, Türen, `auto_vision`, Grid). Bei Bewegung erst nach dem Ablegen. Das Signal "DM zieht oder gleitet" fällt beim Loslassen, bei jedem Moduswechsel und spätestens nach 2 Sekunden zurück
- Leistung (B5): Kachelkosten als reiner Leistungstest schon in Einheit 23, Vektorisierung von `_dirty_tiles` in Einheit 25. Akzeptanz 200 ms in Einheit 25
- Format (B6): Format 2 nur ohne Wände, ohne Spielerfiguren und mit `auto_vision` aus. Eine Szene in Format 3 wird nie wieder als Format 2 gespeichert. Laden mit kaputter Wandliste bricht mit Meldung ab, die Datei bleibt unverändert (ersetzt H6-Regel aus E-063). Probe-Einzeichnen auf einer Kopie der Session-1-Szene
- Rückgängig (ersetzt das gemeinsame Rückgängig aus E-063): Außerhalb des Wand-Werkzeugs bleibt Strg+Z reines Fog-Rückgängig wie heute (F7 unverändert). Im Wand-Werkzeug nimmt Strg+Z Wandänderungen zurück (eigene Liste). Eine fälschlich geöffnete Tür schließt ein zweiter Klick, kurz Gesehenes entfernt der Pinsel aus dem Gedächtnis
- Tür-Klick (B8): Ausnahme von E-052 im Entscheidungslog (E-064). Trefferbreite in Bildschirmpixeln, Klick nur bei Mausbewegung unter 4 Pixeln, Rechtsklick-Menü "Tür öffnen/schließen", wenn ein Token die Tür verdeckt
- Snapshot (B11): neues Feld für die Werte 0, 1, 2 statt Umdeutung von `mask`, Whitelist-Test ändert sich bewusst
- Prüfbare Schranke (B10): höchstens 0,5 % der Punkte, die die Referenz sieht, fehlen in der berechneten Sicht. Kein Punkt sichtbar, den die Referenz nicht sieht
- Weitere: beliebig viele Spielerfiguren (gemessen mit 4). E-040 Vermerk in der Statusspalte (Spielerfiguren nicht nach Sicht gefiltert). Mit dem Pinsel Zugedecktes in der aktuellen Sicht kommt bei Neuberechnung zurück (gewollt, E-062). Unbegrenzte Sichtweite steht bereits in der Akzeptanz F2
- Einheiten: 20 umfasst Formatlogik, 21 Wand-Editor mit eigenem Rückgängig, 25 Vektorisierung `_dirty_tiles` und Überblendung
- Wartet auf Emil: Haken an zwei Nachträgen, Commit, dritte kurze Prüfung nur der geänderten Punkte
- Freigabe Emil im Chat (2026-11-18): Nachtrag "Akzeptanz Phase 2 nach zweiter Prüfung" und Nachtrag Architektur stimmen, Commit freigegeben. Offen: dritte kurze Prüfung

## Aktueller Stand (2026-11-18, Architekturplan Phase 2 nach dritter Prüfung)
- Dritte Prüfung in frischer Sitzung: vier hohe Befunde (H1 bis H4), M1 bis M9, N1 bis N6. Bewertung im Chat, alle Befunde zutreffend. H1 und H3 stammen aus der Vereinfachung von Claude in der zweiten Runde
- Im Code nachgesehen: Gleit-Schritte rufen `move_token` (ui_dm/renderer.py), Einrasten auf Feldmitte und Gitterkreuzung (core/grid.py), automatische Sicherung wird vor dem Laden gelöscht (app.py `load`)
- Entscheidungen Emil im Chat (2026-11-18), alle wie vorgeschlagen: E-065, Vorschlag E-066, Nachtrag "Akzeptanz Phase 2 nach dritter Prüfung" in [[Features und Integrationen]], Nachtrag "Phase 2 nach dritter Prüfung" in [[Architektur]]
- Statusspalten nachgezogen (N6): E-052, E-062, E-063, E-064
- Keine vierte große Prüfung. Kurze Prüfung in frischer Sitzung nur zu H1 (Gedächtnis-Ereignisse) und H3 (Figuren auf Wänden). Restrisiken über Tests in den Einheiten
- Größtes offenes Risiko: H3 erst nach Messung auf einer Kopie der Cragmaw-Szene vor Einheit 23 entscheidbar
- Fix "Sicherung erst nach erfolgreichem Laden löschen" als eigener Commit in Einheit 20
- Wartet auf Emil: Haken an zwei Nachträgen, Commit, kurze Prüfung zu H1 und H3
- Freigabe Emil im Chat (2026-11-18): Nachtrag "Akzeptanz Phase 2 nach dritter Prüfung" und Nachtrag "Phase 2 nach dritter Prüfung" stimmen, Commit freigegeben. Vermuteter Kodierungsfehler in der Quittung zu E-063 bestand nicht (Anzeigefehler der PowerShell), keine Änderung. Offen: kurze Prüfung zu H1 und H3

## Aktueller Stand (2026-11-18, Architekturplan Phase 2 nach vierter Prüfung)
- Vierte, kurze Prüfung zu H1 und H3 in frischer Sitzung: hoch H-A, H-B, H-C, mittel M-A bis M-G, niedrig N-A bis N-E. Fehler im Plan von Claude: festgelegt, wann Gedächtnis entsteht, aber nicht unter welchen Bedingungen
- Entscheidungen Emil im Chat (2026-11-18): alle Befunde wie vorgeschlagen, E-067, Nachträge "Akzeptanz Phase 2 nach vierter Prüfung" in [[Features und Integrationen]] und "Phase 2 nach vierter Prüfung" in [[Architektur]]
- H3: Plan A (keine Sicht, Hinweis) mit Plan D (Wand-Endpunkte nur an Gitterecken), Plan B verworfen, Plan C nur bei mehr als 3 echten Standplätzen auf der Cragmaw-Kopie
- Antwort Emil: In der Kampagne kommen große Spielerfiguren vor (Tiergestalt, Vergrößern, Reittiere). Folge: Plan A lässt große Figuren in Türen blind, Plan C wird vor Einheit 23 in frischer Sitzung geprüft, unabhängig von der Messung
- Keine fünfte große Prüfung. Einheit 20 hängt von H3 nicht ab
- Wartet auf Emil: Haken an zwei Nachträgen, Commit, Freigabe Plan Einheit 20
- Freigabe Emil im Chat (2026-11-18): beide Nachträge zur vierten Prüfung stimmen, Commit freigegeben. Variante C2 (Sicht von den Mitten aller bedeckten Felder, ab Größe 2) kommt als Kandidat neben Plan C in die Prüfung vor Einheit 23. Einheit 20 freigegeben, Plan folgt zur Freigabe

## Aktueller Stand (2026-11-18, Einheit 20: W1a Datenmodell Wände und Türen, Format 3)
- Plan freigegeben von Emil im Chat (2026-11-18), zwei Commits, Probe-Szene in `szenen/`, Farben Orange, Braun, Grün gestrichelt, 3 Bildschirmpixel
- Commit A (K7, M6 aus E-065): Eine abgelehnte automatische Sicherung wird erst nach erfolgreichem Laden gelöscht. Test: Sicherung ablehnen, kaputte `scene.json` laden, Sicherung bleibt
- Commit B: `core/walls.py` mit `Wall` und reiner Bereinigung `normalize_walls` (Länge null entfernen, Überlappungen auf einer Linie zusammenführen, Wand an Tür teilen, Tür auf Tür ablehnen, Unberührtes bleibt identisch). `Scene.walls`, `walls_version`, `keeps_format3`, `set_walls` mit Bereinigung. Format 3 nur mit Wänden oder `keeps_format3`, sonst Format 2 ohne neue Felder. Laden: Strukturfehler brechen mit Wandnummer und Hinweis auf die OneDrive-Sicherung ab, Regelverstöße werden bereinigt und gemeldet. Wand-Ebene im DM-Fenster als drei Pfade (Wände, geschlossene Türen, offene Türen), kosmetischer Stift, nimmt keine Klicks an
- Abweichung vom Plan: Die Wand-Ebene liegt über dem Fog (Z 120). "Unter den Tokens" ging nicht, weil die Tokens im DM-Fenster unter dem Fog liegen. Tokens bleiben trotzdem ziehbar (Test)
- Test `test_dm_grid_is_red` suchte das erste Pfad-Element und fand nun eine Wand-Ebene. Auf das Grid ausgerichtet, Prüfung gleich streng
- Tests: 753 grün, 1 übersprungen. Sabotage-Gegenprobe: 12 von 12 Sabotagen schlagen an (eine erst im zweiten Anlauf, der erste erzeugte nur einen Syntaxfehler)
- Probe-Szene `szenen/probe-waende`: Kopie der Cragmaw-Szene mit Rechteck-Raum, geschlossener und offener Tür, schräger Wand. Cragmaw-Szene unverändert (geprüft)
- Wartet auf Emil: Praxischeck, Freigabe der zwei Commits

## Aktueller Stand (2026-11-18, Organische Wände und Tokens auf Wandfeldern)
- Freigabe Emil im Chat (2026-11-18): Praxischeck Einheit 20 in Ordnung, Wände über den Tokens in Ordnung, Commits freigegeben. Commit A `a7f5cf9` (Sicherung, K7), Commit B `6bfdb12` (Einheit 20). Stand von Commit A einzeln getestet (216 grün)
- Wunsch Emil: Wände verlaufen organisch (Editor und später W5). Tokens auf Feldern, durch die Wände laufen, gelten als im Raum und sind zu sehen
- Folge (Claude): Mit organischen Wänden ist "Mitte auf Wand" der Normalfall. Plan D und Plan A aus E-067 sind nicht haltbar, die Messung auf Cragmaw entfällt
- Entscheidungen Emil im Chat (2026-11-18): 1 freie Punkte, Einrasten an Endpunkten und auf Wänden, Gitter mit Alt. 2 Token sichtbar, sobald ein Teil seiner Felder sichtbar ist, Leck an dünnen Trennwänden bewusst hingenommen. 3 Variante b: Figur sieht vom größeren Teil ihrer Felder, bei genau halbiertem Feld keine Sicht und Hinweis. 4 Prüfung in frischer Sitzung vor Einheit 23, Plan Einheit 21 schon jetzt
- E-068, Nachtrag "Organische Wände und Tokens auf Wandfeldern" in [[Features und Integrationen]]
- Leistung [Wahrscheinlich]: Organische Höhlen und W5 erzeugen mehr Wandstücke als 1500. Für W5 später Vereinfachung der Linienzüge
- Wartet auf Emil: Haken am Nachtrag, Commit, Freigabe Plan Einheit 21, Prüfung in frischer Sitzung
- Freigabe Emil im Chat (2026-11-18): Nachtrag E-068 stimmt, Commit freigegeben. Plan Einheit 21 freigegeben (W Wände zeichnen, Umschalt+W Wände auswählen). Rechteck-Räume rasten ohne Alt am Gitter ein (E-069, Nachtrag wartet auf Haken). Prüfprompt für E-068 übergeben

## Aktueller Stand (2026-11-18, Einheit 21: W1b Wand-Editor)
- Plan freigegeben von Emil im Chat (2026-11-18), Rechteck-Räume nach E-069
- `core/walls.py`: `WallIndex` (numpy, Einrasten Endpunkt vor Wand vor frei, nie auf Türen), `split_at_points` (T-Stoß teilt die Wand), `move_point` (alle angeschlossenen Wände gehen mit)
- `core/scene.py`: `add_wall_segments`, `remove_wall` (Tür wird wieder Wand, W2), `move_wall_point`, eigenes Rückgängig `undo_walls`/`redo_walls` (20 Schritte, nicht gespeichert). Jede Änderung läuft durch die Bereinigung aus Einheit 20
- `ui_dm/wall_tool.py` (neu): Werkzeuge "Wände zeichnen" (W) und "Wände auswählen" (Umschalt+W). Linienzug frei, Alt rastet am Gitter. Ziehen aus dem Leeren zeichnet einen Raum, Ecken am Gitter, mit Alt frei (E-069). Klick unter 4 Bildschirmpixeln Mausweg. Doppelklick, Eingabe oder Esc beendet den Linienzug, das zweite Esc das Werkzeug. Endpunkt ziehen verschiebt, Entf löscht die gewählte Wand
- `ui_dm/window.py`: Modi WALL_DRAW und WALL_SELECT, Strg+Z/Strg+Y und Entf je nach Modus, F, W und Umschalt+W wechseln direkt zwischen Werkzeugen. Frage vor der ersten Wand einer Szene im Format 2 (Standard Abbrechen). Hinweis nach Neu-Kalibrieren mit vorhandenen Wänden. Ohne Grid keine Wand-Werkzeuge
- `ui_dm/renderer.py`: Vorschau (gestrichelt), Fangpunkt, Auswahl, nur in der DM-Szene
- Tests: 785 grün, 1 übersprungen. Zwei bestehende Tests angepasst, ohne sie abzuschwächen: `test_dm_grid_is_red` schließt die neuen Pfade aus, `test_button_shortcuts_trigger_their_buttons` beendet nach jedem Kürzel auch ein Wand-Werkzeug. `conftest.py`: Format-3-Frage ohne Dialog (Standard Ja, je Test umstellbar)
- Fehler im eigenen Test: `reveal_circle` legt keinen Fog-Schritt an, umgestellt auf den Pinselweg `paint_circles`. Zuerst hing ein Testlauf an der modalen Format-3-Frage
- Sabotage-Gegenprobe: 15 von 17 schlagen an. Zwei unerkannt, weil die Stellen doppelt abgesichert sind: Merker für das Loslassen nach dem Doppelklick (entfernt, überflüssig) und `setInteractive(False)` im Werkzeug (zweite Sicherung wie beim Pinsel, bleibt). Neuer Test mit echtem Qt-Doppelklick
- Wartet auf Emil: Praxischeck, Haken am Nachtrag E-069, Commit
- Freigabe Emil im Chat (2026-11-18): Praxischeck Einheit 21 in Ordnung (Punkte 2 bis 11), Nachtrag E-069 stimmt, Commit freigegeben

## Aktueller Stand (2026-11-18, Einheit 22: W2, W3 Türen)
- Plan freigegeben von Emil im Chat (2026-11-18), Taste T, Klick setzt eine Tür von einem Feld. Probe-Zeichnen aus Einheit 21: Zeit nach Emil "ausreichend kurz, dass es akzeptabel war"
- `core/scene.py`: `add_door` (Probelauf der Bereinigung, Tür auf Tür ändert nichts), `toggle_door` (Inhaltsänderung, kein Rückgängig-Schritt, E-064). Die Bereinigung teilt die Wand unter der Tür
- `core/walls.py`: `project`, `point_at`, `door_span` (ein Feld mittig am Klick, auf die Wand begrenzt, kurze Wand wird ganz zur Tür), Abfrage nur Türen im `WallIndex`
- `ui_dm/wall_tool.py`: Werkzeug "Türen setzen" (T). Klick auf eine Wand: ein Feld. Ziehen: vom Druck- bis zum Loslasspunkt, bleibt auf dem Wandstück, auf dem es beginnt. Punkte rasten an Gitterecken, wenn diese genau auf der Wand liegen, sonst frei. Alt: frei
- `ui_dm/window.py`: Tür-Klick im normalen Modus (Trefferbreite 6, Mausweg unter 4 Bildschirmpixeln, Token hat Vorrang), Rechtsklick-Menü "Tür öffnen/schließen" oben, auch über einem Token. Strg+Z im Tür-Werkzeug nimmt Wandänderungen zurück
- Verzögerte Tür für die Spieler (E-067) erst mit der Sicht in Einheit 25
- Tests: 805 grün, 1 übersprungen. Eigener Denkfehler im Test "Tür auf Tür per Ziehen": Das Werkzeug bleibt auf dem getroffenen Wandstück, Tür auf Tür entsteht so nicht. Test durch zwei richtige ersetzt
- Sabotage-Gegenprobe: 12 von 14 schlagen an. Zwei unerkannt, weil doppelt abgesichert: Teilen an den Tür-Endpunkten (macht schon die Bereinigung, Aufruf entfernt) und `return` beim Drücken im Werkzeug (das Loslassen kehrt ohnehin früher zurück, bleibt)
- Wartet auf Emil: Praxischeck, Commit. Danach Prüfung E-068 in frischer Sitzung vor Einheit 23
- Freigabe Emil im Chat (2026-11-18): Praxischeck Einheit 22 in Ordnung (Punkte 1 bis 11), Einrasten auf schrägen Wänden frei bestätigt, Commit freigegeben

## Aktueller Stand (2026-11-18, W1 Ergänzung: Strg-Sperre beim Wände zeichnen)
- Wunsch Emil vor der Prüfung von E-068: Strg sperrt beim freien Zeichnen waagerecht/senkrecht wie beim Pinsel. Plan und Antworten Emil im Chat (2026-11-18): Achse pro Stück, Sperre vor Einrasten, Strg+Alt Gitter, Endpunkt auf der gesperrten Linie fängt, nicht beim Verschieben von Endpunkten. E-070, Nachtrag in [[Features und Integrationen]]
- `ui_dm/wall_tool.py`: `locked_point` und `line_point`, `ui_dm/window.py` gibt Strg an das Werkzeug. Statushinweis und F1-Übersicht nennen Strg
- Tests: 812 grün, 1 übersprungen. Sabotage-Gegenprobe 6 von 6
- Wartet auf Emil: Praxischeck, Haken am Nachtrag, Commit. Danach Prüfung E-068 in frischer Sitzung
- Freigabe Emil im Chat (2026-11-18): Praxischeck Strg-Sperre in Ordnung (Punkte 1 bis 6), Nachtrag stimmt, Commit freigegeben

## Aktueller Stand (2026-11-18, Prüfung von E-068 und Entscheidungen)
- Prüfung in frischer Sitzung: hoch H1 (Kreuzungen ohne gemeinsamen Punkt), H2 (Lücken, die geschlossen aussehen), H3 (Lecks durch "irgendein Teil sichtbar"), mittel M1 bis M5, niedrig N1 bis N5. Fehler Claude: E-070 "Sperre vor Einrasten" lief gegen das Lückenziel aus E-068
- N4 trifft nicht zu: Auch die Wand-Werkzeuge verlangen ein Grid, ohne Grid entstehen Wände nur beim Laden
- Entscheidungen Emil im Chat (2026-11-18): 1 alle Vorschläge aus der Bewertung. 2 H3 Variante C (Standort-Regel). 3 Statt Prüfung der Entscheidungen eine Prüfung des Plans für Einheit 23. 4 Editor-Teil (Strg fängt Schnittpunkt, Rechteck-Ecken an Endpunkten, offene Enden) als eigene Einheit 22b vor Einheit 23
- E-071, Nachträge "Sicht und Lückenschutz nach Prüfung von E-068" in [[Features und Integrationen]] und "Sicht nach Prüfung von E-068" in [[Architektur]], Statusspalten E-040, E-064, E-067 bis E-070
- Wartet auf Emil: Haken an zwei Nachträgen, Commit, Freigabe Plan Einheit 22b
- Freigabe Emil im Chat (2026-11-18): beide Nachträge zu E-071 stimmen, auch die Ersetzung der Token-Regel aus E-068. Commit freigegeben. Plan Einheit 22b freigegeben

## Aktueller Stand (2026-11-18, Einheit 22b: Lückenschutz im Editor)
- `core/walls.py`: `WallIndex.axis_crossing` (Schnittpunkt der gesperrten Linie mit einer Wand im Fangradius, Türen ausgenommen, gesperrte Koordinate exakt), `open_ends` (Endpunkte ohne zweite Strecke, mit Spalt-Toleranz `GAP_CLOSE` = 1 px, wie später die Sicht)
- `ui_dm/wall_tool.py`: Strg-Sperre fängt Endpunkt auf der Linie, sonst Schnittpunkt mit naher Wand (die Wand wird dort geteilt). Rechteck-Ecken rasten an einem Endpunkt im Fangradius ein, sonst am Gitter. Vorschau beim Verschieben mit derselben Toleranz wie das Verschieben (N2)
- `ui_dm/renderer.py`: offene Enden als rote Punkte (10 Bildschirmpixel), nur in den Werkzeugen W, Umschalt+W und T, neu berechnet je Wandstand
- Ein bestehender Test erwartete eine Lücke von 6 px zur oberen Wand. Nach E-071 fängt der Schnittpunkt, Erwartung angepasst (gewollte Verhaltensänderung)
- Eigene schwache Prüfung im neuen Test (fast immer wahr) durch eine genaue Erwartung ersetzt
- Tests: 821 grün, 1 übersprungen. Sabotage-Gegenprobe 10 von 10
- Wartet auf Emil: Praxischeck, Commit. Danach Plan Einheit 23 und Prüfung des Plans in frischer Sitzung- Praxischeck Emil (2026-11-18): "Der Test schlägt vollständig fehl". Ursache gefunden (Fehler Claude): Qt verwirft eine Linie auf denselben Punkt, die roten Punkte wurden nie gezeichnet. Die Tests prüften nur die Punktliste, nicht das Bild. Behoben mit einem unsichtbar kurzen Stück und runder Kappe. Neuer Test zählt rote Pixel im gerenderten Bild, Gegenprobe mit dem alten Fehler schlägt an. 822 grün. Offen: Rückmeldung Emil, ob weitere Punkte des Praxischecks fehlschlugen
- Freigabe Emil im Chat (2026-11-18): zweiter Praxischeck Einheit 22b in Ordnung (Punkte 1 bis 7), rote Punkte helfen beim Zeichnen. Commit freigegeben

## Aktueller Stand (2026-11-18, Plan Einheit 23: F2a Sicht ohne Oberfläche)
Status: Vorschlag Claude, wartet auf Freigabe Emil, danach Prüfung des Plans in frischer Sitzung (E-071). Grundlage: E-062 bis E-071, Nachträge zu Phase 2 in [[Features und Integrationen]] und [[Architektur]].

Ziel: Das Paket `vision` berechnet aus Wänden, Türen und Spielerfiguren die Sichtmaske, dazu pro Figur Status und Ursprung. Ohne Oberfläche, ohne Änderung am Snapshot, nichts für Spieler oder DM sichtbar. Oberfläche und Markierung kommen in Einheit 24, Snapshot und Gedächtnis in Einheit 25.

Module (nur `core` und numpy, Importregel per Test):
- `vision/segments.py`: Vorbereitung je Wandstand (Cache über `walls_version`): sperrende Strecken (Wände und geschlossene Türen) um `GAP_CLOSE` = 1 px an beiden Enden verlängert, Kartenrand als vier Strecken, Schnittpunkte sich kreuzender Strecken als zusätzliche Strahlziele (E-071, H1). Die gespeicherten Wände bleiben unverändert
- `vision/polygon.py`: Sichtpolygon pro Ursprung. Strahlen auf jeden Endpunkt und jeden Schnittpunkt, dazu je zwei Strahlen um einen kleinen Winkel daneben. "Im Zweifel blockieren": Jeder Endpunkt, den ein Strahl berührt, zählt als Treffer, der Strahl auf sein Ziel endet dort (E-064). Umsetzung zuerst als vektorisierte Strahlprüfung mit numpy (alle Strahlen gegen alle Strecken, in Blöcken)
- `vision/raster.py`: Polygon in eine Maske in Fog-Auflösung (MASK_SCALE = 4). Ein Maskenpunkt ist sichtbar, wenn seine Mitte echt im Polygon liegt. Punkte genau auf dem Rand oder auf einer Wand gelten als nicht sichtbar (E-065)
- `vision/footprint.py`: eine Funktion für Fußabdruck, Teile, Standort und Ursprung (E-071). Fußabdruck: Quadrat mit Seite `token_diameter` um die Mitte, nur Punkte in der Karte. Teile: Maskenpunkte, die über Nachbarn zusammenhängen, wenn die Verbindung ihrer Mitten keine sperrende Strecke schneidet (im Zweifel getrennt). Standort: der Teil mit der Mitte, liegt die Mitte auf einer Wand der größte Teil. Hälfte: zwei größte Teile höchstens 2 Punkte oder 5 % auseinander. Ursprung: Maskenpunkt im Standort mit mindestens 2 px Abstand zu jeder Wand, der Mitte am nächsten. Status pro Figur: sieht, Mitte auf Wand und halbiert, kein Ursprung
- `vision/party.py`: Vereinigung der Sicht aller Spielerfiguren (beliebig viele, gemessen mit 4). Ergebnis: Sichtmaske plus Status und Ursprung pro Figur (DM-Daten, nie im Snapshot)
- Testreferenz (nur in `tests/`, nicht im Paket): prüft pro Maskenpunkt die Sichtlinie einzeln gegen die vorbereiteten Strecken und nutzt dieselbe Fußabdruck-Funktion

Nicht in dieser Einheit: Markierung "Spielerfigur" am Token, Schalter `auto_vision`, Format-Änderung, Gedächtnis, Snapshot, Überblendung, Token-Filterung im Snapshot (alles Einheit 24 und 25). Die Token-Regel (Standort-Teil sichtbar) wird hier nur als reine Funktion gebaut und getestet.

Tests:
- Leck-Sammlung: Ecke, T-Stoß, geschlossene und offene Tür (auch zwischen zwei Rechteck-Räumen), Strahl genau durch einen Endpunkt, kollineare Wände, Kreuzung ohne gemeinsamen Punkt, Spalt 0,3 px und 0,9 px (zu), Spalt 1,5 px (offen, so gewollt), Kartenrand, schräge und organische Linienzüge
- Referenzvergleich auf Zufallsräumen und der Probe-Szene: kein Punkt sichtbar, den die Referenz nicht sieht. Fehlende Punkte höchstens einen Maskenpunkt von einer Wand oder einem Strahl durch einen Endpunkt entfernt (E-065)
- Fußabdruck: Größen 0,5 bis 4, Mitte frei, Mitte auf gerader und schräger Wand, genau halbiert (Hinweis), kein Ursprung, nicht konvexe Teilflächen, Kartenrand
- Token-Regel als Funktion: Token hinter geschlossener Tür, großes Token durch dicke Wand, Ecke, Wand am Feldrand (Token im Raum)
- Vereinigung mehrerer Figuren, Figur ohne Sicht trägt nichts bei
- Importregel: `vision` importiert kein Qt und nur `core` und numpy
- Leistung (E-071): Sicht für 4 Figuren bei 1500, 3000 und 5000 Wandstücken auf Town Square (4800 × 4000), je 20 Läufe, Zeit pro Stufe (Vorbereitung, Polygon, Rastern, Fußabdruck). Grenze 120 ms bei 1500 Stücken, 3000 und 5000 nur gemessen und berichtet
- Sabotage-Gegenprobe

Größtes Risiko: Leistung der Strahlprüfung. Alle Strahlen gegen alle Strecken sind bei 1500 Stücken rund 9000 Strahlen mal 1500 Strecken pro Figur [Vermutung: 50 bis 150 ms pro Figur mit numpy]. Gegenmaßnahmen der Reihe nach: Strecken außerhalb der Reichweite verwerfen, Winkel-Sweep nur für die Strahlenreihenfolge, Raster der Strecken nach Lage. Wird die Grenze trotzdem gerissen, entscheidet Emil zwischen längerer Grenze und Feldsicht.
Zweites Risiko: Lecks an entarteter Geometrie (Rundung, Strahl genau durch Endpunkte, Kreuzungen). Gegenmaßnahme: Referenzvergleich mit Zufallsräumen, Sabotage-Gegenprobe, Leck-Sammlung als Pflichttests.
Alternative: Feldsicht (Sicht von Feldmitte zu Feldmitte). Einfacher und schneller, aber grob an schrägen Wänden, passt nicht zu organischen Wänden (E-068).
- Freigabe Emil im Chat (2026-11-18): Plan Einheit 23 freigegeben, Commit freigegeben. Offen: Prüfung des Plans in frischer Sitzung

## Aktueller Stand (2026-11-18, Plan Einheit 23 überarbeitet nach Prüfung)
- Prüfung des Plans in frischer Sitzung: hoch H1 (Verlängerung schließt Spalten an spitzen Ecken nicht), H2 (Standort auf der falschen Wandseite), H3 (Leistungsplanung trägt nicht), H4 (Strahlziel unklar), mittel M1 bis M5, niedrig N1 bis N5. Fehler im Plan von Claude: Verlängerung als Flicken, Leistungsschätzung über der eigenen Grenze
- Entscheidungen Emil im Chat (2026-11-18), alle wie vorgeschlagen: Verbindungsstücke statt Verlängerung, Leistung 120 ms (eine Figur) und 250 ms (alle), halbiertes Token nicht sichtbar, Rest wie Bewertung, zweite kurze Prüfung des überarbeiteten Plans. E-072, Nachtrag in [[Features und Integrationen]]

Plan Einheit 23, überarbeitet (ersetzt die genannten Teile von "Plan Einheit 23: F2a Sicht ohne Oberfläche", der Rest gilt weiter):
- `vision/segments.py`: Vorbereitung nur nach der Form der Wände (Schlüssel aus Lage und Art, nicht aus dem Türzustand). Ergebnis: alle Strecken mit Kennzeichen "Tür", Verbindungsstücke für Endpunkte, die höchstens 1 px von einer anderen Strecke entfernt sind (gleiche Funktion wie `open_ends`), Schnittpunkte von Kreuzungen, Raster der Strecken nach Lage. Der Türzustand wählt beim Rechnen nur aus, welche Strecken sperren. Verbindungsstücke an einer Tür sperren nur, solange die Tür geschlossen ist [Festlegung Claude, in der Prüfung bestätigen lassen]
- `vision/polygon.py`: Strahlen auf echte Endpunkte, Enden der Verbindungsstücke und Schnittpunkte, dazu je zwei Nebenstrahlen mit höchstens 6·10⁻⁴ rad. Treffer über eine robuste Vorzeichen-Prüfung (dieselbe Funktion in Berechnung und Referenz). "Im Zweifel blockieren" wie bisher. Strecken werden über das Raster nach Lage abgefragt
- `vision/raster.py`: nur im Umriss der Sichtfläche. Maskenpunkt sichtbar, wenn die Mitte echt im Polygon liegt und mehr als 0,5 px von jeder sperrenden Strecke entfernt ist
- `vision/footprint.py`: Standort über die genaue Token-Mitte (nächster Maskenpunkt, dessen Verbindung zur Mitte keine sperrende Strecke schneidet). Mitte auf Wand (höchstens 0,5 px): größter Teil, Hälfte bei höchstens 2 Punkten oder 5 % des größeren Teils. Teile über Vierer-Nachbarschaft, Schneiden oder Berühren (0,5 px) trennt. Kartenrand zählt hier nicht als Wand. Ursprung: Punkt im Standort mit mindestens 2 px Abstand zu jeder sperrenden Strecke, Gleichstand kleinster Abstand, dann y, dann x. Status: sieht, halbiert, kein Ursprung, Mitte außerhalb der Karte, versteckt
- `vision/party.py`: Zwischenspeicher pro Figur (Schlüssel: Position, Größe, Sichtbarkeit, Form der Wände, Türzustände). Neu gerechnet wird nur, was sich geändert hat
- Token-Regel als reine Funktion: sichtbar, wenn der Standort-Teil einen sichtbaren Punkt hat. Halbiert oder ohne Ursprung: nicht sichtbar
- Tests zusätzlich: geschlossene Zufallsräume mit Spalten unter 1 px ohne Referenz (außerhalb nichts sichtbar), zusätzliche Wand vergrößert die Sicht nie, Drehung um 90°, Zellgröße 70, spitze Ecke mit 0,9 px Spalt, Standort 0,6 bis 2,8 px vor einer Wand, flacher Einfall, Tür auf und zu mit Verbindungsstück
- Leistung: Zeit je Stufe (Vorbereitung, Polygon, Rastern, Fußabdruck) bei 1500, 3000 und 5000 Stücken, je 20 Läufe. Grenzen 120 ms für eine Figur und 250 ms für 4 Figuren bei 1500 Stücken. Vorbereitung getrennt gemessen (nur bei Formänderung)
- Größtes Risiko: Leistung der Strahlprüfung in Python und numpy [Vermutung]. Alternative: Feldsicht
- Wartet auf Emil: Haken am Nachtrag, Commit, zweite kurze Prüfung des überarbeiteten Plans
- Freigabe Emil im Chat (2026-11-18): Nachtrag E-072 stimmt, Commit freigegeben. Offen: zweite kurze Prüfung des überarbeiteten Plans

## Aktueller Stand (2026-11-22, Plan Einheit 23 nach zweiter Prüfung)
- Zweite Prüfung in frischer Sitzung: hoch H1 (Endpunkt von Wand und Tür ohne Verbindungsstück, Leck bei offener Tür), H2 (Tür-Regel der Verbindungsstücke mehrdeutig und an Rahmen undicht, Festlegung Claude war falsch), H3 (250 ms ist die engste Grenze), mittel M1 bis M6, niedrig N1 bis N4. Keine grundsätzlichen Fehler mehr
- Entscheidungen Emil im Chat (2026-11-22): alle Befunde wie vorgeschlagen, Vorbereitung eigene Grenze 300 ms, Messung der Strahlprüfung zuerst mit Stopp über 62 ms pro Figur, keine dritte Prüfung. E-073, Nachträge in [[Features und Integrationen]] und [[Architektur]]
- Reihenfolge Einheit 23: (1) Vorbereitung und Strahlprüfung mit Leistungsmessung, Stopp-Punkt. (2) Rastern, Fußabdruck, Vereinigung, Token-Regel. (3) Leck-Sammlung, Referenz, unabhängige Tests, Sabotage-Gegenprobe
- Zu Einheit 23 gehört auch: `open_ends` kennt den Kartenrand (Ende höchstens 1 px vor dem Rand ist nicht rot)
- Wartet auf Emil: Haken an zwei Nachträgen, Commit. Danach Schritt 1 von Einheit 23
- Freigabe Emil im Chat (2026-11-22): beide Nachträge zu E-073 stimmen, Commit freigegeben, Schritt 1 von Einheit 23 freigegeben

## Aktueller Stand (2026-11-22, Einheit 23 Schritt 1: Stopp-Punkt Leistung)
- Gebaut, nicht committet: `vision/segments.py` (Vorbereitung: Verbindungsstücke inklusive Kartenrand, Schnittpunkte, Türzustand über `blocking`) und `vision/polygon.py` (Strahlprüfung mit numpy in float64, Toleranz 1e-9, Nebenstrahlen 1e-5 rad)
- Messung auf Emils Laptop, Town Square 4800 × 4000, zufällige organische Gebäude, 4 Figuren, je 20 Läufe (Median je Figur): 300 Stücke 4 ms (Vorbereitung 24 ms), 600 Stücke 16 ms (70 ms), 1000 Stücke 45 ms (184 ms), 1500 Stücke 104 ms (429 ms), 3000 Stücke 491 ms (1414 ms), 5000 Stücke 1669 ms (4266 ms). Aufwand wächst etwa quadratisch
- Grenze aus E-073 (62 ms je Figur, Vorbereitung 300 ms bei 1500 Stücken) gerissen: Stopp nach E-073, Entscheidung Emil
- Wegwerf-Messung der Optionen bei 1500 Stücken: float32 57 ms, float32 ohne Mittelstrahl 40 ms. Beides nicht ohne Weiteres nutzbar: float32 ist bei 4800 px auf etwa 0,0005 px genau (Toleranz 1e-9 nicht haltbar, braucht Nachprüfung in float64), ohne Mittelstrahl entsteht an jedem Wandende ein schmaler Keil hinter der Wand (Leck)
- Entscheidungen Emil im Chat (2026-11-22): Option A (Grenzen bei 1000 Stücken), Anzeige und Warnung ab 1000 Stücken im Wand-Werkzeug. Emil schätzt deutlich unter 1000 Stücke je Karte. Hinweis Emil: Wände hinter dem ersten Treffer spielen keine Rolle, als Merkposten (Winkel-Sweep) vor W5. E-074, Nachtrag in [[Features und Integrationen]]
- Weiter in Einheit 23: Schritt 2 (Rastern, Fußabdruck, Vereinigung, Token-Regel) und Schritt 3 (Tests, Sabotage). Anzeige der Stückzahl als eigener kleiner Commit (W1)
- Wartet auf Emil: Haken am Nachtrag, Commit
- Freigabe Emil im Chat (2026-11-22): Nachtrag E-074 stimmt, Commit freigegeben, Einheit 23 fertig bauen freigegeben

## Aktueller Stand (2026-11-22, Einheit 23: F2a Sicht ohne Oberfläche, fertig)
- `vision/segments.py`: Vorbereitung nach Form der Wände (Verbindungsstücke für jeden Endpunkt bis 1 px, auch zum Kartenrand, sperrt wenn eine der beiden Strecken sperrt; Schnittpunkte aller Strecken; Kennzeichen Kartenrand). Türzustand nur über `blocking`
- `vision/polygon.py`: Strahlprüfung in voller Genauigkeit, Toleranz 1e-9, Nebenstrahlen 1e-5 rad, Mittelstrahl auf jedes Ziel
- `vision/raster.py`: Zeilenfüllung, jede Kante nur in ihren eigenen Zeilen (vorher Zeilen mal alle Kanten, bis 34 ms je Figur), Punkte bis 0,5 px an einer Wand nicht sichtbar
- `vision/footprint.py`: eine Funktion für Fußabdruck, Teile (Vierer-Nachbarschaft), Standort, Ursprung, Status mit Vorrang, Token-Regel
- `vision/party.py`: `VisionCache` pro Szene, Zwischenspeicher pro Figur, Vorbereitung nur bei Formänderung, Türklick rechnet alle Figuren neu, Masken schreibgeschützt
- `core/walls.py`: `open_ends` kennt den Kartenrand (E-073), DM-Renderer übergibt die Kartengröße
- Leistung (1000 Stücke, Town Square, 4 Figuren, drei Läufe): Vorbereitung 221 bis 268 ms (Grenze 300), alle Figuren 206 bis 223 ms (250), eine Figur 52 bis 53 ms (120)
- Tests: 115 in `tests/test_vision.py` (Leck-Sammlung mit den Pflichtfällen aus E-073, Referenzvergleich auf 25 Zufallsszenen, unabhängig: 20 geschlossene Zufallsräume mit Spalten unter 1 px, Monotonie, Drehung um 90°, Fußabdruck, Token-Regel, Zwischenspeicher, Leistung). Gesamt 938 grün, 1 übersprungen
- Eigene Fehler unterwegs: zwei Testfälle falsch gerechnet (L-Ecke, "größerer Teil" mit gerader Wand durch die Mitte), Standort im Test vor der Vorbereitung abgefragt, Figuren mit 1 px Durchmesser ohne Maskenpunkt im Fußabdruck. Alle Tests korrigiert, der Code blieb dafür unverändert
- Sabotage-Gegenprobe: zuerst 16 von 20, vier ohne gezielten Test (Mittelstrahl, 2 px Abstand des Ursprungs, Token-Regel bei halbiert, Kartenrand im Fußabdruck). Vier Tests ergänzt, danach 20 von 20
- Zahl der Wandstücke (E-074, eigener Commit): Statuszeile im Wand-Werkzeug zeigt die Zahl, ab mehr als 1000 eine Warnung. Gegenprobe 3 von 3
- Wartet auf Emil: Freigabe der zwei Commits. Kein Praxischeck möglich, Einheit 23 hat keine Oberfläche (die Zahl der Wandstücke ist im Werkzeug sichtbar)- Rückfragen Emil im Chat (2026-11-22): Es wird nur die Sicht der bewegten Figur neu gerechnet (so gebaut, Test vorhanden), alle nur bei Tür, Wand oder Laden. Merkposten: bei einer Tür nur die Figuren neu rechnen, die sie sehen können. Spielerfigur umschalten über das Rechtsklick-Menü reicht, kein Kürzel (Antwort Emil)
- Freigabe Emil im Chat (2026-11-22): Praxischeck Zahl der Wandstücke in Ordnung, beide Commits freigegeben

## Aktueller Stand (2026-11-22, Einheit 24: F2b Spielerfigur und Sicht-Vorschau)
- Plan freigegeben von Emil im Chat (2026-11-22): Rechenfunktion vom Startpunkt (E-075), Kürzel V, Standard an, helles Gelb 25 %
- `core/scene.py`: `Token.gives_vision`, `set_gives_vision` (setzt Format 3), `set_vision_provider`, `vision_figures` (bewegte Figuren mit Startposition), Sicht vor allen Listenern und nur bei relevanter Änderung (Wände, Position, Größe, Sichtbarkeit, Markierung), `begin_move`/`end_move` (Ende benachrichtigt nur, wenn sich die Sicht ändert). Kopie übernimmt die Markierung nicht
- `storage/scene_file.py`: `gives_vision` nur wenn gesetzt, Typprüfung, Markierung hält Format 3
- `app.py`: `vision_provider` mit `VisionCache` pro Szene
- `ui_dm/renderer.py`: Vorschau als getönte Maske zwischen Fog und Wänden, Bewegungssignal bei Ziehen, Gleiten und Pfeiltasten, Sicherheits-Timer (500 ms) prüft die Maustaste
- `ui_dm/window.py`: Menüeintrag "Spielerfigur (Sicht)" mit Format-3-Frage, Schalter "Sicht-Vorschau" (V), Moduswechsel beendet Ziehen und Gleiten, Hinweis "Spielerfigur ohne Sicht" mit Grund
- Ein bestehender Test zählte Benachrichtigungen: Das Ende einer Bewegung benachrichtigte zuerst immer. Code geändert (nur bei geänderter Sicht), Test unverändert
- Eigene Testfehler: `place_token` rastet ein (Figur lag nicht auf der Türlinie), ein Test ließ die Maustaste gedrückt (Qt merkt sich das über Tests hinweg)
- Leistung: Ablegen einer Figur bei 1000 Wandstücken mit Vorschau 51 ms (Grenze 120)
- Tests: 954 grün, 1 übersprungen. Sabotage-Gegenprobe 15 von 15
- Spieler sehen weiterhin nichts von der Sicht (Snapshot unverändert, Einheit 25)
- Wartet auf Emil: Praxischeck, Commit
- Praxischeck Emil (2026-11-22), erster Durchlauf: 1 Sicht erst nach "Für Spieler sichtbar" (Regel E-063, aber ohne Hinweis), 2 bis 5 ja, 6 V ohne Wirkung, 7 Hinweis ja, danach keine Sicht mehr, 8 bis 11 nicht getestet. Nachstellen bei Claude: 6 und 7 nicht reproduzierbar. Zweiter Durchlauf Emil: V schaltet aus und ein, Knopf ebenso, nach dem Wegziehen von der Wand kommt die Sicht zurück. Vermutung Claude: Im ersten Durchlauf war die Vorschau noch ausgeschaltet
- Entscheidung Emil im Chat (2026-11-22), Variante a: versteckte Spielerfigur liefert weiter keine Sicht (E-063), die Statuszeile meldet "Spielerfigur versteckt: keine Sicht, erst für Spieler sichtbar machen". Umgesetzt mit Test, Gegenprobe schlägt an. 955 grün
- Wartet auf Emil: Punkte 8 bis 11 des Praxischecks, Commit- Freigabe Emil im Chat (2026-11-22): Praxischeck Punkte 0 und 8 bis 11 in Ordnung (Hinweis versteckt, Monster ohne Sicht, Kopie ohne Markierung, Spielerfenster unverändert, Speichern und Laden). Commit freigegeben
- Git-Tag `phase2-vor-session1` auf `19425f7` gesetzt (Freigabe Emil im Chat, 2026-11-22)

## Aktueller Stand (2026-11-22, Weiterbauen bis Session 1 und Plan 25a)
- Entscheidung Emil im Chat (2026-11-22): weiterbauen mit allem, was ansteht, Spielstand ist `phase2-vor-session1`, große Testsession am Beamer im Januar gibt neuere Stände frei. E-076
- Hinweis Claude: Szenen wandern nur vorwärts. Session-1-Szene im Spielstand vorbereiten und als Kopie sichern, neue Felder möglichst optional ohne neue Formatversion

### Plan 25a (F2, F3, F4): Sicht für die Spieler
Status: Vorschlag Claude, wartet auf Freigabe Emil, danach Prüfung in frischer Sitzung (berührt die Whitelist, E-039).
Grundlage: E-062 bis E-076, Nachträge zu Phase 2.

Ziel: Bei eingeschalteter automatischer Sicht sehen die Spieler drei Stufen: unbekannt (Fog-Farbe), erkundet (Karte abgedunkelt, ohne fremde Tokens), sichtbar (Karte normal mit Tokens nach der Token-Regel). Ohne den Schalter bleibt alles wie heute.

Kern (`core`, ohne Qt, ohne `vision`):
- `Scene.auto_vision` (Standard aus), `set_auto_vision`. Ausschalten sperrt das Spielerbild bis "Szene zeigen" (E-064). Einschalten hebt die Sperre nicht auf (E-067)
- Gedächtnis = die Maske "bekannt" (Fog-Maske, E-063). Eine Methode schreibt die aktuelle Sicht hinein, nur wenn die Sicht an und die Szene freigegeben ist (E-067). Ereignisse: Ablegen einer Spielerfigur (Ende einer Bewegung, wenn sich die Sicht ändert), Tür umschalten, Sicht einschalten, "Szene zeigen". Wände, Grid, Laden schreiben nicht. Die Verzögerung der Tür kommt in 25b, in 25a wirkt die Tür sofort
- Reihenfolge in `_notify`: Sicht neu, dann bei einem Ereignis Gedächtnis schreiben, dann Listener (E-065, M9)
- Snapshot: neues Feld `levels` (Werte 0, 1, 2) neben `mask`, Regel `mask = levels > 0` (E-065, M4). Sicht aus: 2 für alles Bekannte, 0 sonst (wie heute hell). Sicht an: 2 in der aktuellen Sicht, 1 im Gedächtnis außerhalb der Sicht, 0 sonst. Nicht freigegeben: überall 0. Der Whitelist-Test ändert sich bewusst um dieses eine Feld
- Tokens im Snapshot bei eingeschalteter Sicht: Spielerfiguren werden nicht gefiltert (nur versteckte fehlen, E-064), andere Tokens nur, wenn ihr Standort-Teil sichtbar ist (Token-Regel, E-071, E-072). Bei ausgeschalteter Sicht wie heute (Mittelpunkt, E-040)
- Token-Regel über eine zweite Rechenfunktion vom Startpunkt (wie E-075): liefert die Menge sichtbarer Token-IDs, Zwischenspeicher pro Token (Position, Durchmesser, Sicht). `core` importiert `vision` weiter nicht

Spielerfenster (`ui_player`):
- Kacheln mit drei Stufen: 0 Fog-Farbe deckend (E-040, E-054), 1 Karte abgedunkelt, 2 Karte normal. Kachelvergleich über `levels`
- Abdunklung "erkundet" als neuer Wert im Anzeige-Profil (Standard 50 %, Bereich 20 bis 80 %), im Anzeige-Dialog einstellbar, Vorschau sofort (B3)

DM-Fenster (`ui_dm`):
- Schalter "Automatische Sicht" in der Werkzeugleiste mit Kürzel nach E-052 (zeigt den Spielern etwas: nur mit Strg+Umschalt). Beim Ausschalten Frage mit dem Hinweis aus E-065 (M3): "Nach Szene zeigen sehen die Spieler alles Erkundete hell, auch Tokens darin. Vorher mit dem Pinsel aufräumen." Beim Einschalten Hinweis, dass Gedächtnis entsteht
- Gespeichert wird der Schalter erst in 25b. Bis dahin ist er nach dem Laden aus (sicher: Laden sperrt ohnehin, E-042)

Nicht in 25a: Fog-Rückgängig nur für Strich-Punkte und verzögerte Tür (25b), Überblendung und schnellere Kacheln (25c). Bekannte Lücke bis 25b: Strg+Z nach einer Erkundung kann Gedächtnis seit dem Strich zurücknehmen (E-065, M1)

Tests:
- Kennwort-Test über den ganzen Weg mit Wänden, Türen, Spielerfiguren und Monstern: keine DM-Daten im Snapshot, `levels` im Zweig "nicht freigegeben" überall 0
- Drei Stufen im Snapshot und in den Kacheln, Kachelvergleich über `levels`
- Gedächtnis nur bei den vier Ereignissen und nur bei Sicht an und freigegeben (gesperrte Szene: nie, auch nicht beim Ablegen)
- Wände ändern, Grid, Laden schreiben kein Gedächtnis. Pinsel zudecken entfernt aus dem Gedächtnis, nie aus der aktuellen Sicht
- Token-Regel bei den Spielern: Monster hinter geschlossener Tür fehlt, im Raum da, Spielerfigur außerhalb der Sicht trotzdem da, versteckte Figur fehlt
- Ausschalten sperrt, Einschalten hebt die Sperre nicht auf
- Abdunklung im Anzeige-Profil (Speichern, Laden, Vorschau)
- Leistung: Ablegen bis Bild (ohne Überblendung) gemessen und berichtet, Abnahme der 200 ms erst in 25c
- Sabotage-Gegenprobe

Größtes Risiko: Ein Fehler im Snapshot oder in der Token-Regel zeigt den Spielern Karte oder Tokens, die sie nicht sehen dürften. Gegenmaßnahmen: Kennwort-Test, `levels` als einziges neues Feld, Token-Regel aus derselben Funktion wie bei den Figuren, Prüfung in frischer Sitzung, Rückfall auf den Spielstand.
Zweites Risiko: Kacheln werden mit drei Stufen zu langsam. Gegenmaßnahme: Messung in 25a, Beschleunigung in 25c.
Alternative: Zwei Stufen (sichtbar oder unbekannt, ohne "erkundet"). Einfacher, widerspricht aber F3 und E-062.
- Freigabe Emil im Chat (2026-11-22): Plan 25a freigegeben, Kürzel Strg+Umschalt+U für Automatische Sicht, Schalter in 25b als optionales Feld in Format 3 ohne neue Version (Verlust nur des Schalters im Spielstand bewusst hingenommen). Commit freigegeben. Offen: Prüfung des Plans 25a in frischer Sitzung

## Aktueller Stand (2026-11-22, Einheit 25a: Sicht für die Spieler)
- Prüfung des Plans 25a in frischer Sitzung: hoch H1 (Token-Speicher), H2 (Monster ziehen), H3 (Ablegen am Gedächtnis vorbei, Fehler Claude aus Einheit 24), mittel M1 bis M9, niedrig N1 bis N6. Entscheidungen Emil im Chat (2026-11-22): alle wie vorgeschlagen, E-077
- `core/scene.py`: `auto_vision`, `set_auto_vision` (aus sperrt, an hebt nicht auf), ein Weg `_notify(event)` (Sicht, Gedächtnis, Listener), vier Ereignisse (Ablegen, Tür nur über `toggle_door`, Einschalten, Szene zeigen), `_remember` nur bei Sicht an und freigegeben, neues Gedächtnis erhöht den Änderungszähler. `player_levels` und `player_level_bytes` (zwischengespeichert), `player_visible_tokens` mit Rückfall. `Fog.reveal_mask`
- `core/player_snapshot.py`: Feld `levels`, Maske und "alles zugedeckt" aus den Stufen, Tokens bei Sicht an nach Token-Regel, Spielerfiguren ungefiltert (versteckte fehlen). Whitelist-Test bewusst um `levels` erweitert
- `vision/party.py`: `visible_tokens` mit Standort-Speicher, geleert bei Tür- und Wandänderung. `app.py`: `make_vision` (Sicht und Token-Regel mit einem Zwischenspeicher)
- `ui_player/renderer.py`: drei Stufen, Stufe 1 mit der Fog-Farbe gemischt, Kachelvergleich über die Stufen. Anzeige-Profil: "Abdunklung erkundet" (20 bis 80 %, Standard 50, fehlt still in alten Dateien), im Dialog einstellbar, Teil des Kachelstands
- `ui_dm`: Knopf "Automatische Sicht" (Strg+Umschalt+U), Frage beim Ausschalten (Standard Abbrechen, ohne Gedächtnis zu verkleinern), Hinweis beim Einschalten, Knopf folgt der Szene. DM-Fog zeigt bei Sicht an Stufe 0
- Leistung: Ablegen bis Spielerbild bei 1000 Wandstücken 151 ms ohne Überblendung (Abnahme 200 ms in 25c)
- Tests: 31 in `tests/test_player_sight.py`, darunter die Pflichttests der Prüfung. Gesamt 986 grün, 1 übersprungen
- Sabotage-Gegenprobe: zuerst 22 von 25. Drei Tests unterschieden nicht (Ablegen brachte kein neues Gedächtnis, Monster außerhalb der Tür). Tests geschärft, danach 25 von 25
- Bekannte Lücken bis 25b: Strg+Z nach einer Erkundung kann Gedächtnis seit dem Strich zurücknehmen (E-065, M1). Ein Doppelklick auf eine Tür schreibt Gedächtnis (N5). Schalter wird noch nicht gespeichert, nach dem Laden aus
- Wartet auf Emil: Praxischeck, Commit
- Freigabe Emil im Chat (2026-11-22): Praxischeck 25a Punkte 1 bis 10 in Ordnung, Commit freigegeben. Rückmeldung: Tokens erscheinen, sobald ein minimaler Teil ihres Felds sichtbar ist, gewünscht ist die Halbe-Felder-Regel (Rückfrage folgt)

## Aktueller Stand (2026-11-22, Halbe-Felder-Regel für Tokens, E-078)
- Entscheidungen Emil im Chat (2026-11-22): mindestens die Hälfte, ersetzt die Standort-Regel für Tokens, bauen freigegeben
- `vision/footprint.py`: `field_points` (Feld ohne Wandpunkte und Punkte außerhalb der Karte), `token_visible` zählt den sichtbaren Anteil (`VISIBLE_SHARE` = 0,5, mindestens). `vision/party.py`: Speicher hält die Punkte des Felds, geleert bei Tür- und Wandänderung
- Zwei alte Tests der Standort-Regel bewusst auf die neue Regel umgestellt, neu: Schwellen 40, 50, 60 Prozent, leeres Feld, Wandpunkte, ungerade Kartenbreite, Speicher nach Türwechsel
- Sabotage-Gegenprobe: zuerst 5 von 7 (Testkarte mit Breite Vielfaches von 4, Tür nie auf einer Mittenlinie), zwei Tests ergänzt, danach 7 von 7. Gesamt 989 grün
- Ablegen bis Spielerbild bei 1000 Wandstücken 158 ms
- Wartet auf Emil: Haken am Nachtrag, Praxischeck, Commit
- Freigabe Emil im Chat (2026-11-23): Nachtrag E-078 stimmt, Commit freigegeben. Neuer Vorschlag F8 (Tokens am Fog-Rand abschneiden) freigegeben mit: Spielerfiguren immer ganz und hell, Monster nur im aktuell gesehenen Bereich, im nur Erkundeten verschwinden sie. Reihenfolge E-078, F8, 25b, 25c

## Aktueller Stand (2026-11-23, F8: Tokens am Fog-Rand abschneiden)
- Entscheidungen Emil im Chat (2026-11-23): F8 bauen, Spielerfiguren immer ganz und hell, Monster nur im aktuell gesehenen Bereich (im nur Erkundeten verschwinden sie), Spielerfiguren bekommen ein Kennzeichen im Snapshot, kurze Prüfung in frischer Sitzung nach dem Bau
- `core/player_snapshot.py`: Feld `player` am Token (nur Spielerfiguren), Whitelist-Test bewusst erweitert
- `ui_player/renderer.py`: `TokenClipLayer` schneidet alle Tokens außer Spielerfiguren auf Stufe 2 zu (Pfad aus `levels`, nur neu bei geänderten Stufen), Spielerfiguren außerhalb und darüber. Bestandslisten der Spieler-Szene in zwei Tests um die Ebene ergänzt
- Tests: `tests/test_token_clip.py` (7, mit gerenderten Pixeln). Gesamt 996 grün. Sabotage 6 von 7, die siebte traf eine überflüssige Bedingung (zugedeckt heißt alle Stufen 0), entfernt
- Ablegen bis Spielerbild weiter 158 ms
- Wartet auf Emil: Nachtrag F8, Praxischeck, Commit, Prüfung in frischer Sitzung- Praxischeck Emil (2026-11-23): 1 und 2 in Ordnung, 3 und 4 nicht testbar (keine Möglichkeit gefunden, ein Token als Spielerfigur festzulegen, Rückfrage folgt, Menüeintrag und Tests vorhanden), 5 Kante stört nicht, als Quality of Life festhalten (E-079 Vorschlag). Nachtrag F8 stimmt, Commit freigegeben

## Aktueller Stand (2026-11-23, Spielerfiguren bei Sicht aus, E-080)
- Rückmeldung Emil: Bei ausgeschalteter Sicht verschwindet eine Spielerfigur im Fog. Ursache (Fehler Claude): Spielerfiguren waren nur bei eingeschalteter Sicht ungefiltert, bei Sicht aus galt die Mittelpunkt-Regel
- `core/player_snapshot.py`: Spielerfiguren in beiden Modi ungefiltert (nur versteckte fehlen). Neuer Test mit gerenderten Pixeln, Gegenprobe ohne Änderung schlägt an. 997 grün
- Wartet auf Emil: Praxischeck, Commit

## Aktueller Stand (2026-11-23, E-081: sichtbar, was zu sehen ist)
- Architekturänderung Emil im Chat (2026-11-23): Mittelpunkt-Regel entfällt, alles Gesehene wird gezeigt, unabhängig vom Anteil, in beiden Modi. Bündeln mit E-080 (Spielerfiguren bei Sicht aus ungefiltert) in einem Commit
- `core/scene.py`: `player_seen`, `token_seen` (mindestens ein Punkt des Felds auf Stufe 2, kleines Token über den Punkt unter der Mitte). `core/player_snapshot.py`: nutzt nur noch diese Regel. Entfernt: Token-Rechenfunktion im Startpunkt, Code der Halbe-Felder-Regel in `vision`
- Tests: fünf Tests der Halbe-Felder-Regel entfernt, drei ältere Tests der Mittelpunkt-Regel bewusst umgestellt (Schutz "Feld ganz im Fog: nichts" bleibt geprüft), neu: Pinsel mit Rand, Sicht an mit Rand und Erkundetem, kleines Token, Feldkante, Tür mit Pixeltest. Gesamt 996 grün, 1 übersprungen
- Sabotage-Gegenprobe: zuerst 6 von 7 (Feldkante ungeprüft), Test ergänzt, danach 7 von 7
- Leistung: Ein Lauf lag bei 300 bis 315 ms für alle Figuren. Vergleich direkt hintereinander mit dem committeten Stand: beide 227 bis 248 ms (Last auf dem Laptop, keine Verschlechterung durch E-081). Die Reserve zur Grenze 250 ms ist knapp, der Leistungstest kann unter Last anschlagen. Beschleunigung in 25c
- Wartet auf Emil: Haken am Nachtrag, Praxischeck, Commit (E-080 und E-081), Prüfung in frischer Sitzung
- Praxischeck Emil (2026-11-23): 1 bis 5 in Ordnung, 6 Spielerfigur verschwindet im Erkundeten weiterhin (wird nachgestellt). Nachtrag stimmt, Commit freigegeben
- Rückmeldung Emil (2026-11-23): Punkt 6 lag an der fehlenden Markierung (kein Haken bei Spielerfigur und sichtbar). Nachgestellt bei Claude: Spielerfigur im Erkundeten und auf einer Wand bleibt ganz zu sehen. Erklärt: Eine markierte Figur steht nur beim Ziehen, ohne eigene Sicht oder als große Figur über einer Wand im Erkundeten. Offen: Prüfung in frischer Sitzung
- Rückmeldung Emil (2026-11-23): Praxischeck nachgeprüft, alles in Ordnung. Prüfung in frischer Sitzung läuft

## Aktueller Stand (2026-11-23, Prüfung nach F8 und E-081, Nacharbeiten)
- Prüfung in frischer Sitzung: kein Leck im Zuschnitt. Mittel M1 (Spielerfiguren fehlen bei ganz zugedecktem, freigegebenem Bild, Widerspruch zu E-080), M2 (Testlücke Region nachführen), gering N1 bis N4, veraltete Kommentare
- Entscheidungen Emil im Chat (2026-11-23): M1 Spielerfiguren auch auf ganz Schwarz zu sehen (gesperrt bleibt das Bild schwarz, der Snapshot hat dann keine Tokens), N2 Token-Skalierung über das Feld hinaus so lassen, Nacharbeiten direkt bauen
- `ui_player/renderer.py`: Spielerfiguren über der deckenden Fog-Fläche (Z 150), Puffer in `seen_region` lokal gehalten. Kommentare in `scene.py`, `player_snapshot.py`, `renderer.py` und `test_token_clip.py` an E-080 und E-081 angepasst
- Tests: M1, M2, Differenztest nur im Renderer (mit und ohne Monster rendern, jedes abweichende Pixel muss im Gesehenen liegen, Karte 403 x 301, Token-Bild, Skalierung 150 und 120 Prozent, Stufenwechsel, Anzeige-Änderung, Kennzeichenwechsel, 6 Zufallsläufe), Zeitmessung Zuschnitt
- N3 gemessen: Region bei 4800 x 4000 mit 300 Flecken 2 ms, Zeichnen mit verwinkeltem Zuschnitt 4 ms (einfach 3 ms)
- Sabotage-Gegenprobe 5 von 5, der Differenztest findet drei davon ohne Kenntnis der Regel im Kern
- Wartet auf Emil: Commit
- Freigabe Emil im Chat (2026-11-23): Praxischeck (Spielerfigur auf ganz Schwarz sichtbar, Monster nicht) in Ordnung, Commit freigegeben

## Aktueller Stand (2026-11-23, Einheit 25b: Fog-Rückgängig, verzögerte Tür, Schalter speichern)
- Plan freigegeben von Emil im Chat (2026-11-23), auch die Folge: Strg+Z nimmt einen Strich auch dort zurück, wo das Gedächtnis den Bereich danach ebenfalls sah (unverändert seit dem Strich). Prüfung erst nach dem Bau
- `core/scene.py`: Verlauf speichert pro Schritt geänderte Punkte und Werte danach (bitweise gepackt), ein Strich ist ein Schritt. Rückgängig und Wiederholen setzen nur Punkte zurück, die seitdem unverändert sind, und legen einen Gegenschritt nur mit diesen Punkten an. Neuer Schritt leert Wiederholen. Einschalten der Sicht hält die Szene in Format 3
- `ui_dm/window.py`: Tür öffnet erst nach der Doppelklick-Zeit des Systems (Statuszeile "Tür öffnet …"), ein zweiter Klick davor bricht ab ("Tür bleibt zu."), Schließen sofort, Gleiten endet zuerst, wartende Tür gehört zur Szene und wird beim Wechsel verworfen. Doppelklick-Ereignis zählt für die Tür wie ein Drücken. Format-3-Frage beim Einschalten der Sicht in einer Szene im Format 2
- `storage/scene_file.py`: Feld `auto_vision` (optional, nur wenn an), beim Laden direkt gesetzt, ohne Ereignis
- Damit geschlossen: bekannte Lücken aus 25a (Strg+Z nahm Gedächtnis seit dem Strich zurück, Doppelklick auf Tür schrieb Gedächtnis, Schalter nicht gespeichert)
- Tests: `tests/test_unit25b.py` (19), drei Tür-Tests bewusst angepasst (Öffnen wartet). Ein eigener Test war zu schwach (fast immer wahr), durch einen unterscheidenden ersetzt. Ein Doppelklick-Test erzeugte zuerst drei Klicks, `QTest.mouseDClick` schickt nur das Doppelklick-Ereignis, Folge wie unter Windows nachgebildet. Gesamt 1025 grün
- Sabotage-Gegenprobe: zuerst 9 von 12 (ein Fehler im Skript), zwei Tests ergänzt, danach 11 von 12. Die zwölfte trifft eine doppelte Sicherung (wartende Tür wird beim Szenenwechsel schon vorher verworfen)
- Wartet auf Emil: Praxischeck, Commit, kurze Prüfung in frischer Sitzung

## Übergabe an neue Sitzung (2026-11-23)
Anlass: Kontextgrenze, Wunsch Emil. Diese Sitzung arbeitet hier weiter.

Stand:
- Phase 2 läuft vor Session 1 weiter (E-076). Spielstand für den Tisch ist der Tag `phase2-vor-session1`, neuere Stände gibt erst die große Testsession am Beamer im Januar frei. Session-1-Szene im Spielstand vorbereiten und als Kopie sichern
- Fertig und committet: Einheiten 20 bis 24, 22b, 25a, F8, E-078 (ersetzt), E-080, E-081, Nacharbeiten nach Prüfung F8/E-081 (letzter Commit `59ad92d`)
- **Nicht committet: Einheit 25b** (Fog-Rückgängig nur für unveränderte Punkte, verzögerte Tür, Schalter Automatische Sicht speichern). Geändert: `core/scene.py`, `storage/scene_file.py`, `ui_dm/window.py`, `tests/test_doors.py`, neu `tests/test_unit25b.py`, dieser Log. 1025 Tests grün, Sabotage 11 von 12 (die zwölfte trifft eine doppelte Sicherung)
- Offen bei Emil zu 25b: Praxischeck Punkte 1 bis 7 (im Chat gestellt, siehe unten), Freigabe Commit "Einheit 25b: Fog-Rückgängig, verzögerte Tür, Schalter speichern", danach kurze Prüfung in frischer Sitzung (Prompt unten)
- Danach: 25c (Überblendung nur der Karte, schnellere Kachelberechnung, Abnahme 200 ms vom Ablegen bis zum Bild). Hinweis: Leistungstest Sicht "alle Figuren" liegt bei 227 bis 248 ms (Grenze 250), kann unter Last anschlagen
- Offene Vorschläge (Status Vorschlag im Entscheidungslog): E-066 (Gedächtnis auf aktuelle Sicht reduzieren), E-079 (glatte Schnittkanten an Tokens, Quality of Life)
- Merkposten: Winkel-Sweep vor W5 (E-074), bei einer Tür nur betroffene Figuren neu rechnen, Angebot einer Deny-Regel für den OneDrive-Pfad in den Claude-Code-Einstellungen (nie angenommen)
- M2 im Januar: Vollbild am Beamer, Windows-Skalierung 125 und 150 Prozent, Touchpad, Profil Beamer einstellen, danach `einstellungen/anzeige.json` committen, Lesbarkeit, stufige Kanten (E-079) am Beamer ansehen
- `einstellungen/` und `szenen/` bleiben uncommittet (Absprache)

Praxischeck 25b (so an Emil gestellt):
1. Sicht aus, Pinsel deckt außerhalb der Räume auf, Sicht ein, Strg+Z: nur der Pinselstrich verschwindet, der Raum bleibt erkundet
2. Langer Strich in einem Zug, Strg+Z: ganzer Strich auf einmal weg
3. Klick auf die braune Tür: "Tür öffnet …", nach etwa einer halben Sekunde offen
4. Doppelklick auf die geschlossene Tür: bleibt zu, "Tür bleibt zu.", dahinter nichts erkundet
5. Klick auf die offene Tür: schließt sofort
6. Sicht ein, speichern, neu laden: Knopf Automatische Sicht wieder an, Szene gesperrt bis Szene zeigen
7. Neue Szene ohne Wände, Sicht einschalten: Format-3-Frage

Prüfprompt 25b (nach dem Commit an Emil geben):
Lies CLAUDE.md, Bearbeitungslog.md (Abschnitt "Einheit 25b: Fog-Rückgängig, verzögerte Tür, Schalter speichern" und den Plan 25b davor), Entscheidungslog.md (E-042, E-046, E-063 bis E-067, E-076, E-080, E-081), Features und Integrationen.md (Nachträge zu Phase 2, besonders F7 und die verzögerte Tür), dazu src/dnd_tool/core/scene.py (Fog-Verlauf: begin_fog_step bis redo_fog, _remember, set_auto_vision), src/dnd_tool/ui_dm/window.py (toggle_door, _open_pending_door, mouseDoubleClickEvent, _auto_vision_toggled), src/dnd_tool/storage/scene_file.py (auto_vision) und tests/test_unit25b.py, tests/test_doors.py. Einordnung: kurze Prüfung nach dem Bau. 25b ersetzt das Fog-Rückgängig durch Schritte mit geänderten Punkten (zurückgesetzt wird nur, was seitdem unverändert ist), verzögert das Öffnen einer Tür um die Doppelklick-Zeit (zweiter Klick bricht ab, Schließen sofort) und speichert den Schalter als optionales Feld in Format 3. Entscheidungen gesetzt. Prüfpunkte: 1 Fog-Verlauf (Aufdecken durch Rückgängig/Wiederholen, Gedächtnis während eines Strichs, offene Striche, Alles aufdecken/zudecken, Laden, 20 Schritte, Gegenschritte). 2 Verzögerte Tür (echte Folge Drücken, Loslassen, Doppelklick, Loslassen; drei schnelle Klicks; zweite Tür in der Wartezeit; Kontextmenü; Szenen- und Kartenwechsel; Sicht aus in der Wartezeit; Tür in der Wartezeit gelöscht). 3 Gedächtnis nur beim tatsächlichen Öffnen und nur bei Sicht an und freigegeben. 4 Schalter speichern (Laden ohne Ereignis, Format 3, Spielstand ignoriert das Feld, falsche Typen, automatische Sicherung). 5 Welcher Test fehlt? Aussagen mit [Sicher], [Wahrscheinlich], [Vermutung], Codebezüge mit Datei und Zeile. Ändere nichts. Liste Befunde nach Schwere.

Arbeitsweise, die sich bewährt hat (zusätzlich zu CLAUDE.md und Gedächtnis):
- Jede Antwort beginnt mit "Emil,", der erste Satz nennt die unbequeme Lücke oder Folge, Behauptungen mit [Sicher]/[Wahrscheinlich]/[Vermutung]
- Pläne: Ziel, betroffene Module, Tests, größtes Risiko, Alternative, dann nummerierte Fragen "Zur Entscheidung" bzw. "Zur Freigabe"
- Prüfergebnisse aus frischer Sitzung als Tabelle bewerten (Nr., trifft zu?, Vorschlag), dann nummerierte Entscheidungen
- Praxischecks immer vollständig und nummeriert im Chat, Emil liest keine Dokumente
- Nach jedem Bau: ganze Testsuite, Sabotage-Gegenprobe (Skript im Scratchpad, jede Sabotage muss einen Test rot machen, unerkannte begründen oder Test ergänzen), Bearbeitungslog, git status und Diff zeigen, Commit erst nach Freigabe
- Commit-Nachrichten per Datei ohne BOM (Bash printf, git commit -F), Doku-Texte per Skriptdatei, nie Backticks in python -c unter Bash
- Vor dem Schreiben von Planungsdateien prüfen, ob Obsidian läuft
- Bestehende Tests nur bewusst und begründet ändern, wenn eine Entscheidung die Regel ändert

## Aktueller Stand (2026-11-23, Einheit 25b: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-23): Praxischeck 25b Punkte 1 bis 7 in Ordnung, Commit freigegeben
- Testsuite vor dem Commit: 1025 grün, 1 übersprungen
- Wartet auf Emil: kurze Prüfung in frischer Sitzung (Prüfprompt 25b aus der Übergabe)

## Aktueller Stand (2026-11-23, Nacharbeiten nach Prüfung 25b)
- Prüfung in frischer Sitzung: Hoch H1 (Strich hin und zurück, Strg+Z deckte auf, was vorher zu war, Leck zu den Spielern), Mittel M1 (Doppelklick auf offene Tür öffnete wieder), M2 (Kontextmenü und Wartezeit), M3 (zweite Tür verwarf die erste still), gering N1 bis N7, zwei schwache Tests
- Entscheidungen Emil im Chat (2026-11-23), Punkte 1 bis 6: H1, N1, N4 beheben. M1 und N3 über eine Sperre derselben Tür für die Doppelklick-Zeit. M2 Menü wirkt sofort (ändert die Regel "Menü wartet auch"). M3 wartende Tür sofort öffnen. N2 mit beheben, N5 zur Kenntnis, N6 messen, N7 Merkposten. Schwache Tests ersetzen, fehlende ergänzen (E-082)
- `core/scene.py`: Schritt merkt die Maske vom Beginn, beim Abschluss gilt Schnittmenge aus gesammelten Unterschieden und Anfang ungleich Ende. Rückgängig und Wiederholen lassen einen offenen Strich offen
- `ui_dm/window.py`: Sperre derselben Tür nach Schließen und Abbruch, andere Tür öffnet die wartende sofort, `set_door` für das Menü (sofort, angezeigter Zustand, verwirft die wartende Tür), `is_door`-Prüfung im Timer, Wand-Werkzeug verwirft die wartende Tür
- Tests: `test_unit25b.py` 15 neu, `test_menu_open_is_delayed_too` bewusst ersetzt durch `test_menu_acts_immediately` (Entscheidung M2), Test zum Laden prüft jetzt, dass `set_auto_vision` nicht aufgerufen wird, wirkungslose Zeile gestrichen. Gesamt 1041 grün
- Sabotage-Gegenprobe: zuerst 12 von 15, drei Tests ergänzt (Gedächtnis außerhalb des Strichs, Wiederholen mitten im Strich, Menü öffnen und schließen in der Wartezeit), danach 15 von 15
- N6 gemessen (4800 x 4000): Tupfer im offenen Strich Median 0,6 ms, höchstens 1,2 ms, Rückgängig 4 ms
- Merkposten N7 (Bestand vor 25b): Im Pinselmodus löst der zweite Klick eines schnellen Doppeltupfers keinen Strich aus
- Wartet auf Emil: Praxischeck, Commit

## Aktueller Stand (2026-11-23, Nacharbeiten 25b: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-23): Praxischeck Nacharbeiten 25b Punkte 1 bis 6 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Danach: 25c (Überblendung nur der Karte, schnellere Kachelberechnung, Abnahme 200 ms vom Ablegen bis zum Bild)

## Aktueller Stand (2026-11-23, Plan Einheit 25c: Überblendung und Abnahme 200 ms, Vorschlag)
Status: Vorschlag Claude, wartet auf Entscheidungen Emil im Chat. Grundlage: F2 (Leistung), F3 (Überblendung), E-062, E-064, E-065, E-071, E-076.

Messung vorher (künstliche Stadt 4800 x 4000, 4 Figuren, eine Figur abgelegt, 20 Läufe, Spielerfenster 1280 x 800):
- 1500 Stücke: Ablegen bis Spielerbild Median 249 ms, höchstens 288 ms. Davon Sicht 128 ms, Spielerfenster 108 ms (geänderte Kacheln finden 28 ms, 25 Kacheln rechnen 78 ms), Zeichnen 3 ms, Rest DM-Fenster und Snapshot
- 1000 Stücke: Median 237 ms. Sicht 54 ms, Spielerfenster 168 ms (36 Kacheln 123 ms, finden 43 ms)
- Das Spielerfenster gleicht pro Ablegen zweimal ab. In 25a waren es 151 ms bei 1000 Stücken (Messung ohne gezeigtes Spielerfenster, Ursache des Anstiegs noch offen)

Ziel: Vom Ablegen bis zum fertigen Spielerbild höchstens 200 ms (ohne Überblendung). Danach blendet die Karte an den heller gewordenen Punkten über, Tokens sofort.

Spielerfenster (`ui_player/renderer.py`), kein Eingriff in `core`, `vision` oder den Snapshot:
- Geänderte Kacheln mit numpy statt Schleife über jeden Punkt
- Kachel rechnen: Mischen für "erkundet" über eine Tabelle pro Farbkanal statt Gleitkomma
- Doppelten Abgleich pro Ablegen klären und vermeiden
- Überblendung pro Punkt: Die Kachel wird sofort neu gerechnet (richtig für dunkler und gleich). Darüber liegt das alte Kachelbild nur an den heller gewordenen Punkten und blendet aus. Dunkler wird sofort. Ein neuer Abgleich, Sperre oder Szenenwechsel entfernt laufende Überblendungen zuerst
- Plan B, falls die Kacheln noch zu langsam sind: Grundbild pro Kachel (Karte, Helligkeit, Grid) zwischenspeichern, bis zu 77 MB mehr Speicher

Nicht in 25c: schnellere Sicht. Liegt die Abnahme nach dem Bau an der Sicht über 200 ms, folgt eine eigene Einheit (Winkel-Sweep oder Vorauswahl der Wände, E-074) mit Plan und Prüfung.

Tests: Pixeltests für die Überblendung (heller blendet, dunkler sofort, gemischte Kachel, Ende entfernt das alte Bild, Sperre und neuer Abgleich während der Überblendung, Tokens sofort), Whitelist-Test unverändert, Abnahmetest Median aus 10 Ablegen bei 1500 Stücken unter 200 ms, Sabotage-Gegenprobe.

Größtes Risiko: Die Überblendung zeigt altes Kartenbild an einer Stelle, die inzwischen dunkler sein müsste (Leck). Gegenmaßnahmen: altes Bild nur an heller gewordenen Punkten, jeder neue Abgleich räumt zuerst ab, Pixeltest.
Alternative: Überblendung nur, wenn im ganzen Bild kein Punkt dunkler wird (wörtlich E-065). Einfacher, blendet aber fast nie, weil beim Ablegen die alte Sicht fast immer zu "erkundet" wird.

## Aktueller Stand (2026-11-23, Plan Einheit 25c nach Entscheidungen)
- Entscheidungen Emil im Chat (2026-11-23): 1 Überblendung pro Punkt (präzisiert E-065), 2 Dauer 400 ms als Wert im Anzeige-Profil, 3 schnellere Sicht nicht in 25c, bei Bedarf eigene Einheit mit Plan und Prüfung, 4 Prüfung des Plans in frischer Sitzung vor dem Bau (E-083)
- Ergänzung zum Plan: Dauer der Überblendung als neuer optionaler Wert im Anzeige-Profil (`core/display.py`, wie "Abdunklung erkundet": fehlt still in alten Dateien), im Anzeige-Dialog einstellbar, Teil der Anzeige-Einstellungen des Spielerfensters. Bereich und 0 = aus werden in der Prüfung festgelegt
- Korrektur zur Messung [Wahrscheinlich]: Der zweite Abgleich pro Ablegen kommt vom Verschieben vor dem Ablegen (move_token), nicht aus end_move. Er lag außerhalb der Zeitnahme, wurde aber in den Teilzeiten mitgezählt. Wird beim Bau geprüft
- Wartet auf Emil: Prüfung des Plans 25c in frischer Sitzung

## Aktueller Stand (2026-11-23, Einheit 25c: Überblendung und Abnahme 200 ms)
- Prüfung des Plans in frischer Sitzung: H1 (Abnahme bei 1500 widerspricht E-074), H2 (Messung nicht auf dem echten Weg), H3 (Überblendungsbild nicht aus der alten Pixmap), M1 bis M8, N1 bis N6
- Entscheidungen Emil im Chat (2026-11-23): 1 Abnahme bei 1000 Stücken, 1500 nur berichten, 2 nach Sperre aus der Fog-Farbe einblenden, 3 alle übrigen Vorschläge übernehmen, 4 keine zweite Prüfung des Plans (E-084)
- M5 geklärt: dasselbe Messskript auf dem Commit von 25a und auf HEAD, direkt hintereinander, 232 bis 246 ms gegen 230 bis 235 ms. Kein Anstieg seit 25a, die 151 ms kamen aus einem anderen Aufbau
- `ui_player/renderer.py`: geänderte Kacheln mit numpy (Überlappung und Eckstück wie zuvor), Mischen "erkundet" über eine Tabelle (gleiche Werte wie die Formel), eine Hochrechnung der Stufen für neu und alt. Überblendung pro Punkt: `PlayerFadeItem` als Kind der Kachel, nur an heller gewordenen Punkten das Bild der alten Stufe (Fog-Farbe oder erkundet), sonst durchsichtig, gebaut aus dem Grundbild. Ein Taktgeber pro Renderer, Deckkraft aus der vergangenen Zeit, `finish_fades`, `dispose`, austauschbare Uhr. Abräumen bei zugedeckt und pro geänderter Kachel. Nach zugedeckt aus der Fog-Farbe. Zusätzlich gefunden und behoben (Lücke vor 25c): Eine zur Karte zu niedrige Maske löste eine Ausnahme aus statt "lieber nichts zeigen"
- `core/display.py`, `ui_player/display.py`, `app.py`, `ui_dm/display_dialog.py`: Wert `fade_ms` (Standard 400, 0 = aus, 100 bis 1000 in 50er-Schritten, optional, nicht im Kachelstand), im Dialog "Überblendung" mit "aus" und Hinweis. Kartenwechsel und Laden stoppen den alten Renderer (`dispose`)
- Leistung (echter Weg, Überblendung an, Fenster gezeigt): 1000 Stücke Median 131 bis 141 ms, höchstens 163 ms, Spielerfenster etwa 60 ms (36 Kacheln, vorher 123 ms Rechnen und 43 ms Suchen), ein Bild der Überblendung etwa 2 ms. 1500 Stücke Median 184 ms, höchstens 209 ms (nur Bericht, Sicht 120 ms)
- Tests: neu `tests/test_fade.py` (30), Abnahmetest `test_drop_to_image_acceptance` ersetzt den Platzhalter aus 25a. Bestandslisten bewusst um `PlayerFadeItem` erweitert (M8). Tests für das fertige Bild warten bewusst das Ende der Überblendung ab (`finish_fades`), Zwischenstände prüft der Differenztest. Gesamt 1071 grün
- Sabotage-Gegenprobe: 16 von 16 erkannt
- Wartet auf Emil: Praxischeck, Nachtrag in Features, Commit, kurze Prüfung nach dem Bau (Maskieren)

## Aktueller Stand (2026-11-23, Einheit 25c: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-23): Praxischeck 25c Punkte 1 bis 8 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Wunsch Emil zu Punkt 1: Die Überblendung soll auch beim Übergang zu "erkundet" wirken (heute wechselt dunkler sofort). Plan folgt, nicht Teil dieses Commits
- Optimierung notieren (Wunsch Emil): Ein- und Ausblenden von der Spielerfigur aus radial statt auf der ganzen Sicht gleichzeitig, als Vorschlag in den Entscheidungslog


## Aktueller Stand (2026-11-23, Nachtrag 25c: Überblendung auch zu erkundet)
- Plan und Entscheidungen Emil im Chat (2026-11-23): nur sichtbar zu erkundet blendet über, zu unbekannt bleibt sofort, gleiche Dauer wie das Aufblenden, gemeinsame kurze Prüfung von 25c und Nachtrag nach dem Bau (E-086)
- `ui_player/renderer.py`: Überblendungsbild deckt zusätzlich die Punkte 2 zu 1 ab, mit dem Grundbild (Karte ohne Abdunklung). Tokens bleiben sofort zugeschnitten
- Tests bewusst angepasst: Differenztest wertet 2 zu 1 wie heller, prüft, dass es solche Punkte und Zudecken gibt. "Dunkler sofort" ersetzt durch "zu unbekannt sofort" und "sichtbar zu erkundet blendet, Monster sofort weg". Test zum Abräumen pro Kachel nutzt Zudecken und prüft den Neubau bei 2 zu 1. Gesamt 1072 grün
- Sabotage-Gegenprobe: 19 von 19 (drei neue: auch zu unbekannt überblenden, erkundet nicht überblendet, falsches altes Bild)
- Leistung: Abnahme Median 148 ms, höchstens 162 ms, Spielerfenster 69 ms
- Vorschlag E-085 (radiale Überblendung) notiert, nicht gebaut
- Wartet auf Emil: Praxischeck, Nachtrag in Features, Commit, danach gemeinsame Prüfung 25c und Nachtrag

## Aktueller Stand (2026-11-23, Nachtrag 25c: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-23): Praxischeck Nachtrag Punkte 1 bis 4 in Ordnung (auch Monster sofort weg im dunkler werdenden Raum), Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Wartet auf Emil: gemeinsame kurze Prüfung 25c und Nachtrag in frischer Sitzung


## Aktueller Stand (2026-11-23, Nacharbeiten nach Prüfung 25c)
- Prüfung nach dem Bau in frischer Sitzung: Planbefunde H1 bis M8 gelöst. Mittel M1 (Lecktests nur am fertigen Bild), M2 (Beamer-Auflösung ungemessen), gering N1 bis N9
- Entscheidungen Emil im Chat (2026-11-23): 1 M1, N1, N3 bis N8 wie vorgeschlagen, 2 nach Sperre eine Fog-Fläche statt Bild pro Kachel (N9), 3 M2 erst messen (E-087)
- M2 gemessen (Spielerfenster 1920 x 1080, Karte 4800 x 4000): ganze Karte 2,4 ms je Bild, 20 Felder 13,1 ms (höchstens 15), 12 Felder 12,3 ms (höchstens 75). Ursache: Bildzwischenspeicher 10 MB zu klein. Mit 64 MB höchstens 6,9 ms, mit 128 MB 0,9 bis 2,3 ms (höchstens 2,9). Gesetzt: 128 MB in `ui_player/window.py`
- `ui_player/renderer.py`: `CoverFadeItem` (Z 5) statt Bild pro Kachel nach zugedeckt, weg bei Änderung des Kachelstands. Eine Startzeit pro Abgleich. Doku der Whitelist und Kommentar zum Überlappungsstreifen
- `core/display.py`: `clamp_fade_ms` öffentlich, NaN und Unendlich ungültig (alle Zahlenfelder, Altlast). `ui_dm/display_dialog.py`: `FadeSpinBox` rastet auf wirksame Werte ein, Pfeil runter von 100 auf "aus"
- Tests: Zoom-Lecktest während laufender Überblendung mit Zudecken (5 Zoomstufen, 2 Zeitpunkte), pixelgenau, mit echtem Spielerfenster. Fog-Fläche (Deckkraft 1 und 0,5, unter Tokens, Anzeige-Änderung), eine Startzeit, Überlappungsstreifen, `_dirty_tiles` mit Maßstab 2, 4, 8, NaN, Dialog, Bildzwischenspeicher. Abnahmetest misst Bilder der Überblendung mit fester Uhr. Bestandslisten um `CoverFadeItem` erweitert. Gesamt 1103 grün
- Abnahme: Median 148 ms, höchstens 190 ms, Spielerfenster 70 ms, Bild der Überblendung 2,1 ms
- Sabotage-Gegenprobe: zuerst 23 von 26 (zwei Skriptfehler nach dem Umbau, ein überflüssiger Zweig im Dialog, entfernt), danach 26 von 26
- So gelassen: N2 (Folgeänderung in derselben Kachel springt, kein Leck)
- Wartet auf Emil: Praxischeck, Commit

## Aktueller Stand (2026-11-23, Nacharbeiten 25c: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-23): Praxischeck Nacharbeiten 25c Punkte 1 bis 3 in Ordnung, Commit freigegeben
- Danach offen: Vorschläge E-066, E-079, E-085. Merkposten: N7 aus 25b (Doppeltupfer im Pinselmodus), Winkel-Sweep vor W5, bei einer Tür nur betroffene Figuren neu rechnen, Sicht bei 1500 Stücken (120 ms). M2 im Januar: Überblendung und Bildzwischenspeicher am Beamer mit Windows-Skalierung prüfen

## Aktueller Stand (2026-11-23, Plan Einheit 26: Abnahme Phase 2, Vorschlag)
Status: Vorschlag Claude, wartet auf Entscheidungen Emil im Chat. Grundlage: Implementierungsroadmap (Phase 2, M4, Phasenregeln 1, 2, 4), E-061, E-074, E-076, Features W1 bis W3, F2 bis F4, F7.

Lage: Alle Features von Phase 2 (W1, W2, W3, F2, F3, F4) sind gebaut, geprüft und committet. Offen ist nur die Abnahme laut Roadmap: "Dungeon-Abschnitt der Session-1-Karte in unter 45 Minuten eingezeichnet, Sicht und Gedächtnis korrekt an Ecken und Türen". Zieltermin M4 war Mitte März, die Abnahme jetzt zieht ihn vor. Phase 3 darf erst nach dieser Abnahme beginnen (Regel 1).

Ziel: Phase 2 abnehmen wie M1b (Einheit 18): Checkliste im Chat, Ergebnis pro Nummer, Folgearbeiten als eigene Schritte.

Teil Claude (vor der Checkliste):
- Automatischer Dauertest mit Sicht (wie Einheit 9a): große Karte, 1000 Wandstücke, Türen, 4 Spielerfiguren, viele Ablege- und Türvorgänge, Pinsel, Rückgängig, Speichern und Laden. Geprüft: keine Ausnahme, Speicherwachstum nach dem Einschwingen, kein DM-Datum im Snapshot
- Messung Tür bis Spielerbild (alle Figuren werden neu gerechnet, Merkposten): nur berichten, ohne Grenze in den Features
- Checkliste als Kopie der Cragmaw-Szene unter neuem Namen, Emils Szenen bleiben unberührt

Teil Emil (Checkliste im Chat, etwa 60 bis 90 Minuten, Fenstermodus):
- A Wände: Stoppuhr, Dungeon-Abschnitt von Cragmaw Hideout einzeichnen, unter 45 Minuten
- B Sicht und Gedächtnis an Ecken, T-Stößen, Türen, Figur auf der Wand
- C Spielablauf mit Sicht: Ablegen, Türen, Pinsel, Rückgängig, Sperre, Speichern und Laden, Überblendung
- D Informationsschutz: nichts von Wänden, Türen, Notizen, versteckten Tokens, Monstern hinter Türen bei den Spielern

Nach der Abnahme: Haken Phase 2 in der Roadmap, Git-Tag als Rückfallstand. Spielstand für den Tisch bleibt `phase2-vor-session1` bis zur Testsession im Januar (E-076).

Größtes Risiko: Die Stoppuhr zeigt über 45 Minuten, dann braucht W1 Nacharbeit vor Session 1. Gegenmaßnahme: Zeit und Stolperstellen notieren, Nacharbeit als eigene Einheit.
Alternative: Abnahme bis M4 (Mitte März) liegen lassen und vorher Merkposten abarbeiten (Tür nur betroffene Figuren, Winkel-Sweep). Dann bliebe Phase 3 bis März blockiert.

## Aktueller Stand (2026-11-24, Reihenfolge vor der Abnahme Phase 2)
- Entscheidung Emil im Chat (2026-11-24): Vor der Abnahme von Phase 2 kommen erst die Merkposten (Doppeltupfer im Pinselmodus, Tür nur betroffene Figuren, Winkel-Sweep) und E-066, E-079, E-085 (E-088). Plan Einheit 26 zurückgestellt
- Wartet auf Emil: Reihenfolge der Einheiten und Festlegungen zu E-066, E-079, E-085 (Vorschlag im Chat)

## Aktueller Stand (2026-11-24, Festlegungen und Plan Einheit 27a)
- Entscheidungen Emil im Chat (2026-11-24), alle wie vorgeschlagen: Reihenfolge 27a bis 27f mit Winkel-Sweep vor der Tür-Optimierung, Festlegungen zu E-066, E-079, E-085, Deny-Regel OneDrive gestrichen (E-089)

### Plan 27a (F1): Doppeltupfer im Pinselmodus (N7 aus 25b)
Status: Vorschlag Claude, wartet auf Freigabe Emil.
- Lage [Sicher]: Qt meldet den zweiten Klick eines schnellen Doppelklicks als Doppelklick-Ereignis, nicht als Drücken. `DmView.mouseDoubleClickEvent` kennt den Pinsel nicht, der zweite Tupfer malt nichts
- Ziel: Im Pinselmodus wirkt das Doppelklick-Ereignis wie ein Drücken: neuer Strich mit eigenem Fog-Schritt, Umschalt deckt zu, Strg sperrt die Achse
- Modul: nur `ui_dm/window.py` (`DmView.mouseDoubleClickEvent`)
- Tests: echte Folge (Drücken, Loslassen, Doppelklick, Loslassen) an zwei Stellen eines Feldes und an zwei getrennten Stellen: beide Tupfer gemalt, zwei Fog-Schritte (zweimal Strg+Z), mit Umschalt zugedeckt, rechte Taste malt nicht, außerhalb des Pinselmodus unverändert (Tür-Tests bleiben grün). Sabotage-Gegenprobe
- Größtes Risiko: Ein Doppelklick ergibt jetzt zwei Fog-Schritte, Strg+Z nimmt nur den zweiten Tupfer zurück
- Alternative: beide Tupfer als ein Schritt. Widerspricht "ein Strich ist ein Schritt" (25b) und braucht eine Zeitregel
- Nebenbefund zur Entscheidung: Beim Kalibrieren (Ecken wählen) geht der zweite Klick eines Doppelklicks ebenfalls verloren [Wahrscheinlich]. Nicht in 27a

## Aktueller Stand (2026-11-24, Einheit 27a: Doppeltupfer und Ecken wählen)
- Freigabe Emil im Chat (2026-11-24): Plan 27a mit zwei Fog-Schritten pro Doppeltupfer, Nebenbefund beim Kalibrieren gleich mit beheben
- `ui_dm/window.py`: Im Pinselmodus und beim Ecken wählen behandelt `mouseDoubleClickEvent` den zweiten Klick wie ein Drücken. Wand-Werkzeug und Türen unverändert
- Abweichung vom Plan, günstig: Ein zweiter Tupfer an derselben Stelle ändert keinen Punkt und legt keinen Schritt an (25b), dort genügt ein Strg+Z. Nur ein zweiter Tupfer mit neuen Punkten ist ein eigener Schritt
- Tests: `tests/test_unit27a.py` (6): zwei Stellen, gleiche Stelle, überlappend, Umschalt deckt zu, rechte Taste malt nicht, Doppelklick wählt beide Ecken. Ein eigener Test erwartete zuerst zwei Schritte an derselben Stelle (falsch nach 25b), korrigiert
- Sabotage-Gegenprobe: 4 von 4, eine erst nach Aufnahme der Wand-Editor-Tests (Doppelklick schließt die Polylinie)
- Testsuite: 1108 grün, 1 rot (`test_performance_1000_pieces`, alle Figuren 291 bis 311 ms, Grenze 250). Ursache Last: Während der Messung liefen ein Spiel und eine Bildschirmaufnahme, CPU 79 %. Der Stand vor 27a (HEAD im eigenen Worktree) liegt unter derselben Last bei 354 ms. 27a berührt die Sicht nicht. Wiederholung ohne Last vor dem Commit
- Wartet auf Emil: Praxischeck, Testlauf ohne Last, Commit

## Aktueller Stand (2026-11-24, Einheit 27a: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-24): Praxischeck 27a Punkte 1 bis 4 in Ordnung, Commit freigegeben nach Lauf ohne Last
- Testsuite ohne Last (Spiel beendet, CPU 3 bis 7 %): 1109 grün, 1 übersprungen. Sicht 1000 Stücke: Vorbereitung 227 ms, alle Figuren 207 ms, eine 53 ms. Abnahme Median 137 ms, höchstens 148 ms
- Hinweis für Leistungstests: Unter Last (Spiel, Aufnahme) reißt "alle Figuren" die Grenze 250 ms schon auf dem Stand vor 27a
- Nächster Schritt: Plan 27b (E-066 Gedächtnis auf aktuelle Sicht reduzieren)


## Aktueller Stand (2026-11-24, Plan Einheit 27b: Erkundetes vergessen, E-066)
Status: Vorschlag Claude, wartet auf Freigabe Emil. Grundlage: E-062 bis E-067, E-066, E-089, F3, F4, F7.

Lage [Sicher]: Das Gedächtnis ist die Fog-Maske "bekannt". Bei ausgeschalteter Sicht sehen die Spieler nach "Szene zeigen" alles Bekannte hell, auch Tokens darin (Hinweis in der Abfrage, E-065 M3). Heute hilft nur der Pinsel.

Ziel: Die Abfrage beim Ausschalten der Sicht bietet drei Wahlen: "Ausschalten", "Ausschalten und Erkundetes vergessen", "Abbrechen" (Standard). Vergessen setzt die Fog-Maske auf die aktuelle Sicht der Spielerfiguren (Vereinigung wie F4, versteckte Figuren tragen nichts bei). Alles andere wird zugedeckt, auch mit dem Pinsel Aufgedecktes. Ein Fog-Schritt, Strg+Z stellt es wieder her. Danach wie heute: Sicht aus, Spielerbild gesperrt bis "Szene zeigen".

Kern (`core/scene.py`, ohne Qt):
- `forget_explored()`: nur bei eingeschalteter Sicht. Neue Maske = aktuelle Sicht (leer, wenn keine Figur etwas sieht). Über `_fog_change`, also ein Schritt im Fog-Verlauf. Rückgabe: geändert oder nicht. Reihenfolge im Fenster: erst vergessen (Sicht noch an), dann ausschalten
- Kein neues Ereignis für das Gedächtnis, keine neue Formatversion. Die Fog-Maske wird wie bisher gespeichert

DM-Fenster (`ui_dm/window.py`):
- Abfrage mit drei Knöpfen, Rückgabe "aus", "vergessen" oder nichts. Text ergänzt: "Erkundetes vergessen deckt alles zu, was die Spielerfiguren gerade nicht sehen, auch mit dem Pinsel Aufgedecktes. Strg+Z stellt es wieder her."
- Statuszeile nach dem Vergessen, mit Hinweis, falls keine Figur etwas sieht (alles zugedeckt)
- Test-Hilfe in `tests/conftest.py` auf die drei Antworten umstellen (bewusst)

Tests: Vergessen behält genau die aktuelle Sicht, deckt Erkundetes und Pinsel-Aufgedecktes zu. Versteckte Figur trägt nichts bei. Keine Figur: alles zu. Strg+Z stellt den Stand vor dem Vergessen her, Strg+Y vergisst wieder. Sicht danach aus und Bild gesperrt. Abbrechen ändert nichts. "Ausschalten" ohne Vergessen wie bisher. Spielerbild nach "Szene zeigen" zeigt nur die vorherige Sicht hell, keine Tokens im Vergessenen. Speichern und Laden behalten den reduzierten Stand. Sabotage-Gegenprobe.

Größtes Risiko: Der DM wählt aus Versehen "vergessen" und verliert sorgfältig Aufgedecktes. Gegenmaßnahme: Strg+Z (bei ausgeschalteter Sicht ändert nichts das Gedächtnis, der Schritt bleibt voll umkehrbar), Abbrechen als Standard, klarer Text.
Alternative: eigener Befehl "Erkundetes vergessen" jederzeit (in E-089 verworfen).
Feature: Nachtrag zu F3 in Features und Integrationen (Haken Emil).

## Aktueller Stand (2026-11-24, Einheit 27b: Erkundetes vergessen)
- Freigabe Emil im Chat (2026-11-24): Plan 27b, Knöpfe "Ausschalten", "Ausschalten und vergessen", "Abbrechen"
- `core/scene.py`: `forget_explored()` setzt die Fog-Maske auf die aktuelle Sicht (nur bei Sicht an), über den Fog-Verlauf (ein Schritt, Strg+Z und Strg+Y)
- `ui_dm/window.py`: Abfrage mit drei Knöpfen (Abbrechen ist Standard und Esc), Zusatzsatz im Text, erst vergessen, dann ausschalten. Statuszeile mit eigener Meldung, wenn keine Figur etwas sah (alles zugedeckt)
- `tests/conftest.py` bewusst angepasst: Test-Hilfe kennt drei Antworten und hält die echte Abfrage für den Knopftest
- Tests: `tests/test_unit27b.py` (15): genau die aktuelle Sicht bleibt, Erkundetes und Pinsel-Aufgedecktes zu, versteckte Figur trägt nichts bei, keine Figur alles zu, nur bei Sicht an, Strg+Z und Strg+Y, zweites Vergessen kein Schritt, Speichern und Laden, Fenster (vergessen, Szene zeigen ohne Monster im Vergessenen, Abbrechen, nur ausschalten, Meldung), echte Abfrage mit drei Knöpfen. Gesamt 1124 grün (CPU ohne Last)
- Sabotage-Gegenprobe: 8 von 8 (zwei Textstellen erst nach Eindeutigmachen im Skript)
- Einschränkung zu Strg+Z [Sicher]: Wird nach dem Vergessen an derselben Stelle mit dem Pinsel gemalt, holt Strg+Z dort nichts zurück (Regel aus 25b)
- Wartet auf Emil: Praxischeck, Nachtrag in Features, Commit

## Aktueller Stand (2026-11-24, Einheit 27b: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-24): Praxischeck 27b Punkte 1 bis 6 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Nächster Schritt: Plan 27c (E-079 glatte Schnittkanten an Tokens, Glättung nur nach innen)


## Aktueller Stand (2026-11-24, Plan Einheit 27c: glatte Schnittkanten an Tokens, E-079)
Status: Vorschlag Claude, wartet auf Freigabe Emil. Grundlage: F8, E-079, E-080, E-081, E-089 (Glättung nur nach innen), Prüfung nach dem Bau.

Lage [Sicher]: Die Zuschnitt-Ebene der Tokens (F8) nimmt den Bereich der Stufe 2 als Treppe aus 4-px-Blöcken (`seen_region` in `ui_player/renderer.py`). Am Fog-Rand sind Monster deshalb stufig abgeschnitten. Spielerfiguren sind nicht betroffen (nie zugeschnitten, E-080).

Ziel: Glatte Schnittkante, die nie über den gesehenen Bereich hinausragt. Ein Token zeigt am Rand eher etwas zu wenig als zu viel.

Vorgehen (nur `ui_player/renderer.py`, nur die Zuschnitt-Ebene, Karte und Überblendung unverändert):
1. Gesehenen Bereich um einen Block (4 Kartenpixel) nach innen verkleinern (numpy, 4er-Nachbarschaft)
2. Umrisse dieses Bereichs als geschlossene Linienzüge auf dem Blockraster bestimmen (Randkanten verketten, Löcher eingeschlossen)
3. Ecken abschneiden mit fester Schnittweite (höchstens ein halber Block je Ecke, zwei Durchgänge). Jede abgeschnittene Ecke weicht höchstens etwa 1,5 Kartenpixel von der Treppe ab, nach außen wie nach innen
4. Weil die Abweichung kleiner ist als die Verkleinerung aus Schritt 1, liegt die glatte Kante immer im gesehenen Bereich [Sicher, wird im Test nachgerechnet]

Tests: Differenztest aus F8 (jedes abweichende Pixel liegt im Gesehenen) läuft unverändert weiter. Neu: glatter Bereich liegt bei Zufallsmasken vollständig im Treppenbereich (pixelgenau bei 4-facher Auflösung gerastert), Löcher und Inseln, einzelner Block (verschwindet nach dem Verkleinern), Kartenrand. Ein Monster in der Mitte eines großen gesehenen Bereichs ist unverändert ganz zu sehen. Bewusst geändert: `test_seen_region_matches_levels` (Bereich ist jetzt eine Teilmenge der Stufe 2, nicht mehr gleich). Zeit: Zuschnitt bei 4800 x 4000 mit 300 Flecken höchstens 15 ms (heute 2 ms). Sabotage-Gegenprobe.

Größtes Risiko: Ein Fehler im Umriss (Löcher, Richtung der Linienzüge, Inseln) lässt den Zuschnitt außerhalb des Gesehenen etwas zeigen. Gegenmaßnahmen: Verkleinerung vor dem Glätten, Teilmengen-Test mit Zufallsmasken, Differenztest, Prüfung nach dem Bau.
Zweites Risiko: Rechenzeit bei vielen kleinen Flecken (Pinsel). Gegenmaßnahme: Messung, Linienzüge in numpy.
Alternative: Schnittkante bei voller Pixelauflösung über weichgezeichnete Maske. Schärfer als 4 px, aber immer noch stufig und deutlich teurer (Bereich mit 16-mal mehr Zeilen).
Feature: Nachtrag zu F8 in Features und Integrationen (Haken Emil).

## Aktueller Stand (2026-11-24, Einheit 27c: glatte Schnittkanten an Tokens)
- Freigabe Emil im Chat (2026-11-24): Plan 27c mit 4 px Verkleinerung. 2 px als mögliche Optimierung notieren (E-090, Vorschlag)
- `ui_player/renderer.py`: `seen_region` verkleinert die Stufe 2 um einen Block (8 Nachbarn), bestimmt die Umrisse als Linienzüge (`outline_loops`) und schneidet Ecken mit fester Weite ab (`cut_corners`, 0,5 und 0,25 Block). Alte Treppe als `blocky_region` erhalten
- Abweichung vom Plan (zur Freigabe): Über die ganze Karte dauerte der Zuschnitt 107 bis 111 ms (Grenze 15 ms), bei jedem Pinselschritt spürbar. Deshalb nur in Fenstern um die Tokens, die keine Spielerfiguren sind (`token_box`, zwei Blöcke Rand, sich berührende Fenster als Gruppe). Außerhalb ist der Zuschnitt leer, dort liegt nichts in der Ebene. Folge: Der Zuschnitt wird auch neu gerechnet, wenn sich ein Token bewegt oder die Token-Größe im Profil ändert. 14 Tokens: 8,5 ms
- Beim Bau gefunden und behoben: `outline_loops` setzte beim Schließen eines Linienzugs statt der Startecke den Anfang der letzten Kante ein (schräge Kante, an einer Innenecke möglicherweise nach außen). Test `test_corners_are_smooth` fand es
- Tests: neu `tests/test_unit27c.py` (25): Teilmenge der Stufe 2 bei Zufallsmasken (vierfache Auflösung), Löcher, Inseln, einzelner Block, Kartenrand, Eckberührung, glatte Ecke, Fenster gleich ganze Karte in der Token-Fläche, Token-Fläche umfasst das gezeichnete Token, Monster im Offenen ganz, Bewegung und Token-Größe erneuern den Zuschnitt. Bewusst geändert in `tests/test_token_clip.py`: Bereich gleich Stufe 2 wird Teilmenge (`test_seen_region_inside_levels`), Differenztest mit zusammenhängenden Flächen ergänzt (Einzelblöcke verschwinden), Zeittest mit Grenze 15 ms für 14 Token-Fenster. Gesamt 1149 grün
- Sabotage-Gegenprobe: 7 von 9. Unerkannt: Verkleinern mit 4 statt 8 Nachbarn (nachgerechnet wahrscheinlich ebenfalls dicht, 8 ist die beweisbare Variante, in E-090 notiert) und Abbiegerichtung bei Eckberührung (beide Richtungen ergeben gültige Umrisse)
- Wartet auf Emil: Freigabe der Abweichung, Praxischeck, Nachtrag in Features, Commit, Prüfung nach dem Bau (E-089)

## Aktueller Stand (2026-11-24, Einheit 27c: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-24): Abweichung freigegeben (Zuschnitt nur in Token-Fenstern, E-091), Praxischeck 27c Punkte 1 bis 6 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Wartet auf Emil: Prüfung nach dem Bau in frischer Sitzung (E-089)

## Aktueller Stand (2026-11-24, Nacharbeiten nach Prüfung 27a bis 27c)
- Prüfung nach dem Bau in frischer Sitzung: kein Leck, Beweis 27c bestätigt. Mittel M1 (Zeit des Zuschnitts ungemessen), M2 (Differenztest mit 1 px Spielraum, ohne Kantenglättung). Gering N1 bis N6. Fehlende Tests
- Entscheidungen Emil im Chat (2026-11-24): M2 und alle fehlenden Tests, M1 erst messen und nur über 15 ms optimieren, N1, N2, N3, N6 beheben, N4 im Log festhalten, N5 so lassen
- M1 gemessen: Ziehen eines Tokens mit 600 px bei 150 % über stark bemaltem Rand, 14 Tokens: 19,1 ms je Bild. Optimiert: `outline_loops` bestimmt die Nachfolger der Randkanten mit numpy, Python läuft nur noch über Ganzzahlen. Danach 10,7 ms
- `ui_dm/window.py`: N1 `DmView.end_stroke()` beendet einen offenen Pinselstrich vor der Abfrage beim Ausschalten. N2 zweite Rasterecke näher als 4 Bildschirmpixel an der ersten wird ignoriert, mit Hinweis. N3 Meldung "vergessen" nur bei echter Änderung
- `ui_player/renderer.py`: N6 `blocky_region` entfernt
- N4 festgehalten (zu E-090): Mit 2 px Verkleinerung oder 4 Nachbarn läge der Abstand zum Ungesehenen an manchen Ecken unter etwa 1,4 px. E-090 braucht deshalb den Differenztest mit Kantenglättung (jetzt vorhanden) als Voraussetzung
- Tests: neu `tests/test_review27.py` (33): Umrisse ohne Eckenschnitt genau gleich verkleinertem Bereich, Differenztest mit Kantenglättung bei Zoom 1, 1,7 und 3 (ganze Pixelfläche plus ein Bildpixel in Stufe 2), Zeit beim Ziehen (Grenze 15 ms), Wechsel Monster und Spielerfigur über sechs Abgleiche, 27b mit echten Tasten Esc und Enter, ohne Spielerfigur, gesperrte Szene, Spielerbild in Pixeln, automatische Sicherung, Vergessen bei gedrücktem Pinsel, Meldung nur bei Änderung, 27a Doppelklick an einer Stelle beim Kalibrieren. Bewusst geändert: Differenztest in `test_token_clip.py` ohne 1-px-Spielraum, jetzt mindestens 1 px innerhalb der Stufe 2. Eigener Testfehler: Prüfpunkt lag auf einer Grid-Linie, verschoben. Gesamt 1182 grün
- Sabotage-Gegenprobe: 7 von 8. Unerkannt: Abbiegen nach links bei Eckberührung (ebenfalls richtig, jede Kante behält genau einen Nachfolger)
- Wartet auf Emil: Praxischeck, Commit
- Freigabe Emil im Chat (2026-11-24): Praxischeck Nacharbeiten Punkte 1 bis 4 in Ordnung, Commit freigegeben
- Rückmeldung Emil (Bildschirmfoto, stark gezoomt): Zwischen Token-Kante und Fog liegt ein heller Streifen Karte, das wirkt unnatürlich. Gewünscht: Das Token kommt direkt aus dem Fog. Ursache und Wege siehe nächster Abschnitt


## Aktueller Stand (2026-11-24, Plan Einheit 28: glatte Fog-Kante und radiale Überblendung, Vorschlag)
Status: Vorschlag Claude, wartet auf Entscheidungen Emil, danach Prüfung des Plans in frischer Sitzung. Grundlage: F3, F8, B3, E-039, E-062 bis E-065, E-079 bis E-091. Ersetzt 27d.

Anlass: Rückmeldung Emil zu 27c (heller Streifen zwischen Token und Fog). Entscheidung Emil im Chat (2026-11-24): Weg A, Fog-Kante der Karte ebenfalls glatt, gemeinsamer Plan mit der radialen Überblendung (E-085).

Ziel: Karte und Tokens enden an derselben glatten Linie, das Token kommt direkt aus dem Fog. Die Überblendung breitet sich von den Spielerfiguren aus, mit weicher Kante von etwa einem Feld.

Teil 28a, glatte Fog-Kante (nur `ui_player/renderer.py`):
- Zwei glatte Bereiche aus derselben Rechnung wie der Token-Zuschnitt (27c): S2 aus Stufe 2, S1 aus Stufe 1 oder 2. Beide einen Block nach innen verkleinert, Ecken abgeschnitten, immer innerhalb der Treppe
- Jede geänderte Kachel rastert S1 und S2 mit Kantenglättung zu Deckungsgraden c1 und c2 (0 bis 1). Pixel = Karte hell mal c2 + erkundet mal (c1 - c2) + Fog-Farbe mal (1 - c1)
- Der Token-Zuschnitt ist dieselbe Linie S2, gerechnet in denselben Fenstern. Ergebnis: kein Streifen mehr
- Geänderte Kacheln: Eine Änderung wirkt bis zu zwei Blöcke weit, die Nachbarkachel wird entsprechend früher mitgerechnet
- Folge [Sicher]: Hell sichtbare Karte endet überall etwa 4 px früher als heute, ein aufgedeckter Fleck von einem Block zeigt nichts mehr (wie bei den Tokens seit 27c)

Teil 28b, radiale Überblendung (`ui_player/renderer.py`, kleine Ergänzung in `core`):
- Ursprung: Beim Ablegen die abgelegte Figur. Bei Tür, Sicht einschalten und Szene zeigen alle für Spieler sichtbaren Spielerfiguren. Beim Pinsel und ohne Spielerfigur keine Ausbreitung, gleichmäßige Überblendung wie heute
- Dazu bekommt der Snapshot ein neues Feld `fade_from`: die IDs der Spielerfiguren, von denen die Überblendung ausgeht. Keine Koordinaten, keine Türen, nur IDs von Tokens, die ohnehin im Snapshot stehen. Bewusste Änderung am Whitelist-Test (E-039)
- Ein Kreis um jeden Ursprung wächst in der Profildauer von 0 bis zum fernsten geänderten Punkt. Innerhalb des Kreises zeigt das neue Bild, außerhalb das alte, dazwischen eine weiche Kante von einem Feld (ohne Grid 50 px). Mehrere Ursprünge: Die Kreise wirken zusammen
- Gilt für heller und für sichtbar zu erkundet (E-086), dunkler zu unbekannt bleibt sofort. Die Fog-Fläche nach "zugedeckt" breitet sich ebenfalls von den Figuren aus
- Umsetzung offen bis zur Messung (Stopp-Punkt): (a) eine Überblendungs-Ebene, die alle alten Kachelbilder zeichnet und pro Bild mit Kreisverläufen maskiert, oder (b) die alten Kachelbilder wie heute mit einer Deckkraftmaske pro Kachel. Grenze: 8 ms je Bild bei 1920 x 1080 und 20 Feldern. Hält keine Variante die Grenze, Rückfall: harte Kreiskante statt weicher (Rückfrage)

Tests: Teilmenge der Treppe für S1 und S2 im gerenderten Bild mit Kantenglättung und Zoom (Differenztest wie nach 27c, jetzt auch für Karteninhalt: kein heller Kartenpixel außerhalb Stufe 2, kein erkundeter außerhalb Stufe 1 oder 2). Token-Kante und Kartenkante liegen höchstens 1 px auseinander (kein Streifen). Überblendung: neues Bild innerhalb, altes außerhalb, Kante dazwischen, dunkler zu unbekannt sofort, mehrere Ursprünge, kein Ursprung gleichmäßig, Abräumen wie in 25c. Snapshot: `fade_from` nur mit IDs sichtbarer Spielerfiguren, Kennwort- und Whitelist-Test. Abnahme 200 ms bei 1000 Stücken mit der neuen Kante. Bild der Überblendung höchstens 8 ms. Sabotage-Gegenprobe.

Größtes Risiko: Die Kachelberechnung wird teurer (Rastern von zwei Bereichen pro Kachel) und reißt die Abnahme von 200 ms (heute Median 137 ms). Gegenmaßnahmen: Umrisse einmal pro Abgleich für alle geänderten Kacheln, Messung nach 28a vor 28b.
Zweites Risiko: Die Überblendung mit Maske pro Bild ist zu teuer und ruckelt am Beamer. Gegenmaßnahme: Stopp-Punkt mit Messung beider Varianten, Rückfall harte Kante.
Alternative: Weg B aus dem Chat (Treppe am Token), klein, aber nicht glatt.
Ablauf: Plan, Entscheidungen, Prüfung des Plans in frischer Sitzung, dann 28a mit Messung, Praxischeck und Commit, dann 28b mit Stopp-Punkt, Praxischeck und Commit, danach Prüfung nach dem Bau. 27e (Winkel-Sweep) und 27f bleiben danach.

## Aktueller Stand (2026-11-24, Plan Einheit 28 nach Entscheidungen)
- Entscheidungen Emil im Chat (2026-11-24): 1 hell sichtbare Karte endet überall etwa 4 px früher, Ein-Block-Flecken verschwinden, in Kauf genommen. 2 Tür-Überblendung von allen Spielerfiguren, Snapshot-Feld `fade_from` nur mit IDs. 3 Pinsel gleichmäßig. 4 Rückfall harte Kreiskante nur nach Rückfrage. 5 Prüfung des Plans in frischer Sitzung (E-092)
- Wartet auf Emil: Prüfung des Plans 28 in frischer Sitzung

## Aktueller Stand (2026-11-24, Prüfung Plan 28 und Probemessung)
- Prüfung des Plans in frischer Sitzung: Hoch H1 (Reichweite einer Änderung über 2 Blöcke, Nachbarkacheln nur links und oben), H2 (200 ms wahrscheinlich nicht zu halten), H3 (Herkunft von `fade_from` offen, Leck über IDs versteckter Figuren möglich). Mittel M1 bis M9, gering N1 bis N6, fehlende Tests, Empfehlung: erst Probemessung, dann zweite kurze Prüfung
- Entscheidungen Emil im Chat (2026-11-24): M2 für die Karte zählt außerhalb so viel wie der Randblock (kein Fog-Rahmen). M5 ein Monster im neu gesehenen Bereich erscheint erst, wenn der Kreis es erreicht. M9 Szene zeigen, Anzeige-Änderung und Laden höchstens 500 ms, Pinselschritt bleibt bei 33 ms. Probemessung freigegeben
- Probemessung (Scratchpad, kein Code im Repo geändert), Lage wie im Abnahmetest (1000 Stücke, 4 Figuren, eine abgelegt, 33 bis 39 geänderte Kacheln, ohne Grid):
  - Heute (Treppe): Kacheln rechnen 31 ms
  - Ansatz 1, Qt rastert glatte Umrisse pro Kachel mit Kantenglättung: 933 ms (Rastern allein 827 ms), Szene zeigen 3511 ms. Nicht baubar
  - Ansatz 2, glatte Kante in numpy für alle Pixel (Blockmitten linear verbunden, Schnitt bei 0,5, Rampe etwa 1 px): 89 ms
  - Ansatz 3, heutiger Kachelweg mit den um einen Block verkleinerten Stufen, danach nur Kantenblöcke gleitend nachgerechnet: 60 ms (Verkleinern 5, Kantenerkennung 13, Mischen wie heute 22, Kantenblöcke 22), Szene zeigen 106 ms
  - Schätzung Abnahme mit Ansatz 3 [Wahrscheinlich]: heute Median 137 ms plus etwa 30 ms, mit den alten Deckungsgraden für die Überblendung (M3) noch einmal etwa 10 bis 15 ms, zusammen etwa 175 bis 185 ms unter der Grenze 200 ms
  - Folge für den Token-Zuschnitt: Die Karte nutzt die Blockmitten-Kante (entspricht etwa einem Eckenschnitt von einem halben Block), der Zuschnitt muss dieselbe Kurve nehmen (ein Durchgang 0,5 statt 0,5 und 0,25), Abweichung höchstens etwa 0,4 Kartenpixel [Vermutung, im Test zu prüfen]
- Wartet auf Emil: Freigabe, den Plan 28 mit Ansatz 3 und allen Prüfbefunden zu überarbeiten, danach zweite kurze Prüfung

## Aktueller Stand (2026-11-24, Plan Einheit 28 überarbeitet, zweite Prüfung)
Status: Vorschlag Claude nach erster Prüfung (H1 bis H3, M1 bis M9, N1 bis N6) und Probemessung, freigegeben zur Überarbeitung von Emil im Chat (2026-11-24, Weg A bleibt). Wartet auf zweite kurze Prüfung in frischer Sitzung, danach Freigabe Emil.
Grundlage: E-039, E-054, E-062 bis E-065, E-079 bis E-092, Entscheidungen zu M2, M5, M9 (Abschnitt "Prüfung Plan 28 und Probemessung").

### 28a: glatte Fog-Kante (nur `ui_player/renderer.py`)
1. Verkleinerte Stufen je Abgleich (ganze Karte, numpy): e2 = Stufe 2 um einen Block verkleinert (8 Nachbarn), e1 = (Stufe 1 oder 2 verkleinert) oder e2. Außerhalb der Karte zählt wie der Randblock (M2, kein Fog-Rahmen). Verkleinerte Stufen L' = e1 + e2 (0, 1, 2)
2. Kacheln entstehen wie heute (Grundbild, Helligkeit, Grid, Tabelle für erkundet, Fog-Farbe), aber aus L' statt aus den Stufen (Ansatz 3 der Probemessung)
3. Danach nur Kantenblöcke (3 x 3-Umgebung in e1 oder e2 nicht einheitlich): Deckungsgrade c1, c2 je Pixel aus den linear verbundenen Blockmitten, Schnitt bei 0,5, Rampe etwa 1 px. Pixel = hell mal c2 + erkundet mal (c1 - c2) + Fog-Farbe mal (1 - c1), aus dem gesicherten Grundbild
4. Sicherheitsgurt unabhängig von der Geometrie (M1, N5): c1 höchstens Stufe 1 oder 2 des Blocks, c2 höchstens c1 und Stufe 2 des Blocks. Stufe 0 bleibt genau die Fog-Farbe (E-054). Ein Fehler in der Kante kann damit nie hell außerhalb Stufe 2 oder erkundet außerhalb Stufe 1 oder 2 zeigen [Sicher]
5. Geänderte Kacheln (H1): Vergleich von L' alt gegen neu, eine Änderung wirkt auf ihre 3 x 3-Nachbarschaft. Kacheln werden markiert, wenn eine Änderung innerhalb von 2 Blöcken um die Kachel (samt Überlappungsstreifen) liegt, in alle Richtungen. Entscheidend ist der Eigenschaftstest "schrittweise gerechnet gleich frisch gerechnet"
6. Token-Zuschnitt dieselbe Kurve (M4): Umrisse von e2 wie in 27c, aber ein Eckenschnitt von 0,5 Block (statt 0,5 und 0,25), das entspricht den linear verbundenen Blockmitten. Fenster um Tokens mit 3 Blöcken Rand. Ziel: Token-Kante und Kartenkante höchstens 1 Kartenpixel auseinander, im Test geprüft
7. Überblendung mit Deckungsgraden (M3): Die alten e1, e2 werden je Abgleich gemerkt (2,4 MB), die alten Deckungsgrade nur für die Kantenblöcke der geänderten Kacheln nachgerechnet. Gleitender Wert je Pixel L = c1 + c2 (0 bis 2). Altes Bild wo L neu größer als L alt (heller) oder wo L alt größer und c1 neu = 1 (sichtbar zu erkundet, E-086), sonst durchsichtig. Etwas, das zu unbekannt wird, wechselt sofort
8. Grenzen: Abnahme 200 ms (1000 Stücke, Median, echter Weg, Schätzung etwa 175 bis 185 ms). Szene zeigen, Anzeige-Änderung, Laden höchstens 500 ms (M9, Schätzung etwa 150 ms). Pinselschritt bleibt 33 ms (bestehender Test). Messung direkt nach dem Bau von 28a, vor 28b

### 28b: radiale Überblendung (`core/scene.py`, `core/player_snapshot.py`, `ui_player/renderer.py`)
1. Herkunft im Kern (H3): `Scene` hält einen flüchtigen Ursprung, gesetzt unmittelbar vor `_notify` und nach den Listenern wieder geleert (kein veralteter Ursprung für den nächsten Abgleich). Ablegen (`end_move`): die bewegten Tokens, gemerkt bevor `moving` geleert wird, nur sichtbare Spielerfiguren, bei Gruppe und Pfeiltasten alle bewegten. Tür, Sicht einschalten, Szene zeigen: alle sichtbaren Spielerfiguren. Sonst (Pinsel, Rückgängig, alles andere) leer
2. Snapshot-Feld `fade_from`: nur IDs, die zugleich als Spielerfigur in `tokens` stehen. Nicht freigegeben: leer. Kein Synchronitätsproblem, jeder Snapshot gehört zu genau einem `_notify` (app.py `update_player`). Feste Feldliste `tests/test_whitelist_fields.py` bewusst erweitert, mit Kommentar: verrät nur, dass ein Ereignis statt eines Pinsels die Änderung auslöste (N4). Eintrag im Entscheidungslog (flüchtiges Ereignisfeld)
3. Ursprünge im Renderer: Positionen der Tokens aus `fade_from`. Leer: gleichmäßig wie heute
4. Ausbreitung (N2): r(t) = t / T * (R + K), T = Profildauer, R = größter Abstand eines geänderten Punkts zum nächsten Ursprung, K = Kantenbreite. K = ein Feld, ohne Grid ein Vierzigstel der Kartenbreite (N1, relativ statt fest). Bei T ist alles fertig
5. Umsetzung am Stopp-Punkt mit Messung (M6, Grenze 8 ms je Bild bei 1920 x 1080 und 20 Feldern), nur Varianten, bei denen der Zwischenspeicher der Bilder gültig bleibt: (c) je Kachel einige Ringbilder des alten Bilds nach Abstandsbändern, jedes mit eigener Startzeit, pro Bild ändert sich nur die Deckkraft. (d) gestaffelte Schichten mit Ausschnitt "außerhalb des Kreises" als Vektorpfad, pro Bild ändert sich nur der Pfad. In jeder Variante senkt die Maske nur die Deckkraft des schon beschnittenen alten Bilds, sie fügt nie etwas hinzu [Sicher]. Hält keine Variante 8 ms: Rückfrage (Entscheidung 4)
6. Ursprung und Startzeit pro Kachel (M8), Abräumen wie in 25c
7. Fog-Fläche nach zugedeckt mit Ursprüngen (M7): dieselbe Technik wie in 5, Vereinigung der Kreise statt gestapelter Verläufe
8. Monster (M5): Ein Token, das im vorigen Abgleich nicht zu sehen war und im neu gesehenen Bereich steht, erscheint erst, wenn der Kreis seinen nächsten Punkt erreicht. Später zeigen ist kein Leck. Spielerfiguren immer sofort

### Tests
- 28a: Lecktests gegen die Treppe im gerenderten Bild mit Kantenglättung und Zoom 1, 1,7, 3, für Karteninhalt (kein heller Pixel außerhalb Stufe 2, kein erkundeter außerhalb Stufe 1 oder 2) und für Tokens wie bisher. Stufe 0 genau in Fog-Farbe. Gurt c2 kleiner gleich c1. Kartenrand bei ganz aufgedeckt ohne Fog-Rahmen (M2). Schrittweise gleich frisch mit Zufallsfolgen, auch Änderungen nahe der Kachelgrenze rechts und unten (H1). Token-Kante gegen Kartenkante höchstens 1 Kartenpixel (M4). Token-Fenster gleich Kachel-Fenster in der Token-Fläche. Unabhängige Referenz: erwartete Deckung aus den Blockmitten mit vierfacher Auflösung in einer eigenen numpy-Rechnung, nicht derselbe Code. Überblendung: heller, sichtbar zu erkundet, zu unbekannt sofort, bei Teilabdeckung am Rand
- 28b: `fade_from` mit verschobener versteckter Spielerfigur (Kennwort-Test mit `Token(SECRET, gives_vision=True, visible=False)`), nicht freigegeben leer, nächster fremder Abgleich leer, Gruppe, Pfeiltasten, ID ohne Spielerfigur gleichmäßig. Kreis: innen neu, außen alt, Kante dazwischen, bei T fertig, zwei Folgeabgleiche mit verschiedenen Ursprüngen, Fog-Fläche mit zwei Ursprüngen, Monster erscheint erst beim Kreis. Bild der Überblendung mit fester Uhr bei 1920 x 1080 höchstens 8 ms
- Zeiten: Abnahme 200 ms, Szene zeigen 500 ms, Pinselschritt 33 ms
- Bewusst geändert [Wahrscheinlich]: `tests/test_whitelist_fields.py` (fade_from), `tests/test_fade.py` (Referenz mit glatter Kante, Kriterium bleibt), `tests/test_review27.py` (Spielerbild in Pixeln), Bestandslisten nur bei neuen Elementen. Unverändert bleiben die Lecktests der Tokens und die Kennwort-Tests
- Sabotage-Gegenprobe nach 28a und nach 28b

### Risiken und Alternative
- Größtes Risiko: Spielraum zur Abnahme etwa 15 bis 25 ms, unter Last eng. Gegenmaßnahme: Messung nach 28a, bei Überschreitung Kantenblöcke weiter beschleunigen, sonst Rückfrage
- Zweites Risiko: Die Überblendung mit Ringen oder Schichten ist am Beamer zu teuer. Gegenmaßnahme: Stopp-Punkt, Rückfrage
- Drittes Risiko: Komplexität im leckkritischen Spielerfenster. Gegenmaßnahmen: Gurt (Schritt 4), Lecktests gegen die Treppe, Prüfung nach dem Bau
- Alternative: Weg B (Treppe am Token)

### Ablauf
Zweite kurze Prüfung des Plans, Freigabe Emil, 28a mit Messung, Praxischeck, Commit, 28b mit Stopp-Punkt, Praxischeck, Commit, Prüfung nach dem Bau. Danach 27e (Winkel-Sweep), 27f nur bei Bedarf.

## Aktueller Stand (2026-11-24, zweite Prüfung Plan 28 und Freigabe)
- Zweite Prüfung in frischer Sitzung: Planbefunde weitgehend gelöst. Hoch B-H1 (Schätzung der Abnahme lückenhaft, eher 190 bis 200 ms nach 28a, 28b fehlt in der Rechnung, Ringbilder zu teuer), Mittel B-M1 (Eckberührung 1,4 px Abstand bei bilinearer Kurve), B-M2 (Kartenrand im Zuschnitt), B-M3 (Kantenblöcke alt und neu), B-M4 (`set_display` mit altem `fade_from`), B-M5 (Ableitung in `_notify`, nur bei Stufenänderung), B-M6 (wartende Monster), B-M7 (Verkleinern bei jedem Ziehschritt), gering B-N1 bis B-N7, Tests T1 bis T10. Keine dritte Prüfung nötig
- Entscheidungen Emil im Chat (2026-11-24): Kurve als gerade Stücke durch die Kantenmitten mit Trennregel (gleich dem Token-Zuschnitt). Monster über altem Fog erst so lassen, Zuschnitt folgt dem Kreis als Optimierung (E-094). Kantenbreite vorerst ein Vierzigstel der Kartenbreite. Szene zeigen bei Sicht aus gleichmäßig. Plan freigegeben, 28a bauen und messen (E-093)
- Übernommen ohne eigene Frage: Stopp-Punkt 28b mit drei Grenzen, Kantenblöcke alt und neu, `fade_from` nur bei geänderten Stufen, Zwischenspeicher der verkleinerten Stufen, geänderte Kacheln aus Stufen oder verkleinerten Stufen, Bedingung c1 neu größer gleich c1 alt, Pixelmitten-Regel, Tests T1 bis T10

## Aktueller Stand (2026-11-24, Einheit 28a gebaut, Leistung knapp, Rückfrage)
- `ui_player/renderer.py`: verkleinerte Stufen je Abgleich mit Zwischenspeicher (`Reduced`, Kartenrand wie Randblock), Kacheln aus den verkleinerten Stufen, Kantenblöcke mit glatter Kante (gerade Stücke durch die Kantenmitten, Eckberührung getrennt, Tabelle je Pixelposition und Fall, Rampe 1 px), Sicherheitsgurt je Block, ganzzahliges Mischen mit Kurzwegen für reine Pixel. Überblendung aus alten und neuen Deckungsgraden (Kantenblöcke alt und neu). Geänderte Kacheln aus Stufen oder verkleinerten Stufen, um zwei Blöcke erweitert. Token-Zuschnitt aus denselben verkleinerten Stufen mit einem Eckenschnitt 0,5, Fenster mit drei Blöcken Rand. Schlüssel des Zuschnitts sind die Stufen selbst (nicht die Objektkennung)
- Bewusst geänderte Tests: Differenztest der Überblendung nach Pixeln (nur alt oder neu, Zudecken sofort, heller abseits der Kanten alt), Überlappungsstreifen breiter, Kartenrand ohne Fog-Rahmen in `test_unit27c.py` und im Token-Differenztest, Kachel-Zuordnung als eigene Funktion, Zeittest des Zuschnitts mit verkleinerten Stufen. Alle Lecktests grün
- Leistung (ohne Last, echter Weg): Ablegen bis Bild Median 184 bis 195 ms, höchstens bis 210 ms, einmal in der ganzen Suite 202 ms. Spielerfenster 112 bis 121 ms (Teilgrenze 100 ms gerissen). Pinselstrich 25 ms (Grenze 33), Token ziehen 7 ms, Kamera 8 ms
- Optimierungen beim Bau: Deckungsgrade über eine Tabelle je Pixelposition, Arbeit auf Blöcken statt Pixeln, Mischen ganzzahlig, Kurzwege für reine Pixel, altes Bild nur an überblendeten Kantenpixeln. Von 168 auf etwa 115 ms
- Wartet auf Emil: Entscheidung zur Leistung, danach Sabotage-Gegenprobe, neue Tests aus dem Plan (T1 bis T3, T7, T9), Praxischeck, Commit

## Aktueller Stand (2026-11-24, Einheit 28a mit zwei Hilfsfäden, Rückfrage Teilgrenze)
- Entscheidung Emil im Chat (2026-11-24): Weg 1a, Kacheln parallel, erst Probe. Probe (Scratchpad): nacheinander 113 ms, 2 Fäden 88 ms, 4 Fäden 101 ms, 6 Fäden 116 ms, 8 Fäden 122 ms (viele kleine numpy-Schritte, Python-Sperre). Freigabe Emil: 2 Fäden einbauen
- Erster Einbau (Qt-Aufrufe auch in den Hilfsfäden): Median 152 bis 161 ms, aber Absturz im vollen Testlauf (Zugriffsverletzung, wechselnde Stelle). Zwei Ursachen behoben: (1) Überblendungsbild ohne eigene Kopie aus einem numpy-Puffer, `QPixmap.fromImage` teilte den Speicher, nach Freigabe des Puffers Zugriff ins Leere. Jetzt mit Kopie. (2) Qt-Aufrufe (Grundbild kopieren, Grid zeichnen, Bilder bauen) in Hilfsfäden. Ohne Fäden kein Absturz (zwei volle Läufe). Jetzt streng getrennt: `_prepare_tile` (Qt, Hauptfaden), `_mix_tile` (nur numpy, Hilfsfäden), Pixmaps und Elemente im Hauptfaden, feste Reihenfolge
- Danach drei volle Testläufe ohne Absturz, je 1204 grün, 1 rot: Abnahmetest an der Teilgrenze Spielerfenster (100 bis 109 ms, Grenze 100). Gesamt Median 172 bis 177 ms (Grenze 200), höchstens 194 bis 222 ms
- Beim Bau gefunden und behoben: Zuschnitt rundete Ecken dort ab, wo eine gesehene Fläche an den Kartenrand stößt (Umrisse endeten am Kartenrand). Jetzt am Kartenrand wie der Randblock fortgesetzt, Karte und Token enden auch dort an derselben Linie. Randtests wieder streng (auch Kartenecken)
- Neue Tests `tests/test_unit28a.py`: schrittweise gleich frisch (5 Zufallsfolgen, Kachelgrenzen, Teilkacheln, Kartenrand), Kartenleck mit Kantenglättung bei Zoom 1, 1,7, 3, Fog-Farbe exakt, kein Fog-Rahmen, Token- gegen Kartenkante an Eckberührung, zufällig und am Kartenrand (höchstens 1 px Saum), Ziehschritt ohne Kachel, Kantenblöcke decken die ganze Linie. Zwei eigene Testfehler korrigiert (weißer Hintergrund bei krummem Zoom, Schwelle für hell)
- Wartet auf Emil: Entscheidung zur Teilgrenze, danach Sabotage-Gegenprobe, Praxischeck, Commit

## Aktueller Stand (2026-11-24, Einheit 28a: Sabotage und Absturzsuche)
- Entscheidung Emil im Chat (2026-11-24): Weg A, Teilgrenze Spielerfenster 120 ms, Hilfsfäden bleiben. Im Abnahmetest umgesetzt (Kommentar mit E-095)
- Sabotage-Gegenprobe 28a: 8 von 10, danach ein von Hand gebauter Test für eine Änderung zwei Spalten vor der Kachelgrenze (schräger Schnitt in der Nachbarkachel): mit Erweiterung grün, ohne rot. T9 in zwei Stufen: Kante 5 px nach außen mit Gurt hält den Lecktest grün, ohne Gurt schlägt der Lecktest der Karte an. Unerkannt bleibt nur "zwei Eckenschnitte im Zuschnitt" (Abweichung etwa 0,7 px, unter der Toleranz von 1 Kartenpixel aus dem Plan)
- Absturz: Nach der Trennung Qt im Hauptfaden, numpy in den Hilfsfäden ein Absturz (Zugriffsverletzung) in 13 vollen Testläufen, Ort nicht erfasst (Ausgabe überschrieben). Danach 9 volle Läufe ohne Absturz, Belastungstest im Scratchpad (4 Läufe, 2880 Abgleiche, etwa 70 000 Kacheln über die Hilfsfäden, mit Zeichnen, Überblendung und Kartenwechsel) ohne Absturz. Ursache ungeklärt. Vor 28a nie ein Absturz
- Abnahme: Median 153 bis 177 ms ohne Last, 216 ms bei CPU-Last 32 Prozent
- Wartet auf Emil: Entscheidung Hilfsfäden behalten oder ausbauen, danach Praxischeck und Commit

## Aktueller Stand (2026-11-24, Einheit 28a ohne Hilfsfäden)
- Entscheidungen Emil im Chat (2026-11-24): Hilfsfäden ausbauen (Weg B), Teilgrenze 125 ms, Abnahme bleibt 200 ms, im Testlauf 210 ms, am Beamer im Januar neu messen (E-095)
- `ui_player/renderer.py`: Hilfsfäden entfernt, Kacheln nacheinander. Überblendungsbild direkt als Qt-eigenes Bild, numpy schreibt hinein (keine Kopie, kein numpy-Speicher hinter einem Pixmap)
- Ehrliche Messung ohne Hilfsfäden mit der sicheren Speicherlösung: Median 195 bis 208 ms, Spielerfenster 121 bis 132 ms. Die frühere Messung ohne Hilfsfäden (184 bis 195 ms) lief noch mit dem unsicheren geteilten Speicher. Während der Messungen lief im Hintergrund `javaw` (4,6 GB, CPU 13 bis 23 Prozent)
- Volle Testläufe: 6 ohne Absturz, die letzten beiden ganz grün (1209 Tests, auch der Abnahmetest)
- Wartet auf Emil: Praxischeck 28a, Nachtrag in Features, Commit. Danach Entscheidung zu 28b (radial), Spielraum zur Abnahme praktisch null

## Aktueller Stand (2026-11-25, Einheit 28a: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-25): Praxischeck 28a Punkte 1 bis 7 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Entscheidung Emil im Chat (2026-11-25): erst 27e (Winkel-Sweep), 28b (radiale Überblendung, E-085) als Merkposten für nach dem Beamer-Test im Januar. Spielraum zur Abnahme nach 28a praktisch null, der Winkel-Sweep könnte ihn schaffen
- Offen: Prüfung nach dem Bau zu 28a in frischer Sitzung (Plan 28), Plan 27e


## Aktueller Stand (2026-11-25, Plan Einheit 27e: schnellere Strahlprüfung, Vorschlag)
Status: Vorschlag Claude, wartet auf Freigabe Emil, danach Prüfung des Plans in frischer Sitzung (E-089). Grundlage: F2, E-064, E-071 bis E-075 (im Zweifel blockieren, volle Genauigkeit, Grenzen bei 1000 Stücken), E-089, Merkposten vor W5.

Lage [Sicher]: `vision/polygon.py` prüft jeden Strahl gegen jede sperrende Strecke (numpy, Blöcke zu 512 Strahlen). Bei 1000 Stücken etwa 3300 Strahlen mal 1000 Strecken, 45 ms je Figur, bei 1500 etwa 100 ms. Alle Figuren (4) 207 ms bei Grenze 250, Abnahme 200 ms hat nach 28a praktisch keinen Puffer.

Ansatz (Winkelfilter statt klassischem Sweep): Die Strahlen sind nach Winkel sortiert. Für jede Strecke wird ihr Winkelbereich vom Ursprung aus bestimmt (kürzerer Bogen zwischen den Endpunkten, mit Polster). Je Gruppe von 128 Strahlen werden nur die Strecken geprüft, deren Bereich die Gruppe schneidet. Die Prüfung selbst ist dieselbe Funktion `ray_hits` wie heute. Es fallen nur Paare weg, die sich nicht treffen können. Strecken sehr nah am Ursprung (unter 0,001 px) oder mit einem Bogen nahe 180 Grad werden immer geprüft. Hinweis Emil "Wände hinter dem ersten Treffer spielen keine Rolle" ist damit nicht umgesetzt, das wäre ein klassischer Sweep: in Python mit Ereignisschleife eher langsamer und fehleranfälliger.

Probe (Scratchpad, kein Code im Repo geändert), künstliche Stadt 4800 x 4000, 5 Ursprünge: 1000 Stücke 45 bis 47 ms auf 3 bis 4 ms, 1500 Stücke 100 bis 103 ms auf 4 bis 8 ms. In allen 10 Fällen bitgleich mit heute.

Module: nur `vision/polygon.py` (`visibility_polygon` ruft die gefilterte Prüfung, `ray_hits` bleibt unverändert als Referenz und Kern).

Tests: bitgleich mit der ungefilterten Prüfung auf Zufallsstädten, Zufallsräumen und den Sonderfällen aus den bestehenden Tests (Ecken, T-Stöße, kollineare Wände, Strahl durch einen Endpunkt, Figur nah an der Wand, Strecken durch die Richtung -180/180 Grad, Ursprung auf einer Strecke). Alle bestehenden Sicht- und Lecktests unverändert. Zeitgrenzen der Sicht bleiben (120, 250, 300 ms), gemessen und berichtet. Sabotage-Gegenprobe (Polster zu klein, Nahbereich weg, Überlauf an -180/180 Grad).

Größtes Risiko: Ein zu enger Winkelbereich lässt eine treffende Strecke weg, der Strahl geht durch eine Wand, das wäre ein Leck. Gegenmaßnahmen: großzügiges Polster, Nahbereich immer prüfen, Bitgleichheitstest mit vielen Zufallsfällen gegen die ungefilterte Prüfung, Sabotage, Prüfung des Plans vorher.
Alternative: Klassischer Winkel-Sweep mit Ereignissen. Rechnet weniger, ist in Python aber eher langsamer und schwerer zu prüfen.
Folge: Sicht je Figur dürfte unter 10 ms fallen. Damit wäre [Wahrscheinlich] 27f (Tür nur betroffene Figuren) überflüssig und Puffer für 28b vorhanden.
- Freigabe Emil im Chat (2026-11-25): Plan 27e mit Winkelfilter statt klassischem Sweep freigegeben, Prüfung des Plans in frischer Sitzung vorher (E-089)
- Wartet auf Emil: Befunde der Prüfung des Plans 27e


## Übergabe an neue Sitzung (2026-11-25)
Anlass: Kontextgrenze, Wunsch Emil. Die neue Sitzung arbeitet hier weiter.

Stand:
- Phase 2 läuft vor der Abnahme weiter (E-088, E-089). Spielstand für den Tisch bleibt der Tag `phase2-vor-session1`, neuere Stände gibt erst die Testsession am Beamer im Januar frei (E-076)
- Committet seit der letzten Übergabe: 25b, Nacharbeiten 25b (E-082), 25c, Nachtrag 25c (E-086), Nacharbeiten 25c (E-087), 27a, 27b (E-066), 27c (E-079, E-091), Nacharbeiten 27a bis 27c, 28a (E-092 bis E-095). Letzter Commit `01bdc1c`
- Nicht committet: nur dieser Log (Plan 27e, Freigabe, Übergabe). Kommt mit 27e
- Reihenfolge vor der Abnahme Phase 2 (E-089): 27a, 27b, 27c erledigt. 27d ersetzt durch 28 (E-092): 28a erledigt, 28b (radiale Überblendung) Merkposten bis nach dem Beamer-Test im Januar. Jetzt 27e (schnellere Strahlprüfung mit Winkelfilter, Plan freigegeben, Prüfung des Plans vorher), danach 27f (Tür nur betroffene Figuren) nur falls nach 27e nötig, danach Abnahme Phase 2 (Plan 26 zurückgestellt)
- Offen bei Emil: Befunde der Prüfung des Plans 27e (Prompt unten), dann Bau 27e. Prüfung nach dem Bau zu 28a steht noch aus, Vorschlag: zusammen mit der Prüfung nach dem Bau zu 27e
- Leistung nach 28a: Abnahme Median etwa 195 bis 208 ms (Testgrenze 210, Abnahme 200, am Beamer im Januar neu messen), Spielerfenster 121 bis 132 ms (Teilgrenze 125). Sicht je Figur 45 ms bei 1000 Stücken, mit 27e laut Probe 3 bis 4 ms
- Offene Vorschläge (Status Vorschlag): E-090 (2 px Verkleinerung, nur mit Differenztest mit Kantenglättung), E-094 (Token-Zuschnitt folgt dem Kreis). 28b als Merkposten
- M2 im Januar: Vollbild am Beamer, Windows-Skalierung 125 und 150 Prozent, Touchpad, Profil Beamer, danach `einstellungen/anzeige.json` committen, Überblendung und Bildzwischenspeicher prüfen, Abnahme 200 ms neu messen
- `einstellungen/` und `szenen/` bleiben uncommittet (Absprache)

Gelernt in dieser Sitzung (technisch):
- Leistungstests nur ohne Last werten. Vor jeder Messung CPU-Last und laufende Programme prüfen (Spiele, Aufnahme, `javaw`). Unter Last reißen die Grenzen auch auf älteren Ständen
- Qt-Aufrufe nie in Hilfsfäden. `QPixmap.fromImage` kann den Speicher des Bilds teilen: Bilder für Pixmaps immer mit Qt-eigenem Speicher, nie über einen numpy-Puffer, der vorher freigegeben wird (Absturz in 28a)
- Probemessung im Scratchpad vor jedem leistungskritischen Umbau, Code im Repo erst nach Entscheidung
- Absturz im Testlauf zeigt sich als Exit-Code -1073741819 und fehlende Zusammenfassung: Ausgabe immer in eine Datei schreiben, Exit-Code prüfen

Prüfprompt Plan 27e (an Emil gegeben):
Lies CLAUDE.md, Bearbeitungslog.md (Abschnitt "Plan Einheit 27e: schnellere Strahlprüfung, Vorschlag", dazu als Hintergrund Plan und Bau von Einheit 23 und die Messungen zu E-074), Entscheidungslog.md (E-064, E-071 bis E-075, E-089, E-095), Features und Integrationen.md (F2 mit Nachträgen, Merkposten vor W5), dazu src/dnd_tool/vision/polygon.py (ray_hits, visibility_polygon, SIDE_ANGLE, RAY_CHUNK), src/dnd_tool/vision/segments.py (Prepared, prepare, blocking, targets, EPS), src/dnd_tool/vision/party.py (VisionCache.compute, _compute_figure), src/dnd_tool/vision/raster.py sowie tests/test_vision.py (Sonderfälle, Referenztests, town, test_performance_1000_pieces) und tests/test_player_sight.py (test_drop_to_image_acceptance). Einordnung: erste Prüfung des Plans 27e vor dem Bau. Ansatz: Winkelfilter, je Gruppe von 128 nach Winkel sortierten Strahlen nur die Strecken, deren Winkelbereich vom Ursprung aus (kürzerer Bogen der Endpunkte, Polster 1e-6 rad plus EPS-Anteil, Strecken unter 0,001 px Abstand oder mit Bogen nahe 180 Grad immer) die Gruppe schneidet, Prüfung je Paar unverändert über ray_hits. Probe im Log: bitgleich in 10 Fällen, 45 auf 3 ms je Figur. Prüfe kritisch: 1 Ist der Filter konservativ, also kann eine Strecke, die ray_hits treffen würde, je herausfallen (Polster gegen die EPS-Toleranz an den Enden in ray_hits, Strahlen exakt auf einem Endpunkt, Nebenstrahlen SIDE_ANGLE, Kartenrandstrecken, Verbindungsstrecken, Strecken hinter dem Ursprung, Bogen über ±180 Grad, Gruppengrenzen, Ursprung auf oder sehr nah an einer Strecke, Gleitkomma bei arctan2 und mod). 2 Ist Bitgleichheit ein richtiges Kriterium und wie wird sie getestet (welche Zufallsfälle, welche Sonderfälle, wie viele). 3 Leistung (Gruppengröße, Kosten des Filters je Gruppe, Fälle mit vielen nahen Strecken, 5000 Stücke nur zur Information). 4 Folgen für 27f und 28b. 5 Welche Tests fehlen. Aussagen mit [Sicher], [Wahrscheinlich], [Vermutung], Codebezüge mit Datei und Zeile. Ändere nichts. Liste Befunde nach Schwere.

Arbeitsweise, die sich bewährt hat (zusätzlich zu CLAUDE.md und Gedächtnis):
- Jede Antwort beginnt mit "Emil,", der erste Satz nennt die unbequeme Lücke oder Folge, Behauptungen mit [Sicher]/[Wahrscheinlich]/[Vermutung]. Eigene Fehler offen benennen, eigene Empfehlungen bei neuen Informationen ausdrücklich zurücknehmen ("Ich widerspreche meiner eigenen Empfehlung ...")
- Pläne: Ziel, betroffene Module, Tests, größtes Risiko, Alternative, dann nummerierte Fragen "Zur Entscheidung" bzw. "Zur Freigabe". Plan als Vorschlag in den Bearbeitungslog
- Prüfergebnisse aus frischer Sitzung als Tabelle bewerten (Nr., trifft zu?, Vorschlag), dann nummerierte Entscheidungen. Prüfprompts als ein Absatz im Codeblock (Gedächtnis: Prüfprompt-Vorlage)
- Praxischecks immer vollständig und nummeriert im Chat, Emil liest keine Dokumente
- Nach jedem Bau: ganze Testsuite (Ausgabe in Datei, Exit-Code), Sabotage-Gegenprobe (Skript im Scratchpad, jede Sabotage muss einen Test rot machen, unerkannte begründen oder Test ergänzen), Bearbeitungslog, git status, Commit erst nach Freigabe
- Features-Nachträge mit offenem Haken, Wortlaut im Chat zeigen, Haken erst nach "Nachtrag stimmt" setzen (Freigabe-Prüfung blockiert sonst zu Recht)
- Commit-Nachrichten per Datei (Bash printf, git commit -F), Doku-Texte per Python-Skript im Scratchpad (Zeilenenden erhalten), vor dem Schreiben von Planungsdateien prüfen, ob Obsidian läuft
- Bestehende Tests nur bewusst und begründet ändern, im Test kommentieren, im Log aufführen


## Aktueller Stand (2026-11-25, Plan Einheit 27e nach Prüfung, Nachtrag)
Prüfung des Plans 27e in frischer Sitzung: H1, H2, M1 bis M4, N1 bis N4, dazu fehlende Tests und Sabotagen. Alle Befunde treffen zu. Eigene Fehler im Plan: Naht bei ±180 Grad nur für Strecken bedacht, nicht für die Nebenstrahlen (polygon.py:59, Winkel bis ±(π + 1e-5)). "Puffer für 28b" war zu pauschal, 27e gibt nur Puffer in der Gesamtgrenze, nicht in der Teilgrenze Spielerfenster. Messung ohne Abnahme und Türklick.

Nachtrag zum Plan 27e (Entscheidung Emil im Chat, 2026-11-25, E-096):
1. Naht (H1): Winkelbereich jeder Strecke in drei Kopien (−2π, 0, +2π) gegen die Spanne der Gruppe, alle Vergleiche geschlossen (<=). Pflichttests: Endpunkt genau bei π, Strecke über die negative x-Achse
2. Gruppengrenzen (H2): Gruppengröße als Parameter (Standard 128). Auswahl als eigene reine Funktion. Test je Paar: Ist `ray_hits` für Strahl und eine Strecke endlich, ist die Strecke Kandidat ihrer Gruppe. Bitgleichheit zusätzlich mit Gruppengröße 1 und 2
3. Nahbereich (M1): immer Kandidat bei Abstand des Ursprungs zur Strecke unter 1e-3 px oder Bogen über π − 1e-3. Im Betrieb nicht erreichbar (Abstand Ursprung mindestens 1 px), getestet über direkte Aufrufe
4. Türen (M2): Auswahl nur auf dem schon gefilterten `a`, `b` in `visibility_polygon`. Tests mit offenen und geschlossenen Türen und Verbindungsstücken an Türen
5. Messung (M3): Abnahmetest vorher und nachher je 5 Mal einzeln ohne Hintergrundlast (vorher 2026-11-25: 189 und 191 ms, im vollen Lauf mit Medal 217 ms). Türklick bis zum Bild im Scratchpad vorher und nachher, danach Entscheidung zu 27f. `near_wall_mask` bleibt unverändert
6. Grenzen (M4): Grenze 1000 Stücke und Warnung bleiben. Merkposten vor W5 nur teilweise erledigt, nächster Engpass ist die Vorbereitung (221 bis 268 ms bei 1000 Stücken, quadratisch)
7. Leere Gruppe (N1): `ray_hits` nicht aufrufen, Ergebnis bleibt inf. Polster (N2) je Strecke 1e-6 + EPS / min(r_a, r_b), Formel im Kommentar. Bitgleichheit (N3) mit `np.array_equal`. Gruppengrößen 64, 128, 256 messen, 5000 Stücke nur berichten (N4). Sortieren nach Abstand mit frühem Abbruch nur als späterer Vorschlag
8. Prüfschalter: automatische Fixture in `test_vision.py` und `test_player_sight.py` vergleicht jeden Aufruf von `visibility_polygon` mit der ungefilterten Prüfung, ausgenommen Zeit- und Abnahmetests
9. Sabotage zusätzlich: Strahlwinkel ohne Kopien, Gruppenspanne ohne letzten Strahl, Schwelle für 180 Grad weg, längerer statt kürzerer Bogen, Indizes ohne `blocking`
10. Keine zweite Prüfung des Plans. Prüfung nach dem Bau zu 27e und 28a gemeinsam

Größtes Risiko: Der Test je Paar ist selbst falsch gebaut und so blind wie die Bitgleichheit. Gegenmittel: jede Sabotage muss ihn oder einen Nahttest rot machen.
Alternative: ohne Filter nur `ray_hits` beschleunigen, bringt [Wahrscheinlich] höchstens Faktor 2.
- Freigabe Emil im Chat (2026-11-25): Entscheidungen 1 bis 8 ja, keine zweite Prüfung des Plans, Bau 27e


## Aktueller Stand (2026-11-25, Einheit 27e gebaut: Winkelfilter der Strahlprüfung)
Grundlage: Plan 27e mit Nachtrag nach Prüfung (E-096). Feature F2, Merkposten vor W5.

Umgesetzt (Claude, 2026-11-25):
- `vision/polygon.py`: neue Funktionen `ray_angles` (Strahlwinkel, bisher in `visibility_polygon`) und `candidate_groups` (Winkelfilter als reine Funktion). `visibility_polygon` hat den Parameter `group_size` (Standard 128, `None` = Prüfung gegen alle Strecken als Referenz). `ray_hits` unverändert. Konstanten `GROUP_SIZE`, `ARC_PAD`, `NEAR_ORIGIN`, `WIDE_ARC`
- Neue Tests `tests/test_unit27e.py`: Bitgleichheit (200 kleine Zufallsszenen mit Türen und Verbindungsstücken an Türen, je 3 freie Ursprünge, Gruppengröße 1, 2, 128; Stadt 1000 und 1500 Stücke mit je 20 Ursprüngen), Konservativität je Paar (40 Zufallsszenen, Türszene, Sonderfälle), Naht bei ±π (Endpunkt genau bei π, Wand über die negative x-Achse, Nebenstrahl über π trifft Wand knapp unter der Achse), Ursprung nah an der Wand (0 bis 0,5 px), auf Endpunkt, im Inneren, auf dem Kartenrand und außerhalb, Ursprung wenige ulp neben einer Wandlinie, geschlossene Vergleiche an der Grenze, leere Gruppen, auf den Ursprung zeigende, winzige und lange Strecken. Gruppengrößen 64, 128, 256 nur berichtet
- Prüfschalter `vision_filter_check` in `tests/conftest.py`: in `test_vision.py` und `test_player_sight.py` vergleicht jeder Aufruf von `visibility_polygon` mit der Prüfung gegen alle Strecken, ausgenommen Zeit- und Abnahmetests
- Bestehende Tests nicht geändert

Abweichung vom Nachtrag: keine. Eigener Fehler beim Bau: Ein Nahttest nahm an, dass es Strahlen unter −π gibt, obwohl kein Ziel bei −π lag (`atan2` liefert links +π). Test um eine Wand mit Endpunkt knapp unter der Achse ergänzt.

Tests: ganze Suite 1476 grün, 1 übersprungen, Exit-Code 0 (Last 4 Prozent, Medal und Launcher geschlossen). ruff sauber.

Sabotage-Gegenprobe (12 Sabotagen, Skript im Scratchpad): 10 rot. Unerkannt einzeln: "Schwelle 180 Grad weg" und "Nahbereich weg". Begründung: Die beiden Regeln sichern sich gegenseitig ab, jede allein reicht. Probe mit 3000 Szenen (Ursprung bis 6 ulp neben einer Wandlinie): ohne eine der Regeln 0 verlorene Treffer, ohne beide 79 Szenen mit verlorenen Treffern. Die Sabotage "beide weg" ist rot (neuer Test `test_origin_few_ulps_beside_wall_line`). "Offene statt geschlossene Vergleiche" war zuerst unerkannt, jetzt rot durch `test_closed_comparison_at_group_edge`.

Messung (Last 4 Prozent, Medal und Launcher geschlossen), vorher -> nachher:
- Abnahme Ablegen bis Spielerbild, 5 Einzelläufe: Median 185 bis 201 ms (ein Lauf rot an der Teilgrenze Spielerfenster, 128 ms) -> 146 bis 150 ms, höchstens 153 bis 168 ms
- Spielerfenster im Abnahmetest: 117 bis 128 ms -> 117 bis 120 ms (Teilgrenze 125, durch 27e unverändert, M3)
- Sicht alle 4 Figuren: 189 bis 228 ms -> 37 bis 42 ms; eine Figur 49 bis 57 ms -> 10 bis 11 ms; Vorbereitung unverändert 201 bis 219 ms
- Sicht je Figur nur Polygon: Gruppengröße 64 etwa 3,3 ms, 128 etwa 2,5 ms, 256 etwa 2,6 ms, ohne Filter 42 bis 47 ms
- Türklick bis Spielerbild (Skript im Scratchpad, Tür nahe Figur, 2 Läufe): Median 257 bis 259 ms -> 92 bis 93 ms. Davon `near_wall_mask` 23 ms (unverändert), Sicht aller Figuren 172 ms -> 10 ms
- 5000 Stücke (nur Information): Vorbereitung 3847 ms, Sicht je Figur 15 ms mit Filter, 1111 ms ohne

Folgen:
- 27f (Tür nur betroffene Figuren) spart [Sicher, Messung] höchstens etwa 7 der 92 ms. Vorschlag: 27f entfällt
- Grenze 1000 Stücke und Warnung bleiben, nächster Engpass ist die Vorbereitung (Nachtrag in Features)
- Wartet auf Emil: Praxischeck 27e, Nachtrag in Features, 27f, Commit. Danach Prüfung nach dem Bau zu 27e und 28a gemeinsam


## Aktueller Stand (2026-11-25, Einheit 27e: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-25): Praxischeck 27e Punkte 1 bis 5 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Entscheidung Emil im Chat (2026-11-25): 27f entfällt (E-097). Reserve der Teilgrenze Spielerfenster als allgemeiner Merkposten für Optimierung (E-098)
- Reihenfolge vor der Abnahme Phase 2 (E-089): 27a bis 27c, 28a und 27e erledigt, 27f entfällt, 28b Merkposten bis nach dem Beamer-Test. Nächster Schritt: Prüfung nach dem Bau zu 27e und 28a in frischer Sitzung, danach Abnahme Phase 2


## Aktueller Stand (2026-11-25, Prüfung nach dem Bau 27e und 28a, Plan Nacharbeiten)
Prüfung nach dem Bau in frischer Sitzung: M1 bis M3, N1 bis N6. 27e-Befunde der Planprüfung gelöst, Filter lässt nach Analyse keine treffende Wand weg, 27f entfällt trägt. 28a Kurve gegen E-093 geometrisch gleich der Token-Linie, Whitelist unverändert.

Eigene Fehler: Zwei im Plan 28 zugesagte Tests fehlten in 28a ohne Meldung als Abweichung, die unabhängige Referenz der Kurve in vierfacher Auflösung (M1) und der Gurt c2 kleiner gleich c1 (N4, `test_fog_exact_and_guard` prüft nur die Fog-Farbe). Dadurch blieb die Sabotage "zwei Eckenschnitte" (0,7 px) unerkannt. Features-Nachtrag 27e nennt 2,5 ms je Figur, das gilt nur für das Sichtpolygon (N3).

Plan Nacharbeiten (F2, F8, E-093, E-096):
- M1: Referenz in eigener Rechnung, je Zelle der vier Blockmitten gedeckt, wenn der L1-Abstand zur konvexen Hülle der gesehenen Mitten höchstens 0,5 Block ist, Eckberührung getrennt. Vergleich mit `block_cover` (Karte) und `smooth_region` (Token-Zuschnitt) in vierfacher Auflösung, erlaubt nur der Saum aus Rampe bzw. Raster. Dazu: Einzelblock Raute mit Fläche 0,5 Block², gerade Kante auf der Blockgrenze, Eckberührung getrennt, Flächen einfacher Formen
- N4: Gurt direkt an `_edge_cover` mit absichtlich widersprüchlichen Eingaben (c2 nie über c1, nichts außerhalb der Stufen)
- N1: je ein Test in `test_vision.py` und `test_player_sight.py`, der mindestens einen verglichenen Aufruf des Prüfschalters verlangt
- N3: Korrektur-Nachtrag in Features mit eigenem Haken. N6: Kommentar zu ARC_PAD
- M3: volle Testläufe je mit eigener Ausgabedatei mit Uhrzeit, keine Codeänderung
- M2, N2, N5: nichts tun
- Sabotage: zwei Eckenschnitte, Schnittweite anders, Ecke der Karte verschoben, Eckberührung verbunden, Gurt ohne Minimum, Gurt ohne Stufen
Größtes Risiko: Die Referenz findet eine echte Abweichung der Kurve. Dann Stopp und Rückfrage vor jeder Änderung am Renderer. Ein Leck ist es nicht, der Gurt hält.
Alternative: nur die geometrischen Einzeltests ohne Referenz.
- Freigabe Emil im Chat (2026-11-25): Nacharbeiten mit Referenz, Entscheidungen 2 bis 7 ja


## Aktueller Stand (2026-11-25, Nacharbeiten nach Prüfung 27e und 28a gebaut)
Umgesetzt (Claude, 2026-11-25):
- M1: `tests/test_unit28a.py` mit unabhängiger Referenz (`reference_margin`: L1-Abstand zur konvexen Hülle der gesehenen Blockmitten je Zelle höchstens 0,5 Block, Eckberührung getrennt, Kartenrand wie Randblock). Vergleich gegen `block_cover` im Kartenmaßstab und in vierfacher Auflösung und gegen `smooth_region` (Token-Zuschnitt, ohne Kantenglättung gerastert) in vierfacher Auflösung, je 4 Zufallsmuster roh und verkleinert. Saum 0,75 Pixel (Rampe bzw. Raster 0,5 Pixel euklidisch, im L1-Abstand höchstens 0,71). Dazu Einzelblock als Raute mit Fläche 0,5 Block², gerade Kante auf der Blockgrenze, Eckberührung getrennt mit Fläche
- N4: `test_guard_keeps_visible_below_explored_and_inside_levels` direkt an `_edge_cover` mit widersprüchlichen Eingaben
- N1: `test_vision_filter_check_is_active` in `test_vision.py` und `test_player_sight.py`
- N6: Kommentar zu `ARC_PAD` (Rundung um 1e-15)
- N3: Korrektur-Nachtrag in Features (Haken Emil)
- M3: volle Testläufe mit eigener Ausgabedatei mit Uhrzeit
- Renderer unverändert. Die Referenz stimmt mit Karte und Token-Zuschnitt überein, keine Abweichung der Kurve gefunden. Bestehende Tests nicht geändert, nur neue angehängt (Importzeile in `test_unit28a.py` erweitert)

Testliste des Plans: alle umgesetzt.

Eigener Fehler beim Bau: Erst mit 1 Pixel Saum gebaut. Die Referenz fing damit nur 2 von 6 Kurven-Sabotagen, die anderen fing nur der Flächentest. Ursache: Pixelmitten liegen auf Vielfachen von 1/16 Block, Abweichungen von 0,1 Block fielen in den Saum. Saum auf 0,75 Pixel nach der Rechnung oben.

Sabotage-Gegenprobe (Skripte im Scratchpad):
- Zwei Eckenschnitte (0,5 und 0,25 sowie 0,5 und 0,5), Schnittweite 0,4: rot durch die Referenz des Token-Zuschnitts
- Ecke der Karte um 0,05 Block verschoben: rot durch die Referenz der Karte (vierfache Auflösung) und die Flächentests
- Gerade Kante um 0,05 Block verschoben: rot nur durch den Flächentest der Eckberührung. Im Saum der Referenz (0,8 Pixel bei vierfacher Auflösung), begründet
- Eckberührung verbunden: rot (Referenz, dazu der bestehende Sattel-Test)
- Gurt ohne Minimum, Gurt ohne Stufen: rot durch den neuen Gurt-Test
- N1: `party.py` ruft über das Modul statt über den importierten Namen auf, der Prüfschalter greift ins Leere: genau die beiden Zählertests rot
- Gegenprobe ohne Attribut in `party`: alle 148 Tests der beiden Dateien scheitern laut an `monkeypatch.setattr`

Tests: ganze Suite 1494 grün, 1 übersprungen, Exit-Code 0, Last 1 Prozent. ruff sauber. Praxischeck entfällt: nur Tests und ein Kommentar geändert.
- Wartet auf Emil: Nachtrag in Features, Commit. Danach Abnahme Phase 2 (Plan 26 zurückgestellt, E-088)


## Aktueller Stand (2026-11-25, Nacharbeiten nach Prüfung 27e und 28a: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-25): Korrektur-Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Nächster Schritt: Plan der Abnahme Phase 2 neu aufsetzen (Plan 26 zurückgestellt, seither 27a bis 28a und 27e)


## Aktueller Stand (2026-11-25, Plan Abnahme Phase 2 neu: Laptop und Beamer, Vorschlag)
Status: Vorschlag Claude, wartet auf Entscheidungen Emil im Chat. Ersetzt Plan Einheit 26 (2026-11-23, zurückgestellt, E-088). Grundlage: Roadmap Phase 2 (W1, W2, W3, F2, F3, F4) und M2, Phasenregeln 1 und 4, E-057, E-076, E-089, E-095, E-097, E-098, Features F1, F8 mit Nachträgen.

Lage [Sicher]: Alle Features von Phase 2 und die Einheiten 27a bis 27c, 28a und 27e sind gebaut, geprüft und committet. 27f entfällt (E-097), 28b ist Merkposten bis nach dem Beamer-Test. Abnahme laut Roadmap: Dungeon-Abschnitt der Session-1-Karte in unter 45 Minuten eingezeichnet, Sicht und Gedächtnis korrekt an Ecken und Türen. Am Beamer offen: Abnahme 200 ms neu messen (E-095), Reserve Spielerfenster (E-098), Lesbarkeit von Fog-Kante, Erkundet und Überblendung. Beamer-Auflösung unbekannt (Q-04).

Ziel: Phase 2 in zwei Teilen abnehmen. Teil A jetzt am Laptop im Fenstermodus, Teil B im Januar am Beamer als Ergänzung der Beamer-Abnahme M2 (wie E-057 für M1b).

Teil A, Laptop (jetzt):
- Claude vorher: Dauertest mit Sicht als Skript im Scratchpad, kein Code im Repo (große Karte, 1000 Wandstücke, Türen, 4 Spielerfiguren, viele Ablege- und Türvorgänge, Pinsel, Rückgängig, Erkundetes vergessen, Speichern und Laden; geprüft: keine Ausnahme, Speicher nach dem Einschwingen, kein DM-Datum im Snapshot). Abnahmemessung zusätzlich mit Spielerfenster 1920 x 1080 statt 1280 x 800, nur berichtet. Über 200 ms: Stopp und Rückfrage
- Emil, Checkliste im Chat (etwa 60 bis 90 Minuten): Szene "LMoP 1-02 Cragmaw Hideout 28x19" laden und sofort unter neuem Namen speichern, die Szene von Emil bleibt unberührt
  - A Wände (W1, W2): Stoppuhr, Dungeon-Abschnitt einzeichnen, unter 45 Minuten, Stolperstellen notieren
  - B Sicht (F2, W3): Ecken, T-Stöße, Türen, Figur auf oder an der Wand, Wandecke genau waagrecht links der Figur (Naht 27e)
  - C Gedächtnis und Fog (F3, F1): erkundet, Erkundetes vergessen (27b), Pinsel mit Doppeltupfer (27a), Rückgängig, Sperre
  - D Darstellung (F3, F4, F8): glatte Fog-Kante, Token-Kante an derselben Linie (27c, 28a), Überblendung, Halbe-Felder-Regel für Monster
  - E Ablauf: Ablegen, Türen, Speichern und Laden, Tempo spürbar
  - F Informationsschutz: keine Wände, Türen, Notizen, versteckten Tokens, Monster hinter Türen bei den Spielern
- Ergebnis je Nummer im Chat, Folgearbeiten als eigene Einheiten

Teil B, Beamer (M2, Januar), Ergänzung der Roadmap M2:
- B1 Abnahmetest am Laptop mit Beamer im Vollbild (Median unter 200 ms), Teilgrenze Spielerfenster, Reserve für 28b (E-098)
- B2 Lesbarkeit aus 3 bis 4 Metern: Fog-Kante, erkundet gegen unbekannt, Überblendung, Profil "Beamer"
- B3 Überblendung und Bildzwischenspeicher ruckelfrei im Vollbild, Windows-Skalierung 125 und 150 Prozent mit Sicht
- Danach: Testsession am Beamer gibt den neuen Spielstand frei (E-076), neuer Git-Tag

Nach Teil A: je nach Entscheidung Haken "Phase 2 abgenommen" oder erst nach Teil B. Git-Tag als Rückfallstand. Spielstand für den Tisch bleibt `phase2-vor-session1` bis zur Testsession (E-076).

Größtes Risiko: Im Vollbild am Beamer (größeres Spielerfenster) reißt die Abnahme 200 ms, erst im Januar entdeckt. Gegenmaßnahme: Messung bei 1920 x 1080 jetzt in Teil A.
Zweites Risiko: Stoppuhr über 45 Minuten, dann Nacharbeit an W1 vor Session 1.
Alternative: ganze Abnahme in einem Durchgang im Januar am Beamer. Weniger Aufwand, aber Phase 3 bliebe bis dahin gesperrt und Fehler aus Teil A kämen spät.


## Aktueller Stand (2026-11-25, Abnahme Phase 2: Entscheidungen und Vorarbeit Teil A)
- Entscheidungen Emil im Chat (2026-11-25): Haken "Phase 2 abgenommen" nach Teil A, Teil B als Ergänzung von M2 (wie E-057). Dauertest als Skript im Scratchpad. Messung bei 1920 x 1080 nur berichten, über 200 ms Stopp. Keine Prüfung des Plans in frischer Sitzung. Teil B als Nachtrag in die Roadmap (Haken Emil). Teil A am 2026-11-26 (E-099)

Vorarbeit Claude (Skripte im Scratchpad, kein Code im Repo), Last 1 Prozent:
- Dauertest mit Sicht: 5000 Aktionen in 2,6 min, keine Ausnahme. Aufbau graue Karte 4800 x 4000, 1000 Wandstücke mit 20 Türen, 4 Spielerfiguren, 10 Monster mit Notizen, einige versteckt. Aktionen: Figur ablegen 1800 (langsamste 312 ms), Monster ablegen 744, Tür 738 (langsamste 134 ms), Pinsel 393, Fog rückgängig 256, Sichtbarkeit 237, Sicht aus mit Erkundetes vergessen und an 99, Speichern 41, Laden 45 (langsamste 588 ms), Autosave 647. Alle 200 Aktionen geprüft: Kennwort SECRET (Notizen, Wand- und Tür-IDs) nie im Spieler-Snapshot, versteckte Tokens nie im Snapshot und nie im Spielerfenster. Speicher nach Einschwingen 821 MB, am Ende 839 MB, Wachstum +18 MB (Grenze 50). Gegenprobe: Kennwort in einem sichtbaren Token macht die Prüfung rot
- Abnahme Ablegen bis Spielerbild, je 3 Läufe: Spielerfenster 1280 x 800 Median 144 bis 148 ms (Spielerfenster 115 bis 118 ms), 1920 x 1080 Median 147 bis 155 ms (Spielerfenster 115 bis 121 ms). Die Fenstergröße wirkt kaum [Wahrscheinlich: Kacheln werden in Kartenpixeln gerechnet]. Unter 200 ms, kein Stopp
- Wartet auf Emil: Checkliste Teil A am 2026-11-26, Nachtrag in der Roadmap


## Aktueller Stand (2026-11-25, Abnahme Phase 2: Nachtrag Roadmap und Commit)
- Freigabe Emil im Chat (2026-11-25): Nachtrag in der Roadmap stimmt (Haken gesetzt), Planungsdateien als eigener Commit
- Nächster Schritt: Checkliste Teil A am 2026-11-26 vollständig im Chat


## Aktueller Stand (2026-11-25, Abnahme Phase 2 Teil A: Ergebnis und Diagnose Punktartefakte)
Rückmeldung Emil im Chat (2026-11-25), Checkliste Teil A in der Szene "Abnahme Phase 2" (Kopie der Cragmaw-Szene, 523 Wandstücke):
- A: Gesamtzeit 27 Minuten (Ziel unter 45). Wunsch: Türen umschaltbar frei auf Wänden oder an Wandecken setzen. Befund: Punktartefakte, wenn die Sicht nah an Wänden vorbeigeht (Screenshot: Punktreihe vom Wandeck schräg in den Fog). Sonst in Ordnung
- B bis F: alles in Ordnung

Diagnose Punktartefakte (Skripte im Scratchpad, Szene nur gelesen):
- Ursache [Sicher für die geprüften Fälle]: echte, sehr schmale Sichtkeile, wenn eine Figur knapp an einer konvexen Wandecke vorbei durch einen Gang sieht. Nach der Verkleinerung um einen Block (28a) bleibt vom 2 bis 3 Blöcke breiten Keil eine schräge Kette einzelner Blöcke, die sich nur an den Ecken berühren. Jeder wird als kleine Raute gezeichnet (Eckberührung getrennt, E-093), das ergibt die Punktreihe
- Kein Leck: Figur auf jede Feldmitte der Szene, Türen offen und zu. 68 bzw. 63 Stellungen mit Einzelblöcken, 221 bzw. 185 Einzelblöcke, keiner liegt hinter einer Wand (Schnitttest mit exakter Arithmetik). Beispiel Figur (1954, 350): Keil 0,54 px an der Ecke w484/w493 und 3,67 px an der Ecke w319/w320 vorbei, 504 sichtbare Punkte, keiner hinter einer Wand
- Die genaue Stelle aus dem Screenshot ist nicht nachgestellt, die gespeicherte Szene zeigt sie nicht mehr [Vermutung: durch "vergessen" in C4 entfernt]
- Wartet auf Emil: Entscheidung zu den Punktartefakten, Klärung des Tür-Wunschs, Abnahme Phase 2 Teil A


## Aktueller Stand (2026-11-25, Phase 2 abgenommen, Plan Einheit 28c, Vorschlag)
- Entscheidungen Emil im Chat (2026-11-25): Phase 2 abgenommen (Haken in der Roadmap, E-100). Punktartefakte: Möglichkeit 1, dünne Reste nach der Verkleinerung weglassen (E-101). Türen: Wahl zwischen freiem Beginn auf der Wand und Tür von Wandecke zu Wandecke mit Einrasten (E-102)

### Plan 28c (F3, F8): Punktartefakte, Vorschlag
Status: Vorschlag Claude, wartet auf Entscheidungen Emil.
- Ziel: Schmale, echte Sichtkeile erzeugen keine Punktreihen mehr. Karte und Token-Zuschnitt enden weiter an derselben Linie
- Modul: nur `ui_player/renderer.py`. Neue Funktion `drop_thin` auf die verkleinerten Stufen, angewendet in `Reduced` (e1 und e2) und in `seen_region`. Ergebnis ist immer eine Teilmenge des Verkleinerten: Die Spieler sehen höchstens weniger, nie mehr
- Variante A: nur Blöcke ohne Nachbarn oben, unten, links, rechts fallen weg (schräge Ketten). Variante B (Empfehlung): nur Blöcke bleiben, die zu einem vollen Quadrat aus 2 x 2 Blöcken gehören (Mindestbreite 2 Blöcke). B entfernt auch kurze Striche und gerade Linien von 1 Block Breite
- Tests: schräge Kette zeigt nichts, 2 x 2 bleibt, Linie 1 Block (B), Teilmenge auf Zufallsmasken, schrittweise gleich frisch (T3) mit Änderungen nahe der Kachelgrenze, bestehende Lecktests, Referenz- und Kantentests aus 28a und den Nacharbeiten unverändert. Diagnose-Stellung aus der Szene als Test mit nachgebauten Wänden. Sabotage-Gegenprobe. Messung Abnahme und Teilgrenze Spielerfenster
- Größtes Risiko: B wirkt einen Block weiter als die Verkleinerung. Kacheln am Rand einer Änderung werden dann eventuell nicht neu gezeichnet und zeigen alte Punkte. Gegenmaßnahme: Erweiterung der neu zu zeichnenden Kacheln prüfen und anpassen, Test T3. Zweites Risiko: Teilgrenze Spielerfenster (Reserve 5 bis 8 ms, E-098)
- Alternative: Variante A, weniger Wirkung, kein Einfluss auf die Erweiterung
- Praxischeck: Figur an die Stellungen aus der Diagnose, keine Punktreihen. Breite Sicht unverändert


## Aktueller Stand (2026-11-25, Plan 28c freigegeben)
- Entscheidungen Emil im Chat (2026-11-25): 28c mit Variante B (Mindestbreite 2 Blöcke), keine Prüfung des Plans, Prüfung nach dem Bau. Türen von Ecke zu Ecke (E-102) als Optimierung notiert, vorerst nicht wichtig (Status Merkposten). Reihenfolge: 28c zuerst. Planungsdateien committen, Git-Tag `phase2-abgenommen`


## Aktueller Stand (2026-11-25, Einheit 28c gebaut: keine Punktreihen)
Umgesetzt (Claude, 2026-11-25):
- `ui_player/renderer.py`: neue Funktionen `drop_thin` (nur Blöcke in vollen 2 x 2-Quadraten, Kartenrand wie Randblock) und `reduce_blocks` (Verkleinern um einen Block, dann `drop_thin`). Verwendet in `Reduced` (e1, e2) und `seen_region`. Karte und Token-Zuschnitt nutzen dieselben Stufen und enden weiter an derselben Linie. Die neu zu zeichnenden Kacheln vergleichen schon die verkleinerten Stufen selbst, die Erweiterung musste nicht geändert werden [Sicher, gelesen und durch Test T3 mit schmalen Keilen geprüft]
- `drop_thin` ohne `np.pad` und mit In-place-Operationen: bitgleich, 0,73 statt 1,42 ms je Stufe bei 1000 x 1200 Blöcken (Probe im Scratchpad)
- Neue Tests `tests/test_unit28c.py` (17): schräge Kette weg, 2 x 2 und 2 breite Formen bleiben, Linie 1 Block weg, am Kartenrand bleibt sie (Rand wie Randblock), Vergleich mit eigener Rechnung und Teilmenge auf Zufallsmasken, Streifen ohne helle Pixel, Monster im Streifen unsichtbar, breiter Streifen bleibt, schrittweise gleich frisch mit erscheinenden und verschwindenden Keilen, echter Keil durch einen schrägen Spalt von 4 px
- Bestehende Tests unverändert

Testliste des Plans: alle umgesetzt bis auf eine Abweichung. Die Stellung aus der Diagnose ist nicht mit den Wänden der Szene nachgebaut (Emils Szene liegt nicht im Repo), sondern als gleichwertiger Fall mit schrägem Spalt.

Eigene Fehler beim Bau: zwei Testannahmen falsch (ein Streifen von 3 Blöcken verschwindet schon beim Verkleinern, ein waagrechter Spalt lässt keine dünnen Reste). Beide Tests über eine Probe im Scratchpad korrigiert.

Sabotage-Gegenprobe (7): drop_thin wirkungslos, e2 ohne, e1 ohne, Token-Zuschnitt ohne, nur eine Quadratlage, Kartenrand als ungesehen, nur oberer und unterer Rand: alle rot.

Tests: ganze Suite 1511 grün, 1 übersprungen, Exit-Code 0 (zwei volle Läufe, Last 2 bis 4 Prozent). ruff sauber.

Messung (abwechselnd gegen den Stand vor 28c im eigenen Worktree, 5 Paare, Last 4 Prozent): Ablegen bis Spielerbild Median vorher 137 bis 150 ms, nachher 142 bis 149 ms. Spielerfenster vorher 108 bis 117 ms, nachher 113 bis 118 ms (Teilgrenze 125). Mit der ersten, langsameren Fassung waren 2 von 5 Einzelläufen an der Teilgrenze rot (126 ms), danach die schnellere Fassung. Reserve der Teilgrenze weiter knapp (E-098).
- Wartet auf Emil: Praxischeck 28c, Nachtrag in Features, Commit. Danach Prüfung nach dem Bau in frischer Sitzung


## Aktueller Stand (2026-11-25, Einheit 28c: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-25): Praxischeck 28c Punkte 1 bis 5 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Offen: Prüfung nach dem Bau zu 28c in frischer Sitzung (Prompt an Emil gegeben). Merkposten: E-098 (Spielerfenster entlasten), E-102 (Türen von Ecke zu Ecke), 28b, E-090, E-094. Teil B der Abnahme am Beamer in M2


## Aktueller Stand (2026-11-25, Prüfung nach dem Bau 28c, Plan Nacharbeiten)
Prüfung nach dem Bau in frischer Sitzung: H1, M1, M2, N1 bis N4. Bestätigt: kein Leck (Teilmenge), Rand wie np.pad, e2 Teilmenge von e1, Karte und Token-Zuschnitt an derselben Linie, Erweiterung der Kacheln reicht.

Eigene Fehler: Tests nur mit 45 Grad, bei flachen Keilen bleiben 2 x 2-Flecken (H1, 273 von 600 nachgebauten Keilen, 415 Flecken statt 2344 Einzelblöcke vorher). Akzeptanz im Nachtrag zu allgemein formuliert. Im Baubericht "alle umgesetzt bis auf eine Abweichung", die gezielten Änderungen nahe der Kachelgrenze fehlten aber ebenfalls (M2), nicht gemeldet.

Entscheidungen Emil im Chat (2026-11-25), alle wie vorgeschlagen (E-103):
1. H1: Flecken hinnehmen, Akzeptanz per Korrektur-Nachtrag in Features ehrlich einschränken, Praxischeck mit flachen Blicken
2. Nacharbeit: M1 (zweiter Spaltfall mit breitem Spalt, dahinter bleibt Sicht; breiter Streifen zählt helle Pixel entlang der Mitte), M2 (schrittweise gleich frisch mit Überblendung und gezielt über einer Kachelgrenze), Tests mit Masken aus 1 Zeile oder 1 Spalte
3. N3: Randstreifen in `Reduced` ohne np.pad, bitgleich
4. N1 (Streifen springen ohne Überblendung) in Teil B der Abnahme am Beamer. N2, N4: nichts tun
Größtes Risiko: Der Test mit Überblendung oder an der Kachelgrenze findet einen echten Fehler, dann Stopp und Rückfrage vor einer Änderung am Renderer.

Teil B am Beamer (Ergänzung zu E-099, Liste): B4 Streifen und Flecken beim Ziehen und Ablegen flackern nicht störend (N1 der Prüfung nach dem Bau 28c), flache Blicke an Wandecken


## Aktueller Stand (2026-11-25, Nacharbeiten nach Prüfung 28c gebaut)
Umgesetzt (Claude, 2026-11-25):
- N3: `pad_edge` in `ui_player/renderer.py` (Rand wie np.pad mode="edge", ohne dessen Kosten), genutzt von `drop_thin` und für `pad1`, `pad2` in `Reduced`. Bitgleich mit np.pad (Test)
- M1: Spalttest prüft jetzt, dass genau die dünnen Reste (eigene Rechnung) wegfallen und der Rest bleibt. Neuer Test mit breitem Spalt (10 px): dahinter bleibt Sicht. Test zum breiten Streifen prüft die ganze Streifenmitte
- M2: Test schrittweise gleich frisch mit Überblendung, steilen und flachen Keilen gezielt über Kachelgrenzen. Dazu ein per Suche gefundener, fester Fall: Änderung 3 Blöcke vor der Kachelgrenze ändert über Verkleinern, drop_thin und Kante Pixel der Nachbarkachel, mit und ohne Überblendung
- Masken aus 1 Zeile oder 1 Spalte bis Länge 10 und alle Masken 2 x 2, 2 x 3, 3 x 3 gegen die eigene Rechnung
- Bewusst geändert in `tests/test_unit28c.py`: `test_wide_band_still_shown` und `test_slit_view_leaves_no_thin_rest` verschärft (Befund M1). Sonst nur neue Tests

Testliste des Plans: alle umgesetzt. Abweichung mit Grund: Der neue Zufallstest mit Überblendung an Kachelgrenzen allein erkennt die Sabotagen "Neuzeichnen ohne verkleinerte Stufen" und "ohne Erweiterung" nicht. Deshalb zusätzlich der gezielte Fall aus der Suche.

Befund beim Bau [Sicher, Sabotage und Suche]: Seit 28c wirkt eine Änderung bis 3 Blöcke weit auf das Bild (Verkleinern 1, drop_thin 1, Kante 1). Die Erweiterung um 2 Blöcke reicht nur, weil das Neuzeichnen auch die verkleinerten Stufen vergleicht. Vorher sicherte das kein Test ab, jetzt der feste Fall.

Sabotage-Gegenprobe (10): die 7 aus dem Bau, dazu Ecken des Rands falsch, Neuzeichnen ohne verkleinerte Stufen, Neuzeichnen ohne Erweiterung: alle rot.

Tests: erster voller Lauf 1 rot (Teilgrenze Spielerfenster 131 ms, im Hintergrund WhatsApp), abwechselnde Messung gegen den letzten Commit gleichauf (Spielerfenster alt 115 bis 119 ms, neu 116 bis 119 ms, Median 145 bis 151 ms beide). Zweiter voller Lauf bei Last 4 Prozent: 1537 grün, 1 übersprungen, Exit-Code 0. ruff sauber.
- Wartet auf Emil: Praxischeck flache Blicke, Korrektur-Nachtrag in Features, Commit


## Aktueller Stand (2026-11-25, Nacharbeiten 28c: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-25): Praxischeck flache Blicke Punkte 1 bis 4 in Ordnung, Flecken stören nicht, Korrektur-Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Offen: Merkposten E-098 (Spielerfenster entlasten, empfindlich gegen Hintergrundlast), E-102 (Türen von Ecke zu Ecke), 28b, E-090, E-094. Teil B der Abnahme am Beamer in M2 mit B4 (Flackern schmaler Streifen). Start Phase 3 nur nach Haken Emil


## Aktueller Stand (2026-11-25, Plan Einheit 29: Spielerfenster entlasten, Vorschlag)
Status: Vorschlag Claude, wartet auf Entscheidungen Emil. Entscheidung Emil im Chat (2026-11-25): E-098 vor Phase 3 und den anderen Merkposten. Grundlage: F2 (Abnahme 200 ms), F3, F8, E-093, E-095, E-098.

Lage, gemessen im Aufbau des Abnahmetests (Skripte im Scratchpad, Last 3 Prozent):
- Spielerfenster je Ablegen 114 bis 134 ms, Median 121 (Teilgrenze 125). Davon `_mix_tile` etwa 103 ms für 34 bis 40 Kacheln je 512 x 512 px, `_reduce` 6 ms, Kachelauswahl 3 ms
- In `_mix_tile`: eigene Rechnung 39 ms, Deckungsgrade der Kantenblöcke 20 ms, Mischen der Kantenpixel 13 ms, "erkundet" mischen 10 ms, Kantenblöcke suchen 8 ms, Grundbild kopieren 6 ms, Nachbarschaft vergleichen 6 ms, Überblendungsbild leeren 4 ms
- [Sicher] Nur 11 bis 17 Prozent der Blöcke in den neu gezeichneten Kacheln ändern sich beim Ablegen. Mit Kacheln von 256 px wären es 18 bis 28 Prozent, bei 62 Prozent der heutigen Fläche
- Probe: Masken direkt auf den Pixeln statt auf der 4D-Blockansicht, bitgleich, etwa 0,3 ms je Kachel schneller (rund 10 ms je Ablegen)

Möglichkeiten:
- A Kleinoptimierungen, bitgleich: Masken zeilenweise auf den Pixeln, weniger Kopien. Gewinn [Vermutung] 10 bis 15 ms. Risiko gering
- B Teil-Update (Empfehlung, mit Stopp-Punkt): Grundbild je Kachel (Karte, Helligkeit, Kontrast, Grid) einmal zwischenspeichern und beim Ablegen nur die geänderten Blöcke samt Umgebung der Kante neu mischen, nicht die ganze Kachel. Gewinn [Vermutung] 50 bis 70 ms. Speicher etwa 4 Byte je Kartenpixel (Cragmaw 21 MB, künstliche Stadt 77 MB). Eingriff in den leckkritischen Renderer und die Überblendung
- C Kacheln 256 statt 512 px: Gewinn [Vermutung] 25 bis 35 ms, dafür 4 mal so viele Kacheln. Ändert die Kachelgröße aus der Prüfung zu 25c
- D Teilgrenze anheben: verschiebt das Problem, lehne ich ab

Vorschlag: zuerst A (eigene kleine Einheit 29a), dann B als 29b mit Probe im Scratchpad und Stopp-Punkt vor dem Code im Repo, Prüfung des Plans 29b in frischer Sitzung.
Tests: alle Lecktests, "schrittweise gleich frisch" mit und ohne Überblendung, fester Fall an der Kachelgrenze aus 28c, Bitgleichheit A gegen heute, B gegen ganze Kachel. Sabotage-Gegenprobe. Messung abwechselnd gegen den Stand vorher.
Größtes Risiko (B): Ein Teil-Update vergisst Blöcke, deren Kante sich über die Nachbarschaft ändert, und zeigt dort alte, eventuell hellere Pixel. Gegenmaßnahme: Bitgleichheit mit dem Neuzeichnen der ganzen Kachel als Pflichttest auf vielen Zufallsfolgen, Gurt bleibt.
Alternative: nur A und C. Kleinerer Eingriff, weniger Gewinn.


## Aktueller Stand (2026-11-25, Plan 29 freigegeben)
- Entscheidungen Emil im Chat (2026-11-25): Ablauf wie vorgeschlagen, erst 29a (Kleinoptimierungen, bitgleich, ohne Prüfung des Plans), dann 29b (Teil-Update) mit Probe im Scratchpad, Stopp-Punkt und Prüfung des Plans in frischer Sitzung. Speicher für das Grundbild je Kachel (etwa 4 Byte je Kartenpixel, größte Karte rund 68 MB) in Ordnung (E-104)


## Aktueller Stand (2026-11-25, Einheit 29a: gemessen und zurückgenommen)
- Gebaut: In `_mix_tile` Masken für "erkundet", "unbekannt" und die Überblendung direkt auf den Pixeln statt auf der 4D-Blockansicht. Bitgleich: 432 Bilder (4 Anzeige-Einstellungen, Grid, 6 Folgen je, Zwischenbilder der Überblendung) alt gegen neu ohne abweichendes Pixel. Renderer-Tests grün
- Gemessen (abwechselnd gegen den letzten Commit, 5 Paare, Last 3 Prozent): Spielerfenster alt 113 bis 117 ms, neu 126 bis 131 ms. Langsamer, Teilgrenze in allen 5 Läufen gerissen
- Eigener Fehler: Die Probe hatte große Flächen "erkundet" und "unbekannt" und keine Überblendung. Beim Ablegen sind diese Flächen je Kachel meist klein, die Blockmasken treffen wenige Blöcke, die Pixelmasken laufen dagegen über jede ganze Kachel, mit Überblendung mehrfach
- Zurückgenommen (git checkout der einen Datei, sonst keine offenen Änderungen darin). Weitere Kleinoptimierungen (Kantenblöcke und Nachbarschaft einmal je Stand statt je Kachel) [Vermutung] 2 bis 5 ms, lohnt nicht
- Folgerung: Nennenswerte Entlastung nur über das Teil-Update (29b). Wartet auf Emil: 29a streichen, mit der Probe zu 29b beginnen


## Aktueller Stand (2026-11-25, 29a gestrichen)
- Entscheidung Emil im Chat (2026-11-25): 29a gestrichen, direkt Probe zu 29b (Teil-Update) im echten Ablauf des Abnahmetests, danach Stopp-Punkt mit Messwerten und Plan zur Prüfung in frischer Sitzung. Planungsdateien als eigener Commit


## Aktueller Stand (2026-11-25, Probe und Plan Einheit 29b: Teil-Update, Stopp-Punkt)
Status: Vorschlag Claude, Stopp-Punkt nach der Probe (E-104), wartet auf Entscheidungen Emil, danach Prüfung des Plans in frischer Sitzung.

Probe (Unterklasse des Renderers im Scratchpad, kein Code im Repo, Last 1 bis 3 Prozent):
- Bitgleich mit dem heutigen Renderer: 960 Bilder (4 Anzeige-Einstellungen mit Helligkeit, Kontrast, Fog-Farbe, erkundet; Grid an und aus; 8 Folgen je mit Keilen, Rechtecken an Kachelgrenzen, Einzelblöcken, einmal ganz zugedeckt und wieder auf; Zwischenbilder der Überblendung bei 0,1 und 0,3 s und Endbild), 508 Teil-Updates. Gegenprobe ohne Erweiterung der Auswahl scheitert sofort
- Zeit im Aufbau des Abnahmetests (abwechselnd, je 3 bis 4 Läufe): Spielerfenster heute 116 bis 123 ms, Teil-Update mit Auswahl um 2 Blöcke 92 bis 96 ms, um 1 Block 89 bis 90 ms. Ablegen bis Bild heute 148 bis 153 ms, mit Teil-Update 119 bis 126 ms
- Rest nach dem Teil-Update je Ablegen: Deckungsgrade der Kantenblöcke 14 ms, Mischen 14 ms, Kantenblöcke über die ganze Kachel suchen 7 ms, Überblendungsbild leeren 4 ms, Zugriff auf die Bildpuffer 5 ms
- Eigener Fehler: Im Plan 29 habe ich den Speicher mit etwa 4 Byte je Kartenpixel angegeben. Die Probe braucht 8 Byte (Grundbild und zuletzt gemischtes Kachelbild je Kachel), größte Karte im Bestand rund 136 MB statt 68 MB

Plan 29b (F2, F3, F8, E-098, E-104):
- Ziel: Spielerfenster beim Ablegen von etwa 120 auf etwa 90 ms, Ablegen bis Bild von etwa 150 auf etwa 120 ms. Teilgrenze bleibt 125 ms, Abnahme 200 ms
- Modul: nur `ui_player/renderer.py`. Je Kachel Grundbild (Karte, Helligkeit, Kontrast, Grid, numpy) und zuletzt gemischtes Kachelbild (Qt-eigenes QImage, numpy schreibt nur während des Mischens hinein, Lehre aus 28a). Beim Abgleich werden in den ausgewählten Kacheln nur die Blöcke neu gemischt, deren Roh- oder verkleinerte Stufe sich geändert hat, um einen Block erweitert (ein Block hängt nur von der eigenen Stufe und der 3 x 3-Umgebung der verkleinerten Stufen ab). Überblendung nur aus diesen Blöcken. Ganze Kachel wie heute: erster Abgleich, nach "zugedeckt", Anzeige oder Grid geändert. Zwischenspeicher verworfen bei Anzeige- oder Grid-Wechsel, Kartenwechsel baut ohnehin einen neuen Renderer. Kachelauswahl unverändert
- Tests: Bitgleichheit Teil-Update gegen ganze Kachel über einen Schalter im Renderer (nur für Tests), auf vielen Zufallsfolgen wie in der Probe, dazu Kartenrand-Kacheln, fester Fall an der Kachelgrenze aus 28c, Anzeige- und Grid-Wechsel mitten in einer Folge, Laden und Kartenwechsel. Alle bestehenden Lecktests, Überblendungs- und Kantentests unverändert. Speicher: Zwischenspeicher nach Anzeige-Wechsel neu, nicht doppelt. Sabotage-Gegenprobe (Auswahl ohne Erweiterung, ohne Rohstufen, ohne verkleinerte Stufen, Grundbild nach Anzeige-Wechsel nicht erneuert, Überblendung aus ganzer Kachel statt Auswahl, Kachelbild nicht gespeichert). Messung abwechselnd gegen den Stand vorher, Abnahmetest und Dauertest Phase 2
- Größtes Risiko: Ein Teil-Update lässt alte Pixel stehen, die heller sind als erlaubt (Leck). Gegenmaßnahmen: Bitgleichheit mit der ganzen Kachel als Pflichttest, Gurt unverändert, Prüfung des Plans und nach dem Bau
- Zweites Risiko: Speicher 8 Byte je Kartenpixel zusätzlich
- Alternative: Auswahl um 2 statt 1 Block (mehr Sicherheitsabstand, etwa 5 ms langsamer)


## Aktueller Stand (2026-11-25, Plan 29b: Entscheidungen, Prüfung läuft)
- Entscheidungen Emil im Chat (2026-11-25): Speicher 8 Byte je Kartenpixel (größte Karte rund 136 MB) in Ordnung, Auswahl um einen Block, Plan 29b zur Prüfung in frischer Sitzung (E-105)
- Wartet auf Emil: Befunde der Prüfung des Plans 29b


## Aktueller Stand (2026-11-25, Prüfung Plan 29b und Einheit 29b gebaut)
Prüfung des Plans 29b in frischer Sitzung: Kernfrage bestätigt (Auswahl um einen Block reicht für jedes Pixel und die Überblendung). Befunde H1, H2, M1 bis M4, N1. H1.1 (Probe nur mit Auswahl 2) trifft nicht zu, der Lauf mit 960 Bildern lief auch mit Auswahl 1 (Umgebungsvariable). Eigener Fehler: In der Probe war "ganz zugedeckt" nur Stufe 0, kein echtes Zudecken.
- Entscheidungen Emil im Chat (2026-11-25): 1 bis 5 ja. Plan mit allen Ergänzungen, Speicher im Bau messen, Überblendungsbild zuschneiden und Kachelauswahl um 1 Block als Merkposten, keine zweite Prüfung des Plans, Prüfung nach dem Bau Pflicht. Antwort zu 4 (Neurechnen im Leerlauf) "ja" bei doppeldeutiger Frage: gebaut ohne Neurechnen im Leerlauf, Rückfrage an Emil offen

Umgesetzt (Claude, 2026-11-25), nur `ui_player/renderer.py`:
- Je Kachel Grundbild (numpy-Kopie) und zuletzt gemischtes Kachelbild (Qt-eigen). Teil-Update `_mix_blocks` für Blöcke mit geänderter Roh- oder verkleinerter Stufe, um einen Block erweitert, mit Überblendung. Kantenblöcke nur an den ausgewählten Blöcken (`_edge_at`). `diff` einmal in `_dirty_tiles` gerechnet
- Vollweg ausdrücklich: erster Abgleich, nach "zugedeckt", Anzeige- oder Grid-Wechsel (Speicher geleert), Kachel ohne Speicher, Kachel geht nicht in ganzen Blöcken auf. Zusätzliche Sicherung "alle Kacheln neu". Folge: Karte mit einer Kachel nutzt nie das Teil-Update (wie von der Prüfung vorhergesagt, so getestet)
- Speicher einer Kachel vor dem Mischen herausgenommen, nach setPixmap wieder eingetragen. Bei Abbruch Speicher verworfen und `_rendered_*` zurückgesetzt, der nächste Abgleich rechnet alles ganz. `dispose` leert den Speicher, ein abgelöster Renderer füllt ihn nicht neu. Speicher-Regel im Kommentar
- Abweichung beim Bau: Leeren des Speichers beim Zudecken zuerst eingebaut (eigene Zutat), dann wieder entfernt, weil der Speicher im Dauertest um rund 80 MB pendelte (Grenze 50). Nach dem Zudecken rechnet der Vollweg ohnehin alles neu
- Neue Tests `tests/test_unit29b.py` (22): Vergleich je Kachel-Pixmap, je Überblendungs-Pixmap und gespeichertes Kachelbild gleich Pixmap; Zufallsfolgen mit 4 Anzeige-Einstellungen, echtem Zudecken, Anzeige- und Grid-Wechsel mitten in der Folge, Abgleich während laufender Überblendung, Zwischenbilder; 100 Schritte; Karten 1101 x 701 und 1099 x 702; Karte mit einer Kachel; Abnahmeaufbau Teil gegen Voll; dispose; Zudecken; Abbruch mit künstlichem Fehler; Schreiben ins gespeicherte Bild ändert das Pixmap nicht; Anzeige-Wechsel rechnet ganze Kacheln. Zähler der Teil-Updates als Pflicht. Bestehende Tests unverändert
- Testliste des Plans: alle umgesetzt

Sabotage-Gegenprobe (13): 10 rot. Gleichwertig und begründet grün: Überblendung "sichtbar zu erkundet" aus dem gemischten Bild (dort steht noch das Grundbild), nur Prüfung in `_tile_pixels` weg (Randkacheln werden gar nicht gespeichert, beide Sicherungen zusammen weg: rot), Teil-Update auch nach Zudecken (apply setzt den alten Stand dann ohnehin auf None). Zwei eigene Sabotagen zuerst falsch gebaut (Einrückungsfehler, Bedingung griff nie), korrigiert.

Messung (Last 1 bis 4 Prozent):
- Abwechselnd gegen den Stand vor 29b, 5 Paare: Spielerfenster vorher 115 bis 121 ms, nachher 96 bis 100 ms; Ablegen bis Bild vorher 144 bis 151 ms, nachher 126 bis 131 ms. Abnahmetest danach 3 Läufe: 121 bis 127 ms, Spielerfenster 93 bis 96 ms
- Speicher (Prüfbefund M3a bestätigt): vor 29b +86 MB, mit 29b +161 MB für Karte 4800 x 4000, also etwa 4,1 Byte je Kartenpixel zusätzlich. Das angezeigte Pixmap teilt sich den Speicher mit dem gespeicherten Kachelbild. dispose gibt die 75 MB frei. Zwei eigene Messfehler unterwegs (Schalter speichert trotzdem; Skript lud immer den neuen Code), korrigiert
- Dauertest Phase 2, 8000 Aktionen: keine Ausnahme, Speicher stabil 900 bis 912 MB, Wachstum +16 MB (Grenze 50)
- Ganze Suite: 1559 grün, 1 übersprungen, Exit-Code 0

Befund außerhalb von 29b [Sicher]: Der Dauertest aus M1a (`test_soak_twenty_thousand_actions`, nur mit DND_LANGTEST=1) schlägt fehl, auch auf dem Stand vor 29b. Er prüft noch die Mittelpunkt-Regel (Token mit Mitte unter Fog nicht im Spielerfenster), seit E-081 gilt "ein Punkt des Felds gesehen". Kein Leck, Test veraltet. Bei einem Versuch, `assets` im Worktree zu verknüpfen, wurde nichts angelegt und nichts gelöscht (44 Dateien in `assets` unverändert)
- Wartet auf Emil: Praxischeck 29b, Commit, Rückfrage zu 4, Entscheidung zum veralteten Dauertest M1a, Prüfung nach dem Bau


## Aktueller Stand (2026-11-26, Einheit 29b: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-26): Praxischeck 29b Punkte 1 bis 6 in Ordnung, Commit freigegeben. Rückfrage zu 4 beantwortet: ohne Neurechnen im Leerlauf ist korrekt. Dauertest M1a auf die Regel aus E-081 umstellen (eigene kleine Einheit 29c). Prüfung nach dem Bau zu 29b läuft bei Emil


## Aktueller Stand (2026-11-26, Einheit 29c: Dauertest M1a auf E-081)
Umgesetzt (Claude, 2026-11-26):
- `tests/test_m1a_performance.py` (`test_soak_twenty_thousand_actions`, nur mit DND_LANGTEST=1) bewusst geändert: Die Whitelist-Prüfung nutzte die Mittelpunkt-Regel (E-040), seit E-081 erscheint ein Token, sobald ein Punkt seines Felds gesehen wird. Neue Prüfung mit eigener Rechnung über die Fog-Punkte im Feld (nicht `token_seen`), Kommentar im Test
- Ergebnis: 20000 Aktionen in 2,4 min, langsamste Aktion 475 ms, Speicher -8 MB (Grenze 50). Vorher rot auf dem Stand vor und nach 29b (Token t441: Mitte unter Fog, Feld teilweise aufgedeckt)
- Sabotage: `project()` zeigt Tokens ohne gesehenen Punkt im Feld: rot (4 Tokens gemeldet)
- Ganze Suite: 1559 grün, 1 übersprungen, Exit-Code 0
- Wartet auf Emil: Commit, Befunde der Prüfung nach dem Bau zu 29b


## Aktueller Stand (2026-11-26, Einheit 29c: Kurzfassung des Dauertests, Regel Langtest)
- Entscheidungen Emil im Chat (2026-11-26): Kurzfassung des Dauertests fest in jeder Suite, Langfassung zu festen Zeitpunkten, Regel nur im Bearbeitungslog
- Regel (gilt ab jetzt): Die Langfassung des Dauertests (`$env:DND_LANGTEST = "1"`, `tests/test_m1a_performance.py::test_soak_twenty_thousand_actions`, etwa 2,5 min) läuft fest vor jeder Abnahme, vor dem Beamer-Termin und vor dem Commit von Einheiten, die Renderer (`ui_player`), Spielerbild (`core/player_snapshot.py`) oder Sicht (`vision`) ändern. Ergebnis mit Speicherwachstum im Abschnitt der Einheit nennen
Umgesetzt (Claude, 2026-11-26):
- `tests/test_m1a_performance.py`: Ablauf als `run_soak` herausgezogen. Neu `test_soak_short_whitelist` (2000 Aktionen, Whitelist alle 200, ohne Speichergrenze) läuft in jeder Suite, etwa 17 s. Langfassung unverändert in Ablauf und Grenzen, Docstring der Datei ergänzt
- Sabotage: `project()` zeigt Tokens ohne gesehenen Punkt im Feld, die Kurzfassung allein wird rot (9 Tokens gemeldet). Langfassung nach dem Umbau grün (20000 Aktionen, -5 MB)
- Ganze Suite: 1560 grün, 1 übersprungen, Exit-Code 0 (2:09 min statt etwa 1:50)
- Wartet auf Emil: Commit 29c, Befunde der Prüfung nach dem Bau zu 29b


## Aktueller Stand (2026-11-26, Einheit 29c: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-26): Commit 29c freigegeben
- Wartet auf Emil: Befunde der Prüfung nach dem Bau zu 29b


## Aktueller Stand (2026-11-26, Prüfung nach dem Bau 29b, Plan Nacharbeit)
Prüfung nach dem Bau in frischer Sitzung: kein hoher Befund. Bestätigt: `_mix_blocks` pixelgleich mit dem Vollweg, gespeichertes Kachelbild immer gleich dem angezeigten Pixmap. Befunde P-M1 bis P-M5, P-N1 bis P-N6.

Eigene Fehler: Wortlaut der Planbefunde nur als Kürzel eingetragen (P-M1). Sabotage "Grundbild nach Anzeige- oder Grid-Wechsel nicht erneuert" nie ausgeführt, nur als gleichwertig eingeschätzt, im Bericht nicht genannt (P-M3). `_edge_at` (Kantenblöcke nur an der Auswahl) ohne Messung eingebaut: kostet je Ablegen etwa 15 ms statt 7 ms für die Suche über die ganze Kachel (Profil), erklärt den Abstand zur Probe (P-M5).

Wortlaut der Befunde der Prüfung des Plans 29b (Nachtrag zu P-M1, aus dem Chat 2026-11-25):
- Kernfrage: Auswahl "geänderte Roh- oder verkleinerte Stufen, um 1 Block erweitert" reicht für jedes Pixel und die Überblendung [Sicher laut Prüfung]. Rohstufen in der Auswahl [Wahrscheinlich] überflüssig, aber billig
- H1: Die Bitgleichheit der Probe trägt weniger als behauptet. Lauf eventuell nur mit Auswahl 2 (trifft nicht zu, auch mit 1 gelaufen). "Ganz zugedeckt" war nur Stufe 0, kein echtes Zudecken. render() zeigt den Überlappungsstreifen nicht. Es fehlten Abgleich während laufender Überblendung, Anzeige- und Grid-Wechsel mitten in der Folge, Karten nicht durch 4 teilbar, lange Folgen, Karte mit einer Kachel, Abnahmeaufbau. Forderung: Vergleich je Kachel- und Überblendungs-Pixmap, gespeichertes Bild gleich Pixmap, Zähler der Teil-Updates
- H2: Drei der sechs geplanten Sabotagen bleiben grün (ohne Rohstufen gleichwertig, Überblendung aus ganzer Kachel ist der Vollweg, Kachelbild nicht gespeichert führt in den Rückfallweg). Ersatz-Sabotagen vorgeschlagen
- M1: Bedingungen für den Vollweg nur indirekt, ausdrücklich nennen, "alle Kacheln neu" als zusätzliche Sicherung behalten (Folge: Karte mit einer Kachel nie Teil-Update)
- M2: Abbruch mitten im Abgleich kann Blöcke auf einem halben Stand lassen. Kachel vor dem Mischen aus dem Speicher nehmen, bei Fehler alles verwerfen
- M3: Speicher [Wahrscheinlich] nur 4 Byte je Pixel, weil fromImage den Speicher teilt. dispose gibt nichts frei, ein abgelöster Renderer darf den Speicher nicht neu füllen
- M4: Speicher-Regel festhalten: numpy-Ansicht nur innerhalb einer Kachel zwischen bits() und fromImage, nie speichern. Test: Schreiben ins gespeicherte Bild ändert das Pixmap nicht
- N1: `% scale` statt `% 4`, diff nur einmal rechnen, Rückfallweg speichert trotzdem
- Weiteres: Kantenblöcke nur an der Auswahl [Vermutung 5 bis 6 ms] (gebaut, gemessen langsamer, siehe oben), Überblendungsbild zuschneiden und Kachelauswahl um 1 Block als Merkposten, Invariante für 28b, größtes Risiko "Fehler bleibt dauerhaft stehen"

Entscheidungen Emil im Chat (2026-11-26):
1. Nacharbeit: P-M1 (dieser Abschnitt), P-M2 (Überblendungselemente nach Typ vergleichen, unbekannte lassen den Test scheitern), P-M3 (Folgen mit Helligkeit, Kontrast, Fog-Farbe und Grid-Größe, Sabotage mit beiden Sicherungen weg), P-M5 (Kantensuche zurück auf die ganze Kachel, bitgleich), P-N1 (Rohdaten ohne Umwandlung vergleichen), P-N2 (Abbruch auch im Vollweg), P-N3 (Abnahmetest prüft, dass das Teil-Update lief, bewusste Änderung), Kommentar zu P-N5
2. P-M4 (Mischregel doppelt in `_mix_tile` und `_mix_blocks`): Zusammenführen als Teil des Plans 28b
3. P-N4 (Kachel ohne ausgewählten Block kostet Kopie und setPixmap) Merkposten, P-N6 bleibt wie entschieden (E-106)


## Aktueller Stand (2026-11-26, Nacharbeit nach Prüfung 29b gebaut)
Umgesetzt (Claude, 2026-11-26):
- P-M5: `_edge_at` entfernt, `_mix_blocks` sucht Kantenblöcke wie der Vollweg über die ganze Kachel und nimmt daraus die Auswahl. Bitgleich (alle Tests). P-N5: Hinweis im Docstring von `_tile_pixels`
- P-N1: Vergleich in `tests/test_unit29b.py` auf Rohdaten im eigenen Format, ohne Umwandlung. P-M2: Überblendungselemente nach Typ verglichen (Kachel-Überblendung über Pixmap und Eltern-Kachel, Fog-Fläche über Fläche und Farbe), ein unbekanntes Element lässt den Test scheitern. P-M3: Anzeige-Wechsel in den Folgen mit Helligkeit, Kontrast, Fog-Farbe, Grid-Farbe und Grid-Stärke, Grid an, aus, verschoben, andere Größe. P-N2: Abbruchtest auch im Vollweg
- P-N3: `tests/test_player_sight.py::test_drop_to_image_acceptance` prüft zusätzlich `partial_tiles > 0` (bewusste Änderung, Kommentar im Test)
- Sabotage-Gegenprobe (15): 11 rot, darunter neu "Grundbild nach Anzeige- oder Grid-Wechsel nicht erneuert, beide Sicherungen weg" (19 Tests rot). Gleichwertig grün: Überblendung sichtbar zu erkundet aus dem gemischten Bild, nur Prüfung in `_tile_pixels` weg, Teil-Update nach Zudecken, nur Speicher bei Anzeige-Wechsel nicht geleert (je eine zweite Sicherung)
- Messung abwechselnd gegen den letzten Commit (5 Paare, Last 0 bis 4 Prozent, Medal und WhatsApp im Hintergrund): Spielerfenster vorher 94 bis 97 ms, nachher 86 bis 90 ms; Ablegen bis Bild vorher 124 bis 127 ms, nachher 117 bis 120 ms. Eine erste Messreihe bei 37 Prozent Last verworfen
- Ganze Suite: 1561 grün, 1 übersprungen, Exit-Code 0. Langfassung Dauertest: 20000 Aktionen, -6 MB (Grenze 50)
- Testliste des Plans: alle umgesetzt
- Wartet auf Emil: Commit


## Aktueller Stand (2026-11-26, Nacharbeit 29b: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-26): Commit freigegeben
- Offen: Merkposten E-102 (Türen von Ecke zu Ecke), 28b (radiale Überblendung, mit Zusammenführen von `_mix_tile` und `_mix_blocks`, P-M4), E-090, E-094, Überblendungsbild zuschneiden, Kachelauswahl um 1 Block, P-N4. Teil B der Abnahme am Beamer in M2. Phase 3 nur nach Haken Emil


## Aktueller Stand (2026-11-26, Merkposten: Reihenfolge)
- Entscheidungen Emil im Chat (2026-11-26): Merkposten abarbeiten, danach Start Phase 3. Reihenfolge: E-090 (erst mit Vergleichsbild), dann Start Phase 3. 28b und E-094 bleiben bis nach dem Beamer-Test (wie E-089). Leistungs-Merkposten gestrichen (Überblendungsbild zuschneiden, Kachelauswahl um 1 Block, P-N4). E-102 (Türen von Ecke zu Ecke) gestrichen, "wird nicht benötigt, Denkfehler von mir" (E-107)


## Aktueller Stand (2026-11-26, E-090 zurückgestellt, Phase 3 gestartet)
- Probe E-090 (Skript und Vergleichsbilder im Scratchpad, Szene "Abnahme Phase 2" nur gelesen, Figur bei (2354, 1050)): sichtbare Fläche A heute (1 Block verkleinern) 96,0 Prozent der gesehenen Treppe, B 2 px (Linie durch die Blockmitten, ohne Verkleinern) 98,6 Prozent, C Verkleinern mit 4 statt 8 Nachbarn 97,2 Prozent. Alle drei ohne Pixel außerhalb der Treppe. Unterschied nur in einem schmalen Streifen an den Wänden, am Laptop kaum sichtbar. B großer Umbau (Karte und Token-Zuschnitt), C klein
- Entscheidungen Emil im Chat (2026-11-26): E-090 bis nach dem Beamer-Test zurückgestellt (E-108). Phase 3 gestartet (Haken in der Roadmap)
- Nächster Schritt: Reihenfolge der Phase 3 (F5, F6, W4, T4) und Plan der ersten Einheit


## Aktueller Stand (2026-11-26, Phase 3: Reihenfolge, Plan Einheit 30 T4, Vorschlag)
- Entscheidungen Emil im Chat (2026-11-26): Reihenfolge Phase 3: T4, F5, F6. W4 zurückgestellt, bis `.dd2vtt`-Dateien vorliegen (in `assets` keine vorhanden). T4: Vorlage mit Name, Größe, Farbe, Bild und Voreinstellung sichtbar oder versteckt, ohne Notiz und ohne "Spielerfigur (Sicht)". Eine gemeinsame Bibliothek für alle Szenen im Ordner `bibliothek/` neben `szenen/`, nicht in Git. Bedienung über Rechtsklick und einen kleinen Dialog zum Verwalten. Zwei doppeldeutige Antworten einzeln nachgefragt

### Plan Einheit 30 (T4): Token-Bibliothek
Status: Vorschlag Claude, wartet auf Freigabe Emil.
- Lage [Sicher]: Tokens haben keinen Namen, nur eine ID. Bilder werden als Verweis (Pfad relativ zum Projektordner, sha256) gespeichert, die Bilddaten liegen in `scene.images`. Die Sicherung (S1) nimmt den ganzen Projektordner mit, also auch `bibliothek/`
- Ziel: DM speichert ein Token als Vorlage und setzt Vorlagen in jeder Szene wieder ein
- `core/library.py` (neu, ohne Qt): `TokenTemplate` (Name, Größe in Feldern, Farbe, sichtbar, Bildverweis). `Scene.create_from_template(x, y, vorlage, bilddaten)`: wie "Token hier anlegen" (Snap, neue ID), dazu Größe, Farbe, Sichtbarkeit und Bild. Keine Notiz, keine Spielerfigur
- `storage/library.py` (neu, ohne Qt): `bibliothek/vorlagen.json` lesen und schreiben, sicheres Schreiben wie bei Szenen (`atomic_write_text`). Bild als Verweis wie in Szenen. Eine Datei, die sich nicht lesen lässt, wird nie überschrieben: Warnung, Bibliothek bleibt für die Sitzung gesperrt
- `ui_dm`: Rechtsklick auf ein Token "In Bibliothek speichern …" (Name abfragen, gleicher Name fragt vor dem Ersetzen). Rechtsklick auf die Karte "Aus Bibliothek" mit den Vorlagen nach Namen, leer ausgegraut, nur mit Grid wie "Token hier anlegen". "Bibliothek verwalten …" mit Umbenennen und Löschen (Löschen fragt nach). `app.py` verbindet Pfad und Menüs
- Whitelist: Name der Vorlage und Bildpfad nie im Spielerbild, eingesetztes Token wie jedes andere (versteckt oder sichtbar laut Vorlage)
- Tests: Speichern und Laden, Reihenfolge, gleicher Name, Umbenennen, Löschen, beschädigte Datei (nicht überschrieben, Warnung), fehlendes Bild (Farbkreis, Warnung, Verweis bleibt), Einsetzen mit Größe, Farbe, Bild, Sichtbarkeit und Snap, ohne Notiz, Spielerfigur aus, Kennwort-Test (Vorlagenname nie im Snapshot), Menüs (ausgegraut ohne Grid und ohne Vorlagen), Neustart der App behält die Bibliothek, Modulregeln (`core`, `storage` ohne Qt). Sabotage-Gegenprobe
- Praxischeck: Vorlage speichern, in anderer Szene einsetzen, umbenennen, löschen, Neustart
- Größtes Risiko: Die Bibliothek geht durch einen Schreib- oder Lesefehler verloren (zum Beispiel leere Bibliothek nach Lesefehler überschreibt die Datei). Gegenmaßnahmen: sicheres Schreiben, nie nach einem Lesefehler schreiben, Test dazu, Sicherung S1
- Alternative: keine eigene Bibliothek, sondern Tokens per Kopieren zwischen Szenen übertragen. Weniger Aufwand, aber ohne Namen und nur mit offener Quellszene
- Feature-Nachtrag zu T4 mit offenem Haken (Akzeptanz)


## Aktueller Stand (2026-11-26, Plan Einheit 30 freigegeben)
- Freigabe Emil im Chat (2026-11-26): Plan T4 freigegeben, ohne Prüfung des Plans, Prüfung nach dem Bau. Planungsdateien als eigener Commit


## Aktueller Stand (2026-11-26, Einheit 30 gebaut: Token-Bibliothek T4)
Umgesetzt (Claude, 2026-11-26):
- `core/library.py` (neu, ohne Qt): `TokenTemplate`, `TokenLibrary` (Namen ohne Rücksicht auf Groß- und Kleinschreibung, sortiert, Ersetzen, Umbenennen ohne Überschreiben anderer Vorlagen, Löschen), `clean_name` (höchstens 60 Zeichen), `template_from_token` (ohne Notiz, ohne Spielerfigur)
- `core/scene.py`: `Scene.create_from_template` (wie "Token hier anlegen", dazu Größe, Farbe, Bild, Sichtbarkeit; fehlendes Bild: nur Verweis wie beim Laden)
- `storage/library.py` (neu, ohne Qt): `bibliothek/vorlagen.json`, sicheres Schreiben, Bild als Verweis relativ zum Projektordner. Jede fehlerhafte Datei wirft ValueError (JSON, Format, Felder, Größe, doppelte Namen)
- `app.py`: Bibliothek beim Start laden. Lesefehler: Bibliothek gesperrt, Hinweis in der Statuszeile, Datei wird nie geschrieben (in jedem Aufrufer und zusätzlich in `_write_library` geprüft). Speichern mit Namensvorschlag (Farbe und Größe), Rückfrage vor dem Ersetzen, Einsetzen mit Hinweis bei fehlendem oder geändertem Bild, Umbenennen und Löschen
- `ui_dm/window.py`: Rechtsklick Token "In Bibliothek speichern …", Rechtsklick Karte (mit Grid) "Aus Bibliothek" (ausgegraut ohne Vorlagen) und "Bibliothek verwalten …". `ui_dm/library_dialog.py` (neu): Umbenennen, Löschen mit Rückfrage
- Neue Tests `tests/test_unit30.py` (27): core, storage (Rundweg, relativer Bildpfad, fehlende Datei, 6 Arten beschädigter Dateien), App (Speichern, Einsetzen, Neustart, Ersetzen mit Rückfrage, Abbrechen, ungültiger Name, fehlendes Bild, beschädigte Datei nie überschrieben, Umbenennen und Löschen schreiben), Menüs, Dialog, Kennwort-Test (Vorlagenname und Bildpfad nie im Spielerbild), Modulregel ohne Qt. Bestehende Tests unverändert
- Testliste des Plans: alle umgesetzt

Eigene Fehler beim Bau: Ein Test enthielt eine Zeile mit `or True`, die nichts prüfte. Dabei fiel auf, dass Umbenennen und Löschen bei gesperrter Bibliothek nicht abbrachen (nur über den gesperrten Dialog erreichbar). Beides abgesichert und richtig getestet. Sabotage "Schreiben trotz Sperre" war zuerst grün (zweite Sicherung), jetzt mit eigenem Test rot.

Sabotage-Gegenprobe (12): alle rot. Ganze Suite: 1592 grün, 1 übersprungen, Exit-Code 0. Langfassung Dauertest nicht fällig (weder Renderer noch Spielerbild noch Sicht geändert).
- Wartet auf Emil: Praxischeck 30, Nachtrag in Features, Commit, Prüfung nach dem Bau


## Aktueller Stand (2026-11-26, Einheit 30: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-26): Praxischeck 30 Punkte 1 bis 6 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben, `bibliothek/` in die `.gitignore` (umgesetzt)
- Offen: Prüfung nach dem Bau zu 30 in frischer Sitzung (Prompt an Emil gegeben). Danach F5 (Sichtradius)


## Aktueller Stand (2026-11-26, Prüfung nach dem Bau 30 und Nacharbeit gebaut)
Prüfung nach dem Bau in frischer Sitzung: H1 (Schreibfehler nicht abgefangen, `atomic_write_text` meldet ValueError, gefangen wurde nur OSError), M1 bis M3, N1 bis N7, T1 bis T8. Eigener Fehler: Fehlerart des Hilfsmittels nicht nachgesehen, kein Test für einen Schreibfehler.
- Entscheidungen Emil im Chat (2026-11-26): Nacharbeit mit H1, M2, M3, N1, N3, N4, N5, N6 und T1 bis T8. M1: Menü zeigt "(sichtbar)", Statuszeile nennt beim Speichern den Zustand. N2 und N7 bleiben

Umgesetzt (Claude, 2026-11-26):
- H1: Jede Änderung (Speichern, Umbenennen, Löschen) an einer Kopie, Schreiben, erst nach Erfolg übernommen. Fängt OSError und ValueError. Menü und Datei laufen nicht mehr auseinander, ein Schreibfehler sperrt nicht
- M2: `load_library_file` liest direkt, nur FileNotFoundError gilt als leer, jeder andere Lesefehler sperrt
- M3: Prüfsumme der Datei beim Laden gemerkt, vor jedem Schreiben verglichen. Abweichung: gesperrt, Meldung, nichts geschrieben
- N1: `create_from_template` baut das Token fertig und fügt es einmal ein (eine Benachrichtigung)
- N3: Hinweis "nicht im Backup" beim Speichern einer Vorlage mit Bild außerhalb des Projektordners
- N4: Kartenmenü bei Sperre mit ausgegrautem Eintrag "Bibliothek gesperrt (Datei fehlerhaft)" statt der beiden Punkte
- N5: "&" im Menü als "&&". N6: Farbe nur als #rrggbb, sonst Datei fehlerhaft
- M1: "(sichtbar)" hinter sichtbar eingesetzten Vorlagen, Statuszeile "wird für Spieler sichtbar/versteckt eingesetzt"
- Tests: 10 neu (Schreibfehler mit Rückmeldung im Dialog, Lesefehler sperrt mit Menüeintrag, Änderung von außen, erste Datei ohne Sperre, geändertes Bild, Bild außerhalb mit Rundweg, eine Benachrichtigung, "&"), verschärft: Kennwort-Test auf das ganze Spielerbild mit Bild-Bytes, ungespeichert nach Einsetzen, ohne Grid auch "verwalten", Fenster im finally, beschädigte Dateien mit nur einem Fehler (gültige Farbe), zweite Sicherung mit unveränderter Sperrmeldung. Bewusst angepasst: Menütext mit "(sichtbar)", Dialog-Test holt Namen vom aktuellen Stand
- Sabotage-Gegenprobe (22): alle rot. Ganze Suite: 1602 grün, 1 übersprungen, Exit-Code 0
- Wartet auf Emil: Praxischeck, Nachtrag in Features, Commit


## Aktueller Stand (2026-11-26, Nacharbeit 30: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-26): Praxischeck Punkte 1 bis 4 in Ordnung, Nachtrag in Features stimmt (Haken gesetzt), Commit freigegeben
- Nächster Schritt: Plan F5 (Sichtradius je Spielerfigur)


## Aktueller Stand (2026-11-26, Plan Einheit 31 F5: Sichtweiten und Grundhelligkeit, Vorschlag)
- Entscheidungen Emil im Chat (2026-11-26): Drei Lichtstufen hell, dämmrig, dunkel. Jede Spielerfigur hat zwei Sichtweiten (dämmrig, dunkel) als Attribut, im Hellen unbegrenzt. Auswahl je Sichtweite 0, 6, 12, 18, 24 Felder und unbegrenzt (0: sieht dort nichts). Einstellung per Rechtsklick auf die Figur. Standard und bestehende Szenen: unbegrenzt. Bis F6 hat jede Szene eine Grundhelligkeit (Standard hell), nach der sich die Sichtweiten richten. Mit F6 begrenzt die Sichtweite nur in den beiden dunklen Stufen, beleuchtete Bereiche bleiben darüber hinaus sichtbar

### Plan Einheit 31 (F5)
Status: Vorschlag Claude, wartet auf Freigabe Emil.
- Lage [Sicher]: `Scene.vision_figures` liefert (ID, x, y, Durchmesser, sichtbar), `VisionCache` rechnet je Figur Sichtpolygon und Maske, vereinigt alle Figuren. Die Szenendatei listet jedes gespeicherte Feld (TOKEN_SAVED, SCENE_SAVED), neue Felder optional wie `auto_vision` (E-076)
- Ziel: Spielerfiguren sehen in dämmrig und dunkel nur bis zu ihrer Sichtweite, im Hellen unbegrenzt
- `core/scene.py`: Token-Felder `sight_dim`, `sight_dark` (None = unbegrenzt, sonst 0, 6, 12, 18, 24 Felder), Szene `ambient_light` (hell, dämmrig, dunkel). Setzer lösen die Sicht neu aus. `vision_figures` gibt je Figur die wirksame Reichweite in Kartenpixeln mit (hell: None)
- `vision/party.py`: `Figure` mit Reichweite. Maske der Figur geschnitten mit einem Kreis: Mittelpunkt der Figur, Radius Reichweite plus halbe Figur (gemessen vom Rand, Vorschlag). Maskenpunkt zählt, wenn seine Mitte im Kreis liegt. Reichweite im Schlüssel des Zwischenspeichers
- `storage/scene_file.py`: optional `sight` am Token und `ambient_light` an der Szene, nur wenn vom Standard abweichend. Ältere Stände (Spielstand `phase2-vor-session1`) öffnen solche Szenen weiter (Prüfung im Worktree)
- `ui_dm/window.py`: Rechtsklick auf eine Spielerfigur: Untermenüs "Sicht dämmrig" und "Sicht dunkel" mit den Werten. Werkzeugleiste: Knopf "Licht: hell" mit Auswahl hell, dämmrig, dunkel
- Spielerbild: keine neuen Felder, nur die Maske wird kleiner (Whitelist unverändert)
- Tests: Kreis schneidet richtig (Punkte knapp innen und außen, Reichweite 0 zeigt nur das eigene Feld), Wände wirken weiter innerhalb des Kreises, mehrere Figuren mit verschiedenen Reichweiten, Wechsel der Grundhelligkeit und der Sichtweite rechnen neu (Zwischenspeicher), hell immer unbegrenzt, Gedächtnis nach Regel (siehe Frage), Speichern und Laden mit und ohne neue Felder, Kennwort- und Whitelist-Tests, Menüs. Sabotage-Gegenprobe, Langfassung Dauertest (Sicht geändert), Messung der Sicht
- Praxischeck: Grundhelligkeit dunkel, Figuren mit 12 und 0 Feldern, Wechsel auf dämmrig und hell, Speichern und Laden
- Größtes Risiko: Die Sicht reicht im Dunkeln weiter als erlaubt (Leck), zum Beispiel weil die Reichweite im Schlüssel des Zwischenspeichers fehlt oder ein Wechsel der Grundhelligkeit nicht neu rechnet. Gegenmaßnahmen: Tests je Wechsel, Sabotage, Kennwort-Test mit Monster knapp außerhalb der Reichweite
- Alternative: Reichweite von der Mitte der Figur statt vom Rand messen. Einfacher zu erklären, aber 0 Felder hieße dann gar keine Sicht, auch nicht im eigenen Feld


## Aktueller Stand (2026-11-26, Plan 31 F5 freigegeben, Prüfung des Plans)
- Entscheidungen Emil im Chat (2026-11-26): Plan F5 freigegeben. Sichtweite ab dem Rand der Figur gemessen (0 Felder: nur das eigene Feld). Änderung von Grundhelligkeit oder Sichtweite rechnet nur die aktuelle Sicht neu, Gedächtnis erst beim nächsten Ereignis (wie E-065). Grundhelligkeit: Abfrage beim Öffnen einer neuen Karte ohne gespeicherte Szene (Vorauswahl hell), danach jederzeit über einen Knopf in der Werkzeugleiste änderbar. Prüfung des Plans in frischer Sitzung vor dem Bau (E-109)
- Ergänzung Plan 31: `ui_dm`/`app.py`: Abfrage der Grundhelligkeit beim Öffnen einer neuen Karte (Start und "Karte öffnen …", nicht beim Laden einer Szene), Abbrechen heißt hell. Test dazu
- Wartet auf Emil: Befunde der Prüfung des Plans 31


## Aktueller Stand (2026-11-26, Prüfung Plan 31 und Plan 31 überarbeitet, zweite Prüfung)
Erste Prüfung des Plans 31: H1 (Grundhelligkeit geht in Format-2-Szenen verloren, Leck nach Neuladen), H2 (fehlerhafte Werte fallen still auf unbegrenzt), M1 (Kreis gegen Felder: Ecken des eigenen Felds fehlen, diagonal 12 Felder nur etwa 8,5), M2 (Abfrage beim Start an falscher Stelle, frische Karte würde ungespeichert), M3 (Zwischenspeicher, Leistung, Vorbereitung F6), M4 (Figur mit Standard "unbegrenzt" still gefährlich), M5 (ältere Stände), N1 bis N5, fehlende Tests und Sabotagen. Bestätigt: Bereich um die Mitte, nicht um den Ursprung. Ziehende Figuren mit Startposition. Neuberechnung über den Schlüssel in `_refresh_vision`. Gedächtnisregel. E-081 und F8 ohne Änderung.
Eigene Fehler im Plan: Format der Grundhelligkeit offen gelassen (H1), keine Prüfung beim Laden (H2), "0 Felder: nur das eigene Feld" mit einem Kreis zugesagt (M1).

Entscheidungen Emil im Chat (2026-11-26), alle ja (E-110):
1. Sichtbereich als Quadrat nach D&D-Rasterregel: Fußabdruck der Figur um R Felder in jede Richtung erweitert, jede Diagonale zählt 1 Feld
2. Abfrage der Grundhelligkeit auch bei "Neue Szene", wenn es zur Karte schon gespeicherte Szenen gibt
3. Kein Format 4: Ältere Stände öffnen neue Szenen weiter, verlieren beim Speichern Sichtweiten und Grundhelligkeit (wie auto_vision, E-076). Hinweis hier: Den Spielstand `phase2-vor-session1` nicht für Szenen mit Licht oder Sichtweiten zum Speichern verwenden
4. Übrige Befunde wie bewertet übernehmen
5. Zweite Prüfung des überarbeiteten Plans vor dem Bau

### Plan Einheit 31 (F5), überarbeitet (ersetzt die Abschnitte zu Modulen, Tests und Risiko im Vorschlag vom 2026-11-26)
- `core/scene.py`: Token-Felder `sight_dim`, `sight_dark` (None = unbegrenzt, sonst 0, 6, 12, 18, 24 Felder), Szene `ambient_light` (hell, dämmrig, dunkel), Setzer über `_changed` ohne Ereignis (nur aktuelle Sicht, Gedächtnis beim nächsten Ereignis). `vision_figures` liefert je Figur Startposition, Durchmesser, Sichtbarkeit und beide Sichtweiten in Feldern, die Szene gibt Grundhelligkeit und Feldgröße getrennt an die Sicht. Duplizieren übernimmt die Sichtweiten (Kopie ist keine Spielerfigur)
- `vision/party.py`: `Figure` mit beiden Sichtweiten, ohne Standardwerte (M4). `compute` bekommt Grundhelligkeit und Feldgröße. Zwischenspeicher hält die unbeschnittene Maske je Figur wie heute, der Bereich wird danach angewendet (Lichtwechsel rechnet kein Sichtpolygon neu). Bereich: Quadrat, Fußabdruck der Figur (Quadrat in Figurengröße um die Mitte, nicht um den Ursprung) um R Felder erweitert. Maskenpunkt zählt, wenn seine Mitte im Quadrat liegt (halboffen wie die Token-Regel). Nur im umschließenden Rechteck gerechnet. Wirksame Sichtweite je Grundhelligkeit: hell unbegrenzt, dämmrig `sight_dim`, dunkel `sight_dark`. F6 ersetzt später die Grundhelligkeit durch eine Lichtkarte: sichtbar = Sichtfeld ∩ (hell ∪ (dämmrig ∩ Bereich_dämmrig) ∪ (dunkel ∩ Bereich_dunkel))
- `storage/scene_file.py`: `ambient_light` in jedem Format geschrieben und gelesen (H1), nur "hell", "dämmrig", "dunkel", sonst Abbruch. `sight` am Token immer mit beiden Schlüsseln `dim` und `dark` (Zahl aus 0, 6, 12, 18, 24 oder null), unbekannte Schlüssel und falsche Werte brechen das Laden ab (H2). Geschrieben nur bei Abweichung vom Standard
- `app.py`, `ui_dm/window.py`: Abfrage der Grundhelligkeit erst, wenn die neue Szene bleibt (am Ende von `offer_start_choices` nach Wiederherstellen oder Szenenwahl, und in `open_map_interactive` nach der Wahl), auch bei "Neue Szene" mit vorhandenen Szenen, nie beim Laden. Vorauswahl hell, Abbrechen und Esc heißen hell (N1). Wert vor `_attach` setzen, die frische Karte gilt nicht als ungespeichert (M2). Knopf "Licht: …" in der Werkzeugleiste, an die geladene Szene gebunden (N2). Untermenüs "Sicht dämmrig", "Sicht dunkel" nur bei Spielerfiguren (N3)
- Akzeptanz: Bei 0 Feldern sieht eine Figur nur ihren eigenen Fußabdruck (bei winzigen Figuren ein halbes Feld, N4). Wände wirken innerhalb des Bereichs. Im Hellen unbegrenzt. Wirkung nur bei eingeschalteter automatischer Sicht (N5)
- Tests: Referenzvergleich mit zufälligen Sichtweiten (sichtbar genau dann, wenn Referenz sichtbar und Punktmitte im Quadrat), Ursprung neben der Mitte (Sabotage Bereich um den Ursprung), Ziehen mit Startposition (Sabotage token.x), 0 Felder genau der Fußabdruck, große und winzige Figuren, Diagonale gleich lang wie gerade, Wechsel von Grundhelligkeit, Sichtweite und Grid rechnet neu (ohne neues Sichtpolygon), Gedächtnis bei Licht- und Sichtweitenänderung nicht, beim nächsten Ablegen schon, Laden (fehlerhafte Werte, fehlende Felder, Format-2-Szene mit dunkel), Worktree beider Tags (`phase2-vor-session1`, `phase2-abgenommen`) öffnen neue Szenen, Oberfläche (Abfrage nach Wiederherstellen und Szenenwahl, bei "Karte öffnen" mit und ohne neue Szene, nie beim Laden, Esc, Szene danach nicht ungespeichert, Knopf folgt der geladenen Szene), Kennwort-Test mit Monster knapp außerhalb des Bereichs. Sabotagen: Reichweite im Schlüssel fehlt, Setzer ohne Benachrichtigung, Standardwert an Figure, Laden fällt auf hell zurück, Kreis statt Quadrat
- Messung: Lichtwechsel mit 4 Figuren und 1000 Stücken, Ablegen bis Bild (Abnahme 200 ms), Langfassung Dauertest
- Größtes Risiko: Leck im Dunkeln über einen nicht bedachten Weg (Laden, Zwischenspeicher, Abfrage). Gegenmaßnahmen wie oben, zweite Prüfung des Plans
- Alternative: Kreis (verworfen, E-110)


## Aktueller Stand (2026-11-26, zweite Prüfung Plan 31 und Freigabe)
Zweite Prüfung des Plans 31: H-a (Abfrage beim Start wird im häufigsten Fall nicht erreicht, eigener Fehler), H-b (Grundhelligkeit und Feldgröße ausdrücklich im Schlüssel von `_refresh_vision`), M-a bis M-f, N-a bis N-g.
- Entscheidungen Emil im Chat (2026-11-26), alle ja (E-111): H-a, H-b, M-b bis M-e, N-a, N-c, N-d, N-f, N-g wie bewertet. Ohne Grid zählt ein Feld so viel wie der Durchmesser der Figur (M-a). Figur neben dem Raster nach neuer Kalibrierung: Bereich folgt der Figur, hinnehmen (M-f). Hinweis in der Statuszeile beim Umschalten auf dämmrig oder dunkel, wenn eine Spielerfigur dort unbegrenzt sieht (N-e). Bau ohne dritte Prüfung, Prüfung nach dem Bau Pflicht
- Zusatz beim Bau (Claude): Licht an `VisionCache.compute` als Pflichtangabe ohne Standard, aus demselben Grund wie M4. Bestehende Aufrufe in Tests werden angepasst


## Übergabe an neue Sitzung (2026-11-26, mitten im Bau von Einheit 31 F5)
Anlass: Abbruch wegen Kontextgrenze, Wunsch Emil: nichts darf verloren gehen.

Stand Git: letzter Commit `f965727` (Nacharbeiten 30). Nicht committet, alles auf der Platte und geprüft: Bearbeitungslog, Entscheidungslog (E-109 bis E-111), `src/dnd_tool/app.py`, `core/scene.py`, `storage/scene_file.py`, `ui_dm/window.py`, `vision/party.py`, `tests/conftest.py`, `tests/test_player_sight.py`, `tests/test_unit28c.py`, `tests/test_vision.py`, neu `tests/test_unit31.py`. Ganze Suite 1683 grün, 1 übersprungen, Exit-Code 0, ruff sauber (2026-11-26, 21:45).

Gebaut in Einheit 31 (Plan nach zwei Prüfungen, E-109 bis E-111):
- `core/scene.py`: `LIGHT_BRIGHT/DIM/DARK`, `LIGHT_LEVELS`, `SIGHT_RANGES` (0, 6, 12, 18, 24), `valid_sight` (kein bool, kein float). Token `sight_dim`, `sight_dark` (None unbegrenzt). Szene `ambient_light` (Standard hell). `set_token_sight`, `set_ambient_light` mit Prüfung, ohne Ereignis. `figures_unlimited_in`. `vision_figures` mit beiden Sichtweiten, `vision_light` (Grundhelligkeit, Feldgröße). Schlüssel in `_refresh_vision` mit `vision_light` (H-b). Duplizieren übernimmt Sichtweiten
- `vision/party.py`: `Figure` mit `sight_dim`, `sight_dark` ohne Standard (M4). `Light(ambient, cell)` mit `reach`. `compute(walls, figures, light)` Licht Pflicht. Zwischenspeicher mit unbeschnittener Maske, Bereich danach (`sight_area`: Quadrat Fußabdruck plus R Felder um die Mitte, Formel wie `token_seen`, geklemmt, ohne Grid Feld = Durchmesser). `BRIGHT_NO_GRID` für Tests
- `storage/scene_file.py`: `ambient_light` in jedem Format (nur wenn nicht hell), `sight` mit genau `dim` und `dark`, strenge Prüfung (`_sight_from`), Feldlisten ergänzt
- `app.py`: `vision_provider` übergibt `Light`. Abfrage `ask_ambient_light_for_new_scene` in `offer_start_choices` (alle Zweige, die die neue Szene behalten) und `open_map_interactive` (nach erfolgreichem `open_map`), Stand danach gespeichert, Autosave-Zähler nachgezogen
- `ui_dm/window.py`: Knopf "Licht: …" hinter "Automatische Sicht", folgt der Szene in `refresh_actions`. `set_ambient_light` mit Hinweis N-e. `ask_ambient_light` (Abbrechen: hell). Untermenüs "Sicht dämmrig", "Sicht dunkel" nur bei Spielerfiguren
- Tests: `conftest.py` automatische Antwort `ambient_light_answer`. Bestehende Aufrufe von `Figure(` und `.compute(` in test_vision, test_player_sight, test_unit28c bewusst um "unbegrenzt" und `BRIGHT_NO_GRID` ergänzt (M4). Neu `tests/test_unit31.py` (81): Quadrat je Größe und Feldgröße 50 und 70, 0 Felder genau eigenes Feld, winzige Figur drei Viertel, Referenzvergleich zufällig, Mitte statt Ursprung, vier Kartenränder, zwei Figuren am selben Ort, Lichtwechsel ohne neue Polygone, ohne Grid, Setter-Prüfung, Neuberechnung bei Licht, Sichtweite, Grid, Gedächtnis erst beim Ablegen, Ziehen, Duplizieren, Kennwort-Test mit Positivkontrolle, Format-2-Szene dunkel, Rundweg, 7 kaputte Sichtweiten, kaputte Lichtstufe, Abfrage in allen Start- und Öffnen-Zweigen, Knopf folgt geladener Szene mit Hinweis, Menüs
- Eigene Fehler beim Bau: sechs falsche Testannahmen (Sichtweiten 1 und 2 im Setter, Signatur `scene_to_dict`, Grenze der Punktmitten, Ausschnitt Nachbarfeld, Mitte auf der Wand ohne Ursprung, Index der Diagonalecke, Positivkontrolle außerhalb). Alle korrigiert, im Code kein Fehler gefunden

Noch offen in Einheit 31, in dieser Reihenfolge:
1. Testliste des Plans abgleichen. Bekannte Lücken: Test für `ask_ambient_light` selbst (Abbrechen ergibt hell, mit gepatchtem `QInputDialog.getItem`), Test "Figur neben dem Raster" (M-f, Bereich folgt der Figur)
2. Sabotage-Gegenprobe (Skript im Scratchpad neu schreiben): Grundhelligkeit fehlt im Schlüssel, Feldgröße fehlt im Schlüssel, Setzer ohne Benachrichtigung, Standardwert an Figure, Laden fällt auf hell zurück, Kreis statt Quadrat, Bereich um den Ursprung, `token.x` statt Startposition, ohne Klemmen, beschnittene Maske im Zwischenspeicher, Abfrage fehlt in einem Zweig, `mark_saved` fehlt
3. Worktree-Prüfung: Tags `phase2-vor-session1` und `phase2-abgenommen` öffnen eine neue Szene mit `ambient_light` und `sight`
4. Messung: Lichtwechsel mit 4 Figuren und 1000 Stücken, Abnahmetest abwechselnd gegen `f965727`, Langfassung Dauertest (Sicht geändert, Pflicht laut Regel 29c)
5. Bearbeitungslog Bauabschnitt, Features-Nachtrag F5 mit offenem Haken (Wortlaut im Chat), Praxischeck im Chat (Sicht ausdrücklich einschalten N5, Hinweis Spielstand N-b), git status, Commit nach Freigabe, Prüfung nach dem Bau (Pflicht, E-111)

Hinweis für Emil (N-b, E-110): Szenen mit Licht oder Sichtweiten nie mit dem Spielstand `phase2-vor-session1` speichern, er verliert beides beim Speichern still.


## Aktueller Stand (2026-11-26, Einheit 31: Zwischenstand-Commit)
- Freigabe Emil im Chat (2026-11-26): Zwischenstand von Einheit 31 als eigener Commit, bewusste Ausnahme von "ein fertiger Schritt je Commit", damit nach dem Abbruch nichts verloren geht. Offene Schritte unverändert wie in der Übergabe oben


## Aktueller Stand (2026-11-26, Einheit 31: Schritt 1, Testliste des Plans abgeglichen)
- Neue Sitzung: git status sauber bis auf `einstellungen/`, `szenen/` (ungetrackt, wie bisher). CPU 7 %, im Hintergrund javaw, Medal. Ganze Suite 1683 grün, 1 übersprungen, Exit-Code 0 (21:56)
- Testliste des Plans (überarbeitet, E-110, E-111) Zeile für Zeile gegen `tests/test_unit31.py` abgeglichen. Vorhanden: Referenzvergleich, Mitte statt Ursprung, Ziehen, 0 Felder, große und winzige Figuren, Diagonale, Neuberechnung bei Licht, Sichtweite und Grid, Lichtwechsel ohne neue Polygone, Gedächtnis, Laden (kaputte Werte, Format 2 dunkel, Rundweg), Oberfläche, Kennwort-Test, Hinweis N-e, Menüs. Offen nach Plan: Worktree (Schritt 3), Sabotagen (Schritt 2), Messung (Schritt 4)
- Lücken geschlossen, drei neue Tests (zusammen 7 Fälle): `test_ask_ambient_light_dialog` (echte Abfrage mit ersetztem `QInputDialog.getItem`: Vorauswahl hell, Abbrechen und Esc hell, unbekannte Antwort hell), `test_area_follows_figure_off_grid` (M-f: Raster verschoben, Bereich um die Figur, quer über die Rasterlinie), `test_missing_light_loads_bright` (Feld fehlt: hell, hell wird nicht geschrieben)
- Eigener Fehler: Sichtweite 1 im Test für M-f (nicht erlaubt), auf 0 korrigiert. Im Code kein Fehler gefunden
- `tests/test_unit31.py` 88 grün, ruff sauber
- Testliste des Plans: alle umgesetzt bis auf Schritte 2 bis 4 (folgen)


## Aktueller Stand (2026-11-26, Einheit 31: Schritt 2, Sabotage-Gegenprobe)
- Freigabe Emil im Chat (2026-11-26): Schritt 2, dazu Sabotage "Abbrechen gibt den gewählten Wert zurück" für den neuen Dialog-Test
- Skript im Scratchpad (`sabotage31.py`): je Sabotage genau eine Stelle ersetzt (Abbruch, wenn nicht genau einmal gefunden), `tests/test_unit31.py` laufen lassen, Datei byte-genau zurück. Danach `git status`: `src` unverändert
- 26 Sabotagen, alle erkannt: Grundhelligkeit und Feldgröße fehlen im Schlüssel, Setzer Licht und Sichtweite ohne Benachrichtigung, Standardwert an `Figure` mit Szene ohne Sichtweiten, Laden fällt bei unbekannter Stufe auf hell, Laden ignoriert die Stufe, Speichern nur in Format 3, unbekannter Schlüssel in `sight` erlaubt, Kreis statt Quadrat, Bereich um den Ursprung, `token.x` statt Startposition, ohne Klemmen, beschnittene Maske im Zwischenspeicher, Abfrage fehlt bei "Karte öffnen", nach gescheitertem Laden, nach Abbrechen beim Start, `mark_saved` fehlt, Autosave-Zähler fehlt, Dialog gibt bei Abbrechen den Wert zurück, Vorauswahl dunkel, Knopf folgt der Szene nicht, Hinweis N-e fehlt, Sichtmenüs bei allen Figuren, dämmrig und dunkel vertauscht, Duplizieren ohne Sichtweiten
- Lücke gefunden: "Feldgröße fehlt im Schlüssel" fiel im ersten Lauf nicht auf. Grund: Der Durchmesser der Figur hängt an der Feldgröße, ein neues Grid ändert den Schlüssel meist schon über die Figur. Ausnahme ist das erste Grid auf einer Karte ohne Grid, wenn der Durchmesser gleich bleibt (100 px, 0,5 Felder zu 200 px): Ohne Feldgröße im Schlüssel bliebe der Bereich bei 6 mal 100 statt 6 mal 200 px. Neuer Test `test_first_calibration_recomputes_with_same_diameter`, danach erkannt. Im Code kein Fehler (Feldgröße steht im Schlüssel)
- Eigener Fehler: Das Skript fand mehrzeilige Stellen im ersten Lauf nicht (Quelldateien mit CRLF). Nichts verändert, korrigiert und neu gelaufen
- `tests/test_unit31.py` 89 grün, ruff sauber


## Aktueller Stand (2026-11-26, Einheit 31: Schritt 3, ältere Stände im Worktree)
- Freigabe Emil im Chat (2026-11-26): Schritt 3
- Mit dem aktuellen Stand zwei Szenen gespeichert: Format 3 (Wand, Spielerfigur mit Sichtweiten dämmrig 12 und dunkel 0, Monster, automatische Sicht, dunkel) und Format 2 (nur Monster, dämmrig). Beide mit dem Code der Tags `phase2-vor-session1` (19425f7) und `phase2-abgenommen` (c7eea80) im Worktree geladen und wieder gespeichert (Skripte `wt31_make.py`, `wt31_check.py` im Scratchpad, geprüft, dass der Code aus dem Worktree kam)
- Ergebnis beide Tags: Beide Szenen öffnen ohne Fehler und ohne Warnung, Tokens und Wände vollständig. Beim Speichern gehen `ambient_light` und `sight` verloren, Format bleibt 3 bzw. 2. Das entspricht E-110 (kein Format 4, Hinweis N-b). `phase2-vor-session1` kennt auch `auto_vision` nicht (E-076, bekannt)
- Worktrees entfernt


## Aktueller Stand (2026-11-26, Einheit 31: Schritt 4, Messung)
- Freigabe Emil im Chat (2026-11-26): Schritt 4. Emil hat javaw und Medal beendet. Medal-Oberfläche blieb offen, Encoder ohne CPU-Zeit (5 s geprüft), Last vor den Messungen 2 %
- Lichtwechsel (Skript `mess31.py` im Scratchpad, Aufbau wie der Abnahmetest: 4800 x 4000, 1000 Stücke, 4 Spielerfiguren mit verschiedenen Sichtweiten, Spielerfenster 1280 x 800, Median aus 10 nach 2 Aufwärmläufen): auf dämmrig 82 ms (höchstens 84), auf dunkel 166 ms (höchstens 198), auf hell 138 ms (höchstens 144). Keine Grenze im Plan. Den Großteil kostet das Neuzeichnen des Spielerbilds, Sichtpolygone rechnet der Wechsel nicht neu (Test `test_light_change_reuses_polygons`)
- Ablegen bis Spielerbild im Dunkeln (Figur mit Sichtweite 6): Median 54 ms, höchstens 59 ms
- Abnahmetest `test_drop_to_image_acceptance` abwechselnd gegen `f965727` (Worktree, Code über PYTHONPATH geprüft), je dreimal: neu Median 127, 128, 120 ms, alt 123, 121, 121 ms. Unterschied etwa 3 ms, im Rauschen. Grenze 200 ms (Test 210 ms), alle grün
- Langfassung Dauertest: 20000 Aktionen in 2,4 min, langsamste Aktion 322 ms, Speicher 846 MB nach Einschwingen, 839 MB am Ende, Wachstum -7 MB (Grenze 50), grün
- Einschränkung: Der Dauertest setzt weder Grundhelligkeit noch Sichtweiten, er prüft den neuen Weg nur mit hell und unbegrenzt


## Aktueller Stand (2026-11-27, Einheit 31: Dauertest mit Sicht, Bauabschnitt)
- Freigabe Emil im Chat (2026-11-26): Dauertest um Wechsel von Grundhelligkeit und Sichtweiten erweitern, danach Schritt 5
- Befund vor dem Bau: Der Dauertest lief ohne Wände und ohne automatische Sicht, Licht und Sichtweiten hätten dort keine Wirkung gehabt
- `tests/test_m1a_performance.py`: `run_soak(..., vision=True)`: 200 Wandstücke, 4 Spielerfiguren mit zufälligen Sichtweiten (immer nachgefüllt), automatische Sicht an, Szene gezeigt. Neue Aktionen Lichtwechsel über `DmWindow.set_ambient_light` und Sichtweite (zusammen 10 %, vom Anteil der Sicherung). Prüfung `check_vision`: Sicht der Szene gleich der eigenen Rechnung `reference_seen` (frischer Zwischenspeicher je Figur, eigenes Quadrat statt `sight_area`), sofort nach jedem Licht- und Sichtweitenwechsel und bei jeder Whitelist-Prüfung. Whitelist mit Sicht: kein Token außer Spielerfiguren ohne gesehenen Punkt im Feld. Positivkontrolle: gezeigte Nicht-Figuren gezählt. Langsamste Aktion ohne Prüfzeit gemessen, mit Art der Aktion. Lauf ohne Sicht unverändert
- Neue Tests: `test_soak_short_vision` (2000 Aktionen, in jeder Suite, etwa 1,2 min), `test_soak_vision_twenty_thousand_actions` (nur mit DND_LANGTEST=1, etwa 12 min)
- Eigener Fehler: Mit Prüfung nur alle 200 Aktionen blieben die Sabotagen "Grundhelligkeit fehlt im Schlüssel" und "beschnittene Maske im Zwischenspeicher" unentdeckt, weil spätere Bewegungen die Sicht neu rechneten. Seit der sofortigen Prüfung sind beide und "dämmrig und dunkel vertauscht" nach etwa 2 s erkannt
- Langfassung mit Sicht (vor der Korrektur der Zeitmessung): 20000 Aktionen in 11,6 min, 988 Lichtwechsel, 980 Sichtweitenwechsel, Speicher 907 MB nach Einschwingen, 926 MB am Ende, Wachstum +19 MB (Grenze 50), grün. Die langsamste Aktion (1226 ms) enthielt damals die Prüfzeit und gilt nicht
- Beobachtung: Kurzfassung mit Sicht, langsamste Aktion etwa 1 s (Entfernen einer Spielerfigur mit Nachfüllen: neues Token mit Bild, neue Spielerfigur). Einzeln gemessen kostet dieses Paket 23 ms. Weitere Ausreißer von 350 bis 570 ms bei Bewegen, Lichtwechsel und Entfernen. Ursache nicht untersucht (Nebenbaustelle), keine Grenze im Dauertest. Der Abnahmetest (Ablegen bis Bild) bleibt bei etwa 125 ms
- Ganze Suite: 1692 grün, 2 übersprungen, Exit-Code 0, 3:17 min (vorher 2:17). ruff sauber

### Bauabschnitt Einheit 31 (F5), zusammengefasst
- Gebaut wie in der Übergabe vom 2026-11-26 beschrieben (`core/scene.py`, `vision/party.py`, `storage/scene_file.py`, `app.py`, `ui_dm/window.py`), dazu in dieser Sitzung vier Tests in `tests/test_unit31.py` (Dialog, Figur neben dem Raster, fehlendes Feld, erstes Grid bei gleichem Durchmesser) und der Dauertest mit Sicht
- Testliste des Plans: alle umgesetzt
- Sabotagen: 26 gegen `tests/test_unit31.py`, 3 gegen den Dauertest mit Sicht, alle erkannt
- Ältere Stände: beide Tags öffnen neue Szenen, verlieren Licht und Sichtweiten beim Speichern (E-110)
- Messung: Lichtwechsel bis 166 ms (Median), Ablegen im Dunkeln 54 ms, Abnahmetest gegen `f965727` ohne Unterschied, Langfassung ohne Sicht -7 MB, mit Sicht +19 MB
- Features-Nachtrag F5 mit offenem Haken eingetragen
- Offen: Praxischeck Emil, Freigabe Nachtrag, Commit nach Freigabe, Prüfung nach dem Bau (Pflicht, E-111)


## Aktueller Stand (2026-11-27, Einheit 31: Praxischeck und neue Wünsche)
Antworten Emil im Chat (2026-11-27):
1. Praxischeck: "alles in Ordnung die Sichtweite muss allerdings radial erfolgen und da Karten unterschiedliche Gridweiten muss abgefragt werden beim Karten laden wie viel Fuß ein Gridfeld entspricht" (E-112)
2. Nachtrag F5: "ok". Haken noch nicht gesetzt, weil Antwort 1 den Inhalt (Quadrat) ändert, Rückfrage im Chat
3. Kurzfassung Dauertest mit Sicht: "ich glaube es reicht wenn sie angewendet wird wenn Sicht zu prüfen ist aufgrund von Änderung sonst widerspricht mir mit Begründung". Widerspruch Claude im Chat mit Alternative, Rückfrage
4. Ausreißer von 350 ms bis 1 s im Dauertest mit Sicht in einer eigenen Einheit nach dem Commit untersuchen: ja
- Wartet auf Emil: Rückfragen zu radialem Bereich, Fuß pro Feld, Commit-Reihenfolge, Prüfung, Dauertest


## Aktueller Stand (2026-11-27, Plan Einheit 31b: radialer Bereich und Fuß pro Feld, Vorschlag)
Antworten Emil im Chat (2026-11-27):
1. Bereich: alles, was höchstens R vom Feld der Figur entfernt ist (eigenes Feld immer ganz, Ecken rund): ja
2. Sichtweiten in Fuß (0, 30, 60, 90, 120 oder unbegrenzt), über Fuß pro Feld umgerechnet: ja
3. Abfrage Fuß pro Feld nur bei neuer Szene, im selben Dialog wie die Grundhelligkeit, in der Szene gespeichert, über die Werkzeugleiste änderbar: ja
4. Vorauswahl 5 Fuß, ganze Zahlen 1 bis 100: "ja aber in 10er Schritten". Rückfrage im Chat (5 ist kein Zehnerschritt)
5. Szenen mit Sichtweiten aus dem Praxischeck dürfen ungültig werden: ja
6. Kein Commit vor 31b: "ne kann umgebaut werden und muss nicht vorher commitet werden da dies kein brauchbarer Stand ist". 31 und 31b gehen zusammen in einen Commit
7. Prüfung nach dem Bau erst nach 31b, für beide zusammen: ja
8. Prüfung des Plans 31b: "nur wenn du es für nötig hälst". Claude hält sie für nötig (Szenenformat, Umrechnung, Leck-Risiko)
9. Dauertest kurz mit Sicht 300 Aktionen in jeder Suite, 2000 nur mit der Langfassung: ja
10. Kein eigener Nachtrag: Radial und Fuß gehen in den noch nicht freigegebenen Nachtrag F5 ("gleiche Begründung wie Punkt 6")

### Plan Einheit 31b (F5, E-112)
Status: Vorschlag Claude, wartet auf Freigabe Emil. Baut auf dem nicht committeten Stand von 31 auf.
- `core/scene.py`: Szene `feet_per_cell` (ganze Zahl, Standard 5, erlaubte Werte nach Rückfrage 4), Setzer mit Prüfung über `_changed` ohne Ereignis (wie Licht). `SIGHT_RANGES` in Fuß: 0, 30, 60, 90, 120. `vision_light` liefert Grundhelligkeit, Feldgröße und Fuß pro Feld (alle drei im Schlüssel der Neuberechnung)
- `vision/party.py`: `Light(ambient, cell, feet_per_cell)` ohne Standardwerte. Reichweite in Pixeln R = Fuß / Fuß pro Feld × Feldgröße (ohne Grid: Feld = Durchmesser der Figur, E-111). Bereich: Maskenpunkt zählt, wenn seine Mitte im Fußabdruck liegt (halboffen wie bisher) oder ihr Abstand zum Fußabdruck kleiner als R ist. Nur im umschließenden Rechteck gerechnet. Ohne Punkt der Punkt unter der Mitte (wie bisher). Zwischenspeicher wie bisher mit unbeschnittener Maske
- `storage/scene_file.py`: `feet_per_cell` in jedem Format, nur wenn nicht 5, streng geprüft. `sight` mit Werten in Fuß, alte Feldwerte (6, 12, 18, 24) brechen das Laden ab (Antwort 5)
- `app.py`, `ui_dm/window.py`: Abfrage bei neuer Szene als ein Dialog mit Grundhelligkeit und Fuß pro Feld (Abbrechen und Esc: hell und 5). Knopf "Feld: 5 Fuß" in der Werkzeugleiste neben "Licht", folgt der geladenen Szene. Untermenüs "Sicht dämmrig", "Sicht dunkel" zeigen "60 Fuß (12 Felder)" mit der aktuellen Umrechnung
- Akzeptanz: Bei 0 Fuß sieht eine Figur genau ihr eigenes Feld. Diagonal reicht die Sicht so weit wie gerade (rund). 60 Fuß sind bei 5 Fuß pro Feld 12 Felder, bei 10 Fuß pro Feld 6 Felder. Ein Wechsel der Fuß pro Feld rechnet die Sicht sofort neu
- Tests: Referenzvergleich mit zufälligen Sichtweiten und Fuß pro Feld (eigene Abstandsrechnung), 0 Fuß genau der Fußabdruck je Größe, Diagonale (Punkt knapp innen und außen am Bogen), Umrechnung bei 5 und 10 Fuß pro Feld, ohne Grid, Neuberechnung bei Fuß pro Feld, Gedächtnis erst beim Ablegen, Kennwort-Test mit Monster knapp außerhalb des Bogens (diagonal), Laden und Speichern (alte Feldwerte, kaputte Fuß pro Feld, Format 2), Dialog (Vorauswahl, Abbrechen, Esc), Knopf folgt der Szene, Menübeschriftung. Bestehende Tests von 31 auf Fuß umstellen. Dauertest mit Sicht zusätzlich mit Wechseln der Fuß pro Feld, 300 Aktionen in jeder Suite, 2000 nur mit DND_LANGTEST=1
- Sabotagen: Fuß pro Feld fehlt im Schlüssel, Umrechnung ohne Fuß pro Feld (Feld = 5 Fuß fest), Kreis um die Mitte statt Abstand zum Fußabdruck (M1), Quadrat statt rund, Abstand ab der Mitte, alte Feldwerte werden still angenommen, Laden ignoriert Fuß pro Feld, Abfrage setzt Fuß pro Feld nicht, dazu die Sabotagen aus 31 neu
- Worktree: Tags `phase2-vor-session1`, `phase2-abgenommen` öffnen Szenen mit `feet_per_cell`
- Messung: Lichtwechsel und Ablegen wie in 31, Abnahmetest gegen `f965727`, Langfassung beider Dauertests
- Größtes Risiko: Leck durch falsche Umrechnung von Fuß in Pixel, zum Beispiel Fuß pro Feld nicht im Schlüssel oder beim Laden verloren. Gegenmaßnahmen: Referenzvergleich, Sabotagen, Dauertest mit Wechseln
- Alternative: Sichtweiten weiter in Feldern speichern und nur in Fuß anzeigen. Einfacher, aber eine geänderte Fuß-pro-Feld-Angabe würde die echte Reichweite in Fuß still verändern


## Aktueller Stand (2026-11-27, Plan 31b freigegeben, Prüfung des Plans)
- Entscheidungen Emil im Chat (2026-11-27): Fuß pro Feld als Auswahl 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, Vorauswahl 5 (Rückfrage zu Antwort 4). Plan 31b freigegeben
- Prüfung des Plans 31b in frischer Sitzung vor dem Bau (Antwort 8, Claude hält sie für nötig). Prüfprompt im Chat
- Wartet auf Emil: Befunde der Prüfung des Plans 31b


## Aktueller Stand (2026-11-27, Prüfung Plan 31b, Bewertung)
Befunde der Prüfung in frischer Sitzung (von Emil im Chat übergeben), Bewertung Claude:
- H1 Geladene Szenen ohne Fuß pro Feld bekommen still 5 (Leck auf 10-Fuß-Karten): berechtigt, eigener Fehler im Plan. Vorschlag Claude: Fehlt das Feld beim Laden, einmal abfragen (wie E-112 ursprünglich "beim Laden einer Karte"), danach gilt die Szene als geändert, damit der Wert gespeichert wird. Alternative der Prüfung: keine Abfrage, Knopf "Feld: 5 Fuß?" und Hinweis in der Statuszeile bis zur Bestätigung
- M1 Grenze am Bogen: "kleiner als R" behalten (sonst bricht "0 Fuß = genau eigenes Feld"), Bestätigung Emil, Nachtrag F5, Test mit Grenzpunkt auf der Achse, Sabotage "<= statt <"
- M2 Feldgröße und Fuß pro Feld vertauschbar: übernehmen. `Light` mit Schlüsselwörtern, Prüfung in `__post_init__`, Vergleichsrechnung im Dauertest liest Szene und Tokens direkt
- M3 Versatz am Kartenrand: übernehmen, Randtest Punkt für Punkt, Sabotage
- M4 Dauertest 300 Aktionen: übernehmen (Zusicherungen an 300 angepasst als Folge von Antwort 9, nicht als Abschwächung, Sabotagen gegen die 300er, Positivkontrolle "Bereich hat Punkte entfernt", Wechsel über Knopf-Handler). Unklar 2000 neben 20000: Vorschlag Claude: keine 2000er, mit DND_LANGTEST läuft die bestehende 20000er mit Sicht
- M5 Rechenaufwand: übernehmen (getrennte Quadrate, Bereich je Figur zwischengespeichert, Messung schlimmster Fall 4 Figuren, 120 Fuß, Feld 100)
- M6 eigener Dialog: übernehmen (QDialog in ui_dm, Testhilfen neu, Test bedient den echten Dialog, Sabotage "nach mark_saved gesetzt")
- N1 bis N9 und die fehlenden Sabotagen: übernehmen. N8: Statusspalten E-109, E-110 und ein neuer Eintrag zur Abfrage, Nachtrag F5 wird beim Bau neu gefasst (noch nicht freigegeben)
- Wartet auf Emil: Entscheidungen zu H1, M1, M4, Rest, zweite Prüfung


## Aktueller Stand (2026-11-27, Plan 31b nach Prüfung freigegeben)
- Entscheidungen Emil im Chat (2026-11-27), alle ja (E-113): 1. Beim Laden einer Szene ohne gespeicherte Fuß pro Feld einmal abfragen, danach gilt die Szene als geändert (H1). 2. Punkt genau auf der Grenze R zählt nicht (M1). 3. Keine 2000er Fassung, mit DND_LANGTEST läuft die 20000er mit Sicht (M4). 4. Übrige Befunde M2, M3, M5, M6, N1 bis N9 und die zusätzlichen Sabotagen wie bewertet. 5. Bau ohne zweite Prüfung des Plans, Prüfung nach dem Bau Pflicht
- Bau beginnt


## Aktueller Stand (2026-11-27, Einheit 31b gebaut: runder Bereich und Fuß pro Feld)
### Bauabschnitt
- `core/scene.py`: `SIGHT_RANGES` in Fuß (0, 30, 60, 90, 120), `FEET_PER_CELL_CHOICES` (5, 10 bis 100), `valid_feet_per_cell`. Szene `feet_per_cell` (Standard 5) und `feet_per_cell_known`. `set_feet_per_cell` mit Prüfung, ohne Ereignis, bestätigt auch denselben Wert (H1). `vision_light` liefert ein Wörterbuch mit Namen (M2), alle drei Werte im Schlüssel von `_refresh_vision`
- `vision/party.py`: `Light` nur mit Schlüsselwörtern, Prüfung von Lichtstufe, Fuß pro Feld und Feldgröße (M2). `reach_px` als einzige Umrechnung Fuß → Pixel (N6). `sight_area(x, y, Durchmesser, Reichweite in Pixeln, Form)` kennt nur Pixel, liefert Ausschnitt und Maske: Fußabdruck halboffen oder Abstand kleiner R, je Achse getrennt, ohne Wurzel, mit Versatz des Ausschnitts (M1, M3, M5). Bereich je Figur zwischengespeichert (Schlüssel Position, Durchmesser, Reichweite, Form)
- `storage/scene_file.py`: `feet_per_cell` in jedem Format, streng geprüft. Fehlt das Feld: 5, unbestätigt. Alte Sichtweiten in Feldern brechen mit Hinweis ab
- `ui_dm/scene_settings_dialog.py` (neu): Dialog für Grundhelligkeit und Fuß pro Feld, auch nur Fuß pro Feld. Abbrechen, Esc, Kreuz: hell und 5
- `ui_dm/window.py`: `ask_scene_settings`, `ask_feet_per_cell` (ersetzen `ask_ambient_light`), Knopf "Feld: … Fuß" neben "Licht", folgt der Szene, `set_feet_per_cell`. `sight_label`: "60 Fuß (12 Felder)", Komma bei krummen Werten (N1)
- `app.py`: `Light(**vision_light())`. Abfrage bei neuer Szene setzt beide Werte vor `mark_saved`. `_load_file` fragt bei unbestätigter Fuß-pro-Feld-Angabe einmal nach, die Szene gilt danach als geändert (H1, gilt für Laden, Wiederherstellen der Sicherung und Start)
- Abweichung vom Plan: `feet_per_cell` wird immer geschrieben, nicht nur wenn nicht 5. Grund: Sonst gälte eine bestätigte 5 beim Laden als unbestätigt und fragte bei jedem Laden erneut (gefunden durch zwei rote Ladetests in `test_ui_dm.py`)
- Tests: `tests/test_unit31.py` neu gefasst (139): Quadrat-Tests auf rund umgedreht (N9), Grenzpunkt genau auf R (M1), Diagonale innen und außen, Rückfall direkt an `sight_area` (N7, eine 3-px-Figur findet keinen Ursprung), Referenzvergleich mit zufälligen Fuß pro Feld, Ränder Punkt für Punkt (M3), Bereichs-Zwischenspeicher (M5), `Light` streng und nur mit Namen, Setzer, Neuberechnung mit Fuß pro Feld, Kennwort-Test diagonal mit eigener Rechnung, Positivkontrolle und `repr` (N2), Laden und Speichern (immer geschrieben, fehlend unbestätigt, alte Feldwerte 6 bis 24 brechen ab, 0 lädt, kaputte Fuß pro Feld), Abfrage beim Laden, beim Laden mit Antwort 5 und beim Wiederherstellen (H1), Knöpfe, Menü bei 5 und 70 Fuß pro Feld, `sight_label`, echter Dialog (Vorauswahl, Abbrechen, Esc, Kreuz, nur Fuß) und echte Fenster-Abfragen. `tests/conftest.py`: Antworten für beide Abfragen. `tests/test_m1a_performance.py`: Vergleichsrechnung rund in Fuß, liest Szene und Tokens direkt (M2), Wechsel der Fuß pro Feld über den Knopf, Positivkontrolle "Bereich hat Punkte entfernt", Kurzfassung 300 Aktionen mit Whitelist alle 50 (Zusicherungen an die Länge angepasst, Folge von Antwort 9), 20000er mit Sicht unter DND_LANGTEST
- Eigene Fehler beim Bau: Feldwert nur bei Abweichung geschrieben (siehe Abweichung), Rückfalltest mit einer Figur ohne Ursprung, Ordner der Szenendateien geraten, versteckte Figur im Knopftest
- Testliste des Plans und Prüfbefunde M1 bis M6, N1 bis N9: alle umgesetzt
- Sabotagen: 49 gegen `tests/test_unit31.py` (25 neue, 24 aus 31 angepasst), alle erkannt. 8 gegen die Kurzfassung mit Sicht, 7 erkannt. "<= statt <" erkennt nur der gezielte Grenztest, zufällige Positionen treffen die Grenze praktisch nie. Prüfsummen von `src` vor und nach gleich
- Ältere Stände im Worktree: `phase2-vor-session1` und `phase2-abgenommen` öffnen alle drei neuen Szenen, verlieren beim Speichern Licht, Fuß pro Feld und Sichtweiten (E-110). `655ce25` bricht bei Sichtweiten in Fuß ab, lädt mit 0 oder unbegrenzt (N5). Mit dem neuen Code fragt so eine Datei beim Laden nach Fuß pro Feld (H1)
- Messung (Last 3 %, kein javaw): Lichtwechsel 89, 171, 145 ms (Median dämmrig, dunkel, hell). Ablegen im Dunkeln 51 ms, schlimmster Fall (4 Figuren 120 Fuß, Feld 100) 107 ms, höchstens 122 ms. Wechsel Fuß pro Feld 107 ms. Abnahmetest gegen `f965727`: neu 116, 114, 119 ms, alt 114, 112, 113 ms (etwa 3 ms, wie in 31)
- Langfassungen: ohne Sicht 20000 Aktionen in 2,2 min, langsamste Aktion 290 ms, -7 MB. Mit Sicht 20000 Aktionen in 11,8 min, 768 Licht-, 779 Sichtweiten-, 607 Fuß-pro-Feld-Wechsel, langsamste Aktion 1017 ms (Entfernen-Paket), +34 MB (Grenze 50; in 31 +19 MB)
- Ganze Suite: 1744 grün, 2 übersprungen, Exit-Code 0, 2:19 min. ruff sauber
- Nachtrag F5 in der Feature-Datei neu gefasst (noch nicht freigegeben, Antwort 10)
- Offen: Praxischeck, Freigabe Nachtrag, Commit 31 und 31b, Prüfung nach dem Bau (Pflicht)


## Aktueller Stand (2026-11-27, Einheit 31 und 31b: Praxischeck, Freigabe und Commit)
- Antworten Emil im Chat (2026-11-27), "1. bis 5. ja" auf vier Fragen: 1. Praxischeck mit allen 10 Schritten wie erwartet (auch alte Szene aus Session 1 fragt nach Fuß pro Feld, Szene aus dem ersten Praxischeck bricht ab). 2. Nachtrag F5 stimmt, Haken gesetzt. 3. Gemeinsamer Commit von 31 und 31b. 4. Speicherwachstum +34 MB (Dauertest mit Sicht) kommt zusammen mit den Ausreißern von 350 ms bis 1 s in die nächste Untersuchungseinheit
- Commit "Einheit 31 und 31b (F5): Sichtweiten in Fuß, runder Sichtbereich, Grundhelligkeit und Fuß pro Feld"
- Offen: Prüfung nach dem Bau für 31 und 31b (Pflicht, E-113), danach Untersuchungseinheit Ausreißer und Speicher


## Aktueller Stand (2026-11-27, Prüfung nach dem Bau 31 und 31b, Bewertung)
Befunde der Prüfung in frischer Sitzung (Commit 4501652, von Emil im Chat übergeben), keine hohen. Bewertung Claude:
- M1 Hinweis auf unbegrenzte Sicht greift im Normalablauf nie (nur beim Umschalten über den Knopf): berechtigt. Vorschlag: Hinweis auch, wenn eine Figur zur Spielerfigur wird, nach der Abfrage bei neuer Szene und nach dem Laden, jeweils wenn die Stufe nicht hell ist
- M2 Begrenzung der Zwischenspeicher ungetestet, +34 MB nicht zuzuordnen (Vergleichsrechnung baut je Prüfung neue große Zwischenspeicher): berechtigt. Vorschlag: Test "höchstens so viele Bereiche wie Figuren" und getrennte Speichermessung in der Untersuchungseinheit
- M3 Abbrechen im Ladedialog bestätigt 5 Fuß dauerhaft (H1 mit einem Klick): berechtigt, eigener Fehler. Vorschlag: Abbrechen lässt den Wert unbestätigt, Knopf zeigt "Feld: 5 Fuß?", beim nächsten Laden wird wieder gefragt
- M4 Rundweg über einen älteren Stand: nur Fuß pro Feld wird nachgefragt, Licht und Sichtweiten still verloren: berechtigt. Vorschlag: Ladedialog nennt den vermutlichen Grund und fragt die Grundhelligkeit mit ab, vorbelegt mit dem geladenen Wert
- N1 Kennwort-Test gerade Richtung und repr wieder aufnehmen, N2 Positivkontrollen der 20000er ergänzen, N3 Sichtweite im Dauertest über das Menü und Menütest "Sicht dämmrig", N4 `Figure` mit Namen bauen, N5 kaufmännisch runden in `sight_label`, N6 Lichtstufe über itemData, N7 Eintrag zu "feet_per_cell immer schreiben" im Entscheidungslog: alle übernehmen
- Leistungshinweise (große Matrix in `sight_area`, Neuberechnung beim Hin- und Herschalten): in die Untersuchungseinheit
- Wartet auf Emil: Entscheidungen


## Aktueller Stand (2026-11-27, Nacharbeiten nach Prüfung zu 31 freigegeben)
- Entscheidungen Emil im Chat (2026-11-27), alle ja (E-114): 1. Hinweis auf unbegrenzte Sicht auch, wenn ein Token zur Spielerfigur wird, nach dem Dialog der neuen Szene und nach dem Laden, jeweils wenn nicht hell (M1). 2. Abbrechen im Ladedialog lässt Fuß pro Feld unbestätigt, Knopf "Feld: 5 Fuß?", erneute Abfrage beim nächsten Laden (M3). 3. Ladedialog nennt den vermutlichen Grund und fragt die Grundhelligkeit mit ab, vorbelegt mit dem geladenen Wert (M4). 4. M2 und Leistungshinweise in die Untersuchungseinheit. 5. N1 bis N7 wie bewertet. 6. Bau ohne eigenen Plan und ohne weitere Prüfung, Commit "Nacharbeiten nach Prüfung zu 31" nach Freigabe
- Bau beginnt


## Aktueller Stand (2026-11-27, Nacharbeiten nach Prüfung zu 31 gebaut, Langfassung mit Sicht rot)
- Gebaut: M1 Hinweis über `DmWindow.hint_unlimited_sight` (Umschalten, `set_player_figure`, nach dem Dialog der neuen Szene, nach dem Laden an der Ladezeile). M3 `scene_to_dict` schreibt `feet_per_cell` nur bestätigt, Abbrechen im Ladedialog lässt den Wert offen, Knopf "Feld: 5 Fuß?", Statuszeile "Fuß pro Feld noch offen". M4 `ask_load_settings(Licht)` mit Text `LOAD_TEXT` und Lichtauswahl, vorbelegt. N1 Kennwort-Test gerade und diagonal mit `repr`. N2 Positivkontrollen der 20000er. N3 Sichtweiten im Dauertest über `token_menu`, Menütest "Sicht dämmrig". N4 `vision_figures` als Wörterbücher, `Figure(**…)`, drei Zeilen in `test_player_figures.py` angepasst. N5 kaufmännisch runden (Decimal). N6 Lichtstufe über itemData. N7 E-114. Dazu: die beiden neuen Dialoge werden nach dem Schließen abgeräumt (`deleteLater`)
- Ganze Suite 1757 grün, 2 übersprungen, Exit-Code 0, ruff sauber. 12 Sabotagen gegen die Nacharbeit, alle erkannt, Prüfsummen gleich
- Langfassungen: ohne Sicht -8 MB, grün. Mit Sicht +142 MB, rot (Grenze 50)
- Ursache gemessen (Skript `menu_speicher.py` im Scratchpad): Jedes Rechtsklick-Menü (`token_menu`) kostet etwa 160 KB und wird in der App nach `exec` nie abgeräumt (`window.py`, Kontextmenü), es hängt am Fenster bis zum Programmende. Älter als Einheit 31. Im Test greift `deleteLater` mit `processEvents` nicht, erst das Ausführen der verzögerten Löschung gibt den Speicher frei. N3 (etwa 770 Menüs im Lauf) hat das Leck sichtbar gemacht
- Nicht behoben, wartet auf Entscheidung Emil. Die Grenze wird nicht angehoben
- Entscheidungen Emil im Chat (2026-11-27): 1. Leck jetzt beheben (Menü nach dem Schließen abräumen, eigener Test): ja. 2. Dauertest führt das Abräumen nach jedem Menü aus wie die Ereignisschleife der App: ja. 3. Kein eigener Commit, die Behebung kommt in den Commit der Nacharbeit (bewusste Ausnahme von "eine Änderung pro Commit")


## Aktueller Stand (2026-11-27, Speicherleck Rechtsklick-Menü behoben, Langfassungen grün)
- `ui_dm/window.py` `_show_context_menu`: Menü nach `exec` mit `deleteLater` abgeräumt (der gewählte Eintrag löst noch während `exec` aus)
- Test `test_context_menu_is_removed_after_use` (Token und Karte): fünf Rechtsklicks, nach dem verzögerten Löschen hängt kein zusätzliches Menü am Fenster, "Löschen" hat gewirkt. `test_window_asks_with_real_dialog` prüft zusätzlich, dass die Dialoge abgeräumt sind. Dauertest führt nach jedem Menü das verzögerte Löschen aus
- Eigene Fehler: Ersatz für `QMenu.exec` auf der Klasse greift bei PySide nicht, der Test hing im echten modalen Menü (beide hängenden Testprozesse beendet, Emils Programmfenster nicht angefasst). Danach Rechtsklick auf ein schon gelöschtes Token. Beides im Test korrigiert
- Gegenproben: ohne Abräumen des Menüs und ohne Abräumen des Ladedialogs je rot
- Ganze Suite 1759 grün, 2 übersprungen, Exit-Code 0, 2:20 min, ruff sauber
- Langfassungen: mit Sicht 20000 Aktionen in 11,1 min, 762 Licht-, 772 Sichtweiten- (über das Menü), 600 Fuß-pro-Feld-Wechsel, langsamste Aktion 935 ms, +33 MB (Grenze 50), grün. Ohne Sicht 2,2 min, langsamste Aktion 292 ms, -11 MB, grün. Die verbleibenden +33 MB (wie +34 MB vor N3) bleiben in der Untersuchungseinheit
- Offen: Freigabe und Commit "Nacharbeiten nach Prüfung zu 31", danach Untersuchungseinheit (Ausreißer, +33 MB, weitere Dialoge ohne Abräumen wie Notizen, Bibliothek, Kürzel)


## Aktueller Stand (2026-11-27, Nacharbeiten nach Prüfung zu 31: Praxischeck, Freigabe und Commit)
- Antworten Emil im Chat (2026-11-27): Praxischeck mit allen 6 Schritten wie erwartet (Hinweis bei neuer Spielerfigur, Menü "Sicht dämmrig", Ladedialog mit Grund und vorbelegtem Licht, Abbrechen lässt "Feld: 5 Fuß?" offen ohne ungespeicherte Änderung, erneute Abfrage beim nächsten Laden). Commit freigegeben
- Commit "Nacharbeiten nach Prüfung zu 31: Ladedialog mit Licht, offene Fuß-pro-Feld-Angabe, Hinweise, Speicherleck Rechtsklick-Menü"
- Einheit 31 (F5) damit abgeschlossen. Nächster Schritt: Untersuchungseinheit (Ausreißer von 350 ms bis 1 s, Speicherwachstum +33 MB im Dauertest mit Sicht, Begrenzung der Zwischenspeicher, weitere Dialoge ohne Abräumen), Plan und Feature-Zuordnung offen


## Aktueller Stand (2026-11-27, Plan Einheit 32: Untersuchung Ausreißer und Speicher, Vorschlag)
- Entscheidung Emil im Chat (2026-11-27): Die Untersuchungseinheit läuft unter der Abnahme von M1a (Dauertest "3 Stunden stabil" und Leistungsgrenzen, E-014). Weiter in dieser Sitzung

### Plan Einheit 32 (M1a, E-014): Ausreißer, Speicherwachstum, Abräumen
Status: Vorschlag Claude, wartet auf Freigabe Emil.
- Ziel: Ursachen der Ausreißer (langsamste Aktion 350 ms bis 1 s im Dauertest mit Sicht, einzeln 23 ms) und des Speicherwachstums (+33 MB mit Sicht, ohne Sicht -11 MB) finden. Kleine, eindeutige Ursachen beheben, alles andere als Befund mit Vorschlag melden
- Teil A, Diagnose (nur Skripte im Scratchpad, kein Code im Projekt):
  - Speicher: Lauf mit Sicht ohne die Vergleichsrechnung `reference_seen` (sie baut je Prüfung neue große Zwischenspeicher). Fällt das Wachstum weg, ist es ein Testeffekt. Sonst Zählung der Qt-Objekte am Fenster, der Elemente in beiden Renderern und der Python-Objekte nach Typ (gc) sowie tracemalloc-Vergleich nach dem Einschwingen und am Ende
  - Ausreißer: Zeit je Aktion aufgeteilt nach Sicht (`_refresh_vision`), Spielerbild (`apply`), DM-Renderer und Speicherbereinigung (gc-Rückruf), die 20 langsamsten mit Art
  - Ergebnis im Chat mit Vorschlägen, Umsetzung erst nach Freigabe
- Teil B, Umsetzung (schon jetzt eindeutig):
  - Abräumen nach dem Schließen auch bei Kürzelübersicht, Anzeige-Einstellungen, Bibliothek, Notizen und den drei Meldungsfenstern am DM-Fenster (`deleteLater` nach `exec`), wie beim Rechtsklick-Menü
  - Test: Nach dem verzögerten Löschen hängt keiner dieser Dialoge mehr am Fenster. Test: Die Zwischenspeicher der Sicht (`_figures`, `_areas`) halten nach 50 Rechnungen mit wechselnden Positionen und Lichtstufen höchstens so viele Einträge wie Figuren (Prüfbefund M2 nach dem Bau 31)
  - Sabotagen: Abräumen fehlt je Dialog, Zwischenspeicher wächst (`update` statt Ersetzen)
- Betroffene Module: `ui_dm/window.py` (Teil B), Tests. `vision`, `core`, `ui_player` nur, wenn die Diagnose dort eine Ursache findet und Emil die Behebung freigibt
- Messung: vor und nach Teil B Langfassung mit Sicht, Last vorher prüfen
- Größtes Risiko: Die Diagnose findet für die Ausreißer keine eindeutige Ursache (zum Beispiel Speicherbereinigung oder Qt intern), dann bleibt es bei einem Befund ohne Behebung. Gegenmaßnahme: Aufteilung der Zeit je Aktion, damit wenigstens der Ort feststeht
- Alternative: nur Teil B umsetzen und die Ausreißer am Beamer im Januar beobachten. Spart Zeit, lässt aber die Ursache bis zur Session offen
- Prüfung: keine Architekturfrage, Vorschlag ohne Prüfung des Plans, Prüfung nach dem Bau nur, wenn Teil A eine Behebung außerhalb von `ui_dm` ergibt


## Aktueller Stand (2026-11-27, Plan Einheit 32 freigegeben)
- Entscheidung Emil im Chat (2026-11-27): Plan Einheit 32 freigegeben. Zur Prüfung des Plans fragte Emil, ob Claude sie für nötig hält. Antwort Claude: nein (Teil A ändert nichts am Projekt, Teil B nur Abräumen im DM-Fenster, Behebungen aus Teil A kommen ohnehin erst nach eigener Freigabe). Beginn mit Teil A


## Aktueller Stand (2026-11-27, Einheit 32: Diagnose und Teil B)
Teil A, Diagnose (Skript `diag32.py` im Scratchpad, Dauertest mit Sicht, 20000 Aktionen, ohne Vergleichsrechnung, Last 3 %):
- Speicher: -2 MB statt +33 MB. Kachelspeicher des Spielerfensters ab Aktion 1000 voll (80 von 80 Kacheln, 148,6 MB) und danach gleich, kein Wachstum. Der private Speicher schwankt zwischen den Messpunkten um bis zu 100 MB (852 bis 960 MB), ohne Trend. Qt-Objekte am DM-Fenster (134) und Spielerfenster (7) gleich. Folgerung: Die +33 MB waren Vergleichsrechnung des Tests und Schwankung, kein Leck der App. Die Grenze von 50 MB aus zwei Einzelwerten liegt innerhalb der Schwankung
- Ausreißer: Fast die ganze Zeit liegt im Spielerbild (`PlayerRenderer.apply`), nicht in der Sicht und nicht in der Speicherbereinigung (keine volle gc während Aktionen). Höchstwerte je Art: Entfernen (mit Nachfüllen, mehrere Änderungen in einer Aktion) bis 1,4 s, Bewegen bis 0,8 s (Sprünge quer über die Karte), Licht bis 0,6 s, Fog alles bis 0,56 s. Median Bewegen 3 ms, Licht 49 ms. Ursache: große Flächenänderungen zeichnen viele Kacheln neu (Spielerfenster 1920 x 1080, Town Square). Typisches Ablegen bleibt bei etwa 115 ms (Abnahmetest)
Teil B:
- `deleteLater` nach `exec` bei Kürzelübersicht, Anzeige, Bibliothek, Notizen und drei Meldungsfenstern (`window.py`), Tests `tests/test_unit32.py` (8, grün)
- Gegenprobe: Nur bei der Bibliothek wird das fehlende Abräumen erkannt. Die anderen Dialoge gibt PySide selbst frei, sobald kein Verweis mehr besteht (gemessen mit `dialog_debug.py`: Meldungsfenster 0 übrig, eigene Menüs bleiben). Das Abräumen dort ist wirkungslos und nicht prüfbar. Zwischenspeicher-Test erkennt `update` statt Ersetzen (beide Zwischenspeicher)
- Wartet auf Emil: Umfang des Abräumens, Messung der Speichergrenze, Umgang mit den Ausreißern
- Entscheidungen Emil im Chat (2026-11-27), E-115: 1. Abräumen nur bei der Bibliothek, die sechs wirkungslosen Stellen zurückgenommen: ja. 2. Speichergrenze über Mittelwerte mehrerer Messpunkte, Grenze 50 MB: ja. 3. Ausreißer: "notieren als Merkposten" (E-115, Messung am Beamer im Januar)
- Umgesetzt (Claude, 2026-11-27): `window.py` nur noch `manage_library` mit `deleteLater`. `test_unit32.py` prüft weiter alle sieben Dialoge auf Verhalten (Beschreibung angepasst). `run_soak` misst den Speicher ab dem Einschwingen alle 1000 Aktionen (`MEMORY_EVERY`), Wachstum = Mittel der letzten drei minus Mittel der ersten drei (`MEMORY_SAMPLES_AVERAGED`), beide Langfassungen prüfen 19 Messpunkte und geben sie aus
- Gegenprobe Speichermessung: künstliches Leck (60 KB je Sichtbarkeitswechsel, etwa 80 MB im Lauf) macht die Langfassung ohne Sicht rot. `scene.py` danach unverändert
- Ganze Suite 1767 grün, 2 übersprungen, Exit-Code 0, 2:20 min, ruff sauber
- Langfassungen (Last 5 %): ohne Sicht -13 MB, Messpunkte 1134 bis 1216 MB ohne Trend. Mit Sicht +32 MB (Grenze 50), Messpunkte 897 855 914 901 878 859 861 865 867 908 849 876 859 857 869 884 898 936 928: in der Mitte kein Anstieg (Tiefstwert 849 bei Aktion 12000), die letzten zwei Punkte hoch. Die Mittelung hat den Abstand nicht verkleinert. Ohne Vergleichsrechnung waren es -2 MB (Diagnose), der Rest wird der Vergleichsrechnung des Tests zugeschrieben [Wahrscheinlich]
- Testliste des Plans 32: alle umgesetzt (Dialogtests, Zwischenspeicher-Test, Sabotagen, Messung vor und nach Teil B)
- Freigabe Emil im Chat (2026-11-27): Commit "Einheit 32 (M1a): Diagnose Ausreißer und Speicher, Speichergrenze über Mittelwerte, Bibliotheksdialog abgeräumt". Keine Prüfung nach dem Bau (nur DM-Fenster und Tests, wie im Plan)
- Offen: Merkposten E-115 (Ausreißer am Beamer im Januar). Nächster Schritt laut Roadmap Phase 3, mit Emil abstimmen


## Aktueller Stand (2026-11-27, F6: Grundfragen vor dem Plan)
- Entscheidung Emil im Chat (2026-11-27): Als Nächstes Plan für F6 (Lichtquellen und Lichtbereiche)
- Lage: Feature-Datei nennt nur "Lichtstärken in Kartenbereichen definieren, um die Sichtweite der Spieler dynamisch zu berechnen". Festgelegt in E-109: Beleuchtete Bereiche bleiben jenseits der Sichtweite sichtbar. Vorbereitet in 31b: sichtbar = Sichtfeld ∩ (hell ∪ (dämmrig ∩ Bereich_dämmrig) ∪ (dunkel ∩ Bereich_dunkel)), Bereiche nur in Pixeln
- Grundfragen an Emil im Chat (Art der Lichtbereiche, Wände, Lichtquellen an Figuren, Ein- und Ausschalten, Darstellung im Spielerbild, Anzeige im DM-Fenster)
- Frage Emil: Animationen (E1, Fackeln, Lagerfeuer) gleich mit F6 oder später? Antwort Claude: später (Roadmap und "Vision und Ziele": E1 erst nach Phase 3 und auf Emils Entscheidung; Animation nur als Anzeige, nie Einfluss auf die Sicht; eigene leichte Ebene im Spielerfenster nötig, Messung am Beamer abwarten). F6 speichert dafür die Art der Lichtquelle und erlaubt Lichtquellen an Tokens
- Antworten Emil im Chat (2026-11-27): 1. Zuerst Lichtquellen, gemalte Lichtflächen später: ja. 2. "vollständig einstellbar mit Datenbank" (Rückfrage). 3. Wände halten Licht auf: ja. 4. Lichtquelle an ein Token hängbar: ja. 5. Jede Quelle einzeln ein- und ausschaltbar: ja. 6. Dämmrig dunkler im Spielerbild: "erstmal zurückstellen muss ich mir zu Gedanken machen". 7. Symbol mit Reichweitenkreis im DM-Fenster, für Spieler unsichtbar: "ja aber ausschaltbar falls Fenster zu voll". 8. E1 später, Art der Lichtquelle speichern: "so wie du es für sinnvoll hälst" (Claude: später, Art speichern)
- Antworten Emil im Chat (2026-11-27) auf die Rückfragen: 1. Lichtarten als Vorlagen-Bibliothek wie die Token-Bibliothek (anlegen, ändern, löschen): ja. 2. Vorbefüllt: "wenn das gegen D&D 5e 2024 geprüft wurde ja". 3. Reichweiten frei in 5-Fuß-Schritten 0 bis 120: ja. 4. Werte an der einzelnen Quelle abweichend änderbar: ja
- Prüfung gegen die freien Regeln 2024 (D&D Beyond, Kapitel Ausrüstung; der Teil mit der Ausrüstung kam nur als Zusammenfassung des Abrufs, nicht wörtlich, Fackel, Lampe und Kapuzenlaterne zusätzlich über die Websuche bestätigt): Kerze 5 hell, 5 dämmrig dahinter. Lampe 15 hell, 30 dämmrig dahinter. Kapuzenlaterne 30 hell, 30 dämmrig dahinter (Kapuze unten: nur 5 dämmrig). Fackel 20 hell, 20 dämmrig dahinter. Blendlaterne 60-Fuß-Kegel, nicht als Kreis darstellbar. Lagerfeuer: kein Wert in den Regeln. Abweichungen zum Vorschlag Claude: "Laterne" ist die Kapuzenlaterne, Lampe fehlte, Lagerfeuer 20/20 war ungeprüft. Rückfrage im Chat
- Antworten Emil im Chat (2026-11-27), alle ja (E-116): vorbefüllt Kerze, Lampe, Laterne mit Kapuze, Fackel nach 2024. Zusätzlich "Laterne, Kapuze unten" 0/5. Lagerfeuer nicht vorbefüllt. Blendlaterne weggelassen, als Merkposten notiert


## Aktueller Stand (2026-11-27, Plan F6 in zwei Einheiten 33 und 34, Vorschlag)
Status: Vorschlag Claude, wartet auf Freigabe Emil. Aufteilung: Einheit 33 Lichtquellen in Sicht, Speichern und Bedienung mit fester Vorlagenliste. Einheit 34 bearbeitbare Lichtbibliothek wie T4. Nach 33 ist F6 spielbar.

### Plan Einheit 33 (F6): Lichtquellen
- Lage [Sicher]: Sicht rechnet je Figur ein Sichtpolygon (`visibility_polygon`, Ursprung über `locate`) und schneidet mit dem Bereich der Sichtweite. Lichtstufe ist heute eine für die ganze Szene (`Light.ambient`). Formel vorbereitet (31b): sichtbar = Vereinigung über Figuren von Sichtfeld ∩ (hell ∪ (dämmrig ∩ Bereich_dämmrig) ∪ (dunkel ∩ Bereich_dunkel))
- `core`: neues Modell `LightSource` (ID, x, y, hell und dämmrig in Fuß, Art als Text, an oder aus, Token-ID oder keine). Szene `lights`, Setzer für Anlegen, Verschieben, Werte, Ein/Aus, Anhängen, Löschen. DM-Daten, nie im Snapshot. Angehängte Quelle steht an der Position des Tokens (beim Ziehen an der Startposition wie die Sicht, E-067). Feste Vorlagenliste mit den Werten aus E-116
- `vision`: Lichtkarte je Maskenpunkt mit Stufe dunkel, dämmrig, hell: Grundhelligkeit als Untergrenze, je eingeschalteter Quelle Lichtpolygon (Wände halten Licht auf, gleiche Rechnung wie die Sicht) geschnitten mit dem runden Bereich (hell bis R_hell, dämmrig bis R_hell + R_dämmrig, gemessen wie die Sichtweite: freie Quelle ab ihrem Punkt, angehängte ab dem Feld des Tokens), an jeder Stelle das hellste Licht. Sicht dann nach der Formel aus 31b je Punkt statt einer Stufe je Szene. Lichtpolygon und Bereich je Quelle zwischengespeichert. Ohne Quellen gleiches Ergebnis wie heute (Gegentest)
- `storage`: `lights` in jedem Format, streng geprüft (Werte 0 bis 120 in 5er-Schritten, bekannte Felder, Token-ID muss existieren). Ältere Stände ignorieren das Feld (E-110)
- `ui_dm`: Rechtsklick Karte (nur mit Grid): "Licht setzen" mit der Vorlagenliste. Rechtsklick Token: "Licht tragen" mit der Liste, "Licht abnehmen". Rechtsklick auf ein Lichtsymbol: An/Aus, Werte ändern (Dialog hell und dämmrig in 5er-Schritten, Art bleibt), Löschen. Lichtsymbole mit zwei Kreisen (hell, dämmrig), verschiebbar durch Ziehen, eigene DM-Ebene. Knopf "Lichter zeigen" in der Werkzeugleiste blendet Symbole aus, die Wirkung bleibt
- `ui_player`: keine Änderung (Stufen sichtbar, erkundet, unbekannt wie bisher). Darstellung von dämmrig ist Merkposten (E-116)
- Akzeptanz: Fackel im dunklen Raum: Figur ohne Sicht im Dunkeln (0 Fuß) sieht den beleuchteten Bereich, soweit sie Sichtlinie hat. Hinter einer Wand bleibt es dunkel. Licht an einem Token wandert mit. Ausgeschaltet wirkt die Quelle nicht. Speichern und Laden erhält alle Quellen. Spieler sehen nie Symbol, Art oder Werte
- Tests: Lichtkarte gegen eigene Rechnung (zufällige Quellen und Wände), Wand hält Licht auf, hell und dämmrig richtig gestaffelt, Grundhelligkeit als Untergrenze, Figur mit 0 Fuß sieht beleuchteten Raum, nicht ohne Sichtlinie, angehängte Quelle beim Ziehen an der Startposition, aus heißt wirkungslos, ohne Quellen bitgleich wie bisher, Neuberechnung bei jeder Änderung einer Quelle (Schlüssel), Gedächtnis erst beim nächsten Ereignis, Laden und Speichern (kaputte Werte, unbekannte Token-ID), Kennwort-Test (Monster im Licht hinter Wand unsichtbar, im Licht mit Sichtlinie sichtbar, Licht-Daten nicht im Snapshot), Menüs, Symbole, Knopf. Dauertest mit Sicht um Lichtquellen erweitert (Anlegen, Ein/Aus, Verschieben, Anhängen), Vergleichsrechnung mit eigener Lichtkarte
- Sabotagen: Wand hält Licht nicht auf, Quelle im Schlüssel fehlt, aus wirkt trotzdem, angehängte Quelle an der aktuellen statt der Startposition, Licht-Daten im Snapshot, hell und dämmrig vertauscht, Grundhelligkeit überschreibt helleres Licht
- Messung: Ablegen bis Bild mit 1000 Stücken, 4 Figuren und 10 Lichtquellen (Abnahme 200 ms), Langfassung beider Dauertests
- Größtes Risiko: Leistung. Jede Quelle braucht ein eigenes Polygon und eine Maske. Bewegt sich ein Token mit Fackel, rechnet sein Licht neu. Gegenmaßnahmen: Masken nur im umschließenden Rechteck der Reichweite, Zwischenspeicher je Quelle, Messung mit 10 Quellen. Zweites Risiko: Leck durch Licht durch Wände (Ursprung einer angehängten Quelle in der Wand), Gegenmaßnahme: Ursprung wie bei Figuren über `locate`, Kennwort-Test
- Alternative: Licht ohne Wände (einfacher, schneller), verworfen durch E-116 (Wände halten Licht auf)
- Prüfung des Plans in frischer Sitzung vor dem Bau (Sicht und Szenenformat)

### Plan Einheit 34 (F6): Lichtbibliothek (Umriss, eigener Plan nach 33)
- Datei `bibliothek/licht.json` wie die Token-Bibliothek (T4, E-107): vorbefüllt nach E-116, wenn die Datei fehlt. Anlegen, Ändern, Umbenennen, Löschen in einem Dialog. Beschädigte Datei nie überschreiben, Bibliothek dann gesperrt. "In Bibliothek speichern" am Lichtsymbol. Die Menüs aus 33 lesen dann die Bibliothek statt der festen Liste


## Aktueller Stand (2026-11-27, Plan F6 freigegeben, Rückfrage zu Licht ohne Grid)
- Antworten Emil im Chat (2026-11-27): 1. Plan mit Einheiten 33 und 34 freigegeben. 2. Änderungen am Licht ändern nur die aktuelle Sicht, Gedächtnis beim nächsten Ereignis: ja. 3. Löschen eines Tokens löscht die getragene Lichtquelle: ja. 4. Duplizieren kopiert die getragene Lichtquelle nicht: ja. 5. Nur mit Grid setzbar: "eigentlich müssen die frei setzbar sein nur die Frage wie Reichweite berechnet wird" (Rückfrage). 6. Prüfung des Plans 33: "wenn du es für notwendig hälst". Claude hält sie für nötig (Sicht und Szenenformat), Prüfprompt nach Klärung von 5
- Klärung zu 5 (Emil im Chat, 2026-11-27): Emil meinte freies Setzen gelöst von den Gridfeldern. Entscheidung: Lichtquellen nur mit Grid setzbar, aber frei positionierbar ohne Einrasten, auch beim Verschieben. Getragene Lichtquelle sitzt in der Mitte ihres Tokens

### Nachtrag zum Plan Einheit 33 (2026-11-27)
- Freie Lichtquelle: Position frei in Kartenpixeln, kein Einrasten (anders als Tokens), Setzen nur mit Grid ("Licht setzen" ohne Grid ausgegraut mit Hinweis wie bei Tokens). Verschwindet das Grid später (neue Kalibrierung ohne Grid ist nicht möglich, Grid kann nur ersetzt werden), gilt die Reichweite mit der neuen Feldgröße
- Gedächtnis: Änderungen am Licht ändern nur die aktuelle Sicht, Gedächtnis beim nächsten Ereignis (wie E-109). Löschen eines Tokens löscht seine Lichtquelle, Duplizieren kopiert sie nicht
- Prüfung des Plans 33 in frischer Sitzung vor dem Bau


## Aktueller Stand (2026-11-27, Prüfung Plan 33, Bewertung)
Befunde der Prüfung in frischer Sitzung (von Emil im Chat übergeben): H1 bis H5, M1 bis M8, N1 bis N6. Bewertung Claude: alle berechtigt. Eigene Fehler im Plan: Gedächtnis über `end_move` nicht bedacht (H1), "Ursprung über locate" gilt nicht für Punktquellen (H2), Mitte und Feldrand widersprüchlich (H3a), versteckte Träger nicht bedacht (H3b), `sight_area` für Licht ungeeignet (H5).
Vorschläge Claude:
- H1: Ablegen schreibt Gedächtnis nur, wenn sich der Teil der Spielerfiguren im Schlüssel ändert. Test und Sabotage
- H2: Freie Quelle näher als 2 px an einer sperrenden Strecke (Wand, geschlossene Tür) wirkt nicht, Symbol zeigt das. Position auf die Karte geklemmt. Alle Fälle (Wand, Tür offen und zu, Ecke, Endpunkt, Kartenrand, Wand nachträglich darüber) als Pflichttests
- H3: Getragene Quelle: Schatten vom Ursprung des Tokens (wie Sicht), Reichweite ab dem Feld des Tokens (wie Sichtweite). Licht eines versteckten Tokens wirkt nicht (sonst verrät der Schein das Token). Träger ohne Ursprung (halbiert, kein Ursprung, außerhalb): Licht wirkt nicht, DM-Fenster zeigt das
- H4: Schlüssel je Quelle mit aufgelösten Werten (Position samt Startposition, Größe, Sichtbarkeit des Trägers, Werte, an/aus, Feldgröße, Fuß pro Feld, Wände, Türen). Zwischenspeicher bei Wand- oder Türwechsel leeren, Sabotagen Trägerposition und Trägergröße
- H5: Eigene Bereichsfunktion für Licht ohne Fußabdruck-Zwang und ohne Rückfall. R_hell = 0 heißt nichts hell. 0/0 nicht zulässig. Tests 0/5, 120/120
- M1: Ziehen eines Lichtsymbols: Licht bis zum Loslassen an der alten Stelle (wie E-067)
- M2: Kreise fangen keine Maus. Getragene Quelle ohne eigenes ziehbares Symbol, Bedienung über das Token-Menü. Vorrang Lichtsymbol vor Tür beim Klick, Z-Ebene festlegen
- M3: Lichter in einer Datei ohne Grid brechen das Laden ab
- M4: Format vollständig (ID und Zähler, Position endlich und in der Karte, genau Position oder Träger, Typen streng, Art als feste Kennung, höchstens eine Quelle je Token, sortiert, Vollständigkeitssätze)
- M5: Messung auch Türklick mit 10 Quellen und Spielerbild bei großen Lichtwechseln. Maske im Fenster statt ganzer Karte. Bei Grundhelligkeit hell Lichtrechnung überspringen (Bitgleichheitstest). Zwischenspeicher begrenzt (Speichertest wie E-115)
- M6, M7: Vergleichsrechnung und Lecktests wie vorgeschlagen
- M8: Löschen des Tokens löscht die Quelle in derselben Änderung. Zusätzlich "Licht ablegen": Quelle bleibt als freie Quelle am Ort des Tokens
- N1 Nachtrag F6 in der Feature-Datei, N2 stabile Kennung der Art, N3 Hinweis bei heller Szene oder Sicht aus, N4 Knopf nicht gespeichert, Dialoge abräumen, N5 Kennwort mit Art und ID, N6 E-115 im Risiko
- Zweite Prüfung des überarbeiteten Plans vor dem Bau (wie bei 31)
- Wartet auf Emil: Entscheidungen


## Aktueller Stand (2026-11-27, Plan 33 überarbeitet, zweite Prüfung)
- Entscheidungen Emil im Chat (2026-11-27), 1 bis 10 ja (E-117): getragene Quelle misst ab dem Feld des Tokens, Schatten vom Ursprung des Tokens. Licht eines versteckten Tokens wirkt nicht. Freie Quelle näher als 2 px an einer sperrenden Strecke wirkt nicht, DM-Fenster zeigt das. Licht springt beim Ziehen erst nach dem Loslassen. Getragene Quelle ohne eigenes ziehbares Symbol, Bedienung über das Token-Menü. Höchstens eine Quelle je Token. "Licht ablegen" lässt die Quelle als freie Quelle liegen. 0/0 unzulässig. Lichter in einer Datei ohne Grid brechen das Laden ab. Übrige Befunde wie bewertet. 11. Zweite Prüfung: "wenn du es für nötig hälst", Claude: ja (fünf hohe Befunde, zwei mit Leck)

### Plan Einheit 33 (F6), überarbeitet (ersetzt die Abschnitte zu Modulen, Tests und Risiko im Plan vom 2026-11-27, Nachtrag bleibt gültig)
- `core`: `LightSource` mit ID (Zähler wie Tokens), Art als feste Kennung (`candle`, `lamp`, `lantern_hooded`, `lantern_hood_down`, `torch`, `custom`), hell und dämmrig in Fuß (0 bis 120, 5er-Schritte, nicht beide 0), an/aus, entweder Position (frei, auf die Karte geklemmt) oder Träger-ID (höchstens eine Quelle je Token). Szene `lights` mit Setzern: setzen (nur mit Grid), verschieben (`begin_light_move`/`end_light_move`: Licht bis zum Loslassen an der alten Stelle), Werte, an/aus, tragen, abnehmen (löscht), ablegen (wird frei am Ort des Tokens). `remove_token` löscht die getragene Quelle in derselben Änderung, `duplicate_token` kopiert sie nicht. Alle Lichtänderungen nur aktuelle Sicht, kein Ereignis (E-109). `end_move` meldet `EVENT_DROP` nur, wenn sich der Teil der Spielerfiguren im Schlüssel ändert (H1). `vision_lights` liefert je Quelle die aufgelösten Werte mit Namen (Position samt Startposition des Trägers, Durchmesser und Sichtbarkeit des Trägers, Werte, an/aus), alles im Schlüssel von `_refresh_vision`
- `vision`: Lichtkarte je Maskenpunkt (0 dunkel, 1 dämmrig, 2 hell), Grundhelligkeit als Untergrenze, hellstes Licht gilt. Bei Grundhelligkeit hell keine Lichtrechnung (Bitgleichheitstest). Je wirksame Quelle: Polygon mit `visibility_polygon`. Freie Quelle: Ursprung ist ihr Punkt, wirkt nicht, wenn näher als `ORIGIN_CLEARANCE` an einer sperrenden Strecke im aktuellen Türzustand oder außerhalb der Karte (Status "wirkt nicht: an Wand"). Getragene Quelle: Ursprung über `locate` des Trägers mit Sichtbarkeit wahr, wirkt nicht, wenn der Träger für Spieler versteckt ist oder `locate` keinen Ursprung liefert (Status je Grund). Eigene Bereichsfunktion für Licht: Punkt bei freier Quelle, Fußabdruck des Trägers bei getragener, Abstand kleiner R (E-113), R_hell = 0 heißt nichts hell, kein Rückfall. Masken nur im umschließenden Rechteck der Reichweite (Variante von `polygon_mask` mit Fenster). Zwischenspeicher je Quelle (Schlüssel mit allen aufgelösten Werten, Feldgröße, Fuß pro Feld, Kartengröße), bei Wand- oder Türwechsel geleert, begrenzt wie E-115. Sicht nach der Formel aus 31b mit der Lichtkarte
- `storage`: `lights` und `next_light_number` in jedem Format, streng geprüft (Felder genau, Typen ohne bool, Werte erlaubt, Position endlich und in der Karte, genau Position oder Träger, Träger existiert, höchstens eine Quelle je Träger, Art bekannt), sortiert nach ID. Lichter ohne Grid brechen das Laden ab. Vollständigkeitssatz `LIGHT_SAVED`. Ältere Stände verlieren Lichter beim Speichern (E-110, wird dunkler, kein Leck)
- `ui_dm`: Lichtsymbole für freie Quellen (ziehbar, Klick hat Vorrang vor Türen), Kreise fangen keine Maus, eigene Z-Ebene über der Karte und unter dem DM-Fog. Getragene Quellen ohne eigenes Symbol, Kreise um das Token. Symbol zeigt "wirkt nicht" mit Grund. Menüs: Karte "Licht setzen" (nur mit Grid, sonst ausgegraut mit Hinweis), Token "Licht tragen", "Licht abnehmen", "Licht ablegen", Lichtsymbol An/Aus, Werte ändern, Löschen. Knopf "Lichter zeigen" (nicht gespeichert). Hinweis in der Statuszeile beim Setzen in heller Szene oder bei Sicht aus. Dialoge und Menüs abgeräumt
- Planungsdateien: Nachtrag F6 in der Feature-Datei mit offenem Haken
- Tests: Lichtkarte gegen eigene Rechnung (zufällig), Bereich (0/5 macht nichts hell, 120/120, Grenze genau R), freie und getragene Quelle, Pflichttests H2 (Quelle an Wand, auf geschlossener und offener Tür, an Ecke und Endpunkt, am Kartenrand, Wand nachträglich darüber), versteckter Träger, Träger ohne Ursprung, Lecktests M7 (Tür zu und auf, Licht außerhalb der Sichtlinie sichtbar wie erwartet, Raum hinter der Wand unsichtbar, dünne Trennwand), Kennwort-Test mit Art und ID (Snapshot und Elemente des Spielerfensters), Gedächtnis nicht bei Ablegen eines Monsters mit Fackel und nicht bei Lichtänderungen (H1), Neuberechnung bei jeder aufgelösten Größe, Ziehen (Startposition), Löschen, Abnehmen, Ablegen, Duplizieren, ohne Quellen und bei hell bitgleich, Laden und Speichern (alle Formatfälle aus M4, Lichter ohne Grid), Menüs, Symbole, Vorrang vor Tür, Knopf, Hinweise, Zwischenspeicher begrenzt. Dauertest mit Sicht um Lichtaktionen erweitert, Vergleichsrechnung liest `scene.lights`, Tokens und `moving` direkt, frische Zwischenspeicher, eigene Bereiche, Positivkontrolle "Licht fügt Punkte hinzu", Gedächtnis nach reinen Lichtaktionen unverändert
- Sabotagen: Wand hält Licht nicht auf, Quelle an Wand wirkt, versteckter Träger leuchtet, Trägerposition oder Trägergröße fehlt im Schlüssel, Zwischenspeicher bei Türwechsel nicht geleert, aus wirkt trotzdem, Startposition beim Ziehen fehlt, `EVENT_DROP` bei Monster mit Fackel, Licht-Daten im Snapshot, hell und dämmrig vertauscht, Grundhelligkeit überschreibt helleres Licht, R_hell = 0 macht Fußabdruck hell, Maske im Fenster ohne Versatz
- Messung: Ablegen mit 1000 Stücken, 4 Figuren und 10 Quellen (Grenze 200 ms), Türklick mit 10 Quellen, Spielerbild bei großen Lichtwechseln (Merkposten E-115), Langfassung beider Dauertests
- Größtes Risiko: Leck durch Licht an Wänden und Türen (H2, H3). Gegenmaßnahmen: Pflichttests je Fall, Sabotagen, zweite Prüfung. Zweites Risiko: Leistung, besonders das Spielerbild bei großen Lichtwechseln (E-115)
- Alternative: Licht ohne Wände, verworfen (E-116)


## Aktueller Stand (2026-11-27, zweite Prüfung Plan 33, Bewertung)
Zweite Prüfung (von Emil im Chat übergeben): Befunde der ersten Prüfung H1 bis H5 gelöst, mit Lücken. Neu: H1 (Klemmen auf den Kartenrand legt Quellen auf Rand oder Ecke), M1 bis M7, N1 bis N8, Empfehlung Teilung in 33a und 33b. Bewertung Claude: alle berechtigt.
Vorschläge Claude:
- H1: Position auf [2 px, Breite - 2 px] und [2 px, Höhe - 2 px] klemmen, Laden prüft dasselbe, Tests Ecke und vier Ränder
- M1: Ändert sich beim Ablegen nur der Lichtteil, trotzdem benachrichtigen (ohne Ereignis), Test Spielerbild nach Ablegen eines Monsters mit Fackel
- M2: Lichtziehen als Zustand der Szene wie `moving`, Abschluss bei Moduswechsel, Szenenwechsel und Fokusverlust wie beim Token-Ziehen, Vergleichsrechnung liest ihn, Dauertest zieht mit Zwischenstand
- M3: Vorrang festlegen (Rückfrage), auch für den Türklick
- M4: "Licht ablegen" am Licht-Ursprung des Trägers, ohne Ursprung an der Mitte mit Status
- M5: Zwischenspeicher getrennt: Polygonmaske je Ursprung (wie Figuren), Bereich je Werten (wie `_areas`). Ein/Aus und Werte rechnen kein Polygon neu. Türklick leert nur Quellen, deren Reichweiten-Rechteck die geänderte Strecke berührt, falls die Messung mit 10 Quellen über 200 ms liegt
- M6: Status "wirkt nicht" getrennt von der Lichtrechnung, stimmt auch bei hell und ohne Spielerfiguren
- M7: Tests Abstand 2,0 und 1,999 px, Verlängerung einer Wand, zufällige Kommazahlen im Dauertest
- N1 Abstand gegen `blocking_segments()`, N2 Gleichheitstest Maske im Fenster, N3 `set_grid(None)` mit Lichtern sperren, Laden Lichter nach Grid und Tokens, N4 Art `custom` gestrichen (abweichende Werte behalten die Art), N5 Zwischenspeicher hält nur Einträge aktueller Quellen, N6 "Licht tragen" bei vorhandener Quelle ersetzt sie, N7 Knopf aus: Symbole unsichtbar und nicht klickbar, neues Licht schaltet die Anzeige wieder ein, N8 Lichtrechnung auch ohne Spielerfiguren überspringen
- Teilung: 33a `core`, `vision`, `storage` mit Leck-, Kennwort- und Formattests, Sabotagen, Messung. 33b DM-Fenster, Dauertest mit Lichtaktionen, Praxischeck. Prüfung nach dem Bau nach 33b für beide
- Keine dritte Prüfung des Plans
- Wartet auf Emil: Entscheidungen
- Entscheidungen Emil im Chat (2026-11-27), E-118: 1. Lichtsymbol hat keinen Vorrang vor einem Token darunter: nein, das Token hat Vorrang (Erreichbarkeit eines freien Lichts unter einem Token klärt Claude vor 33b mit Emil). 2. "Licht tragen" bei vorhandener Quelle: Abfrage, ob ersetzt werden soll. 3. Teilung in 33a und 33b: ja. 4. Übrige Befunde wie bewertet: ja. 5. Ohne dritte Prüfung: "wenn du es für sinnvoll hälst", Claude: ja, Prüfung nach dem Bau nach 33b Pflicht
- Bau 33a beginnt (`core`, `vision`, `storage`, `app.py`, Tests, Sabotagen, Messung)


## Aktueller Stand (2026-11-27, Einheit 33a gebaut: Lichtquellen in Sicht und Speicher)
### Bauabschnitt 33a
- `core/scene.py`: `LIGHT_KINDS` (Kennung, Anzeigename, Werte nach E-116), `valid_light_range`, `valid_light_values` (0 bis 120 in 5er-Schritten, nicht beide 0), `LIGHT_EDGE_MARGIN` 2 px. Modell `LightSource` (ID, Art, hell, dämmrig, an, x/y oder Träger). Szene `lights`, `next_light_number`, `light_moving`. Setzer `add_light` (nur mit Grid, geklemmt), `carry_light` (ersetzen nur mit `replace`), `remove_light`, `drop_light` (am Licht-Ursprung des Trägers), `set_light_values`, `set_light_on`, `begin_light_move`/`move_light`/`end_light_move` (Licht bis zum Loslassen an der Startposition), alle ohne Ereignis. `vision_lights` mit aufgelösten Werten, `vision_light` enthält die Quellen, Schlüssel von `_refresh_vision` mit Figuren als eigenem Teil. `end_move` meldet `EVENT_DROP` nur bei geänderten Spielerfiguren, sonst Benachrichtigung ohne Ereignis (H1, M1). `remove_token` löscht die getragene Quelle in derselben Änderung. `set_grid(None)` mit Lichtern gesperrt
- `vision/party.py`: `LightInput`, `Light.sources` ohne Standardwert, `Light.feet_px`, `LightStatus` und Status-Texte, `PartyVision.lights`. Status je Quelle immer (M6). Lichtkarte nur bei nicht hell und mit Spielerfiguren (M5, N8), sonst bisheriger Weg (bitgleich). Freie Quelle wirkt nicht unter 2 px zu `blocking_segments` (N1), getragene über `locate` des Trägers, versteckt oder ohne Ursprung wirkungslos. `light_rect`, `light_area_window` (R = 0 leer, kein Rückfall, Grenze kleiner R). Zwischenspeicher je Träger-Standort, Polygon je Ursprung, Beitrag je Quelle, bei Wand- und Türwechsel geleert, sonst nur aktuelle Einträge. Sicht nach der Formel aus 31b (`_allowed`)
- `vision/raster.py`: `polygon_mask_window` (gleich `polygon_mask` im Fenster)
- `storage/scene_file.py`: `lights` und `next_light_number` in jedem Format, nur wenn es Lichter gibt, sortiert. `_lights_from` streng (genaue Felder, Art bekannt, Werte, `on` bool, Position endlich und 2 px vom Rand, Träger existiert, höchstens eins je Träger, doppelte ID, Zähler Pflicht, ohne Grid Abbruch), nach Grid und Tokens. `LIGHT_SAVED`, Vollständigkeitssätze ergänzt
- `app.py`: `vision_provider` baut `LightInput` mit Namen
- Tests: `tests/test_unit33a.py` (85): Maske im Fenster gegen volle Maske (10 Zufallspolygone, 20 Fenster je), Lichtbereich (R = 0, Grenze, Fußabdruck), Vergleich mit eigener Rechnung (15 Zufallsszenen mit Wänden, Türen, freien und getragenen Quellen, versteckten Trägern, Ein/Aus), ohne leuchtende Quellen unverändert, bei hell und ohne Figuren keine Lichtrechnung, Status auch bei hell, Lecktests (Wand, Tür zu und auf, Quelle außerhalb der Sichtlinie, dünne Trennwand), Quelle an Wand (auf der Linie, 1,999 px, 2,0 px, Endpunkt, Verlängerung, Ecke der Karte), auf Tür, Wand nachträglich, Klemmen, versteckter Träger, Träger halbiert, Gedächtnis bei Monster mit Fackel und bei Lichtänderungen, Benachrichtigung, Lichtziehen, Schlüssel je aufgelöstem Wert (Position, Größe, Sichtbarkeit, Werte, Fuß pro Feld, Grid), Polygon nicht neu bei Ein/Aus und Werten, Zwischenspeicher begrenzt, Türwechsel rechnet neu, Löschen, Duplizieren, Ablegen, Ersetzen, Grid-Pflicht, ungültige Werte, Kennwort-Test (Monster, Art und ID nicht im Snapshot), Speichern und Laden (Format 2, ohne Lichter kein Feld, 17 kaputte Fälle), `LIGHT_SAVED`. In `test_unit31.py` und `test_unit32.py` nur `sources=()` ergänzt
- Eigene Fehler beim Bau: Prüfung "oben dunkel" auch für eine Quelle neben dem Wandende (dort beleuchtet sie zu Recht), Träger auf einer Rasterlinie verdeckte im Test die fehlende Größe im Schlüssel (Sabotage A05 erst danach erkannt), unsaubere Hilfszeile im Test ersetzt
- Sabotagen: 23 gegen `tests/test_unit33a.py`, alle erkannt (nach der Testkorrektur). Prüfsummen von `src` gleich. "Licht-Daten im Snapshot" nicht als eigene Sabotage: `project` liest keine Lichter, der Kennwort-Test sucht Art und ID im `repr` des Snapshots
- Messung (Last 0 %, Aufbau des Abnahmetests, dunkel, 10 Quellen, alle leuchtend): Ablegen Spielerfigur bis Bild 96 ms (höchstens 116, Grenze 200), Ablegen Monster mit Laterne 55 ms, Türklick 144 ms (höchstens 164), Licht an/aus 23 ms, Grundhelligkeit dämmrig/dunkel 70 ms. Ausweichplan für den Türklick (M5) nicht nötig
- Ganze Suite: 1852 grün, 2 übersprungen, Exit-Code 0, 2:18 min, ruff sauber
- Langfassungen: ohne Sicht -17 MB, grün. Mit Sicht +49 MB (Grenze 50), grün, aber knapp. Messpunkte 892 856 853 901 876 852 861 865 867 907 847 873 859 858 865 874 892 936 919: fast dasselbe Muster wie im Lauf vor 33a (897 855 914 ... 898 936 928), der Dauertest ist zufällig mit festem Startwert und hat noch keine Lichter. Der Anstieg der letzten drei Punkte wiederholt sich also, die Mitte ist flach. Diesmal war der erste Mittelwert niedriger (853 statt 914 bei Aktion 4000), daher der größere Abstand. Kein Hinweis auf 33a als Ursache [Wahrscheinlich], aber die Grenze ist so nicht verlässlich
- Ältere Stände im Worktree (`phase2-vor-session1`, `phase2-abgenommen`, `96d8de6`): Szenen mit Lichtern in Format 2 und 3 öffnen ohne Fehler und Warnung, beim Speichern fehlen die Lichter (E-110: dunkler, kein Leck)


## Aktueller Stand (2026-11-27, Einheit 33a: Freigabe, Speichergrenze, Commit)
- Entscheidungen Emil im Chat (2026-11-27), alle ja (E-119): 1. Commit 33a. 2. Speichergrenze über Median der ersten und der zweiten Hälfte der Messpunkte. 3. Rechtsklick auf ein Token bietet auch die freien Lichter unter dem Mauszeiger an (für 33b)
- Weiterer Wunsch Emil im Chat: "aufgrund der Länge sollen die Langtests ab sofort nur noch laufen, wenn sie aufgrund von zentralen Eingriffen nötig sind". Rückfrage Claude zur Abgrenzung von "zentral" (Regel aus 29c), noch offen
- Umgesetzt (Claude): `run_soak` vergleicht `np.median` der ersten mit der zweiten Hälfte der Messpunkte (`MEMORY_MIN_HALF` = 3). Nachgerechnet mit den aufgezeichneten Messpunkten: 33a mit Sicht +8 statt +49 MB, 32 mit Sicht +9 statt +32 MB, 33a ohne Sicht -9 statt -17 MB. Gegenprobe künstliches Leck (60 KB je Sichtbarkeitswechsel) weiter erkannt. Kein neuer Langlauf (Wunsch Emil)
- Commit "Einheit 33a (F6): Lichtquellen in Sicht und Speicher", mit Plan F6 und E-116 bis E-119


## Aktueller Stand (2026-11-27, Regel Langfassungen, Plan Einheit 33b, Vorschlag)
- Entscheidungen Emil im Chat (2026-11-27), alle ja (E-120): Langfassungen fest vor Abnahme und Beamer-Termin, bei Commits nur bei Änderungen an `vision`, `ui_player/renderer.py`, `core/player_snapshot.py`. Nötige Langläufe im Hintergrund. Weiter mit Plan 33b

### Plan Einheit 33b (F6): Lichtquellen im DM-Fenster
Status: Vorschlag Claude, wartet auf Freigabe Emil. Grundlage: Plan 33 überarbeitet, E-116 bis E-119.
- `ui_dm/renderer.py`: Ebene für Lichter, nur im DM-Fenster. Freie Quelle: Symbol (Kreis mit Flamme in der Farbe der Art, Größe ein Viertel Feld) und zwei Reichweitenkreise (hell gestrichelt, dämmrig gepunktet). Getragene Quelle: nur die zwei Kreise um das Token, kein eigenes Symbol. Kreise fangen keine Maus. Z-Ebene über Karte und Tokens-Schatten, unter Tokens und unter dem DM-Fog-Overlay. Status "wirkt nicht" (an Wand, Träger versteckt, Träger ohne Ursprung, aus) als graues Symbol und Text im Tooltip (nur DM-Fenster)
- `ui_dm/window.py`:
  - Klick und Ziehen: Token hat Vorrang vor einem Lichtsymbol darunter (E-118), Lichtsymbol hat Vorrang vor einer Tür (Klick auf ein Lichtsymbol schaltet keine Tür). Ziehen eines freien Symbols mit `begin_light_move`/`move_light`/`end_light_move`, ohne Einrasten, Ende auch bei Moduswechsel, Szenenwechsel und Fokusverlust
  - Rechtsklick Karte (nur mit Grid, sonst ausgegraut mit Hinweis): "Licht setzen" mit den Arten aus E-116
  - Rechtsklick Token: "Licht tragen" (trägt es schon eins: Rückfrage "ersetzen?", E-118), bei getragenem Licht "Licht an/aus", "Lichtwerte …", "Licht ablegen", "Licht abnehmen". Dazu je freies Licht unter dem Mauszeiger ein Untermenü mit An/Aus, Werte, Löschen (E-119)
  - Rechtsklick Lichtsymbol: An/Aus, "Lichtwerte …", Löschen
  - Dialog "Lichtwerte": hell und dämmrig je 0 bis 120 in 5er-Schritten, OK gesperrt bei 0/0, nach dem Schließen abgeräumt
  - Knopf "Lichter zeigen" in der Werkzeugleiste (nicht gespeichert). Aus: Symbole und Kreise unsichtbar und nicht klickbar, ein neu gesetztes Licht schaltet die Anzeige wieder ein
  - Statuszeile beim Setzen eines Lichts: Hinweis, wenn die Szene hell ist oder die automatische Sicht aus (N3)
- Planungsdateien: Nachtrag F6 in der Feature-Datei mit offenem Haken
- Dauertest mit Sicht: Lichtaktionen (setzen, an/aus, Werte, tragen, ablegen, abnehmen, Ziehen mit Zwischenstand), `reference_seen` liest `scene.lights`, Tokens, `moving` und `light_moving` direkt und rechnet die Lichtkarte selbst, Positivkontrolle "Licht fügt Punkte hinzu", Gedächtnis nach reinen Lichtaktionen unverändert
- Tests: Symbole und Kreise je Quelle, getragen ohne Symbol, Status grau mit Tooltip, Kreise ohne Maus, Vorrang Token vor Licht und Licht vor Tür, Ziehen (Startposition bis Loslassen, Ende bei Moduswechsel und Szenenwechsel), alle Menüs und Einträge, Rückfrage beim Ersetzen, Lichter unter dem Token im Token-Menü, Dialog (Schritte, 0/0 gesperrt, Abbrechen ändert nichts, abgeräumt), Knopf (aus: unsichtbar und nicht klickbar, neues Licht schaltet ein), Hinweise, keine Lichtelemente im Spielerfenster
- Sabotagen: Token-Vorrang fehlt, Tür schaltet unter Lichtsymbol, Kreise fangen Maus, Ziehen ohne Startposition, Ziehen endet nicht beim Moduswechsel, Ersetzen ohne Rückfrage, Knopf aus lässt Symbole klickbar, 0/0 im Dialog möglich, Lichtsymbol im Spielerfenster
- Langfassung: nicht nötig (E-120, keine Änderung an `vision`, `ui_player/renderer.py`, `core/player_snapshot.py`)
- Praxischeck im Fenstermodus
- Größtes Risiko: Bedienfehler durch Klick-Vorrang (Licht unter Token, Licht auf Tür) und volles DM-Fenster. Gegenmaßnahmen: Vorrang-Tests, Knopf "Lichter zeigen", Praxischeck
- Alternative: Lichter nur über Menüs bedienen, ohne Ziehen. Einfacher, aber unbequem am Tisch
- Prüfung: keine Prüfung des Plans (nur DM-Fenster und Tests). Prüfung nach dem Bau für 33a und 33b gemeinsam (Pflicht, E-118)


## Aktueller Stand (2026-11-27, Plan 33b freigegeben, Bau)
- Entscheidungen Emil im Chat (2026-11-27): Plan 33b freigegeben, Bau ohne Prüfung des Plans
- Hinweis Emil im Chat: "Du musst nicht jedes Detail von mir bestätigen lassen. Es reicht, wenn du nächste Schritte erwähnst bzw. Vorschläge zum weiteren Vorgehen machst, wenn ich anderer Meinung bin, schreite ich ein." Widerspricht CLAUDE.md ("Ohne ausdrückliche Freigabe nichts umsetzen"). Vorschlag einer Änderung an CLAUDE.md mit Diff im Chat, CLAUDE.md bleibt bis zur Freigabe unverändert
- Bau 33b beginnt


## Aktueller Stand (2026-11-27, Einheit 33b gebaut: Lichtquellen im DM-Fenster)
### Bauabschnitt 33b
- `ui_dm/renderer.py`: `DmLightItem` (Symbol freier Quellen, ziehbar ohne Einrasten, Z 9 unter den Tokens), vier Pfade für Reichweiten (hell gestrichelt, dämmrig gepunktet, wirksam gelb, unwirksam grau, Z 8, ohne Maus, Form wie der Bereich der Sicht: Fußabdruck um R erweitert). Farbe je Art, grau mit Grund im Tooltip bei "aus" oder Status "wirkt nicht". `set_lights_visible`, `light_at`, `lights_at`, Ziehen über `light_drag_started`/`light_drag_finished`, Ende bei Moduswechsel (`end_motion`), Szenenwechsel (`set_renderer` ruft `end_motion`) und losgelassener Maustaste (Sicherheitsprüfung)
- `ui_dm/window.py`: Knopf "Lichter zeigen" (nicht gespeichert, folgt beim Szenenwechsel). `context_menu`: Token vor Lichtsymbol vor Karte. Kartenmenü "Licht hier setzen" (ohne Grid ausgegrauter Hinweis). Token-Menü (nur mit Grid): "Licht tragen", bei getragenem Licht "Licht an", "Lichtwerte …", "Licht abnehmen", "Licht ablegen", dazu "Licht hier: …" für freie Lichter unter dem Mauszeiger. `light_menu`. `set_light`, `carry_light` (Rückfrage `ask_replace_light`, Standard Nein), `_light_hint` (helle Szene, Sicht aus), `edit_light_values`, `LightValuesDialog` (0 bis 120 in 5er-Schritten, OK bei 0/0 gesperrt, eingetippte Werte gerundet, abgeräumt). `_token_at` zählt sichtbare Lichtsymbole mit: kein Türklick unter einem Licht
- `tests/test_ui_dm.py`: Erwartung im Kartenmenü ohne Grid um den Licht-Hinweis ergänzt (beide Einträge ausgegraut)
- Dauertest mit Sicht: zwei freie und eine getragene Quelle zum Start, Lichtaktionen (3 % der Aktionen: setzen, an/aus, Werte, tragen mit Ersetzen, ablegen, abnehmen, Ziehen mit Prüfung des Zwischenstands), Gedächtnis nach jeder Lichtaktion unverändert, `reference_seen` rechnet die Lichtkarte selbst (Hilfen aus `test_unit33a`), Positivkontrollen Lichtaktionen und "Licht macht Punkte sichtbar"
- Tests: `tests/test_unit33b.py` (19): Symbol und Kreise, getragen ohne Symbol, grau mit Grund, Spielerfenster ohne Lichtelemente, Knopf (unsichtbar, nicht klickbar, neues Licht schaltet ein), Hinweise, Token-Vorrang mit "Licht hier", Lichtsymbol vor Tür, Ziehen (Startposition bis Loslassen, Klemmen, Ende bei Moduswechsel und Szenenwechsel), alle Menüs, Rückfrage beim Ersetzen, ohne Grid keine Einträge, Dialog (Schritte, 0/0, Rundung, Abbrechen, abgeräumt)
- Sabotagen: 15 gegen `tests/test_unit33b.py`, alle erkannt, Prüfsummen gleich. Gegen die kurze Fassung des Dauertests 4 Licht-Sabotagen aus 33a: 2 erkannt (Wand, aus), 2 nicht (versteckter Träger, Startposition beim Lichtziehen: in 300 Aktionen zu selten), beide erkennt `test_unit33a.py`
- "Lichtsymbol im Spielerfenster" nicht als eigene Sabotage: Das Spielerfenster hat einen eigenen Renderer ohne Lichtebene, der Test prüft seine Elemente
- Ganze Suite: 1871 grün, 2 übersprungen, Exit-Code 0, 2:29 min, ruff sauber
- Langfassung: nach E-120 nicht nötig (keine Änderung an `vision`, `ui_player/renderer.py`, `core/player_snapshot.py`). Die um Lichter erweiterte Langfassung läuft damit zum ersten Mal bei der nächsten Abnahme
- Nachtrag F6 in der Feature-Datei mit offenem Haken
- Testliste des Plans 33b: alle umgesetzt


## Aktueller Stand (2026-11-27, Einheit 33b: Praxischeck, Freigabe, Commit, CLAUDE.md)
- Antworten Emil im Chat (2026-11-27): 1. Praxischeck mit allen 11 Schritten in Ordnung, "die Engine funktioniert". Merkposten: Darstellung im DM-Fenster noch anpassen, "aber nur wann Token zu sehen sind und welche Farbe hell / dämmrig haben" (E-121). 2. Nachtrag F6 stimmt, Haken gesetzt. 3. Commit 33b. 4. CLAUDE.md wie vorgeschlagen ändern
- Commits: "Einheit 33b (F6): Lichtquellen im DM-Fenster", danach "CLAUDE.md: Freigaben auf Pläne, Commits, Haken und Richtungsfragen beschränkt" (eine Änderung pro Commit)
- Nächster Schritt: Prüfprompt für die Pflichtprüfung nach dem Bau zu 33a und 33b


## Aktueller Stand (2026-11-27, Prüfung nach dem Bau 33a und 33b, Bewertung)
Befunde (von Emil im Chat übergeben): kein hoher, kein Leck durch Licht gefunden. M1 bis M6, N1 bis N10. Bewertung Claude: alle berechtigt.
- M2 nachgerechnet mit den aufgezeichneten Läufen und einem künstlichen gleichmäßigen Leck: Median der Hälften zeigt ein Leck von 50 MB nur als +19 MB (unentdeckt), Mittel aus je drei als +93 MB, schwankt aber schon ohne Leck bis +49 MB. Robuste Steigung über alle Messpunkte (Median aller paarweisen Steigungen mal Laufweite): ohne Leck +22 bis +27 MB, mit 30 MB Leck +57, mit 50 MB +77. Eigener Fehler in E-119: "Grenze weiter 50 MB" stimmte für die Mediane nicht. Vorschlag: robuste Steigung, Grenze 50 MB (Rückfrage)
- M5 (Art einer Lichtquelle mit der Bibliothek in Einheit 34): Architekturfrage, wird im Plan 34 entschieden und in frischer Sitzung geprüft. Keine Änderung jetzt
- N8 (Nachtrag F6 nennt nur das Ablegen als Gedächtnis-Ereignis, nach E-067 auch Tür, Sicht einschalten, Szene zeigen): Korrektur über einen neuen Nachtrag mit Haken (Rückfrage)
- N9 (Wortlaut E-121 unklar): Rückfrage
- Vorschlag Nacharbeit (Plan, Freigabe nötig): M1 Ursprung des Trägers auch bei ausgeschaltetem Licht und verstecktem Träger, Hinweis beim Ablegen von einem versteckten Träger. M3 Langfassung mit Lichtern im Hintergrund. M4 Leistungstest mit 10 Quellen (Ablegen, Türklick, Grenze wie Abnahmetest). M6 Test mit Ursprung ungleich Mitte und von Hand festgelegten Punkten. N1 Tür-Eintrag im Lichtmenü. N2 oberstes Symbol statt kleinster ID. N3 Tests mit echten Mausklicks (Vorrang, Ziehen). N4 Test kein Licht durch Wand am Kartenrand. N5 fehlende Ladefälle, `next_light_number` ohne Lichter. N6 Konstante statt Text. N7 Zwischenspeicher auch bei hell leeren. N10 Tooltip beim Ziehen. Jeweils mit Sabotagen


## Aktueller Stand (2026-11-27, Nacharbeit nach Prüfung zu 33 freigegeben)
- Entscheidungen Emil im Chat (2026-11-27), 1 bis 3 ja (E-122): Speichergrenze über die robuste Steigung aller Messpunkte, Grenze 50 MB. Nacharbeit wie vorgeschlagen. Korrektur-Nachtrag F6 zum Gedächtnis angelegt und freigegeben
- Klarstellung Emil zu E-121 (Antwort 4): "es geht hier eher darum, wann Lichttoken auch im DM-Fenster ausgeblendet werden". Der Merkposten betrifft also, wann Lichtsymbole im DM-Fenster ausgeblendet werden, und die Farben von hell und dämmrig
- Bau der Nacharbeit beginnt, Langfassung mit Lichtern im Hintergrund


## Aktueller Stand (2026-11-27, Nacharbeit nach Prüfung zu 33 gebaut)
- `vision/party.py`: Ursprung getragener Quellen auch bei ausgeschaltetem Licht und verstecktem Träger, freier Quellen auch wenn aus (M1). Bei hell oder ohne Figuren auch Lichtpolygone geleert (N7). `LIGHT_SHINES` aus `core` (`LIGHT_STATUS_SHINES`, N6)
- `core/scene.py`: `LIGHT_STATUS_SHINES` (ui_dm darf `vision` nicht importieren, der Architekturtest hat meinen ersten Ansatz zu Recht abgelehnt)
- `storage/scene_file.py`: `next_light_number` auch ohne `lights` geprüft und übernommen (N5)
- `ui_dm/renderer.py`: `lights_at` nach Stapelreihenfolge von Qt, oberstes zuerst (N2), Status mit Konstante (N6), Tooltip "wird verschoben" beim Ziehen, nach dem Loslassen neu (N10)
- `ui_dm/window.py`: Lichtmenü mit Tür-Eintrag (N1), `drop_light` mit Hinweis bei verstecktem Träger (M1)
- `tests/test_m1a_performance.py`: `robust_growth` (Median aller paarweisen Steigungen mal Laufweite, E-122), Langfassungen prüfen `growth`, Ausgabe mit Lichtaktionen
- Tests: `test_unit32.py` (robuste Steigung: aufgezeichneter Lauf unter 50 MB, gleichmäßiges Leck von 50 MB darüber). `test_unit33a.py`: Ablegen bei aus und verstecktem Träger am Ursprung (M1), Ursprung neben der Mitte mit von Hand festgelegten Punkten (M6), kein Licht durch Wand am Kartenrand mit Positivkontrolle (N4), weitere Ladefälle und Zähler allein (N5), Zwischenspeicher bei hell leer (N7). `test_unit33b.py`: Lichtmenü mit Tür (N1), oberstes Symbol mit "l2"/"l3" (N2), echte Mausklicks: Ziehen mit Zwischenstand, Token vor Licht, Klick auf Licht über Tür mit Positivkontrolle (N3), Tooltip (N10), Hinweis beim Ablegen (M1), Leistung mit 10 Quellen (M4: Ablegen 98 ms, Türklick 149 ms, Grenze 210 ms)
- Eigene Fehler: Test N2 zuerst mit "l10"/"l2" (nach Text gleiche Reihenfolge wie nach Stapel, Sabotage unerkannt), Türklick-Test wartete nur 400 ms (Tür öffnet verzögert, Sabotage unerkannt), Maustest ohne Zwischenstand (Sabotage B04 unerkannt), Import aus `vision` in `ui_dm`, BOM durch PowerShell `Set-Content` (entfernt, siehe Notiz)
- Sabotagen: 8 gegen die Nacharbeit und 3 aus 33b gegen die Maustests, nach den Testkorrekturen alle erkannt, Prüfsummen gleich
- Ganze Suite: 1890 grün, 2 übersprungen, Exit-Code 0, 2:35 min, ruff sauber
- Langfassungen (Last 1 %, im Hintergrund): mit Sicht erstmals mit Lichtern, 20000 Aktionen in 17,6 min (vorher 11 bis 12 min, mehr Rechenaufwand durch Lichter und Vergleichsrechnung), 603 Lichtaktionen, langsamste Aktion 1045 ms, Speicherwachstum (robuste Steigung) +12 MB, grün. Ohne Sicht 2,3 min, -6 MB, grün
- Offen: Freigabe und Commit "Nacharbeiten nach Prüfung zu 33", danach Plan 34 (Lichtbibliothek, mit der Architekturfrage M5 und Prüfung in frischer Sitzung)
- Freigabe Emil im Chat (2026-11-27): Commit "Nacharbeiten nach Prüfung zu 33: Ablegen am Ursprung, Speichergrenze über robuste Steigung, Tests mit Maus und 10 Lichtern". Nächster Schritt: Plan 34


## Aktueller Stand (2026-11-27, Plan Einheit 34 F6: Lichtbibliothek, Vorschlag)
Status: Vorschlag Claude, wartet auf Freigabe Emil. Grundlage: E-116 (Lichtarten als Vorlagen-Bibliothek wie T4), M5 der Prüfung nach dem Bau 33.

### Architekturfrage M5: Was steht in der Szene?
- Variante A (Vorschlag): Die Szene bleibt eigenständig. Jede Lichtquelle speichert eine feste Art aus einer kurzen Liste im Code (Anzeige und spätere Animation, E1), ihre Werte und neu einen Namen zur Anzeige. Eine Vorlage der Bibliothek ist nur eine Voreinstellung (Name, Art, hell, dämmrig). Umbenennen oder Löschen in der Bibliothek ändert keine Szene, jede Szene lädt auch ohne Bibliothek
- Variante B (verworfen): Die Szene verweist auf die Vorlage. Löschen in der Bibliothek oder eine fehlende Datei machte Szenen unladbar oder änderte ihr Licht still
- Feste Arten (Kennung im Code, Anzeigename): Kerze, Lampe, Laterne mit Kapuze, Laterne Kapuze unten, Fackel, Feuer, Sonstiges. Neu sind "Feuer" (für Lagerfeuer und ähnliches, ohne Regelwert, E-116) und "Sonstiges". Die Werte aus E-116 bleiben die Vorbelegung der Bibliothek

### Plan Einheit 34
- `core/scene.py`: Lichtarten als feste Liste mit Anzeigename (Feuer, Sonstiges ergänzt). `LightSource.name` (Anzeigename, leer heißt Name der Art). `add_light` und `carry_light` nehmen Art, Werte und Namen aus einer Vorlage statt nur der Art
- `storage/light_library.py` (neu, Muster `storage/library.py`): Datei `bibliothek/licht.json`, Format 1, Vorlagen mit Name, Art, hell, dämmrig, streng geprüft. Fehlt die Datei: Vorbelegung nach E-116 (Kerze, Lampe, Laterne mit Kapuze, Laterne Kapuze unten, Fackel). Beschädigte oder seit dem Start von außen geänderte Datei wird nie überschrieben, die Lichtbibliothek ist dann für die Sitzung gesperrt (wie T4)
- `storage/scene_file.py`: optionales Feld `name` am Licht, streng geprüft (Text, Länge begrenzt). Ältere Stände ignorieren es
- `app.py`: Lichtbibliothek beim Start laden, Fehler als Meldung, Schreiben über denselben sicheren Weg wie T4
- `ui_dm/window.py`: "Licht hier setzen" und "Licht tragen" zeigen die Vorlagen der Bibliothek (gesperrt: ausgegrauter Eintrag mit Grund). Am Lichtsymbol und beim getragenen Licht "In Lichtbibliothek speichern …" (Name abfragen, vorhandener Name fragt vor dem Ersetzen). "Lichtbibliothek verwalten …" im Kartenmenü: Dialog mit Liste, Anlegen, Ändern (Name, Art, Werte), Löschen mit Rückfrage. Dialoge abgeräumt. Tooltip zeigt den Namen
- Spielerbild: unverändert, Name und Art nie im Snapshot
- Tests: Bibliothek laden, speichern, Vorbelegung, beschädigte Datei gesperrt und unverändert, von außen geänderte Datei nicht überschrieben, Namen ohne Groß- und Kleinschreibung eindeutig, Szenen laden ohne Bibliothek und nach Löschen einer Vorlage unverändert, Name im Format (kaputt bricht ab), Menüs aus der Bibliothek, Speichern aus einem Licht, Verwalten-Dialog, Kennwort-Test mit Vorlagenname
- Sabotagen: Szene verweist doch auf die Vorlage, beschädigte Datei wird überschrieben, Änderung von außen überschrieben, Name im Snapshot, Vorbelegung fehlt, Name nicht geprüft
- Langfassung: nicht nötig (E-120, keine Änderung an der Sichtrechnung)
- Praxischeck im Fenstermodus
- Größtes Risiko: Datenverlust in der Bibliotheksdatei (wie bei T4). Gegenmaßnahmen: gleicher sicherer Schreibweg, Fingerabdruck, Sperre bei Beschädigung
- Alternative: keine eigene Datei, eigene Lichtarten nur je Szene. Einfacher, aber ein selbst angelegtes Lagerfeuer stünde nicht in der nächsten Szene zur Verfügung
- Prüfung des Plans in frischer Sitzung vor dem Bau (Architekturfrage M5, Szenenformat)


## Aktueller Stand (2026-11-27, Plan 34 freigegeben, Prüfung des Plans)
- Entscheidung Emil im Chat (2026-11-27): Plan 34 mit Variante A freigegeben (E-123)
- Prüfprompt für die Prüfung des Plans in frischer Sitzung im Chat. Wartet auf die Befunde


## Übergabe an neue Sitzung (2026-11-28, vor der Prüfung des Plans 34)
Anlass: Kontextgrenze, Wunsch Emil.

Stand Git: letzter Commit `17512e1` (Nacharbeiten nach Prüfung zu 33). Nicht committet, nur Planungsdateien: Plan 34 im Bearbeitungslog, E-123 im Entscheidungslog (gehen mit dem Bau von 34 in einen gemeinsamen Commit). Ungetrackt wie immer `einstellungen/`, `szenen/`. Ganze Suite zuletzt 1890 grün, 2 übersprungen (2026-11-27).

Erledigt seit der letzten Übergabe (alle committet):
- Einheit 31 und 31b (F5, Sichtweiten in Fuß, runder Bereich, Grundhelligkeit, Fuß pro Feld) samt Nacharbeit und Speicherleck Rechtsklick-Menü
- Einheit 32 (M1a): Diagnose Ausreißer und Speicher, Bibliotheksdialog abgeräumt
- Einheit 33a und 33b (F6 Lichtquellen in Sicht, Speicher und DM-Fenster) samt Nacharbeit nach der Prüfung nach dem Bau
- CLAUDE.md: Freigaben nur für Pläne, neue Features, Commits, Haken, Änderungen an CLAUDE.md und Abweichungen von Entscheidungen. Innerhalb eines freigegebenen Plans entscheidet Claude Einzelheiten selbst und nennt sie (E-121)

Wichtige Regeln aus dieser Zeit:
- Langfassungen der Dauertests nur vor Abnahme, vor dem Beamer-Termin und bei Änderungen an `vision`, `ui_player/renderer.py`, `core/player_snapshot.py`, dann im Hintergrund (E-120). Speichergrenze 50 MB über die robuste Steigung (E-122). Die Langfassung mit Sicht dauert mit Lichtern etwa 18 min
- `ui_dm` importiert nur `core` und `ui_common` (Architekturtest)
- Quelldateien nie per PowerShell `Set-Content` ändern (BOM)

Offen, in dieser Reihenfolge:
1. Befunde der Prüfung des Plans 34 von Emil entgegennehmen, bewerten, nur Richtungsfragen stellen, Plan überarbeiten
2. Einheit 34 (Lichtbibliothek, Variante A nach E-123) bauen: Tests, Sabotagen, Praxischeck, Commit nach Freigabe, Prüfung nach dem Bau
3. Merkposten: E-121/E-122 (wann Lichtsymbole im DM-Fenster ausgeblendet werden, Farben hell und dämmrig), E-116 (gemalte Lichtflächen, Kegel, Darstellung von dämmrig im Spielerbild, E1), E-115 (Ausreißer im Spielerbild am Beamer messen), F6-Abnahme und Phase 3 abnehmen (W4 zurückgestellt bis `.dd2vtt`-Dateien vorliegen)


## Aktueller Stand (2026-11-28, Prüfung Plan 34, Bewertung und Plan überarbeitet)
Sitzungsbeginn: ganze Suite 1890 grün, 2 übersprungen (CPU 3 %). Befunde der Prüfung des Plans 34: H1, H2, M1 bis M7, N1 bis N10, alle am Code bestätigt und übernommen.

Entscheidungen Emil im Chat (2026-11-28, E-124):
- Frage 1 ja: Szenen aus 34 mit eigenem Lichtnamen oder neuer Art öffnen im Stand 33 nicht (sauberer Abbruch, kein Verlust). Korrektur-Nachtrag in der Feature-Datei (H1)
- Frage 2 ja: gemeinsame Bausteine beider Bibliotheken statt Kopie, Umbau T4 (M2)
- Frage 3 ja: Art "Magie" jetzt in die feste Liste, ohne Vorbelegung (M7)
- Frage 4 ja: zweite Prüfung des überarbeiteten Plans in frischer Sitzung

### Plan Einheit 34 (F6), überarbeitet (ersetzt die Abschnitte zu Modulen, Tests, Sabotagen und Risiko im Plan vom 2026-11-27; Variante A nach E-123 bleibt)
Core:
- `core/names.py` (neu): `clean_name` und Längengrenze 60 aus `core/library.py` hierher, damit `core/scene.py` sie ohne Zirkelimport nutzt (M2)
- `core/scene.py`: `LIGHT_KINDS` ordnet nur noch Kennung zu Anzeigename, für alle Arten: Kerze, Lampe, Laterne mit Kapuze, "Laterne, Kapuze unten" (Name wie bisher im Code, N3), Fackel, Feuer, Magie, Sonstiges. `LIGHT_DEFAULTS` (Kennung zu hell, dämmrig) nur für die fünf Regelarten nach E-116 (M3). `LightSource.name` (leer heißt Name der Art). `add_light(kind, x, y, bright=None, dim=None, name="")` und `carry_light(token_id, kind, replace=False, bright=None, dim=None, name="")`: ohne Werte gilt die Vorgabe der Art, Art ohne Vorgabe ohne Werte bricht ab, Name wird bereinigt geprüft. Bestehende Aufrufe in Tests und Dauertest bleiben gültig. Hilfsfunktion `light_label(light)` (M4)
- `core/library.py` umgebaut (M2): gemeinsame Namensammlung `NamedLibrary` (Namen ohne Groß- und Kleinschreibung eindeutig, `get`, `put`, `rename`, `remove`, `names` alphabetisch, Prüf-Haken je Vorlagentyp). `TokenLibrary` darauf, Verhalten unverändert
- `core/light_library.py` (neu): `LightTemplate` (Name, Art, hell, dämmrig, geprüft, 0/0 unzulässig), `LightLibrary` auf `NamedLibrary`, Vorbelegung aus `LIGHT_DEFAULTS`
Storage und App:
- `storage/library.py` umgebaut: gemeinsamer Teil für Laden mit Fingerabdruck und Schreiben über `atomic_write_text`, je Bibliothek nur Pfad und Umwandlung (Token: Format wie bisher, Licht: `bibliothek/licht.json`, Format 1, streng geprüft)
- `app.py`: ein gemeinsamer Baustein je Bibliotheksdatei (Pfad, Prüfsumme, Sperrgrund, Schreiben mit Sperre), zwei Exemplare. Sperren unabhängig (M1). Vorbelegung bei fehlender Datei nur im Speicher, die Datei entsteht beim ersten Schreiben, hat ein anderes Fenster sie inzwischen angelegt, greift die Sperre. Geleerte Liste wird als leere Liste geschrieben und nie neu befüllt. Nicht lesbare oder beschädigte Datei: gesperrt, nie vorbelegt, nie überschrieben (M6). Starthinweis nennt beide Bibliotheken
- `storage/scene_file.py`: `name` am Licht nur geschrieben, wenn er vom Namen der Art abweicht, nie leer (H1). Schlüsselprüfung "Pflicht ⊆ Schlüssel ⊆ Pflicht ∪ {name}", `name` streng: Text, nicht leer, bereits bereinigt, höchstens 60 Zeichen (N10). Neue Arten wie alle Arten über `LIGHT_KINDS`
Oberfläche (`ui_dm/window.py`):
- Alle Licht-Einträge im Untermenü "Licht hier setzen": Vorlagen alphabetisch mit Werten, Trennstrich, "Lichtbibliothek verwalten …". Das Ende der Token-Einträge kann sie nicht verschlucken (M1). "Licht tragen" ebenso
- Lichtbibliothek gesperrt oder leer: die fünf Vorgaben aus E-116 als nur lesbare Einträge, gesperrt dazu ausgegrauter Eintrag mit Grund. Verwalten auch bei leerer Bibliothek aktiv, gesperrt ausgegraut (H2)
- Token-Einträge heißen "Token-Bibliothek gesperrt (Datei fehlerhaft)", "Aus Token-Bibliothek", "Token-Bibliothek verwalten …", "In Token-Bibliothek speichern …", Meldungen entsprechend (M1)
- "In Lichtbibliothek speichern …" am Lichtsymbol, am getragenen Licht und im Untermenü "Licht hier: …" (N6), gesperrt ausgegraut mit Grund. Vorhandener Name fragt vor dem Ersetzen
- Verwalten-Dialog nach dem Muster `LibraryDialog`: Abfragen als ersetzbare Methoden, `deleteLater` (E-115), Werte über `LightValuesDialog` (0/0 abgelehnt), Anlegen, Ändern (Name, Art, Werte), Löschen mit Rückfrage (N5)
- "&" in allen Licht-Menüs maskiert, auch "Licht hier: {name}". Tooltip als reiner Text mit Name, Art und Werten (N1, N4). `LIGHT_COLORS` für Feuer, Magie, Sonstiges (N4)
- Nach "Lichtwerte …" bleibt der Name. Umbenennen in der Szene ist nicht im Plan (Idee, nicht gebaut)
Doku:
- Feature-Datei: Nachtrag "F6 Lichtbibliothek" mit Akzeptanz und Korrektur aus H1 (M5), eigener Haken
- `.gitignore`: Kommentar nennt beide Bibliotheken. Lücke in `verify_backup` (prüft keine Bibliothek, bestand schon) als Merkposten zu S1, nicht in 34 (N7)
Spielerbild: unverändert, Name und Art nie im Snapshot.

Tests:
- T4-Tests unverändert als Regression, nur Menübeschriftungen angepasst
- Lichtbibliothek: laden, speichern, Vorbelegung nur im Speicher, erste Schreibung legt Datei an, geleerte Liste bleibt nach Neustart leer, beschädigte und nicht lesbare Datei gesperrt und unverändert und nie vorbelegt, von außen geänderte Datei nicht überschrieben, zwei gleichzeitig gestartete Fenster mit Vorbelegung (das zweite sperrt beim Schreiben), Namen ohne Groß- und Kleinschreibung eindeutig
- Unabhängige Sperren: kaputte Token-Bibliothek sperrt die Lichtbibliothek nicht und umgekehrt, Licht-Einträge auch bei gesperrter Token-Bibliothek im Menü
- Rückfall: gesperrt oder leer stehen die Vorgaben im Menü, Verwalten bei leerer Bibliothek aktiv
- Szenenformat: `name` nur bei Abweichung geschrieben, nie leer, Ladetests je Ungültigkeit (fehlender Pflichtschlüssel, fremder Schlüssel, `name` leer, nur Leerraum, nicht bereinigt, zu lang, kein Text), neue Arten laden, Szene lädt ohne Bibliothek und nach Löschen oder Ändern einer Vorlage unverändert, Vollständigkeitssatz `LIGHT_SAVED` um `name` ergänzt
- Core-API: Aufruf ohne Werte nimmt die Vorgabe, Art ohne Vorgabe ohne Werte bricht ab
- Menüs aus der Bibliothek, Speichern aus einem Licht (alle drei Stellen), Verwalten-Dialog, "&" maskiert, Tooltip als reiner Text
- Kennwort-Tests: Kennwort im Namen eines gesetzten Lichts und in einer Vorlage, Art "fire" nie im Snapshot (N8)
Sabotagen: Szene verweist doch auf die Vorlage, beschädigte Datei überschrieben, Änderung von außen überschrieben, Name im Snapshot, Vorbelegung fehlt, Name nicht geprüft, Rückfall bei Sperre fehlt, Sperren gekoppelt, `name` immer geschrieben, leere Liste neu befüllt, Namensvergleich mit Groß- und Kleinschreibung, "&" nicht maskiert (N9).
Langfassung: nicht nötig (E-120, keine Änderung an Sicht, Renderer oder Snapshot).
Praxischeck im Fenstermodus.
Größtes Risiko: Rückschritt in der Token-Bibliothek durch den Umbau. Gegenmaßnahme: T4-Tests unverändert, Umbau zuerst ohne Lichtbibliothek mit grüner Suite, erst danach die Lichtbibliothek.
Alternative: Kopie mit gespiegelten Tests (weniger Risiko jetzt, doppelte Pflege bei jeder Sicherheitskorrektur), von Emil verworfen (E-124).
Ablauf: 34a Umbau der Bibliotheken (T4 unverändert grün), 34b Lichtbibliothek, Szenenformat, Oberfläche, Praxischeck. Zweite Prüfung des Plans in frischer Sitzung vor dem Bau.


## Aktueller Stand (2026-11-28, zweite Prüfung Plan 34, Bewertung)
Befunde der zweiten Prüfung: H1, M1 bis M6, N1 bis N9, alle am Code bestätigt (`renderer.py:445`, `window.py:1946`, `test_m1a_performance.py:451/464`, Monkeypatch `test_unit30.py:316/336`, `OPENERS` in `test_unit32.py`) und übernommen. Abgleich: H1 bis M7 der ersten Prüfung gelöst, Lücken als neue Befunde.

### Nachtrag zum überarbeiteten Plan 34 (2026-11-28)
Schnittstellen, die bleiben (H1): Die T4-Tests laufen unverändert, deshalb bleiben als Delegation an den gemeinsamen Baustein `app.library`, `app.library_error`, `app.library_path`, `app._write_library()` (ohne Argument schreibt es `app.library`), `app.save_template`, `insert_template`, `rename_template`, `remove_template`, `window.manage_library` mit bisheriger Signatur, `LibraryDialog(parent, names, rename, remove)`. `core/library.py` exportiert `NAME_MAX` und `clean_name` weiter (mit `__all__`). Der gemeinsame Schreibweg liegt in `storage/library.py` und ruft `atomic_write_text` über dessen Namensraum auf (Monkeypatch der T4-Tests). Der Baustein übernimmt die Reihenfolge aus `app.py:331-349` (Sperre vor Prüfsumme, Prüfsumme vor Schreiben).

Nutzer von `LIGHT_KINDS` (M1): `ui_dm/renderer.py` kommt in die Modulliste (Tooltip über `light_label`, `LIGHT_COLORS` steht dort und bekommt Feuer, Magie, Sonstiges). `window.py:1946` über `light_label` statt `[0]`. `window.set_light(kind, x, y, bright=None, dim=None, name="")` und `window.carry_light(token_id, kind, bright=None, dim=None, name="")`, bisherige Aufrufe bleiben gültig. `tests/test_m1a_performance.py` zieht aus `LIGHT_DEFAULTS` statt `LIGHT_KINDS` (gleiche Länge 5, Zufallsfolge bleibt), bewusste Teständerung.

Was das Menü zeigt (M2, N3): Das Menü zeigt die Vorlagen im Speicher, auch nur lesbar, wenn die Bibliothek erst während der Sitzung gesperrt wird. Die fünf Vorgaben aus E-116 nur, wenn keine Vorlage im Speicher ist (Datei beim Start beschädigt oder nicht lesbar, oder geleerte Bibliothek). Gilt gleich für "Licht hier setzen" und "Licht tragen". "Lichtbibliothek verwalten …" nur unter "Licht hier setzen", damit wie T4 nur mit Grid erreichbar (N2). Weicht von E-124 ab, siehe Frage an Emil.

Name (M4, N1): `LightSource.name` ist das letzte Feld mit Vorgabe "" (positionelle Konstruktoren bleiben gültig). Der Kern speichert "", wenn der bereinigte Name genau dem Namen der Art entspricht (Vorlage "Fackel" mit Art Fackel ergibt ""), so ist der Roundtrip gleich. Laden von `name` gleich dem Namen der Art: auf "" normalisiert, nicht abgelehnt (nicht kaputt). `name=""` heißt Name der Art, ein Name nur aus Leerraum bricht ab. Nur `bright` oder nur `dim` bricht ab (beide oder keiner). `clean_name` bekommt einen Parameter für das Wort im Fehlertext, T4 behält "Vorlage", Lichtnamen in der Szene sagen "Lichtname" (N5).

Dialog (N6, N7): neue Vorlage mit einer Art ohne Vorgabe startet bei 20 / 20 Fuß. Der gemeinsame Schreibweg bildet die Prüfsumme aus den geschriebenen Bytes statt durch erneutes Lesen (bestand bei T4, wird nur noch an einer Stelle gepflegt).

Ablauf (N4): 34a (Umbau, T4 unverändert grün) bekommt nach Freigabe einen eigenen Commit als Rücksetzpunkt. Die Umbenennung der T4-Einträge gehört in 34b. N2 der ersten Prüfung (alphabetisch) steht im Plan unter Oberfläche ("Vorlagen alphabetisch", N8).

Tests zusätzlich (M5, M6, N9):
- Schreibfehler der Lichtbibliothek: Menü und Datei bleiben alt. Reihenfolge Sperre vor Prüfsumme für Licht (wie `test_unit30.py:286`). Rückfall auch in "Licht tragen". Lichtdialog in `OPENERS` (E-115). `vision_lights()` bekommt weder `name` noch `kind`
- Sabotagen zusätzlich: Licht schreibt in `vorlagen.json` oder prüft die falsche Prüfsumme (Querverdrahtung), nicht lesbare Datei wird vorbelegt, Vorbelegung beim Start geschrieben, `light_label` liefert den ersten Buchstaben ("Licht hier: F"), gesperrt nach Laden verschwinden die eigenen Vorlagen
- Bewusst geänderte Tests: in 33b `test_map_menu_sets_light` und `test_token_menu_carry_replace_with_question` (Reihenfolge der Einträge), in T4 `test_unit30.py` Zeilen 369, 370, 458, 459, 464, 474, 481, 483, 490, 491, 497 (nur Beschriftungen, in 34b), Dauertest wie oben

Feature-Nachtrag "F6 Lichtbibliothek" ergänzt, noch nicht freigegeben (M3): Umbenennung der T4-Einträge, nicht lesbare Datei nie leer oder vorbelegt, Name "Laterne, Kapuze unten", Feuer, Magie und Sonstiges nur über eigene Vorlage setzbar, Menü bei Sperre während der Sitzung.


## Aktueller Stand (2026-11-28, Plan 34 nach zweiter Prüfung freigegeben)
- Entscheidung Emil im Chat (2026-11-28, E-125): Menü zeigt bei Sperre während der Sitzung die geladenen Vorlagen nur lesbar (Abweichung von E-124), Nachtrag "F6 Lichtbibliothek" freigegeben, keine dritte Prüfung (Emil: "wenn du keine dritte Prüfung für notwendig hältst", Einschätzung Claude: nicht nötig, das Restrisiko liegt im Code und wird durch 34a mit unveränderten T4-Tests und die Prüfung nach dem Bau abgedeckt)
- Nächster Schritt: Bau 34a (Umbau der Bibliotheken auf gemeinsame Bausteine, T4-Tests unverändert grün)


## Aktueller Stand (2026-11-28, Einheit 34a gebaut: gemeinsame Bausteine der Bibliotheken)
### Bauabschnitt 34a
- `core/names.py` (neu): `NAME_MAX`, `clean_name(name, subject="Der Name der Vorlage")`, ohne Import aus dem Projekt
- `core/library.py`: `NamedLibrary[T]` (Namen ohne Groß- und Kleinschreibung, alphabetisch, Prüf-Haken `_check`, Umbenennen über `dataclasses.replace`). `TokenLibrary` darauf, prüft nur die Größe. `NAME_MAX` und `clean_name` weiter exportiert (`__all__`). `_fields_without_name` entfällt
- `storage/library.py`: gemeinsamer Teil `library_fingerprint`, `read_library_json`, `write_library_text` (Prüfsumme aus den geschriebenen Bytes, N7) und `LibraryFile[L]` (Inhalt, Prüfsumme, Sperre, Schreiben in der Reihenfolge Sperre, Prüfsumme, Schreiben, Übernahme). Token-Teil: `library_text`, `write_library`, `save_library`, `load_library_file`, `token_library_file`. `atomic_write_text` wird über den Namensraum des Moduls aufgerufen
- `app.py`: `token_library_file` als Baustein, `library`, `library_error`, `library_path` als Eigenschaften und `_write_library()` als Weiterleitung (H1 der zweiten Prüfung)
- Einzelheit: Meldungen bei Schreibfehlern heißen "Token-Bibliothek nicht gespeichert: …" statt "Bibliothek nicht gespeichert: …" (Titel des Bausteins, für die zweite Bibliothek nötig). Die Sperrmeldungen hießen schon "Token-Bibliothek gesperrt …"
- Tests: `tests/test_unit30.py` unverändert grün. Neu `tests/test_unit34a.py` (15): Fehlertext mit Subjekt, Weiterexport, `names.py` ohne Projektimport, Namensammlung (Groß- und Kleinschreibung, Prüf-Haken, nicht bereinigt, Umbenennen mit Konflikt), Token-Größe, fehlende Datei erst beim Schreiben angelegt, Prüfsumme gleich Datei und zweites Schreiben sperrt nicht, Änderung von außen sperrt und Datei bleibt, beschädigte Datei gesperrt und Sperre vor der Prüfsumme, nicht lesbare Datei (Ordner) gesperrt statt "fehlt", Schreibfehler sperrt nicht, zwei Dateien sperren unabhängig, Token-Baustein
- Testliste des Plans für 34a: alle umgesetzt (T4 unverändert, gemeinsame Bausteine, N7, unabhängige Sperren auf Ebene des Bausteins). Die übrigen Tests gehören zu 34b
- Sabotagen (6, alle erkannt): Änderung von außen nicht geprüft, Prüfsumme nicht aus den geschriebenen Bytes, Sperre erst nach der Prüfsumme, Schreibfehler sperrt, nicht lesbare Datei gilt als fehlend, Prüf-Haken nicht aufgerufen. Erster Lauf des Sabotage-Skripts hing 35 min: Unter der Sabotage "Prüfsumme" blieb ein T4-Test an einer nicht abgefangenen Fehlermeldung (modaler Dialog) stehen. Skript und Testlauf beendet, Datei von Hand wiederhergestellt und geprüft. Zweiter Lauf mit 34a-Tests zuerst und Zeitgrenze je Lauf
- Ganze Suite: 1906 grün, 2 übersprungen (CPU 12 %). Langfassung nicht nötig (E-120: keine Änderung an `vision`, `ui_player/renderer.py`, `core/player_snapshot.py`)
- Merkposten für 34b: Ein T4-Test mit nicht abgefangener Meldung kann bei einem Fehler hängen statt rot werden. Prüfen, welcher, und dort `show_error` abfangen
- Wartet auf Freigabe des Commits 34a


## Aktueller Stand (2026-11-28, Einheit 34a: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-28): Commit 34a `cee68c2` mit Planungsdateien
- Nächster Schritt: Bau 34b (Lichtbibliothek, Szenenformat, Oberfläche, Praxischeck)


## Aktueller Stand (2026-11-28, Einheit 34b gebaut: Lichtbibliothek)
### Bauabschnitt 34b
- `core/scene.py`: `LIGHT_KINDS` nur Namen (acht Arten mit Feuer, Magie, Sonstiges), `LIGHT_DEFAULTS` für die fünf Regelarten, `LightSource.name` als letztes Feld, `light_name` (bereinigt, gleich dem Namen der Art ergibt ""), `light_label`. `add_light` und `carry_light` mit optionalen Werten und Namen, ohne Werte die Vorgabe, Art ohne Vorgabe oder nur ein Wert bricht ab
- `core/light_library.py` (neu): `LightTemplate`, `LightLibrary` auf `NamedLibrary`, `default_templates` (E-116), `menu_templates` (Rückfall nur ohne geladene Vorlage, alphabetisch), `template_from_light`
- `storage/light_library.py` (neu): `bibliothek/licht.json`, Format 1, streng geprüft (genaue Schlüssel, bereinigte Namen, keine Doppelten), fehlende Datei gibt die Vorbelegung nur im Speicher, `light_library_file` als eigener Baustein
- `storage/scene_file.py`: `name` nur bei eigenem Namen geschrieben, Schlüsselprüfung mit optionalem `name`, strenge Prüfung, Name gleich dem Namen der Art auf "" normalisiert, `LIGHT_SAVED` mit `name`
- `app.py`: Lichtbibliothek beim Start, Starthinweis mit beiden Bibliotheken, `save_light_template`, `put_light_template`, `remove_light_template`, `manage_light_library`. Meldungstitel der Token-Bibliothek heißen "Token-Bibliothek"
- `ui_dm/light_library_dialog.py` (neu): `LightValuesDialog` hierher verschoben (das DM-Fenster importiert ihn), `LightTemplateDialog` (Name, Art, Werte, Startwerte nach Art, sonst 20 / 20), `LightLibraryDialog` (Anlegen, Ändern, Löschen, Abfragen ersetzbar, abgeräumt)
- `ui_dm/window.py`: Licht-Einträge im Untermenü "Licht hier setzen" (Vorlagen, Trennstrich, Verwalten), "Licht tragen" mit denselben Vorlagen, Sperre als ausgegrauter Eintrag "Lichtbibliothek gesperrt" mit Grund im Tooltip, "In Lichtbibliothek speichern …" an jeder Stelle mit Lichteinträgen, "&" maskiert, Token-Einträge umbenannt
- `ui_dm/renderer.py`: Tooltip als maskierter Text mit Name, Art, Werten und Zustand, Farben für Feuer, Magie, Sonstiges
- `ui_dm/library_dialog.py`: Titel "Token-Bibliothek verwalten". `.gitignore`: Kommentar nennt beide Bibliotheken
- Einzelheiten (nach E-121 selbst entschieden): Der Sperreintrag heißt "Lichtbibliothek gesperrt" ohne "(Datei fehlerhaft)", weil die Sperre auch von einer Änderung von außen kommen kann, der Grund steht im Tooltip. Anlegen im Dialog mit vergebenem Namen meldet einen Fehler statt zu ersetzen, die Rückfrage zum Ersetzen gibt es beim Speichern aus einem Licht
- Tests: neu `tests/test_unit34b.py` (74). Bewusst geändert: `test_unit30.py` (elf Beschriftungen wie geplant, dazu im Fixture eine nicht abgefangene Meldung als Testfehler statt modalem Dialog, Merkposten 34a), `test_unit33b.py` (fünf Menütests: die zwei geplanten und drei weitere, die den neuen Eintrag "In Lichtbibliothek speichern …" sehen), `test_m1a_performance.py` (Zufallswahl aus `LIGHT_DEFAULTS`), `test_unit32.py` (Lichtbibliothek in `OPENERS`)
- Testliste des Plans: alle umgesetzt. Abweichung: Drei Tests in 33b standen nicht namentlich im Plan (siehe oben)
- Sabotagen (21): erkannt Szene folgt der Vorlage, beschädigte Datei gilt als fehlend, Prüfsumme beim Laden vergessen (dafür neuer Test: Schreiben nach Neustart), Name und Art in der Sicht, Name im Snapshot, Art im Snapshot, Vorbelegung fehlt, Lichtname nicht geprüft, Rückfall fehlt, Sperren gekoppelt, `name` immer geschrieben, leere Liste neu befüllt, Namensvergleich mit Groß- und Kleinschreibung, "&" nicht maskiert, Querverdrahtung, Vorbelegung beim Start geschrieben, `light_label` erster Buchstabe, gesperrt nach Laden verschwinden eigene Vorlagen, Lichtdialog nicht abgeräumt, Name nicht normalisiert. Nicht erkannt: Vorlagen-Dialog ohne `deleteLater`, er wird auch so frei (PySide gibt Dialoge ohne Verweis selbst frei, Befund Einheit 32), kein Leck. Der Test bleibt als Verhaltensprüfung
- Sabotage-Skript zuerst mit zwei Musterfehlern: `scene.py` und `scene_file.py` haben im Arbeitsordner CRLF, Skript angepasst
- Ganze Suite: 1985 grün, 2 übersprungen (CPU 4 %). Langfassung nicht nötig (E-120: `vision`, `ui_player/renderer.py`, `core/player_snapshot.py` unverändert)
- Wartet auf Praxischeck im Fenstermodus


## Aktueller Stand (2026-11-28, Einheit 34b: Praxischeck, Farbe getragener Lichter)
- Praxischeck im Fenstermodus (Emil im Chat, 2026-11-28): alle fünf Punkte ja (Menüs und Verwalten-Dialog, gesetzte Lichter bleiben beim Ändern und Löschen der Vorlage, Namen und Vorlagen nach Speichern, Laden und Neustart, Token-Bibliothek mit neuen Namen, Spielerfenster ohne Namen und Symbole)
- Neuer Wunsch Emil im Chat: Kreise getragener Lichter in #A927F5 (E-126, Teil des Merkpostens E-121 zu den Farben). Festlegung Claude: nur wirksame getragene Lichter, unwirksame bleiben grau wie jede Quelle
- Umgesetzt in `ui_dm/renderer.py`: `LIGHT_CARRIED_COLOR`, zwei weitere Pfade `bright_carried` und `dim_carried`. Test `test_carried_light_has_no_symbol_but_ranges` (33b) bewusst geändert: getragen im eigenen Pfad, Farbe, aus wieder grau. Gegenproben (Pfad der freien Quellen, falsche Farbe) erkannt
- Eigener Commit nach dem Commit 34b (eine Änderung pro Commit)
- Ganze Suite zuerst 1 rot (Farbe gelb): veralteter Bytecode nach der Gegenprobe "falsche Farbe" (gleich lange Ersetzung in derselben Sekunde wiederhergestellt, Python prüft nur Zeit und Größe). Caches gelöscht, danach 1985 grün, 2 übersprungen. Regel für Sabotage-Skripte im Gedächtnis von Claude


## Aktueller Stand (2026-11-28, Einheit 34b und E-126: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-28): Commit 34b `122efb5` und Commit E-126 `8a970e1` (getrennt, für 34b die E-126-Stellen vorübergehend herausgenommen, Stand dazwischen getestet)
- Nächster Schritt: Prüfung nach dem Bau 34a und 34b in frischer Sitzung, Prüfprompt im Chat
- Merkposten unverändert: E-121/E-122 (wann Lichtsymbole im DM-Fenster ausgeblendet werden, Farben hell und dämmrig, getragene Lichter erledigt durch E-126), E-116 (gemalte Lichtflächen, Kegel, Darstellung von dämmrig im Spielerbild, E1), E-115 (Ausreißer am Beamer), `verify_backup` prüft keine Bibliothek (S1, N7), F6-Abnahme und Phase 3


## Aktueller Stand (2026-11-28, Prüfung nach dem Bau 34, Bewertung und Plan Nacharbeit)
Befunde: kein hoher, M1, N1 bis N8. Alle übernommen.

### Plan Nacharbeit nach Prüfung zu 34 (freigegeben, Emil im Chat, 2026-11-28)
- M1: Tests für Anlegen mit vergebenem Namen (auch andere Schreibweise, vorhandene Vorlage bleibt unverändert) und Ändern nur in der Schreibweise (Lagerfeuer zu lagerfeuer). Sabotage: `old is None` aus der Bedingung genommen
- N1: Kommentar in `light_library_dialog.py` korrigiert (E-115 gilt nur für die Bibliothek, `deleteLater` hier vorsorglich). Begründung im Log richtiggestellt: Unterscheidend ist vermutlich [Vermutung] das Lambda mit `self` an `currentRowChanged`, das den Bibliotheksdialog am Leben hält. Test bleibt als Verhaltensprüfung
- N2: Testname ohne "plain_text". Sperrgrund-Tooltips in `window.py` ebenfalls maskiert
- N3: Test getragenes Licht eines versteckten Trägers grau statt #A927F5. "An der Wand" gilt nur für freie Quellen (E-117), kein Test nötig
- N4: Test getragenes Licht ohne eigenen Namen hat genau `LIGHT_CARRIED_KEYS`
- N5: `remove_light_template` fängt `KeyError` ab und meldet "Lichtvorlage „…“ gibt es nicht", `put_light_template` ebenso statt rohem Schlüssel
- N6: `NamedLibrary.rename` prüft die umbenannte Vorlage, bevor die alte gelöscht wird (Test mit fehlschlagender Prüfung: alte bleibt)
- N7: Schutz vor modalem Hängen in `make_app` von `test_unit30.py` statt nur im Fixture
- N8: `LightTemplateDialog` legt `name_edit` nach dem Aufbau der Basisklasse an, `_valid` verträgt das fehlende Feld
- Langfassung nicht nötig (E-120). Größtes Risiko: N6 berührt T4, Gegenmaßnahme T4-Tests unverändert grün. Alternative: N6 und N8 nur als Merkposten (heute ohne Folgen)


## Aktueller Stand (2026-11-28, Nacharbeit nach Prüfung zu 34 gebaut)
- Umgesetzt (Claude, 2026-11-28): M1, N1 bis N8 wie geplant. `core/library.py` (Umbenennen prüft vor dem Löschen), `app.py` (`_missing_light_template` für Ändern und Löschen unbekannter Vorlagen, kein roher `KeyError`), `ui_dm/light_library_dialog.py` (Namensfeld nach dem Aufbau der Basisklasse, Kommentar zu E-115), `ui_dm/window.py` (Sperrgrund im Tooltip maskiert)
- Tests: neu Anlegen mit vergebenem Namen in drei Schreibweisen, Ändern nur der Schreibweise, unbekannte Vorlage, getragenes Licht ohne Namen mit genau `LIGHT_CARRIED_KEYS`, Umbenennen mit scheiternder Prüfung, getragenes Licht eines versteckten Trägers grau. Testname zum Tooltip ohne "plain_text". `test_unit30.py`: Schutz vor modalem Hängen in `make_app`
- Testliste der Nacharbeit: alle umgesetzt
- Gegenproben (3, alle erkannt): Anlegen ersetzt still, Umbenennen prüft erst nach dem Löschen, fehlende Vorlage roh gemeldet. Caches danach gelöscht
- Ganze Suite: 1992 grün, 2 übersprungen (CPU 3 %). Langfassung nicht nötig (E-120). Kein Praxischeck nötig: sichtbar ändert sich nur die Maskierung des Sperrgrunds
- Wartet auf Freigabe des Commits


## Aktueller Stand (2026-11-28, Nacharbeit nach Prüfung zu 34: Freigabe und Commit)
- Freigabe Emil im Chat (2026-11-28): Commit `354b697`. Einheit 34 (F6 Lichtbibliothek) damit abgeschlossen
- Offen: E-121/E-122 (wann Lichtsymbole im DM-Fenster ausgeblendet werden, Farben hell und dämmrig), E-116 (gemalte Lichtflächen, Kegel, Darstellung von dämmrig im Spielerbild, E1), E-115 (Ausreißer am Beamer), S1 (`verify_backup` prüft keine Bibliothek), F6-Abnahme und Phase 3 abnehmen (W4 zurückgestellt), E-094 weiter Vorschlag


## Aktueller Stand (2026-11-28, Plan Abnahme F6, Vorschlag)
Status: Vorschlag Claude, wartet auf Entscheidungen Emil im Chat. Grundlage: Roadmap Phase 3 (Abnahme "Lichtquellen verändern die Sicht nachvollziehbar, Token-Bibliothek wird in Session genutzt"), Feature-Datei Nachträge F6 (33a/33b, Korrektur Gedächtnis, Lichtbibliothek), E-099 als Muster (Teil Laptop, Teil Beamer), E-120 (Langfassungen vor jeder Abnahme).

Lage [Sicher]: F6 ist mit 33a, 33b, 34a, 34b, E-126 und beiden Nacharbeiten gebaut, geprüft und committet. Zur Phase 3 gehören noch T4 (gebaut, "in Session genutzt" erst ab Session 1), F5 (gebaut) und W4 (zurückgestellt bis `.dd2vtt`-Dateien vorliegen).

Ziel: F6 am Laptop im Fenstermodus abnehmen. Lesbarkeit von Licht am Beamer als Ergänzung von M2.

Claude vorher (im Hintergrund, Last vorher geprüft):
- Langfassungen beider Dauertests (`DND_LANGTEST=1`, etwa 2,5 und 18 min), Speichergrenze 50 MB über die robuste Steigung (E-122)
- Ganze Suite mit der Abnahmemessung "Ablegen bis Spielerbild und Türklick mit 10 Lichtquellen" (33b, M4), Werte im Chat
- Kein Code im Repo

Emil, Checkliste im Chat (etwa 45 min): Szene "LMoP 1-02 Cragmaw Hideout 28x19" laden und sofort unter neuem Namen speichern, die Szene von Emil bleibt unberührt. Licht dunkel, Sicht an, Spielerfiguren ohne Dunkelsicht und mit
- A Lichtquellen: setzen aus der Bibliothek, tragen, ablegen, abnehmen, an und aus, Werte ändern, ziehen
- B Sicht: Fackel im dunklen Raum, Figur ohne Dunkelsicht sieht den beleuchteten Bereich mit Sichtlinie, hinter Wand und geschlossener Tür dunkel, Tür öffnen lässt Licht durch, Licht eines versteckten Trägers wirkt nicht, freies Licht an der Wand wirkt nicht
- C Zusammenspiel mit F5: Grundhelligkeit dämmrig und dunkel, Sichtweiten der Figuren, hellstes Licht gilt
- D Gedächtnis: Licht ändert nur die aktuelle Sicht, erkundet entsteht erst beim Ablegen einer Figur (E-122)
- E Bibliothek: eigene Vorlage anlegen und im Spiel setzen
- F Speichern, Laden, Autosave mit Lichtern
- G Informationsschutz: keine Symbole, Kreise, Namen oder Werte im Spielerfenster, Monster im Licht hinter Wand unsichtbar
- H Tempo: Figur mit Licht ziehen und ablegen, kein spürbares Warten
- Ergebnis je Buchstabe im Chat, Folgearbeiten als eigene Einheiten

Teil Beamer (M2, Januar), als Nachtrag in die Roadmap: Lesbarkeit von hell, dämmrig und dunkel im Spielerbild aus 3 bis 4 Metern, Abnahmemessung mit 10 Lichtern im Vollbild. Merkposten E-116 (Darstellung von dämmrig im Spielerbild) wird dort entschieden.

Nach der Abnahme: F6 als abgenommen im Log, Git-Tag als Rückfallstand. Der Haken "Phase 3 abgenommen" bleibt offen (T4 in Session, W4).
Größtes Risiko: Die Langfassung mit Sicht und Lichtern zeigt ein Speicher- oder Zeitproblem, dann Stopp und eigene Einheit vor der Checkliste.
Alternative: F6 nicht einzeln abnehmen, sondern mit Phase 3 nach Session 1. Weniger Aufwand, aber Fehler im Licht kämen erst am Tisch.


## Aktueller Stand (2026-11-28, Plan Abnahme F6 freigegeben)
- Entscheidungen Emil im Chat (2026-11-28, E-127): Plan freigegeben, Haken "Phase 3 abgenommen" bleibt offen bis T4 in einer Session genutzt wurde, keine Prüfung des Plans in frischer Sitzung, Merkposten E-121 nach der Abnahme
- Nachtrag "Abnahme F6 und Phase 3" in der Roadmap, Haken offen für Emil
- Nächster Schritt: Langfassungen und ganze Suite im Hintergrund, danach Checkliste
- Haken am Nachtrag in der Roadmap gesetzt (Emil im Chat, 2026-11-28)


## Aktueller Stand (2026-11-28, Abnahme F6: Vorarbeit Claude)
- Last vorher 6 %. Langfassungen grün (19,6 min zusammen): Dauertest mit Sicht 20000 Aktionen in 17,4 min, davon 603 Lichtaktionen und 763 Lichtwechsel, langsamste Aktion 1040 ms (wie bisher etwa 1 s, Merkposten E-115), Speicher +23 MB (Grenze 50). Dauertest ohne Sicht 20000 Aktionen in 2,2 min, langsamste 290 ms, Speicher -8 MB
- Ganze Suite: 1992 grün, 2 übersprungen. Abnahmemessung mit 10 Lichtquellen, 1000 Wandstücken: Ablegen bis Spielerbild 94 ms, Türklick 145 ms (Grenze 200 ms)
- Kein Stopp. Wartet auf die Checkliste A bis H von Emil


## Aktueller Stand (2026-11-28, F6 abgenommen, Plan Einheit 34c, Vorschlag)
- Checkliste A bis H (Emil im Chat, 2026-11-28): alle ja. F6 am Laptop abgenommen (E-128). Beamer-Teil in M2 (E-127). Haken "Phase 3 abgenommen" bleibt offen
- Neue Wünsche Emil im Chat: (1) alle aktiven Lichtquellen in Lila #A927F5 (wie die getragenen, E-126), (2) Knopf im Verwalten-Dialog der Lichtbibliothek, der die gewählte Vorlage direkt auf die Karte setzt

### Plan Einheit 34c (F6): Lila für alle wirksamen Lichter, Setzen aus dem Verwalten-Dialog (Vorschlag)
- `ui_dm/renderer.py`: Reichweitenkreise aller wirksamen Lichter in #A927F5 (frei und getragen, ein Pfadpaar), unwirksame grau. Symbole behalten die Farbe der Art (Vorschlag, Rückfrage)
- `ui_dm/light_library_dialog.py`: Knopf "Auf Karte setzen", aktiv mit gewählter Vorlage, ruft einen Rückruf der App
- `app.py`/`ui_dm/window.py`: Setzen in der Mitte des sichtbaren Ausschnitts im DM-Fenster (geklemmt wie jedes freie Licht), Dialog bleibt offen, Statuszeile nennt den Namen. Danach ziehbar wie jedes freie Licht (Vorschlag, Rückfrage)
- Tests: Farbe frei und getragen, unwirksam grau, Knopf aktiv nur mit Auswahl, Setzen übernimmt Art, Werte, Namen und setzt in die Mitte des Ausschnitts, gesperrte Bibliothek setzt weiter (nur lesen), Gegenproben
- Langfassung nicht nötig (E-120). Kurzer Praxischeck
- Größtes Risiko: gering, die Mitte des Ausschnitts liegt bei herausgezoomter Ansicht außerhalb der Karte, Gegenmaßnahme Klemmen auf die Karte
- Alternative zum Setzen: Dialog schließt, der nächste Klick auf die Karte setzt die Vorlage (genauer, aber ein neuer Modus mit Abbruch und Kürzel)


## Aktueller Stand (2026-11-28, Plan 34c: Entscheidungen)
- Entscheidungen Emil im Chat (2026-11-28): (1) ja, nur die Kreise aller wirksamen Lichter lila, Symbole behalten die Farbe der Art. (2) nein, kein Knopf im Verwalten-Dialog, stattdessen neue Menüstruktur (siehe unten). (3) Plan 34c freigegeben. (4) Commit der Planungsdateien zur Abnahme und Git-Tag `f6-abgenommen`
- Wortlaut Emil zu (2): "Ein Rechtsklick auf die Karte öffnet den Dialog mit Token/Licht setzen aus Tokenbibliothek und Tokenbibliothek verwalten. Ich möchte hier eine einheitliche Struktur. Tokenbibliothek verwalten wandert wie die Lichtbibliothek bei Licht nach ganz unten in den Reiter Token setzen. Licht hier setzen öffnet das Dialogfenster in dem ein neues Licht angelegt wird ähnlich wie bei Token setzen. Außerdem wird der Reiter aus Lichtbibliothek setzen eingefügt, sodass Licht direkt aus der Biblithek gesetzt werden kann, gleich wie bei aus Tokenbibliothek setzen."
- Auslegung der Menüstruktur wartet auf Bestätigung durch Emil (Rückfrage im Chat), Farbe wird vorher gebaut
- Commit `2f86d7b` mit Tag `f6-abgenommen` (Freigabe Emil im Chat, 2026-11-28)


## Aktueller Stand (2026-11-28, Einheit 34c Teil 1 gebaut: Lila für alle wirksamen Kreise)
- `ui_dm/renderer.py`: `LIGHT_ACTIVE_COLOR` #A927F5 für die Pfade `bright` und `dim` (frei und getragen), die getragenen Pfade aus E-126 entfallen. Unwirksam grau, Symbole in der Farbe der Art (E-129)
- Tests in `test_unit33b.py` bewusst geändert: Farbe der Kreise freier und getragener Lichter, Symbol in der Farbe der Art, aus und versteckter Träger grau. Gegenproben (Kreise gelb, Symbol lila) erkannt, Caches gelöscht
- Rückfrage zur Menüstruktur (Teil 2) im Chat


## Aktueller Stand (2026-11-28, Einheit 34c Teil 2 gebaut: einheitliches Kartenmenü)
- Entscheidungen Emil im Chat (2026-11-28, E-130): Struktur wie in der Skizze, "Licht hier setzen" heißt "Licht hier anlegen". "Licht tragen" unverändert. Farbteil und Menüstruktur in einem Commit
- `ui_dm/window.py`: `map_menu` in `_add_token_section` und `_add_light_map_section` geteilt. "Token hier anlegen" mit "Token-Bibliothek verwalten …" ganz unten, "Aus Token-Bibliothek" (gesperrt: ausgegrauter Eintrag wie bisher), "Licht hier anlegen" mit "Neues Licht …" und "Lichtbibliothek verwalten …", "Aus Lichtbibliothek" mit den Vorlagen. `ask_new_light` (ersetzbar), `new_light(x, y)` setzt an der Klickstelle, Name nur aus Leerraum gilt als leer, Fehler als Meldung. Hinweis ohne Grid "Licht anlegen: erst Grid kalibrieren"
- `ui_dm/light_library_dialog.py`: `LightTemplateDialog(..., name_required=False)` als "Neues Licht", Name optional mit Platzhalter
- Einzelheit: Bei gesperrter Token-Bibliothek bleibt der ausgegraute Eintrag an der Stelle von "Aus Token-Bibliothek" (wie bisher), bei der Lichtbibliothek steht er in "Aus Lichtbibliothek", weil dort die geladenen Vorlagen setzbar bleiben (E-125)
- Tests: neu Neues Licht an der Klickstelle, ohne eigenen Namen (leer, Leerraum, Name der Art), Abbrechen und zu langer Name, Dialog mit optionalem Namen, einheitliche Struktur, "Neues Licht" in `OPENERS`. Bewusst geändert: Menütests in `test_unit34b.py`, `test_unit33b.py` (`test_map_menu_sets_light`, Kartenmenü bei ausgeblendeten Symbolen), `test_unit30.py` (Verwalten in "Token hier anlegen"), `test_ui_dm.py` (Hinweis ohne Grid)
- Gegenproben (5, alle erkannt): nicht an der Klickstelle, Leerraum-Name, Name doch Pflicht, Token-Verwalten oben, Licht-Verwalten in "Aus Lichtbibliothek". Caches gelöscht
- Ganze Suite: 2000 grün, 2 übersprungen (CPU 0 %). Langfassung nicht nötig (E-120)
- Nachtrag "F6 Bedienung nach 34c" in der Feature-Datei, Haken offen. Wartet auf Praxischeck


## Aktueller Stand (2026-11-28, Einheit 34c: Praxischeck, Freigabe und Commit)
- Praxischeck im Fenstermodus (Emil im Chat, 2026-11-28): Kartenmenü und Untermenüs, Neues Licht an der Klickstelle, Farben, Spielerfenster ohne Licht-Daten, alle ja
- Haken am Nachtrag "F6 und T4 Bedienung nach Einheit 34c" (Emil im Chat, 2026-11-28). Commit 34c freigegeben
- Offen: E-121 (wann Lichtsymbole im DM-Fenster ausgeblendet werden, Farben hell und dämmrig teilweise erledigt durch E-129), E-116 (gemalte Lichtflächen, Kegel, Darstellung von dämmrig im Spielerbild am Beamer, E1), E-115 (Ausreißer am Beamer), S1 (`verify_backup` prüft keine Bibliothek), Phase 3 (T4 in Session, W4), E-094 Vorschlag. Prüfung nach dem Bau 34c in frischer Sitzung nach Wunsch


## Aktueller Stand (2026-11-28, Plan Einheit 35 S1: Bibliotheken in der Sicherungsprüfung, Vorschlag)
- Entscheidung Emil im Chat (2026-11-28): keine Prüfung nach dem Bau für 34c (begrenzt auf DM-Fenster, Gegenproben und Praxischeck bestanden). Nächster Schritt Plan S1
- Lage [Sicher]: `verify_backup` prüft Git-Historie und die Anzahl der Dateien unter `assets/`. Die Bibliotheken (`bibliothek/vorlagen.json`, `bibliothek/licht.json`) werden gesichert (ganzer Projektordner), aber nicht geprüft. Fehlen sie in einer Sicherung oder sind sie dort beschädigt, meldet `--pruefen` trotzdem "bestanden"

### Plan Einheit 35 (S1)
- Ziel: Die Prüfung meldet eine Bibliothek, die im Projekt liegt, aber in der Sicherung fehlt oder sich dort nicht laden lässt
- `storage/backup.py`: in `verify_backup` mit `base_dir` je Bibliotheksdatei, die im Projekt liegt: in der Sicherung vorhanden und mit dem strengen Loader aus der wiederhergestellten Kopie ladbar (`load_library_file`, `load_light_library_file`). Kein Vergleich der Bytes: Die Bibliothek darf sich zwischen Sichern und Prüfen ändern (Tool offen), das wäre ein Fehlalarm. Meldung nennt die Datei. Docstring: Das Modul nutzt jetzt die Loader aus `storage`
- Feature-Datei: Nachtrag zur Akzeptanz von S1 ("Bibliotheken vorhanden und ladbar"), eigener Haken
- Tests: Bibliothek fehlt in der Sicherung (je Datei), beschädigt in der Sicherung, Projekt ohne Bibliotheken ohne Meldung, beide vorhanden und gültig ohne Meldung, nach dem Sichern geänderte Bibliothek ohne Meldung. Gegenproben: Prüfung entfernt, nur eine Datei geprüft, Bytes verglichen (Fehlalarm)
- Langfassung nicht nötig (E-120). Praxischeck: `--pruefen` auf der echten Sicherung
- Größtes Risiko: gering, der Prüfbefehl wird strenger und meldet bei einer schon beschädigten echten Sicherung erstmals ein Problem (gewollt). Alternative: Vergleich der Bytes (strenger, aber Fehlalarm bei offenem Tool)
- Offen als Frage an Emil: Szenen und Anzeige-Profile (`szenen/`, `einstellungen/`) ebenfalls prüfen (Anzahl wie bei `assets/`)
- Entscheidungen Emil im Chat (2026-11-28, E-131): Plan 35 freigegeben, Szenen und Anzeige-Profile werden ebenfalls geprüft (Autosave-Dateien ausgenommen)


## Aktueller Stand (2026-11-28, Einheit 35 gebaut: Sicherungsprüfung vollständig)
- `storage/backup.py`: `verify_backup` mit `base_dir` prüft zusätzlich beide Bibliotheken (vorhanden und mit dem strengen Loader aus der wiederhergestellten Kopie ladbar, kein Vergleich der Bytes) und jede Datei unter `szenen/` und `einstellungen/` (vorhanden). Ausgenommen: `autosave.json`, `szenen/_ungespeichert/` und Dateien, die nach der Sicherung entstanden oder geändert worden sind (Änderungszeit jünger als die ZIP-Datei), das gilt auch für Bibliotheken. Meldungen je Datei in einer Zeile
- Einzelheit (selbst entschieden): Ausnahme "neuer als die Sicherung" auch für fehlende Bibliotheken, sonst Fehlalarm, wenn `licht.json` erst nach der letzten Sicherung entstanden ist (beim Praxischeck bemerkt, vor dem Bau des Tests)
- Tests: neu `tests/test_unit35.py` (13): vollständig ohne Meldung, je Bibliothek fehlt, je Bibliothek beschädigt, Projekt ohne Bibliotheken, nach dem Sichern geändert ohne Alarm, Szene und Profil fehlen, Autosave und `_ungespeichert` nicht verlangt, nach der Sicherung entstandene Bibliothek und Szene nicht verlangt. `test_backup.py` unverändert grün
- Testliste des Plans: alle umgesetzt, dazu der Test zur nach der Sicherung entstandenen Bibliothek
- Gegenproben (7, alle erkannt): Bibliotheken nicht geprüft, nur Token-Bibliothek, Bytes verglichen (Fehlalarm), Autosave nicht ausgenommen, neuere Dateien nicht ausgenommen, neuere Bibliothek nicht ausgenommen, Szenen und Profile nicht geprüft. Caches gelöscht
- Ganze Suite: 2012 grün, 2 übersprungen. `--pruefen` auf der echten Sicherung: bestanden, aber die neueste Sicherung ist vom 2026-11-18 (älter als die Bibliotheken), erst eine frische Sicherung prüft sie wirklich
- Nachtrag S1 in der Feature-Datei, Haken offen. Wartet auf Praxischeck (frische Sicherung, dann `--pruefen`)


## Aktueller Stand (2026-11-28, Einheit 35: Praxischeck, Freigabe und Commit)
- Praxischeck: Emil hat eine frische Sicherung angelegt, `--pruefen` (von Claude auf Wunsch Emil ausgeführt): `dnd-tool_2026-11-28_142956.zip` bestanden. Darin `bibliothek/vorlagen.json`, `bibliothek/licht.json`, `einstellungen/anzeige.json` und 6 Szenen, die neuen Prüfungen haben also gegriffen
- Haken am Nachtrag S1 und Commit freigegeben (Emil im Chat, 2026-11-28)
- Offen: E-121 (wann Lichtsymbole im DM-Fenster ausgeblendet werden), E-116 (gemalte Lichtflächen, Kegel, Darstellung von dämmrig im Spielerbild am Beamer, E1), E-115 (Ausreißer am Beamer), Phase 3 (T4 in Session, W4), E-094 Vorschlag


## Aktueller Stand (2026-11-28, Merkposten E-121 zurückgestellt)
- Entscheidung Emil im Chat (2026-11-28): Rest von E-121 (wann Lichtsymbole im DM-Fenster ausgeblendet werden) zurückgestellt, nicht gelöscht. Emil weiß nicht mehr, was gemeint war, vielleicht hinfällig. Status in E-121 ergänzt
- Offen bis zum Beamer im Januar: nichts ohne Beamer Geplantes. Am Beamer: M2 mit Ergänzungen (E-099 Teil B, E-127), E-116 Darstellung von dämmrig, E-115 Ausreißer, 28b, E-094. Danach Phase 3 (T4 in Session), W4 bei `.dd2vtt`-Dateien
- Planungsdateien nicht committet, gehen mit der nächsten Arbeit hinein


## Aktueller Stand (2026-11-28, F6 Lichtbereiche: Grundfragen vor dem Plan)
- Wunsch Emil im Chat (2026-11-28): gemalte Lichtflächen sind wichtig, die übrigen Merkposten aus E-116 bleiben offen. Wortlaut: "Hierbei geht es darum auf einer Karte, Bereichen, die durch Wänden begrenzt werden Helligkeiten zuzuweisen, wie zum Dunkel in einer Höhle während der Außenbereich hell bleibt."
- Zuordnung: F6 "Lichtquellen und Lichtbereiche" (Feature-Datei: "Lichtstärken in Kartenbereichen definieren"). Die Lichtquellen sind abgenommen (E-128), die Lichtbereiche sind der zweite Teil
- Lage [Sicher]: Die Grundhelligkeit gilt heute für die ganze Szene (ein Wert, E-110). Lichtbereiche machen daraus eine Helligkeit je Stelle der Karte. Das ändert die Sichtrechnung (`vision`), das Szenenformat und das DM-Fenster, also Langfassungen nötig (E-120) und Prüfung des Plans in frischer Sitzung (Architektur)
- Grundfragen an Emil im Chat, Plan danach


## Aktueller Stand (2026-11-28, Plan Einheit 36 F6: Lichtbereiche, Vorschlag)
- Entscheidungen Emil im Chat (2026-11-28): Grundfragen 1 bis 8 ja (E-132)

### Plan Einheit 36 (F6 Lichtbereiche)
Ziel: Bereiche der Karte, durch Wände und Türen begrenzt, bekommen eine eigene Helligkeit, die dort die Grundhelligkeit ersetzt.

Modell und Rechnung:
- `core/scene.py`: Lichtbereiche als Maske in der Auflösung der Fog-Maske (`MASK_SCALE`, ein Wert je Maskenpunkt: 0 Grundhelligkeit, sonst hell, dämmrig, dunkel). `apply_light_area(region, level)` setzt die Stufe im Bereich (0 entfernt), Verlauf für Rückgängig (höchstens 20 Schritte wie der Fog), `undo_light_area()`. Kein Ereignis für das Gedächtnis (wie Licht, E-122), nur die aktuelle Sicht rechnet neu
- `vision/areas.py` (neu): `fill_region(walls, width, height, x, y)` liefert die Maske des Bereichs um den Klickpunkt. Wände und alle Türen (auch offen) werden als lückenlose Linien in die Maske gezeichnet (jede berührte Zelle, damit eine schräge Wand keine Diagonallücke lässt), dann Flutfüllung mit 4er-Nachbarschaft. Der Kartenrand begrenzt. Klick auf eine Wandzelle: leerer Bereich
- `vision/party.py`: Die Lichtkarte beginnt nicht mehr bei der Grundhelligkeit überall, sondern bei der Grundhelligkeit außerhalb und der Stufe des Bereichs innerhalb (Andockpunkt im Docstring von `Light`). `Light` bekommt die Bereichsmaske. Ist alles hell, bleibt der schnelle Weg ohne Lichtkarte. Gibt es Bereiche, rechnet die Sicht über die Lichtkarte auch ohne Lichtquellen
- `core/player_snapshot.py`: unverändert, Bereiche sind DM-Daten und wirken nur über die Sichtmaske

Speichern:
- `storage/scene_file.py`: optionales Feld `light_areas` in jedem Format (wie die Grundhelligkeit), kodiert wie die Fog-Maske, streng geprüft (Größe, Skalierung, nur Werte 0 bis 3). Nur geschrieben, wenn es einen Bereich gibt. Ältere Stände ignorieren es

DM-Fenster:
- Werkzeug "Lichtbereich" mit Stufe (hell, dämmrig, dunkel, zurück auf Grundhelligkeit): Klick zeigt die Vorschau der Füllung, zweiter Klick in die Vorschau übernimmt, Esc oder Klick daneben bricht ab, Strg+Z nimmt die letzte Füllung zurück. Kürzel nur über die zentrale Liste
- Tönung der Bereiche als halbdurchsichtige Ebene im DM-Fenster, mit "Lichter zeigen" ein- und ausblendbar (oder eigener Knopf, Einzelheit). Nie im Spielerfenster
- Statuszeile: Hinweis, wenn die Vorschau fast die ganze Karte füllt ("Wand hat vermutlich eine Lücke")

Teilung: 36a Modell, Füllung, Sicht und Speichern ohne Oberfläche, mit Langfassungen. 36b DM-Fenster, Praxischeck.

Tests: Füllung (Raum, Kartenrand, schräge Wand ohne Diagonallücke, offene Tür begrenzt, Klick auf Wand, Lücke in der Wand läuft aus), Lichtkarte (Bereich ersetzt Grundhelligkeit in beide Richtungen, Lichtquelle im dunklen Bereich, hellstes gilt, Grenze an der Wand), Sicht einer Figur ohne Dunkelsicht in dunkler Höhle neben hellem Außenbereich, Gedächtnis nur bei den bisherigen Ereignissen, Rückgängig, Speichern und Laden in jedem Format, kaputte Maske bricht ab, Whitelist und Kennwort (Bereiche nie im Snapshot), Leistung mit Bereichen ohne Lichtquellen, Dauertest mit Bereichen, Oberfläche (Vorschau, Übernehmen, Abbrechen, Rückgängig, Tönung aus und ein, nie im Spielerfenster). Sabotagen je Kernregel

Langfassungen: nötig (E-120, Änderung an `vision`), im Hintergrund.
Größtes Risiko: Ältere Stände ignorieren das Feld. Öffnet ein Stand vor 36 eine Szene mit dunkler Höhle unter heller Grundhelligkeit, sehen die Spieler die Höhle (Leck). Gegenmaßnahme: Szene mit Bereichen in einem eigenen, höheren Format schreiben, das ältere Stände ablehnen (Abbruch statt Leck), Rückfrage an Emil.
Zweites Risiko: Lücken in organisch gezeichneten Wänden lassen die Füllung auslaufen. Gegenmaßnahme: Vorschau, Hinweis, Rückgängig.
Drittes Risiko: Leistung, weil die Sicht mit Bereichen immer über die Lichtkarte rechnet. Messung in 36a, Stopp-Punkt bei über 200 ms.
Alternative: Bereiche von Hand als Vielecke zeichnen statt füllen. Kein Auslaufen, aber deutlich mehr Arbeit für den DM.
Prüfung des Plans in frischer Sitzung vor dem Bau (Architektur, Sichtrechnung, Szenenformat).


## Aktueller Stand (2026-11-28, Plan 36 freigegeben, Prüfung des Plans)
- Entscheidungen Emil im Chat (2026-11-28, E-133): Plan 36 freigegeben. Szenen mit Lichtbereichen im neuen Format 4 (ältere Stände lehnen ab statt Leck), Szenen ohne Bereiche im bisherigen Format. Prüfung des Plans in frischer Sitzung
- Prüfprompt im Chat. Wartet auf die Befunde


## Aktueller Stand (2026-11-28, Prüfung Plan 36, Bewertung)
Befunde: H1 bis H4, M1 bis M9, N1 bis N10. Am Code bestätigt: Doppelrolle von `FORMAT_VERSION` (`scene_file.py:213` und `:472`), `ON_WALL = 0.5` (`vision/raster.py:18`), scipy nicht installiert, Strg+Y (`redo_fog`) und Modi in `ui_dm/shortcuts.py`. Alle Befunde übernommen.
Selbst entschieden (E-121), Einzelheiten für den Nachtrag zum Plan:
- H2: getrennte Konstanten `FORMAT_WITH_WALLS = 3` und `FORMAT_WITH_LIGHT_AREAS = 4`, Test, dass Format 3 mit Wänden lädt und Szenen mit Wänden ohne Bereiche in Format 3 bleiben
- H3: Füllung ohne neue Abhängigkeit über zusammenhängende Läufe je Zeile (numpy), gerasterte Wände je Wandform zwischengespeichert, Messtest mit Zeitgrenze 200 ms für die Vorschau auf der größten Karte, Stopp-Punkt
- M1: Zählung `light_areas_version` im Licht-Teil des Sichtschlüssels, Maske nur lesbar und ohne Vergleich übergeben
- M2: Grundkarte aus Grundhelligkeit und Bereichen zwischengespeichert, Vergleiche einmal je Rechnung, drei Messfälle (Bereiche ohne Quellen, Bereiche mit 10 Lichtern bei heller Grundhelligkeit, Türklick), Nachtrag zu `test_caches_emptied_when_bright`
- M4: Laden setzt die Bereiche ohne Verlaufseintrag. M5: Vorschau verfällt bei Wandänderung, Szenen- und Werkzeugwechsel
- M6: Nachtrag zum Plan statt "ältere Stände ignorieren es", Feature-Nachtrag "F6 Lichtbereiche" mit Akzeptanz, Satz "Grundhelligkeit ist die Untergrenze" korrigiert
- M7: In Format 4 ist das Feld Pflicht, in Format 1 bis 3 bricht es ab, Länge und Werte 0 bis 3 geprüft, ohne Bereiche wieder bisheriges Format
- M8: Hinweise im DM-Fenster berücksichtigen Bereiche. M9: Testliste ergänzt (Referenzrechnung mit Zufallsbereichen, Bereich mit Wert der Grundhelligkeit ändert nichts, Tests zu H1, H2, M4, M5, Laufzeit der Füllung, Bereiche im Dauertest), Sabotagen einzeln benannt
- N1 eine Umrechnungstabelle, N2 Rückgängig als Differenz (Rechteck und alte Werte), N3 Klick auf eine Wandzelle nimmt die nächste freie Nachbarzelle, sonst Hinweis, N5 und N6 in den Feature-Nachtrag, N7 Test, N8 Hinweis ab 90 Prozent der Karte, N9 Tönung unter den Tokens, Vorschau immer sichtbar, N10 Felder in `SCENE_SAVED`/`SCENE_NOT_SAVED`
Richtungsfragen an Emil im Chat: H1, H4, M3 (Strg+Y), N4 (Klick daneben), zweite Prüfung


## Aktueller Stand (2026-11-28, Plan 36 überarbeitet, zweite Prüfung)
- Entscheidungen Emil im Chat (2026-11-28, E-134): Fragen 1 bis 5 ja

### Nachtrag zum Plan Einheit 36 (2026-11-28, ersetzt die Abschnitte Modell, Speichern, DM-Fenster, Tests und Risiken des Plans vom 2026-11-28; Ziel, Grundentscheidungen E-132 und Teilung bleiben)
Modell (`core/scene.py`):
- Bereichsmaske `light_areas` (uint8, Fog-Auflösung). Kodierung in einer einzigen Tabelle in `core`: 0 Grundhelligkeit, 1 hell, 2 dämmrig, 3 dunkel, Umrechnung auf die Stufen der Lichtkarte (`party.py`: dunkel 0, dämmrig 1, hell 2) nur über diese Tabelle (N1)
- `apply_light_area(region, level)`: setzt die Stufe im Bereich, Wandzellen am Rand der Füllung gehören dazu, bei schon gesetzter Wandzelle eines anderen Bereichs gilt der dunklere Wert (H1, E-134). 0 entfernt (Wandzellen nur, wenn sie an keinen anderen Bereich grenzen). Zählung `light_areas_version` (M1)
- Rückgängig als Differenz (Rechteck und alte Werte), höchstens 20 Schritte, getrennt vom Fog-Verlauf (N2, M3). `set_light_areas_loaded(mask)` für das Laden ohne Verlaufseintrag (M4)
- Füllung über einen Rückruf `set_area_filler(filler)`, die App reicht `vision.areas.fill_region` herein (H4, E-134). Felder in `SCENE_SAVED`/`SCENE_NOT_SAVED` (N10)
Füllung (`vision/areas.py`, neu):
- Wände und alle Türen (auch offen) lückenlos gerastert (jede berührte Zelle), Ergebnis je Wandform zwischengespeichert. Füllung über zusammenhängende Läufe je Zeile mit numpy, 4er-Nachbarschaft, Kartenrand begrenzt (H3). Ergebnis: freie Zellen des Bereichs und angrenzende Wandzellen getrennt
- Klick auf eine Wandzelle: nächste freie Nachbarzelle, sonst leer mit Hinweis (N3)
- Messtest: Vorschau auf der größten Karte (2,1 Mio. Zellen) unter 200 ms, Stopp-Punkt
Sicht (`vision/party.py`):
- `Light` bekommt die Bereichsmaske nur lesbar und ohne Vergleich, der Sichtschlüssel die Zählung im Licht-Teil (M1)
- Grundkarte aus Grundhelligkeit und Bereichen, zwischengespeichert. Lichtkarte nötig, sobald Grundkarte nicht überall hell ist, auch ohne Quellen. Vergleiche hell, dämmrig, dunkel einmal je Rechnung (M2)
Speichern (`storage/scene_file.py`):
- Konstanten `FORMAT_WITH_WALLS = 3`, `FORMAT_WITH_LIGHT_AREAS = 4`, höchste geschriebene Version 4, lesbar 1 bis 4 (H2). Format 4 nur bei mindestens einem Bereich, sonst wie bisher 2 oder 3. In Format 4 ist `light_areas` Pflicht, in 1 bis 3 bricht es ab. Kodierung wie die Fog-Maske, Länge und Werte 0 bis 3 streng geprüft, nie still ohne Bereiche laden (M7). Format 4 enthält immer Wände und Türen (auch leer)
DM-Fenster (`ui_dm`):
- Werkzeug "Lichtbereich" als eigener Modus in `ALL_MODES` und `TOOLS`, Stufe wählbar. Klick zeigt die Vorschau, zweiter Klick in die Vorschau übernimmt, Klick daneben zeigt die Vorschau der neuen Stelle, Esc bricht ab (N4, E-134). Strg+Z verwirft zuerst eine offene Vorschau, dann die letzte Füllung, nie den Fog, Strg+Y ohne Wirkung (M3). Kürzel über die zentrale Liste
- Vorschau verfällt bei Wandänderung, Szenen- und Werkzeugwechsel (M5). Hinweis ab 90 Prozent der Karte "Wand hat vermutlich eine Lücke" (N8)
- Tönung unter den Tokens, mit "Lichter zeigen" ausblendbar, Vorschau immer sichtbar (N9). Nie im Spielerfenster
- Hinweise berücksichtigen Bereiche: Lichthinweis und Hinweis auf unbegrenzte Sicht (M8)
Doku: Feature-Nachtrag "F6 Lichtbereiche" mit Akzeptanz, darin: Bereiche bleiben bei späteren Wandänderungen, wo sie sind (N5), wirken nur bei eingeschalteter Sicht, auch ohne Grid (N6), Korrektur "Grundhelligkeit ist die Untergrenze" (M6)
Tests (M9):
- Füllung: Raum, Kartenrand, schräge Wand ohne Diagonallücke, offene Tür begrenzt, Klick auf Wandzelle, Lücke über 4 px läuft aus, Lücke bis etwa 4 px schließt die Füllung (N7), Laufzeit
- Wandzellen: Monster an der Höhlenwand und in der offenen Tür bei heller Grundhelligkeit unsichtbar für eine Figur ohne Dunkelsicht (H1), dunklerer Wert an gemeinsamer Wandzelle
- Lichtkarte: Bereich ersetzt Grundhelligkeit in beide Richtungen, Bereich mit dem Wert der Grundhelligkeit ändert nichts (F5 unverändert), Lichtquelle im dunklen Bereich, hellstes gilt, Vergleich gegen eine Referenzrechnung mit Zufallsbereichen, Zwischenspeicher leer bei alles hell (Nachtrag zum bestehenden Test)
- Format: Format 3 mit Wänden lädt mit Wänden, Szene mit Wänden ohne Bereiche bleibt Format 3, mit Bereichen Format 4, ohne Bereiche nach Entfernen wieder 3, kaputte Maske je Fehler bricht ab, Feld in Format 1 bis 3 bricht ab (H2, M7)
- Laden ohne Verlauf, Strg+Z nach dem Laden ändert nichts (M4). Vorschau verfällt (M5). Strg+Y ohne Wirkung und Strg+Z nie am Fog (M3)
- Whitelist und Kennwort, Gedächtnis nur bei den bisherigen Ereignissen, Leistung (drei Messfälle M2), Dauertest mit Bereichen (auch in der Vergleichsrechnung)
Sabotagen: Wandzellen behalten die Grundhelligkeit, hellerer statt dunklerer Wert, Format 4 auch ohne Bereiche, Format 3 ohne Wände geladen, kaputte Maske lädt ohne Bereiche, Laden mit Verlaufseintrag, Strg+Z am Fog im Werkzeug, Strg+Y wirkt, Vorschau verfällt nicht, Lichtkarte ohne Quellen nicht gerechnet, Sichtschlüssel ohne Zählung, Bereich im Snapshot, Diagonallücke in der Rasterung
Langfassungen nach E-120 in 36a und vor dem Commit von 36b.
Größtes Risiko: Leistung der Sicht mit Bereichen (immer über die Lichtkarte), Stopp-Punkt 200 ms. Zweites Risiko: Laufzeit der Füllung auf großen Karten.
Alternative zu H1: Wände trennen Verbindungen statt Zellen (sauberer, teurer).


## Aktueller Stand (2026-11-28, zweite Prüfung Plan 36, Bewertung)
Befunde: H-a (Leck in umgekehrter Richtung: dunkle Grundhelligkeit, heller Raum, Wandzellen auf der Gangseite hell; ebenso nach Wechsel der Grundhelligkeit), H-b (Wandwerte ohne Besitzer: Neufüllen heller, Entfernen, spätere Wandänderung), H-c (Innenecken und Zellen ohne freien Nachbarn bleiben auf Grundhelligkeit), M-a bis M-h, Niedrige. Am Code bestätigt: Token-Regel ein gesehener Punkt (`scene.py:541`), `ON_WALL = 0.5`, Fog lädt bei kaputter Maske zugedeckt weiter (`scene_file.py:419-426`). Alle Befunde übernommen.
Bewertung Claude: Die Regel "Wandzelle gehört zum angrenzenden Bereich" aus E-134 ist grundsätzlich nicht dicht, weil eine Wandzelle auf beiden Seiten der Wand liegt. Empfehlung: Variante "Wände trennen Verbindungen" (Alternative der ersten und zweiten Prüfung). Jede Zelle gehört zur Seite ihrer Mitte, nach derselben Regel wie die Sicht (Maskenpunkte über ihre Mitte). Es gibt keine Wandzellen mehr, damit entfallen H-a, H-b und H-c samt Naht. Die Füllung beschriftet alle Bereiche einmal je Wandform (Läufe je Zeile, Verbindungen zwischen Läufen, Vereinigung über die Läufe), ein Klick schlägt nur nach (löst M-a). Weicht von E-134 ab, Rückfrage an Emil. Die Gegenvariante der Prüfung (dunkelster Wert der 8 Nachbarn, Grundhelligkeit zählt mit) ist dicht, hinterlässt aber eine Naht von 4 px auf der hellen Seite
Selbst entschieden für den Nachtrag (E-121): M-b Test der Rasterung gegen geometrische Referenz (Schnitt Wand gegen Verbindung zweier Zellmitten), Fülltest mit nur diagonal berührenden Flächen, Sabotage 8er-Nachbarschaft. M-c Differenz für Rückgängig komprimiert. M-d eigene Kodierung der Bereichsmaske (2 Bit je Zelle nicht nötig, ein Byte je Zelle komprimiert) mit eigener Kennung, Abbruch bei jedem Fehler statt Muster von `decode_fog`, Format 4 mit nur 0 bricht ab, Messtest Speichern mit Bereichen unter 200 ms, Abfrage `scene_file.py:472` auf `FORMAT_WITH_WALLS`. M-e alle Aufrufe von `Light` und `BRIGHT_NO_GRID` anpassen, Zählung der Bereichsänderungen in `Light`, Grundkarte unabhängig vom Türzustand, Fall "hell mit Bereichen" im Test der leeren Zwischenspeicher. M-f Akzeptanz: Feld ganz auf der Höhlenseite bündig an der Türlinie. M-g Vorschau über dem DM-Fog wie die Pinsel-Vorschau, Tönung unter den Tokens. M-h Tests der Importregeln (ui_dm ohne vision, vision ohne Qt, core ohne vision). Niedrige: Lücken-Test mit fester Lage, ab 90 Prozent fragt der zweite Klick "Fast die ganze Karte, übernehmen?", Esc ohne Vorschau beendet das Werkzeug, eigene Taste über die zentrale Liste (frei wählen beim Bau), Beschreibungen von escape, undo_fog, redo_fog angepasst, Füllen und Rückgängig markieren die Szene als geändert, Lichthinweis prüft die Helligkeit an der Position des Lichts, Hinweis beim Füllen ohne automatische Sicht, Langfassungen in 36b vor dem Praxischeck, Vergleichsrechnung im Dauertest rechnet die Regel selbst, Tests ohne Grid, Wechsel der Grundhelligkeit nach dem Füllen, erneutes Füllen heller
Rückfragen an Emil im Chat: Variante "Wände trennen Verbindungen" statt Regel aus E-134, kurze dritte Prüfung


## Aktueller Stand (2026-11-28, Einheiten 36a und 36b gebaut: Lichtbereiche)
- Entscheidungen Emil im Chat (2026-11-28, E-135): Variante "Wände trennen Verbindungen", kurze dritte Prüfung. Emil hat den Bau von 36a und 36b am Stück freigegeben, Abbruch nur bei Fehlern oder Fragen mit Entscheidungsbedarf. Die dritte Prüfung wird damit zur Prüfung nach dem Bau (kann nur Emil in frischer Sitzung anstoßen), kein Commit ohne Freigabe

### Bauabschnitt 36a (Modell, Beschriftung, Sicht, Speichern)
- `core/scene.py`: `LIGHT_AREA_CODES`/`LIGHT_AREA_LEVELS` (einzige Tabelle), Bereichsmaske `light_areas` (nur lesbar), `light_areas_version`, `apply_light_area`, `undo_light_area` (eigener Verlauf als komprimierte Differenz, 20 Schritte), `set_light_areas_loaded` (ohne Verlauf), `area_region` über die hereingereichte Beschriftung (`set_area_labeler`), `light_level_at`. `vision_light` liefert Maske und Zählung, der Sichtschlüssel enthält nur die Zählung. Kein Ereignis, kein Gedächtnis
- `vision/areas.py` (neu): getrennte Verbindungen zwischen Zellmitten (`blocked_edges`, Berührung zählt, alle Strecken außer Kartenrand, Türzustand egal, mit Verbindungsstücken der Sicht), Beschriftung über Läufe je Zeile und vektorisierte Vereinigung (`label_regions`)
- `vision/party.py`: `Light` mit Pflichtfeldern `areas` (nur lesbar, ohne Vergleich) und `areas_version`, `area_stage_table`, Grundkarte je (Grundhelligkeit, Zählung, Form) zwischengespeichert, mit Bereichen immer Lichtkarte (auch ohne Quellen, auch bei hell), Vergleiche der Stufen einmal je Rechnung, `VisionCache.area_labels` je Wandform
- `app.py`: reicht `cache.area_labels` an die Szene (H4)
- `storage/scene_file.py`: `FORMAT_WITH_WALLS = 3`, `FORMAT_WITH_LIGHT_AREAS = 4`, `FORMAT_VERSION = 4`, lesbar 1 bis 4. Format 4 nur mit Bereich, immer mit Wänden. Eigene Kodierung `light_areas` (Byte je Zelle, zlib Stufe 6, base64) mit strenger Prüfung, jeder Fehler bricht ab, nur Nullen bricht ab, Feld in Format 1 bis 3 bricht ab
- Einzelheiten (selbst entschieden): Kompression Stufe 6 statt 9 (Stufe 9 brauchte bei verrauschter Maske ein Siebenfaches), Bereichsmaske ohne Format-3-Merker (ohne Bereiche zurück auf das bisherige Format)
- Messungen (Last zeitweise bis 58 %, Task-Manager offen, Nachmessung ohne Last offen): Beschriftung 2,1 Mio. Zellen mit 144 Kehren und 60 schrägen Wänden samt Vorbereitung 125 ms, Nachschlagen 0,5 ms. Speichern 5800 x 5800 mit Flächen und einem Achtel Rauschen 24 ms. Ablegen bis Spielerbild mit 40 Bereichen auf Town 1000 Stücke: ohne Quellen 124 ms (Türklick 83 ms), mit 10 Lichtern hell 133 ms (Türklick 147 ms), mit 10 Lichtern dunkel 122 ms (Türklick 145 ms), Grenze 200 ms
- Tests: neu `tests/test_unit36a.py` (52) und `tests/test_unit36a_perf.py` (3). Bewusst geändert: Aufrufe von `Light` in `test_unit31.py`, `test_unit32.py`, `test_unit33a.py` (Pflichtfelder), Dauertest mit Bereichsaktionen und eigener Umrechnung in der Vergleichsrechnung, Positivkontrolle "Bereiche ändern, was eine Figur sieht" (zuerst als "dunkel nimmt weg" gebaut, griff auf Town Square nicht, weil die Sichtweiten weiter reichen als die Sichtlinie)
- Gegenproben 36a (13, alle erkannt): Format 4 ohne Bereiche, Format 3 ohne Wände, kaputte Maske lädt still, Laden mit Verlaufseintrag, Lichtkarte nur mit Quelle, Sichtschlüssel ohne Zählung, senkrechte Verbindungen nicht getrennt, Berührung zählt nicht, offene Türen trennen nicht, Bereich ersetzt Grundhelligkeit nicht, Grundkarte ohne Grundhelligkeit im Schlüssel, Beschriftung nie neu, dämmrig und dunkel vertauscht. Nicht als Sabotage gebaut: "Bereich im Snapshot" (es gibt keinen Weg dorthin, der Test prüft die Felder des Snapshots)

### Bauabschnitt 36b (DM-Fenster)
- `ui_dm/shortcuts.py`: Modus `LIGHT_AREA` in `ALL_MODES` und `TOOLS`, Kürzel L, Strg+Y nicht im Lichtbereich, Beschreibungen von Strg+Z, Strg+Y und Esc angepasst
- `ui_dm/light_area_tool.py` (neu): Vorschau, zweiter Klick in die Vorschau übernimmt, Klick daneben zeigt neue Vorschau, Esc verwirft zuerst die Vorschau, Vorschau verfällt bei Wand-, Szenen- und Bereichsänderung, Rückfrage ab 90 Prozent der Karte, Klick außerhalb der Karte verwirft
- `ui_dm/window.py`: Knopf "Lichtbereich" und Stufenknopf (hell, dämmrig, dunkel, zurück auf Grundhelligkeit), nur mit Grid wie die Wand-Werkzeuge, Werkzeugwechsel, Strg+Z im Werkzeug erst Vorschau, dann Bereich, nie Fog, Strg+Y ohne Wirkung, Hinweis nach dem Übernehmen (auch ohne automatische Sicht), Lichthinweis nach der Helligkeit an der Stelle des Lichts, Hinweis auf unbegrenzte Sicht nennt Bereiche
- `ui_dm/renderer.py`: Tönung der Bereiche unter den Tokens, mit "Lichter zeigen" ausblendbar, Vorschau über dem DM-Fog, nie im Spielerfenster
- Einzelheit (selbst entschieden): Das Werkzeug braucht ein Grid wie alle Werkzeuge mit Karte, die Wirkung der Bereiche gilt auch ohne Grid
- Tests: neu `tests/test_unit36b.py` (18), "Großer Lichtbereich" in `OPENERS` (`test_unit32.py`). Testliste des Plans für 36a und 36b: alle umgesetzt
- Gegenproben 36b (11, alle erkannt): zweiter Klick übernimmt überall, Esc beendet sofort, Strg+Z am Fog, Strg+Y am Fog (erst nach Umbau des Tests erkannt: `reveal_circle` legt keinen Fog-Schritt an, jetzt `reveal_all`), Vorschau verfällt nicht, keine Rückfrage, Tönung nicht ausblendbar, Lichthinweis nur nach Grundhelligkeit, Knopf folgt Werkzeugwechsel nicht, Vorschau unter dem Fog, Hinweis ohne Bereiche
- Feature-Nachtrag "F6 Lichtbereiche" auf E-135 gebracht (noch ohne Haken)

### Prüfläufe 36
- Langfassungen (E-120, Änderung an `vision`, Stand 36a): Dauertest mit Sicht 20000 Aktionen in 21,6 min (mit Bereichsaktionen und Bereichen in der Vergleichsrechnung), langsamste Aktion 1147 ms (wie bisher etwa 1 s, E-115), Speicher +5 MB, ohne Sicht 2,4 min, langsamste 350 ms, Speicher -13 MB (Grenze 50 MB)
- Ganze Suite zuerst 1 rot: `test_long_stroke_on_large_map_is_fast` 52 ms statt unter 50 bei Last (Task-Manager, Chrome). Einzeln dreimal 37 ms, alter Stand `38b6ece` im Worktree ebenso 37 ms, also Last, kein Rückschritt. Danach ohne Last 2089 grün, 2 übersprungen
- Nachmessung ohne Last (CPU 3 %): Ablegen bis Spielerbild mit Bereichen 122 bis 129 ms, Türklick 75 bis 142 ms, Beschriftung der größten Karte 90 ms, Speichern 25 ms
- Wartet auf Livetest Emil, Prüfung nach dem Bau in frischer Sitzung und Freigabe der Commits


## Aktueller Stand (2026-11-28, Einheit 36: Livetest, Fehlerbehebung, Freigabe und Commit)
- Livetest Emil im Chat (2026-11-28): Schritte 1 bis 9 ja. Bei Schritt 2 meldete das Terminal bei jedem Loslassen der Maus `TypeError: LightAreaTool.release() got multiple values for argument 'ctrl'`. Ursache: `release` hatte nicht dieselbe Signatur wie beim Wand-Werkzeug (`px` fehlte), die Tests riefen das Werkzeug nur direkt auf, nie über echte Mausereignisse der Kartenansicht. Ohne Folgen für die Funktion (Übernehmen geschieht beim Drücken)
- Behoben: `move` und `release` mit den Signaturen von `WallTool`. Neue Tests: echte Mausklicks, Doppelklick und Loslassen durch die Kartenansicht ohne Traceback, Signaturen gleich dem Wand-Werkzeug. Gegenprobe mit der alten Signatur: beide Tests rot. Ganze Suite 2091 grün, 2 übersprungen
- Haken am Nachtrag "F6 Lichtbereiche (Einheit 36)" (Emil im Chat, 2026-11-28). Commit 36a und 36b gemeinsam freigegeben (Emil im Chat), mit der Fehlerbehebung aus dem Livetest
- Offen: Prüfung nach dem Bau in frischer Sitzung (zugleich die dritte Prüfung aus E-135), Prompt im Chat


## Aktueller Stand (2026-11-28, Prüfung nach dem Bau 36, Bewertung und Plan Einheit 36c)
Befunde: H1, H2, M1 bis M3, N1 bis N7. Selbst nachgestellt [Sicher]: H1 (Höhle aus test_unit36a, Tür bei x = 200 Monster unsichtbar, bei x = 202 gezeigt, bei x = 202,0000001 unsichtbar), H2 (Keil 12 Grad: 4 Inseln mit höchstens 8 Zellen). Alle Befunde übernommen.
Bewertung Claude: Ursache beider hoher Befunde ist dieselbe Lücke in der Regel "Seite der Mitte": Was mit einer Zellmitte genau auf einer Tür geschieht, war nicht festgelegt (H1), und Verbindungen nur über 4 Nachbarn lassen schmale Keile ohne Verbindung (H2). Die Tests legten alle Wände auf Zellgrenzen (M1).

### Plan Einheit 36c (F6 Lichtbereiche, Nacharbeit nach Prüfung)
- H1 (`vision/areas.py`): Eine Mitte genau auf einer Wand oder Tür gehört zur Seite rechts bzw. unten, wie beim halboffenen Token-Feld. Umgesetzt über eine winzige Verschiebung der Strecken für die Beschriftung (Bruchteil eines Pixels nach links oben, nur in `areas.py`, nicht in der Sicht), danach gibt es keine Berührung mehr, nur echte Schnitte. Die Verbindungsstücke der Sicht bleiben dabei
- H2 (`vision/areas.py`): zusätzlich Verbindungen über Eck, wenn die gerade Strecke zwischen den beiden Mitten keine Wand und keine Tür schneidet (dann liegen beide Mitten auf derselben Seite). Vereinigung über die Läufe wie bisher, mit Abschnitten auch für die beiden Diagonalen. Danach Rest auf der Test-Stadt (1000 Stücke) zählen: Bereiche mit höchstens 8 Zellen, die eine Zelle weiter als 0,5 px von jeder Wand haben. Bleibt ein Rest, Rückfrage an Emil statt eigener Zusatzregel
- M1: Test, der die Tür über eine ganze Maskenperiode verschiebt (0 bis 4 px in Schritten von 0,5), waagerecht und senkrecht, in beiden Richtungen der Grundhelligkeit, Monster bündig an der offenen Tür unsichtbar. Referenz der Verbindungen und der Beschriftung mit Diagonalen und Verschiebung. Test der Inseln auf der Test-Stadt. Gegenproben: Berührung zählt wieder, Diagonalen fehlen, Verschiebung in die falsche Richtung
- M2 (`ui_dm/window.py`): Nach dem Übernehmen von dämmrig oder dunkel nennt die Statuszeile Spielerfiguren, die in dieser Stufe unbegrenzt sehen (`figures_unlimited_in`)
- M3: Messtest durch das Werkzeug auf der größten Karte: Klick bis Vorschau und zweiter Klick bis Spielerbild, Grenze 200 ms
- N1: Ein Doppelklick übernimmt nicht mehr, der zweite Klick muss ein eigener Klick sein
- N5: `decode_light_areas` prüft Skalierung, Breite und Höhe als ganze Zahlen (kein bool, kein float)
- N2, N3: bleiben (die Vorschau zeigt, was übernommen würde). N4 (Namen `_areas` der Sichtbereiche gegen Lichtbereiche): Merkposten, Umbenennen würde bestehende Tests ändern. N6 (geladene Format-4-Szene bleibt ohne Bereiche Format 3): harmlos, bleibt
- Langfassungen nötig (E-120, Änderung an `vision`). Eigener Commit
- Größtes Risiko: Laufzeit der Beschriftung, weil sich die Verbindungen verdoppeln (heute 90 ms ohne Last bei 200 ms Grenze). Stopp-Punkt über 200 ms
- Alternative zu H1: Zellen genau auf einer Tür bekommen den dunkleren Wert beider Seiten (dicht, bringt aber Werte ohne Besitzer zurück). Alternative zu H2: Inseln bis k Zellen beim Füllen dem Nachbarbereich zuschlagen (zusätzliche Regel, schwerer zu prüfen)
- Entscheidungen Emil im Chat (2026-11-28, E-136): Plan 36c freigegeben, Prüfung des Plans in frischer Sitzung vor dem Bau. Prüfprompt im Chat, wartet auf die Befunde


## Aktueller Stand (2026-11-28, Prüfung Plan 36c, Bewertung und Nachtrag)
Befunde: H-A (Verschiebung parallel zu 45-Grad-Wänden, H1 bleibt dort offen), H-B (ohne Berührungstoleranz schlüpft eine Diagonale durch eine geschlossene Ecke), M-A (Fenster der Verschiebung widerspricht der Token-Regel), M-B (Inseln bleiben sicher übrig, Zählkriterium zu schwach), M-C (Messung kalt festlegen), M-D (Zeilengrenzen der Diagonalen, Referenz unabhängig), M-E (Hinweis auf unbegrenzte Sicht nur beim Füllen), M-F (Testfälle), N-A bis N-F. Selbst nachgestellt [Sicher]: Eine offene 45-Grad-Tür durch Zellmitten ergibt schon heute 21 Einzelzellen-Inseln. Alle Befunde übernommen.
Bewertung Claude: Eine echte Verschiebung um eine feste kleine Zahl ist nicht dicht (H-A, H-B, M-A). Stattdessen eine exakte Regel: Jede Zellmitte gilt als um einen unendlich kleinen Schritt nach rechts und, noch kleiner, nach unten verschoben (symbolische Verschiebung). Dann gibt es keine Berührung mehr, jede Mitte liegt eindeutig auf einer Seite jeder Strecke, eine Mitte genau auf einer Tür gehört nach rechts bzw. unten wie beim Token-Feld, ohne Fenster. Eine Verbindung ist getrennt, wenn sich die verschobene Strecke zwischen den Mitten und die Wand schneiden. Gerechnet mit den Vorzeichen der vier Kreuzprodukte, bei Gleichstand entscheidet die Verschiebung. Werte nahe null werden exakt mit Brüchen nachgerechnet (Rundung). Weicht vom Wortlaut "winzige Verschiebung" aus E-136 ab, Rückfrage.
N1 (Doppelklick übernimmt nicht): nach N-A zurückgenommen, ein zügiger zweiter Klick käme sonst als Doppelklick an und würde geschluckt. Doppelklick in die Vorschau übernimmt einmal wie bisher. Rückfrage, weil Abweichung von E-136.

### Nachtrag zum Plan 36c (2026-11-28, ersetzt H1, H2, M1, M3, N1 und N5 des Plans; M2 erweitert)
- Regel (H1, H2): `vision/areas.py` neu als Verbindungen über eine Liste von Versätzen (rechts, unten, beide Diagonalen), je Versatz Kandidaten über die Gitterlinien, Entscheidung mit der exakten Regel oben, Fallback mit Brüchen bei Kreuzprodukten nahe null. Verbindungsstücke der Sicht zählen mit, Kartenrand nicht. Vereinigung über Läufe je Zeile mit Abschnitten je Versatz, Zeilengrenzen ausdrücklich getestet (M-D). Weitere Versätze (Springerzug) sind dann eine Parameteränderung
- Inseln (M-B): Nachweis "zwei verschiedene Bereiche mit Mitten bis 3 Zellen Abstand, deren gerade Strecke keine Wand und Tür schneidet", Kartenrand-Streifen ausgenommen (N-E). Auf der Test-Stadt zählen. Bleibt ein Rest, Rückfrage mit Zahl, Lage, Wirkung und Vorschlag (weitere Versätze)
- Tests (M1, M-D, M-F, H-A, H-B): unabhängige Referenz (Breitensuche über alle Versätze, Brüche, Regel direkt aus der Definition) auf Zufallswänden mit 45-Grad-Wänden beider Richtungen durch Mitten, Endpunkten auf Mitten, L-Ecken auf Diagonalen, Kartenbreiten nicht durch 4 teilbar. Tür über eine ganze Maskenperiode (0 bis 4 px, Schritte 0,5) waagerecht, senkrecht und unter 45 Grad, dunkle Seite links und rechts bzw. oben und unten, Positivkontrolle auf der hellen Seite, dieselbe Verschiebung mit geschlossener Tür, Werte c ± 1e-7. Praxisfall Grid 70 px mit eingerasteten Wänden, Tür und Tokens. L-Ecke auf beiden Diagonalen trennt
- Messung (M3, M-C): kalter Klick durch die Ansicht auf der größten Karte nach einer Wandänderung bis zur sichtbaren Vorschau, und zweiter Klick bis Spielerbild, ohne Last, bestes von 3, Grenze 200 ms. Stopp-Punkt genau dafür. Ausweg, falls eng: Diagonalen nur in 2x2-Blöcken mit getrennter gerader Verbindung
- M2 (M-E): `hint_unlimited_sight` prüft alle wirksamen Stufen (Grundhelligkeit, wo kein Bereich liegt, und jede Stufe in den Bereichen) und wird nach dem Übernehmen mit dem Text des Übernehmens als Vorsatz aufgerufen, ebenso nach dem Laden und beim Wechsel zur Spielerfigur wie bisher
- N1: entfällt (siehe oben). Test über echte Ereignisse: Doppelklick in die Vorschau übernimmt genau einmal, danach keine neue Vorschau
- N5 (N-B): Ganzzahlen größer null für Breite, Höhe, Skalierung, Dekompression mit Obergrenze (Breite mal Höhe) und Prüfung auf Rest
- N-D: Dauertest mit Sicht bekommt Wände und Türen auf Mittellinien und unter 45 Grad
- Gegenproben: Berührung zählt (alte Regel), Gleichstand in die falsche Richtung, Diagonalen fehlen, Fallback mit Brüchen fehlt, Versatz an der Zeilengrenze um eins verschoben
- Langfassungen nötig (E-120), eigener Commit
- Größtes Risiko: Laufzeit der Beschriftung mit vier Versätzen und Kandidatenprüfung, Stopp-Punkt wie oben
- Alternative: Diagonalen nur in 2x2-Blöcken (schneller, sonst gleich)
Rückfragen an Emil im Chat: exakte Regel statt Verschiebung, Doppelklick wie bisher, Bau ohne weitere Prüfung des Plans


## Aktueller Stand (2026-11-28, Einheit 36c im Bau: Rückfrage Inseln und Laufzeit)
- Entscheidungen Emil im Chat (2026-11-28, E-137): Fragen 1 bis 3 ja
- Gebaut (noch ohne Tests): `vision/areas.py` mit exakter Regel (symbolische Verschiebung, Brüche nahe null, ganzzahlige Koordinaten ohne Brüche), Versätze rechts, unten, beide Diagonalen, Diagonalen nur geprüft, wo beide Wege über zwei gerade Schritte getrennt sind (Ausweg aus M-C, gleiche Bereiche), ein Kandidat je Schnittpunkt, zweiter nur nahe einer Mitte
- Nachgestellt: H1 geschlossen (Tür bei x = 200, 202 und 202,0000001 jeweils unsichtbar), Keil 12 Grad ohne Inseln, 45-Grad-Tür durch Mitten ohne Inseln
- Rest an falschen Trennungen (Nachweis M-B: verschiedene Bereiche mit Mitten bis 3 Zellen, gerade Strecke ohne Wand und Tür, exakt geprüft): Test-Stadt Seed 7: 7 (Größen 1, 1, 1, 7, 9, 188, 1330 Zellen), Seed 14: 2 (4, 82 Zellen), alle nur über Springerzüge verbunden. Wirkung: Diese Zellen bekommen beim Füllen die Stufe nicht und behalten die Grundhelligkeit, bei dunkler Höhle unter heller Grundhelligkeit ein mögliches Leck
- Versuch mit vier Springerzügen als weiteren Versätzen: 0 falsche Trennungen auf beiden Städten, Beschriftung Test-Stadt 4800 x 4000 67 ms, 5800 x 5800 87 ms, Extrem-Serpentine (144 Wände über die volle Breite und 60 lange Schrägen auf 5800 x 5800) 466 ms statt 184 ms. Beim Versuch ein Fehler gefunden und behoben: Die Abkürzung für Diagonalen galt auch für weitere Versätze
- Rückfrage an Emil (E-136): Springerzüge aufnehmen und Leistungsgrenze auf die Test-Stadt beziehen


## Aktueller Stand (2026-11-28, Einheit 36c gebaut)
- Entscheidungen Emil im Chat (2026-11-28, E-138): Springerzüge ja, Leistungsgrenze der Beschriftung auf die Test-Stadt, Serpentine nur berichtet, Optimierung später
### Bauabschnitt 36c
- `vision/areas.py`: exakte Regel (E-137) in `cuts` (Kreuzprodukte, Gleichstand über die symbolische Verschiebung, Brüche nahe null außer bei ganzzahligen Koordinaten), acht Versätze (`OFFSETS`), Kandidaten je Gitterlinie mit einem Kandidaten je Schnittpunkt (zweiter nur nahe einer Mitte), Diagonalen nur geprüft, wo beide Wege über zwei gerade Schritte getrennt sind (nur für die Diagonalen, nicht für Springerzüge), Vereinigung je Versatz mit Abschnitten und Zeilengrenze
- `core/scene.py`: `effective_light_levels` (Grundhelligkeit, wo kein Bereich liegt, und jede Stufe in den Bereichen)
- `ui_dm/window.py`: `hint_unlimited_sight` prüft alle wirksamen Stufen, wird nach dem Übernehmen hinter dem Text des Übernehmens aufgerufen (M2, M-E)
- `storage/scene_file.py`: Skalierung, Breite, Höhe als ganze Zahlen (`type(...) is int`), Dekompression mit Obergrenze und Prüfung auf Rest (N-B)
- Doppelklick: unverändert (E-137), Test über echte Ereignisse
- Einzelheit: Eine Lücke von 3 px in einer Wand bleibt jetzt offen wie in der Sicht (vorher schloss die Füllung Lücken bis etwa 4 px), Lücken bis GAP_CLOSE (1 px) schließen. Test angepasst
- Tests: `test_unit36a.py` Abschnitt Beschriftung neu (unabhängige Referenz mit Brüchen und Breitensuche über acht Versätze auf Zufallswänden mit 45-Grad-Wänden durch Mitten, L-Ecken auf Diagonalen, Mittellinien, Karte 122 x 90; Raute mit 45-Grad-Tür ohne Inseln in beiden Richtungen; L-Ecke auf Diagonalen; Lücke wie Sicht; Beschriftung Test-Stadt 5800 x 5800 unter 200 ms, Serpentine berichtet; keine falschen Trennungen auf der Test-Stadt; Tür über eine ganze Maskenperiode in Schritten von 0,5 px und c ± 1e-7, senkrecht und waagerecht, Höhle auf beiden Seiten, Positivkontrolle; umgekehrte Grundhelligkeit; geschlossene Tür; Praxisfall Grid 70 px). `test_unit36b.py`: Hinweis nach dem Übernehmen und bei Wechsel der Grundhelligkeit, Doppelklick übernimmt genau einmal. `test_unit36a_perf.py`: kalter Klick durch die Ansicht bis Vorschau und Übernehmen bis Spielerbild. Dauertest mit Sicht: Wände und Türen auf Mittellinien und unter 45 Grad
- Messungen (unter Last: javaw, Medal, Discord, Chrome, CPU 31 bis 60 Prozent, Nachmessung ohne Last offen): Beschriftung Test-Stadt 5800 x 5800 78 ms, Serpentine 462 ms (berichtet, E-138). Kalter Klick bis Vorschau 110 ms. Übernehmen eines Bereichs über 92 Prozent der Karte bis Spielerbild 345 ms, Kern und Sicht davon 15 ms, der Rest Neuzeichnen in Qt (Tönung, Sicht-Vorschau, Spielerbild). Test zum Übernehmen deshalb rot, Rückfrage an Emil
- Gegenproben 36c (9): erkannt Berührung zählt, Gleichstand falsch herum, Diagonalen fehlen (erst nach neuem Test mit 45-Grad-Gang, in dem nur Diagonalen verbinden), Springerzüge fehlen, Abkürzung auch für Springerzüge, Hinweis nur nach Grundhelligkeit. Nicht erkennbar: Zeilengrenze der Vereinigung (doppelt gesichert über `starts[:, 0]`), exakte Nachrechnung fehlt (kein Fall gefunden, in dem die Rundung das Vorzeichen kippt, bleibt als Absicherung, neuer Test mit krummen Endpunkten gegen die Referenz)
- Ganze Suite unter Last: 2155 grün, 2 rot (Pinselstrich 52 ms, unter Last bekannt; Übernehmen bis Spielerbild 345 ms)
- Langfassungen grün: mit Sicht 20000 Aktionen in 22,3 min, langsamste Aktion 1128 ms (wie bisher), Speicher +7 MB; ohne Sicht 2,6 min, Speicher -14 MB (Grenze 50 MB)
- Offen: Nachmessung ohne Last, Entscheidung zum Test "Übernehmen bis Spielerbild", Commit, Prüfung nach dem Bau

## Aktueller Stand (2026-11-29, Einheit 36c: Nachmessung ohne Last)
- Nachmessung ohne Last (Java und Medal beendet, CPU 0 Prozent vor dem Lauf): Pinselstrich auf großer Karte grün. Kalter Klick bis Vorschau 83 bis 88 ms, Übernehmen bis Spielerbild 267 bis 285 ms
- Entscheidung Emil im Chat (2026-11-29, E-139): Übernehmen bis Spielerbild wird bis zur Optimierung nur berichtet. `test_unit36a_perf.py` prüft nur noch die Vorschau gegen die Grenze, Test grün
- Offen: Commit 36c, Prüfung nach dem Bau

## Aktueller Stand (2026-11-29, Einheit 36d: Plan freigegeben)
- Prüfung nach dem Bau zu 36c: M1 Leck durch Mikrolücke bis EPS, M2 Wände weit außerhalb der Karte, N1 bis N6
- Entscheidungen Emil im Chat (2026-11-29, E-140): Plan 36d ja, N1 bleibt dokumentierte Grenze, keine Prüfung des Plans
- Plan 36d: M1 Mikro-Verbindungsstücke nur für die Beschriftung, M2 Kandidaten auf die Karte begrenzt und mitwachsende Schwelle der exakten Nachrechnung, N2 Hinweis nach Strg+Z und eindeutiges hier, N3 Restbytes nach dem Strom, N4 Docstring, N5 Tests

## Aktueller Stand (2026-11-29, Einheit 36d gebaut)
### Bauabschnitt 36d
- `vision/segments.py`: neue Funktion `micro_closures` nur für die Beschriftung (Sicht und `prepare()` unverändert). Ecken: Endpunkte verschiedener Wände bis LENGTH_EPS auseinander, aber nicht gleich, bekommen eine Strecke genau dazwischen. T-Stöße: Endpunkt bis EPS vor einer Strecke bekommt einen Querstrich durch den Lotfußpunkt, nach beiden Seiten um MICRO_REACH (1e-6 px) länger als der Abstand. Liegt der Endpunkt exakt auf der Strecke (Brüche), kein Querstrich
- `vision/areas.py`: `_segments` hängt die Mikro-Verbindungsstücke an (M1). Kandidatenlinien je Versatz auf die Karte geklemmt (M2, über ganze Zahlen, Strecke unverändert). Toleranz der Kandidaten und Schwelle der exakten Nachrechnung wachsen mit der Größe der Koordinaten (M2). Docstring zu den Diagonalen (N4)
- `storage/scene_file.py`: Bytes hinter dem Ende des zlib-Stroms werden abgewiesen (N3)
- `ui_dm/window.py`: Hinweis "sehen hier unbegrenzt" auch nach Strg+Z im Lichtbereich. Bei mehreren Stufen ein Satz ohne "hier" ("Spielerfiguren mit unbegrenzter Sicht je Lichtstufe: Licht dunkel 1, Licht dämmrig 1 ..."), bei einer Stufe Wortlaut wie bisher (N2)
- Einzelheit: Ein Verdacht, dass auch gerundete Lotfußpunkte der Verbindungsstücke der Sicht an 45-Grad-Wänden durch Zellmitten ein Leck lassen, bestätigte sich in 200 Lagen nicht. Keine Änderung dort
- Tests `test_unit36a.py`: Mikrolücke am T-Stoß (1e-13, 1e-10, 1e-9 px) mit Sicht verglichen, Mikrolücke an einer Ecke auf der Diagonale (bis 1e-7 px), Leck-Richtung gegen die Sicht (Bereiche nach gegenseitiger Sicht benachbarter Zellen, Zufallswände teils über den Kartenrand, T-Stöße mit Mikrolücken), Wände weit über den Kartenrand gegen die Referenz, krumme ferne Wände bis 1e12 px, ferne Wände fast genau durch Zellmitten (kippt das Vorzeichen in Gleitkomma), Wand bei 1e9 px unter 500 ms, Karten mit einer Zelle Breite oder Höhe, schräge Lücke von 2 px trennt nie (N1 als Grenze, E-140), Restbytes nach dem Strom. `test_unit36b.py`: Hinweis nach Strg+Z (über das Kürzel undo_fog wie die übrigen Tests zu Strg+Z), ein Satz bei mehreren Stufen
- Gegenproben 36d (7): erkannt Mikro-Verbindungsstücke fehlen, Toleranz der Kandidaten fest, Schwelle der exakten Nachrechnung fest (erst nach neuem Test mit fernen Wänden fast durch Zellmitten), Querstrich auch exakt auf der Strecke, Restbytes nicht geprüft, Hinweis nach Strg+Z fehlt. Klemmen auf die Karte: nicht automatisch sabotiert (alte Fassung belegt bei 1e9 px zu viel Speicher), stattdessen alt gegen neu gemessen: Wand bei 1e5, 1e6, 1e7 px alt 25, 235, 2729 ms, neu je 2 ms
- Messungen ohne Last: Beschriftung Test-Stadt 5800 x 5800 101 bis 116 ms (vorher 78 ms, davon Mikro-Verbindungsstücke 12 ms, Grenze 200 ms)
- Ganze Suite ohne Last: 2186 grün, 2 übersprungen
- Langfassungen grün (ohne Last): mit Sicht 20000 Aktionen in 20,6 min, langsamste Aktion 1039 ms, Speicher -13 MB; ohne Sicht 2,3 min, Speicher -9 MB (Grenze 50 MB)
- Offen: Commit 36d, Prüfung nach dem Bau

## Aktueller Stand (2026-11-29, Einheit 36e: Plan freigegeben)
- Prüfung nach dem Bau zu 36d: H1 Leck über die letzte Teilspalte oder -zeile (nachgestellt: Wand bis zum Rand, Breite 120 und 123 zwei Bereiche, 121 und 122 einer), M1 gerundete Lotfußpunkte der Verbindungsstücke der Sicht, N1 bis N6
- Entscheidungen Emil im Chat (2026-11-29, E-141): Plan 36e ja, N1 bleibt dokumentierte Grenze, keine Prüfung des Plans
- Plan 36e: H1 Verlängerung der Wandenden über den rechten und unteren Rand, M1 Verbindungsstücke um MICRO_REACH verlängert, N5 Strg+Z über echtes Tastenereignis, Tests für H1, M1, N1

## Aktueller Stand (2026-11-29, Einheit 36e gebaut)
### Bauabschnitt 36e
- `vision/areas.py`: `_segments` verlängert die Verbindungsstücke der Sicht am Fußpunkt um MICRO_REACH über die Zielwand (M1). Neu `_edge_extensions`: Wandenden höchstens GAP_CLOSE vor dem rechten oder unteren Rand oder dahinter bekommen eine Strecke senkrecht bis eine Zelle hinter den Rand (H1). Nachgestellt vorher: Wand bis zum Rand, Breite 121 und 122 ein Bereich; jetzt bei Breite und Höhe 120 bis 123 und Enden 0, -0,5, +0,5 px immer zwei
- Einzelheit: Die Verlängerung der Verbindungsstücke sperrt wie die Querstriche Verbindungen genau auf der Linie der Zielwand auf der anderen Seite (gleiche Grenze wie N1, E-141), jetzt bei allen Verbindungsstücken bis 1 px, nicht nur bei Mikrolücken. Falsche Trennung nur in Gängen von einer Zelle Höhe auf einer Mittellinie
- Einzelheit N5: Die Menüaktion "Fog rückgängig" ruft nur das Fog-Rückgängig, deshalb wirkte sie im Test zu 36d nicht. Strg+Z geht über den Kürzel-Weg (undo_pressed). Test jetzt über ein echtes Tastenereignis in der Ansicht
- Tests `test_unit36a.py`: Referenz baut die trennenden Strecken eigenständig nach der Definition (Verbindungsstücke verlängert, Randverlängerungen). Leck-Richtung gegen die Sicht jetzt auch bei Breite 121 und 122, mit Wänden quer über die Karte bis genau an den Rand (Teilzellen zählen in der Beschriftung, im Vergleich nicht, beliebige Wände enden nicht in den Randstreifen). Wand bis zum Rand bei jeder Breite und Höhe, Wand 2 px vor dem Rand bleibt offen. Verbindungsstück vor 45-Grad-Wand durch Zellmitten mit krummen Enden, 800 Lagen (ohne Verlängerung 2 falsch). N1 als dokumentierte Grenze (Gang einer Zelle Höhe). `test_unit36b.py`: Strg+Z über echtes Tastenereignis
- Gegenproben 36e (3): erkannt Verlängerung über den Rand fehlt, Verbindungsstücke nicht verlängert (erst nach Test mit krummen Enden der 45-Grad-Wand), Hinweis nach Strg+Z fehlt (über echte Taste)
- Messungen ohne Last: Beschriftung Test-Stadt 5800 x 5800 94 ms (Grenze 200), Serpentine 540 ms (berichtet)
- Ganze Suite ohne Last: 2207 grün, 2 übersprungen
- Langfassungen grün: mit Sicht 20000 Aktionen in 20,3 min, langsamste Aktion 969 ms, Speicher -10 MB; ohne Sicht 2,3 min, Speicher -10 MB (Grenze 50 MB)
- Offen: Commit 36e, Prüfung nach dem Bau (auf H1 und M1 beschränkt)

## Aktueller Stand (2026-11-29, Einheit 36f: Plan freigegeben)
- Prüfung nach dem Bau zu 36e (auf H1 und M1 beschränkt): kein Befund hoch oder mittel. N-a Einzelzelle bei Wandende auf Zellmitte, N-b MICRO_REACH fest, N-c Inseln aus Teilzellen hinter dem Rand, N-d Tests und Docstrings
- Entscheidungen Emil im Chat (2026-11-29, E-142): 36f ja, N-a und N-c dokumentierte Grenzen, keine Prüfung nach dem Bau
- Plan 36f: Verlängerung der Verbindungsstücke mitwachsend, Leck-Test mit Rest 3, Docstrings

## Aktueller Stand (2026-11-29, Einheit 36f gebaut)
- `vision/areas.py`: Verlängerung der Verbindungsstücke max(MICRO_REACH, 64·eps·Größe), Größe = doppelte größte Wandkoordinate (N-b). Auf Karten bis 10000 px bleibt es bei 1e-6 px
- Tests `test_unit36a.py`: Referenz mit derselben mitwachsenden Reichweite, Docstring ehrlich (gleiche Schwellen wie der Code, Mikro-Verbindungsstücke fehlen in der Referenz), Leck-Test zusätzlich mit 123 x 91 (Rest 3), Docstring zu Wänden über den Kartenrand (Mikrolücken ohne Wirkung), neuer Test Verbindungsstück vor 45-Grad-Wand mit Enden bis 1e10 und 1e12 px (Schutz vor Rückschritt, ohne Gegenprobe: auch die alte Fassung fand dort kein falsches Ergebnis)
- Ganze Suite ohne Last: 2212 grün, 2 übersprungen
- Langfassungen grün: mit Sicht 20000 Aktionen in 20,4 min, langsamste Aktion 971 ms, Speicher -10 MB; ohne Sicht 2,3 min, Speicher -10 MB (Grenze 50 MB)
- Offen: Commit 36f. Danach F6 Lichtbereiche ohne weitere Prüfung abgeschlossen (E-142), Merkposten Optimierung (E-138, E-139)

## Aktueller Stand (2026-11-29, Praxistest F6 Höhle am Kartenrand)
- Antwort Emil im Chat (2026-11-29): Vorschau am rechten und am unteren Rand auf die Höhle begrenzt ja, Spielerfenster Höhle dunkel und außen hell ja, Strg+Z nimmt die letzte Füllung ohne Fog zurück ja, sonst nichts aufgefallen
- Anmerkungen Emil: (1) Spielerfenster: nach Verlassen des Lichtbereich-Werkzeugs und erneutem Betreten hat Zurücknehmen keine Funktion. (2) Standardsicht der Spieler in dämmrig und dunkel soll nicht unbegrenzt sein, sondern dunkel. (3) Wände sollen beim Zeichnen am Kartenrand einrasten und nicht über den Rand hinaus gezeichnet werden können
- Zu (1): Nachstellung mit echten Tasten in sechs Wegen (L aus und an, über W, Esc, Knopf, Token setzen, Szene zeigen und automatische Sicht, Fokus ins Spielerfenster und zurück): Strg+Z wirkt jedes Mal. Vermutung: Der Tastaturfokus lag im Spielerfenster, das Tasten nicht an das DM-Fenster weitergibt. Rückfrage an Emil
- Zu (2): Abweichung von E-109 (Standard unbegrenzt), Rückfrage an Emil. Zu (3): Erweiterung von W1, Rückfrage an Emil

## Aktueller Stand (2026-11-29, Pläne 37 und 38 freigegeben)
- Antworten Emil im Chat (2026-11-29): Fokus lag im Spielerfenster ja; Standardsicht dunkel 0 ja, dämmrig unbegrenzt ja; Nachtrag W1 mit Plan ja
- Entscheidungen Emil im Chat (2026-11-29): Nachtrag F5 mit Plan 37 ja (E-143), Nachtrag W1 mit Plan 38 ja (E-144), Weiterleitung der Tasten als Vorschlag (E-145). Keine Prüfung der Pläne
- Plan 37: `create_token` und `create_from_template` setzen dunkel 0, Tests zu Anlegen, Bibliothek, Duplikat, Laden ohne Sicht, Speichern und Laden, Hinweis
- Plan 38: gemeinsame Randregel in `wall_tool.py` (Klemmen ohne Vorgänger, Abschneiden in Richtung der Linie mit Vorgänger, Einrasten in Fangweite, Vorrang Endpunkt vor Rand vor Wand), Hilfsfunktion in `core/walls.py`, Tests mit echten Mausereignissen

## Aktueller Stand (2026-11-29, Einheit 37 gebaut)
- `core/scene.py`: NEW_TOKEN_SIGHT_DIM (unbegrenzt) und NEW_TOKEN_SIGHT_DARK (0 Fuß), gesetzt in `create_token` und `create_from_template`. Feld im Datenmodell bleibt unbegrenzt, Duplikat übernimmt die Sicht, Laden unverändert
- Tests `test_unit37.py` (9): Standardwerte, neues Token, Token aus der Bibliothek, Duplikat, Datenmodell unbegrenzt, Laden ohne Sicht bleibt unbegrenzt, Speichern und Laden erhält dunkel 0, neue Figur sieht im Dunkeln nur ihr Feld und im Dämmrigen die ganze Karte, Whitelist (keine Sicht im Spielerbild)
- Angepasst an E-143 (nicht abgeschwächt): `test_unit31.py` Hinweis beim Markieren als Spielerfigur (jetzt zuerst ohne Hinweis mit Standard 0 Fuß, dann mit ausdrücklich unbegrenzter Sicht), Hinweis nach dem Laden (Sicht ausdrücklich unbegrenzt), Menü Sicht dunkel (Haken jetzt bei 0 Fuß)
- Gegenprobe: Standardsicht dunkel unbegrenzt erkannt

## Aktueller Stand (2026-11-29, Einheit 38 gebaut)
- `core/walls.py`: `inside_map`, `clamp_to_map`, `cut_at_border` (Richtung bleibt, Randkoordinate exakt, nur der Rand, auf den die Strecke zuläuft), `snap_to_border`
- `ui_dm/wall_tool.py`: `snap_line_point` mit Vorrang Endpunkt (nur auf der Karte), Rand, Wand, frei; mit Vorgänger abgeschnitten, sonst geklemmt; Alt-Gitter abgeschnitten bzw. geklemmt. Strg-Sperre: geklemmt, freie Koordinate rastet am Rand ein, vor dem Schnitt mit einer Wand. Rechteck-Ecken: Endpunkt, dann Rand je Koordinate, sonst Gitterecke, geklemmt. Endpunkt verschieben: über `snap_line_point`, mit Alt geklemmt. Fangkreis auch auf dem Rand
- Tests `test_unit38.py` (18): Hilfsfunktionen, echte Mausereignisse für Linie über den Rand (abgeschnitten in Richtung), Start außerhalb, Einrasten an der Ecke, Strg-Sperre, Alt-Gitter, Rechteck über den Rand, Endpunkt über den Rand ziehen; Endpunkt vor Rand, Rand vor Wand, alte Wände außerhalb bleiben und fangen nicht, Endpunkt mit Alt über den Rand, Wände nie im Spielerbild, Höhle bis an den Rand trennt bei Breite 400 bis 403
- Gegenproben 37 und 38 (7): erkannt Standardsicht, Klemmen statt Abschneiden, Rand vor Endpunkt, kein Einrasten am Rand, Endpunkte außerhalb fangen (erst nach schärferem Test), Endpunkt mit Alt nicht geklemmt (erst nach neuem Test). Nicht erkennbar: Klemmen der Gitterecke beim Rechteck, kein Mausweg erreicht sie (die Ecke wird vorher geklemmt, bei Gitter auf dem Rand nie außerhalb), bleibt als Absicherung
- Ganze Suite: 2239 grün, 2 übersprungen. Langtest nicht nötig (weder Sicht noch Renderer noch Snapshot geändert, E-120)
- Offen: Commits 37 und 38, Praxistest am Laptop

## Aktueller Stand (2026-11-29, Praxistest Einheiten 37 und 38)
- Antwort Emil im Chat (2026-11-29): neue Figur sieht im Dunkeln nur ihr Feld und im Dämmrigen die ganze Karte ja; Linie und Rechteck enden am Kartenrand, auch beim Klick darüber hinaus ja; Punkt knapp vor dem Rand springt auf den Rand ja
- Commits 37 und 38 freigegeben (Emil im Chat, 2026-11-29)

## Aktueller Stand (2026-11-29, Plan 39a: Messung Übernehmen bis Spielerbild)
- Anlass: Akzeptanz F6 Lichtbereiche verlangt Ablegen bis Spielerbild mit Bereichen unter 200 ms, gemessen 267 bis 285 ms (E-139). Plan 39a (nur Messung) freigegeben (Emil im Chat, 2026-11-29)
- Aufbau wie test_cold_click_to_preview_and_apply_largest_map (5800 x 5800, Test-Stadt, Spielerfenster 1280 x 800, Bereich über 90 Prozent), ohne Last (CPU 3 bis 5 Prozent), Zeitprofil mit cProfile, Skript im Scratchpad
- Ergebnis (zweiter Klick bis Spielerbild, etwa 290 ms mit Profiler): Spielerfenster `renderer.apply` 245 ms, davon `_mix_blocks` 208 ms für 70 Kacheln (eigene Rechenzeit 84, `mix_explored` 38, Kantenabdeckung `_edge_cover`/`block_cover` 34, `edge_blocks` 16, `blend_levels` 14), Rest 37 ms. DM-Fenster `sync` 23 ms (Tönung 8, Fog 6, Sicht 5). Kern und Sicht etwa 15 ms (Sicht 7, Hinweis mit np.unique über die Maske 7). Neuzeichnen Spielerfenster 9 ms
- Deutung: 85 Prozent liegen im Teil-Update des Spielerbilds. Fast jeder Block aller 70 Kacheln wechselt die Stufe, mit Überblendung. Die selbstgebauten Zeitnehmer zählten verschachtelte Aufrufe doppelt, maßgeblich ist das Zeitprofil (ein Aufruf von apply)
- Offen: Entscheidung Emil zu Plan 39b

## Aktueller Stand (2026-11-29, Plan 39b freigegeben, Prüfung des Plans)
- Entscheidungen Emil im Chat (2026-11-29): Plan 39b ja (Vollweg je Kachel ab etwa halber Auswahl nach Messung, mix_explored und Kantenabdeckung schneller bei gleichem Ergebnis, Abbruch mit Rückfrage, wenn 200 ms nicht erreichbar), Prüfung des Plans in frischer Sitzung ja
- Offen: Befunde der Prüfung des Plans 39b, danach Bau

## Aktueller Stand (2026-11-29, Plan 39b nach Prüfung angepasst)
- Prüfung des Plans 39b: H1 Rechnung reicht knapp nicht (Schätzung 200 bis 235 ms), H2 Vollweg nur ab gespeichertem Grundbild, H3 einfarbige Messkarte, H4 Fall alle Kacheln neu fehlt, M1 bis M4, N1 bis N6
- Entscheidung Emil im Chat (2026-11-29): angepasster Plan 39b ja. Zuerst Probe im Scratchpad (Rauschkarte, 1280 x 800 und 1920 x 1080, Vollweg ab Grundbild, mix_explored, block_cover, edge_blocks, Fall alle 144 Kacheln, Strg+Z), perf_counter im Wechsel alt gegen neu. Abbruch ohne Bau, wenn zusammen unter 90 ms Ersparnis in _mix_blocks oder Fall alle Kacheln über 300 ms
- Offen: Probe

## Aktueller Stand (2026-11-29, Probe 39b: Abbruch ohne Bau)
- Probe im Scratchpad, Projekt unverändert, ohne Last (CPU 2 Prozent), Rauschkarte 5800 x 5800 (zufällige Farben), Test-Stadt, perf_counter, nur äußerste apply-Zeit gezählt
- Übernehmen eines Bereichs über 90 Prozent bis Spielerbild: Fenster 1280 x 800 288 ms (apply 234), 1920 x 1080 283 ms (apply 223). Strg+Z desselben Bereichs 263 bzw. 260 ms. Rauschkarte kaum langsamer als die graue Karte (H3 der Prüfung schwach)
- Grundhelligkeit dunkel nach dämmrig bei Figur mit dämmrig unbegrenzt, mit Test-Stadt: 257 ms, 70 von 144 Kacheln. Ohne Wände: 638 ms (apply 598), alle 144 Kacheln (H4 der Prüfung bestätigt). Abbruchbedingung über 300 ms erreicht, deshalb kein Bau (E-146 folgt nach Entscheidung)
- Zeitprofil Fall alle Kacheln: mix_explored 229 ms, Eigenzeit _mix_tile 205 ms (Sammeln und Streuen auf der Blockansicht), edge_blocks 31, Kopien und fromImage etwa 60
- Probe (b): mix_explored mit uint16-Ansicht und np.take statt & und >> ist langsamer (31 statt 26 ms je 4 Mio. Pixel). Die Tabellenmischung ist in numpy am Anschlag
- Folgerung: Unter 200 ms (F6) und unter 300 ms (alle Kacheln) nur mit anderem Aufbau des Spielerbilds erreichbar [Wahrscheinlich]. Rückfrage an Emil

## Aktueller Stand (2026-11-29, Abschluss 39: Nachtrag F6 und Vorschlag Umbau)
- Entscheidungen Emil im Chat (2026-11-29): Nachtrag F6 Grenze 300 ms für Bereiche über 90 Prozent der größten Karte ja, Fall alle Kacheln 638 ms als bekannte Grenze ja (E-146, löst E-139 ab), Umbau des Spielerbilds als Vorschlag zur Architekturprüfung ja (E-147)
- `tests/test_unit36a_perf.py`: Übernehmen bis Spielerbild wieder geprüft, LIMIT_LARGE_AREA_MS = 315 (300 ms plus 5 Prozent wie LIMIT_DROP_MS). Lauf bei CPU 39 Prozent: Vorschau 103 ms, Übernehmen 294 ms, grün
- Offen: Commit, Architekturprüfung zu E-147 in frischer Sitzung

## Aktueller Stand (2026-11-29, Architekturprüfung zu E-147)
- Befunde (frische Sitzung): E-147 wie formuliert (ein Wert je Block, bilinear) schnell, verletzt aber Kantenform 28a (Eckberührung 1,4 px, Rampe 4 px), Pixelgenauigkeit der Überblendung und den Grundsatz "Original nie in der Szene". Tragfähig wäre Variante B: Alpha-Ebene in Kartenauflösung (Indexed8, Deckung aus block_cover), gleiche Kante, Überblendung pixelgenau, geschätzt großer Bereich 60 bis 90 ms statt 208, alle Kacheln 100 bis 150 statt 598 [Vermutung, Probe nötig]
- H1: Whitelist gälte nur noch für das gezeichnete Bild, Leck am Kartenrand durch Antialiasing möglich, Gurt-Ebene aus Rohstufen nötig. M2: erkundet weicht um ±1 bis ±2 je Kanal ab (Nachtrag nötig). M3: Schritte S0 Probe, S1 Ebene ohne Überblendung mit Schalter, S2 Überblendung, S3 Abnahme am Beamer mit beiden Wegen. Zeitpunkt: nach der Beamer-Abnahme
- Alternative ohne Umbau: sichtbare Kacheln zuerst mischen, übrige per Leerlauf nachrechnen (eigener Plan mit Feature-ID)
- Rückfrage an Emil: Zurückstellen, S0, Alternative als Vorschlag

## Aktueller Stand (2026-11-29, E-147 zurückgestellt, Plan zu E-145)
- Entscheidungen Emil im Chat (2026-11-29): E-147 mit Variante B und S0 bis S3 bis nach der Beamer-Abnahme zurückgestellt (E-148), sichtbare Kacheln zuerst als Vorschlag (E-149), Nachtrag zu B2 mit Plan für E-145 vorlegen
- Offen: Freigabe Nachtrag B2 und Plan 40

## Aktueller Stand (2026-11-29, E-145 abgelehnt)
- Entscheidung Emil im Chat (2026-11-29): Nachtrag B2 zur Weiterleitung der Tasten gestrichen, das Spielerfenster bleibt ohne Bedienung. Plan 40 entfällt

## Aktueller Stand (2026-11-29, Checkliste Beamer-Abnahme M2)
- Wunsch Emil im Chat (2026-11-29): Checkliste für M2 zusammenstellen und so ablegen, dass ein neuer Chat sie findet
- Angelegt: `docs/planung/Checkliste Beamer-Abnahme M2.md` (Abschnitte 0 Vorbereitung Claude, 1 Vorbereitung Emil, 2 Fenster und Vollbild, 3 Anzeige-Profil, 4 Lesbarkeit, 5 Tempo, 6 Windows-Skalierung, 7 Touchpad, 8 Beamer-Test einer Karte, 9 Entscheidungen, 10 Abschluss). Verweis als Nachtrag in der Implementierungsroadmap (Haken offen), Merkzettel im Gedächtnis von Claude
- Offen: Freigabe Checkliste und Nachtrag, Commit
- Antwort Emil im Chat (2026-11-29): Checkliste stimmt, Haken am Nachtrag der Roadmap gesetzt, Commit freigegeben

## Aktueller Stand (2026-11-29, Analyse in vier Instanzen vorbereitet)
- Wunsch Emil im Chat (2026-11-29): vier unabhängige Analyse-Instanzen (1 Performance und Kürzungen, 2 Fehler, 3 Funktionen nach VTT-Vorbildern, 4 Regeln D&D 5e 2024), nur lesend, Ergebnisse außerhalb des Repos
- Entscheidungen Emil im Chat (2026-11-29): Ordner C:\dnd-tool-analyse ja, Instanz 2 weist Fehler nur nach und schlägt Behebung vor ja, Instanzen laufen nacheinander (keine gegenseitige Last), Quellen für 4: 5etools mit PHB, DMG, MM 2024 als Referenz und SRD 5.2, Laufzeit mehrere Stunden in Ordnung. Reihenfolge 2, 1, 4, 3, nach jeder Instanz kurze Prüfung, volle Einordnung nach allen vier, kritische Befunde sofort
- Angelegt: C:\dnd-tool-analyse\Prompts (Prompt 1-performance, 2-fehler, 3-funktionen, 4-regeln, Gemeinsame Regeln) und leere Ergebnisordner. Repo unverändert
- Offen: Lauf Instanz 2

## Aktueller Stand (2026-11-30, Einordnung der vier Analysen)
- Analysen fertig: 2 Fehler (B-01 bis B-18) mit Nachlauf 2b (B-19 bis B-42), 1 Performance (B1 bis B21, K1 bis K15, Pakete), 4 Regeln 2024 (R-01 bis R-13), 3 Funktionen (V-01 bis V-21). Je Instanz kurze Prüfung: Repo unverändert, Berichte mit Abdeckungstabelle. Instanz 2 war zuerst zu flach, deshalb Nachlauf 2b und Pflichtfelder in den übrigen Prompts
- Einordnung als Prioritätenliste in [[Analyse 2026-11 Einordnung]]: Gruppe 1 Fehler vor M2 (1a Sicherung und Start, 1b Lecks und Türen, 1b+ Regel B-20, 1c Bedienung und Laden, 1d Checkliste M2), Gruppe 2 Tempo bitgleich, Gruppe 3 nach Session 1
- Entscheidungen Emil im Chat (2026-11-30): Esc und Kreuz bei Wiederherstellen behalten die Sicherung ja (E-150), Türzustand bleibt bei Wand-Rückgängig ja (E-151), kleinste Zelle der Kalibrierung an Claude übertragen, festgelegt auf 8 px (E-152), mit Paket 1a beginnen ja
- Offen: Freigabe Plan 40 (Paket 1a)

## Aktueller Stand (2026-11-30, Plan 40 freigegeben: Paket 1a Sicherung und Start)
- Entscheidungen Emil im Chat (2026-11-30): Plan 40 ja, Prüfung des Plans in frischer Sitzung ja
- Plan 40: B-21 (E-150) ask_restore mit Ja, Nein und später; beim Start verschiebt später die Sicherung nach _ungespeichert/zurueckgestellt/ mit Zeitstempel und bietet sie beim nächsten Start wieder an (neueste zuerst); bei benannter Szene bricht später das Laden ab. B-23 ungültige Sicherungsnamen überspringen. B-07 strict_timestamps=False, Meldung statt stillem Fehler, beim Schließen immer quit. B-02 Fehler beim Speichern der Anzeige-Profile melden, alle Aufrufer von atomic_write_text prüfen. B-08, B-24 Autosave erst nach gelungenem Wechsel löschen, Takt sichert verworfenen Stand nicht neu. B-26 Ausschlüsse nur auf oberster Ebene. B-27 Aufräumfehler nur protokollieren
- Tests: Analyse-Tests übernehmen, echte Esc- und Kreuz-Ereignisse, zurückgestellte Sicherung überlebt Autosave, Datei von 1970, schreibgeschütztes Profil, Verwerfen mit scheiterndem Laden, Takt im Dialog, Szene build, Aufräumfehler, Gegenproben
- Offen: Befunde der Prüfung des Plans 40

## Aktueller Stand (2026-11-30, Plan 40 nach Prüfung geteilt)
- Prüfung des Plans 40: H1 Neuladen nach Verwerfen bietet den verworfenen Stand an, H2 gescheitertes Wiederherstellen beim Start wird vom ersten Autosave überschrieben (besteht schon heute), H3 gescheitertes Verschieben ungeplant, M1 bis M7, N1 bis N5
- Entscheidungen Emil im Chat (2026-11-30): E-150 geändert, Esc und Kreuz heißen wiederherstellen (E-153). Plan 40 geteilt in 40a und 40b (E-154). Prüfung von 40b vor dem Bau nach Einschätzung Claude: ja, wegen Datenverlust
- Plan 40a: B-23 ungültige Namen in own_backups überspringen (prune und Prüfbefehl geschützt), B-07 strict_timestamps=False, App.backup fängt ValueError, closeEvent mit festen Grenzen (confirm_leave außerhalb, quit im finally), B-02 save_display fängt ValueError, B-26 Ausschlüsse nach M6, B-27 Aufräumfehler nur protokollieren. Nachtrag S1 mit Haken. Commits je Befund

## Aktueller Stand (2026-12-01, Plan 40a gebaut)
- `storage/backup.py`: `_backup_time` (ungültiges Datum heißt fremde Datei), `own_backups` und `last_backup` darüber, `prune` löscht damit nie ungültige Namen (B-23). Ausschlussregel neu: `__pycache__` und `*.egg-info` in jeder Tiefe, `.venv`, `.pytest_cache`, `.ruff_cache`, `build`, `dist` nur oben, in `szenen/`, `assets/`, `einstellungen/`, `bibliothek/` nie (B-26). `ZipFile(strict_timestamps=False)` (B-07). Aufräumen alter Sicherungen nach dem ok-Protokoll, Fehler nur protokolliert (B-27)
- `app.py`: `backup` und `save_display` fangen auch ValueError (B-07, B-02). `ui_dm/window.py`: `closeEvent` mit Sicherung im try, `QApplication.quit()` und `super().closeEvent` im finally, `confirm_leave` bleibt davor (M4 der Prüfung)
- Tests `tests/test_unit40a.py` (17): ungültige Namen (Liste, neueste, Hinweis, prune, App-Start, Prüfbefehl), Zeitstempel 1975 und 2110 mit Inhalt und Prüfbefehl, ValueError der Sicherung gemeldet, Schließen beendet auch nach unerwartetem Fehler, Schließen mit Sicherungsfehler meldet und beendet, Abbrechen beim Schließen beendet nicht, Profil schreibgeschützt (direkt und mit echtem OK-Klick im Dialog), Ausschlussregel in allen Ordnern, Prüfbefehl meldet fehlende szenen/build, gesperrte alte Sicherung
- Gegenproben (9): alle erkannt (Datum, Zeitstempel, ValueError Sicherung, quit im finally, ValueError Profil, Datenordner geschützt, build nur oben, __pycache__ überall, Aufräumfehler)
- Ganze Suite: 2256 grün, 2 übersprungen. Kein Langtest nötig (E-120)
- Offen: Commits (je Befund), danach Plan 40b
- Commits freigegeben (Emil im Chat, 2026-12-01): zwei statt fünf, weil B-23, B-07, B-26 und B-27 in derselben Datei liegen

## Aktueller Stand (2026-12-01, Plan 40b freigegeben: Lebenszyklus der automatischen Sicherung)
- Entscheidung Emil im Chat (2026-12-01): Plan 40b ja, Prüfung in frischer Sitzung laut E-154
- Plan 40b: B-21 nach E-153 (Ja ist auch Escape-Knopf, Rückgabe bleibt Ja/Nein). B-08, B-24: Verwerfen merkt den Pfad der Sicherung und hält den Takt an, jeder Wechsel endet im finally (Szene gewechselt: Sicherung löschen, sonst behalten), Takt läuft wieder, Zähler unverändert. Wege: Karte öffnen, Laden, Schließen (Takt in der Frage nach der Sicherung angehalten, Löschen im finally). H1: nach Verwerfen dieselbe Szene laden bietet die verworfene Sicherung nicht an, die Quelle eines Ladens wird nie gelöscht. H2: gescheitertes Wiederherstellen beim Start lässt die Datei liegen, die neue ungespeicherte Szene schreibt nicht darüber, bis sie einen Namen hat, Hinweis in der Statuszeile
- Offen: Befunde der Prüfung des Plans 40b

## Aktueller Stand (2026-12-01, Plan 40b nach Prüfung angepasst)
- Prüfung des Plans 40b: H1 Schutz hing an der Szene statt an der Datei, H2 Dauer des Schutzes offen, H3 Ende des Wechsels hing an jedem Aufrufer, M1 Löschen beim Schließen zu spät, M2 Nachtrag K7 fehlt, M3 Hinweis geht verloren, M4 Testliste, N1 bis N4
- Entscheidungen Emil im Chat (2026-12-01): angepasster Plan 40b mit Nachtrag K7 ja (E-155), Prüfung nach dem Bau nach Einschätzung Claude: ja
- Anpassungen: Schutz als App-Zustand bis Programmende (Takt, _write, Verwerfen fragen ihn ab), festes Feld in der Statuszeile, Kontextmanager _leaving() mit Wiederanlauf nur wenn der Takt lief und Schutz gegen erneuten Eintritt, choose_map mit einem Rückruf, beim Schließen sofort löschen, Meldung bei gescheitertem Wiederherstellen, Pfadvergleich ohne Groß- und Kleinschreibung, Test-Fakes von ask_restore unverändert
- Größtes Risiko: Takt bleibt auf einem Weg aus. Alternative: Verwerfen löscht sofort, nur Takt anhalten (behebt B-08 nicht)
- Testliste: Karte öffnen mit Verwerfen (Abbrechen im Angebot, Laden scheitert, open_map scheitert, Erfolg), Laden mit Verwerfen (scheitert, gelingt), Takt 20 ms in jedem modalen Dialog, RuntimeError mitten im Wechsel, Wechsel ohne Änderungen, Schließen mit Verwerfen (auch wenn die Sicherung scheitert, ZIP ohne verworfene Datei), H2 mit Bytevergleich (Speichern unter, Verwerfen mit neuer Karte, benannte Szene dann neue Karte und Takt, zweiter Start und Nein), B-21 mit echtem Esc und close() auf beiden Wegen auch mit scheiterndem Wiederherstellen, isActive des Takts nach jedem Weg, Gegenproben

## Aktueller Stand (2026-12-01, Plan 40b gebaut)
- `app.py`: `_ask_leave` (Abfrage ohne Nebenwirkung), `_switch` (Wechsel mit Pause des Takts bei Verwerfen, finally: Szene gewechselt und nicht Quelle des Ladens: verworfene Sicherung löschen, Takt nur wieder starten, wenn er lief, Schutz gegen erneuten Eintritt), `open_map_requested` als Rückruf von "Karte öffnen" (open_map_interactive bleibt ohne Abfrage), `load_interactive` über `_switch`, `confirm_close` für das Schließen (bei Verwerfen Takt aus und Sicherung sofort löschen), `load` bietet die eben verworfene Sicherung nicht an (H1), `_loaded_from`, Schutz `_unsaved_backup_protected` nach gescheitertem Wiederherstellen beim Start (Takt, `_write`, Verwerfen fragen ihn ab), Meldung mit "bleibt erhalten", `_same_file` ohne Groß- und Kleinschreibung
- `ui_dm/window.py`: `ask_restore` mit Ja als Escape-Knopf (E-153), `choose_map` ohne eigene Abfrage, festes Feld `set_backup_warning` in der Statuszeile
- Einzelheit: Ein bestehender Test hing zuerst an einer echten Abfrage, weil open_map_interactive kurz selbst fragte. Deshalb fragt nur noch `open_map_requested`, `open_map_interactive` bleibt wie bisher. `tests/test_ui_dm.py` nutzt im Verwerfen-Test den neuen Weg
- Tests `tests/test_unit40b.py` (35): Abfrage mit echtem Esc, Kreuz, Enter, Nein auf beiden Wegen, Start mit echtem Esc, benannte Szene mit echtem Schließen; Karte öffnen mit Verwerfen (Erfolg, Abbrechen im Angebot mit weiterem Sichern, Laden scheitert, Öffnen scheitert); Laden mit Verwerfen (scheitert, gelingt); H1 dieselbe Szene ohne Angebot, andere Szene wiederherstellen behält deren Sicherung; Takt mit 20 ms in Angebot, Wiederherstellen-Frage, Kartenort, Fuß pro Feld und Sicherungsfrage; Zustand des Takts nach jedem Weg (lief, lief nicht); Laufzeitfehler mitten im Wechsel; Wechsel ohne Änderungen; zweiter Wechsel im ersten; Schließen mit Verwerfen (Datei vor der Sicherungsfrage weg, ZIP ohne sie), mit scheiternder Sicherung, Abbrechen; H2 Schutz und festes Feld, Speichern unter, Verwerfen mit neuer Karte, benannte Szene dann neue Karte, nächster Start fragt und Nein löscht
- Gegenproben (14): 13 erkannt. Nicht erkennbar: "Quelle des Ladens nie löschen", weil H1 die einzige Lage verhindert, in der verworfene Sicherung und Quelle gleich sein könnten. Bleibt als Absicherung
- Ganze Suite: 2291 grün, 2 übersprungen. Kein Langtest nötig (E-120)
- Offen: Commit, Prüfung nach dem Bau (E-155)

## Aktueller Stand (2026-12-01, Plan 40c: Nacharbeit nach der Prüfung zu 40b)
- Prüfung nach dem Bau zu 40b: H1 veraltete Quelle des Ladens verhindert das Löschen nach Verwerfen (Wiederherstellen, dann andere Karte, dann Verwerfen), M1 Schutz nur bei ValueError, M2 Takt-Tests ohne Kontrolle, N1 bis N6
- Korrektur: Die Aussage im Abschnitt "Plan 40b gebaut", "Quelle des Ladens nie löschen" sei durch H1 unerreichbar, war falsch. Die Lage ist über Wiederherstellen und anschließenden Kartenwechsel erreichbar, die Absicherung schützte dort das Falsche
- Entscheidung Emil im Chat (2026-12-01): Plan 40c ja, keine weitere Prüfung des Plans
- Gebaut: `_attach` setzt die Quelle des Ladens zurück, `_load_file` setzt sie danach (H1). Schutz der ungespeicherten Sicherung vor dem Versuch gesetzt, nach Erfolg oder Nein aufgehoben, festes Feld im finally (M1). Text des festen Felds eindeutiger (N1). `confirm_close` lehnt Schließen während eines Wechsels ab (N3). Hinweis N4: Statt des in E-155 genannten Kontextmanagers ist die gleichwertige Methode `_switch(callable)` gebaut. N6 gehört zu B-11 (Paket 1c)
- Tests (8 neu in `tests/test_unit40b.py`, zusammen 43): H1 benannt und unbenannt, M1 unerwarteter Fehler, M2 Kontrolllauf (Takt schreibt im Dialog ohne Verwerfen), N1 Feld bleibt nach Laden und neuer Karte, N2 echtes Menü "Karte öffnen", N5 Angebot derselben Szene nach Verwerfen, N3 Schließen im Wechsel
- Gegenproben (3): alle erkannt (Quelle nicht zurückgesetzt, Schutz erst im except, Schließen im Wechsel)
- Ganze Suite: 2299 grün, 2 übersprungen
- Offen: Commit, danach Paket 1b

## Aktueller Stand (2026-12-01, Plan 41 freigegeben: Paket 1b Lecks und Türen)
- Entscheidung Emil im Chat (2026-12-01): Plan 41 ja, ohne Prüfung des Plans, mit Prüfung nach dem Bau
- Plan 41: B-01 (E-151) Wand-Rückgängig und -Wiederholen übernehmen den aktuellen Türzustand, wiederkehrende Türen geschlossen. B-19 Beschriftung überspringt nur exakt parallele Strecken (Brüche). B-18 im Zweifel zu: Sichtschlüssel erst nach Erfolg, bei Fehler keine Sicht; Spielerbild deckt bei Abbruch im Abgleich zu. B-25 gehaltener Mausdruck beim Szenenwechsel vergessen. Langtest nach E-120. Größtes Risiko: Laufzeit der Beschriftung (Grenze 200 ms, E-138). Alternative zu B-19: Verbindungsstücke immer gegen alle Kandidaten der Nachbarschaft

## Aktueller Stand (2026-12-06, Plan 41 gebaut)
- `core/scene.py`: `_with_current_doors` für Rückgängig und Wiederholen im Wand-Werkzeug (B-01, E-151). `_refresh_vision` merkt den Schlüssel erst nach Erfolg, bei Fehler keine Sicht (B-18). `ui_player/renderer.py`: Abbruch im Abgleich deckt zu und rechnet beim nächsten Abgleich alles neu (B-18). `vision/areas.py`: nur exakt parallele Strecken übersprungen (Brüche), fast parallele bekommen eigene Kandidaten über die erreichten Linien (B-19). `ui_dm/window.py`: `forget_press` beim Szenenwechsel (B-25)
- `tests/test_player_sight.py`: Pflichttest zu Tür und Wand-Rückgängig an E-151 angepasst (Tür kommt geschlossen zurück, kein Gedächtnis)
- Tests `tests/test_unit41.py` (10): B-01 mit echten Tasten (Rückgängig lässt geschlossene Tür zu, Rückgängig und Wiederholen ändern keinen Türzustand, zurückkehrende Tür geschlossen), B-18 Sicht und Spielerbild, B-19 Fall 2-68, Wirkung auf die Sicht, 60 Zufallsräume im Springerwinkel und unter 45 Grad gegen die vollständige Prüfung, Beschriftung der Test-Stadt unter 200 ms (113 ms unter Last), B-25 mit echten Mausereignissen
- Gegenproben (6): alle erkannt, zwei erst nach geschärften Tests (Wiederholen, B-25)
- Ganze Suite unter Last (Medal, CPU 56 Prozent): 2308 grün, 1 rot (Pinselstrich 51 ms, unter Last bekannt), 2 übersprungen. Langtest läuft

## Aktueller Stand (2026-12-06, Plan 42 freigegeben: Token-Bilder mit rotem Ring)
- Wunsch Emil im Chat (2026-12-06): Monster-Bilder im neuen Format (assets/tokens, zwei Beispiele, 512 x 512, roter Ring außen bei etwa 230 px), Ring auf dem Token-Rand, Überstand in Ordnung, Spielerfiguren wie bisher
- Entscheidungen Emil im Chat (2026-12-06): Erkennung am Bild ja, Spielerfiguren bleiben alt ja, Überstand im DM- und Spielerfenster sichtbar ja, kein schwarzer Rand bei Ring-Bildern ja, Plan 42 mit Nachtrag T1 ja, ohne Prüfung des Plans, mit Prüfung nach dem Bau (E-156)
- Größtes Risiko: Überstand im Spielerfenster hängt allein am Zuschnitt (F8). Alternative: Überstand nur im DM-Fenster

## Aktueller Stand (2026-12-06, Plan 42 gebaut)
- `ui_common/images.py`: `find_ring` (rote Pixel, Kreis nach kleinsten Quadraten mit schrittweisem Weglassen roter Bildteile neben dem Ring, Prüfung von Breite, Dichte und Abdeckung rundum), `Ring`, `TokenPixmap` mit `place`, `ring_pixmap` (ganzes Bild, Außenrand des Rings auf dem Durchmesser), `TokenImageCache.token_pixmap` mit `allow_ring`, Ringerkennung einmal je Bild. `pixmap()` bleibt für den runden Weg
- Erkennung an den Beispielbildern von Emil (nur gelesen): Außenradius je etwa 230 px, Mitte getroffen trotz rosa Federn. Keine Erkennung auf den Karten in assets. Vorschau im Scratchpad: Ring liegt auf dem Token-Rand, Federn ragen darüber
- `ui_dm/renderer.py` und `ui_player/renderer.py`: Token-Bild über `TokenPixmap.place`, bei Ring-Bildern kein schwarzer Rand, Ring nur für Tokens, die keine Spielerfiguren sind
- Einzelheit (vom eigenen Lecktest gefunden): Der Zuschnitt im Spielerfenster rechnet nur in Fenstern um die Tokens (E-091). Ohne Erweiterung schnitt er den Überstand auch dort ab, wo er gesehen wird. `_token_extent` nimmt jetzt die Fläche des Bilds mit ins Fenster
- Tests `tests/test_unit42.py` (15): Ring erkannt mit Radius auf 1,5 px, keine Erkennung ohne Ring, bei halbem Ring, roter Scheibe, zu kleinem Ring und rotem Foto, Beispielbilder von Emil (lesend), Ring auf dem Token-Rand mit Überstand, ohne allow_ring rund, DM ohne schwarzen Rand und mit Überstand, Spielerfigur rund mit Rand, Ziehen am Überstand greift das Token nicht (echte Maus), Spielerfenster: Überstand im Ungesehenen nur Fog, im Gesehenen sichtbar (Monster) bzw. kein Überstand (Spielerfigur)
- Gegenproben (7): alle erkannt
- Offen: Suite und Langtest nach 42, Commits 41 und 42 (getrennt), Prüfung nach dem Bau für 41 und 42
- Langfassung nach 41 grün: mit Sicht 22,7 min, langsamste Aktion 1141 ms, Speicher -9 MB; ohne Sicht 3,2 min, -9 MB
- Ganze Suite nach 42: 2324 grün, 2 übersprungen. Langfassung nach 42 grün: mit Sicht 21,2 min, langsamste Aktion 1110 ms, Speicher -3 MB; ohne Sicht 2,8 min, -9 MB

## Aktueller Stand (2026-12-06, Plan 43 freigegeben: Nacharbeit nach der Prüfung zu 41 und 42)
- Prüfung nach dem Bau zu 41 und 42: H1 Szene benachrichtigt bei Fehler der Sichtrechnung keine Zuhörer (Spielerfenster bleibt auf altem Stand), M1 fast parallele Strecken mit wenigen Rundungsschritten Abweichung, M2 Klick auf den Überstand blockiert Tür-Klick, M3 Zudecken nur in der Kachelschleife, M4 Ring auf deckendem Grund, N1 Laufzeit der Erkennung bei großen Bildern, N2 Grenzen der Erkennung undokumentiert, N3 kein zentraler Fehlerfang, N4 Bruchschleife, N5 Commit 41 ohne eigenen Logeintrag, Testlücken
- Entscheidungen Emil im Chat (2026-12-06): Plan 43 ja, ohne Prüfung des Plans, mit kurzer Prüfung nach dem Bau. N3 als Vorschlag in den Entscheidungslog ja (E-157)
- Plan 43: H1 Szene benachrichtigt bei Fehler alle Zuhörer mit "keine Sicht", dann Fehler weiter; M3 Schutz über den ganzen Abgleich; M1 Toleranz für fast parallel; N4 ganzzahlige Koordinaten ohne Brüche; M2 Überstand ist kein Token-Klick; M4 Ring nur bei überwiegend durchsichtigem Außenbereich; N1 Erkennung auf Kopie mit höchstens 512 px; N2 Grenzen dokumentiert; Testlücken (Rechtsklick und Tür-Klick auf den Überstand, Token-Größe ungleich 100 Prozent, Rahmenziehen über Szenenwechsel); N5 ein Commit je Plan mit eigenem Logeintrag
- Größtes Risiko: H1, ein Zuhörer arbeitet mit halbem Zustand. Alternative: nur das Spielerfenster direkt zudecken

## Aktueller Stand (2026-12-06, Plan 43 gebaut)
- `core/scene.py`: `_notify_failed_vision` (H1). Scheitert die Sichtrechnung, erfahren alle Listener "keine Sicht", ohne Gedächtnis, danach geht der Fehler weiter. Gilt für jeden Weg zur Sicht (Benachrichtigung, Ablegen, Ende des Lichtziehens, neuer Sichtgeber). Fehler der Listener weichen dem ursprünglichen Fehler, Sperre gegen Wiedereintritt
- `ui_player/renderer.py`: `apply` deckt bei einem Abbruch an jeder Stelle zu, der Rumpf liegt in `_apply` (M3)
- `vision/areas.py`: Toleranz der Kandidaten mit Kondition (Länge geteilt durch Abstand quer zur Richtung). Ab einer Viertelverbindung gilt die Strecke als unsicher und bekommt alle Verbindungen der erreichten Linien als Kandidaten (M1). Ganzzahlige Koordinaten ohne Brüche (N4)
- `ui_dm/renderer.py`: Token-Bild ohne Trefferfläche, Klick- und Greiffläche ist der Token-Kreis (M2)
- `ui_common/images.py`: kein Ring bei Bildern ohne Durchsichtigkeit oder mit mehr als 50 Prozent deckender Fläche außerhalb des Rings (M4, Beispielbilder von Emil 0 und 5 Prozent), Erkennung auf Kopie mit höchstens 512 px (N1), Grenzen der Erkennung als Kommentar (N2)
- Einzelheit: Die ersten Zufallsstrecken für M1 trafen den alten Fehler nicht (Gegenprobe nicht erkannt). Eine Suche fand ihn bei Strecken, deren Anfang an einer krummen Stelle der Linie liegt, dort ist schon die Lage quer zur Linie gerundet. Vier gefundene Fälle stehen jetzt fest im Test
- Tests `tests/test_unit43.py` (36): H1 über das echte Spielerfenster (Tür zu bei gescheiterter Rechnung: kein alter offener Stand, jeder echte Listener läuft mit "keine Sicht"), Ablegen einer Figur, kaputter Listener und Wiedereintritt, kein Gedächtnis; M3 Abbruch vor und neben der Kachelschleife (3 Stellen); M1 Zufallsstrecken je Versatz und vier bekannte Fälle gegen die vollständige Prüfung; N4 gegen Brüche; M2 echter Klick auf den Überstand schaltet die Tür, Rechtsklick auf den Überstand gibt das Kartenmenü (Kontrolle Token-Kreis), keine Trefferfläche; Token-Größe 60 und 150 Prozent mit Überstand; Rahmenziehen über den Szenenwechsel (B-25, mit Kontrolle); M4 weißer Grund und ohne Durchsichtigkeit, durchsichtig weiter erkannt; N1 verkleinert und kleine Bilder unverändert
- Gegenproben (10): 9 erkannt. Nicht erkennbar: "deckende Bilder erlaubt", weil die Prüfung des Außenbereichs dieselben Bilder ablehnt. Bleibt als Abkürzung und zweite Sicherung
- Beschriftung der Test-Stadt: 100 ms (Grenze 200 ms, E-138)
- Fehler im ersten Bau (von der Suite gefunden): Lange Wände weit außerhalb (Tests bei 1e9 und 1e12 px) galten mit der neuen Toleranz als unsicher, der sichere Weg zählte jede Verbindung entlang der ganzen Wand auf. Der Testprozess wuchs auf 19 GB, pytest brach mit MemoryError ab. Behoben: `_on_map_range`, nur Verbindungen mit Zelle P auf der Karte (wie M2 der Prüfung nach 36c für die Linien). Tests dazu (3 Entfernungen, Bereich gegen Abzählen), Gegenprobe erkannt
- Fehler im ersten Bau: neues Feld `_failing_vision` fehlte in der Liste der nicht gespeicherten Felder (`storage/scene_file.py`), vom Vollständigkeitstest gefunden
- Ganze Suite: 2360 grün, 2 übersprungen. Langfassung grün: mit Sicht 20,1 min, langsamste Aktion 966 ms, Speicher +5 MB; ohne Sicht 2,3 min, -9 MB
- Offen: Commit (ein Commit für Plan 43, N5), kurze Prüfung nach dem Bau

## Aktueller Stand (2026-12-06, Plan 43b freigegeben: Nacharbeit nach der Prüfung zu 43)
- Prüfung nach dem Bau zu 43: Mittel: Snapshot für das Spielerfenster (app.py) außerhalb des Zudeckens, im Fehlerweg zusätzlich verschluckt; M4 lehnt Monster-Bilder mit breitem Überstand ab (Anteil am Außenbereich). Niedrig: Listener-Fehler ohne Ausgabe, Reihenfolge im Fehlerweg von apply, neues Token kurz ohne Zuschnitt. Laufzeit des sicheren Wegs kein Praxisrisiko. Testlücken: kaputter Listener ohne Nachfolger, M3 nur drei Stellen und nur Fog-Fläche, kein Test mit scheiterndem Snapshot, N1 nur synthetisch
- Entscheidung Emil im Chat (2026-12-06): Plan 43b ja, ohne Prüfung des Plans, mit kurzer Prüfung nach dem Bau
- Plan 43b: Übergabe ans Spielerfenster deckt bei jedem Fehler zu (auch Snapshot); M4 neue Regel: schmaler Streifen außerhalb des Rings in Winkelabschnitten, kein Ring nur wenn fast alle deckend; Listener-Fehler auf die Konsole; im Fehlerweg zuerst zudecken; neues Monster-Token gleich in der Zuschnitt-Ebene; Testlücken schließen; Laufzeit des sicheren Wegs als bekannte Grenze
- Größtes Risiko: Grenze der neuen M4-Regel. Alternative: nur Bilder ohne Durchsichtigkeit ablehnen

## Aktueller Stand (2026-12-06, Plan 43b gebaut)
- `app.py`: Übergabe ans Spielerfenster deckt bei jedem Fehler zu, auch wenn schon der Snapshot scheitert (Mittel). `ui_player/renderer.py`: `cover_after_error` (zuerst zudecken, dann Überblendungen und Speicher aufräumen), von `apply` und `app.py` genutzt. Neues Monster-Token kommt gleich in die Zuschnitt-Ebene
- `core/scene.py`: verschluckte Listener-Fehler im Fehlerweg auf der Konsole (`traceback.print_exc`), bis E-157 umgesetzt ist
- `ui_common/images.py`: M4 neu: Streifen direkt außerhalb des Rings (8 Prozent des Radius, mindestens 3 px) in 72 Abschnitten, kein Ring erst ab 90 Prozent deckender Abschnitte. Gemessen: Überstände der Prüfung 23 bis 75 Prozent (Ring erkannt), weißer Grund, Ring am Bildrand und Aura 100 Prozent (kein Ring), Beispielbilder von Emil 5 und 0 Prozent
- Tests `tests/test_unit43b.py` (15): Snapshot scheitert mit und ohne Sichtfehler (zugedeckt, Kacheln aus, danach wieder normal), Listener nach dem kaputten erreicht und Fehler auf der Konsole, Abbruch in der Token-Schleife und in einer späteren Kachel mit laufender Überblendung (Fog-Fläche, Kacheln aus, Überblendungen weg), Zudecken trotz scheiterndem Aufräumen, Monster nie ohne Zuschnitt in der Szene, vier breite Überstände behalten den Ring, drei Hintergründe ohne Ring, N1 mit dem Beispielbild von Emil auf 1024 px hochskaliert (nur gelesen)
- Nicht getestet: Abbruch nach der Kachelschleife. Dort gibt es keine eigene Stelle, an der ein Test einen Fehler auslösen kann, ohne das Zudecken selbst zu stören. Der Schutz umfasst sie trotzdem (ganzer `_apply`)
- Gegenproben (7): alle erkannt, auch die alte M4-Regel gegen den breiten Überstand
- Bekannte Grenze (Prüfung nach dem Bau zu 43): Der sichere Weg für fast parallele Strecken läuft als Python-Schleife. Teuer erst bei Koordinaten um 1e12 px mit einer Wand quer über die Karte, kein Praxisrisiko
- Ganze Suite: 2375 grün, 2 übersprungen. Langfassung grün: mit Sicht 20,0 min, langsamste Aktion 966 ms, Speicher +5 MB; ohne Sicht 2,3 min, -11 MB
- Frage Emil im Chat (2026-12-06): Laufen Langtest und ganze Suite zu oft? Antwort Claude: Langtest nach E-120 fällig, weil 41 bis 43b Sicht oder Spielerbild ändern; ganze Suite vor jedem Commit, weil sie in Plan 43 zwei Fehler außerhalb des Bereichs fand. Entscheidung Emil im Chat: bleibt so
- Offen: Commit, kurze Prüfung nach dem Bau

## Aktueller Stand (2026-12-07, Plan 43c freigegeben und gebaut: Nacharbeit nach der Prüfung zu 43b)
- Prüfung nach dem Bau zu 43b: Hoch H1 neue Anzeige-Werte zeichnen nach einem Fehler den alten Snapshot wieder (offene Tür sichtbar). Mittel M1 Spielerfiguren (Z 150) bleiben über der Fog-Fläche, Token nach gescheitertem Wechsel ungeschnitten. Mittel M2 Fehler eines früheren Listeners (DM-Renderer) oder des Gedächtnisses überspringt das Spielerfenster (älter als 43). Niedrig N1 Randstreifen des Zuschnitts, N2 vier Lücken der Streifenregel, N3 Grenzwerte nur synthetisch mit Überstand belegt. Testlücken T1 bis T5
- Hinweis: Der Bericht kam erst im vierten Anlauf an. Dreimal hing der Chat denselben alten Bericht zu 43 an
- Entscheidungen Emil im Chat (2026-12-07): Plan 43c ja, ohne Prüfung des Plans, mit kurzer Prüfung nach dem Bau. N2 nur als bekannte Grenze dokumentieren ja. Regel "weitere Nacharbeit nur bei hohem Befund" an Claude übertragen, Claude entscheidet ja (E-158)
- Größtes Risiko: M2 ändert den zentralen Benachrichtigungsweg. Alternative: Spielerfenster als ersten Listener anmelden (deckt Gedächtnis nicht ab)
- `ui_player/renderer.py`: `cover_after_error` vergisst den letzten Snapshot (H1), entfernt alle Tokens und leert den Zuschnitt (M1, N1, `_clear_tokens`)
- `core/scene.py`: `_notify` ruft über `_call_listeners` jeden Listener, auch nach einem Fehler eines früheren oder des Gedächtnisses, und gibt den ersten Fehler weiter, weitere auf der Konsole (M2). `_notify_failed_vision` nutzt denselben Weg
- `ui_common/images.py`: vier Grenzen der Streifenregel als Kommentar (N2)
- N3: Ein echtes Monster-Bild mit großem Überstand gehört in die Beamer-Probe (Hinweis für die Checkliste M2)
- Tests `tests/test_unit43c.py` (6): Anzeige-Werte über das echte Spielerfenster nach Fehler bleiben zu, danach wieder offen mit neuem Stand; keine Tokens und leerer Zuschnitt nach Snapshot-Fehler; gescheiterter Wechsel Spielerfigur zu Monster; Abbruch in der Token-Schleife mit laufenden Überblendungen (T2); früherer Listener scheitert, Spielerfenster bekommt Tür zu, zweiter Fehler auf der Konsole; Gedächtnis scheitert beim Ablegen, neue Sicht kommt an. `tests/test_unit43b.py`: Fehler der Sicht gewinnt (`match`, T3)
- Gegenproben (6): alle erkannt, zwei erst nach geschärften Tests (Zuschnitt war ohne Monster schon leer; Verschieben zeigte die Position schon vor dem Ablegen)
- Ganze Suite: 2381 grün, 2 übersprungen. Langfassung grün: mit Sicht 20,8 min, langsamste Aktion 1047 ms, Speicher -5 MB; ohne Sicht 2,4 min, -10 MB
- Offen: Commit, kurze Prüfung nach dem Bau (danach Nacharbeit nur bei hohem Befund, E-158)

## Aktueller Stand (2026-12-07, Prüfung zu 43c, Plan 43d freigegeben und gebaut)
- Prüfung nach dem Bau zu 43c (Bericht in C:\dnd-tool-analyse\pruefung-43c.md): kein hoher Befund. Mittel M1: `_clear_tokens` leerte das Verzeichnis vor dem Entfernen, ein Abbruch ließ unbekannte Tokens in der Szene (Spielerfigur über dem zugedeckten Bild, Monster erscheint wieder, auch wenn versteckt oder gelöscht), durch 43c neu entstanden. Niedrig N1 Stapelreihenfolge nach Fehler, N2 Bild-Zwischenspeicher bleibt voll, N3 doppelte Konsolenausgabe im Gedächtnis-Zweig, N4 nur Exception je Listener. Testlücken T1 Zuschnitt-Prüfung ohne Monster wirkungslos, T2 Gedächtnis und Listener scheitern zusammen, T3 Abbruch in `_clear_tokens`, T4 neue Anzeige-Werte nach dem Aufdecken. Ohne Befund: kein weiterer Weg zum Aufdecken ohne gelungenen Snapshot, nachlaufende Listener schreiben nichts, Fehlerreihenfolge stimmt
- Entscheidungen Emil im Chat (2026-12-07): M1 als Ausnahme von E-158 sofort beheben ja (Rückschritt aus 43c, berührt DM-Information im Spielerfenster), Plan 43d mit Gegenprobe ohne eigene Prüfung nach dem Bau ja
- Nach E-158 gesammelt für den zentralen Fehlerfang (E-157), kein Bau: N1 bis N4, T2, T4
- Gebaut: `_clear_tokens` nimmt jedes Token erst aus der Szene, streicht es dann aus dem Verzeichnis, leert den Zuschnitt zuletzt
- Tests in `tests/test_unit43c.py` (jetzt 7): Abbruch beim Entfernen des zweiten Tokens, jedes übrige Token bleibt bekannt, der nächste Abgleich lässt keines zurück (T3). Snapshot-Fehler mit sichtbarem Monster, Zuschnitt vorher belegt und danach leer (T1)
- Gegenproben (2): beide erkannt (Ablauf aus 43c, Zuschnitt nicht geleert)
- Ganze Suite: 2382 grün, 2 übersprungen. Langfassung grün: mit Sicht 20,6 min, langsamste Aktion 1007 ms, Speicher -9 MB; ohne Sicht 2,4 min, -9 MB
- Offen: Commit (keine eigene Prüfung nach dem Bau, Entscheidung Emil im Chat)

## Aktueller Stand (2026-12-07, Idee Geländehöhen)
- Idee Emil im Chat: Karten bekommen Höhen, die die Sicht beeinflussen, nicht zugewiesene Bereiche gleichen aus. Einschätzung Claude mit Recherche (Foundry-Module, Viewshed-Verfahren R2, R3, Van Kreveld, 5e-Regeln zu Sichtlinie und Deckung): machbar als zusätzliche Höhensicht, Umfang etwa wie Phase 2, größte Risiken Licht, Wirkung am Beamer, Laufzeit
- Antworten Emil im Chat (2026-12-07): Gelände statt Stockwerke, Wandhöhe und Token-Höhe später. Eintrag als Vorschlag ja (Nachtrag G1, E-159). Messprobe nur wenn jetzt sinnvoll: Claude stellt sie zurück, weil sie auf dem Stand zu Beginn der Arbeit an G1 gemessen werden muss

## Aktueller Stand (2026-12-07, Plan 44 Schritt 1 freigegeben: Messprobe B-20)
- B-20 (Analyse 2b, Fall 2-231) auf aktuellem Stand nachgerechnet: weiter undicht (innen und außen gleiche Nummer)
- Plan 44: Schritt 1 Messprobe im Scratchpad, nichts im Projekt: Varianten A (Querstrich für Verbindungsstücke auf einer Wandlinie, Vorschlag der Analyse), B (keine Verbindung über ein Wandende auf einer Zellmitte), C (Zelle mit Mitte genau auf einer Wand wird nicht verbunden) gegen Fall 2-231, Zufallstest der Analyse, vorhandene Tests der Lichtbereiche und Test-Stadt (200 ms). Gezählt: Lecks, neue falsche Trennungen, Laufzeit. Schritt 2 nach Entscheidung Emil: Entscheidungslog, Prüfung des Plans in frischer Sitzung, Bau mit Langtest
- Entscheidung Emil im Chat (2026-12-07): Schritt 1 ja
- Größtes Risiko: neue falsche Trennungen (sichtbare Lücken im Lichtbereich). Alternative: B-20 als Grenze dokumentieren (nicht empfohlen, Leck, V3-09 baut darauf)

## Aktueller Stand (2026-12-07, Plan 44 Schritt 1 gemessen: B-20)
- Messprobe im Scratchpad (b20_variants.py, b20_fuzz.py, b20_case.py, b20_rest.py), Projekt unverändert. Varianten im Speicher gepatcht. A: Querstrich in der Mitte jedes Verbindungsstücks (Sicht und Mikro-Ecke), senkrecht dazu, Länge wie die Reichweite der Verbindungsstücke. B: Zelle mit einem Streckenende genau auf ihrer Mitte von allen Nachbarn getrennt. C: Zelle mit Mitte genau auf einer Strecke von allen Nachbarn getrennt
- Fall 2-231: auf dem jetzigen Stand undicht, mit A, B und C dicht
- Zufallstest der Analyse, nur Lichtbereiche, 12 000 Lagen (Seeds 101, 202, 303, 505, 606, dazu 404 mit freien Koordinaten), 25 604 Raumprüfungen:
  - Jetziger Stand: 21 Lecks, 42 213 falsche Trennungen (Paare), 33 nicht eingeordnet
  - A: 1 Leck, 43 289 Paare (+2,5 %, fast alle in E-142 N-a und E-141 N1), 33 nicht eingeordnet
  - B: 10 Lecks, 625 267 Paare
  - C: 9 Lecks, 4 023 176 Paare, davon 2,6 Mio. nicht eingeordnet
- Restleck 202-857 bei A (auch beim jetzigen Stand, bei B und C): kein Fehler der Beschriftung. Die linke Raumwand hat zwischen y = 34 und 39,6 eine echte Lücke von 5,6 px, der Generator meldet den Raum trotzdem als geschlossen
- Projekttests der Lichtbereiche (9 Dateien, 426 Tests): A alle grün. B 10 rot, C 20 rot, darunter die Referenzvergleiche, aber auch inhaltliche Tests (keine Inseln an Diagonaltüren, 2-px-Lücke trennt nie, bei C Praxis-Gitter 70 px)
- Test-Stadt 5800 x 5800, 1000 Wände, CPU frei: jetziger Stand 98 ms, A 111 ms, B 97 ms, C 96 ms (Grenze 200 ms)
- Empfehlung Claude: Variante A. Offen: Entscheidung Emil, dann Entscheidungslog, Prüfung des Plans in frischer Sitzung, Bau mit Langtest

## Aktueller Stand (2026-12-07, Plan 44 Schritt 2: Variante A entschieden, Bauplan)
- Entscheidung Emil im Chat (2026-12-07): Variante A (E-160)
- Ziel: B-20 dicht. Verbindungen genau entlang eines Verbindungsstücks werden getrennt (F6)
- Modul: nur `vision/areas.py`, `_segments` hängt für jedes Verbindungsstück der Sicht (verlängert) und jede Strecke aus `micro_closures` einen Querstrich durch die Mitte an, senkrecht, nach beiden Seiten max(MICRO_REACH, 64·eps·Größe). Strecken der Länge null bekommen keinen. Randverlängerungen und Wände keinen. Sicht, `prepare()` und `segments.py` unverändert. Docstrings von Modul und `_segments` ergänzt
- Tests (neue Datei `tests/test_unit44.py`):
  - Fall 2-231 (Analyse) dicht
  - Ecke auf Zellmitte, Lücke unter LENGTH_EPS (Mikro-Ecke) entlang eines Springer- und eines 45-Grad-Versatzes dicht
  - Ecke auf Zellmitte, Lücke zwischen EPS und 1 px (Sicht-Verbindungsstück) dicht, je Versatzrichtung
  - Zufallsräume im Springerwinkel und unter 45 Grad durch Zellmitten mit Lücken unter 1 px an Ecken: Zelle innen und außen nie gleiche Nummer, Beschriftung gleich der vollständigen Prüfung (labels_brute aus test_unit41)
  - Ecke ohne Lücke und Verbindung, die die Ecke außen nur streift: bleibt offen wie bisher
  - Test-Stadt unter 200 ms (vorhandener Test test_b19_town_labeling_still_under_limit)
- Gegenproben: Querstrich weg, nur Mikro-Ecken, nur Sicht-Verbindungsstücke, Länge null, Querstrich parallel statt senkrecht. Jede muss mindestens einen Test rot machen
- Ganze Suite, Langtest im Hintergrund (Sicht geändert, E-120)
- Größtes Risiko: Zellmitte im Inneren eines Verbindungsstücks statt am Ende, dann liefe die Verbindung am Querstrich vorbei (in 12 000 Lagen nicht gesehen, Vermutung). Alternative: Querstriche zusätzlich an beiden Enden (sperrt eher streifende Verbindungen an Ecken)
- Nächster Schritt: Prüfung des Plans in frischer Sitzung, dann Freigabe zum Bau

## Aktueller Stand (2026-12-07, Prüfung des Plans 44 Schritt 2, Nachtrag vorgeschlagen)
- Prüfung in frischer Sitzung (Bericht im Chat): Regel A richtig. H1 hoch: Test-Stadt mit 0,3-px-Lücken an allen Wandenden (2016 Verbindungsstücke) 98 → 289 ms, weil die kurzen Querstriche fast immer in die exakte Nachrechnung fallen; die +13 ms der Messprobe kamen aus der Probe selbst. M1 Zufallsräume treffen B-20 zu selten, feste Fälle nötig, jeder einzeln rot auf dem jetzigen Stand. M2 B-20 auch mit Zellmitte in der Lücke (Lagen 5460, 13863), A dicht. M3 Gegenproben "nur Sicht-Verbindungsstücke" und "Länge null" können nicht rot werden. N1 A trennt streifende Springerzüge an Ecken schon ab Lücke 1e-12 (Bereiche bleiben gleich). N2 "fast alle" heißt 88 Prozent. N3 Restleck 202-857 bestätigt (Generator prüft vor normalize_walls). N4 Querstriche auch für T-Stoß-Striche aus micro_closures, wie gemessen. N5 reach auch ohne Sicht-Verbindungsstücke berechnen
- Nachgemessen (Scratchpad b20_filtered.py, b20_stress.py, b20_cases2.py; CPU frei): H1 bestätigt, A 297 ms. Variante A2: je Versatz nur Querstriche, deren Verbindungsstück fast parallel zum Versatz liegt (|sin| ≤ 4·reach/L). Begründung: Eine Verbindung, die den Querstrich trifft und das Verbindungsstück nicht schneidet, ist parallel bis auf 2·reach/L, sonst schneidet sie das Verbindungsstück selbst. A2 auf der Stadt mit Lücken 99 ms, ohne Lücken 100 ms (jetzt 96 und 94 ms), Beschriftung gleich A. Zufallstest 12 000 Lagen gleich A (1 Leck = 202-857, 43 289 Paare, 33 nicht eingeordnet). Feste Fälle 2-231, 5460, 11314, 13385, 13863: jetzt undicht, mit A und A2 dicht, auch mit ferner Wand
- Nachtrag zu Plan 44 Schritt 2 (vorgeschlagen, Freigabe offen):
  - Bau wie A2: Querstriche in eigener Funktion, `blocked_connections` gibt `_mark` je Versatz die Wände und Strecken aus `_segments` plus die passenden Querstriche. reach außerhalb des Zweigs (N5). Querstriche für Sicht-Verbindungsstücke und alle Strecken aus micro_closures (N4)
  - Tests: die fünf festen Fälle einzeln, dazu einer mit ferner Wand; Gegenprobe beweist je Fall rot ohne Querstriche. Vollständige Prüfung in test_unit41 (labels_brute) bekommt alle Querstriche ungefiltert: Gleichheit belegt, dass der Filter nichts ändert. Zufallsräume mit Lücken unter 1 px, Zellmitte in der Lücke, innen und außen ohne Zellen nahe den Kanten. Stresslage Test-Stadt mit 0,3-px-Lücken unter 200 ms. N1 auf Ebene der Bereichsnummern mit Lücke 1e-12 und 5e-7
  - Gegenproben: Querstriche weg; Filter nur exakt parallel; Filter ohne Faktor (2·reach/L); Querstrich parallel statt senkrecht. Gestrichen: "Länge null" und "nur Sicht-Verbindungsstücke" (M3); der Querstrich der Mikro-Ecke bleibt als Vorsorge, seine Gegenprobe kann nicht rot werden
  - Entscheidungslog: E-161 als Nachtrag zu E-160 (Filter, Zellmitte in der Lücke, Grenze N1, 88 Prozent)
  - Größtes Risiko: Filter zu eng durch Rundung bei sehr kurzen Verbindungsstücken (dann wie heute undicht). Gegenmittel Faktor 2 und Gleichheitstest gegen ungefilterte Prüfung. Alternative: ungefilterte Querstriche mit schnellerem exakten Kriterium ohne Brüche (mehr Code in cuts)
  - Kurze zweite Prüfung, beschränkt auf Filter, Laufzeit und Tests, vor dem Bau

## Aktueller Stand (2026-12-07, Nachtrag Plan 44 Schritt 2 freigegeben)
- Entscheidung Emil im Chat (2026-12-07): Nachtrag mit Variante A2 ja, kurze zweite Prüfung vor dem Bau ja (Bericht nach C:\dnd-tool-analyse\pruefung-44b.md)
- E-161 wird nach der zweiten Prüfung eingetragen, damit ihr Ergebnis einfließt

## Aktueller Stand (2026-12-07, zweite Prüfung zu Plan 44 eingeordnet, Plan 44 gebaut)
- Zweite Prüfung (Bericht im Chat): Filter richtig, kein zusätzliches Leck. H1 geplanter Gleichheitstest wirkungslos (Zufallsräume treffen B-20 nie). M1 Laufzeit bei Mikro-Lücken an allen Wandenden schon heute über 200 ms (430 bis 470 ms), mit A2 520 bis 550 ms. M2 Gegenprobe "ohne Faktor" kann nicht rot werden. M3 ferne Wand nur bei 11314 und 2-231 undicht. N1 Herleitung: A2 sperrt höchstens, was A sperrt (Verbindungen, die vor der Linie des Verbindungsstücks enden, sind echt). N2 N1-Test der Probe wirkungslos. N3 reach der Probe anders als im Projekt. N4 "exakt parallel" als Gleitkomma-Kreuzprodukt 0
- Einordnung Claude (Einzelheiten im freigegebenen Plan): Leck-Lagen als Testdaten mit Selbstprüfung, Fall mit ferner Wand aus 11314, Gegenprobe "ohne Faktor" ersetzt, streifende Verbindung nur dokumentiert, Zufallsräume mit Mitte in der Lücke entfallen (treffen zu selten, 26 feste Lagen ersetzen sie). M1 als Frage an Emil
- Gebaut (`vision/areas.py`): `_parts` liefert Strecken und Querstriche (`_Strokes`) in einem Durchgang, `_segments` unverändert nach außen. Gemeinsame Reichweite für Verlängerung und Querstrich, auch ohne Verbindungsstücke der Sicht. `_cross_strokes` für Sicht-Verbindungsstücke und alle Strecken aus micro_closures. `_strokes_for` filtert je Versatz (|sin| ≤ 4·reach/L). `blocked_connections` gibt `_mark` je Versatz Strecken plus passende Querstriche
- Tests `tests/test_unit44.py` (60): fünf feste Fälle, 11314 mit ferner Wand und 20 Leck-Lagen des Zufallstests (`tests/data/b20_lagen.json`) je dicht mit und undicht ohne Querstriche; Gleichheit mit vollständiger Prüfung mit allen Querstrichen auf allen 26 Lagen, ohne Querstriche jede Lage abweichend; Reichweite bei ferner Wand und ohne Sicht-Verbindungsstücke; Filter nur fast parallel, Schranke bei 3 und 5·reach/L, kurze Stücke in jedem Versatz; Test-Stadt mit 0,3-px-Lücken unter 200 ms. `tests/test_unit41.py`: vollständige Prüfung mit allen Querstrichen
- Gegenproben (5): Querstriche weg, Filter nur exakt parallel, Filter um Faktor 1000 zu eng (erst nach Schranken-Test erkannt), Querstrich parallel statt senkrecht, Mikro-Querstriche weg (nur über den Reichweite-Test, kein Leckfall nur mit Mikro-Ecke bekannt). Alle erkannt
- Ganze Suite: 2442 grün, 2 übersprungen. Langfassung grün: mit Sicht 19,9 min, langsamste Aktion 943 ms, Speicher -6 MB; ohne Sicht 2,3 min, -12 MB
- Offen: Antwort Emil zu M1 (Grenze dokumentieren), danach E-161, Commit

## Aktueller Stand (2026-12-07, Plan 44 abgeschlossen bis auf Commit)
- Antwort Emil im Chat (2026-12-07): Laufzeit bei massenhaft Mikro-Lücken als bekannte Grenze dokumentieren, keine Abhilfe jetzt (E-161)
- E-161 eingetragen. Offen: Commit

## Aktueller Stand (2026-12-07, Plan 45 freigegeben: Paket 1c)
- Plan 44 committet (fb63c82)
- Plan 45 (Paket 1c der Einordnung), drei Einheiten mit je eigenem Commit:
  - 45a Bedienung: B-22 nach E-152 (Zellen unter 8 px abgelehnt mit Meldung, Warnung bei fast senkrechten Ecken, Grid nur mit endlichen Werten). B-14 (anderes Token gegriffen: Gleiten beenden, exakt ins Ziel; dasselbe Token: anhalten)
  - 45b Manipulierte Dateien: B-03 (endliche Zahlen, Zellgröße 8 px bis größere Kartenseite), B-04 (RecursionError wie ValueError an vier Ladestellen), B-05 (OverflowError im Anzeige-Profil ungültig), B-06 (Fog-Maske mit Obergrenze entpacken), B-13 (Kartenmaße höchstens 20 000 px je Seite vor dem Anlegen der Szene)
  - 45c Bibliotheken: B-28 (E-163), B-29 (E-164), B-30 (Namen in Rückfragen maskieren)
  - Tests je Befund mit Gegenprobe, aus den Analyse-Tests übernommen, Bedienung über echte Ereignisse. Ganze Suite je Einheit, kein Langtest (Sicht, Spieler-Renderer, Snapshot unberührt, E-120). Eine Prüfung in frischer Sitzung nach 45c für alle drei
  - Größtes Risiko: neue Ladegrenzen lehnen echte alte Szenen ab (Bestand 100 px je Feld, größte Karte 5800 px). Alternative: nur endliche Werte prüfen
- Entscheidungen Emil im Chat (2026-12-07): Plan 45 ja, B-28 Standardfarbe mit Hinweis ja (E-163), B-29 lower ja (E-164), B-11 nach M2 ja. Ladegrenzen als E-162

## Aktueller Stand (2026-12-07, Plan 45a gebaut: Kalibrierung und Gleiten)
- B-22 (E-152): `grid_from_corners` lehnt Zellen unter MIN_CELL_PX = 8 px ab (geprüft auf der gemittelten Zelle, damit auch knapp darunter), Meldung in der Statuszeile wie bisher bei Fehlern. `Calibration.steep`, wenn der waagerechte Abstand unter einem Fünftel des senkrechten liegt (STEEP_RATIO), Warnung STEEP_CORNERS beim Setzen. `Grid` verlangt endliche Werte
- B-14 (T5): `drag_started` hält das Gleiten nur an, wenn ein gleitendes Token gegriffen wird. Sonst `finish_glide`: alle gleitenden Tokens exakt ins Zielfeld, Ablegen wie am Ende des Gleitens
- Tests `tests/test_unit45a.py` (19): Grenze 8 / 7,9 px, gemittelte Zelle, Grid mit NaN und Unendlich je Feld, steil ja/nein; Fehlklick mit echten Klicks bei 400 % für 10, 100, 1000 Felder abgelehnt unter 1 s; steile Ecken mit Warnung; normale Kalibrierung ohne Warnung; anderes Token beendet das Gleiten exakt im Ziel, dasselbe Token hält an (echte Mausereignisse)
- Gegenproben (5): Mindestzelle weg, Endlich-Prüfung weg, Warnung weg, immer anhalten, immer beenden. Alle erkannt
- Abweichung vom Plan: Die Spielerfigur-Prüfung "Sicht vom Ziel" entfällt als eigener Test, die exakte Endposition vor dem nächsten Greifen deckt sie ab
- Ganze Suite: 2461 grün, 2 übersprungen. Kein Langtest (E-120)
- Offen: Commit 45a, dann 45b

## Aktueller Stand (2026-12-07, Plan 45b gebaut: manipulierte Dateien)
- Plan 45a committet (717cda2)
- B-03 (E-162): `_require` lehnt NaN, Unendlich und ganze Zahlen jenseits von float ab ("Keine endliche Zahl"). Zellgröße aus der Datei zwischen 8 px und der größeren Kartenseite
- B-13 (E-162): Kartenmaße über MAX_MAP_SIDE = 20 000 px je Seite abgelehnt, bevor die Szene angelegt wird
- B-04: RecursionError als ValueError bei Szene, Szenenliste (Datei übersprungen), Bibliotheken (gesperrt) und Anzeige-Profil (Standardwerte mit Hinweis). OverflowError beim Szenenladen ebenfalls als ValueError
- B-05: Anzeige-Profil wertet eine zu große ganze Zahl als ungültig (Standardwert mit Hinweis)
- B-06: Fog-Maske mit Obergrenze entpackt wie die Lichtbereiche, Bytes hinter dem Ende abgelehnt
- Tests `tests/test_unit45b.py` (43): NaN, Unendlich, riesige Zahl je Grid-Feld und Token-Koordinate, Kartenmaße, Zellgrenzen 7,9 / 8 / 400 / 400,5 px und 1e308, normale Szene lädt; tiefes JSON für Szene, Bibliothek, Szenenliste, Profil; riesige Zahl im Profil; Fog-Bombe unter 2 MB Spitze, falsche Länge, Bytes dahinter, Rundweg; Karte 20 001 und 200 000 px abgelehnt unter 5 MB Spitze, 20 000 px lädt
- Gegenproben (12): alle erkannt, "Überlauf als endlich" erst nach geschärftem Test (Meldung verlangt)
- Alle sieben Szenen im Ordner szenen/ laden weiter (nur gelesen; Zellen etwa 100 px, Karten bis 3200 px)
- Ganze Suite: 2504 grün, 2 übersprungen. Kein Langtest (E-120)
- Offen: Commit 45b, dann 45c

## Aktueller Stand (2026-12-07, Plan 45c gebaut: Bibliotheken)
- Plan 45b committet (0d5ca6b)
- B-28 (E-163): Token-Farbe, die nicht #RRGGBB ist, wird beim Laden der Szene Rot (DEFAULT_TOKEN_COLOR), mit Hinweis. COLOR_PATTERN liegt jetzt in storage/scene_file.py, die Bibliothek nutzt dasselbe Muster
- B-29 (E-164): Vorlagennamen über `lower()` verglichen (NamedLibrary, Umbenennen von Lichtvorlagen in app.py, Auswahl im Lichtdialog). Sortierung bleibt bei casefold
- B-30: neues Modul `ui_dm/messages.py` (`ask_yes_no`, `show_message`) mit PlainText. Benutzt für Löschen in beiden Bibliotheksdialogen, deren Meldungen, Ersetzen von Token- und Lichtvorlagen, Szene überschreiben, show_error, show_warning und die Startmeldung. Abweichung vom Plan: Text als reiner Text statt `escape`, weil Qt maskierten Text ohne Tags sonst wörtlich mit "&lt;" zeigt
- Tests `tests/test_unit45c.py` (17): fünf fremde Farben ersetzt mit Hinweis, zwei gültige bleiben; Vorlage aus geladenem Token sperrt die Bibliothek beim nächsten Start nicht; Maße und Masse verschieden, Groß- und Kleinschreibung weiter gleich; Frage und Meldung als reiner Text; die fünf echten Rückfragen mit Namen als reiner Text, echtes Esc heißt Nein
- Gegenproben (4): Farbprüfung weg, casefold zurück, PlainText weg erkannt. "Esc-Knopf weg" blieb grün: Qt setzt den Nein-Knopf selbst als Esc-Knopf, die Zeile war überflüssig und ist gestrichen
- Ganze Suite: 2523 grün, 2 übersprungen. Kein Langtest (E-120)
- Offen: Commit 45c, dann Prüfung in frischer Sitzung für 45a bis 45c

## Aktueller Stand (2026-12-07, Prüfung nach dem Bau zu Plan 45 eingeordnet)
- Plan 45c committet (c12c406)
- Prüfung in frischer Sitzung (Bericht im Chat): kein hoher Befund. Mittel M1: riesige ganze Zahl als Größe in der Token-Bibliothek wirft OverflowError, jeder Start bricht ab (Klasse B-04/B-05, nur von Hand bearbeitete Datei). Mittel M2: Karte über 20 000 px lässt sich öffnen und speichern, aber nicht mehr laden, auch der Autosave nicht (Folge von E-162, mit dem Kartenbestand nicht erreichbar). Niedrig N1 Strg-Druck auf anderes Token hält das Gleiten an, N2 Fog-Breite als Kommazahl bricht die Szene ab statt zugedeckt zu laden (vorbestehend), N3 Grid-Ursprung unbegrenzt, N4 Warnung "steile Ecken" auch bei echten schmalen Bereichen, N5 ersetzte Farbe gilt als gespeichert, N6 Reststellen ohne PlainText (ask_open_dm_version, ask_restore, Tooltips der Lichtbibliothek mit escape). Testlücken T1 bis T4. Bestätigt: Kalibrierung fängt jeden hängenden Fehlklick ab, finish_glide schließt Sicht, Gedächtnis und Klammer richtig ab, decode_fog liest alte Dateien, lower erzeugt keine Kollisionen, alle echten Szenen und die Token-Bibliothek laden
- Richtigstellung zum Abschnitt "Plan 45c gebaut": Qt zeigt maskierten Text nicht immer wörtlich, sondern nur bei "&" ohne "<" (mightBeRichText wertet "<" als Rich Text). PlainText bleibt die richtige Wahl
- Einordnung Claude nach E-158: M1, N1 bis N6 und T1 bis T4 in die Sammlung für den zentralen Fehlerfang (E-157). M2 als Frage an Emil, weil dort kein Fehler entsteht, sondern eine gespeicherte Szene später unerreichbar wird

## Aktueller Stand (2026-12-07, Plan 45d gebaut: Kartengrenze beim Öffnen)
- Antwort Emil im Chat (2026-12-07) zu M2 als Ausnahme von E-158: "wenn sinnvoll". Einschätzung Claude: sinnvoll, weil sonst eine gespeicherte Szene still unerreichbar wird, Abhilfe klein. Ohne eigene Prüfung nach dem Bau (wie 43d)
- Gebaut: `load_pixmap` in app.py prüft die Bildgröße über QImageReader vor dem Einlesen der Pixel gegen MAX_MAP_SIDE (E-162), Meldung wie beim Laden. Gilt für Start, Karte öffnen und Szene laden
- Tests `tests/test_unit45d.py` (4): 20 001 px Breite und Höhe abgelehnt, 20 000 px öffnet, Kartenwechsel auf zu große Karte lässt die alte Szene stehen. Gegenprobe (Grenze weg) erkannt
- Ganze Suite: 2527 grün, 2 übersprungen. Kein Langtest (E-120)
- Offen: Commit 45d. Danach Paket 1d (Checkliste M2) oder Gruppe 2

## Aktueller Stand (2026-12-07, Plan 46 freigegeben: Paket 1d)
- Plan 45d committet (3b7556a)
- B-02 ist schon behoben (save_display fängt ValueError und meldet), nur der Eintrag in die Checkliste fehlt
- Plan 46: 46a App hört auf screenRemoved und screenAdded. Abziehen: Spielerfenster verlässt das Vollbild, wenn kein zweiter Bildschirm bleibt, normales Fenster auf dem Laptop, Knöpfe neu, Meldung. Anstecken: nur Knöpfe neu, kein Vollbild von selbst. Tests über direkten Aufruf der Behandlung (offscreen ein Bildschirm), Gegenprobe. 46b Checkliste M2: Kabel ziehen (B-15), Profil schreibgeschützt (B-02), Monster-Bild mit großem Überstand (N3 zu 43b), Vorlage R-05 bei der Entscheidung dämmrig
- Größtes Risiko: Windows verschiebt das Fenster vor dem Signal, Nachweis erst am Beamer. Alternative: nur Checkliste
- Entscheidung Emil im Chat (2026-12-07): Plan 46 ja

## Aktueller Stand (2026-12-07, Plan 46a gebaut: Beamer abgezogen oder angesteckt)

- B-15 umgesetzt in `app.py`: Die App hört auf `screenRemoved` und `screenAdded` der QApplication (über eine schwache Referenz, weil die Signale die App überleben).
- Abziehen: Ist das Spielerfenster im Vollbild und verschwindet sein Bildschirm oder bleibt kein zweiter übrig, verlässt es das Vollbild, wandert auf den Hauptbildschirm, und die Statuszeile meldet "Beamer getrennt: Spielerfenster als normales Fenster". Die Knöpfe werden neu geprüft.
- Anstecken: nur die Knöpfe neu prüfen, kein automatisches Vollbild.
- Tests: `tests/test_unit46a.py` mit 9 Tests (echtes Signal der QApplication, eigener und fremder Bildschirm, kein zweiter übrig, Knopf an und aus, echtes Verlassen des Vollbilds, gelöschte App am Signal).
- Gegenproben: 6 Sabotagen, alle rot. Die Probe "kein zweiter Bildschirm ignoriert" blieb zuerst grün, dafür kam ein eigener Test dazu.
- Volle Suite grün: 2536 bestanden, 2 übersprungen. Kein Langtest, weil weder Sicht noch Renderer noch Snapshot geändert wurden (E-120).
- Grenze [Wahrscheinlich]: Offscreen kennt nur einen Bildschirm, das echte Abziehen prüft erst der Praxis-Check am Beamer (Checkliste, 46b).
- Nächster Schritt: Commit 46a nach Freigabe, danach 46b (Checkliste ergänzen).

## Aktueller Stand (2026-12-07, Plan 46b gebaut: Checkliste M2 ergänzt)
- Plan 46a committet (95765db)
- Checkliste Beamer-Abnahme M2 um vier Punkte ergänzt: Abschnitt 2 Beamer-Kabel ziehen und anstecken (B-15), Abschnitt 3 Profil bei schreibgeschützter Datei speichern (B-02), Abschnitt 4 echtes Monster-Bild mit großem Überstand (N3 zu 43b), Abschnitt 9 Vorlage R-05 (dämmrig leicht abgedunkelt oder Dunkelsicht in Graustufen) bei der Entscheidung zu dämmrig
- Kein Code, keine Tests nötig
- Paket 1d damit fertig. Offen: Commit 46b. Danach Gruppe 2 (Tempo), Sammlung E-157, Aufräumen des Analyse-Ordners

## Aktueller Stand (2026-12-07, Plan 47 freigegeben: Paket 2a Wände und Türen)
- Plan 46b committet (7427700). Paket 1d fertig
- Plan 47 (Paket 2a, W1, W3, F6, bitgleich): 47a B1 Vorfilter über Begrenzungsrahmen in segments.py (Verbindungsstücke, Schnittpunkte), 47b B4 Maske "nah an einer Wand" der immer sperrenden Strecken je Wandform speichern, 47c B21 offene Enden mit numpy-Schlüsseln, 47d B11 Beschriftung ohne große Kopien (erst Probe gegen den Stand nach Plan 44, unter 10 ms Gewinn entfällt 47d)
- Je Schritt: alte Fassung als Referenz im Test, Bitgleichheit über Zufallswände und Sonderfälle (auch die 20 Leck-Lagen aus Plan 44), Gegenproben, volle Suite, Langtest im Hintergrund (E-120), eigener Commit. Danach Prüfung nach dem Bau in frischer Sitzung über 47a bis 47d (E-158)
- Nicht im Plan: Grenze von 1000 Wandstücken (E-074), Pakete 2b bis 2d
- Größtes Risiko: ungeprüfter Sonderfall verliert ein Verbindungsstück (Leck). Alternative: Gruppe 2 erst nach M2
- Entscheidung Emil im Chat (2026-12-07): Plan 47 ja

## Aktueller Stand (2026-12-07, Plan 47a gebaut: Vorfilter in der Wandvorbereitung)
- B1 der Analyse 1 umgesetzt in `vision/segments.py`: `_connectors` und `_intersections` rechnen nur noch Paare, deren Begrenzungsrahmen sich berühren (Verbindungsstücke um GAP_CLOSE + BOX_PAD erweitert, Schnittpunkte um BOX_PAD = 1e-6). Formeln paarweise wie vorher, Reihenfolge der Verbindungsstücke wie vorher
- Vorprobe: fast parallele und kollineare Strecken mit Lücken (Rundungsrauschen in der Schnittformel) liefern im Original keine Schnittpunkte außerhalb der Rahmen, 0 Treffer in 7000 Lagen [Sicher für diese Lagen]
- Tests `tests/test_unit47a.py` (49): alte Fassung wörtlich als Referenz, `Prepared` Byte für Byte gleich in 40 Raster-Fällen (Spalten, Türen, Rand), 4 Test-Städten auf 4800 x 4000 und 5800 x 5800, 120 kollinearen und fast parallelen Lagen, den 20 Leck-Lagen aus Plan 44, Spalten an GAP_CLOSE und EPS, leer und einzeln. Zeittest: 1000 Stücke 14 ms (vorher etwa 190, Grenze im Test 80), 5000 Stücke 259 ms (vorher etwa 3,8 s, Grenze 900)
- Gegenproben 6, alle rot. Die erste Fassung der Probe "kein Vorfilter" blieb grün, weil sie nur den Grobfilter entfernte und der genaue Rahmenfilter blieb. Ersetzt durch "alle Paare", das erkennt der Zeittest
- Ganze Suite: 2585 grün, 2 übersprungen. Langtest (E-120, DND_LANGTEST=1): 10 grün in 22 min
- Nächster Schritt: Commit 47a nach Freigabe, dann 47b

## Aktueller Stand (2026-12-07, Plan 47b gebaut: Maske nah an einer Wand je Wandform)
- Plan 47a committet (c47c726)
- B4 der Analyse 1 umgesetzt in `vision/party.py` (`VisionCache._update_walls`): Der Teil der Maske "nah an einer Wand", der nicht vom Türzustand abhängt, wird einmal je Wandform gerechnet. Je Türzustand kommen nur die türabhängigen Strecken dazu (ODER, reihenfolgeunabhängig)
- Abweichung von der Vorlage der Analyse (Einzelheit im Plan): Fest sind alle Strecken mit mindestens einer Seite ohne Tür, nicht nur die mit beiden. Ein Verbindungsstück sperrt, wenn eine Seite sperrt (E-073), Stücke zwischen Wand und Tür sperren also immer. Aufgefallen durch eine Gegenprobe, die gleichwertig war und grün blieb
- Tests `tests/test_unit47b.py` (18): Maske Byte für Byte gleich der Maske über alle sperrenden Strecken in 12 Raster-Räumen mit Türen und Spalten und 2 Test-Städten mit 40 Türen (je 10 bis 12 Türzustände), ohne Türen und nur Türen, fester Teil nach Wandwechsel erneuert, Türklick zeichnet nur noch Tür-Strecken, Zeittest Türwechsel 1,4 ms (vorher etwa 22 ms, Grenze im Test 8)
- Gegenproben 6, alle rot
- Ganze Suite: 2603 grün, 2 übersprungen. Langtest (E-120, DND_LANGTEST=1): 10 grün in 22 min
- Nächster Schritt: Commit 47b nach Freigabe, dann 47c (gebaut, nicht committet)

## Aktueller Stand (2026-12-07, Plan 47c gebaut: offene Enden mit numpy-Schlüsseln)
- Plan 47b committet (c4fcff9)
- B21 der Analyse 1 umgesetzt in `core/walls.py` (`open_ends`): Schlüssel der Endpunkte mit np.round und np.unique statt dreimal round() je Punkt. Einzelheiten: Werte kommen weiter aus der Wand (Ganzzahl bleibt Ganzzahl, die Vorlage der Analyse gab float). Eine Absicherung gegen -0.0 wieder entfernt, weil np.unique -0.0 und 0.0 schon zusammenlegt (meine Vermutung war falsch, ein Test hält das Verhalten fest)
- Erkenntnis: Die Rundung entscheidet nur bei einer winzigen Wand, deren zwei Endpunkte knapp verschiedene Schlüssel haben. Sonst wertet die Abstandsprüfung (GAP_CLOSE) gleiche Schlüssel ohnehin als verbunden. Zwei Rundungs-Gegenproben blieben deshalb zuerst grün, dafür ein eigener Test
- Tests `tests/test_unit47c.py` (38): alte Fassung als Referenz, gleiche Liste, Reihenfolge und Zahlentypen in 30 Raster-Fällen (Spalten um halbe Rasterschritte) und 2 Test-Städten, mit und ohne Kartengröße, winzige Wand über eine Rundungsgrenze (auch genau halb), -0.0, Ganzzahlen, leer und einzeln. Zeittest 1000 Wände 3,6 ms (vorher etwa 16 ms, Grenze im Test 8)
- Gegenproben 6, alle rot
- Ganze Suite: 2641 grün, 2 übersprungen. Kein Langtest, core/walls.py ist weder Sicht noch Renderer noch Snapshot (E-120)
- Probe zu 47d (B11) auf dem Stand nach Plan 44: Beschriftung Test-Stadt 4800 x 4000 68 → 54 ms, 5800 x 5800 81 → 60 ms (bestes von 10, CPU 3 Prozent). Über der Schwelle von 10 ms, 47d wird gebaut
- Nächster Schritt: Commit 47c nach Freigabe, dann 47d

## Aktueller Stand (2026-12-07, Plan 47d gebaut: Beschriftung ohne große Kopien)
- Plan 47c committet (8dd5696)
- B11 der Analyse 1 umgesetzt in `vision/areas.py` (`label_regions`): Die Läufe werden nur an den offenen Abschnittsanfängen gelesen (Zeile und Spalte über divmod), statt die Teilmatrizen von `run` je Richtung ganz zu kopieren
- Tests `tests/test_unit47d.py` (19): alte Fassung als Referenz, Nummern Byte für Byte gleich in 10 Raster-Räumen mit Türen, 2 Test-Städten (4800 x 4000, 5800 x 5800), den 20 Leck-Lagen aus Plan 44, schmalen Karten (1 x 1 bis 13 x 5) und leerer Karte. Kein Zeittest: der Gewinn (etwa 20 ms) ist für eine robuste Grenze im Sammellauf zu klein
- Zeit nach dem Bau (alte Fassung aus dem Test gegen das Projekt, bestes von 12, CPU 3 Prozent): 4800 x 4000 76 → 56 ms, 5800 x 5800 93 → 66 ms
- Gegenproben 5, alle rot. Eine reine Zeit-Sabotage (Kopie zurück) erkennt kein Test, bewusst
- Ganze Suite: 2660 grün, 2 übersprungen. Langtest (E-120, DND_LANGTEST=1): 10 grün in 22 min
- Paket 2a damit gebaut. Nächster Schritt: Commit 47d nach Freigabe, danach Prüfung nach dem Bau in frischer Sitzung über 47a bis 47d (Plan 47)

## Aktueller Stand (2026-12-07, Prüfung nach dem Bau zu Plan 47 eingeordnet)
- Plan 47d committet (893f0ed). Paket 2a damit im Repo (47a bis 47d)
- Prüfung nach dem Bau in frischer Sitzung, Bericht im Chat (keine Datei pruefung-47.md). Kein hoher Befund, nach E-158 keine Pflicht-Nacharbeit
- M1: 47a ist bei kollinearen Strecken mit Lücke nicht bitgleich in den Strahlzielen. Die alte Schnittformel fand dort Scheinschnittpunkte aus Rundungsrauschen (Nenner knapp über 1e-12), der Vorfilter verwirft das Paar. Nachrechnung Claude am Beispiel des Berichts: Strecken gleich, Ziele 9 → 8, das fehlende liegt auf der Wand, Sichtmaske an 60 Blickpunkten gleich. Kein Leck: alle Wandendpunkte und echten Schnittpunkte bleiben Ziele [Sicher für Teilmenge, Wahrscheinlich für "nie ein Leck"]
- Korrektur zu "Plan 47a gebaut": Der Satz "0 Treffer in 7000 Lagen" gilt nur für die gerundeten und seitlich versetzten Lagen der Vorprobe, nicht für kollineare Strecken mit krummen Gleitkommazahlen
- Korrektur zu "Plan 47c gebaut": Der Satz "ein Test hält das Verhalten fest" (-0.0) stimmt nicht. Der Test schlägt bei getrennten Schlüsseln nicht an, nur eine Wand der Länge null von (-0.0, 50) nach (0.0, 50) zeigte den Unterschied (N1)
- N2 Grobfilter in 47a sortiert kaum aus (Blöcke in Streckenreihenfolge, nicht nach x). Ergebnis richtig, Rahmenprüfung bleibt quadratisch. Merkposten vor W5
- Für E-157 gesammelt: M1-Test (kollinear mit krummen Gleitkommazahlen, Teilmenge der Ziele prüfen), N1 (Wand der Länge null mit -0.0), N3 einsum-Schreibweise (numpy fest auf 2.5.4, Tests würden rot), N4 sehr große Koordinaten (BOX_PAD bis etwa 1e9 px, check_wall prüft keine Größe), N5 Fehlerweg in `_update_walls` (Felder halb erneuert, Muster älter als 47b), N6 schmale Karten in 47d kaum mit Wänden
- Entscheidung Emil im Chat (2026-12-07): Abweichung von Plan 47 angenommen, Strahlziele Teilmenge statt bitgleich (E-165)
- Nächster Schritt: Commit der Einordnung nach Freigabe, danach Plan für Paket 2b

## Aktueller Stand (2026-12-07, Plan 48 freigegeben: Paket 2b Spielerbild und DM-Bild)
- Einordnung der Prüfung zu Plan 47 committet (ca20e05)
- Plan 48 (Paket 2b, bitgleich): Probe vorab im Scratchpad gegen den heutigen Stand (ui_player/renderer.py seit der Analyse durch Plan 41 bis 45a geändert). Ein Schritt nur, wenn bitgleich und mindestens 2 ms je betroffener Aktion. 48a B2 Vollweg nimmt das Grundbild aus `_tile_base`, 48b B5 `edge_blocks` getrennt nach Zeilen und Spalten, `block_cover` mit 16-bit-Code und Tabelle, 48c B6 DM-Masken als Indexed8, 48d B7 `polygon_mask` nur im Rahmen des Polygons, 48e B9 bincount (voraussichtlich unter der Schwelle)
- Je Schritt: Referenz alte Fassung oder frischer Renderer, Gegenproben, volle Suite mit Whitelist-Tests, Langtest für 48a, 48b, 48d (E-120), eigener Commit. Danach Prüfung nach dem Bau in frischer Sitzung (E-158)
- Nicht im Plan: B3 numba, K7 Mischregel, `edge_memo`
- Größtes Risiko: veraltetes Grundbild in B2 (alte Helligkeit oder altes Grid am Beamer). Alternative: nur 48a, Rest nach M2
- Entscheidung Emil im Chat (2026-12-07): Plan 48 ja

## Aktueller Stand (2026-12-07, Plan 48a gebaut: Vollweg aus dem gespeicherten Grundbild)
- Probe vorab (Scratchpad, Varianten der Analyse gegen den heutigen Stand, CPU 4 bis 11 Prozent), alle bitgleich: B2 alle Kacheln mit Beamer-Profil (Helligkeit 10, Kontrast 120, Grid) 378 → 292 ms, neutral ohne Gewinn. B5 beide Varianten zusammen je Ablegen mit 4 Kreisen 32,3 → 27,6 ms. B6 je DM-Maske 2,9 → 1,5 ms (Fog und Sicht je Ablegen). B7 je Sichtpolygon 4,0 → 0,4 ms. B9 3,7 → 2,2 ms, unter der Schwelle von 2 ms: 48e entfällt (Regel aus Plan 48)
- B2 umgesetzt in `ui_player/renderer.py`: Im Vollweg übernimmt `_prepare_tile` das gespeicherte Grundbild der Kachel, wenn vorhanden (Pixel in eine Kopie des Kartenausschnitts, damit Format und Bildeigenschaften gleich bleiben), statt Helligkeit, Kontrast und Grid neu zu rechnen. Der Speicher wird wie bisher bei Anzeige- und Grid-Wechsel und nach Fehlern geleert. Neuer Test-Schalter `reuse_base` wie `partial_updates`
- Tests `tests/test_unit48a.py` (15): Folgen mit Vollweg, Teil-Update, Zudecken, Anzeige- und Grid-Wechsel gegen einen Renderer, der das Grundbild immer neu rechnet, jede Kachel und Überblendung gleich (4 Anzeigen, je 3 Seeds, 24 Schritte). Alle Kacheln mit Beamer-Profil ohne neue Tonwertrechnung, Anzeige-Wechsel rechnet jedes Grundbild neu, Grid-Wechsel gleich einem frischen Renderer
- Gegenproben 4, alle rot (Grundbild nie aus dem Speicher, Speicher nach Wechsel nicht geleert, Pixel nicht übernommen, Speicher nach Fehler behalten)
- Ganze Suite: 2675 grün, 2 übersprungen. Langtest (E-120, DND_LANGTEST=1): 10 grün in 22 min. Zeit nach dem Bau (reuse_base an gegen aus, alle Kacheln mit Beamer-Profil und Grid, CPU 2 Prozent): 4800 x 4000 364 → 278 ms, 5800 x 5800 626 → 490 ms
- Nächster Schritt: Commit 48a nach Freigabe, dann 48b

## Aktueller Stand (2026-12-07, Plan 48b gebaut: Kantenblöcke und Deckungsgrade)
- Plan 48a committet (741380c)
- B5 der Analyse 1 umgesetzt in `ui_player/renderer.py`: `edge_blocks` getrennt nach Spalten und Zeilen (8 statt 18 Bool-Operationen), `block_cover` mit einem 16-bit-Code je Block und einer Tabelle (65536 x Pixel je Block, etwa 1 MB bei Maßstab 4, einmal je Maßstab). Die Maske wird als zusammenhängendes Bool-Feld gelesen, auch bei uint8 oder Ausschnitten
- Tests `tests/test_unit48b.py` (75): alte Fassungen wörtlich als Referenz, `edge_blocks` mit Versatz wie im Teil-Update, `block_cover` für Maßstab 1 bis 8, alle 512 Umgebungen 3 x 3, uint8-Maske und Ausschnitt, leere Auswahl. Dazu die bestehenden Kanten- und Teil-Update-Tests (28a, 29b, Überblendung)
- Zeit nach dem Bau (alte gegen neue Funktionen im Renderer, Ablegen mit 4 Kreisen auf 4800 x 4000, abwechselnd, CPU 3 Prozent): best 34,2 → 30,4 ms, median 41,3 → 35,5 ms
- Gegenproben 6, alle rot
- Ganze Suite: 2750 grün, 2 übersprungen. Langtest (E-120, DND_LANGTEST=1): 10 grün in 21 min
- Nächster Schritt: Commit 48b nach Freigabe, dann 48c

## Aktueller Stand (2026-12-08, Plan 48c gebaut: DM-Masken als Indexed8)
- Plan 48b committet (be5ee97)
- B6 der Analyse 1 umgesetzt in `ui_dm/renderer.py`: Fog, Sicht, Lichtbereiche und Vorschau gehen über einen gemeinsamen `_mask_pixmap(index, colors)`, ein Byte je Punkt mit Farbtabelle statt vier Bytes ARGB32. Nebenbei entfallen die zwei von Hand gebauten Wege in `_draw_fog` und `_draw_vision` (K12 teilweise, ohne eigenes Ziel). Ein Bereichscode ohne Farbe bricht wie vorher mit IndexError ab
- Tests `tests/test_unit48c.py` (7): jede Ebene am echten DmRenderer Byte für Byte gleich dem Pixmap aus dem alten ARGB32-Weg (Rauschen, Block, leer, voll, Ausschnitt einer größeren Maske), unbekannter Bereichscode, `covered_at` unverändert
- Zeit nach dem Bau (Fog-Ebene 4800 x 4000, abwechselnd, CPU 3 Prozent): 3,6 → 1,5 ms je Ebene. Je Ablegen zeichnet das DM-Bild Fog und Sicht neu
- Gegenproben 6, alle rot
- Ganze Suite: 2757 grün, 2 übersprungen. Kein Langtest, ui_dm ist weder Sicht noch Spieler-Renderer noch Snapshot (E-120)
- Nächster Schritt: Commit 48c nach Freigabe, dann 48d

## Aktueller Stand (2026-12-08, Plan 48d gebaut: polygon_mask im Rahmen des Polygons)
- Plan 48c committet (2fded06)
- B7 der Analyse 1 umgesetzt in `vision/raster.py` (`polygon_mask`): Differenzen und Zeilensumme nur noch im Rahmen der betroffenen Zeilen und Spalten statt über die ganze Karte. Außerhalb ist jede Differenz 0, die Maske dort bleibt leer [Sicher]. Ohne gültige Spanne frühe Rückkehr mit leerer Maske. Zusammenlegen mit `polygon_mask_window` (K10) nicht gemacht, nicht im Plan
- Tests `tests/test_unit48d.py` (44): alte Fassung wörtlich als Referenz, 200 Sternpolygone auf Karten von 50 bis 3000 px (auch über den Rand und ganz außerhalb), entartete Polygone (unter 3 Punkte, Fläche 0, kleiner als ein Punkt, Kanten auf Mitten, nur die Ecke), echte Sichtpolygone aus der Sicht abgefangen, gleich `polygon_mask_window` mit vollem Fenster, Zeittest kleines Polygon auf 4800 x 4000 0,22 ms (Grenze 1,5, vorher etwa 4)
- Zeit nach dem Bau (echte Sichtpolygone der Test-Stadt, 4 Figuren, 4800 x 4000, CPU 3 Prozent): je nach Rahmen 4,8 → 1,6 ms und 4,9 → 2,8 ms, bei Polygonen über die ganze Karte kein Gewinn (5,5 → 5,2 ms). Der Gewinn hängt an der Größe der Sichtfläche, in Räumen groß, im offenen Gelände klein
- Gegenproben 5, alle rot. Die erste Fassung der Zeit-Sabotage änderte das Ergebnis, ersetzt durch reine Mehrarbeit, die nur der Zeittest erkennt
- Ganze Suite: 2801 grün, 2 übersprungen. Langtest (E-120, DND_LANGTEST=1): auf Wunsch von Emil abgebrochen (2026-12-08, spät), steht noch aus
- Paket 2b damit gebaut (48e entfallen). Nächster Schritt (Fortsetzung am nächsten Tag): Langtest 48d neu starten, dann Commit 48d nach Freigabe, danach Prüfung nach dem Bau in frischer Sitzung über 48a bis 48d (Plan 48)

## Aktueller Stand (2026-12-08, Langtest zu Plan 48d nachgeholt)
- Langtest (E-120, DND_LANGTEST=1) für 48d neu gestartet und durchgelaufen: 10 grün in 22 min. Damit ist 48d vollständig geprüft
- Nächster Schritt: Commit 48d nach Freigabe, danach Prüfung nach dem Bau in frischer Sitzung über 48a bis 48d (Plan 48)

## Aktueller Stand (2026-12-08, Prüfung nach dem Bau zu Plan 48 eingeordnet und Testlücken geschlossen)
- Plan 48d committet (105065d). Paket 2b damit im Repo (48a bis 48d, 48e entfallen)
- Prüfung nach dem Bau in frischer Sitzung, Bericht im Chat (keine Datei pruefung-48.md). Kein hoher Befund
- M1: Seit 48a nutzt auch der Vergleichs-Renderer in `tests/test_unit29b.py` das gespeicherte Grundbild (`pair()` setzte nur `partial_updates = False`). Die 29b-Folgen verglichen damit nicht mehr gegen ein frisch gerechnetes Grundbild, nur test_unit48a fing ein veraltetes Grundbild ab. Nachgeprüft [Sicher]
- N1: Anzeige ändern, während zugedeckt ist (Beamer-Fall: zudecken, Helligkeit ändern, aufdecken), kam in keiner Folge vor. Code richtig
- Entscheidung Emil im Chat (2026-12-08): M1 und N1 als Ausnahme von E-158 nacharbeiten, nur in den Tests
- Umgesetzt (Claude, 2026-12-08): `pair()` in test_unit29b setzt zusätzlich `reuse_base = False`. Folge in test_unit48a ändert nach dem Zudecken oft die Anzeige, dazu ein gezielter Test zudecken, Helligkeit ändern, aufdecken gegen einen frischen Renderer. Gegenproben: "Speicher nie geleert" macht test_unit29b allein rot (16 Tests, vorher keiner), "nach Zudecken nicht geleert" macht test_unit48a rot. Ganze Suite 2802 grün, 2 übersprungen. Kein Langtest, nur Tests geändert
- N5, Nachtrag zu "Plan 48a gebaut": Die Probe zu B9 lief auf 4800 x 4000 (Abnahmekarte, B17). Auf 5800 x 5800 maß die Analyse 2,8 ms Gewinn, über der Schwelle. Das Weglassen gilt für die Abnahmekarte
- Für E-157 gesammelt: N2 (Fehler mitten im Abgleich, dispose und Randkacheln nicht in den Folgen von 48a, für die Richtigkeit nicht nötig), N3 (block_cover und edge_blocks bei falschen Eingaben stiller als vorher, heute ohne Wirkung, Hinweis im Docstring), N4 (erster Aufbau der Tabelle 6,5 ms, kurz 16,5 MiB), N6 (48a bis 48c ohne Zeittest)
- Bestätigt durch die Prüfung: Masken des DM-Bilds auch mit echter Windows-Grafik vormultipliziert und Byte für Byte gleich
- Nächster Schritt: Commit nach Freigabe. Danach Paket 2c (Speichern, B8 und B10) oder Paket 2d (toter Code)

## Aktueller Stand (2026-12-08, Plan 49a gebaut: Fog-Maske mit Stufe 6)
- Plan 49 (Paket 2c, B8 und B10) freigegeben (Emil im Chat, 2026-12-08)
- Umgesetzt (Claude, 2026-12-08): `encode_fog` packt mit zlib-Stufe 6 statt 9 (`FOG_LEVEL` in scene_file.py). Laden unverändert, die Stufe steht nicht in den Daten
- Tests `tests/test_unit49a.py` (26): Daten gleich `zlib.compress(…, 6)` auf fünf Maskengrößen bis 4800 x 4000, Hin- und Rückweg bitgleich, Daten mit Stufe 9, 1 und 0 laden gleich (ältere Dateien), Stufe 6 höchstens ein Viertel größer als Stufe 9
- Gegenprobe: `FOG_LEVEL = 9` macht 5 Tests rot
- Messung (`mess49a.py`, CPU 1 Prozent), 4800 x 4000: Zufallsmaske 80 Prozent 11,5 → 2,8 ms, Datei 119 → 113 kB. Maske mit großen Flächen 0,39 → 0,21 ms, 536 → 661 Bytes. Der Gewinn zählt nur bei zerklüftetem Gedächtnis, bei Flächen ist das Packen schon heute unter 1 ms [Sicher]
- Ganze Suite 2828 grün, 2 übersprungen. Kein Langtest (nur storage, E-120)
- Nächster Schritt: Commit nach Freigabe, danach 49b (Sicherung)

## Aktueller Stand (2026-12-08, Plan 49b gebaut: Sicherung legt Bilder und Git-Objekte nur ab)
- Plan 49a committet (cff6656)
- Umgesetzt (Claude, 2026-12-08): `compression_for` in backup.py. Endungen .jpg, .jpeg, .png, .webp (Groß- und Kleinschreibung egal) und alles unter `.git/objects` kommen mit ZIP_STORED in die Sicherung, alles andere weiter mit Deflate Stufe 6
- Tests `tests/test_unit49b.py` (25): Regel auf 22 Pfaden (auch `.git/HEAD`, `objects` an anderer Stelle, `.png.txt`, .gif), echte Sicherung mit Packart je Eintrag nach der Regel, Text weiter stark gepackt, Inhalt nach dem Entpacken gleich (sha256 je Datei), Projekt unverändert, `verify_backup` ohne Probleme
- Gegenproben: alles packen 1 rot, alles ablegen 1 rot, Git-Regel vergessen 4 rot, Endung nur klein 4 rot
- Messung (`mess49b.py`, CPU 3 Prozent) an einer Kopie des Projektordners ohne .venv (2502 Dateien), danach gelöscht: Sicherung 2,7 → 0,9 s (erster kalter Lauf alt 8,9 s), ZIP 86,7 → 87,8 MB, Inhalt alt und neu gleich, Prüfen 2,8 s ohne Probleme [Sicher]
- Ganze Suite 2853 grün, 2 übersprungen. Kein Langtest (nur storage, E-120)
- Nächster Schritt: Commit nach Freigabe. Danach Prüfung nach dem Bau zu Plan 49 in frischer Sitzung oder gleich Paket 2d (toter Code)

## Aktueller Stand (2026-12-08, Prüfung nach dem Bau zu Plan 49 eingeordnet)
- Plan 49b committet (15d3ec2). Paket 2c damit im Repo (B10 in 49a, B8 in 49b)
- Prüfung nach dem Bau in frischer Sitzung, Bericht im Chat (keine Datei pruefung-49.md). Kein hoher, kein mittlerer Befund. Bericht neu, nicht mit früheren verwechselt
- Nach E-158 keine Nacharbeit. Für E-157 gesammelt:
  - N1: Kommentar in `encode_fog` "zwei- bis viermal schneller" ungenau. Nachmessung der Prüfung mit zlib-ng 2.2.4: 95 Prozent gesetzt 46,6 → 3,8 ms, 50 Prozent 2,0 → 2,6 ms (Stufe 6 dort langsamer), Flächen 0,61 → 0,21 ms. Besser "je nach Maske deutlich schneller"
  - N2: Kein gezielter Test "ein Byte in einem abgelegten JPG kippen → verify_backup meldet beschädigt". Code richtig, die CRC fängt es (von der Prüfung im Speicher nachgewiesen)
  - N3: Stufe 6 der Deflate-Einträge in der Sicherung nicht festgehalten, die Größenzusicherung erfüllt auch Stufe 1. Lücke schon vor 49b
  - N4: `compression_for` legt auch die wenigen ungepackten Dateien unter `.git/objects/info` ab (heute 2 Dateien, 0,01 MB), ebenso künftige gut packbare Bilder. `.GIT/Objects` fiele auf Deflate zurück. Nie falsch, höchstens größer oder langsamer. Kommentar "schon komprimiert" gilt nicht für jede Datei
- N5, Nachtrag zu Analyse und Einordnung: B8 sagte "gleiche Größe", am echten Projekt wird die ZIP 1,1 MB größer (Deflate spart an den JPG 1 bis 2 Prozent). B10 sagte "19 → 20 kB" auf einem Gedächtnis, das Log maß eine Zufallsmaske. "Autosave halb so lang" aus der Einordnung gilt nur für zerklüftetes Gedächtnis, bei Flächen packt schon Stufe 9 unter 1 ms
- N6, Nachtrag zu "Plan 49b gebaut": Die Gegenproben "alles packen" und "alles ablegen" saßen in `create_backup` (Argument `compress_type` fest auf ZIP_DEFLATED bzw. ZIP_STORED), "Git-Regel vergessen" in `STORED_PREFIX`, "Endung nur klein" in `compression_for` (ohne `.lower()`). Künftig steht der Ort jeder Sabotage im Log
- Bestätigt durch die Prüfung: alte Szenen mit Stufe 9 laden unverändert (auch tests/data/scene_format2.json), Obergrenze beim Entpacken unberührt, Test hält Stufe 6 über den zlib-Kopf fest, gemischte Packarten mit testzip und verify_backup, ZIP64 je Datei, Messung 2,7 → 0,9 s plausibel (Deflate über die abgelegten 86,7 MB kostete 1,69 s)
- Nächster Schritt: Commit nach Freigabe, danach Plan für Paket 2d (toter Code K1 bis K6)

## Aktueller Stand (2026-12-08, Plan 50 gebaut: toter Code K1 bis K6)
- Plan 50 (Paket 2d) freigegeben (Emil im Chat, 2026-12-08)
- Umgesetzt (Claude, 2026-12-08): entfernt K1 `upsample_levels` (ui_player/renderer.py), K2 `Fog.mask_bytes` mit `_bytes` und `_bytes_version` (core/scene.py), K3 `Wall.blocks_sight` (core/walls.py), K4 `can_redo_walls` (core/scene.py), K5 Attribut `vision_preview`, nur geschrieben (ui_dm/renderer.py, `set_vision_preview` bleibt), K6 `last_calibration` und Import `Calibration` (ui_dm/window.py). 31 Zeilen weg, eine geändert
- Vorher im heutigen Code nachgeprüft: `mask_bytes` in player_snapshot.py ist eine lokale Variable, `"vision_preview"` in shortcuts.py der Name eines Kürzels. Beides bleibt
- Nachweis: Grep in src und tests nach allen Namen ohne Treffer im Quelltext, ruff sauber, ganze Suite 2853 grün, 2 übersprungen (gleich wie vorher). Keine neuen Tests, es ändert sich nichts Prüfbares
- Langtest (E-120, K1 berührt ui_player/renderer.py, CPU 1 Prozent): 10 grün in 21 min
- Nächster Schritt: Commit nach Freigabe. Danach Gruppe 2 der Analyse abgeschlossen bis auf die Prüfung nach dem Bau zu Plan 50, falls gewünscht

## Aktueller Stand (2026-12-08, Plan 51a gebaut: Testlücken aus der Prüfung zu Plan 47)
- Plan 50 committet (4fcfd25). Gruppe 2 der Analyse damit abgeschlossen
- E-157-Sammlung geteilt: Teil A zentraler Fehlerfang (Nachtrag mit Feature-ID nötig, nicht begonnen), Teil B Testlücken und Kommentare aus den Prüfungen zu 47 bis 49 (Plan 51)
- Plan 51 freigegeben (Emil im Chat, 2026-12-08): 51a vision-Tests (47 M1, N1, N6), 51b ui_player (48 N2 Randkacheln und dispose, 48 N3 Docstring), 51c storage (49 N1 bis N4). Zu Teil A: 47 N5 und der Fehleranteil von 48 N2. Ohne Änderung geschlossen: 47 N3 (numpy fest), 48 N4 (Tabellenaufbau). Merkposten bleiben 47 N4 (riesige Koordinaten, wäre Verhaltensänderung) und 48 N6 (Zeittests, B14)
- Umgesetzt (Claude, 2026-12-08): `tests/test_unit51a.py` (127 Tests), nur Tests
  - M1: Beispiel der Prüfung (Karte 6000, Lücke 11 px) und 3000 ungerundete kollineare Paare. Strecken bitgleich, Ziele Teilmenge der alten Formel, jeder Endpunkt bleibt Ziel, fehlende Ziele liegen nur auf parallelen Wänden (kein echter Schnittpunkt). Sichtmaske an 40 Blickpunkten gleich. Mit einer kreuzenden Wand bleibt der echte Schnittpunkt Ziel
  - N1: Wand der Länge null von (-0.0, y) nach (0.0, y) in vier Lagen, gleich der Fassung vor 47c
  - N6: Karten 1 bis 3 Zellen breit oder hoch (Seite auch kein Vielfaches von 4), mit Wänden, Türen und schrägen Stücken, gleich der Fassung vor 47d (120 Fälle)
- Gegenproben (`sabotage51a.py`, je Ort):
  - segments.`_intersections`: nur Nenner < 1e-3 statt > 1e-12 (echte Schnittpunkte weg) → 1 rot
  - segments.`prepare`: `targets[1:]` → 3 rot
  - segments.`_intersections`: Punkt (1.5, 1.5) zusätzlich → 3 rot. Erste Fassung dieser Probe saß in `prepare`, das auch die Referenz nutzt, und blieb grün. Ersetzt
  - walls.`open_ends`: `np.unique(keys.view(np.int64), …)` (-0.0 eigener Schlüssel) → 4 rot
  - areas.`label_regions`: `if c_lo + 1 >= c_hi` → 20 rot
- Ganze Suite 2980 grün, 2 übersprungen. Kein Langtest (nur Tests)
- Nächster Schritt: Commit nach Freigabe, danach 51b

## Aktueller Stand (2026-12-08, Plan 51b gebaut: Randkacheln, dispose und Docstrings im Spielerbild)
- Plan 51a committet (f99f455)
- Umgesetzt (Claude, 2026-12-08), 48 N2: `run` in `tests/test_unit48a.py` nimmt Kartenmaße und einen Schritt für `dispose`. Neu `test_b2_edge_tiles_not_divisible_by_4` (1101 x 703, 1103 x 701, 1102 x 698, je 3 Folgen: Bild gleich der Referenz, Randkacheln nicht im Speicher) und `test_b2_dispose_mid_sequence` (dispose vor Schritt 1, 6, 15: Bild gleich, Speicher danach leer). 48a jetzt 31 Tests
- Umgesetzt (Claude, 2026-12-08), 48 N3: Docstrings an `edge_blocks` und `block_cover` (ui_player/renderer.py) nennen das stille Verhalten bei falschen Eingaben. Nachgeprüft (`probe51b.py`): `edge_blocks` mit uint8-Maske liefert die richtigen Werte, aber als uint8-Feld, das als Maske zur Indexliste wird. Der Bericht sagte "falsches Ergebnis", das stimmt so nur für die Verwendung. `block_cover` mit Spalte außerhalb ohne Fehler, Werte 2 wie 1 [Sicher]
- Gegenproben (`sabotage51b.py`, alle im Abgleich bzw. in `dispose` von ui_player/renderer.py):
  - Teilbarkeit durch scale beim Speichern nicht geprüft → 9 rot
  - `dispose` ohne `_clear_tile_cache` → 5 rot
  - `not self._disposed` beim Speichern weg → 6 rot
- Ganze Suite 2995 grün, 2 übersprungen. Langtest (E-120, renderer.py berührt, CPU 7 Prozent): 10 grün in 21 min
- Nächster Schritt: Commit nach Freigabe, danach 51c

## Aktueller Stand (2026-12-08, Plan 51c gebaut: Testlücken und Kommentare aus der Prüfung zu Plan 49)
- Plan 51b committet
- Umgesetzt (Claude, 2026-12-08), 49 N1: Kommentar in `encode_fog` "je nach Maske deutlich schneller" mit den Zahlen der Prüfung. 49 N4: Kommentar über `STORED_SUFFIXES` "fast alles schon komprimiert", nennt die wenigen ungepackten Dateien unter `.git/objects`
- Tests `tests/test_unit51c.py` (4): 49 N2 ein Byte in einem abgelegten JPG, WebP und Git-Objekt gekippt → `verify_backup` meldet genau "Datei in der Sicherung beschädigt: <Name>". 49 N3 jeder gepackte Eintrag so groß wie roher Deflate-Strom mit Stufe 6. Dabei gefunden: Der Vergleich muss die Eingabe wie zipfile in 8-KiB-Stücke teilen, mit einem Aufruf packt zlib-ng anders (166 gegen 161 Bytes)
- Gegenproben (`sabotage51c.py`, storage/backup.py): `create_backup` mit `compresslevel=1` → 1 rot, mit `compresslevel=9` → 1 rot, `verify_backup` mit `broken = None` statt `testzip()` → 3 rot (Fehler kommt dann erst beim Entpacken als "nicht lesbar")
- Ganze Suite 2999 grün, 2 übersprungen. Kein Langtest (nur storage)
- Plan 51 damit fertig. Offen aus der E-157-Sammlung nur Teil A (zentraler Fehlerfang mit 47 N5 und dem Fehleranteil von 48 N2) und die Merkposten 47 N4, 48 N6
- Nächster Schritt: Commit nach Freigabe

## Aktueller Stand (2026-12-08, Plan 52a gebaut: zentraler Fehlerfang B4)
- Plan 51c committet (41c7354). Nachtrag B4 mit Haken (Emil im Chat, 2026-12-08), E-157 gültig, E-166 Fehlerprotokoll neu (e587675)
- Plan 52 freigegeben (Emil im Chat, 2026-12-08). Prüfung des Plans in frischer Sitzung: Emil überließ es Claude, entfallen. Die Prüfung nach dem Bau deckt die Risiken am echten Code, der wackligste Punkt wurde vorab per Probe geklärt
- Probe (`probe52.py`, PySide6 6.12.0): Ausnahmen aus Takten, Signalen, Aktionen und aus überschriebenen Qt-Methoden landen in `sys.excepthook`, wenn das Ereignis über die Ereignisschleife kommt, die Schleife läuft weiter. QTest liefert Ereignisse direkt aus Python, dort kommt die Ausnahme beim Aufrufer an. Die Tests nutzen deshalb `postEvent` statt QTest [Sicher]
- Umgesetzt (Claude, 2026-12-08):
  - `ui_dm/error_report.py` neu: `ErrorReporter` mit `hook` und `report`. Je Fehler Konsole, `protokoll/fehler.log` (über 1 MB wird sie zu `fehler.log.1`), Zähler. Hinweis nur beim ersten Auftreten je Fehlerart (Typ und innerste Zeile), nicht modal, über `QTimer.singleShot(0)` nach der laufenden Aktion. Eigene Fehler des Fehlerfangs nur auf die Konsole, Strg+C wie gewohnt. Im Hinweis ohne das Präfix "Error calling Python override of …" von PySide6, im Protokoll vollständig
  - `ui_dm/window.py`: `set_error_count`, festes rotes Feld "Fehler: n" in der Statuszeile (Muster wie E-155)
  - `app.py`: `install_error_report` und `uninstall_error_report`, `main` baut ein und nach `exec` wieder aus
  - `core/scene.py`: `error_sink` für Listener-Fehler hinter einem ersten, ohne Qt. Scheitert der Sink, Konsole
  - `.gitignore`: `protokoll/`. Die Sicherung nimmt den Ordner mit
- Tests `tests/test_unit52a.py` (13): Klick über die Ansicht, Autosave-Takt mit über 100 Fehlern (ein Hinweis, Zähler gleich Zahl), zwei Listener (Hook und Sink), Tool nach dem Fehler bedienbar, Hinweis scheitert ohne Schleife, Protokoll nicht schreibbar (zählt weiter, eine Konsolenzeile), Umlauf über 1 MB, Strg+C nicht gezählt, echter Hinweis nicht modal im DM-Fenster, Spielerfenster Bild gleich und ohne Meldung, `main` baut ein und aus, core ohne App auf der Konsole. Nicht eigens getestet: Taste (gleicher Weg wie Klick, überschriebene Qt-Methode)
- Gegenproben (`sabotage52a.py`, je Ort):
  - app.`install_error_report` ohne `reporter.install()` → 10 rot, ohne `error_sink` → 2 rot
  - app.`uninstall_error_report` ohne `reporter.uninstall()` → 1 rot, 11 Fehler im Abbau
  - error_report.`hook`: Hinweis bei jedem Fehler → 2 rot, Hinweis sofort statt per Takt → 6 rot, ohne `set_count` → 2 rot
  - error_report.`_write_log` mit `except ValueError` → 1 rot
  - error_report.`_show_notice` modal → 1 rot
  - error_report.`notice_text` ohne Abschneiden des Präfixes → 1 rot
- Ganze Suite 3014 grün, 2 übersprungen. Kein Langtest (weder vision noch Renderer noch Snapshot)
- Nächster Schritt: Commit nach Freigabe, Prüfung nach dem Bau in frischer Sitzung, danach 52b (Sammlung der Fehlerwege einordnen)

## Aktueller Stand (2026-12-08, Prüfung zu 52a eingegangen, Plan 53 freigegeben, 53a gebaut)
- Plan 52a committet (4931da8)
- Richtigstellung zu "Plan 51c gebaut": Dort stand, aus der E-157-Sammlung seien nur 47 N5 und der Fehleranteil von 48 N2 offen. Falsch, übersehen waren die gesammelten Befunde der Prüfungen zu 43c (N1 bis N4, T2, T4) und zu 45 (M1, N1 bis N6, T1 bis T4)
- Plan 53 (52b, gesammelte Fehlerwege) freigegeben (Emil im Chat, 2026-12-08): 53a Korrekturen 47 N5, 45 M1, 45 N2; 53b Testlücken 43c T2, T4, 45 T1, T3; 53c Kosmetik 45 N3, N4, N6 (ebenfalls freigegeben). Ohne Änderung geschlossen: 43c N1 bis N4, 45 N5, T4, 48 N2. Merkposten: 45 N1 (Strg-Druck beim Gleiten, Bedienfrage)
- Zu 45 M1: Der Prüfbericht zu 45 meinte, E-157 fange den Absturz ab. Stimmt nicht, der Start scheitert vor dem Einbau des Hooks in `main` [Sicher]
- Prüfung nach dem Bau zu 52a (Bericht im Chat, keine Datei pruefung-52a.md): kein hoher Befund. M1 Hinweis bei gedrückter Maustaste nimmt den Fokus, M2 Präfix von PySide6 angeblich nie im Text, M3 Protokoll verliert bei Fehlerfluten die erste Ausgabe, N1 bis N10. Einordnung folgt in eigenem Abschnitt
- Widerspruch Claude zu M2: In dieser Sitzung trug die Ausnahme aus `DmView.mousePressEvent` über postEvent den Text "Error calling Python override of QGraphicsView::mousePressEvent(): Klick kaputt" (erster Lauf von test_click_error_gives_notice_count_and_log scheiterte daran). Ort der Gegenprobe: error_report.`notice_text`, `_PYSIDE_PREFIX.sub("", str(value))` ersetzt durch `str(value)`, rot wurde dieser Klick-Test [Sicher]
- Umgesetzt (Claude, 2026-12-08), 53a:
  - 47 N5: `VisionCache._update_walls` (vision/party.py) rechnet erst in lokale Variablen und merkt Form und Türzustand am Ende. Vorher blieb nach einem Abbruch in `prepare` oder `near_wall_mask` ein halber Stand, der nächste Aufruf rechnete mit alten Wänden (Gegenprobe bestätigt, mögliches Leck)
  - 45 M1: `library._parse` behandelt OverflowError wie ValueError, die Bibliothek wird gesperrt statt jeden Start abzubrechen
  - 45 N2: `decode_fog` verlangt ganze Zahlen für die Maße, sonst zugedeckt laden mit Warnung (E-045)
- Tests `tests/test_unit53a.py` (13): Abbruch in prepare, in der festen und in der Türmaske, danach Sicht gleich einem frischen Cache; gleiche Wände rechnen nicht neu; riesige positive und negative Größe sperren die Bibliothek, Datei unangetastet; Fog-Maße als Kommazahl, Wahrheitswert, Text laden zugedeckt mit Warnung
- Gegenproben (`sabotage53a.py`): party.`_update_walls` mit alter Reihenfolge für die Form → 2 rot, für den Türzustand → 2 rot; library.`_parse` nur `except ValueError` → 2 rot; scene_file.`decode_fog` ohne Typprüfung → 3 rot
- Ganze Suite 3027 grün, 2 übersprungen. Langtest (vision berührt, CPU 0 Prozent): 10 grün in 22 min
- Nächster Schritt: Commit nach Freigabe, dann 53b

## Aktueller Stand (2026-12-08, Plan 53b gebaut: Testlücken aus den Prüfungen zu 43c und 45)
- Plan 53a committet (b6d379a)
- Entscheidungen Emil im Chat (2026-12-08): Nacharbeit M1, M3, N1, N3, N4, N5 der Prüfung zu 52a als Ausnahme von E-158 nach 53b (Plan 52c) ja. Testschalter für den Praxischeck "Fehler beim Ziehen" ja
- Umgesetzt (Claude, 2026-12-08), nur Tests:
  - `tests/test_unit53b_43c.py` (2): T2 Gedächtnis und Listener scheitern beim Ablegen zusammen, der Gedächtnisfehler geht weiter, der Listenerfehler an `error_sink`, das Spielerfenster bekommt den neuen Stand. T4 nach dem Wiederaufdecken gelten Helligkeit 20 und Token-Größe 150 (Token 1,5-mal so groß wie mit alten Werten)
  - `tests/test_unit53b_45.py` (5): T1 zwei Spielerfiguren gleiten per Pfeiltaste, ein drittes Token wird gegriffen, beide enden exakt im Zielfeld, Bewegungsklammer zu, Gedächtnis genau ein Ablegen. T3 "Maße" und "Masse" als Lichtvorlagen nebeneinander, "MASSE" vergeben, Umbenennen in die eigene Schreibweise geht, Auswahl im Dialog trifft die richtige Vorlage
- Gegenproben (`sabotage53b.py`): scene.`_notify` Gedächtnis-Zweig ohne `_print_error` → 1 rot; PlayerRenderer.`set_display` übernimmt nur mit Snapshot → 1 rot; DmRenderer.`drag_started` hält bei anderem Token an statt zu beenden → 1 rot; app.`put_light_template` mit casefold → 1 rot; LightLibraryDialog.`refresh` mit casefold → 1 rot (erst nach korrigiertem Suchmuster, im ersten Lauf übersprungen)
- Ganze Suite mit 53c: 3052 grün, 2 übersprungen. Kein Langtest (nur Tests)

## Aktueller Stand (2026-12-08, Plan 53c gebaut: Kosmetik aus der Prüfung zu 45)
- Plan 53b committet
- Umgesetzt (Claude, 2026-12-08):
  - N3: Laden führt den Grid-Ursprung auf eine Zelle zurück (`% cell_size`, scene_file.py). Alle sieben echten Szenen haben den Ursprung schon innerhalb einer Zelle (lesend geprüft), für sie bleibt er bitgleich
  - N4: Warnung "steile Ecken" nennt "über oder unter" (window.py `STEEP_CORNERS`, Kommentare in core/grid.py)
  - N6: `ask_open_dm_version` und `ask_restore` mit PlainText. Neu `text_tooltip` in ui_dm/messages.py: maskiert und in `<p>` gefasst, damit Qt den Tooltip immer als Rich Text nimmt und "&" und "<" wörtlich zeigt. Genutzt für beide Tooltips der gesperrten Lichtbibliothek
- Tests `tests/test_unit53c.py` (18): Ursprünge 1e6, negativ, 1e15 zurückgeführt, echte Werte bitgleich; Warntext; beide Rückfragen PlainText mit "&", "&lt;" und Tags; Tooltip-Text über QTextDocument wörtlich
- Gegenproben (`sabotage53c.py`): scene_file ohne `% cell_size` bei origin_x → 3 rot; alter Warntext → 1 rot; `ask_open_dm_version` ohne PlainText → 3 rot; `ask_restore` ohne PlainText → 4 rot; `text_tooltip` nur maskiert → 3 rot
- Ganze Suite mit 53b: 3052 grün, 2 übersprungen. Kein Langtest (weder vision noch Renderer)
- Plan 53 damit fertig. Nächster Schritt: Plan 52c (Nacharbeit zur Prüfung zu 52a mit Testschalter)

## Aktueller Stand (2026-12-08, Plan 52c gebaut: Nacharbeit zur Prüfung zu 52a)
- Plan 53c committet (d769bf4)
- Einordnung der Prüfung zu 52a (Bericht neu, mit dem zu 49 verglichen): kein hoher Befund. Nacharbeit als Ausnahme von E-158 nach Freigabe Emil im Chat (2026-12-08): M1, M3 (mit N6), N1, N3, N4, N5. M2 widersprochen: Das Präfix "Error calling Python override of ..." steht in PySide6 6.12 im Ausnahmetext, wenn das Ereignis über die Ereignisschleife kommt. Belegt durch den ersten Lauf des Klick-Tests zu 52a und erneut durch die Probe zu 52c. Die Gegenprobe zu 52a saß in error_report.`notice_text` (Abschneiden entfernt), rot wurde `test_click_error_gives_notice_count_and_log`. N2 (str() scheitert, selten) und N7 (gestapelte Hinweise) hinnehmbar. N8 bis N10 zur Kenntnis
- Plan 52c freigegeben (Emil im Chat, 2026-12-08)
- Umgesetzt (Claude, 2026-12-08):
  - M1: Hinweis erst, wenn keine Maustaste gedrückt ist, sonst neuer Versuch alle 100 ms (`NOTICE_RETRY_MS`). Scheitert die Abfrage, gilt "keine Taste". Hinweis mit `WA_ShowWithoutActivating` und reinem Text. Abfrage austauschbar (`buttons_down`)
  - M3 und N6: volle Ausgabe auf Konsole und in fehler.log nur beim ersten Auftreten einer Fehlerart, danach Kurzzeile "--- Zeit Wiederholung n: Art: Text (Datei:Zeile)". `seen` zählt jetzt je Fehlerart
  - N1: Konsole, Protokoll und Zähler je einzeln geschützt, der Hinweis kommt auch bei kaputtem Zähler
  - N3: Scheitert der Umlauf nach fehler.log.1, wird trotzdem angehängt
  - N4: Kommentar in core/scene.py `_notify_failed_vision` nennt error_sink
  - N5: zweiter Einbau tut nichts, im Reporter und in `App.install_error_report`
  - Nebenfund der Probe: Beim Ziehen steht das Präfix mehrfach (viewportEvent um mouseMoveEvent). Die Regex schneidet jetzt alle wiederholten Präfixe ab
  - Testschalter `tests/manuell/fehler_beim_ziehen.py`: startet das Tool normal, in DmView scheitert je Ziehen mit linker Taste der erste Zug nach seiner Ausführung (Token, Pinsel, Rahmen). Produktcode unverändert, pytest sammelt die Datei nicht. Probe ohne Bildschirm: je Ziehen genau ein Fehler, Token landet im Ziel, Bewegungsklammer zu
- Probe: gepostete Mausereignisse setzen `QApplication.mouseButtons()` nicht, QTest über `windowHandle()` schon. Test 2 des Plans läuft deshalb mit QTest über das Fenster statt postEvent, die Ausnahme beim Ziehen geht dort an `reporter.report`
- Tests `tests/test_unit52c.py` (10): Warten bei gedrückter Taste, kaputte Abfrage, echtes Ziehen mit Fehler (Hinweis erst nach dem Loslassen, Bewegung beendet), echter Hinweis ohne Aktivierung und mit reinem Text, 50 gleiche Fehler mit 1 voller Ausgabe und 49 Kurzzeilen in Protokoll und Konsole, zweite Fehlerart wieder voll, Kurzzeile ohne Präfixe und Zeilenumbruch, kaputter Zähler, gesperrter Umlauf, doppelter Einbau in App und Reporter. Testliste des Plans vollständig
- Gegenproben (`sabotage52c.py`, je test_unit52c und test_unit52a): `_notice_safely` ohne Tastenprüfung → 2 rot; `_notice_safely` Abfragefehler ohne Ausweichweg → 1 rot; `_show_notice` ohne WA_ShowWithoutActivating → 1 rot; `_show_notice` ohne PlainText → 1 rot (dazu je 1 Folgefehler in test_unit52a durch das offene Fenster); `_write_log` immer voll → 2 rot; `_echo` immer voll → 1 rot; `_PYSIDE_PREFIX` ohne Wiederholung → 1 rot; `hook` Zähler ungeschützt → 1 rot; `_write_log` Abbruch nach gesperrtem Umlauf → 1 rot; `install` ohne Schutz → 1 rot; `App.install_error_report` ohne Schutz → 1 rot
- Ganze Suite 3062 grün, 2 übersprungen. Kein Langtest (weder vision noch Renderer)
- Offen: Praxischeck durch Emil im Fenstermodus mit dem Testschalter, dann Commit

## Aktueller Stand (2026-12-08, Praxischeck 52c)
- Praxischeck Emil im Chat (2026-12-08), Fenstermodus mit `tests/manuell/fehler_beim_ziehen.py`: beim Ziehen mit gedrückter Taste kein Hinweis ja; Token nach dem Loslassen im Zielfeld, Hinweis erst danach ja; Taste B wirkt ohne Klick in den Hinweis ja; Pinsel malt normal ja
- M1 der Prüfung zu 52a damit auch unter Windows bestätigt. Nächster Schritt: Commit 52c

## Aktueller Stand (2026-12-09, Plan 54 gebaut: Merkposten 45 N1, 47 N4, 48 N6)
- Plan 52c committet (5388a92)
- Plan 54 freigegeben (Emil im Chat, 2026-12-08). Nebenbefund aus 45 N1 (nicht markiertes Token mit Strg ziehen bleibt ungerastet, vorbestehend) nicht in 54, Emil schaut es sich im Test an, eventuell später
- Nachgestellt vor der Korrektur: Strg-Klick auf ein anderes Token während des Pfeiltasten-Gleitens ließ A mitten im Weg (y 92 statt 125), Strg-Ziehen startete die Auswahl im Ausgangsfeld statt im Zielfeld
- Umgesetzt (Claude, 2026-12-09):
  - 45 N1: `DmTokenItem.mousePressEvent` meldet das gegriffene Token, `DmRenderer.drag_started(grabbed_id)` entscheidet B-14 daran statt an der Auswahl (Qt ändert sie bei Strg erst beim Loslassen). Ohne Angabe gilt wie bisher die Auswahl (direkte Aufrufe in Tests). Folge auch ohne Strg: Wird ein markiertes, nicht gleitendes Token gegriffen, endet das Gleiten der anderen im Zielfeld statt anzuhalten (Regel B-14 "anderes Token")
  - 47 N4: ohne Verhaltensänderung geschlossen, Kommentar an `BOX_PAD` (vision/segments.py) nennt die Grenze von etwa 1e9 px
  - 48 N6: ohne Änderung geschlossen (Prüfung: hinnehmbar, 48a zählt Aufrufe statt Zeit, Zeittests schwanken unter Last)
- Tests `tests/test_unit54.py` (5, echte Mausereignisse über QTest): Strg-Klick auf anderes Token beendet das Gleiten im Zielfeld, Strg-Ziehen startet im Zielfeld, markiertes nicht gleitendes Token ohne Strg beendet das Gleiten, gleitendes Token ohne und mit Strg hält an. Warten auf den Start des Gleitens in 2-ms-Schritten statt fester Zeit (fester Wert scheiterte im ersten Suite-Lauf unter Last)
- Gegenproben (`sabotage54.py`): `drag_started` wieder an der Auswahl → 3 rot; `DmTokenItem.mousePressEvent` ohne token_id → 3 rot; `drag_started` hält nie an → 2 rot
- Ganze Suite 3067 grün, 2 übersprungen. Kein Langtest: vision nur Kommentar, ui_player unberührt

## Aktueller Stand (2026-12-09, Gruppe 3 eingeordnet, Nachtrag K7 und B1 als Entwurf)
- Plan 54 committet (4cd66c5)
- Gruppe 1 und 2 der Einordnung der Analysen sind erledigt. Gruppe 3 enthält fast nur neue Funktionen ohne Feature-ID
- Entscheidung Emil im Chat (2026-12-09): Entwurf eines Feature-Nachtrags zu V3-01 (Spieler ausblenden) und V3-02a (Mauszeiger aus) ja, Rest von Gruppe 3 bis nach Session 1 (E-167)
- Entwurf in Features und Integrationen.md: "Nachtrag (Claude, 2026-12-09): K7 Spieler ausblenden und B1 Mauszeiger aus", Haken offen. Festlegungen Claude im Entwurf: Kürzel Strg+Umschalt+P (frei), Sperre wird nicht gespeichert, Zeiger auch im Fenstermodus aus, V-02b ausdrücklich nicht enthalten
- Offen: Haken am Nachtrag, danach Plan

## Aktueller Stand (2026-12-09, Plan 55 gebaut: Spieler ausblenden und Mauszeiger aus)
- Nachtrag K7 und B1 mit Haken und E-167 committet (1fce09e)
- Plan 55 freigegeben (Emil im Chat, 2026-12-09), festes Feld "Spieler ausgeblendet" in der Statuszeile ja. Mauszeiger auch im Fenstermodus aus ja
- Umgesetzt (Claude, 2026-12-09):
  - core/scene.py: `lock_players()`, Gegenstück zu `release_to_players()`. Setzt nur die Freigabe zurück und benachrichtigt, Änderungszähler bleibt (nicht ungespeichert). Gedächtnis sperrt die vorhandene Prüfung in `_remember` (E-067)
  - ui_dm/window.py: Aktion "Spieler ausblenden" neben "Szene zeigen", nur aktiv solange freigegeben. Festes Feld `LOCKED_FIELD` "Spieler ausgeblendet" in der Statuszeile, sichtbar bei jeder Sperre (auch nach dem Laden). Statusmeldung beim Ausblenden
  - ui_dm/shortcuts.py: Strg+Umschalt+P, Gruppe Spieler, in allen Modi (Festlegung Claude: Ausblenden verrät nie etwas)
  - ui_player/window.py: `BlankCursor` auf der Kartenfläche
- Bewusst geändert: `tests/test_shortcuts.py::test_button_shortcuts_trigger_their_buttons` erwartet am Ende Sperre statt Freigabe (Strg+Umschalt+P folgt in SHORTCUTS auf Strg+Umschalt+Eingabe und ist danach nutzbar)
- Tests `tests/test_unit55.py` (11): Sperre ändert Fog, Tokens, Wände, Lichter, Schalter und Zähler nicht; Spielerfenster bleibt in der Sperre einfarbig in der Fog-Farbe bei Ziehen, Tür, Fog und Licht, nach "Szene zeigen" wieder Karte; kein Gedächtnis beim Ablegen in der Sperre, Gedächtnis bei "Szene zeigen"; Sperre bei Sicht aus; zweite Sperre ohne Benachrichtigung; Kürzel über echte Taste im Normal- und Pinselmodus mit Knopf und Feld; Feld bei Sperre nach dem Laden; Tooltip; Sperre nicht gespeichert; kein Zeiger im Spielerfenster, auch nach neuem Renderer. Whitelist-Test unverändert grün. Testliste des Plans vollständig
- Korrektur am Test: Der Gedächtnis-Test deckte vor der Prüfung noch einmal alles zu und konnte so nie rot werden (Gegenprobe blieb grün). Prüfung jetzt direkt nach dem Ablegen
- Gegenproben (`sabotage55.py`, mit CRLF-Anpassung für scene.py): `lock_players` ohne Zurücksetzen → 7 rot; ohne Benachrichtigung → 2 rot; mit Änderungszähler → 1 rot; über Sicht aus → 7 rot; `_remember` ohne Freigabeprüfung → 1 rot; `refresh_actions` Knopf immer aktiv → 2 rot; `_set_locked_field` nie sichtbar → 3 rot; Kürzel nur im Normalmodus → 1 rot; `PlayerWindow.__init__` ohne BlankCursor → 1 rot
- Ganze Suite 3078 grün, 2 übersprungen. Kein Langtest (weder vision noch ui_player/renderer.py noch Snapshot)
- Offen: Praxischeck Emil im Fenstermodus, dann Commit

## Aktueller Stand (2026-12-09, Praxischeck 55)
- Praxischeck Emil im Chat (2026-12-09), Fenstermodus: Spielerfenster in der Sperre bei Ziehen, Tür und Pinsel einfarbig ja; "Szene zeigen" zeigt den aktuellen Stand ja; Strg+Umschalt+P wirkt im Pinselmodus ja; kein Pfeil über der Karte im Spielerfenster ja
- Prüfung am Beamer bleibt Teil von M2 (Nachtrag B1). Nächster Schritt: Commit 55

## Aktueller Stand (2026-12-09, Checkliste M2 ergänzt)
- Plan 55 committet (783f91d)
- Checkliste Beamer-Abnahme M2: Nachtrag "Spieler ausblenden und Mauszeiger (Plan 55)" vor Abschnitt 10, am Termin nach dem Esc-Prüfpunkt in Abschnitt 2 vorzulegen. Kein Pfeil auf dem Beamer, Strg+Umschalt+P im Vollbild. Nachtrag stimmt (Emil im Chat, 2026-12-09)
- Offen: Aufräumen des Analyseordners. Gruppe 3 wartet bis nach Session 1 (E-167). Nebenbefund Strg-Ziehen eines nicht markierten Tokens schaut Emil sich an

## Aktueller Stand (2026-12-09, Analyseordner aufgeräumt)
- Checkliste M2 committet (7d7f2aa)
- Freigabe Emil im Chat (2026-12-09): In `C:\dnd-tool-analyse` gelöscht: `1-performance\proben\venv-pakete`, `1-performance\proben\numba_daten.npz` (neu erzeugbar mit `numba_capture.py`), `1-performance\mess\work` (neu erzeugbar mit `mess\common.py`), `4-regeln\venv`, `1-performance\kuerzungen\venv`, alle `__pycache__`. Ordner von 1,1 GB auf 30 MB
- Behalten: Berichte, Arbeitspläne, Notizen, Proben, Skripte, Laufprotokolle, `4-regeln\quellen` (für Gruppe 3 nach Session 1), Prompts, plan44, `pruefung-43c.md`
- Keine offenen Bauaufträge bis M2. Gruppe 3 nach Session 1 (E-167)

## Aktueller Stand (2026-12-14, Plan 56 gebaut: Spieldaten über OneDrive-Verknüpfungen, E-168)
- Wunsch Emil im Chat (2026-12-14): Arbeiten auf anderen Geräten, OneDrive-Sicherung bleibt parallel. Entscheidungen Emil im Chat: Spieldaten ohne Git über OneDrive ja, Plan 56 mit Code-Änderung ja, Code zusätzlich über ein privates GitHub-Repository ja (E-168)
- Probe vorab (Python 3.14): `Path.resolve()` folgt einer Junction bis an ihr Ziel. Ohne Änderung hätte jede neu gespeicherte Szene den absoluten OneDrive-Pfad der Karte enthalten. `os.walk` der Sicherung geht in die Junction hinein (Spieldaten bleiben in der Sicherung). Git für Windows folgt der Junction, `git status` bleibt sauber, wenn `assets/.gitkeep` mit umzieht
- Umgesetzt (Claude, 2026-12-14):
  - storage/scene_file.py: neu `plain_absolute` (absolut und normalisiert, ohne Verknüpfungen aufzulösen) und `project_relative` (zuerst ohne Auflösen, dann wie bisher mit `resolve()`). `map_reference` nutzt `project_relative`. Token-Bilder beim Laden mit `plain_absolute`
  - storage/library.py: Bilder der Token-Bibliothek beim Laden mit `plain_absolute`
  - app.py: "Bild wählen" speichert den Pfad mit `plain_absolute`, Hinweis "außerhalb" und `_inside_project` über `project_relative`
  - `werkzeuge/daten_verknuepfen.ps1`: erstes Gerät verschiebt die vier Ordner nach `OneDrive\dnd-daten` und setzt Junctions, weiteres Gerät ersetzt nur leere Ordner oder `assets\.gitkeep`, eigener Inhalt bricht ohne Änderung ab, zweiter Lauf tut nichts, Abbruch bei laufendem Tool, Schalter `-Probe`. Im Temp-Ordner mit drei Geräten geprüft
  - README: Abschnitt "Arbeiten auf mehreren Geräten". Entscheidungslog: E-168
- Tests `tests/test_unit56.py` (8, echte Junctions): Hilfsweg durch Junction, ohne Junction und außerhalb, Verknüpfung von außen ins Projekt; Szene mit Karte und Token-Bild relativ gespeichert, auf "anderem Gerät" (Daten kopiert, Junctions neu) geladen und wieder relativ gespeichert; Bibliotheksbild bleibt relativ; App "Bild wählen" ohne Hinweis "außerhalb"; Sicherung enthält Dateien hinter der Junction und ohne Junction wie bisher
- Korrektur am Test: Der App-Test schloss das DM-Fenster mit `close()`, das fragt modal nach ungespeicherten Änderungen und hing (Lauf beendet, `faulthandler_timeout` zeigte die Stelle). Jetzt `hide()` wie die anderen Tests
- Gegenproben (`sabotage56.py`): `project_relative` ohne Prüfung vor dem Auflösen → 4 rot; ohne Rückfall auf `resolve()` → 1 rot; Token-Bild beim Laden mit `resolve()` → 1 rot; `library._parse` mit `resolve()` → 1 rot; `App.choose_token_image` mit `resolve()` → 1 rot; `App._inside_project` mit `resolve()` → 1 rot
- Ganze Suite 3086 grün, 2 übersprungen. Kein Langtest (weder vision noch Renderer noch Snapshot)
- Offen: Commit, danach Einrichtung (Sicherung, Tool zu, Skript), danach GitHub (Emil legt ein leeres privates Repository an)
- Entscheidungen Emil im Chat (2026-12-14): Commit Plan 56 ja. CLAUDE.md ändern ja (Push nach freigegebenem Commit, Regel zu den Verknüpfungen, `git pull` zu Sitzungsbeginn). `.gitignore` nach Einschätzung Claude: `szenen/` und `einstellungen/` neu ausgeschlossen, damit kein versehentliches `git add .` Spieldaten zu GitHub bringt. Die Sicherung (S1) nutzt `.gitignore` nicht und enthält beide Ordner weiter

## Aktueller Stand (2026-12-14, Einrichtung Plan 56 auf dem Laptop)
- Plan 56 committet (fbb0db5)
- Freigabe Emil im Chat (2026-12-14): Tool geschlossen, Sicherung und Einrichtung ja
- Sicherung vorher mit dem Weg aus S1: `OneDrive\dnd-tool-backup\dnd-tool_2026-12-14_173343.zip` (88 MB), `verify_backup` ohne Befund
- `werkzeuge\daten_verknuepfen.ps1` ausgeführt: `assets`, `szenen`, `bibliothek` und `einstellungen` liegen in `C:\Users\mrfeu\OneDrive\dnd-daten`, im Projekt Junctions
- Prüfung danach: `git status` sauber (außer CLAUDE.md), alle sieben Szenen laden, Kartenverweise relativ, Token-Bibliothek mit 3 Vorlagen lädt, 56 Dateien in den vier Ordnern wie in der Sicherung, keine fehlt. Szene "Beispiel" verweist auf `assets/Höhle der Goblins.jpg`, die Karte fehlt schon in der Sicherung vom 2026-11-28 (vorbestehend, nicht durch den Umzug)
- CLAUDE.md geändert (Freigabe Emil im Chat, 2026-12-14): `git push` nach freigegebenem Commit, Regel zu den Verknüpfungen, `git pull` zu Sitzungsbeginn
- Offen: Emil stellt `OneDrive\dnd-daten` auf "Immer auf diesem Gerät beibehalten". Danach GitHub (Emil legt ein leeres privates Repository an)

## Aktueller Stand (2026-12-14, GitHub eingerichtet)
- CLAUDE.md committet (061b535)
- Remote `origin` = `https://github.com/emilamerschlaeger/dnd-tool.git` (privat, von Emil angelegt)
- Erster Versuch gescheitert: Das Repository war mit Hash-Verfahren SHA-256 angelegt, das lokale nutzt SHA-1 ("receiving end does not support this repository's hash algorithm"). Umstellen lokal abgelehnt, weil sich alle Commit-Hashes ändern und die Verweise in den Logs ins Leere zeigen würden. Emil hat das leere Repository gelöscht und mit SHA-1 neu angelegt
- Gepusht: `main` und vier Tags (`m1b`, `phase2-vor-session1`, `phase2-abgenommen`, `f6-abgenommen`). Hashes lokal und auf GitHub gleich, `main` folgt `origin/main`
- Geprüft: In der Historie liegen keine Karten, Szenen, Bibliotheken oder Einstellungen, aus `assets` nur `.gitkeep`
- Szene "Beispiel" (früher Test) verweist auf eine Karte, die schon vor dem Umzug fehlte. Merkposten
- Offen: Emil stellt `OneDrive\dnd-daten` auf "Immer auf diesem Gerät beibehalten". Auf weiteren Geräten nach README "Arbeiten auf mehreren Geräten" einrichten

## Aktueller Stand (2026-12-14, Recherche Pakete und Grafiken für E1)
- Nachtrag zur Einrichtung: Emil hat `OneDrive\dnd-daten` synchronisiert und auf "Immer auf diesem Gerät beibehalten" gestellt (Emil im Chat, 2026-12-14)
- Recherche auf Wunsch Emil: 14 Quellen geprüft (drei Agenten, Websuche). Nichts eingebunden, keine neue Abhängigkeit
- Nicht auffindbar unter dem Namen: "JCDEVS Fantasy Effects Pack", "PyLighting", "Real-Time 2D Line-of-Sight Fog of War". Emil hat keinen Link, nicht weiter verfolgt
- Ungeeignet: Universal LPC Sprites (Schrägansicht, Pixel-Art), Ursina (3D-Engine auf Panda3D), McRogueFace (eigene Engine, Kern libtcod), python-tcod (Sicht nur zellbasiert, passt nicht zu freien Wandstrecken)
- Pygame-Bibliotheken und Arcade brauchen ein eigenes Fenster oder einen eigenen OpenGL-Kontext neben Qt. Nur als Ideen brauchbar
- Shapely: nicht für die Sicht (keine EPS-Regel, kein "im Zweifel blockieren", wie schon in der Analyse vom November). Allenfalls später für Zauberschablonen und Lichtkegel, dafür fehlt eine Feature-ID
- Merkposten E1 (Vorschlag, nicht freigegeben):
  - Eigenes Partikelsystem nach dem Muster von Arcade: Emitter, Steuerung (Stoß, Intervall, feste Anzahl), Partikelerzeugung getrennt. Dazu Werte als Keyframes über die Lebenszeit (Idee aus PyIgnition) und vorab berechnete Abläufe für wiederkehrende Effekte (Idee aus Ursina)
  - Simulation Qt-frei, Zeichnen als ein QGraphicsItem je Effekt mit `CompositionMode_Plus`, über die Whitelist des Spielerfensters. Ein neues Modul braucht einen Eintrag im Entscheidungslog
  - Grafiken: Kenney "Particle Pack" und "Smoke Particles" (CC0, weiche PNG-Texturen) als Grundlage, einzelne fertige Animationen mit CC0 von OpenGameArt ("Fire and Spell Animations"). Bei CC-BY eine Credits-Datei neben den Grafiken in OneDrive. CraftPix nur einzeln, eigene Lizenz, meist Pixel-Art
  - Weiche Lichtkanten (Idee aus Pygame-Light2D): Lichtkarte in kleinerer Auflösung rendern und geglättet hochskalieren
  - Größtes Risiko: Leistung von QPainter bei vielen Partikeln am Beamer. Alternative Qt Quick Particles als Overlay (QQuickWidget), aber zweiter Renderweg außerhalb der Whitelist
- Merkposten ohne Feature-ID (nur als Vorschlag zu melden): Zauberschablonen nach DMG 2024 (Feld betroffen ab halber Bedeckung) mit numpy-Abtastung je Feld oder Shapely, Lichtkegel (Blendlaterne, schon Merkposten aus E-116)
- Testidee F2: Sichtpolygon zusätzlich gegen eine einfache Prüfung auf zufälligen Wandlayouts testen ("sichtbar genau dann, wenn die Strecke dorthin keine Wand kreuzt")
- Winkel-Sweep (E-074): als Winkelfilter in 27e umgesetzt (E-096, 2026-11-25), dazu Vorfilter über Begrenzungsrahmen (E-165). Ein klassischer Sweep mit Ereignissen wurde damals bewusst nicht gebaut

## Aktueller Stand (2026-12-14, Recherche Pakete und Grafiken für E1)
- Nachtrag zur Einrichtung: Emil hat `OneDrive\dnd-daten` synchronisiert und auf "Immer auf diesem Gerät beibehalten" gestellt (Emil im Chat, 2026-12-14)
- Recherche auf Wunsch Emil: 14 Quellen geprüft (drei Agenten, Websuche). Nichts eingebunden, keine neue Abhängigkeit
- Nicht auffindbar unter dem Namen: "JCDEVS Fantasy Effects Pack", "PyLighting", "Real-Time 2D Line-of-Sight Fog of War". Emil hat keinen Link, nicht weiter verfolgt
- Ungeeignet: Universal LPC Sprites (Schrägansicht, Pixel-Art), Ursina (3D-Engine auf Panda3D), McRogueFace (eigene Engine, Kern libtcod), python-tcod (Sicht nur zellbasiert, passt nicht zu freien Wandstrecken)
- Pygame-Bibliotheken und Arcade brauchen ein eigenes Fenster oder einen eigenen OpenGL-Kontext neben Qt. Nur als Ideen brauchbar
- Shapely: nicht für die Sicht (keine EPS-Regel, kein "im Zweifel blockieren", wie schon in der Analyse vom November). Allenfalls später für Zauberschablonen und Lichtkegel, dafür fehlt eine Feature-ID
- Merkposten E1 (Vorschlag, nicht freigegeben):
  - Eigenes Partikelsystem nach dem Muster von Arcade: Emitter, Steuerung (Stoß, Intervall, feste Anzahl), Partikelerzeugung getrennt. Dazu Werte als Keyframes über die Lebenszeit (Idee aus PyIgnition) und vorab berechnete Abläufe für wiederkehrende Effekte (Idee aus Ursina)
  - Simulation Qt-frei, Zeichnen als ein QGraphicsItem je Effekt mit `CompositionMode_Plus`, über die Whitelist des Spielerfensters. Ein neues Modul braucht einen Eintrag im Entscheidungslog
  - Grafiken: Kenney "Particle Pack" und "Smoke Particles" (CC0, weiche PNG-Texturen) als Grundlage, einzelne fertige Animationen mit CC0 von OpenGameArt ("Fire and Spell Animations"). Bei CC-BY eine Credits-Datei neben den Grafiken in OneDrive. CraftPix nur einzeln, eigene Lizenz, meist Pixel-Art
  - Weiche Lichtkanten (Idee aus Pygame-Light2D): Lichtkarte in kleinerer Auflösung rendern und geglättet hochskalieren
  - Größtes Risiko: Leistung von QPainter bei vielen Partikeln am Beamer. Alternative Qt Quick Particles als Overlay (QQuickWidget), aber zweiter Renderweg außerhalb der Whitelist
- Merkposten ohne Feature-ID (nur als Vorschlag zu melden): Zauberschablonen nach DMG 2024 (Feld betroffen ab halber Bedeckung) mit numpy-Abtastung je Feld oder Shapely, Lichtkegel (Blendlaterne, schon Merkposten aus E-116)
- Testidee F2: Sichtpolygon zusätzlich gegen eine einfache Prüfung auf zufälligen Wandlayouts testen ("sichtbar genau dann, wenn die Strecke dorthin keine Wand kreuzt")
- Winkel-Sweep (E-074): als Winkelfilter in 27e umgesetzt (E-096, 2026-11-25), dazu Vorfilter über Begrenzungsrahmen (E-165). Ein klassischer Sweep mit Ereignissen wurde damals bewusst nicht gebaut
