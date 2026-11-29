---
zweck: Gliederung der gewünschten Features in eine Roadmap zur geordneten Abarbeitung, mit Phasen, Meilensteinen, Abnahmekriterien, Status und Freigaben
sichtbarkeit: intern - dient Claude als Arbeitsdokument, zur Bearbeitung freigegeben. Phasenwechsel nur mit Emils Haken bei "Phase freigegeben"
---
# Implementierungsroadmap

Feature-IDs siehe [[Features und Integrationen]]. Konvention der Haken siehe [[Projektübersicht]]: Zeilen mit `(Claude)` hakt Claude ab, alle anderen gehören Emil.

## Freigabe der Roadmap
- [x] Phasen und Reihenfolge von Emil geprüft und freigegeben
- [x] Meilensteine geprüft (überarbeiteter Vorschlag vom 2026-11-13, siehe unten)

Anmerkungen Emil:

## Meilensteine (Vorschlag Claude, überarbeitet nach Q-13)
[Vermutung] Ohne Stundenangabe (Q-01) sind alle Daten Richtwerte. Feste Punkte: Termine aus E-011, Beamer ab Mitte Januar (E-019), Engpass von etwa 18. Dezember bis 8. Januar (Q-13).

| Meilenstein | Zieltermin | Inhalt und Bedingung |
|---|---|---|
| M0 Phase 0 abgenommen | Ende November 2026 | Repo, CLAUDE.md, Planung in `docs/`, Prototyp im Fenstermodus |
| M1a Kern spielbar | ca. 17. Dezember 2026 | K1 bis K7, T1, T2, T3, T5, F1, B1 im Fenstermodus. Damit ließe sich theoretisch schon spielen |
| Pause | ca. 18. Dezember bis 8. Januar | Engpass laut Q-13, keine Meilensteine |
| M1b Phase 1 komplett | ca. 16. Januar 2027 | B2 (Kürzel, Spieler-Kamera), B3 (Anzeige-Profile), T6 (Token-Notizen, E-032), F7 (Rückgängig für Fog, E-046), T7 (Token kopieren) und die Nachträge T5, F1, T1, K7 aus der Probesession (E-049) |
| M2 Beamer-Abnahme | ca. 16. bis 23. Januar 2027 | Beamer verfügbar, B1 im Vollbild, Profil "Beamer" eingestellt, Lesbarkeit bestätigt |
| M3 Session 1 (Wunsch) | Ende Januar 2027, realistisch auch Anfang Februar | M2 bestanden. Keine Pflicht (E-011) |
| M4 Phase 2 fertig | Mitte März 2027 | Wände und automatische Sicht |
| M5 Tool fertig (Pflicht) | Anfang April 2027 | Umfang laut Q-12, Vorschlag: Phase 2 Pflicht, Phase 3 Kür |

Begründung der Teilung: Der bisherige Meilenstein M1 "Anfang Januar" lag mitten im Engpass. B2 und B3 kommen nach hinten, weil sie erst mit dem Beamer ihren vollen Nutzen zeigen.

## Phase 0: Klärung und Prototyp
Ziel: Annahmen prüfen, bevor Code entsteht.
- [x] Mindestens eine Karte in `assets/` für den Prototyp (vollständiger [[Kartenbestand]] erst für Phase 1) (Emil im Chat, 2026-11-14)
- [x] Offene Fragen Q-07 und Q-14 beantworten. Q-01, Q-02, Q-04 (bis auf Beamer-Daten), Q-05, Q-06, Q-08 bis Q-11 und Q-13 sind erledigt
- [x] Repo angelegt, Struktur korrigiert, Git eingerichtet, erster Commit (siehe [[Einrichtung Claude Code]])
- [x] `CLAUDE.md` aus [[CLAUDE.md Entwurf]] in der aktuellen Fassung ins Repo kopiert
- [x] Prototyp: zwei Views auf eine Szene, Spielerfenster als eigenes Fenster (Claude, 2026-11-14). Umgesetzt mit zwei Szenen statt einer (E-034)
- Abnahme: Prototyp läuft unter Python 3.14 mit PySide6 auf Windows 11, Stack-Entscheidung E-005 bestätigt oder ersetzt
- [x] Phase 0 abgenommen (Emil) (Emil im Chat, 2026-11-14)

