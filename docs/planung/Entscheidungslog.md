---
zweck: Chronik aller Weichenstellungen im Projekt mit Datum, Entscheidung, Begründung und Status
sichtbarkeit: intern - Claude und Emil tragen gemeinsam ein, nie rückwirkend umschreiben, nur neue Einträge ergänzen. Nur die Statusspalte darf sich ändern (z. B. "ersetzt durch")
---
# Entscheidungslog

Format: ID, Datum, Entscheidung, Begründung, Status (gültig, vorläufig, ersetzt, Vorschlag).
Einträge mit Quelle "Antwort Emil", "Anmerkung Emil" oder "Entscheidung Emil im Chat" gelten ohne zusätzlichen Haken, weil Emil sie selbst getroffen hat.

| ID | Datum | Entscheidung | Begründung | Status |
|---|---|---|---|---|
| E-001 | 2026-11-12 | Eigenbau eines abgespeckten VTT in Python | Kein kostenloses VTT bietet alle gewünschten Funktionen, Emil will kein Geld ausgeben | gültig, bestärkt durch E-012 |
| E-002 | 2026-11-12 | Spielen vor Ort, Beamer an Wand oder Leinwand, kein Netzwerk | Emils Spielsituation, spart Netzwerkarchitektur | gültig |
| E-003 | 2026-11-12 | Beamer läuft bei Kampf und Dungeon-Erkundung | Immer wenn eine Karte physisch nötig wäre. Damit wird Fog of War zum Kernfeature | gültig |
| E-004 | 2026-11-12 | Eine Anwendung mit zwei Fenstern (DM, Spieler) | Einfachste Synchronisation ohne Netzwerk | gültig, technisch bestätigt im Prototyp Phase 0 |
| E-005 | 2026-11-12 | Stack PySide6 | Mehrere Views auf eine Szene, Multi-Screen-Unterstützung | vorläufig, siehe E-018 |
| E-006 | 2026-11-12 | Fertige Karten von Kreativen mit eingebranntem Grid, kein Kartenersteller | Kein Budget, unklare Spielhäufigkeit | gültig |
| E-007 | 2026-11-12 | Wände werden manuell eingezeichnet, `.dd2vtt`-Import als Bonus | Fertige Karten haben meist keine Wanddaten | gültig |
| E-008 | 2026-11-12 | Manueller Fog-Pinsel vor automatischer Sichtberechnung | Spielbarkeit früh, Rückfallebene dauerhaft nötig | gültig |
| E-009 | 2026-11-12 | Automatische Wanderkennung gestrichen | Eingebranntes Grid und Kartenstruktur stören Bilderkennung, Aufwand unverhältnismäßig | ersetzt durch E-017 |
| E-010 | 2026-11-12 | Planungsdateien im Vault, alle zur Bearbeitung durch Claude freigegeben | Emil will die Grundlage gemeinsam aufbauen | gültig |
| E-011 | 2026-11-13 | Termine: Session 1 wünschenswert Mitte bis Ende Januar 2027, keine Pflicht. Tool spätestens Anfang April 2027 fertig | Antwort Emil Q-01 | gültig. Was "fertig" heißt, klärt Q-12 |
| E-012 | 2026-11-13 | Spielbares Ergebnis hat Priorität. Lernen, Bauen und freie Erweiterbarkeit sind wesentlicher Bestandteil | Antwort Emil Q-02 | gültig |
| E-013 | 2026-11-13 | Nur Quadratraster, kein Hex | Antwort Emil Q-05 | gültig |
| E-014 | 2026-11-13 | Leistungsziel: 14 Tokens gleichzeitig (4 Spieler, bis 10 Monster) | Antwort Emil Q-06 | gültig |
| E-015 | 2026-11-13 | Chronik über Git-Commits, [[Änderungslog]] entfällt. [[Bearbeitungslog]] bleibt für den Arbeitsstand | Antwort Emil Q-09. Übergang: Das Änderungslog wird bis zum ersten Commit weitergeführt, weil der Vault noch kein Git hat, dann geschlossen | gültig. Änderungslog mit dem ersten Commit am 2026-11-14 geschlossen |
| E-016 | 2026-11-13 | Code-Bezeichner Englisch, Kommentare und Doku Deutsch | Antwort Emil Q-10 | gültig |
| E-017 | 2026-11-13 | Automatische Wanderkennung anhand von Strukturelementen nicht ausgeschlossen, sondern letzte Erweiterung, wenn alles andere funktioniert | Anmerkung Emil in [[Vision und Ziele]] | gültig, ersetzt E-009 |
| E-018 | 2026-11-13 | Stack und Modulaufteilung bleiben vorläufig und dürfen während der Entwicklung angepasst werden. Jede Anpassung bekommt einen eigenen Eintrag | Anmerkung Emil in [[Architektur]] | gültig |
| E-019 | 2026-11-13 | Entwicklung startet ohne Beamer. Bis Mitte Januar ersetzt ein zweiter Bildschirm oder der Fenstermodus den Beamer. Die Beamer-Abnahme wird ein eigener Meilenstein vor Session 1 | Beamer erst ab Mitte Januar verfügbar. Beamer-spezifische Werte (Helligkeit, Kontrast, Grid-Stärke, Zoom) werden als Einstellungen gebaut und später nur justiert | gültig (Haken Emil) |
| E-020 | 2026-11-13 | Python 3.14 als Entwicklungsversion | Auf Emils Rechner installiert. PySide6 unterstützt Python 3.14 laut offiziellen Release Notes | gültig (Haken Emil), technisch bestätigt im Prototyp Phase 0 |
| E-021 | 2026-11-13 | Modul `io` heißt `storage` | `io` überdeckt das gleichnamige Standardmodul von Python. Entscheidung Emil im Chat | gültig, Anpassung von E-018 |
| E-022 | 2026-11-13 | Zoom und Ausschnitt des Spielerfensters sind unabhängig vom DM-Fenster | Antwort Emil auf Rückfrage in [[Architektur]] | gültig |
| E-023 | 2026-11-13 | Entwicklungs- und Spielplattform ist ein Laptop mit Windows 11 | Antwort Emil in [[Einrichtung Claude Code]] | gültig |
| E-024 | 2026-11-13 | Repo liegt unter `C:\dnd-tool`, außerhalb von OneDrive, ohne Sonderzeichen im Pfad. Neu angelegt, alter Ordner entfernt | OneDrive-Sync von `.venv` und `.git` führt zu Dateisperren, `&` im Pfad bricht Werkzeuge. Entscheidung Emil im Chat | gültig |
| E-025 | 2026-11-14 | Planungsdateien liegen im Repo unter `docs/D&D Tool/` und werden dort als Obsidian-Vault geöffnet (Variante A, Q-07) | Antwort Emil in [[Einrichtung Claude Code]]. Eine Git-Historie für Code und Planung, Claude Code liest ohne Zusatzrechte | gültig. Ordner wird in `docs/planung` umbenannt (E-029) |
| E-026 | 2026-11-14 | Neues Feature T6: Notizen pro Token, nur für den DM sichtbar | Antwort Emil auf die Rückfrage in [[Features und Integrationen]] | gültig. Phase und Details als Vorschlag dort |
| E-027 | 2026-11-14 | "Fertig" Anfang April heißt: Phase 2 (Wände und automatische Sicht) abgeschlossen. Phase 3 ist Kür | Antwort Emil Q-12 | gültig |
| E-028 | 2026-11-14 | Der Monitor läuft am Laptop als erweiterter Bildschirm. B1 im Vollbild wird damit schon vor dem Beamer getestet | Antwort Emil Q-14 | gültig. Zuordnung zu M1a als Vorschlag in der [[Implementierungsroadmap]] |
| E-029 | 2026-11-14 | Planungsordner heißt `docs/planung` statt `docs/D&D Tool` | `&` im Pfad bricht Werkzeuge, wie schon bei E-024. Antwort Emil Q-15 | gültig, umgesetzt am 2026-11-14 |
| E-030 | 2026-11-14 | Claude schreibt freigegebene Fassungen des [[CLAUDE.md Entwurf]] selbst in die Repo-`CLAUDE.md`. Voraussetzung ist Emils Haken. Den Commit macht Emil | Spart den fehleranfälligen Kopierschritt (Anlass: alte Fassung im ersten Commit). Entscheidung Emil im Chat | gültig |

