---
zweck: "Technische Struktur des Tools - Stack, Module, Datenmodell, Rendering der zwei Ansichten, Teststrategie"
sichtbarkeit: "intern - Claude entwirft, Emil gibt frei, Änderungen im Entscheidungslog festhalten"
---
# Architektur

Status: Entwurf. Stack und Modulaufteilung sind vorläufig und dürfen während der Entwicklung angepasst werden (E-018). Alle Punkte mit [Vermutung] oder [Wahrscheinlich] werden durch kleine Prototypen geprüft, bevor sie fest werden.

## Grundprinzip
Eine Anwendung, ein Prozess, zwei Fenster:
- **DM-Fenster** am Laptop zeigt alles.
- **Spielerfenster** im Vollbild auf dem Beamer zeigt nur die Spielersicht.

Beide Fenster zeigen dieselbe Szene. Es gibt kein Netzwerk. [Sicher] Das spart die komplexeste Teilaufgabe.

Plattform: Laptop mit Windows 11 (E-023).

Entwicklungsmodus: Das Spielerfenster muss auch als normales Fenster auf einem einzigen Bildschirm laufen, damit ohne Beamer und ohne zweiten Monitor entwickelt werden kann (E-019, Q-11).

## Stack
- Python 3.14 (E-020). [Sicher] PySide6 unterstützt Python 3.14 laut den offiziellen Release Notes.
- GUI mit **PySide6 (Qt)**. [Wahrscheinlich] Eine `QGraphicsScene` kann von mehreren `QGraphicsView`s gezeigt werden, `QScreen` erlaubt Vollbild auf einem zweiten Bildschirm.
- Pygame ist die Alternative, aber Mehrfenster-Betrieb ist dort schwächer. [Vermutung]
- Tests mit `pytest`, Formatierung mit `ruff`. Versionen legt das Repo-Setup in `pyproject.toml` fest.
- Prototyp vor der Festlegung: Zwei Views auf eine Szene, eines davon als eigenes Fenster (siehe [[Implementierungsroadmap]], Phase 0).

## Module
| Modul | Aufgabe | Abhängigkeiten |
|---|---|---|
| `core` | Datenmodell: Szene, Karte, Grid, Token, Wand, Tür, Fog | keine GUI |
| `vision` | Sichtpolygon, Licht, Erkundungsgedächtnis | nur `core`, numpy |
| `storage` | Speichern und Laden, Import von Bildern und `.dd2vtt`, Anzeige-Profile | `core` |
| `ui_dm` | DM-Fenster, Werkzeuge, Kürzel | `core`, PySide6 |
| `ui_player` | Spielerfenster, Render-Whitelist, Anzeige-Einstellungen | `core`, PySide6 |

Regel: `core` und `vision` kennen kein Qt. Dadurch sind sie ohne GUI testbar.
Name `storage` statt `io`, weil `io` das gleichnamige Standardmodul von Python überdeckt (E-021).

## Koordinaten und Grid
- Weltkoordinaten sind Bildpixel der Karte.
- Nur Quadratraster (E-013). Das Grid ist eine Transformation: Ursprung, Zellgröße in Pixeln. Es entsteht aus zwei Eckpunkten und einer Feldzahl (Feature K3).
- Alle Objekte speichern Zellkoordinaten oder Bildpixel, nie Bildschirmkoordinaten.
- Das eingebrannte Kartengrid ist unabhängig vom Tool-Grid. Das Tool-Overlay ist abschaltbar (K4).

## Ansichten und Kamera
- DM-Fenster und Spielerfenster haben je eine eigene Kamera (Zoom und Ausschnitt). Sie sind unabhängig voneinander (E-022).
- Der DM steuert die Kamera des Spielerfensters vom DM-Fenster aus (B2). Der aktuelle Ausschnitt der Spieler wird im DM-Fenster als Rahmen angezeigt. [Vermutung] Der Rahmen ist ein Vorschlag von Claude und braucht deine Bestätigung über B2.
- Synchron sind nur die Szeneninhalte (Tokens, Fog, Türen), nicht die Kameras.

