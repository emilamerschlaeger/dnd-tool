---
zweck: Testkarten für Session 1 und danach mit Eckdaten (Auflösung, Grid, Lizenz), dient als Testdaten für Abnahmen
sichtbarkeit: intern - Emil trägt Daten ein, Claude darf Spalten und Struktur ergänzen und Auswertungen schreiben
---
# Kartenbestand

Zeile pro Karte. Emil füllt aus, Claude wertet aus. Gittertyp entfällt, es gibt nur Quadratraster (E-013).

Bildschirm-Test jetzt: Karte im Vollbild auf dem größten verfügbaren Bildschirm öffnen und aus etwa 2 bis 3 Metern prüfen, ob Grid und Details erkennbar sind.
Beamer-Test ab Mitte Januar (M2): Karte im Vollbild im abgedunkelten Raum aus 3 bis 4 Metern prüfen.

| Karte | Quelle/Kreativer | Auflösung (px) | Pixel pro Feld | Wanddaten vorhanden | Lizenz private Nutzung | Bildschirm-Test | Beamer-Test (ab M2) | Session |
| ----- | ---------------- | -------------- | -------------- | ------------------- | ---------------------- | --------------- | ------------------- | ------- |
| LMoP 1-01 Goblin Ambush 32x20 | irrelevant (Emil im Chat, 2026-11-15) | 3200 × 2000 | 100 | nein | ja, frei verfügbar zum Download (Emil im Chat, 2026-11-15) | lesbar (Emil im Chat, 2026-11-14) | offen | 1 |
| LMoP 1-02 Cragmaw Hideout 28x19 | irrelevant (Emil im Chat, 2026-11-15) | 2800 × 1900 | 100 | nein | ja, frei verfügbar zum Download (Emil im Chat, 2026-11-15) | offen | offen | 1 |

## Bestand in `assets/` (Claude, 2026-11-15)
Automatisch ausgelesen, nur lesend. Ordner entsprechen laut Emil den Sessions, Karten ohne Ordner sind sessionunabhängig. Die Spalten Quelle, Lizenz und Tests oben bleiben bei Emil.

Karten mit Raster (Feldzahl im Dateinamen, alle 100 px pro Feld):

| Ordner | Karte | Auflösung (px) | Felder | Speicher entpackt |
|---|---|---|---|---|
| Chapter 1 | LMoP 1-01 Goblin Ambush | 3200 × 2000 | 32 × 20 | 24 MB |
| Chapter 1 | LMoP 1-02 Cragmaw Hideout | 2800 × 1900 | 28 × 19 | 20 MB |
| Chapter 2 | LMoP 2-01 Town Square Day / 2-02 Night | 4800 × 4000 | 48 × 40 | 73 MB |
| Chapter 2 | LMoP 2-03 bis 2-11 (8 Karten, inkl. Tag/Nacht) | 3200 × 2000 | 32 × 20 | 24 MB |
| Chapter 2 | LMoP 2-10 Redbrand Hideout | 2800 × 1900 | 28 × 19 | 20 MB |
| Chapter 3 | LMoP 3-01 bis 3-17, 3-19 (18 Karten) | 3200 × 2000 | 32 × 20 | 24 MB |
| Chapter 3 | LMoP 3-18 Ruins of Thundertree | 2800 × 1900 | 28 × 19 | 20 MB |
| Chapter 3 | LMoP 3-20 Cragmaw Castle | 3000 × 2100 | 30 × 21 | 24 MB |
| Chapter 4 | LMoP 4-01 Wave Echo Cave | 3500 × 4800 | 35 × 48 | 64 MB |

Karten ohne Raster im Dateinamen (Übersichtskarten, teils DM-Fassungen):