## Freigabe durch Emil
Haken setzen heißt: Entscheidung gilt. Ohne Haken bleibt sie ein Vorschlag von Claude.

- [x] E-001 Eigenbau in Python
- [x] E-002 Vor Ort, Beamer, kein Netzwerk
- [x] E-003 Beamer bei Kampf und Dungeon-Erkundung
- [x] E-004 Eine Anwendung, zwei Fenster
- [x] E-005 Stack PySide6
- [x] E-006 Fertige Karten, kein Kartenersteller
- [x] E-007 Wände manuell, `.dd2vtt` als Bonus
- [x] E-008 Manueller Fog zuerst
- [x] E-010 Planungsdateien für Claude zur Bearbeitung freigegeben
- [x] E-019 Start ohne Beamer, Ersatztest, Beamer-Abnahme als Meilenstein
- [x] E-020 Python 3.14

(E-009 ist durch E-017 ersetzt. E-011 bis E-018 und E-021 bis E-029 stammen aus deinen Antworten oder Entscheidungen und brauchen keinen Haken.)

Anmerkungen Emil:

Umgesetzt (Claude, 2026-11-13): Status von E-019 und E-020 nach deinen Haken auf gültig gesetzt. E-004 als gültig markiert, technische Bestätigung folgt im Prototyp. Neu: E-021 (`storage`), E-022 (Spielerfenster-Zoom unabhängig), E-023 (Windows 11).

Umgesetzt (Claude, 2026-11-14): E-025 (Planung im Repo) und E-026 (Feature T6) neu. Beide stammen aus deinen Antworten und brauchen keinen Haken.

Umgesetzt (Claude, 2026-11-14, vierte Durchsicht): E-027 (Umfang April), E-028 (Monitor als zweiter Bildschirm), E-029 (Ordner `docs/planung`) neu. Status von E-025 angepasst.

Umgesetzt (Claude, 2026-11-14, nach dem ersten Commit): Status von E-015 (Änderungslog geschlossen) und E-029 (Ordner umbenannt) aktualisiert.

Umgesetzt (Claude, 2026-11-14): E-030 neu.