## Informationsschutz
Kernanforderung: Spieler dürfen nichts sehen, was nur der DM wissen darf.
- Das Spielerfenster rendert nach **Whitelist**: nur Kartenbild, sichtbare Tokens, aufgedeckter Bereich. Neue Ebenen sind standardmäßig DM-only.
- Das Spielerfenster hat keinen Zugriff auf DM-Notizen oder versteckte Tokens im Datenmodell, sondern bekommt eine gefilterte Ansicht.
- Der Rahmen des Spieler-Ausschnitts erscheint nur im DM-Fenster.
- Test: automatisierter Vergleich, dass versteckte Objekte nie im Spielerrender auftauchen.

## Anzeige-Einstellungen des Spielerfensters (B3)
Ziel: Beamer-Anpassungen im Januar ohne Codeänderung.
- Helligkeit und Kontrast der Karte, Farbe und Deckkraft des Fogs
- Stärke und Farbe des Tool-Grids
- Skalierungsfaktor für Tokens und Beschriftungen
- Standard-Zoom des Spielerfensters (die laufende Kamera steuert der DM, siehe oben)
- Speicherung als Profil (z. B. "Monitor", "Beamer"), damit Entwicklung und Spielabend getrennte Werte haben

## Fog und Sicht
- Phase 1: manuelle Fog-Maske (Bitmap), Pinsel aufdecken und zudecken.
- Phase 2: Sichtpolygon pro Token mit Strahlen auf Wand-Endpunkte. [Wahrscheinlich] Gleichmäßige 360°-Strahlen erzeugen Artefakte an Ecken.
- Drei Zustände: unbekannt, erkundet (Gedächtnis), aktuell sichtbar. Das Gedächtnis ist eine persistente Maske pro Szene.
- Party-Sicht ist die Vereinigung der Sichtpolygone aller Spielertokens (bis zu 4, E-014).
- Manueller Pinsel bleibt als Override immer verfügbar.

## Persistenz
- Eine Szene ist ein Ordner mit `scene.json`, Kartenbild (Referenz oder Kopie) und `fog.png`. [Vermutung] Format-Details beim Bau festlegen.
- Token-Bibliothek getrennt (T4).
- Anzeige-Profile getrennt von Szenen (B3).
- Autosave in kurzen Abständen. Absturz während der Session darf nichts kosten.

## Teststrategie
- Unit-Tests für `core`, `vision` und `storage`, ohne GUI.
- Leistungstest: 14 Tokens gleichzeitig auf der größten Karte aus [[Kartenbestand]], flüssiges Verschieben und Zoomen (E-014).
- Abnahmetests pro Phase mit den echten Karten aus [[Kartenbestand]].
- Praxistest vor jeder Phase-Freigabe: bis Mitte Januar im Fenstermodus, falls möglich mit Monitor als zweitem Bildschirm am Laptop (Q-14), danach am Beamer (E-019).
- Beamer-Abnahme als eigener Meilenstein vor Session 1: Lesbarkeit, Helligkeit, Grid, Tokens aus 3 bis 4 Metern, Vollbild auf dem zweiten Bildschirm (B1), Anzeige-Profil "Beamer" einstellen.

## Risiken
| Risiko | Gegenmaßnahme |
|---|---|
| Beamer-Lesbarkeit schlecht, erst im Januar prüfbar | Anzeige-Einstellungen als Profil (B3), Beamer-Abnahme mit Puffer vor Session 1 |
| Vollbild auf zweitem Bildschirm erst mit Beamer prüfbar | Monitor als zweiten Bildschirm am Laptop testen (Q-14), sonst Abnahme in M2 |
| Zweiter Bildschirm verhält sich anders als Beamer (Auflösung, Seitenverhältnis) | Spielerfenster passt sich an jede Auflösung an, keine festen Pixelmaße |
| Wandzeichnen frisst Vorbereitungszeit | Editor mit Snap und Rechteck-Räumen, Wände nur für Karten der nächsten Session |
| Spielerfenster verrät DM-Infos | Whitelist-Rendering, Test |
| Scope wächst | Features nur über [[Features und Integrationen]] mit Phase, Entscheidungen im [[Entscheidungslog]] |

