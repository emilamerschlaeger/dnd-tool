---
zweck: Schritt-für-Schritt-Anleitung zur Einrichtung von VS Code, Claude Code, Python-Umgebung und Repo, damit Phase 0 ohne Verzögerung starten kann
sichtbarkeit: intern - Claude pflegt und aktualisiert, Emil arbeitet die Schritte ab und setzt die Haken
---
# Einrichtung Claude Code

Ziel: Am Ende steht ein Repo, in dem Claude Code die Projektregeln liest, die Planungsdateien findet und im Plan-Modus arbeitet. Konvention der Haken siehe [[Projektübersicht]]: Alle Haken gehören Emil, außer Zeilen mit `(Claude)`.

Konfidenz: Die Angaben zu Erweiterung, Login, Installation und Einstellungen stammen aus der offiziellen Claude-Code-Dokumentation (Stand 2026-11-12) und sind [Sicher]. Alles andere ist markiert.

## 0. Vorab klären
- [x] Welches Betriebssystem hat der Laptop? (Windows, macOS, Linux) siehe [[Offene Fragen]] Q-04
- [x] Hast du ein bezahltes Claude-Abo (Pro, Max, Team, Enterprise) oder ein Claude-Console-Konto? [Sicher] Ohne eines davon funktioniert die Anmeldung der Erweiterung nicht. Ein API-Schlüssel ist nicht nötig.
- [x] Ist Python 3 installiert? (Version notieren) [Vermutung] PySide6 braucht eine aktuelle Python-3-Version, die genaue Mindestversion prüft Claude beim Aufsetzen.
- [x] Ist Git installiert? Auf Windows ist Git for Windows optional, aber empfohlen: [Sicher] Mit Git nutzt Claude Code Git Bash, ohne Git läuft es über PowerShell.

Antwort Emil: Python 3.14.0 ist installiert, Git ist installiert, Betreibssystem Laptop Windows 11

## 1. VS Code vorbereiten
- [x] VS Code ist mindestens Version 1.98.0 (Hilfe, Über). [Sicher] Das ist die Mindestversion der Erweiterung.
- [x] Erweiterung "Python" von Microsoft installiert. [Sicher] Claude Code aktiviert damit die Python-Umgebung des Projekts (Einstellung `usePythonEnvironment`).
- [x] Ordner (nicht nur eine Datei) in VS Code geöffnet: der Repo-Ordner aus Schritt 2

## 2. Repo anlegen
Vorschlag für die Struktur ([Vermutung], an [[Architektur]] angelehnt, endgültig in Phase 0):

```
dnd-tool/
  CLAUDE.md                 Arbeitsregeln, Inhalt aus [[CLAUDE.md Entwurf]]
  README.md
  pyproject.toml            Abhängigkeiten mit festen Versionen
  src/dnd_tool/
    core/  vision/  io/  ui_dm/  ui_player/
  tests/
  docs/                     Planungsdateien (siehe Schritt 5)
  assets/                   Karten und Tokens, nicht in Git
  .gitignore
```

Befehle (im Terminal in einem Ordner deiner Wahl):

```
mkdir dnd-tool
cd dnd-tool
git init
```

Virtuelle Umgebung:
- Windows (PowerShell): `py -m venv .venv` und dann `.venv\Scripts\Activate.ps1`
- macOS/Linux: `python3 -m venv .venv` und dann `source .venv/bin/activate`

`.gitignore` enthält mindestens: `.venv/`, `__pycache__/`, `assets/`, `.obsidian/workspace*`

- [x] Repo angelegt, `git init` ausgeführt
- [x] Virtuelle Umgebung erstellt und in VS Code als Interpreter gewählt (Befehlspalette: "Python: Select Interpreter")
- [x] Repo ist privat, falls es online liegt. [Wahrscheinlich] Karten der Kreativen dürfen nicht öffentlich werden, deshalb liegt `assets/` nicht in Git.

## 3. Claude-Code-Erweiterung installieren
1. In VS Code die Ansicht Erweiterungen öffnen (`Strg+Shift+X`, auf macOS `Cmd+Shift+X`).
2. Nach "Claude Code" suchen. Herausgeber muss Anthropic sein, Kennung `anthropic.claude-code`.
3. Auf Installieren klicken. Erscheint nichts, VS Code neu starten oder in der Befehlspalette "Developer: Reload Window" ausführen.

- [x] Erweiterung installiert, Herausgeber geprüft

