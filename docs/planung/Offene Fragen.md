---
zweck: Ungeklärte Fragen, die Entscheidungen oder Planung blockieren, mit Antwortfeld und Haken je Frage
sichtbarkeit: intern - Claude und Emil bearbeiten gemeinsam. Emil beantwortet in den Feldern "Antwort Emil", Claude trägt die Entscheidung danach in den Entscheidungslog ein
---
# Offene Fragen

Konvention seit E-031: Antwort im Chat geben, Claude trägt sie hinter `Antwort Emil:` ein und setzt den Haken. Regeln siehe [[Projektübersicht]].
Stand der Auswertung durch Claude: 2026-11-14, vierte Durchsicht.

Noch offen: Q-03. Q-04 ist bis auf die Beamer-Daten erledigt, die erst im Januar nötig sind. Alle anderen Fragen sind beantwortet.

## Q-01 Zeitbudget
Wie viele Stunden pro Woche kannst du realistisch investieren, und gibt es ein Zieldatum für Session 1?
Blockiert: Zeitplan der [[Implementierungsroadmap]].
- [x] beantwortet

Antwort Emil: Kann ich pauschal nicht sagen, spielen Mitte Ende Januar wäre schön ist aber keine Pflicht, spätestens Anfang April muss das Tool fertig sein

Umgesetzt (Claude): Termine in E-011 und als Meilensteine in der [[Implementierungsroadmap]]. Stunden pro Woche bleiben offen, deshalb sind alle Zeitangaben dort [Vermutung].

## Q-02 Rolle des Lernens
Ist Lernen und Bauen ein eigenes Ziel, oder zählt nur das spielbare Ergebnis? Davon hängt ab, ob Alternativen wie Foundry VTT oder Owlbear Rodeo ernsthaft zu prüfen sind.
- [x] beantwortet

Antwort Emil: Am Ende ist ein spielbares Ergebnis die Priorität, aber Lernen und Bauen sind wesentlicher Bestanteil und die Möglichkeit frei Dinge ergänzen oder ändern zu können

Umgesetzt (Claude): E-012, [[Vision und Ziele]] angepasst. Alternativen werden nicht weiter geprüft.

## Q-03 Karten für Session 1
Welche Karten brauchst du? Bitte in [[Kartenbestand]] eintragen.
Blockiert: Abnahme Phase 0.
- [x] Kartenbestand ausgefüllt (Emil im Chat, 2026-11-15)

Antwort Emil: Karten liegen in `assets/`, Ordner entsprechen den Sessions, Session 1 = Chapter 1. Quelle irrelevant, Lizenz frei verfügbar zum Download (Emil im Chat, 2026-11-15)

Hinweis (Claude, 2026-11-13): Für den Prototyp in Phase 0 reicht eine einzige Karte in `assets/`. Die vollständige Tabelle wird erst für die Abnahme von Phase 1 gebraucht.

## Q-04 Beamer und Laptop
Beamer: Modell, native Auflösung, Helligkeit (Lumen). Laptop: Betriebssystem, Python-Version, Anschluss (HDMI, USB-C).
Blockiert: Prototyp in Phase 0.
- [ ] beantwortet

Antwort Emil:

Stand (Claude, 2026-11-13): Windows 11, Python 3.14.0 und Git bekannt aus [[Einrichtung Claude Code]] (E-023). Offen: Anschluss des Laptops. Beamer-Daten erst ab Mitte Januar nötig, blockieren den Prototyp nicht (E-019).

## Q-05 Gittertyp
Nur Quadratraster, oder auch Hex-Karten?
Blockiert: Grid-Modell in [[Architektur]].
- [x] beantwortet

Antwort Emil: Nur Quadratraster,

Umgesetzt (Claude): E-013, [[Architektur]] angepasst.

## Q-06 Umfang pro Karte
Wie viele Spieler und wie viele Tokens (inklusive Monster) liegen höchstens gleichzeitig auf einer Karte?
Blockiert: Performance-Ziele.
- [x] beantwortet

Antwort Emil: 4 Spieler und Monster sollten bis zu 10 möglich sein also insgesamt 14 Token

Umgesetzt (Claude): E-014, Akzeptanzkriterium in [[Features und Integrationen]] (K2, T3). [Wahrscheinlich] 14 Tokens sind für Qt unkritisch. Relevant wird die Zahl erst bei der Sichtberechnung in Phase 2 (4 Sichtpolygone pro Bewegung).

