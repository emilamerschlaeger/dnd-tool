---
zweck: Einstiegspunkt des Projekts mit Dateiübersicht, Zuständigkeiten und Grundregeln für die Zusammenarbeit
sichtbarkeit: intern - Claude und Emil lesen und bearbeiten gemeinsam
---
# D&D Tool – Projektübersicht

Eigenbau eines abgespeckten Virtual Tabletop (VTT) in Python für eine D&D-Kampagne vor Ort. Die Karte läuft per Beamer an der Wand, jedes Mal wenn physisch eine Karte nötig wäre (Kampf und Dungeon-Erkundung).

Stand: 2026-11-14, Phase 0 (Klärung und Prototyp). Repo unter `C:\dnd-tool` (E-024), Planung im Repo unter `docs/planung/` (E-025, E-029). Erster Commit am 2026-11-14, `CLAUDE.md` im Repo. Noch kein Feature-Code. Beamer erst ab Mitte Januar verfügbar, Entwicklung bis dahin im Fenstermodus (E-019).

## Dateien

| Datei | Zweck | Pflege |
|---|---|---|
| [[Vision und Ziele]] | Warum, für wen, Termine, Nicht-Ziele, Erfolgskriterien | Emil entscheidet, Claude entwirft |
| [[Features und Integrationen]] | Alle Features mit ID, Phase und Aufwand | Emil entscheidet, Claude pflegt Struktur |
| [[Implementierungsroadmap]] | Phasen, Meilensteine, Abnahmekriterien | Claude pflegt Status, Emil gibt Phasen frei |
| [[Architektur]] | Technische Struktur, Datenmodell, Module | Claude entwirft, Emil gibt frei |
| [[Entscheidungslog]] | Jede Weichenstellung mit Datum und Begründung | Beide |
| [[Kartenbestand]] | Testkarten mit Eckdaten | Emil trägt ein |
| [[Offene Fragen]] | Ungeklärtes, das Entscheidungen blockiert | Beide |
| `CLAUDE.md` (Repo-Root) | Arbeitsregeln, Rolle und Arbeitsstil für Claude Code, einzige Quelle (E-036) | Claude Code schlägt vor, Emil gibt im Chat frei |
| [[Einrichtung Claude Code]] | Anleitung für VS Code, Claude Code, Repo und Python | Claude pflegt, Emil führt durch |
| [[Bearbeitungslog]] | Aktueller Arbeitsstand: was läuft gerade, in welchem Schritt | Claude |
| [[Änderungslog]] | Chronik bis zum ersten Commit, danach geschlossen (E-015) | Claude |

## Grundregeln

1. Neue Features und Prioritäten ändern nur Emil. Claude schlägt vor.
2. Jede Weichenstellung kommt in den [[Entscheidungslog]], bevor sie umgesetzt wird.
3. Nach jedem Arbeitsschritt: [[Bearbeitungslog]] aktualisieren. Die Änderungschronik läuft über Git-Commits (E-015). Bis zum ersten Commit ergänzt Claude weiter das [[Änderungslog]].
4. Behauptungen mit Konfidenz-Tag: [Sicher], [Wahrscheinlich], [Vermutung].
5. Der Vault ist kein Backup. Der Code liegt in Git, die Planungsdateien sollten ebenfalls ins Repo oder in ein eigenes Git (Q-07).

## Kommunikationsregeln

Damit klar ist, wo Emil etwas beantwortet oder freigegeben hat, gilt in allen Dateien dieselbe Konvention.

| Element | Bedeutung |
|---|---|
| `- [ ]` | offen. Wartet auf Emil, außer die Zeile endet mit `(Claude)` |
| `- [x]` | erledigt oder freigegeben |
| `Antwort Emil:` | Emil schreibt direkt dahinter. Leer heißt unbeantwortet |
| `Anmerkungen Emil:` | Freitextfeld am Ende jedes Dokuments für Korrekturen und Wünsche |
| `Rückfrage Claude:` | Claude stellt eine Frage. Emil antwortet in der Zeile `Antwort Emil:` darunter |
| `Umgesetzt (Claude, Datum):` | Claude quittiert, was es aus einer Antwort oder Anmerkung gemacht hat |

Regeln:
1. Ohne gesetzten Haken gilt eine Freigabe als **nicht erteilt**. Claude setzt dann nichts um.
2. Claude setzt nie einen Haken, der Emil gehört, und füllt nie ein Feld `Antwort Emil:` selbst aus. Das gilt auch, wenn die Entscheidung an anderer Stelle bereits gefallen ist.
3. Claude hakt nur Zeilen ab, die mit `(Claude)` markiert sind.
4. Zu Beginn jeder Arbeitssitzung sucht Claude in `docs/planung/` nach offenen Haken und ausgefüllten Antwortfeldern und fasst zusammen, was sich geändert hat.
5. Wenn Emil eine Freigabe zurücknehmen will, entfernt er den Haken und schreibt den Grund in `Anmerkungen Emil:`.
6. Ändert Claude Inhalt, den Emil bereits freigegeben hat, kommt die Änderung in einen eigenen Abschnitt mit eigenem Haken, damit bestehende Freigaben gültig bleiben.
7. Entscheidet Emil etwas im Chat statt in der Datei, trägt Claude es mit der Quelle "Entscheidung Emil im Chat" in den [[Entscheidungslog]] ein und quittiert es an der betroffenen Stelle. Das Feld `Antwort Emil:` bleibt trotzdem leer.
8. Nach Emils Haken an einer Änderung im [[CLAUDE.md Entwurf]] schreibt Claude den Text unter der Linie 1:1 in die Repo-`CLAUDE.md` und hakt die Zeile mit `(Claude)` ab. Ohne Haken bleibt die Repo-Datei unverändert. Den Commit macht Emil (Entscheidung Emil im Chat, E-030).