## 4. Anmelden
1. Claude-Code-Panel öffnen: Spark-Symbol oben rechts im Editor (erscheint nur bei geöffneter Datei), oder "✱ Claude Code" unten rechts in der Statusleiste.
2. Im Anmeldebildschirm auf Anmelden klicken und die Autorisierung im Browser abschließen.
3. Erscheint später "Nicht angemeldet", öffnet die Erweiterung den Login erneut. Sonst "Developer: Reload Window".

[Sicher] Hast du `ANTHROPIC_API_KEY` in der Shell gesetzt, aber VS Code zeigt trotzdem den Login: VS Code hat deine Shell-Umgebung nicht geerbt. Dann VS Code aus dem Terminal mit `code .` starten oder mit dem Claude-Konto anmelden.

- [x] Angemeldet
- [x] `/usage` im Eingabefeld zeigt Konto und Plan

## 5. Planungsdateien für Claude Code erreichbar machen
Claude Code sieht nur das Projekt und das, was du freigibst. Dein Vault liegt woanders. Zwei Wege, siehe [[Offene Fragen]] Q-07:

**Variante A (Vorschlag Claude): Planung im Repo unter `docs/`.**
- Den Ordner `D&D Tool/` nach `dnd-tool/docs/` verschieben oder kopieren und in Obsidian diesen Ordner als Vault öffnen oder dort verlinken.
- Vorteil: Eine Git-Historie für Code und Planung, Claude Code liest alles ohne Zusatzrechte, jede Änderung an Planungsdateien ist nachvollziehbar und rückgängig zu machen.
- Risiko: Obsidian legt `.obsidian/` an. Nur `workspace*` ignorieren, sonst gehen Plugin-Einstellungen mit. [Vermutung]

**Variante B: Vault bleibt, Claude Code bekommt Zusatzzugriff.**
- Beim Start: `claude --add-dir "<Pfad zu D&D Tool>"` oder in der Sitzung `/add-dir "<Pfad>"`. [Sicher] Das gibt Dateizugriff unter denselben Berechtigungsregeln wie im Projektordner.
- [Sicher] Die `CLAUDE.md` aus einem Zusatzordner wird standardmäßig nicht geladen. Die Regeldatei muss deshalb im Repo liegen.
- [Sicher] Ein dauerhafter Eintrag geht über `additionalDirectories` in den Einstellungen, gibt dann aber nur Dateizugriff.
- Nachteil: Der Vault hat kein Git. Claude kann Planungsdateien ändern, ohne dass du es zurückrollen kannst, außer Obsidian-Versionsverwaltung oder ein eigenes Git im Vault.
- Pfad enthält Leerzeichen und `&`, immer in Anführungszeichen setzen.

- [x] Variante gewählt: A oder B (Antwort unten)

Antwort Emil: Variante A

## 6. CLAUDE.md einsetzen
- [x] [[CLAUDE.md Entwurf]] geprüft und freigegeben (Haken dort)
- [x] Text unterhalb der Linie als `CLAUDE.md` in den Repo-Root kopiert
- [x] Pfade in der Pflichtlektüre an die gewählte Variante angepasst

## 7. Einstellungen
Öffnen: `Strg+,` (macOS `Cmd+,`), dann Erweiterungen, Claude Code.

| Einstellung | Wert | Grund |
|---|---|---|
| `initialPermissionMode` | `plan` | [Sicher] Im Plan-Modus beschreibt Claude, was es tun will, und wartet auf Genehmigung. Der Plan öffnet als Markdown, Inline-Kommentare sind möglich. Passt zum Workflow in der CLAUDE.md. |
| `autosave` | `true` (Standard) | [Sicher] Dateien werden vor Lesen und Schreiben gespeichert |
| `allowDangerouslySkipPermissions` | aus lassen | [Sicher] Dient nur für Sandboxes ohne Internet, nicht für dein Projekt |
| `respectGitIgnore` | `true` (Standard) | [Sicher] Hält `assets/` und `.venv/` aus der Suche |

Optional: Schutz für Emils Dateien. [Wahrscheinlich] Über Berechtigungsregeln in `.claude/settings.json` lassen sich Pfade für Schreibzugriff sperren (z. B. `assets/`). Die genaue Syntax prüft Claude vor dem Eintragen in der Dokumentation zu Berechtigungen.

- [x] Plan-Modus als Standard gesetzt
- [ ] Wunsch zum Schutz von `assets/` (ja/nein): Antwort Emil:

## 8. Optional: Claude im VS-Code-Terminal
[Sicher] Die Erweiterung bringt eine eigene Kopie von Claude Code mit, legt aber den Befehl `claude` nicht in den PATH. Du brauchst die eigenständige Installation nur für `claude` im Terminal, `claude mcp add` und `claude --resume`.