## Phase 1: Spielbarer MVP
Features: K1 bis K7, B1, B2, B3, T1, T2, T3, T5, T6, F1
- Voraussetzung: [[Features und Integrationen]] freigegeben
- Abnahme M1a: Probesession im Fenstermodus mit Session-1-Karte, 3 Stunden stabil, 14 Tokens, kein DM-Info-Leak im Spielerfenster
- Abnahme M1b: Kürzel und Anzeige-Profile funktionieren, Spieler-Kamera unabhängig steuerbar, Token-Notizen nur im DM-Fenster sichtbar
- Abnahme M2 (Beamer): B1 im Vollbild, Lesbarkeit aus 3 bis 4 Metern, Anzeige-Profil "Beamer" gespeichert
- [x] Phase 1 gestartet, freigegeben von Emil (Emil im Chat, 2026-11-14)
- [x] M1a abgenommen (Emil) (Emil im Chat, 2026-11-16)
- [x] M1b abgenommen (Emil) (Emil im Chat, 2026-11-17)
- [ ] Beamer-Abnahme bestanden (Emil)

## Phase 2: Wände und automatische Sicht
Features: W1, W2, W3, F2, F3, F4
- Abnahme: Dungeon-Abschnitt der Session-1-Karte in unter 45 Minuten eingezeichnet, Sicht und Gedächtnis korrekt an Ecken und Türen
- [x] Phase 2 gestartet, freigegeben von Emil (Emil im Chat, 2026-11-18)
- [x] Phase 2 abgenommen (Emil) (Emil im Chat, 2026-11-25)

## Phase 3: Komfort
Features: F5, F6, W4, T4
- Abnahme: Lichtquellen verändern die Sicht nachvollziehbar, Token-Bibliothek wird in Session genutzt
- [x] Phase 3 gestartet, freigegeben von Emil (Emil im Chat, 2026-11-26)
- [ ] Phase 3 abgenommen (Emil)

## Später
- E1 Animationen und Effekte. Nur nach Abschluss von Phase 3 und nur auf Emils Entscheidung.
- W5 Automatische Wanderkennung. Letzte Erweiterung, wenn alles andere funktioniert (E-017).
- [ ] Entscheidung über E1 getroffen (Emil)
- [ ] Entscheidung über W5 getroffen (Emil)

## Phasenregeln
1. Eine Phase beginnt erst, wenn die vorherige abgenommen und die nächste freigegeben ist.
2. Jede Phase endet mit einer Praxisprobe. Bis Mitte Januar im Fenstermodus oder mit Monitor am Laptop, danach am Beamer (E-019).
3. Neue Wünsche kommen in [[Features und Integrationen]] und werden einer Phase zugeordnet, nicht direkt umgesetzt.
4. Ausnahme zu Regel 1: Die Beamer-Abnahme von Phase 1 darf nach dem Start von Phase 2 nachgeholt werden, falls der Beamer später verfügbar wird.

## Änderungen an diesem Dokument
Umgesetzt (Claude, 2026-11-13): Meilensteine nach E-011 und E-019 ergänzt. Phase 0 und 1 an den Start ohne Beamer angepasst (Ersatzbildschirm, getrennte Beamer-Abnahme). B3 in Phase 1 aufgenommen (Vorschlag). W5 aus "Gestrichen" nach "Später" verschoben (E-017). Phasenregel 4 neu.

Umgesetzt (Claude, 2026-11-13, zweite Durchsicht): Meilensteine wegen Q-13 neu geschnitten (M1 in M1a und M1b geteilt, Pause eingetragen, M3 realistisch bis Anfang Februar). Phase 0 auf den aktuellen Stand gebracht (Repo existiert, Fragenliste aktualisiert, eine Karte reicht für den Prototyp). Ersatzbildschirm nach Q-11 durch Fenstermodus ersetzt. Phase 1 mit eigenen Abnahmehaken für M1a und M1b.

Umgesetzt (Claude, 2026-11-14, dritte Durchsicht): Haken "Meilensteine geprüft" ausgewertet. Offen bleibt "Phasen und Reihenfolge" oben. Stand Phase 0: Q-07 ist über [[Einrichtung Claude Code]] entschieden (E-025), die `CLAUDE.md` liegt im Repo, braucht aber die korrigierten Pfade aus dem [[CLAUDE.md Entwurf]]. Die Haken in Phase 0 gehören dir und bleiben offen. Noch offen für M0: Q-14, eine Karte in `assets/`, erster Commit, Prototyp. Neues Feature T6 (E-026): Vorschlag M1b, Bestätigung über den Haken in [[Features und Integrationen]]. Danach trägt Claude T6 hier in Phase 1 und M1b ein.

## Nachtrag (Claude, 2026-11-14, vierte Durchsicht), noch nicht freigegeben
Nach Regel 6 als eigener Abschnitt, weil die Meilensteine bereits freigegeben sind.
- Q-12 entschieden (E-027): M5 heißt Phase 2 komplett. Phase 3 ist Kür. Bei Zeitmangel entfällt Phase 3, der Pflichttermin bleibt erreichbar.
- Q-14 entschieden (E-028). Vorschlag: B1 im Vollbild auf dem Monitor wandert in die Abnahme von M1a. M2 prüft am Beamer nur noch Lesbarkeit, Helligkeit und das Profil "Beamer". Vorteil: Das Vollbild-Risiko ist vor dem Engpass im Dezember geklärt.
- Stand Phase 0: Q-07 und Q-14 sind beantwortet. Offen für M0: Planungsordner umbenennen (E-029), neue `CLAUDE.md` ins Repo, eine Karte in `assets/`, erster Commit, Prototyp. [Wahrscheinlich] Der Prototyp kann das Spielerfenster jetzt direkt auf dem Monitor starten.

- [ ] B1-Vollbild in M1a und verkürzte Beamer-Abnahme in M2 bestätigt

Abgelehnt (Emil im Chat, 2026-11-14): B1-Vollbild bleibt in der Beamer-Abnahme M2 (E-033). Der Monitor darf trotzdem vorher für Tests genutzt werden.

Umgesetzt (Claude, 2026-11-14, nach dem ersten Commit): Repo, Git und erster Commit sind erledigt, ebenso die Umbenennung des Planungsordners. Den Haken in Phase 0 setzt du. Für M0 offen: neue `CLAUDE.md` ins Repo, `.gitignore` korrigieren, Funktionstest, eine Karte in `assets/`, Prototyp.

Umgesetzt (Claude, 2026-11-14): Freigabe "Phasen und Reihenfolge" und die drei Phase-0-Haken quittiert. Für M0 fehlen noch: Prototyp (läuft gerade über Claude Code) und deine Abnahme. Karten liegen in `assets/`, der Haken dazu gehört dir.

Umgesetzt (Claude, 2026-11-14): T6 in Phase 1 und M1b eingetragen (E-032). Haken "Karte in `assets/`" nach Freigabe im Chat gesetzt. Vorschlag B1/M1a abgelehnt (E-033).

Umgesetzt (Claude, 2026-11-14): Prototyp fertig, 19 Tests grün. Vor der Abnahme von Phase 0 fehlt dein Praxistest: Vollbild auf dem zweiten Bildschirm, Ruckeln, Taste H und Esc. Danach Freigabe E-034 und Abnahme M0 im Chat.

Umgesetzt (Claude, 2026-11-14): Praxistest bestanden (Vollbild auf dem Monitor, Esc, kein Ruckeln), E-034 gültig, Phase 0 abgenommen. Nächste Phase: Phase 1, Meilenstein M1a.

Umgesetzt (Claude, 2026-11-14): Phase 1 gestartet. Plan für M1a mit Einheiten 1a bis 9 im [[Bearbeitungslog]] (Abschnitt "Plan Phase 1, M1a, freigegeben").

Umgesetzt (Claude, 2026-11-14): F7 in M1b eingetragen (E-046).

Umgesetzt (Claude, 2026-11-16): M1a nach der Probesession abgenommen (Haken nach Freigabe im Chat). M1b um T7 und die Nachträge aus der Probesession ergänzt (E-049).

## Nachtrag (Claude, 2026-11-16): Beamer-Abnahme M2, Anzeigeeinstellung von Windows
Anlass: Prüfbefund M4 zu Einheit 12. Dialoge des DM-Fensters (z. B. Token-Notizen) erscheinen auf dem Bildschirm des DM-Fensters. Steht Windows auf "Duplizieren", zeigt der Beamer aber alles, was der Laptop zeigt, und ist der Beamer Hauptbildschirm, können Fenster dort landen.
- M2 (Ergänzung): Vor der Beamer-Abnahme Windows-Anzeige auf "Erweitern" stellen (Win+P) und den Laptop als Hauptbildschirm festlegen. Prüfen, dass das DM-Fenster und alle Dialoge auf dem Laptop erscheinen und der Beamer nur das Spielerfenster zeigt.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-17): Abnahme M1b ohne Hardware-Prüfpunkte
Anlass: Emil kann drei Prüfpunkte erst im Januar prüfen (E-057). Ergänzt M1b und M2.
- M1b wird ohne diese drei Punkte abgenommen (Checkliste Einheit 18 im [[Bearbeitungslog]]).
- M2 (Ergänzung): Vollbild-Knopf mit angeschlossenem zweiten Bildschirm, Rahmen des Spieler-Ausschnitts bei Windows-Skalierung 125 % und 150 %, Bedienung mit dem Touchpad (Zwei-Finger-Zoom zoomt DM, Umschalt + Scrollen zoomt Spieler).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-17)
Umgesetzt (Claude, 2026-11-17): M1b nach der Checkliste Einheit 18 abgenommen (Haken nach Freigabe im Chat). Hardware-Prüfpunkte in M2 (E-057). E-059.

Umgesetzt (Claude, 2026-11-18): Phase 2 vor der Beamer-Abnahme gestartet (Phasenregel 4, E-061). Git-Tag `m1b` als Rückfallstand für Session 1.

## Nachtrag (Claude, 2026-11-25): Abnahme Phase 2 in zwei Teilen
Anlass: Plan Abnahme Phase 2, Entscheidung Emil im Chat (E-099). Ergänzt Phase 2 und M2.
- Phase 2 (Ergänzung): Die Abnahme läuft in zwei Teilen. Teil A am Laptop im Fenstermodus mit Checkliste: Wände des Dungeon-Abschnitts unter 45 Minuten, Sicht an Ecken und Türen, Gedächtnis und Fog, Darstellung, Ablauf, Informationsschutz. Nach Teil A ist Phase 2 abgenommen, Phase 3 darf starten.
- M2 (Ergänzung): Teil B der Abnahme Phase 2 am Beamer. Ablegen bis Spielerbild im Vollbild unter 200 ms, Teilgrenze Spielerfenster, Lesbarkeit von Fog-Kante, erkundet und Überblendung aus 3 bis 4 Metern, Überblendung ruckelfrei im Vollbild, Windows-Skalierung 125 % und 150 % mit Sicht. Danach gibt die Testsession am Beamer den neuen Spielstand frei (E-076).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-25)

Umgesetzt (Claude, 2026-11-25): Phase 2 nach Teil A abgenommen (E-099, E-100). Teil B am Beamer als Ergänzung von M2. Folgearbeiten: 28c Punktartefakte (E-101), Türen von Ecke zu Ecke (E-102).

Umgesetzt (Claude, 2026-11-26): Phase 3 gestartet (Phasenregel 1, Phase 2 abgenommen, E-100). Merkposten 28b, E-094 und E-090 bis nach dem Beamer-Test (E-107, E-108).

## Nachtrag (Claude, 2026-11-28): Abnahme F6 und Phase 3
Anlass: Plan Abnahme F6, Entscheidung Emil im Chat (E-127). Ergänzt Phase 3 und M2.
- Phase 3 (Ergänzung): F6 wird einzeln am Laptop im Fenstermodus abgenommen (Checkliste Lichtquellen, Sicht, Zusammenspiel mit F5, Gedächtnis, Bibliothek, Speichern, Informationsschutz, Tempo). Der Haken "Phase 3 abgenommen" bleibt offen, bis die Token-Bibliothek in einer Session genutzt wurde. W4 bleibt zurückgestellt, bis `.dd2vtt`-Dateien vorliegen.
- M2 (Ergänzung): Lesbarkeit von hell, dämmrig und dunkel im Spielerbild aus 3 bis 4 Metern, Abnahmemessung "Ablegen bis Spielerbild" mit 10 Lichtquellen im Vollbild. Dort Entscheidung zur Darstellung von dämmrig im Spielerbild (E-116).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-28)

## Nachtrag (Claude, 2026-11-29): Checkliste für die Beamer-Abnahme M2
Anlass: Vorschlag Claude, Wunsch Emil im Chat (2026-11-29). Ergänzt M2.
- M2 (Ergänzung): Alle Prüfpunkte und Entscheidungen für den Beamer-Termin stehen gesammelt in [[Checkliste Beamer-Abnahme M2]]. Claude legt sie am Termin abschnittsweise im Chat vor. Die bisherigen Nachträge zu M2 bleiben gültig, die Checkliste fasst sie nur zusammen.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-29)