## Freigabe durch Emil
- [x] Grundprinzip: eine Anwendung, zwei Fenster, kein Netzwerk
- [x] Stack PySide6 (vorläufig, wird im Prototyp Phase 0 geprüft)
- [x] Modulaufteilung `core`, `vision`, `io`, `ui_dm`, `ui_player` (`io` umbenannt in `storage`, E-021)
- [x] Koordinaten- und Grid-Konzept
- [x] Informationsschutz per Whitelist-Rendering
- [x] Fog- und Sichtkonzept
- [x] Persistenz (Szenenordner)
- [x] Teststrategie (überarbeitet für den Start ohne Beamer)
- [x] Anzeige-Einstellungen des Spielerfensters (neu)
- [x] Abschnitt "Ansichten und Kamera" (neu, inklusive Rahmen des Spieler-Ausschnitts im DM-Fenster)

Rückfrage Claude: Soll das Spielerfenster auch Zoom und Ausschnitt unabhängig vom DM-Fenster haben (z. B. DM arbeitet am Rand, Wand zeigt die Mitte)?
Antwort Emil: Ja das soll getrennt bleiben

Anmerkungen Emil: Sowohl die Modulaufteilung als auch der Stack sind vorläufige Entscheidungen, die bei Bedarf in der Entwicklung noch angepasst werden können.

Umgesetzt (Claude, 2026-11-13): Als E-018 festgehalten, Statuszeile oben angepasst. Zusätzlich: Frontmatter repariert (der Doppelpunkt im Zweck hat das YAML ungültig gemacht, Obsidian zeigte keine Eigenschaften an), Python 3.14 und Quadratraster ergänzt, Teststrategie und Risiken an den Start ohne Beamer angepasst, Abschnitt Anzeige-Einstellungen neu.

Umgesetzt (Claude, 2026-11-13, zweite Durchsicht): Antwort zur Kamera als E-022, neuer Abschnitt "Ansichten und Kamera" mit eigenem Haken (Regel 6). `io` in `storage` umbenannt (E-021), in Tabelle, Teststrategie und Freigabezeile vermerkt. Windows 11 ergänzt (E-023). Teststrategie und Risiken an Q-11 (nur ein Monitor) und Q-14 angepasst.

Umgesetzt (Claude, 2026-11-14, dritte Durchsicht): Haken zu "Ansichten und Kamera" ausgewertet. Der Rahmen des Spieler-Ausschnitts im DM-Fenster ist damit bestätigt, die [Vermutung] im Abschnitt ist erledigt.

## Nachtrag (Claude, 2026-11-14): Token-Notizen (T6), noch nicht freigegeben
Nach Regel 6 als eigener Abschnitt. Grundlage: E-026.
- `core`: Token bekommt ein Feld `notes` (Freitext). Die Notiz hängt an der Token-Instanz in der Szene, nicht an der Vorlage (E-032).
- Informationsschutz: `notes` steht nicht auf der Whitelist. Das Spielerfenster bekommt die gefilterte Ansicht ohne Notizen. Der Whitelist-Test prüft das Feld ausdrücklich.
- Persistenz: Notizen werden in `scene.json` gespeichert.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-14)

Umgesetzt (Claude, 2026-11-14, vierte Durchsicht): Q-14 mit ja beantwortet (E-028). Die Risiken "Vollbild erst mit Beamer prüfbar" und "Zweiter Bildschirm verhält sich anders als Beamer" lassen sich jetzt mit dem Monitor angehen. Teststrategie bleibt gültig, die Rückfallebene "sonst Abnahme in M2" entfällt.