Installation (Natives Windows, PowerShell, kein Administrator nötig):

```
irm https://claude.ai/install.ps1 | iex
```

macOS, Linux, WSL:

```
curl -fsSL https://claude.ai/install.sh | bash
```

Danach Terminal neu starten und mit `claude` anmelden. [Wahrscheinlich] Für dein Projekt ist die Erweiterung allein ausreichend.

- [x] CLI installiert (optional) oder bewusst übersprungen

## 9. Funktionstest vor dem ersten echten Auftrag
Im Panel (Plan-Modus) senden, ohne dass etwas geändert werden darf:

> Lies CLAUDE.md und die Dateien im Planungsordner. Fasse in zehn Zeilen zusammen: Projektziel, aktuelle Phase, offene Haken von Emil. Ändere nichts.

Erwartung: Claude nennt Phase 0, die Beamer-Anforderung, den Stack-Vorschlag und die offenen Freigaben, ohne Dateien anzufassen.

- [x] Test bestanden
- [ ] Checkpoints getestet: Mauszeiger über eine Nachricht, Option "Code hier zurückspulen" ist sichtbar [Sicher] Damit kannst du Änderungen von Claude zurückrollen. Ergänzend zu Git, nicht als Ersatz.

## 10. Erster echter Auftrag: Prototyp Phase 0
Nur starten, wenn in [[Implementierungsroadmap]] die Phase-0-Voraussetzungen stehen. Vorschlag für den Auftrag:

> Aufgabe Phase 0: Prototyp mit PySide6. Eine Szene, zwei Fenster. Das zweite Fenster soll im Vollbild auf dem zweiten Bildschirm starten. Lade eine Karte aus assets/. Mach zuerst einen Plan, ändere nichts ohne meine Freigabe.

Abnahmekriterium siehe [[Implementierungsroadmap]].

## 11. Nützliche Bedienung
[Sicher] aus der Dokumentation:
- `Alt+K` (macOS `Option+K`): @-Verweis auf Datei und markierte Zeilen einfügen
- `Strg+Esc` (macOS `Cmd+Esc`): Fokus zwischen Editor und Claude wechseln
- `/usage`: Verbrauch und Konto anzeigen
- `/compact`: Kontext verkleinern, wenn das Gespräch lang wird
- Sitzungsverlauf oben im Panel: frühere Gespräche fortsetzen
- Mehrere Gespräche: "In neuer Registerkarte öffnen" in der Befehlspalette

## 12. Fehlerbehebung
[Sicher] aus der Dokumentation:
- Spark-Symbol fehlt: Datei öffnen (nur Ordner reicht nicht), VS-Code-Version prüfen, "Developer: Reload Window", andere KI-Erweiterungen testweise deaktivieren, Arbeitsbereich als vertrauenswürdig markieren.
- Claude antwortet nie: Internetverbindung prüfen, neues Gespräch starten, `claude` im Terminal für genauere Fehlermeldungen.
- macOS: `Cmd+Esc` tut nichts: Game-Overlay-Kürzel in den Systemeinstellungen abschalten.

## Quellen
- VS-Code-Erweiterung: https://code.claude.com/docs/de/vs-code
- Installation: https://code.claude.com/docs/en/setup

## Freigabe durch Emil
- [ ] Anleitung verständlich und vollständig
- [x] Alle Schritte 1 bis 9 durchgeführt

Anmerkungen Emil:

## Auswertung (Claude, 2026-11-13)
Umgesetzt (Claude, 2026-11-13):
- Python 3.14.0 und Git sind vorhanden. Korrektur zu Abschnitt 0: [Sicher] PySide6 unterstützt Python 3.14 laut offiziellen Release Notes. Die frühere [Vermutung] ist damit geklärt. Festgehalten als E-020.
- Abo vorhanden, Anmeldung der Erweiterung ist damit möglich.
- Offen bleibt das Betriebssystem. Die Befehle in Schritt 2 und 8 sind für Windows und macOS/Linux angegeben, du nimmst den passenden Teil.
- Ohne Beamer: Für Schritt 10 (Prototyp) reicht ein zweiter Bildschirm oder der Fenstermodus (E-019).
- Variante A oder B (Schritt 5) ist noch offen. Vorschlag in [[Offene Fragen]] Q-07: mit Variante A starten, weil sie umkehrbar ist.

