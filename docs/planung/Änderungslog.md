---
zweck: Festhalten von vorgenommenen Änderungen nach jedem Bearbeitungsschritts mit Zeitstempel der Bearbeitung und Angabe der vorgenommenen Änderungen
sichtbarkeit: intern - dient Claude als Arbeitsdokument, zur Bearbeitung freigegeben
---

## 2026-11-12
- Neu angelegt: [[Projektübersicht]], [[Vision und Ziele]], [[Architektur]], [[Entscheidungslog]], [[Kartenbestand]], [[Offene Fragen]], [[CLAUDE.md Entwurf]]
- [[Features und Integrationen]]: Inhalt vollständig übernommen, umstrukturiert mit Feature-IDs, Phasen und Aufwand pro Karte. Neue Features: K4, K7, B1, B2, F1, W4. Streichung: W5 (automatische Wanderkennung)
- [[Implementierungsroadmap]]: erstmals gefüllt mit Phase 0 bis 3
- Freigaben im Frontmatter aller vier Ursprungsdateien wurden von Emil auf "zur Bearbeitung freigegeben" gesetzt

- 2026-11-12, Kommunikationskonvention: Abschnitt "Kommunikationsregeln" in [[Projektübersicht]] ergänzt (Haken, `Antwort Emil:`, `Anmerkungen Emil:`, `Rückfrage Claude:`)
- Abschnitt "Freigabe durch Emil" mit Haken und Anmerkungsfeld angehängt an: [[Projektübersicht]], [[Vision und Ziele]], [[Architektur]], [[Entscheidungslog]], [[Features und Integrationen]], [[Kartenbestand]]
- [[Offene Fragen]]: von Tabelle auf Einzelabschnitte mit Haken und Antwortfeld je Frage umgestellt, Inhalt unverändert
- [[Implementierungsroadmap]]: Freigabe- und Abnahmehaken pro Phase ergänzt, Aufgaben in Phase 0 mit Zuständigkeit versehen
- [[CLAUDE.md Entwurf]]: Freigabeblock oberhalb der Linie ergänzt, Regel zu Haken und Antwortfeldern in den Repo-Text aufgenommen, Sprachregel fest eingetragen (wartet auf Bestätigung durch Q-10)

- 2026-11-12, Tasks-Plugin bewertet: Abschnitt "Offene Punkte anzeigen" in [[Projektübersicht]] ergänzt, inklusive fertigem Abfrageblock und Haken zur Entscheidung
- Neu angelegt: [[Einrichtung Claude Code]] (Voraussetzungen, Repo, Erweiterung, Login, Planungsdateien für Claude Code, Einstellungen, Funktionstest, Phase-0-Auftrag, Fehlerbehebung). Quelle: offizielle Claude-Code-Dokumentation
- [[Projektübersicht]]: Verweis auf die neue Datei ergänzt

## 2026-11-13, Auswertung von Emils erster Durchsicht
- [[Entscheidungslog]]: E-011 bis E-020 neu (Termine, Lernziel, Quadratraster, 14 Tokens, Chronik über Git, Sprache, Wanderkennung als letzte Erweiterung, Stack vorläufig, Start ohne Beamer als Vorschlag, Python 3.14). E-009 auf "ersetzt durch E-017" gesetzt. Freigabeliste um E-019 und E-020 ergänzt
- [[Offene Fragen]]: Quittierungen zu Q-01, Q-02, Q-05, Q-06, Q-08, Q-09, Q-10. Stand zu Q-04, Vorschlag zu Q-07. Neu: Q-11 Ersatzbildschirm, Q-12 Umfang "fertig", Q-13 Engpässe
- [[Vision und Ziele]]: Nebenziel nach Q-02, Abschnitt "Termine und Verfügbarkeit" neu mit eigenem Haken, Nicht-Ziel Wanderkennung angepasst
- [[Architektur]]: Frontmatter repariert (YAML-Fehler durch Doppelpunkt), Python 3.14, Quadratraster, Fenstermodus, Abschnitt Anzeige-Einstellungen neu, Teststrategie und Risiken für den Start ohne Beamer
- [[Features und Integrationen]]: B3 als Vorschlag neu, B1 mit Fenstermodus, W5 nach "Später", Akzeptanzkriterien mit 14 Tokens
- [[Implementierungsroadmap]]: Meilensteine M0 bis M5, getrennte Beamer-Abnahme, Phasenregel 4
- [[Kartenbestand]]: Gittertyp entfernt, Bildschirm-Test und Beamer-Test getrennt
- [[CLAUDE.md Entwurf]]: an alle neuen Entscheidungen angepasst. Ein versehentlich von Claude gesetzter Haken (Sprachregel) wurde sofort zurückgenommen und die Regel dazu verschärft
- [[Projektübersicht]]: Stand, Dateitabelle, Grundregel 3, Kommunikationsregel 6 und Quittierung neu
- [[Einrichtung Claude Code]]: Auswertung der Antworten aus Abschnitt 0
- Übergang nach E-015: Dieses Log wird bis zum ersten Commit weitergeführt und dann geschlossen