## Nachtrag (Claude, 2026-11-14): Szenenmodell nach Prototyp, noch nicht freigegeben
Grundlage: E-034 (Vorschlag). Ersetzt bei Freigabe den Satz "Beide Fenster zeigen dieselbe Szene" im Grundprinzip.
- Ein Modell in `core` ohne Qt (Szene, Tokens mit `visible_to_players`) ist die einzige Wahrheit.
- Ein Renderer baut daraus zwei getrennte `QGraphicsScene`s: DM-Szene mit allem, Spieler-Szene nur mit Whitelist-Inhalten.
- Änderungen laufen immer über das Modell. Beide Szenen hören auf Ereignisse des Modells (z. B. `moved`, `visibility`).
- [Sicher] laut Prototyp: Sync 7 µs pro Bewegung, Neuzeichnen beider Fenster 1,3 ms. Die Karte teilen sich beide Szenen im Speicher.
- Prototyp-Code (`src/dnd_tool/prototype.py`) ist Wegwerfcode. In Phase 1 wandert das Modell nach `core`, der Renderer nach `ui_dm`/`ui_player`.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-14)

Umgesetzt (Claude, 2026-11-14): E-034 gültig. Der Satz "Beide Fenster zeigen dieselbe Szene" im Grundprinzip ist damit durch diesen Nachtrag ersetzt.

Umgesetzt (Claude, 2026-11-14): Prototyp entfernt (Einheit 2). Inhalte liegen jetzt in `core`, `ui_common`, `ui_dm` und `ui_player`, Start über `.venv\Scripts\python -m dnd_tool`. Der alte Stand bleibt in Commit 09727a5.

## Nachtrag (Claude, 2026-11-14): Spielersicht, `ui_common` und Fog-Grundsätze
Grundlage: E-038, E-039, E-040. Präzisiert den Nachtrag "Szenenmodell" und die Abschnitte Module, Informationsschutz und Anzeige-Einstellungen. Ältere Texte bleiben stehen, bei Widerspruch gilt dieser Nachtrag.
- Module: neues Modul `ui_common` (Kamera-Basis für beide Fenster, Abhängigkeit nur PySide6). Es importiert weder `ui_dm` noch `ui_player` noch Modelltypen aus `core`. Token-Grafik liegt getrennt in `ui_dm` und `ui_player`.
- Spielersicht: `core` erzeugt mit `project(scene)` einen unveränderlichen `PlayerSnapshot` (kopierte Werte, keine Referenz auf das Modell). Der Spieler-Renderer bekommt nur Snapshots und gleicht über die IDs ab. `ui_player` importiert aus `core` nur Spielertypen.
- Fog: neue, geladene und gewechselte Karten sind für Spieler vollständig zugedeckt. Unbekannte Bereiche decken im Spielerfenster immer voll. Die Fog-Deckkraft aus B3 gilt nur im DM-Fenster und ab Phase 2 für die Stufe "erkundet". Tokens mit Mittelpunkt unter Fog filtert `project()` heraus.
- Tests: Import-Tests für `ui_player` und `ui_common`. Kennwort-Test ("GEHEIM" in versteckten Daten erscheint nie in Snapshot oder Spieler-Szene). Bestandsliste der Spieler-Szene (nur erlaubte Elementtypen, keine Tooltips, keine Texte).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-14)