## Auswertung (Claude, 2026-11-13, zweite Durchsicht)
Umgesetzt (Claude, 2026-11-13):
- Betriebssystem Windows 11 (E-023). Für dich gelten in Schritt 2 und 8 nur die PowerShell-Befehle.
- Korrektur zu Schritt 2: Das Modul `io` heißt `storage` (E-021). Die Baumdarstellung oben ist damit an dieser Stelle veraltet. Maßgeblich ist der Prompt für Claude Code aus dem Chat vom 2026-11-13 und die [[Architektur]].
- Schritt 1: VS Code und die Python-Erweiterung sind erledigt. Offen ist, `dnd-tool` als Ordner zu öffnen statt `VTT-Code`. Sonst liest Claude Code die `CLAUDE.md` nicht zuverlässig beim Start.
- Schritt 2: Das Repo existiert. Die Korrektur der Struktur (verschachtelte Module, `.gitignore` im falschen Ordner) übernimmt Claude Code mit dem gelieferten Prompt.
- Schritt 5: weiterhin offen (Q-07).
- Schritt 6: Im Repo liegt bereits eine `CLAUDE.md`. Ersetze ihren Inhalt durch die aktuelle Fassung aus dem [[CLAUDE.md Entwurf]].

## Auswertung (Claude, 2026-11-14, dritte Durchsicht)
Umgesetzt (Claude, 2026-11-14):
- Schritte 1 bis 8 sind abgehakt. Variante A ist als E-025 festgehalten, der Text zu Variante B in Schritt 5 ist damit nur noch Referenz.
- Abweichung: Die Planung liegt in `docs/D&D Tool/`, nicht direkt in `docs/`. Die Pfade der Pflichtlektüre in der Repo-`CLAUDE.md` stimmen deshalb nicht. Korrigierte Fassung im [[CLAUDE.md Entwurf]]. Ordnername mit `&` siehe [[Offene Fragen]] Q-15.
- Korrektur zu Schritt 2: [Sicher] Ein `.gitignore`-Muster mit `/` in der Mitte gilt nur relativ zum Ordner der `.gitignore`. `.obsidian/workspace*` greift deshalb nicht für `docs/D&D Tool/.obsidian/`. Ersetze die Zeile durch:

```
**/.obsidian/workspace*
```

- [x] `.gitignore` angepasst
- Schritt 9 (Funktionstest) erst ausführen, wenn die neue `CLAUDE.md` im Repo liegt. Der Test prüft dann gleich, ob Claude Code die Pflichtlektüre findet.
- Offen: Wunsch zum Schutz von `assets/` in Schritt 7.

## Planungsordner umbenennen (E-029)
1. Obsidian schließen.
2. In der PowerShell:

```
cd C:\dnd-tool\docs
Rename-Item -LiteralPath "D&D Tool" -NewName "planung"
```

3. Obsidian öffnen, "Ordner als Vault öffnen" wählen, `C:\dnd-tool\docs\planung` auswählen. Den alten Vault-Eintrag in der Vault-Liste entfernen.
4. Neue Fassung aus dem [[CLAUDE.md Entwurf]] ins Repo als `CLAUDE.md` kopieren.
5. Claude Bescheid geben. Der bisherige Ordnerzugriff gilt für den alten Pfad und muss neu angefordert werden.

[Wahrscheinlich] Die Wikilinks bleiben gültig, weil sie nur Dateinamen nutzen. [Sicher] Git erkennt die Umbenennung beim nächsten `git add` über den Dateiinhalt, ein `git mv` ist nicht nötig.

- [x] Ordner umbenannt und in Obsidian neu geöffnet

Umgesetzt (Claude, 2026-11-14): Umbenennung geprüft, `docs/planung/` existiert, der alte Ordner ist weg. Offen bleiben: neue `CLAUDE.md` ins Repo kopieren und `.gitignore` korrigieren. [Sicher] `docs/planung/.obsidian/workspace.json` ist im ersten Commit enthalten, weil das alte Muster nicht greift. Nach der Korrektur der `.gitignore` muss die Datei zusätzlich aus Git entfernt werden: `git rm --cached "docs/planung/.obsidian/workspace.json"`. Die Datei auf der Platte bleibt dabei erhalten.

Umgesetzt (Claude, 2026-11-14, Funktionstest): Test aus Schritt 9 bestanden. Claude Code fand `CLAUDE.md` und `docs/planung/`, nannte Phase 0, E-027 und die offenen Haken, ohne etwas zu ändern. Abgewählte Alternativen (Q-09, Q-15, Tasks-Plugin) hat es richtig als entschieden erkannt. Deine Haken zu Test, Schritten 1 bis 9 und `.gitignore` sind quittiert. Offen: Checkpoint-Test, "Anleitung verständlich", Schutz von `assets/`.