## 2026-11-13, Auswertung von Emils zweiter Durchsicht
- [[Entscheidungslog]]: E-004, E-019, E-020 auf gültig. Neu: E-021 (`storage` statt `io`, Entscheidung im Chat), E-022 (getrennte Kameras), E-023 (Windows 11)
- [[Offene Fragen]]: Quittierungen zu Q-11 und Q-13, Stand zu Q-03, Q-04 und Q-07 aktualisiert, neue Frage Q-14 (Monitor als zweiter Bildschirm am Laptop)
- [[Architektur]]: `storage`, Windows 11, neuer Abschnitt "Ansichten und Kamera" mit eigenem Haken, Teststrategie und Risiken nach Q-11 und Q-14
- [[Features und Integrationen]]: K5, B1, B2, B3 an E-022 und Q-11 angepasst
- [[Implementierungsroadmap]]: Meilensteine wegen Q-13 neu geschnitten (M1a vor dem Engpass, M1b danach), Phase 0 aktualisiert
- [[CLAUDE.md Entwurf]]: Modulliste, getrennte Kameras, Windows 11, Fenstermodus. Hinweis, die Repo-Datei neu zu befüllen
- [[Vision und Ziele]]: Nachtrag mit eigenem Haken (Regel 6)
- [[Einrichtung Claude Code]]: Auswertung, Korrektur `io` zu `storage`
- [[Projektübersicht]]: Stand aktualisiert, Kommunikationsregel 7 neu
- Unverändert und ohne Handlungsbedarf: [[Kartenbestand]] (noch leer)

## 2026-11-13, Repo-Ort
- [[Entscheidungslog]]: E-024 neu (Repo unter `C:\dnd-tool`, außerhalb von OneDrive)
- [[Bearbeitungslog]]: Prüfung des zweiten Repo-Plans eingetragen
- Hinweis zu E-015: Dieses Log wird mit dem ersten Commit im Repo geschlossen

## 2026-11-14, Auswertung von Emils dritter Durchsicht
- [[Entscheidungslog]]: E-025 (Planung im Repo, Variante A), E-026 (Feature T6 Notizen pro Token)
- [[Features und Integrationen]]: Freigabe quittiert, Nachtrag T6 mit eigenem Haken und Rückfrage
- [[Architektur]]: Kamera-Rahmen quittiert, Nachtrag Token-Notizen mit eigenem Haken
- [[CLAUDE.md Entwurf]]: Pfade der Pflichtlektüre korrigiert (`docs/D&D Tool/`), Feature-Datei ergänzt, Regeln zu `.obsidian/` und Token-Notizen. Eigener Freigabeabschnitt
- [[Offene Fragen]]: Q-07 quittiert, neu Q-15 (Ordnername mit `&`)
- [[Implementierungsroadmap]]: Meilenstein-Haken quittiert, Stand Phase 0, Hinweis auf T6
- [[Einrichtung Claude Code]]: Auswertung, Korrektur des `.gitignore`-Musters
- [[Vision und Ziele]]: Freigabevermerk aus der Überschrift entfernt, Quittierung
- [[Projektübersicht]]: Stand aktualisiert
- [[Bearbeitungslog]]: neuer Stand
- Unverändert: [[Kartenbestand]] (noch leer)

## 2026-11-14, Auswertung von Emils vierter Durchsicht
- [[Offene Fragen]]: Q-07, Q-12, Q-14, Q-15 quittiert. Nur Q-03 bleibt offen
- [[Entscheidungslog]]: E-027 (Umfang April), E-028 (Monitor als zweiter Bildschirm), E-029 (Ordner `docs/planung`). Status E-025 angepasst
- [[CLAUDE.md Entwurf]]: Planungsordner auf `docs/planung/`, Hinweis zur Reihenfolge beim Kopieren
- [[Einrichtung Claude Code]]: Anleitung zum Umbenennen mit Haken
- [[Implementierungsroadmap]]: Nachtrag zu M5, B1-Vollbild in M1a (Vorschlag mit Haken), Stand Phase 0
- [[Features und Integrationen]], [[Architektur]], [[Vision und Ziele]], [[Projektübersicht]]: Quittierungen
- [[Bearbeitungslog]]: neuer Stand
- Unverändert: [[Kartenbestand]]

## 2026-11-14, Abschluss
- Erster Commit im Repo ist erfolgt. Dieses Log ist damit geschlossen (E-015). Die Änderungschronik läuft ab jetzt über Git-Commits, der Arbeitsstand über das [[Bearbeitungslog]]
- Letzte Änderungen vor dem Schließen: Statusupdates in [[Entscheidungslog]], [[Projektübersicht]], [[Implementierungsroadmap]], [[Einrichtung Claude Code]], Kopfbereich im [[CLAUDE.md Entwurf]] wiederhergestellt
- Löschen dieser Datei nur auf Emils Wunsch