## Q-07 Repo-Struktur
Liegen die Planungsdateien im Repo (z. B. `/docs`), oder bleibt der Vault getrennt? Claude Code liest nur, was im Repo oder per Verlinkung erreichbar ist.
Blockiert: Zugriff von Claude Code auf Roadmap und Logs.
- [x] beantwortet

Antwort Emil:  Planungsdateien liegen im Repo

Hinweis (Claude): Deine Anmerkung in [[Vision und Ziele]] sagt, dass der Ort der Planung offen ist. Vorschlag zur Entblockung: Mit Variante A starten (Planung in `docs/` im Repo, als Obsidian-Vault geöffnet). Das ist umkehrbar, und Git schützt die Planung sofort. Die Entscheidung zwischen Obsidian und reinen Git-Dateien kann später fallen, weil beides dieselben Markdown-Dateien sind.

Hinweis (Claude, 2026-11-13): Im Repo gibt es bereits einen Ordner `docs/`. Solange Q-07 offen ist, liest Claude Code die Pflichtlektüre aus der `CLAUDE.md` nicht, weil die Dateien dort fehlen. Das ist jetzt der wichtigste offene Punkt.

Umgesetzt (Claude, 2026-11-14): Entschieden über deine Antwort "Variante A" in [[Einrichtung Claude Code]], eingetragen als E-025. Das Antwortfeld oben bleibt leer (Regel 2). Setz den Haken, damit die Frage auch formal geschlossen ist. Folgefrage zum Ordnernamen in Q-15.

Umgesetzt (Claude, 2026-11-14, vierte Durchsicht): Haken und Antwort quittiert, bestätigt E-025.

## Q-08 Vorkenntnisse
Wie sicher bist du in Python und Qt? Das bestimmt, wie tief Claude Code erklären soll.
- [x] beantwortet

Antwort Emil: Vorkenntnisse in Python, Erklärung dürfen aber zusammenfassend gehalten werden, wenn ich etwas wissen will frage ich im Detail nach

Umgesetzt (Claude): Arbeitsstil im [[CLAUDE.md Entwurf]] ergänzt.

## Q-09 Logs zusammenlegen
Vorschlag Claude: [[Bearbeitungslog]] bleibt für den Arbeitsstand, die Chronik übernimmt Git. [[Änderungslog]] entfällt dann. Alternativ beide behalten.
- [x] Vorschlag angenommen
- [ ] beide Logs bleiben

Antwort Emil:

Umgesetzt (Claude): E-015. Übergang: Das Änderungslog läuft bis zum ersten Commit weiter, weil der Vault noch kein Git hat. Danach wird es mit einem Schlusseintrag geschlossen. Löschen nur auf deinen Wunsch.

## Q-10 Sprache im Code
Vorschlag Claude: Bezeichner Englisch, Kommentare und Doku Deutsch.
- [x] Vorschlag angenommen

Antwort Emil:

Umgesetzt (Claude): E-016.

## Q-11 Ersatz für den Beamer
Hast du bis Mitte Januar einen zweiten Bildschirm oder einen Fernseher mit HDMI, an dem das Spielerfenster laufen kann? [Wahrscheinlich] Ein Fernseher kommt dem Beamer bei Größe und Abstand näher als ein Monitor.
Blockiert: Abnahme von B1 (Vollbild auf zweitem Bildschirm) vor Januar.
- [x] beantwortet

Antwort Emil: Ich hab nur ein Monitor, könnte da aber ein zweites Fenster aufmachen für Testzwecke

Umgesetzt (Claude, 2026-11-13): Fenstermodus ist der Standard für die Entwicklung. Die Abnahme von B1 (Vollbild auf zweitem Bildschirm) wandert in die Beamer-Abnahme (M2), siehe [[Implementierungsroadmap]]. Rückfrage dazu in Q-14.

## Q-12 Bedeutung von "fertig" Anfang April
Welche Phase muss Anfang April abgeschlossen sein? Vorschlag Claude: Phase 2 (Wände und automatische Sicht) ist Pflicht, Phase 3 ist Kür.
Blockiert: Zeitplan nach Januar.
- [x] beantwortet

Antwort Emil: Vorschlag Claude korrekt

Umgesetzt (Claude, 2026-11-14): E-027. Bis Anfang April ist Phase 2 Pflicht, Phase 3 ist Kür. Eingetragen in [[Implementierungsroadmap]] und [[Vision und Ziele]].