## Nachtrag (Claude, 2026-11-16): Ansichten und Kamera ab Einheit 15
Grundlage: E-050, E-051, Nachträge B2 und B1 in [[Features und Integrationen]]. Präzisiert den Abschnitt "Ansichten und Kamera".
- Die Kamera des Spielerfensters ist ein Zielbereich in Kartenpixeln (`core/camera.py`, ohne Qt), kein Szeneninhalt, nicht gespeichert.
- Ein Schreiber: Nur das DM-Fenster ändert die Spieler-Kamera. Das Spielerfenster ist passiv, meldet nur seine Größe und zeigt den in `core` berechneten sichtbaren Bereich als Ansichtsrechteck.
- Der Rahmen des Spieler-Ausschnitts liegt nur in der DM-Szene. Das DM-Fenster hat weiter eine eigene, frei bedienbare Kamera.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-16): Anzeige-Profile (B3) nach der ersten Prüfung
Grundlage: E-053, E-054. Präzisiert den Abschnitt "Anzeige-Einstellungen des Spielerfensters (B3)" und den Nachtrag "Spielersicht, ui_common und Fog-Grundsätze". Ältere Texte bleiben stehen, bei Widerspruch gilt dieser Nachtrag.
- Werte als `DisplaySettings` in `core/display.py` (ohne Qt, ohne Importe aus `dnd_tool`), gespeichert von `storage` in `einstellungen/anzeige.json`. `ui_player` bekommt die Werte als eigenen Wertetyp über `app.py`, die Import-Regel E-039 bleibt unverändert.
- Fog-Farbe: Zugedeckte Pixel, Fog-Fläche und Fensterhintergrund der Spieler haben genau die Fog-Farbe. "Schwarz" in E-040 und E-042 heißt damit "Fog-Farbe".
- Helligkeit und Kontrast wirken nur auf das Kartenbild, vor Grid und Schwärzung.
- Fog-Deckkraft und Beschriftungen entfallen in B3.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)
## Nachtrag (Claude, 2026-11-18): Phase 2, Wände und automatische Sicht
Grundlage: E-061 bis E-064. Präzisiert die Abschnitte "Fog und Sicht" und "Informationsschutz". Ältere Texte bleiben stehen, bei Widerspruch gilt dieser Nachtrag.
- `core`: Wände und Türen als Strecken in Kartenpixeln (`core/walls.py`), Markierung "Spielerfigur" am Token, Schalter "Automatische Sicht" pro Szene, eine Maske "bekannt" für Pinsel und Gedächtnis. Der Sichtzustand mit Fingerabdruck liegt in `core`.
- `vision` (nur `core` und numpy): Sichtpolygon über Strahlen auf Wand-Endpunkte mit der Regel "im Zweifel blockieren", Rastern in die Maske, Vereinigung der Spielerfiguren. Nach außen nur eine Maske, damit "Sicht pro Feld" als Plan B austauschbar bleibt.
- Spielersicht: ein neues Snapshot-Feld mit Werten 0 (unbekannt), 1 (erkundet), 2 (sichtbar). Wände, Türen, Markierungen und Sichtpolygone kommen nie in den Snapshot. Spielerfiguren werden nicht nach Sicht gefiltert, andere Tokens nur in "sichtbar" gezeigt.
- Ausschalten der automatischen Sicht sperrt das Spielerbild bis "Szene zeigen" (E-042).
- Persistenz: Format 3 mit Wänden, Türen, Markierungen und Schalter. Format 2 bleibt für Szenen ohne diese Inhalte. Kaputte Wandliste: Laden bricht ab.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Phase 2 nach dritter Prüfung
Grundlage: E-065. Ergänzt den Nachtrag "Phase 2, Wände und automatische Sicht", bei Widerspruch gilt dieser.
- `core`: `Scene` aktualisiert den Sichtzustand selbst vor `_notify`, nicht als Listener. Ins Gedächtnis schreiben nur drei Ereignisse (Ablegen einer Spielerfigur, Tür umschalten, Sicht einschalten), alles andere berechnet nur die aktuelle Sicht. Wände haben einen Versionszähler für den Fingerabdruck. Die Bereinigung der Wandliste ist eine reine Funktion in `core/walls.py`. Der Pinsel speichert für Rückgängig nur die geänderten Punkte.
- `ui_dm`: setzt das Signal "DM zieht oder gleitet" und nimmt es nach dem Gleiten, beim Loslassen ohne Gleiten und beim Moduswechsel zurück. Ein Timer prüft, ob noch eine Maustaste gedrückt ist. `core` hat keine Uhr.
- Snapshot: `mask` ist 1 genau dann, wenn das neue Feld größer als 0 ist. Der Kachelvergleich läuft über das neue Feld. Der Renderer entscheidet aus dem Vergleich zweier Snapshots: Werden Punkte nur heller, überblendet er die Karte, sonst zeigt er sofort.
- Persistenz (ergänzt): Format 2 nur ohne Wände, ohne Spielerfiguren und mit ausgeschalteter Sicht. Ein Szenenfeld hält fest, dass eine Szene einmal Format 3 war, und sie wird nie zurück zu Format 2. Nur Strukturfehler brechen das Laden ab.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Phase 2 nach vierter Prüfung
Grundlage: E-067. Ergänzt die Nachträge zu Phase 2, bei Widerspruch gilt dieser.
- `core`: Die eine Methode, die das Gedächtnis schreibt, prüft selbst "Sicht an und Szene freigegeben". Kein anderer Weg schreibt Gedächtnis automatisch. Der Tür-Timer gehört zur Szene und wird beim Szenenwechsel (`_attach`) gestoppt.
- `ui_dm`: Pfeiltasten setzen das Zieh-Signal, ein Moduswechsel beendet zuerst das Ziehen, ein Tür-Klick beendet zuerst das Gleiten.
- `vision`: Abstand zur Strecke mit Endpunkten, Rand der Karte sperrt, dieselbe Randregel in Rastern und Referenz.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Sicht nach Prüfung von E-068
Grundlage: E-071. Ergänzt die Nachträge zu Phase 2, bei Widerspruch gilt dieser.
- `vision` liefert die Sichtmaske und zusätzlich pro Spielerfigur Status und Ursprung (für den Hinweis im DM-Fenster). Status und Ursprung sind DM-Daten und kommen nie in den Snapshot. Die Token-Filterung im Snapshot braucht nur Fußabdruck, Standort-Teil und Sichtmaske.
- `vision` bereitet die Wände einmal pro Wandstand vor: sperrende Strecken um 1 Kartenpixel verlängert, Schnittpunkte von Kreuzungen als zusätzliche Strahlziele. Die gespeicherten Wände bleiben unverändert.
- Eine Funktion für Fußabdruck, Teile und Ursprung, genutzt von Sicht, Token-Filterung und Testreferenz.
- Der Ausweichplan "Sicht pro Feld" heißt ab jetzt "Feldsicht" (der Name "Plan B" war doppelt belegt).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-22): Sicht nach E-072 und E-073
Grundlage: E-072, E-073. Ersetzt im Nachtrag "Sicht nach Prüfung von E-068" die Verlängerung um 1 Kartenpixel, bei Widerspruch gilt dieser.
- `vision` bereitet die Wände nur nach ihrer Form vor (eigener Schlüssel aus Lage und Art, nicht `walls_version`, das auch beim Türklick steigt): Strecken mit Kennzeichen "Tür", Verbindungsstücke bis 1 px (auch zum Kartenrand), Schnittpunkte aller Strecken, Raster nach Lage. Der Türzustand wählt beim Rechnen nur aus, was sperrt.
- Der Kartenrand begrenzt die Strahlen und ist Ziel für Verbindungsstücke. Für Ursprung, Teile und "Mitte auf Wand" zählt er nicht als Wand.
- Rastern: sperrende Strecken werden in die Maske gezeichnet, das Polygon zeilenweise gefüllt, nur im Umriss der Sichtfläche.
- Zwischenspeicher pro Figur, gebunden an die Szene. Schlüssel: Durchmesser in Kartenpixeln, Position der Sichtberechnung (beim Ziehen die Startposition), Sichtbarkeit, Form der Wände, Türzustände. Masken werden schreibgeschützt ausgegeben.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-22)