## Freigaben im Chat (E-031, gilt ab 2026-11-14)
Grund: Obsidian überschreibt Claudes Änderungen mit alten Ständen, sobald Emil dort Haken setzt. Dieser Abschnitt ersetzt die Regeln 1, 2, 3, 5 und 7 oben. Die Tabelle der Elemente und die Regeln 4, 6 und 8 gelten weiter.
1. Emil gibt Freigaben und Antworten im Chat. Claude überträgt sie in die Dateien.
2. Claude setzt einen Haken nur nach ausdrücklicher Freigabe im Chat, nie aus eigener Schlussfolgerung. Vermerk am Zeilenende: `(Emil im Chat, Datum)`.
3. Antworten trägt Claude hinter `Antwort Emil:` ein, mit demselben Vermerk.
4. Ohne Freigabe im Chat gilt eine Freigabe als nicht erteilt. Claude setzt dann nichts um.
5. Freigaben nimmt Emil im Chat zurück. Claude entfernt den Haken und notiert den Grund.
6. Obsidian dient Emil nur zum Lesen. Bearbeitet er doch eine Datei, sagt er es Claude, damit Claude vorher neu einliest.
7. Claude fasst offene Haken und Rückfragen zu Sitzungsbeginn im Chat zusammen, damit Emil sie dort beantwortet.
8. Seit E-035 ist "Claude" in allen Regeln Claude Code, und "Chat" ist der Chat mit Claude Code.

## Nachtrag (Claude, 2026-11-14): Regel 8 hinfällig
Regel 8 der Kommunikationsregeln (Übertragung aus dem CLAUDE.md Entwurf) ist seit E-036 hinfällig, weil der Entwurf abgeschafft und mit `git rm` entfernt ist. Der Satz in "Freigaben im Chat", dass Regel 8 weiter gilt, ist damit überholt. Es gelten weiter die Regeln 4 und 6.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-14)

## Freigabe dieses Dokuments
- [x] Projektübersicht und Kommunikationsregeln von Emil geprüft und freigegeben
- [x] Neue Regeln 6 und `Umgesetzt (Claude, Datum):` geprüft
- [x] Neue Regel 7 (Entscheidungen im Chat) geprüft

Anmerkungen Emil:

## Offene Punkte anzeigen (Plugin "Tasks")
Entscheidung Emil: kein Plugin. Claude fasst offene Punkte zu Sitzungsbeginn zusammen.
- [ ] Plugin gewünscht und eingerichtet (Emil)
- [x] Plugin nicht gewünscht, Claude fasst offene Punkte weiter zu Sitzungsbeginn zusammen

Falls du es später doch willst: Community-Plugins aktivieren, "Tasks" installieren und diesen Block in eine Notiz setzen:

```tasks
not done
path includes D&D Tool
description does not include (Claude)
group by filename
```

Umgesetzt (Claude, 2026-11-13): Stand aktualisiert, Dateitabelle um [[Einrichtung Claude Code]] ergänzt, Grundregel 3 nach E-015 angepasst, Kommunikationsregeln um Quittierung und Regel 6 ergänzt, Plugin-Abschnitt nach deiner Entscheidung gekürzt.

Umgesetzt (Claude, 2026-11-13, zweite Durchsicht): Stand aktualisiert (Repo angelegt, E-019 gültig). Regel 7 für Entscheidungen im Chat neu, mit eigenem Haken. Anlass: Die Entscheidung für `storage` kam im Chat, das Antwortfeld im [[Bearbeitungslog]] blieb leer.

Umgesetzt (Claude, 2026-11-14, dritte Durchsicht): Stand aktualisiert. Haken zu Regel 7 ausgewertet. Grundregel 5 ist mit E-025 umgesetzt: Die Planung liegt im Repo und ist durch Git geschützt, sobald sie committet ist.

Umgesetzt (Claude, 2026-11-14, vierte Durchsicht): Stand um E-029 ergänzt.

Umgesetzt (Claude, 2026-11-14, nach dem ersten Commit): Stand aktualisiert. Die Änderungschronik läuft ab jetzt nur noch über Git (E-015). Grundregel 3 gilt damit ohne Übergang.

Umgesetzt (Claude, 2026-11-14): Regel 8 nach deiner Entscheidung im Chat (E-030). Dateitabelle angepasst. Kein eigener Haken nötig, weil die Entscheidung von dir stammt.

Umgesetzt (Claude, 2026-11-14): Abschnitt "Freigaben im Chat" nach deiner Entscheidung im Chat (E-031). Pfad in Regel 4 auf `docs/planung/` korrigiert.

Umgesetzt (Claude, 2026-11-14): Kommunikation läuft ab jetzt über Claude Code (E-035). Der CLAUDE.md Entwurf ist abgeschafft (E-036), Regel 8 der Kommunikationsregeln ist damit hinfällig.