## Q-13 Stunden und Engpässe
Gibt es Zeiträume bis April, in denen du kaum Zeit hast (z. B. Prüfungsphase, Feiertage)? Eine grobe Angabe reicht, z. B. "Dezember gut, Februar kaum".
Blockiert: Belastbarkeit der Meilensteine.
- [x] beantwortet

Antwort Emil: Die letzten beiden Dezemberwochen und die erste Januarwoche ist schwierig

Umgesetzt (Claude, 2026-11-13): Der bisherige Meilenstein M1 "Anfang Januar" fiel genau in diese Lücke. Neuer Vorschlag in der [[Implementierungsroadmap]]: Phase 1 in M1a (Kern bis Mitte Dezember) und M1b (Rest ab zweiter Januarwoche) geteilt. Wartet auf deinen Haken dort.

## Q-14 Laptop plus Monitor (neu)
Du entwickelst auf einem Laptop (E-023) und hast einen Monitor. Kannst du den Monitor an den Laptop anschließen und unter Windows als erweiterten Bildschirm nutzen (`Win+P`, "Erweitern")? Dann hast du zwei Bildschirme, und B1 (Vollbild auf dem zweiten Bildschirm) lässt sich schon jetzt testen, nicht erst mit dem Beamer.
Blockiert: frühe Abnahme von B1.
- [x] beantwortet

Antwort Emil: ja

Umgesetzt (Claude, 2026-11-14): E-028. B1 (Vollbild auf zweitem Bildschirm) wird mit dem Monitor geprüft. Vorschlag in der [[Implementierungsroadmap]]: Abnahme schon in M1a statt erst in M2.

## Q-15 Ordnername `D&D Tool` im Repo (neu)
Die Planung liegt jetzt unter `C:\dnd-tool\docs\D&D Tool\`. E-024 hat den Repo-Ort bewusst ohne `&` gewählt, weil Sonderzeichen Werkzeuge brechen. Über den Ordnernamen ist das `&` zurück im Pfad. [Wahrscheinlich] In Anführungszeichen funktioniert es in PowerShell und Git. Es bleibt aber eine Fehlerquelle bei jedem Befehl und jedem Pfad in der `CLAUDE.md`.
Vorschlag Claude: Ordner in `docs/planung` umbenennen. Vorher Obsidian schließen, danach den Ordner neu als Vault öffnen. [Wahrscheinlich] Die Wikilinks bleiben gültig, weil sie nur Dateinamen nutzen.
Blockiert: endgültige Pfade in der `CLAUDE.md`.
- [x] Umbenennen in `docs/planung` (oder Wunschname unten)
- [ ] Name bleibt `D&D Tool`

Antwort Emil:

Umgesetzt (Claude, 2026-11-14): E-029. Pfade im [[CLAUDE.md Entwurf]] auf `docs/planung/` umgestellt. Das Umbenennen machst du selbst, Anleitung in [[Einrichtung Claude Code]]. Danach fordert Claude den Ordnerzugriff neu an.

## Q-16 Backup von Repo und Karten (neu, 2026-11-14)
Das Repo hat kein Remote, es liegt nur auf dem Laptop. Die Karten in `assets/` sind per `.gitignore` von Git ausgenommen, und Szenen verweisen nur auf sie (E-043). Ein Festplattenausfall kostet Code, Historie, Szenen und Karten.
Optionen: privates Repo auf GitHub (Karten weiter ausgenommen, wegen Größe und Rechten), regelmäßige Kopie des ganzen Ordners `C:\dnd-tool` auf USB-Stick oder externe Platte, oder beides.
Blockiert: nichts sofort. Klären spätestens vor der ersten echten Session (M3).
Stand (Emil im Chat, 2026-11-14): später angehen, als offener Punkt notiert.
- [x] entschieden und eingerichtet (Emil im Chat, 2026-11-17)

Antwort Emil: (im Chat, 2026-11-17) OneDrive ist eingerichtet. Sicherung beim Schließen des Tools abfragen und jederzeit per Hand. Hinweis bei alter Sicherung ja. Szenen reichen im ZIP.

Umgesetzt (Claude, 2026-11-17): Als E-060 und Feature S1 festgehalten, Plan im [[Bearbeitungslog]]. Der Haken "entschieden und eingerichtet" folgt nach dem Praxischeck.

## Freigabe dieses Dokuments
- [ ] Offene Fragen von Emil geprüft, fehlende Fragen ergänzt

Anmerkungen Emil:
