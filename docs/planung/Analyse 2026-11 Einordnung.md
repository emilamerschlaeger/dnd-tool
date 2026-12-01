---
zweck: Gemeinsame Einordnung der vier Analysen vom 2026-11-29/30 (Fehler, Performance, Regeln 2024, Funktionen) als Prioritätenliste. Grundlage für die nächsten Pläne.
sichtbarkeit: intern - Claude pflegt die Liste, Emil entscheidet im Chat
---

# Einordnung der Analysen 2026-11

Stand: Claude, 2026-11-30. Berichte (außerhalb des Repos): `C:\dnd-tool-analyse\2-fehler\Bericht.md` (B-01 bis B-18), `C:\dnd-tool-analyse\2-fehler\2b\Bericht.md` (B-19 bis B-42), `C:\dnd-tool-analyse\1-performance\Bericht.md` (B1 bis B21, K1 bis K15, Pakete), `C:\dnd-tool-analyse\4-regeln\Bericht.md` (R-01 bis R-13, V-1 bis V-8), `C:\dnd-tool-analyse\3-funktionen\Bericht.md` (V-01 bis V-21). Die Nummernkreise B-xx (Fehler) und Bx (Performance) sind verschieden. Die Instanzen 3 und 4 nutzen beide "V-", hier als V3-xx und V4-x unterschieden.

Umsetzung nur über Feature-ID, Plan und Freigabe. Die Liste ist eine Reihenfolge, keine Freigabe.

## Gruppe 1: vor der Beamer-Abnahme beheben (Fehler, Aufwand klein)
| Paket | Befunde | Inhalt | Feature |
|---|---|---|---|
| 1a Sicherung und Start | B-21, B-23, B-07, B-02, B-08, B-24, B-26, B-27 | Wiederherstellen-Abfrage, Startabsturz durch Sicherungsnamen, Sicherung scheitert an alten Zeitstempeln, Anzeige-Profile scheitern still, Autosave nach Verwerfen, Ausschlüsse und Aufräumen der Sicherung | K7, S1, B3 |
| 1b Lecks und Türen | B-01, B-19, B-18, B-25 | Wand-Rückgängig öffnet Türen, Lichtbereich läuft bei Ecken auf Zellmitten durch (Auswahl), offener Stand nach Ausnahme, Mausdruck über Szenenwechsel | W1, W3, F6, F3 |
| 1b+ Regel der Lichtbereiche | B-20 | Ecke genau auf einer Zellmitte verbindet innen und außen (Regeländerung zu E-137 bis E-142, Prüfung in frischer Sitzung) | F6 |
| 1c Bedienung und Laden | B-22, B-14, B-03 bis B-06, B-13, B-28 bis B-30 | Kalibrier-Fehlklick, Gleiten, manipulierte Dateien, Bibliotheken | K-Features, T5, K7, T4 |
| 1d Checkliste M2 | B-15, B-02, R-05 | Kabel im Vollbild ziehen, Profil speichern prüfen, dämmrig im Spielerbild | M2 |

## Gruppe 2: Tempo, bitgleich (vor oder nach M2)
| Paket | Befunde | Wirkung |
|---|---|---|
| 2a Wände und Türen | B1, B4, B21, B11 | Wandklick 272 → 80 ms, Türklick 73 → 38 ms |
| 2b Spielerbild und DM-Bild | B2, B5, B6, B7, B9 | alle Kacheln mit Beamer-Profil etwa −180 ms, Ablegen −21 ms |
| 2c Speichern | B8, B10 | Sicherung 2,3 → 0,75 s, Autosave halb so lang |
| 2d Toter Code | K1 bis K6 | etwa 25 Zeilen |

## Gruppe 3: nach Session 1 oder mit eigener Entscheidung
- Regeln: R-01 (Sichtweiten 10, 150, 180 Fuß), R-03 (Diagonalregel am Tisch), R-04 (magische Dunkelheit, Nebel), R-06 (Licht an der Wand), R-08 bis R-10, R-13, V4-1 bis V4-8.
- Funktionen: V3-01 Pause, V3-02a Mauszeiger aus (beide klein, auch vor M2 denkbar), V3-02b Spielerfenster ohne Fokus (Konflikt mit Esc im Vollbild), V3-03 Bild zeigen, V3-11 Gruppe mitnehmen, V3-09 Raum per Klick aufdecken (erst nach 1b und B-20), V3-17 Ausschnitt auf die Gruppe, V3-06 Kartenbild tauschen, V3-15 Zugmarker, V3-18 Zeiger, V3-12 Token-Nummern, Rest Kann.
- Größere Linien: B3 numba zusammen mit E-147 nach M2, K7 Mischregel zusammenführen, K8 bis K14 Kürzungen.
- Offene Frage zu B13: großer Lichtbereich mit 4 Figuren in Standardsicht 567 bis 630 ms auf 5800 x 5800 (Grenze E-146 300 ms), auf 4800 x 4000 239 bis 281 ms.
- Testlücken B-31 bis B-42 wandern in die Pakete, die die Stellen anfassen.

## Querverbindungen
- V3-09 nutzt die Beschriftung der Lichtbereiche: B-19 und B-20 würden dort Fog aufdecken. Deshalb vorher 1b und 1b+.
- B13 wird durch 2b kleiner, nicht ganz gelöst.
- V3-02b würde das Fokusproblem aus dem Praxistest F6 ohne Bedienung des Spielerfensters lösen, nimmt aber Esc im Vollbild.

## Entscheidungen
- E-150 (B-21), E-151 (B-01), E-152 (B-22) am 2026-11-30.