| Ordner | Karte | Auflösung (px) | Speicher entpackt | Hinweis |
|---|---|---|---|---|
| Chapter 1 | Cragmaw Hideout_DM.webp | 4937 × 3439 | 65 MB | DM-Fassung |
| Chapter 1 | LMoP 1-02 Cragmaw Hideout Map | 4937 × 3439 | 65 MB | [Vermutung] DM-Karte mit Beschriftung |
| Chapter 2 | LMoP 2-00 Phandalin Map Player Version | 4950 × 3450 | 65 MB | Spielerfassung |
| Chapter 2 | LMoP 2-00 Phandalin Map | 4950 × 3450 | 65 MB | [Vermutung] DM-Fassung |
| Chapter 2 | LMoP 2-10 0 Redbrand Hideout Map | 4950 × 3450 | 65 MB | [Vermutung] DM-Karte |
| Chapter 3 | LMoP 3-18 0 Ruins of Thundertree Map | 4950 × 3450 | 65 MB | [Vermutung] DM-Karte |
| Chapter 3 | LMoP 3-20 0 Cragmaw Castle Map | 4950 × 3450 | 65 MB | [Vermutung] DM-Karte |
| Chapter 4 | LMoP 4-01 0 Wave Echo Cave Map | 4950 × 6750 | 127 MB | [Vermutung] DM-Karte |
| ohne Ordner | LMoP 0-01 Region Map Player Version | 2648 × 3625 | 37 MB | Spielerfassung |
| ohne Ordner | LMoP 0-01 Region Map | 4950 × 6750 | 127 MB | [Vermutung] DM-Fassung |
| ohne Ordner | The Sword Coast (Player).webp | 2648 × 3625 | 37 MB | Spielerfassung |
| ohne Ordner | The Sword Coast_DM.webp | 4950 × 6750 | 127 MB | DM-Fassung |
| ohne Ordner | Sword-Coast-Map_HighRes | 10200 × 6600 | 257 MB | lädt nicht (Qt-Grenze 256 MB). Laut Emil nicht für das Tool vorgesehen |

## Auswertung
Stand Claude, 2026-11-15:
- Alle Karten mit Raster haben genau 100 px pro Feld [Sicher]. Die Kalibrierung ergibt bei allen denselben Wert.
- Größte Karte mit Raster: LMoP 2-01/2-02 Town Square, 4800 × 4000 px, 48 × 40 Felder. Sie ist die Testkarte für die Akzeptanz K2 und T3 (14 Tokens, E-014) in Einheit 9. Speicher im Tool [Wahrscheinlich] etwa 150 MB (Original plus Kacheln des Spielerbilds).
- Session 1 (Chapter 1): Goblin Ambush und Cragmaw Hideout, beide kleiner als die Testkarte.
- Sword-Coast-Map_HighRes lädt mit dem heutigen Stand nicht (257 MB entpackt, Grenze 256 MB). Laut Emil ist sie bei der Anpassung der Karten für das Tool herausgefallen und wird nicht gebraucht (Emil im Chat, 2026-11-15).
- Mehrere Dateien sind DM-Fassungen. Wird eine davon als Karte geöffnet, sehen die Spieler nach dem Aufdecken DM-Beschriftungen. Das Tool kann DM- und Spielerfassung nicht unterscheiden. Entscheidung Emil im Chat (2026-11-15): Warnung beim Öffnen, wenn der Dateiname "DM" enthält (Nachtrag K1 in [[Features und Integrationen]]).
- Felder pro Bildschirm, Zoomstufen und Aufwand für Wände folgen mit der Beamer-Abnahme (M2) und Phase 2.

## Erledigt und Freigabe
- [x] Tabelle für alle Session-1-Karten ausgefüllt (Emil im Chat, 2026-11-15)
- [x] Bildschirm-Test mit mindestens einer Karte durchgeführt (Emil im Chat, 2026-11-14)
- [ ] Beamer-Test mit mindestens einer Karte durchgeführt (ab Mitte Januar)

Ergebnis Bildschirm-Test (Emil): Karte "LMoP 1-01 Goblin Ambush" im Prototyp, Spielerfenster im Vollbild auf dem Monitor, Esc beendet das Vollbild, kein Ruckeln beim Ziehen und Zoomen (Emil im Chat, 2026-11-14)

Ergebnis Beamer-Test (Emil):

Anmerkungen Emil:

Umgesetzt (Claude, 2026-11-13): Spalte Gittertyp entfernt (E-013). Beamer-Test in Bildschirm-Test jetzt und Beamer-Test ab Mitte Januar aufgeteilt (E-019).

Umgesetzt (Claude, 2026-11-15): Bestand aus `assets/` ausgelesen und Auswertung ergänzt. Die Haken oben bleiben bei Emil.

Umgesetzt (Claude, 2026-11-15): Session-1-Zeilen nach Emils Antworten im Chat eingetragen (Quelle irrelevant, Lizenz frei verfügbar), Haken Tabelle gesetzt, Hinweis zu Sword-Coast-Map_HighRes.
