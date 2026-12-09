---
zweck: Auflistung und genauere Aufschlüsselung der gewünschten Features, mit ID, Phase, Aufwand und Akzeptanzkriterien
sichtbarkeit: intern - dient Claude als Arbeitsdokument, zur Bearbeitung freigegeben. Neue Features und Prioritätswechsel nur mit Emils Entscheidung
---
# Features und Integrationen

Phasen: siehe [[Implementierungsroadmap]]. Aufwand pro Karte: Vorbereitungszeit, die das Feature bei jeder neuen Karte kostet.

## Übersicht

| ID | Feature | Phase | Aufwand pro Karte |
|---|---|---|---|
| K1 | Kartenimport (gängige Bildformate) | 1 | keiner |
| K2 | Zoomen und Verschieben | 1 | keiner |
| K3 | Grid-Kalibrierung über zwei Eckpunkte | 1 | gering |
| K4 | Grid-Overlay ein- und ausblendbar | 1 | keiner |
| K5 | Zwei synchronisierte Ansichten, DM und Spieler, mit getrennter Kamera | 1 | keiner |
| K6 | Automatische Aktualisierung der Spieleransicht | 1 | keiner |
| K7 | Szenen speichern und laden inklusive Fog | 1 | keiner |
| B1 | Spielerfenster im Vollbild auf zweitem Bildschirm, Fenstermodus für Entwicklung | 1 | keiner |
| B2 | Tastaturkürzel für häufige DM-Aktionen, inklusive Steuerung der Spieler-Kamera | 1 | keiner |
| B3 | Anzeige-Einstellungen des Spielerfensters als Profil (Vorschlag) | 1 | keiner |
| T1 | Token mit Custom-Bild | 1 | keiner |
| T2 | Durchmesser in Rasterschritten | 1 | keiner |
| T3 | Token hinzufügen und löschen | 1 | keiner |
| T4 | Token-Bibliothek (Größe und Bild speichern) | 3 | keiner |
| T5 | Verschieben im Raster (Snap) | 1 | keiner |
| T6 | Notizen pro Token, nur für den DM | 1 (M1b) | gering |
| F1 | Manueller Fog-Pinsel | 1 | gering |
| W1 | Wand-Editor manuell | 2 | hoch |
| W2 | Türen und bewegliche Objekte | 2 | gering |
| W3 | Live-Zustand von Türen (offen, geschlossen) | 2 | keiner |
| F2 | Sichtpolygon aus Wänden | 2 | keiner |
| F3 | Drei Sichtstufen mit Erkundungsgedächtnis | 2 | keiner |
| F4 | Party-Sicht (kumuliert) | 2 | keiner |
| F5 | Sichtradius pro Spielertoken | 3 | keiner |
| F6 | Lichtquellen und Lichtbereiche | 3 | gering |
| W4 | Import `.dd2vtt` | 3 | keiner |
| E1 | Animationen und Karteneffekte | Später | keiner |
| W5 | Automatische Wanderkennung anhand von Strukturelementen | Später, letzte Erweiterung (E-017) | – |

## Details

### Karten
- K1: sämtliche Standarddatei- und Bildformate können hochgeladen werden. Akzeptanz: PNG, JPG, WebP laden ohne Fehler.
- K2: Zoomen und Verschieben der Karten. Akzeptanz: flüssig mit der größten Karte aus [[Kartenbestand]] und 14 Tokens (E-014).
- K3: Rasterlayout über Auswählen zweier Eckpunkte und anschließende Skalierung. Nur Quadratraster (E-013). Das Raster ist Grundlage der Tokenengine. Akzeptanz: Token auf Feld 1 und Feld 20 liegt exakt im Bildgrid.
- K4: Das Tool-Raster lässt sich ausblenden, weil Karten ein eingebranntes Grid haben.
- K5: Zwei synchronisierte Versionen. DM-Ansicht mit allen Kreaturen, Spielern und sonstigen Informationen (100 %). Abgespeckte Spieleransicht mit dem Wissensgehalt der Spieler. Zoom und Ausschnitt beider Fenster sind unabhängig (E-022). Akzeptanz: Whitelist-Test, versteckte Objekte erscheinen nie im Spielerrender. Zoomen im DM-Fenster verändert das Spielerfenster nicht.
- K6: Informationen der Spielerkarte werden automatisch aktualisiert (Monster, die auftauchen und wieder verschwinden, etc.).
- K7: Szene mit Karte, Grid, Tokens, Fog und Türen speichern und laden. Akzeptanz: Neustart stellt den Zustand vollständig her.

### Beamer und Bedienung
- B1: Spielerfenster startet im Vollbild auf dem zweiten Bildschirm. Ohne zweiten Bildschirm läuft es als normales Fenster. Akzeptanz Fenstermodus: sofort, auf einem Bildschirm. Akzeptanz Vollbild: mit zweitem Bildschirm liegt das Fenster nach Start ohne manuelle Arbeit dort. Prüfung mit Monitor am Laptop (Q-14), sonst in der Beamer-Abnahme (M2).
- B2: Kürzel für Token bewegen, Token zeigen und verbergen, Fog auf- und zudecken, Zoom und Ausschnitt der Spielerseite vom DM-Fenster aus (E-022).
- B3 (Vorschlag): Helligkeit, Kontrast, Fog-Farbe, Grid-Stärke, Token-Skalierung und Standard-Zoom des Spielerfensters einstellbar und als Profil speicherbar ("Monitor", "Beamer"). Zweck: Beamer-Anpassungen im Januar ohne Codeänderung. Akzeptanz: Profilwechsel ändert die Darstellung sofort, Werte überleben einen Neustart.

### Monster- und Spielertoken
- T1: mit Custom-Bildern versehen, alle gängigen Bilddateien.
- T2: Durchmesser dynamisch wählbar, in Rasterschritten.
- T3: nach Belieben hinzugefügt und gelöscht. Akzeptanz: 14 Tokens gleichzeitig ohne spürbare Verzögerung (E-014).
- T4: Token mit Größe und Bild speichern.
- T5: im Rahmen des Rasters auf der Karte verschiebbar.
- T6: Freitext-Notiz am einzelnen Token in der Szene (Instanz, nicht Vorlage), z. B. Taktik, Zustände, Beute. Nur im DM-Fenster sichtbar. Akzeptanz: Notiz bleibt nach Speichern und Neustart erhalten (K7). Notiz erscheint nie im Spielerfenster (Whitelist-Test, K5).

### Fog of War und Sicht
- F1: Pinsel zum manuellen Auf- und Zudecken in der Spieleransicht. Bleibt dauerhaft als Override.
- F2: Berechnung des Sichtfelds aus Wänden. Technisch über Strahlen auf Wand-Endpunkte statt gleichmäßiger 360°-Strahlen (siehe [[Architektur]]).
- F3: drei Stufen: bekannt, mal bekannt aber gerade nicht im Sichtfeld, unbekannt.
- F4: für alle Spieler gemeinsam berechnet, zeigt das kumulierte Sichtfeld der Party.
- F5: Spielertoken haben eine definierte Sichtweite.
- F6: Lichtstärken in Kartenbereichen definieren, um die Sichtweite der Spieler dynamisch zu berechnen.

### Wände und Strukturen
- W1: Wände und Hindernisse manuell kennzeichnen, mit Snap aufs Grid, Polylinien und Rechteck-Räumen.
- W2: Kennzeichnung von Türen und anderen beweglichen Objekten.
- W3: Liveaktualisierung, z. B. Türen offen oder geschlossen, mit Wirkung auf die Fog-of-War-Berechnung.
- W4: Import von Wänden, Türen, Lichtern und Grid aus `.dd2vtt`, wenn die Karte solche Daten mitbringt.
- W5: Automatische Erkennung von Wänden anhand von Strukturelementen in den Karten. Letzte Erweiterung, erst wenn alles andere funktioniert (E-017). [Wahrscheinlich] Das eingebrannte Grid erschwert die Erkennung. Ergebnis wäre ein Vorschlag, den der DM im Wand-Editor (W1) prüft und korrigiert.

### Animationen und Karteneffekte (spätere Version)
- E1: Effekte für Zauber mit wählbaren Partikeln und Geometrien, Animation von Wasser, Feuer und Ähnlichem.

## Freigabe durch Emil
- [x] Übernahme meiner ursprünglichen Feature-Liste vollständig und korrekt
- [x] Neue Features bestätigt: K4, K7, B1, B2, F1, W4
- [x] Neues Feature B3 (Anzeige-Einstellungen) in Phase 1 bestätigt
- [x] W5 als letzte Erweiterung eingeordnet (E-017)
- [x] Phasenzuordnung der Features bestätigt
- [x] Akzeptanzkriterien der Phase-1-Features reichen aus

Rückfrage Claude: Fehlt ein Feature, das du im Spiel regelmäßig brauchst (z. B. Maßband/Distanzmessung, Reichweiten-Schablonen für Zauber, Notizen pro Token)?
Antwort Emil: Notizen pro Token fehlt

Anmerkungen Emil:

Umgesetzt (Claude, 2026-11-13): W5 von "gestrichen" auf "Später, letzte Erweiterung" gesetzt (Anmerkung in [[Vision und Ziele]]). B3 als Vorschlag ergänzt (Start ohne Beamer). B1 um Fenstermodus erweitert. Akzeptanzkriterien K2 und T3 um 14 Tokens ergänzt (Q-06). K3 auf Quadratraster festgelegt (Q-05). Freigabepunkt zu W5 entsprechend umformuliert.

Umgesetzt (Claude, 2026-11-13, zweite Durchsicht): Getrennte Kameras (E-022) in K5 und B2 eingearbeitet, Standard-Zoom in B3. Akzeptanz von B1 in Fenstermodus und Vollbild geteilt (Q-11, Q-14). Diese Datei ist noch ohne Haken. Sie ist die Grundlage für Phase 1 und sollte vor dem Start von Phase 1 freigegeben sein.

Umgesetzt (Claude, 2026-11-14, dritte Durchsicht): Deine Haken ausgewertet. Die Datei ist freigegeben und damit Grundlage für Phase 1. Deine Antwort zur Rückfrage ist als E-026 festgehalten, der Vorschlag dazu steht im Nachtrag unten.

## Nachtrag (Claude, 2026-11-14): T6 Notizen pro Token, noch nicht freigegeben
Nach Regel 6 als eigener Abschnitt, damit deine Freigaben oben gültig bleiben. Nach deinen Haken übernimmt Claude T6 in Übersicht und Details.

| ID | Feature | Phase | Aufwand pro Karte |
|---|---|---|---|
| T6 | Notizen pro Token, nur für den DM | 1, Meilenstein M1b (Vorschlag) | gering |

- T6: Freitext-Notiz an jedem Token, z. B. Taktik, Zustände, Beute. Nur im DM-Fenster sichtbar. Akzeptanz: Notiz bleibt nach Speichern und Neustart erhalten (K7). Notiz erscheint nie im Spielerfenster (Whitelist-Test, K5).
- Phase: [Wahrscheinlich] geringer Aufwand, nur ein Textfeld am Token und eine Anzeige im DM-Fenster. M1b statt M1a, weil M1a vor dem Engpass bewusst knapp ist. Brauchst du T6 schon im Dezember, geht auch M1a.
- Abgrenzung zu den Nicht-Zielen: reiner Freitext, kein HP- oder Regelsystem (siehe [[Vision und Ziele]]).

- [x] T6 so aufgenommen (Emil im Chat, 2026-11-14)
- [x] Phase 1, M1b bestätigt (sonst Wunsch unten eintragen) (Emil im Chat, 2026-11-14)

Rückfrage Claude: Gehört die Notiz zum einzelnen Token in der Szene oder zur Vorlage in der Token-Bibliothek (T4), sodass z. B. jeder neue Goblin sie mitbringt?
Antwort Emil: Instanz (Emil im Chat, 2026-11-14)

Umgesetzt (Claude, 2026-11-14, vierte Durchsicht): Q-14 mit ja beantwortet (E-028). B1 wird mit dem Monitor geprüft, die Rückfallebene M2 in der Akzeptanz von B1 entfällt. Q-12 entschieden (E-027): Features aus Phase 3 (F5, F6, W4, T4) sind Kür.

Umgesetzt (Claude, 2026-11-14): T6 in Übersicht und Details übernommen, Notiz hängt an der Token-Instanz (E-032).

## Nachtrag (Claude, 2026-11-14): K1 Sicherheitsabfrage vor Kartenwechsel
Erweiterung von K1, kein neues Feature. Anlass: Beim Kartenwechsel gehen Fog und Tokens verloren, bis Speichern (K7) umgesetzt ist.
- K1 (Ergänzung): Vor einem Kartenwechsel fragt das DM-Fenster "Aktuelle Karte verlassen? Fog und Tokens gehen verloren." Akzeptanz: Bei "Nein" bleibt alles unverändert. Die Abfrage kommt nach der Dateiauswahl und vor dem Laden. Beim Start und nach Abbruch im Dateidialog kommt keine Abfrage.
- Mit K7 kann die Abfrage "Speichern / Verwerfen / Abbrechen" anbieten. Planung dort.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-14)

## Nachtrag (Claude, 2026-11-14): Genauigkeit der Akzeptanz K3
Präzisiert "Token auf Feld 1 und Feld 20 liegt exakt im Bildgrid". Ein Raster aus zwei Klicks ist nie genauer als die Klicks selbst. Gemessen bei 61,3 px pro Feld: 2 px Klickfehler ergeben bis 5,4 % Abweichung, 0,5 px ergeben 1,4 %.
- K3 (Präzisierung): "Exakt" heißt höchstens 2 % einer Zelle Abweichung, wenn die Ecken bei mindestens 400 % Zoom gesetzt werden (0,5 px Klickfehler auf der Karte). Klickt der DM weiter herausgezoomt, zeigt das DM-Fenster einen Hinweis, der Klick wird trotzdem angenommen (E-041).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-14)

## Nachtrag (Claude, 2026-11-14): K7 Laden und "Szene zeigen"
Erweiterung von K7, kein neues Feature. Grundlage: E-042, E-043.
- K7 (Ergänzung): Nach dem Laden einer Szene bleibt das Spielerfenster schwarz, bis der DM "Szene zeigen" klickt. Danach sehen die Spieler den gespeicherten Stand inklusive Fog. Akzeptanz: Direkt nach dem Laden enthält die Spielersicht weder Karte noch Tokens noch Grid.
- Autosave alle 30 Sekunden bei Änderungen und beim Schließen, in eine eigene Datei. Ist sie neuer als die Speicherung, fragt das Tool beim Laden nach der Wiederherstellung.
- Vor einem Kartenwechsel bietet die Abfrage "Speichern / Verwerfen / Abbrechen" (Ergänzung zum Nachtrag K1).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-14)

## Nachtrag (Claude, 2026-11-14): K7 Abfrage beim Schließen, Speichern unter, Kartenprüfung
Ergänzt den Nachtrag "K7 Laden und Szene zeigen". Anlass: Prüfung in frischer Sitzung (Befunde H2, M3, M5).
- Die Abfrage "Speichern / Verwerfen / Abbrechen" kommt auch beim Schließen des DM-Fensters, und nur wenn es ungespeicherte Änderungen gibt.
- Zusätzlich "Speichern unter …". Überschreibt eine Speicherung eine andere vorhandene Szene, fragt das Tool nach.
- Beim Laden wird neben Breite und Höhe die Dateigröße der Karte verglichen. Bei Abweichung nur Warnung.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-14)

## Nachtrag (Claude, 2026-11-14): F7 Rückgängig für Fog-Striche
Neues Feature, Anlass: Risiko versehentlichen Aufdeckens im Pinselmodus (Plan 7b2).

| ID | Feature | Phase | Aufwand pro Karte |
|---|---|---|---|
| F7 | Rückgängig für Fog-Striche (Strg+Z) | 1, Meilenstein M1b | keiner |

- F7: Strg+Z nimmt den letzten Fog-Strich zurück (Pinsel, Alles aufdecken, Alles zudecken), bis zu 20 Schritte. Akzeptanz: Nach Strg+Z zeigt das Spielerfenster sofort wieder den vorherigen Fog-Stand. Tokens und Grid sind davon nicht betroffen.

- [x] F7 aufgenommen, Phase 1, M1b (Emil im Chat, 2026-11-14)

## Nachtrag (Claude, 2026-11-15): K1 Warnung bei DM-Fassungen
Erweiterung von K1, kein neues Feature. Anlass: Mehrere Karten in `assets/` sind DM-Fassungen mit Beschriftungen ([[Kartenbestand]]).
- K1 (Ergänzung): Enthält der Dateiname einer Karte "DM" als eigenes Wort (z. B. `Cragmaw Hideout_DM.webp`, Groß- und Kleinschreibung egal), warnt das DM-Fenster vor dem Öffnen: "Das sieht nach einer DM-Fassung aus. Spieler sehen nach dem Aufdecken ihren Inhalt." Knöpfe "Trotzdem öffnen" und "Abbrechen", Standard "Abbrechen". Gilt für "Karte öffnen …" und für einen neu gewählten Kartenort beim Laden einer Szene.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-15)

## Nachtrag (Claude, 2026-11-16): Wünsche aus der Probesession, Phase 1, M1b
Anlass: Probesession zur Abnahme von M1a. Kürzel werden mit B2 eingeordnet.

| ID | Feature | Phase | Aufwand pro Karte |
|---|---|---|---|
| T7 | Token kopieren | 1, Meilenstein M1b | keiner |

- T7: Rechtsklick "Duplizieren" und Kürzel (Vorschlag Strg+D, festgelegt mit B2). Die Kopie übernimmt Größe, Farbe, Bild und Sichtbarkeit, bekommt eine neue ID und landet im freien Nachbarfeld. Akzeptanz: Kopie eines versteckten Tokens bleibt für Spieler versteckt.
- T5 (Ergänzung): Beim Loslassen gleitet das Token in etwa 0,15 s ins Feld statt zu springen, in beiden Fenstern. Akzeptanz: Endposition exakt eingerastet, Speichern sieht nur die Endposition.
- F1 (Ergänzung): Gedrückte Strg-Taste sperrt den Pinselstrich auf rein waagerecht oder senkrecht, je nach der ersten deutlicheren Zugrichtung. Akzeptanz: Bei gesperrtem Strich ändert sich die gesperrte Koordinate nicht.
- T1 (Ergänzung): Durchsichtige Stellen eines Token-Bildes zeigen die Token-Farbe statt der Karte.
- K7 (Ergänzung): Wird eine Karte geöffnet (Start oder "Karte öffnen …") und es gibt gespeicherte Szenen zu genau dieser Karte, fragt das Tool, ob eine davon geladen oder die Karte neu begonnen werden soll. Akzeptanz: Laden führt zur Sperre bis "Szene zeigen" (E-042), "Neu" verhält sich wie bisher.

- [x] Wünsche so aufgenommen, Phase 1, M1b (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-16): Änderungen nach dem Praxischeck von Einheit 10
Ändert die Akzeptanz aus dem Nachtrag "Wünsche aus der Probesession". Der ältere Text bleibt stehen, bei Widerspruch gilt dieser Nachtrag.
- T7 (Änderung): Kopien sind immer zuerst für Spieler versteckt, auch wenn das Original sichtbar ist (wie neue Tokens).
- T1 (Änderung): Tokens mit Bild behalten den schwarzen Rand. Das Bild ist vollständig sichtbar, also so verkleinert, dass es ganz in den Kreis passt. Freie Flächen und durchsichtige Bildstellen zeigen nahtlos die Token-Farbe.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-16): K7 Hinweis bei gesperrter Szene
Anlass: Praxischeck Einheit 14. Nach dem Laden blieb das Spielerfenster trotz "Alles aufdecken" schwarz, weil die Szene bis "Szene zeigen" gesperrt ist (E-042).
- K7 (Ergänzung): Solange eine Szene gesperrt ist, ist der Knopf "Szene zeigen" farbig hervorgehoben. Deckt der DM in dieser Zeit Fog auf, erinnert die Statuszeile: "Spieler sehen noch nichts – erst ‚Szene zeigen‘ klicken." Die Sperre selbst bleibt unverändert.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-16): B2 Spieler-Kamera vom DM-Fenster aus, B1 Vollbild-Knopf
Anlass: Prüfung des Plans zu Einheit 15 (Befund M4: für Rahmen, Knöpfe und Mausbedienung fehlte eine Akzeptanz). Die Kürzel aus B2 folgen mit Einheit 16.
- B2 (Ergänzung, Kamera): Der DM steuert den Ausschnitt des Spielerfensters vom DM-Fenster aus. Der Ausschnitt ist ein Zielbereich auf der Karte ("mindestens dieser Bereich ist sichtbar"), unabhängig von Fenster- und Beamergröße. Das DM-Fenster zeigt den tatsächlich sichtbaren Ausschnitt der Spieler als Rahmen, nur dort. Bedienung: mittlere Maustaste ziehen verschiebt den Rahmen, Strg+Mausrad zoomt die Spieler um die Rahmenmitte, Knöpfe "Spieler: hierher" und "Spieler: ganze Karte". Im Pinsel- und Kalibriermodus gesperrt. Das Spielerfenster selbst ist nicht mehr bedienbar (kein Mausrad, kein Ziehen). Akzeptanz: Der Rahmen weicht nach Vollbild, Esc und Größenänderung des Spielerfensters höchstens 1 Kartenpixel vom sichtbaren Ausschnitt ab. "Ganze Karte" zeigt auch Hochformat-Karten vollständig. Der Rahmen erscheint nie im Spielerfenster.
- B1 (Ergänzung): Knopf "Spieler: Vollbild" im DM-Fenster schaltet das Spielerfenster zwischen Vollbild auf dem zweiten Bildschirm und normalem Fenster um, ohne dass das Spielerfenster den Fokus braucht. Akzeptanz: Der Zielbereich bleibt beim Umschalten erhalten.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-16): B2 Genauigkeit und Bedienung nach der zweiten Prüfung
Ändert den Nachtrag "B2 Spieler-Kamera vom DM-Fenster aus" in zwei Punkten. Der ältere Text bleibt stehen, bei Widerspruch gilt dieser Nachtrag.
- Akzeptanz (Änderung, Prüfbefund P3): Der Rahmen weicht höchstens 1 Pixel des Spielerfensters ab, umgerechnet in Kartenpixel. "1 Kartenpixel" ist bei herausgezoomter Karte technisch nicht erreichbar.
- Bedienung (Änderung, Prüfbefund P6): Primär Maus, Touchpad muss auch gehen. Statt Strg+Mausrad zoomt Umschalt+Mausrad die Spieler (Strg+Mausrad ist unter Windows der Zwei-Finger-Zoom des Touchpads und bleibt beim DM-Fenster). Den Rahmen verschieben: mittlere Maustaste ziehen oder Umschalt+Linksziehen (Touchpad). Der Rahmen geht beim Ziehen mit.
- Knopf "Spieler: Vollbild" ohne zweiten Bildschirm gesperrt, nach dem Umschalten bleibt der Fokus beim DM-Fenster.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-16): B2 Rahmen bleibt auf der Karte
Anlass: Praxischeck Einheit 15. Ergänzt die Nachträge zu B2.
- B2 (Ergänzung): Ist der Spieler-Ausschnitt kleiner als die Karte (hineingezoomt), bleibt er ganz auf der Karte, auch beim Verschieben an den Rand. Ist er größer (z. B. Hochformat-Karte auf Breitbild), liegt die Karte mittig darin.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-16): B2 Kürzel (Einheit 16)
Anlass: Belegung der Kürzel, Antworten Emil im Chat (2026-11-16). Belegung im Plan Einheit 16 im [[Bearbeitungslog]].
- B2 (Ergänzung, Kürzel): Was den Spielern etwas zeigt oder verdeckt (Token zeigen und verbergen, alles aufdecken, alles zudecken, Szene zeigen), nur mit Strg+Umschalt. Kürzel wirken nur bei aktivem DM-Fenster, das Spielerfenster bleibt ohne Bedienung. Zoom per Taste: Plus/Minus für das DM-Fenster, Umschalt+Plus/Minus für die Spieler.
- Akzeptanz: Jedes Kürzel löst seine Aktion aus, kein Kürzel ist doppelt belegt. Jeder Knopf mit Kürzel zeigt es beim Hovern im Tooltip. F1 zeigt alle Kürzel. Im Pinsel- und Kalibriermodus wirken nur die dort erlaubten Kürzel. Pfeiltasten ohne markiertes Token oder ohne Grid haben keine Wirkung.
- T7 (Ergänzung): Kürzel Strg+D festgelegt.
- T6 (Ergänzung): Kürzel N, nur bei genau einem markierten Token.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-16): B3 Anzeige-Profile nach der ersten Prüfung
Anlass: Prüfung des Plans zu Einheit 17, Entscheidungen Emil im Chat (E-053, E-054). Ergänzt B3.
- Werte: Helligkeit und Kontrast der Karte, Fog-Farbe der Spieler (Schwarz, Dunkelgrau, Dunkelblau), Grid der Spieler (Stärke 1 bis 10 % der Feldgröße, Farbe), Token-Größe bei den Spielern, Standard-Zoom (N Felder waagerecht oder ganze Karte). Fog-Deckkraft und Beschriftungen gehören nicht zu B3 (E-040, es gibt keine Beschriftungen).
- Fog-Farbe einheitlich: Zugedeckte Stellen, Fog-Fläche und Hintergrund des Spielerfensters haben genau die Fog-Farbe. Eine gesperrte Szene ist ein einfarbiges Fenster ohne erkennbare Kartenform.
- Standard-Zoom: gilt beim Start, beim Kartenwechsel, beim Laden und wenn eine Szene zum ersten Mal ein Grid bekommt, nicht beim Neu-Kalibrieren. Ohne Grid ganze Karte.
- Der Knopf im DM-Fenster zeigt das aktive Profil ("Anzeige: Beamer …").
- Akzeptanz (Ergänzung): Profilwechsel ändert Helligkeit, Kontrast, Fog-Farbe, Grid und Token-Größe sofort. Der Standard-Zoom wirkt erst beim nächsten Start, Kartenwechsel oder Laden. Zugedeckte Stellen zeigen bei jeder Einstellung nur die Fog-Farbe. Abbrechen im Dialog stellt den vorherigen Stand her.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-16)

## Nachtrag (Claude, 2026-11-17): B3 nach der zweiten Prüfung
Anlass: Zweite Prüfung des Plans zu Einheit 17, Entscheidungen Emil im Chat (E-055). Ergänzt den Nachtrag "B3 Anzeige-Profile nach der ersten Prüfung", bei Widerspruch gilt dieser.
- Standard-Zoom: N Felder waagerecht, höchstens die Kartenbreite. Danach lässt sich die Spieler-Kamera wie gewohnt hinein- und herauszoomen, bis die ganze Karte sichtbar ist, auch bei Hochformat-Karten. Bei der ersten Kalibrierung springt nur die Spieler-Kamera, das DM-Fenster bleibt.
- Dialog: bearbeitet beide Profile. OK speichert beide und das gewählte aktive Profil, Abbrechen verwirft alles, "Standard" setzt nur das gezeigte Profil zurück.
- Standardwerte beider Profile wie das Spielerfenster bisher: Helligkeit 0 %, Kontrast 100 %, Fog Schwarz, Grid Schwarz 2 %, Token-Größe 100 %, Standard-Zoom "ganze Karte".
- Fehlende oder kaputte Datei, unbekannte Formatversion: Standardwerte, Hinweis in der Statuszeile, die Datei wird erst bei OK geschrieben.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-17)

## Nachtrag (Claude, 2026-11-17): B3 und B2 nach der Prüfung zu P1
Anlass: Prüfung nur zum Befund P1, Entscheidungen Emil im Chat (E-056). Ändert den Nachtrag "B3 nach der zweiten Prüfung" beim Standard-Zoom, bei Widerspruch gilt dieser.
- B2 (Spieler-Kamera): Der Spieler-Ausschnitt ist nie breiter als die Karte und nie höher als die Karte, beide Grenzen gelten getrennt. Herauszoomen zeigt am Ende die ganze Karte, auch bei Hochformat-Karten im Breitbild. Nach jedem Fensterwechsel (Vollbild, Esc) zeigt das Spielerfenster höchstens die ganze Karte.
- B3 (Standard-Zoom): N Felder waagerecht für die Fenstergröße beim Start bzw. Kartenwechsel, höchstens die Kartenbreite, die Mindestgröße hat Vorrang. Kennt das Programm die Fenstergröße beim Start noch nicht, rechnet es einmal nach, sobald sie kommt, solange der DM die Spieler-Kamera nicht bedient hat. Spätere Wechsel (Vollbild, Esc) behalten den Ausschnitt (B1).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-17)

## Nachtrag (Claude, 2026-11-17): B2 Kürzel nach der Abnahme M1b
Anlass: Wunsch Emil in der Abnahme M1b. Ergänzt den Nachtrag "B2 Kürzel (Einheit 16)".
- "Speichern unter" hat kein Kürzel mehr (bisher Strg+Umschalt+S). Es bleibt über den Knopf erreichbar. Strg+S speichert weiter.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-17)

## Nachtrag (Claude, 2026-11-17): Neues Feature S1 Sicherung
Anlass: Q-16 in [[Offene Fragen]], Antworten Emil im Chat (E-060). Phase 1, vor M2 (spätestens vor Session 1).
- S1: Sicherung des ganzen Projektordners (Code mit Git-Historie, Karten, Token-Bilder, Szenen, Anzeige-Profile) als datierte ZIP-Datei in `%OneDrive%\dnd-tool-backup`, die 10 neuesten bleiben. Auslösen beim Schließen des Tools (Abfrage) und jederzeit per Knopf oder Befehl. Hinweis beim Start, wenn die neueste Sicherung älter als 7 Tage ist.
- Akzeptanz: Eine Sicherung lässt sich mit dem Prüfbefehl vollständig wiederherstellen (Git-Historie und alle Karten vorhanden). Der Projektordner wird beim Sichern nie verändert. Im Zielordner werden nur eigene Sicherungen gelöscht.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-17)

## Nachtrag (Claude, 2026-11-18): Akzeptanz Phase 2 (W1 bis W3, F2 bis F4, F7)
Anlass: Prüfung des Architekturplans Phase 2 (Befund H7), Entscheidungen Emil im Chat (E-062, E-063). Ergänzt die Features ohne bisheriges "Akzeptanz:".
- W1: Wände nur mit Grid. Polylinie (mit "schließen"), Rechteck-Raum, Fangen auf Gitterpunkte (Ecken und Kantenmitten), bestehende Endpunkte haben Vorrang, Endpunkte verschieben, Wand löschen. Akzeptanz: Der Dungeon-Abschnitt von Cragmaw Hideout ist in unter 45 Minuten eingezeichnet (Stoppuhr). Es gibt keine Wand der Länge null und keine doppelte Wand. Wände erscheinen nie im Spielerfenster.
- W2: In Phase 2 nur Türen. Eine Tür auf einer Wand teilt sie in Wand, Tür, Wand. Akzeptanz: Eine geschlossene Tür sperrt die Sicht wie eine Wand, eine offene gar nicht. Eine gelöschte Tür wird wieder zur Wand, ohne Lücke.
- W3: Klick auf eine Tür im DM-Fenster öffnet oder schließt sie. Ein Token unter dem Mauszeiger hat Vorrang, in den Werkzeugen wirkt der Klick nicht. Akzeptanz: Nach dem Öffnen sieht die Figur durch die Tür, nach dem Schließen nicht mehr. Strg+Z nimmt das Umschalten samt neu Erkundetem zurück.
- F2: Sicht aus Wänden und geschlossenen Türen, unbegrenzte Sichtweite bis F5 (Phase 3). Akzeptanz: Kein Punkt ist sichtbar, den die Prüfung der Sichtlinie gegen alle Wände nicht sieht, in Zufallsräumen und in den Sonderfällen (Ecken, T-Stöße, kollineare Wände, Strahl durch einen Endpunkt, Token auf einer Wand). Vom Ablegen einer Figur bis zum fertigen Spielerbild höchstens 200 ms ohne Überblendung (Town Square, 1500 Wandstücke, 4 Figuren).
- F3: Drei Stufen bei den Spielern: unbekannt in Fog-Farbe voll deckend, erkundet als abgedunkelte Karte ohne Tokens außer Spielerfiguren, sichtbar normal. Akzeptanz: Das Gedächtnis überlebt Speichern und Neustart. Pinsel aufdecken ergänzt es, zudecken entfernt daraus. Eine kaputte Wandliste schaltet die automatische Sicht beim Laden aus, mit Warnung. Wechsel der Sicht beim Ablegen und bei Türen werden übergeblendet, alles, was verdeckt, wirkt sofort.
- F4: Die Sicht ist die Vereinigung aller Spielerfiguren (bis 4), die für die Spieler sichtbar sind. Akzeptanz: Eine versteckte Figur trägt nichts bei und erscheint nicht bei den Spielern.
- F7 (Erweiterung): Strg+Z und Strg+Y gelten gemeinsam für Fog, Wände, Türen und Tür-Umschalten.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Akzeptanz Phase 2 nach zweiter Prüfung
Anlass: Zweite Prüfung des Architekturplans, Entscheidungen Emil im Chat (E-064). Ändert den Nachtrag "Akzeptanz Phase 2", bei Widerspruch gilt dieser.
- F7: bleibt unverändert (Strg+Z nur für Fog). Die Erweiterung auf Wände und Türen entfällt. Im Wand-Werkzeug nimmt Strg+Z Wandänderungen zurück.
- W1 (Ergänzung): Werkzeuge "Zeichnen" und "Auswählen" getrennt. Ein verschobener Endpunkt nimmt alle angeschlossenen Wände mit. Überlappende Wände auf einer Linie gibt es nicht. Akzeptanz zusätzlich: Strg+Z im Wand-Werkzeug nimmt die letzte Wandänderung zurück.
- W2 (Änderung): Tür löschen macht sie wieder zur Wand, die Teilung bleibt. Akzeptanz: Eine offene Tür sperrt die Sicht nicht, auch zwischen zwei angrenzenden Rechteck-Räumen.
- W3 (Änderung): Statt Strg+Z schließt ein zweiter Klick die Tür. Verdeckt ein Token die Tür, schaltet das Rechtsklick-Menü. Als Klick zählt nur eine Mausbewegung unter 4 Bildschirmpixeln.
- F2 (Ergänzung): Eine Figur, deren Mitte auf einer Wand oder geschlossenen Tür liegt, liefert keine Sicht, das DM-Fenster zeigt einen Hinweis. Akzeptanz: Höchstens 0,5 % der Punkte, die die Sichtlinien-Prüfung sieht, fehlen. Kein Punkt ist sichtbar, den sie nicht sieht.
- F3 (Änderung): Gedächtnis entsteht nur an den Orten, an denen Figuren abgelegt werden. Ausschalten der automatischen Sicht sperrt das Spielerbild bis "Szene zeigen". Eine Szene mit kaputter Wandliste lädt nicht, die Datei bleibt unverändert. Überblendet wird nur die Karte, Tokens erscheinen und verschwinden sofort.
- Format: Szenen ohne Wände, ohne Spielerfiguren und mit ausgeschalteter Sicht bleiben in Format 2 und öffnen sich im Stand `m1b`. Eine Szene in Format 3 wird nie zurück in Format 2 gespeichert.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Akzeptanz Phase 2 nach dritter Prüfung
Anlass: Dritte Prüfung des Architekturplans, Entscheidungen Emil im Chat (E-065). Ändert die Nachträge "Akzeptanz Phase 2" und "Akzeptanz Phase 2 nach zweiter Prüfung", bei Widerspruch gilt dieser.
- F7 (Änderung): Strg+Z nimmt nur die Punkte des letzten Strichs zurück. Gedächtnis, das seit dem Strich entstanden ist, bleibt. Akzeptanz: Strich, dann Figur ablegen, dann Strg+Z: nur der Strich ist zurückgenommen.
- F3 (Präzisierung): Gedächtnis entsteht nur bei drei Ereignissen: Ablegen einer Spielerfigur (nach Ende von Ziehen oder Gleiten), Umschalten einer Tür, Einschalten der automatischen Sicht. Wand-Änderungen, Grid und Laden berechnen nur die aktuelle Sicht. Eine Tür übernimmt das Gedächtnis erst nach der Doppelklick-Zeit des Systems, ein zweiter Klick davor bricht ab. Überblendet wird nur, wenn Punkte nur heller werden, sonst wechselt das Bild sofort. Die Abfrage beim Ausschalten der Sicht sagt: "Nach Szene zeigen sehen die Spieler alles Erkundete hell, auch Tokens darin. Vorher mit dem Pinsel aufräumen." Akzeptanz: Wand löschen und Strg+Z im Wand-Werkzeug lassen das Gedächtnis unverändert. Ein Doppelklick auf eine Tür lässt das Gedächtnis unverändert.
- F2 (Präzisierung): Eine Mitte gilt als "auf der Wand" bis 0,5 Kartenpixel Abstand, in Berechnung und Testreferenz gleich. Auch die Referenz sieht dann nichts. Vor Einheit 23 wird auf einer Kopie der Cragmaw-Szene gemessen, wie oft das vorkommt. Danach entscheidet Emil zwischen "keine Sicht" und Plan B "Sicht beider Seiten vereinigt". Akzeptanz (ersetzt die Schranke 0,5 %): Jeder fehlende Punkt liegt höchstens einen Maskenpunkt von einer Wand oder einem Strahl durch einen Endpunkt entfernt. Kein Punkt ist zu viel sichtbar. Punkte auf einer Wand gelten in Berechnung und Referenz als nicht sichtbar.
- W1, W2 (Ergänzung): Eine neue Wand wird an jeder Tür geteilt, die Tür bleibt. Nach jedem Anlegen und Verschieben wird die Wandliste bereinigt (Überlappungen zusammenführen, Länge null entfernen). Eine Tür auf einer Tür wird abgelehnt.
- Duplizieren (Strg+D): Die Kopie einer Spielerfigur bekommt keine Markierung.
- Laden: Nur Strukturfehler (fehlende Felder, falsche Typen, NaN) brechen ab. Regelverstöße bereinigt das Tool mit Warnung. Die Meldung nennt die Wandnummer und die OneDrive-Sicherung. Die automatische Sicherung wird erst nach erfolgreichem Laden gelöscht (K7).
- Format: Warnung beim ersten Wechsel einer Szene auf Format 3. Bis M2 bekommt die Session-1-Szene keine Wände und keine Markierungen.
- Bewusst hingenommen: `m1b` bietet Szenen in Format 3 an und meldet dann "Unbekannte Formatversion". Spielerfiguren sind beim Ziehen live und ungefiltert sichtbar, das verrät den Weg, nicht die Karte.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Akzeptanz Phase 2 nach vierter Prüfung
Anlass: Vierte, kurze Prüfung zu H1 und H3, Entscheidungen Emil im Chat (E-067). Ändert die bisherigen Nachträge zu Phase 2, bei Widerspruch gilt dieser.
- F3 (Änderung): Gedächtnis entsteht nur, wenn die automatische Sicht eingeschaltet **und** die Szene für die Spieler freigegeben ist. Automatische Ereignisse sind dann: Ablegen einer Spielerfigur, Tür umschalten, Sicht einschalten, "Szene zeigen". Pinsel, "Alles aufdecken" und Fog-Rückgängig bleiben bewusste Handlungen des DM. Sichtänderungen ohne Ereignis (Sichtbarkeit, Markierung, Größe) werden erst beim nächsten Ereignis übernommen. Laden setzt den Schalter direkt und ist kein Ereignis. Einschalten hebt die Sperre nicht auf und zeigt einen Hinweis, dass Gedächtnis entsteht. Akzeptanz: In einer gesperrten Szene entsteht nie Gedächtnis, auch nicht beim Ablegen einer Figur.
- Türen (Ergänzung W3, F3): Eine geöffnete Tür sehen die Spieler erst nach der Doppelklick-Zeit offen, eine geschlossene sofort zu. Ein Tür-Klick beendet zuerst ein laufendes Gleiten. Der Timer gehört zur Szene und endet beim Szenenwechsel. Test mit echtem Doppelklick.
- Ziehen: Pfeiltasten setzen das Signal "DM zieht oder gleitet". Ein Moduswechsel beendet zuerst das Ziehen. Für eine gezogene Figur zählt bei der Sicht die Position vom Beginn des Ziehens.
- F2 (Präzisierung): "Auf der Wand" heißt höchstens 0,5 Kartenpixel Abstand zu einer Strecke einschließlich Endpunkten. Es zählen Wände und geschlossene Türen. Offene Türen zählen nicht, ihre Rahmenpunkte als Wand-Endpunkte schon. Eine Mitte auf dem Kartenrand oder außerhalb liefert keine Sicht. Rastern und Referenz nutzen dieselbe Randregel. Plan B "Sicht beider Seiten" entfällt, er macht geschlossene Türen durchsichtig.
- W1 (Änderung): Wand-Endpunkte rasten nur an Gitterecken und bestehenden Endpunkten ein, nicht an Kantenmitten.
- Messung vor Einheit 23: Das Tool zeigt alle Feldmitten und Kreuzungen auf einer Wand an, Emil markiert auf einer Kopie der Cragmaw-Szene die echten Standplätze. Bei mehr als 3 echten Standplätzen kommt Plan C (Ursprung rückt von der Wand weg), vorher Prüfung in frischer Sitzung.
- F7 (Präzisierung): Strg+Z setzt einen Punkt nur zurück, wenn er seit dem Strich unverändert ist.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Organische Wände und Tokens auf Wandfeldern
Anlass: Wunsch Emil im Chat. Die Karten haben organisch verlaufende Wände, für den Editor und später für die automatische Erkennung (W5). Entscheidungen Emil im Chat (E-068). Ändert die bisherigen Nachträge zu Phase 2, bei Widerspruch gilt dieser.
- W1 (Änderung): Wand-Punkte werden frei gesetzt. Eingerastet wird nur an bestehenden Endpunkten und auf bestehenden Wänden, damit keine Lücken entstehen. Gitter-Einrasten nur mit gedrückter Alt-Taste. Ersetzt "Wand-Endpunkte nur an Gitterecken" (Plan D, E-067). W5 liefert später ebenfalls freie Linienzüge.
- F3, F4 (Änderung): Ein Token ist für die Spieler sichtbar, sobald irgendein Teil seiner Felder in der aktuellen Sicht liegt. Liegt ein Token auf einem Feld, durch das eine Wand läuft, gilt es als im Raum und ist zu sehen. Bewusst hingenommen: Ein Token im Nachbarraum auf einem Feld, das eine dünne Trennwand schneidet, wird ebenfalls gezeigt (nur das Token, nicht die Karte).
- F2 (Änderung): Liegt die Mitte einer Spielerfigur auf einer Wand (0,5 Kartenpixel), sieht sie vom größeren Teil ihrer Felder aus. Teilt die Wand die Felder genau zur Hälfte, gibt es keine Sicht und einen Hinweis im DM-Fenster. Ersetzt Plan A, die Messung auf Cragmaw und Plan C (E-067). Die genaue Regel für "größerer Teil" und "genau zur Hälfte" wird vor Einheit 23 in frischer Sitzung geprüft.
- Akzeptanz zusätzlich: Ein Token auf einem Feld, durch das eine schräge Wand läuft, ist sichtbar, wenn der Raum sichtbar ist. Eine Spielerfigur auf einer schrägen Wand sieht den Raum, in dem der größere Teil ihres Felds liegt.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Rechteck-Räume rasten am Gitter ein
Anlass: Plan Einheit 21, Entscheidung Emil im Chat (E-069). Ergänzt W1 im Nachtrag "Organische Wände und Tokens auf Wandfeldern".
- W1 (Ergänzung): Die Ecken eines Rechteck-Raums rasten ohne Alt an Gitterecken ein, mit Alt sind sie frei. Für Linienzüge gilt weiter: frei, Gitter mit Alt.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Strg-Sperre beim Wände zeichnen
Anlass: Wunsch Emil im Chat, Entscheidung Emil im Chat (E-070). Ergänzt W1.
- W1 (Ergänzung): Mit gedrückter Strg-Taste verläuft das nächste Stück eines Linienzugs vom letzten Punkt aus genau waagerecht oder senkrecht, wie die Strg-Sperre beim Pinsel. Die Achse folgt pro Stück der größeren Mausbewegung. Die Sperre geht dem Einrasten vor. Ein Endpunkt, der genau auf der gesperrten Linie liegt, fängt trotzdem (zum Beispiel der Startpunkt beim Schließen). Strg+Alt setzt die freie Koordinate auf die nächste Gitterlinie. Erster Punkt, Rechteck-Räume, Auswählen und Türen bleiben unverändert.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Sicht und Lückenschutz nach Prüfung von E-068
Anlass: Prüfung in frischer Sitzung nach E-068, Entscheidungen Emil im Chat (E-071). Ändert die Nachträge zu Phase 2, bei Widerspruch gilt dieser.
- F3, F4 (Änderung, Standort-Regel): Ein Token steht in dem Teil seines Fußabdrucks, in dem sein Ursprung liegt (dieselbe Regel wie bei den Spielerfiguren). Ist dieser Teil in der aktuellen Sicht, ist das Token sichtbar. Ein Token auf einem Feld, das eine Wand anschneidet, gilt damit als im Raum, solange der größere Teil seines Felds im Raum liegt. Ersetzt "sichtbar, sobald irgendein Teil sichtbar ist" aus dem Nachtrag "Organische Wände und Tokens auf Wandfeldern". Das dort hingenommene Leck an dünnen Trennwänden entfällt.
- Definitionen (F2, F3): Fußabdruck ist ein Quadrat um die Token-Mitte mit der Seite des Token-Durchmessers, für alle Größen. Teile sind Maskenpunkte des Fußabdrucks, die zusammenhängen, ohne dass eine sperrende Strecke dazwischen liegt (im Zweifel getrennt). Punkte außerhalb der Karte zählen nicht. "Genau zur Hälfte": Die zwei größten Teile unterscheiden sich um höchstens 2 Punkte oder 5 %. Ursprung: der Maskenpunkt im größten Teil mit mindestens 2 Kartenpixeln Abstand zu jeder Wand, der der Token-Mitte am nächsten liegt. Gibt es keinen, sieht die Figur nichts, Hinweis im DM-Fenster. Liegt die Mitte frei, ist ihr Teil der Standort. Die Testreferenz nutzt dieselbe Funktion. Ersetzt "Mitte auf dem Rand: keine Sicht" (E-067).
- Ausgeschaltete Sicht: Für Tokens gilt weiter die Mittelpunkt-Regel wie heute (E-040).
- Lückenschutz (F2): Die Sicht verlängert jede sperrende Strecke rechnerisch um 1 Kartenpixel an beiden Enden, die gespeicherten Wände bleiben unverändert. Kreuzen sich zwei Wände ohne gemeinsamen Punkt, gilt der Schnittpunkt als zusätzliches Strahlziel. Akzeptanz: Kein Punkt sichtbar, den die Referenz nicht sieht, auch bei Kreuzungen und Spalten unter 1 px.
- W1 (Ergänzung): Die Strg-Sperre fängt auch den Punkt, an dem die gesperrte Linie eine nahe Wand schneidet (ergänzt E-070). Ecken eines Rechteck-Raums rasten an einem bestehenden Endpunkt im Fangradius ein, sonst am Gitter (ergänzt E-069). In den Wand-Werkzeugen zeigt das DM-Fenster offene Enden: Endpunkte, an denen keine andere Wand oder Tür ansetzt.
- Leistung (F2): Abnahme 200 ms vom Ablegen bis zum Bild bei 1500 Wandstücken, davon 120 ms Sicht und 80 ms Snapshot und Zeichnen. Messung in Einheit 23 mit 1500, 3000 und 5000 Wandstücken, je 20 Läufe, auf Emils Laptop. 5000 nur zur Information für W5.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-18): Sicht nach Prüfung des Plans für Einheit 23
Anlass: Prüfung des Plans für Einheit 23 in frischer Sitzung, Entscheidungen Emil im Chat (E-072). Ändert den Nachtrag "Sicht und Lückenschutz nach Prüfung von E-068", bei Widerspruch gilt dieser.
- Lückenschutz (Änderung): Statt die Wände um 1 px zu verlängern, setzt die Sicht ein kurzes sperrendes Verbindungsstück von jedem Endpunkt zum nächsten Punkt einer anderen Strecke, wenn diese höchstens 1 Kartenpixel entfernt ist. Es ist dieselbe Regel wie bei den roten Punkten: Was nicht als offenes Ende markiert ist, ist für die Sicht geschlossen. Strahlen zielen auf die echten Endpunkte, die Enden der Verbindungsstücke und die Schnittpunkte. Offene Türen behalten ihre volle Breite.
- Standort (Änderung): Der Standort ist der Teil, den die genaue Token-Mitte erreicht: der nächste Maskenpunkt, dessen Verbindung zur Mitte keine sperrende Strecke schneidet. Nur wenn die Mitte auf einer Wand liegt (höchstens 0,5 px), gilt der größte Teil. Die Hälfte-Regel gilt nur in diesem Fall, die 5 % beziehen sich auf den größeren Teil.
- Token-Regel (Ergänzung): Ein Token, dessen Mitte auf einer Wand liegt und dessen Feld genau halbiert ist oder das keinen Ursprung hat, ist für die Spieler nicht sichtbar.
- Festlegungen (Ergänzung): "Auf der Wand" heißt höchstens 0,5 px Abstand zu einer sperrenden Strecke. "Höchstens einen Maskenpunkt entfernt" heißt höchstens 4 px. Teile über Vierer-Nachbarschaft, eine Verbindung, die eine sperrende Strecke schneidet oder berührt (0,5 px), trennt. Das Quadrat des Fußabdrucks ist halboffen, gezählt wird nach Punktmitten. Der Kartenrand begrenzt nur die Strahlen und zählt für Ursprung, Teile und "Mitte auf Wand" nicht als Wand. Gleichstand beim Ursprung: kleinster Abstand, dann kleineres y, dann kleineres x. Status pro Figur zusätzlich "Mitte außerhalb der Karte" und "versteckt" (versteckte Figuren liefern keine Sicht).
- Leistung (Änderung): 120 ms, wenn eine Figur abgelegt wird. 250 ms, wenn alle Figuren neu gerechnet werden (Tür, Laden, Wand ändern). Ein Türklick schaltet nur die Tür, die Vorbereitung der Wände hängt nur an ihrer Form.
- Tests (Ergänzung): unabhängig von der Referenz geschlossene Zufallsräume mit Spalten unter 1 px (außerhalb nichts sichtbar), eine zusätzliche Wand vergrößert die Sicht nie, um 90° gedrehte Szene ergibt die gedrehte Maske. Zellgröße 70 im Test.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-18)

## Nachtrag (Claude, 2026-11-22): Sicht nach zweiter Prüfung des Plans für Einheit 23
Anlass: Zweite Prüfung des Plans in frischer Sitzung, Entscheidungen Emil im Chat (E-073). Ändert den Nachtrag "Sicht nach Prüfung des Plans für Einheit 23", bei Widerspruch gilt dieser.
- Verbindungsstücke (Änderung): für jeden Endpunkt, auch wenn ihn mehrere Strecken teilen, zu jeder Strecke und zum Kartenrand, wenn höchstens 1 px entfernt. Strecken, die den Endpunkt teilen, zählen nicht. Stücke der Länge null entfallen. Ein Verbindungsstück sperrt, wenn mindestens eine seiner beiden Strecken sperrt (Wand an Tür sperrt immer, Tür an Tür nur, solange eine zu ist). Ein Wandende höchstens 1 px vor dem Kartenrand ist kein offenes Ende (rote Punkte).
- Schnittpunkte: aller Strecken aus der Vorbereitung, auch von Türen und Verbindungsstücken.
- Genauigkeit: Treffer- und Vorzeichen-Prüfung mit fester Toleranz 1·10⁻⁹ px, in Berechnung und Referenz gleich. Nebenstrahlen zwischen 1·10⁻⁶ und 6·10⁻⁴ rad.
- Standort (Ergänzung): Nur Punkte im Fußabdruck zählen. Punkte höchstens 0,5 px von einer sperrenden Strecke gehören zu keinem Teil. Für die Verbindung Mitte zu Punkt gilt dieselbe Regel wie zwischen Teilen, gesperrt wird im aktuellen Türzustand einschließlich der Verbindungsstücke. Gleichstand: kleiner Abstand, dann kleineres y, dann kleineres x. Ist kein Punkt erreichbar: Status "kein Ursprung".
- Status: Vorrang versteckt, Mitte außerhalb der Karte, halbiert, kein Ursprung.
- Leistung (Ergänzung): Die Vorbereitung (nur nach Formänderung der Wände oder beim Laden) hat eine eigene Grenze von 300 ms bei 1500 Stücken und zählt nicht zu den 250 ms. Einheit 23 beginnt mit der Strahlprüfung und ihrer Messung. Liegt sie über 62 ms pro Figur, stoppt die Einheit, Emil entscheidet zwischen Optimieren, höherer Grenze und Feldsicht.
- Tests (Ergänzung): Pflichtfälle Tür über T-Stoß offen, ganze Wand als Tür mit Spalt am Rahmen, Wandende 0,5 px vor dem Kartenrand. Keine dritte Prüfung des Plans.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-22)

## Nachtrag (Claude, 2026-11-22): Leistungsgrenze 1000 Wandstücke
Anlass: Stopp-Punkt in Einheit 23 (Messung über der Grenze), Entscheidung Emil im Chat (E-074, Option A). Ändert die Leistungsangaben der Nachträge zu E-071 bis E-073.
- F2 (Änderung): Die Leistungsgrenzen gelten bei 1000 Wandstücken statt 1500: 120 ms für eine Figur, 250 ms für alle Figuren, 300 ms für die Vorbereitung. Gerechnet wird weiter in voller Genauigkeit. Gemessen (Town Square, 4 Figuren): 1000 Stücke 45 ms je Figur, Vorbereitung 184 ms.
- W1 (Ergänzung): In den Wand-Werkzeugen zeigt die Statusleiste die Zahl der Wandstücke der Szene. Ab mehr als 1000 Stücken erscheint eine Warnung, dass die Sicht langsam werden kann.
- Merkposten vor W5: schnellere Strahlprüfung, etwa ein Winkel-Sweep, der pro Richtung nur die vorderste Wand betrachtet (Hinweis Emil: Wände hinter einem Treffer spielen keine Rolle). Erst dann mehr als 1000 Stücke.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-22)

## Nachtrag (Claude, 2026-11-22): Halbe-Felder-Regel für Tokens
Anlass: Praxischeck 25a, Wunsch Emil im Chat: Tokens erschienen, sobald ein minimaler Teil ihres Felds sichtbar war. Entscheidung Emil im Chat (E-078). Ersetzt die Token-Regel der Nachträge zu E-071 und E-072.
- F3, F4 (Änderung): Bei eingeschalteter Sicht ist ein Token (keine Spielerfigur) für die Spieler sichtbar, wenn mindestens die Hälfte seines Felds in der aktuellen Sicht liegt. Feld: Quadrat in Token-Größe um die Mitte, gezählt werden nur Punkte in der Karte und nicht auf einer Wand. Spielerfiguren bleiben ungefiltert, bei ausgeschalteter Sicht gilt die Mittelpunkt-Regel.
- Folgen (bewusst): Ein Monster mit mehr als der Hälfte seines Felds auf der sichtbaren Seite einer dünnen Wand oder Tür ist sichtbar, auch wenn seine Mitte dahinter liegt. Große Tokens, die nur zu einem kleineren Teil in die Sicht ragen, bleiben unsichtbar. Ein Monster, das nur mit einer Ecke um eine Ecke lugt, sehen die Spieler nicht.
- Für die Sicht der Spielerfiguren bleiben Standort, Ursprung und "halbiert" unverändert (E-071 bis E-073).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-23)

## Nachtrag (Claude, 2026-11-23): F8 Tokens am Fog-Rand abschneiden
Anlass: Wunsch Emil im Chat. Neues Feature, Entscheidungen Emil im Chat.
- F8: Im Spielerfenster ist von einem Token (keine Spielerfigur) nur der Teil zu sehen, der im aktuell gesehenen Bereich liegt (Stufe 2). Im nur Erkundeten und im Fog ist es abgeschnitten. Mit dem Pinsel gilt dasselbe für den aufgedeckten Bereich. Welche Tokens die Spieler sehen, bleibt unverändert (Mittelpunkt-Regel, Halbe-Felder-Regel E-078).
- Spielerfiguren sind immer ganz und hell zu sehen, auch im Erkundeten und im Fog. Dafür trägt jedes Token im Snapshot das Kennzeichen "Spielerfigur" (ja/nein).
- Akzeptanz: Ein Monster halb im Fog zeigt nur den hellen Teil. Eine Spielerfigur im Fog ist ganz zu sehen. Positionen, Größe, Einrasten und Grid bleiben unverändert.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-23)

## Nachtrag (Claude, 2026-11-23): Sichtbar ist, was zu sehen ist (E-080, E-081)
Anlass: Praxischeck F8 und Architekturänderung Emil im Chat. Ersetzt die Mittelpunkt-Regel (E-040) und die Halbe-Felder-Regel (E-078) für Tokens.
- F1, F3, F4 (Änderung): Ein Token (keine Spielerfigur) ist für die Spieler zu sehen, sobald mindestens ein Punkt seines Felds gesehen wird: bei ausgeschalteter Sicht aufgedeckt, bei eingeschalteter Sicht in der aktuellen Sicht. Das Spielerfenster zeigt nur den gesehenen Teil (F8). Im nur Erkundeten und im Fog verschwindet es. Feld: Quadrat in Token-Größe um die Mitte. Ein sehr kleines Token ohne Punkt im Feld zählt mit dem Punkt unter seiner Mitte.
- Spielerfiguren (E-080): bei Sicht an und aus nie gefiltert, immer ganz und hell, nur versteckte fehlen.
- Akzeptanz: Ein Monster mit der Mitte im Fog, dessen Feld in den aufgedeckten Bereich ragt, ist mit diesem Teil zu sehen. Ein Monster ganz im Fog fehlt. Eine Spielerfigur im Fog ist ganz zu sehen.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-23)

## Nachtrag (Claude, 2026-11-23): Nacharbeiten nach Prüfung 25b (E-082)
Anlass: Prüfung 25b in frischer Sitzung, Entscheidungen Emil im Chat. Ändert die bisherigen Nachträge zu Phase 2, bei Widerspruch gilt dieser.
- F7 (Präzisierung): Ein Pinselstrich, der Punkte auf- und im selben Zug wieder zudeckt, ändert diese Punkte nicht. Strg+Z mitten im Strich nimmt das bisher Gemalte zurück, der Rest des Zugs ist ein eigener Schritt.
- W3 (Änderung): Das Rechtsklick-Menü wirkt sofort und ohne Wartezeit, es setzt den Zustand, den es anzeigt. Nach dem Schließen oder Abbrechen nimmt dieselbe Tür für die Doppelklick-Zeit keinen Klick an. Ein Klick auf eine andere Tür öffnet die wartende sofort.
- Akzeptanz: Ein Doppelklick auf eine offene Tür schließt sie und lässt sie zu. Drei schnelle Klicks auf eine geschlossene Tür lassen sie zu. Aufdecken und mit Umschalt im selben Zug zudecken, dann Strg+Z: Der Bereich bleibt zu.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-23)

## Nachtrag (Claude, 2026-11-23): Überblendung und Abnahme 25c (E-083, E-084)
Anlass: Plan 25c, Prüfung in frischer Sitzung, Entscheidungen Emil im Chat. Ändert die bisherigen Nachträge zu Phase 2, bei Widerspruch gilt dieser.
- F2 (Änderung): Die Abnahme "vom Ablegen einer Figur bis zum fertigen Spielerbild höchstens 200 ms" gilt bei 1000 Wandstücken wie die übrigen Grenzen (E-074). Gemessen wird ab dem letzten Verschieben bis nach dem Neuzeichnen, mit eingeschalteter Überblendung und gezeigtem Spielerfenster. 1500 Stücke werden nur berichtet.
- F3 (Präzisierung zu E-065): Überblendet wird pro Punkt. "Heller" heißt höhere Stufe (unbekannt, erkundet, sichtbar). Heller gewordene Punkte blenden von der alten Stufe in die neue über, dunkler gewordene wechseln sofort. Tokens erscheinen und verschwinden sofort. Nach einer Sperre oder ganz zugedeckt blendet die Karte aus der Fog-Farbe ein.
- B3 (Ergänzung): Anzeige-Profil mit "Überblendung" in ms, Standard 400, 0 = aus, 100 bis 1000. Ändern rechnet das Bild nicht neu, zu sehen beim nächsten Ablegen oder Türöffnen.
- Akzeptanz: Kein Punkt, der dunkler wird oder gleich bleibt, zeigt während der Überblendung etwas anderes als das neue Bild. Ein Monster im neu gesehenen Bereich ist sofort ganz zu sehen.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-23)

## Nachtrag (Claude, 2026-11-23): Überblendung auch zu erkundet (E-086)
Anlass: Praxischeck 25c, Wunsch und Entscheidung Emil im Chat. Ändert den Nachtrag "Überblendung und Abnahme 25c", bei Widerspruch gilt dieser.
- F3 (Änderung): Auch Punkte, die von sichtbar zu erkundet wechseln, blenden über, mit derselben Dauer. Zu unbekannt (Pinsel, Rückgängig, Sperre) wechselt weiter sofort. Tokens erscheinen und verschwinden sofort.
- Akzeptanz: Kein Punkt, der zu unbekannt wird oder gleich bleibt, zeigt während der Überblendung etwas anderes als das neue Bild. Ein Monster im eben noch gesehenen, jetzt erkundeten Bereich ist sofort weg.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-23)

## Nachtrag (Claude, 2026-11-24): Erkundetes vergessen (E-066, E-089)
Anlass: Einheit 27b, Entscheidungen Emil im Chat.
- F3 (Ergänzung): Die Abfrage beim Ausschalten der automatischen Sicht bietet "Ausschalten", "Ausschalten und vergessen" und "Abbrechen" (Standard). Vergessen lässt nur aufgedeckt, was die für Spieler sichtbaren Spielerfiguren gerade sehen. Alles andere wird zugedeckt, auch mit dem Pinsel Aufgedecktes. Danach ist die Sicht aus und das Spielerbild gesperrt bis "Szene zeigen".
- F7 (Ergänzung): Vergessen ist ein Fog-Schritt. Strg+Z stellt den Stand davor wieder her, soweit die Punkte seitdem unverändert sind.
- Akzeptanz: Nach Vergessen und "Szene zeigen" sehen die Spieler nur die letzte Sicht hell und keine Tokens im vergessenen Bereich. Sieht keine Figur etwas, ist alles zugedeckt.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-24)

## Nachtrag (Claude, 2026-11-24): Glatte Schnittkanten an Tokens (E-079, E-089)
Anlass: Einheit 27c, Entscheidungen Emil im Chat.
- F8 (Änderung): Tokens außer Spielerfiguren werden am Rand des Gesehenen mit glatter Kante abgeschnitten statt in 4-px-Stufen. Die Kante liegt immer mindestens etwa einen halben Block innerhalb des Gesehenen: Ein Token zeigt am Rand eher etwas zu wenig als zu viel. Ein gesehener Fleck von nur einem Block zeigt kein Token.
- Akzeptanz: Kein Pixel eines Tokens liegt außerhalb der Stufe 2. Ein Monster mitten im Gesehenen ist ganz zu sehen. Spielerfiguren sind nie zugeschnitten (E-080).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-24)

## Nachtrag (Claude, 2026-11-24): Glatte Fog-Kante der Karte (E-092, E-093, E-095)
Anlass: Rückmeldung Emil zu 27c (heller Streifen), Plan 28 nach zwei Prüfungen, Entscheidungen Emil im Chat.
- F3, F8 (Änderung): Die Kanten zwischen unbekannt, erkundet und sichtbar sind bei den Spielern glatt statt in 4-px-Stufen. Karte und Tokens enden an derselben Linie, ein Token kommt direkt aus dem Fog. Die Linie liegt immer innerhalb des Gesehenen: Hell sichtbare Karte endet etwa 4 px früher als die Stufen, ein Fleck von einem Block zeigt nichts. Am Kartenrand gibt es keinen Fog-Rahmen.
- F2 (Änderung zur Abnahme): Grenze bleibt 200 ms bei 1000 Wandstücken, im Testlauf 210 ms wegen Last auf dem Rechner. Am Beamer im Januar neu messen.
- Akzeptanz: Kein heller Kartenpixel außerhalb der Stufe 2, kein erkundeter außerhalb der Stufe 1 oder 2, auch mit Kantenglättung und Zoom. Unbekannt ist genau die Fog-Farbe. Token-Kante und Kartenkante liegen höchstens 1 Kartenpixel auseinander.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-25)


## Nachtrag (Claude, 2026-11-25): Winkelfilter der Strahlprüfung
Anlass: Einheit 27e, Merkposten vor W5, Entscheidung Emil im Chat (E-096). Ändert den Merkposten im Nachtrag "Leistungsgrenze 1000 Wandstücke".
- F2 (Ergänzung): Die Strahlprüfung prüft je Gruppe von 128 nach Winkel sortierten Strahlen nur die Strecken, die einen dieser Strahlen treffen können. Das Ergebnis ist bitgleich mit der Prüfung gegen alle Strecken, volle Genauigkeit und "im Zweifel blockieren" bleiben. Gemessen (künstliche Stadt, 1000 Stücke): Sicht je Figur etwa 2,5 ms statt 45 ms, Ablegen bis Spielerbild Median etwa 148 ms statt etwa 190 ms, Türklick bis Spielerbild 92 ms statt 258 ms.
- Merkposten vor W5 (Änderung): nur teilweise erledigt. Die Grenze von 1000 Stücken und die Warnung bleiben. Nächster Engpass ist die Vorbereitung nach einer Formänderung der Wände (1000 Stücke etwa 210 ms bei Grenze 300, 5000 Stücke etwa 3,8 s, wächst quadratisch).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-25)


## Nachtrag (Claude, 2026-11-25): Korrektur Messwert Winkelfilter
Anlass: Prüfung nach dem Bau zu 27e und 28a (N3). Ergänzt den Nachtrag "Winkelfilter der Strahlprüfung", der freigegebene Text bleibt.
- F2 (Korrektur): "Sicht je Figur etwa 2,5 ms" gilt nur für das Sichtpolygon. Eine ganze Figur mit Standort und Maske braucht etwa 10 bis 11 ms, alle 4 Figuren etwa 37 bis 42 ms (vorher 189 bis 228 ms).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-25)

## Nachtrag (Claude, 2026-11-25): Keine Punktreihen aus schmalen Sichtkeilen (E-101)
Anlass: Abnahme Phase 2 Teil A, Befund Emil, Einheit 28c, Entscheidung Emil im Chat.
- F3, F8 (Änderung): Nach der Verkleinerung um einen Block zeigen die Spieler nur Flächen, die mindestens 2 x 2 Blöcke breit sind. Sehr schmale, echte Sichtkeile (Blick knapp an Wandecken vorbei oder durch einen Spalt) und schmale Reste des Erkundeten erscheinen nicht, statt als Punktreihe. Karte und Tokens enden weiter an derselben Linie, am Kartenrand zählt außen wie der Randblock.
- Folge (bewusst): Ein sehr schmaler Blick durch einen Spalt zeigt den Spielern nichts. Die Spieler sehen dadurch höchstens weniger, nie mehr.
- Akzeptanz: Keine einzelnen Punkte oder Punktreihen im Spielerfenster. Ein Monster in einem solchen Keil ist nicht zu sehen.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-25)

## Nachtrag (Claude, 2026-11-25): Korrektur Akzeptanz Punktreihen (E-103)
Anlass: Prüfung nach dem Bau 28c (H1), Entscheidung Emil im Chat. Schränkt den Nachtrag "Keine Punktreihen aus schmalen Sichtkeilen" ein, der freigegebene Text bleibt.
- F3, F8 (Korrektur): Schräge Punktreihen aus einzelnen Blöcken entfallen. Bei flachen, schmalen Sichtkeilen können kleine Flecken von wenigen Blöcken bleiben, wo der Keil kurz 2 x 2 Blöcke breit ist. Sie zeigen echte Sicht, auch ein Monster darin ist dort wirklich zu sehen.
- Akzeptanz (Änderung): Keine Punktreihen aus einzelnen Blöcken. Verbleibende Flecken liegen immer im Gesehenen.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-25)

## Nachtrag (Claude, 2026-11-26): T4 Token-Bibliothek (Einheit 30)
Anlass: Phase 3, Plan Einheit 30, Entscheidungen Emil im Chat (2026-11-26).
- T4 (Präzisierung): Eine Bibliothek für alle Szenen in `bibliothek/vorlagen.json` im Projektordner (nicht in Git, in der Sicherung S1). Eine Vorlage hat Name, Größe, Farbe, Bild (Verweis wie in Szenen) und die Voreinstellung sichtbar oder versteckt. Keine Notiz, nie Spielerfigur. Rechtsklick auf ein Token: "In Bibliothek speichern …", ein schon vorhandener Name (Groß- und Kleinschreibung zählt nicht) fragt vor dem Ersetzen. Rechtsklick auf die Karte, nur mit Grid: "Aus Bibliothek" und "Bibliothek verwalten …" (Umbenennen, Löschen mit Rückfrage).
- Akzeptanz: Vorlagen bleiben nach Neustart erhalten. Ein eingesetztes Token hat Größe, Farbe, Bild und Sichtbarkeit der Vorlage und rastet ein. Fehlt das Bild, erscheint ein Farbkreis mit Hinweis. Eine beschädigte Bibliotheksdatei wird nie überschrieben, die Bibliothek ist dann für die Sitzung gesperrt. Name der Vorlage und Bildpfad erscheinen nie im Spielerfenster.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-26)

## Nachtrag (Claude, 2026-11-26): T4 nach der Prüfung nach dem Bau
Anlass: Prüfung nach dem Bau zu Einheit 30, Entscheidungen Emil im Chat (2026-11-26). Ergänzt den Nachtrag "T4 Token-Bibliothek (Einheit 30)".
- T4 (Ergänzung): Im Menü "Aus Bibliothek" steht hinter jeder Vorlage, die für Spieler sichtbar eingesetzt wird, "(sichtbar)". Beim Speichern nennt die Statuszeile, ob die Vorlage sichtbar oder versteckt eingesetzt wird, und weist auf ein Bild außerhalb des Projektordners hin (nicht im Backup). Ist die Bibliothek gesperrt, zeigt das Kartenmenü "Bibliothek gesperrt (Datei fehlerhaft)".
- Akzeptanz (Ergänzung): Schlägt das Speichern der Bibliothek fehl, erscheint eine Meldung und Menü und Datei bleiben auf dem alten Stand. Wurde die Datei seit dem Start außerhalb geändert (zweites Programmfenster, von Hand), wird sie nicht überschrieben, sondern die Bibliothek gesperrt. Eine vorhandene, aber nicht lesbare Datei gilt nie als leer.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-26)

## Nachtrag (Claude, 2026-11-27): F5 Sichtweiten und Grundhelligkeit (Einheit 31 und 31b)
Anlass: Phase 3, Plan Einheit 31 nach zwei Prüfungen, Praxischeck, Plan 31b nach Prüfung, Entscheidungen Emil im Chat (E-109 bis E-113). Noch nicht freigegeben, deshalb nach 31b neu gefasst (Antwort 10 vom 2026-11-27).
- F5 (Präzisierung): Drei Lichtstufen hell, dämmrig, dunkel. Jede Szene hat eine Grundhelligkeit (Standard hell) und eine Angabe, wie viel Fuß ein Gridfeld entspricht (5, 10, 20, 30 bis 100, Standard 5). Beides wird in einem Dialog abgefragt, wenn eine neue Szene bleibt (Start, "Karte öffnen …", auch "Neue Szene" bei vorhandenen Szenen). Vorauswahl hell und 5 Fuß, Abbrechen, Esc und Schließkreuz heißen hell und 5 Fuß. Beim Laden einer Szene ohne gespeicherte Fuß pro Feld (ältere Datei) fragt das Tool einmal nach, die Szene gilt danach als geändert. Beides ist jederzeit über die Knöpfe "Licht: …" und "Feld: … Fuß" in der Werkzeugleiste änderbar.
- Jede Spielerfigur hat zwei Sichtweiten, dämmrig und dunkel: 0, 30, 60, 90, 120 Fuß oder unbegrenzt (Standard unbegrenzt), per Rechtsklick auf die Figur ("Sicht dämmrig", "Sicht dunkel", nur bei Spielerfiguren). Das Menü zeigt die Umrechnung, zum Beispiel "60 Fuß (12 Felder)". Im Hellen sieht jede Figur unbegrenzt.
- Sichtbereich rund: sichtbar ist das eigene Feld der Figur und alles, dessen Abstand zu diesem Feld kleiner als die Sichtweite ist. Ein Punkt genau auf der Grenze zählt nicht. Diagonal reicht die Sicht so weit wie gerade. Gemessen um die Mitte der Figur. Ohne Grid zählt ein Feld so viel wie der Durchmesser der Figur. Wände wirken innerhalb des Bereichs wie bisher.
- Wirkung nur bei eingeschalteter automatischer Sicht. Ein Wechsel von Licht, Sichtweite oder Fuß pro Feld ändert sofort die aktuelle Sicht, das Gedächtnis erst beim nächsten Ereignis (Ablegen). Beim Umschalten auf dämmrig oder dunkel nennt die Statuszeile Spielerfiguren, die dort unbegrenzt sehen.
- Akzeptanz: Bei 0 Fuß sieht eine Figur nur ihr eigenes Feld. 60 Fuß sind bei 5 Fuß pro Feld 12 Felder, bei 10 Fuß pro Feld 6 Felder. Ein Monster knapp außerhalb des Bereichs, auch diagonal, erscheint nicht im Spielerfenster, knapp innerhalb schon. Grundhelligkeit, Fuß pro Feld und Sichtweiten bleiben nach Speichern und Laden erhalten, in jedem Szenenformat. Fehlerhafte Werte und alte Sichtweiten in Feldern brechen das Laden mit Meldung ab. Ältere Stände öffnen solche Szenen, verlieren Licht, Fuß pro Feld und Sichtweiten aber beim Speichern (E-110).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-27)

## Nachtrag (Claude, 2026-11-27): F6 Lichtquellen (Einheiten 33a und 33b)
Anlass: Phase 3, Plan F6 nach zwei Prüfungen, Entscheidungen Emil im Chat (E-116 bis E-119).
- F6 (Präzisierung): Lichtquellen mit zwei Reichweiten in Fuß, hell und dämmrig dahinter, je 0 bis 120 in 5er-Schritten (nicht beide 0). Arten nach den Regeln D&D 5e 2024: Kerze 5/5, Lampe 15/30, Laterne mit Kapuze 30/30, Laterne Kapuze unten 0/5, Fackel 20/20. Werte an der einzelnen Quelle änderbar. Eine Quelle steht frei auf der Karte (ohne Einrasten, 2 px vom Rand) oder wird von einem Token getragen (höchstens eine je Token) und wandert mit. Setzen nur mit Grid. Jede Quelle einzeln an- und ausschaltbar.
- Wirkung: Die Grundhelligkeit ist die Untergrenze, Lichtquellen machen es heller, an jeder Stelle gilt das hellste Licht. Wände und geschlossene Türen werfen Schatten. Eine Figur sieht beleuchtete Stellen, zu denen sie Sichtlinie hat, auch jenseits ihrer Sichtweite. Eine freie Quelle direkt an einer Wand oder geschlossenen Tür wirkt nicht, das Licht eines für Spieler versteckten Tokens auch nicht. Änderungen am Licht ändern die aktuelle Sicht, das Gedächtnis erst beim nächsten Ablegen einer Spielerfigur. Nur bei eingeschalteter automatischer Sicht.
- Bedienung im DM-Fenster: Rechtsklick Karte "Licht hier setzen". Rechtsklick Token "Licht tragen" (trägt es schon eins: Rückfrage), "Licht an", "Lichtwerte …", "Licht ablegen" (bleibt frei liegen), "Licht abnehmen" (gelöscht), dazu die freien Lichter unter dem Mauszeiger. Rechtsklick Lichtsymbol: "Licht an", "Lichtwerte …", "Löschen". Freie Symbole sind ziehbar, das Licht springt beim Loslassen. Ein Token hat beim Klicken Vorrang vor einem Lichtsymbol darunter, ein Lichtsymbol vor einer Tür. Reichweiten als Kreise (hell gestrichelt, dämmrig gepunktet), unwirksame Quellen grau mit Grund im Tooltip. Knopf "Lichter zeigen" blendet alles aus. Hinweis in der Statuszeile, wenn ein Licht gerade nichts bewirkt.
- Akzeptanz: Fackel im dunklen Raum: Eine Figur ohne Sicht im Dunkeln sieht den beleuchteten Bereich, soweit sie Sichtlinie hat, hinter einer Wand bleibt es dunkel. Licht an einem Token wandert mit. Ausgeschaltet wirkt die Quelle nicht. Lichter bleiben nach Speichern und Laden erhalten, in jedem Szenenformat, fehlerhafte Angaben brechen das Laden ab. Spieler sehen nie Symbol, Art oder Werte. Ältere Stände öffnen solche Szenen und verlieren die Lichter beim Speichern (wird dunkler, kein Leck).
- Merkposten (E-116): gemalte Lichtflächen, kegelförmiges Licht (Blendlaterne), Darstellung von dämmrig im Spielerbild, Animationen (E1), Lichtbibliothek (Einheit 34).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-27)

## Nachtrag (Claude, 2026-11-27): F6 Korrektur zum Gedächtnis
Anlass: Prüfung nach dem Bau zu 33 (N8), Entscheidung Emil im Chat (E-122). Ändert im Nachtrag "F6 Lichtquellen (Einheiten 33a und 33b)" den Satz zum Gedächtnis, der freigegebene Text bleibt stehen.
- F6 (Korrektur): Änderungen am Licht schreiben nie Gedächtnis. Es entsteht bei den bisherigen Ereignissen (E-067): Ablegen einer Spielerfigur, Tür, Sicht einschalten, "Szene zeigen".

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-27)

## Nachtrag (Claude, 2026-11-28): F6 Lichtbibliothek (Einheit 34)
Anlass: Plan 34 nach Prüfung, Entscheidungen Emil im Chat (E-123, E-124). Ändert im Nachtrag "F6 Lichtquellen (Einheiten 33a und 33b)" den Satz zu älteren Ständen, der freigegebene Text bleibt stehen.
- F6 (Präzisierung): Lichtvorlagen in einer eigenen Bibliothek (Name, Art, hell, dämmrig), vorbelegt mit Kerze, Lampe, Laterne mit Kapuze, "Laterne, Kapuze unten" und Fackel nach E-116. Feste Arten: diese fünf, dazu Feuer, Magie und Sonstiges (ohne Vorgabe, nur über eine eigene Vorlage setzbar). Anlegen, Ändern, Löschen im Dialog, ein gesetztes Licht lässt sich als Vorlage speichern.
- Akzeptanz: Eine Vorlage wirkt nur beim Einsetzen. Ändern, Umbenennen oder Löschen einer Vorlage ändert kein gesetztes Licht, jede Szene lädt auch ohne Bibliothek. Eine beschädigte, nicht lesbare oder von außen geänderte Bibliotheksdatei wird nie überschrieben und nie als leer oder vorbelegt behandelt, die Lichtbibliothek ist dann gesperrt, die Token-Bibliothek nicht (und umgekehrt). Wird sie während der Sitzung gesperrt, bleiben die geladenen Vorlagen setzbar. Ist keine Vorlage geladen (Datei beim Start fehlerhaft oder Bibliothek geleert), lassen sich die Vorgaben weiter setzen. Eine geleerte Bibliothek bleibt leer. Spieler sehen nie Name, Art oder Werte.
- T4 (Änderung der Beschriftungen): Die Einträge der Token-Bibliothek heißen künftig "Aus Token-Bibliothek", "Token-Bibliothek verwalten …", "In Token-Bibliothek speichern …" und "Token-Bibliothek gesperrt (Datei fehlerhaft)" statt "Aus Bibliothek", "Bibliothek verwalten …", "In Bibliothek speichern …" und "Bibliothek gesperrt (Datei fehlerhaft)". Verhalten unverändert.
- F6 (Korrektur zu älteren Ständen): Stände vor 33 öffnen Szenen mit Lichtern weiter und verlieren die Lichter beim Speichern. Der Stand von 33 öffnet Szenen mit eigenem Lichtnamen oder den Arten Feuer, Magie, Sonstiges nicht (Abbruch mit Meldung, kein Verlust).

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-28)

## Nachtrag (Claude, 2026-11-28): F6 und T4 Bedienung nach Einheit 34c
Anlass: Wünsche nach der Abnahme F6, Entscheidungen Emil im Chat (E-129, E-130). Ändert im Nachtrag "F6 Lichtquellen (Einheiten 33a und 33b)" die Bedienung im Kartenmenü und die Farbe der Kreise, der freigegebene Text bleibt stehen.
- Rechtsklick auf die Karte, einheitlich für Token und Licht: "Token hier anlegen" (Farben, darunter "Token-Bibliothek verwalten …"), "Aus Token-Bibliothek" (Vorlagen), "Licht hier anlegen" ("Neues Licht …", darunter "Lichtbibliothek verwalten …"), "Aus Lichtbibliothek" (Vorlagen). "Neues Licht …" öffnet einen Dialog mit Name, Art, hell und dämmrig, der Name darf leer bleiben (dann Name der Art), das Licht entsteht an der Stelle des Rechtsklicks. "Licht tragen" im Token-Menü zeigt weiter direkt die Vorlagen.
- Darstellung im DM-Fenster: Reichweitenkreise aller wirksamen Lichter in Lila (#A927F5), unwirksame grau, Symbole freier Lichter in der Farbe ihrer Art.
- Akzeptanz: Ein neues Licht entsteht genau an der Klickstelle mit den Werten aus dem Dialog. Verwalten beider Bibliotheken ist ganz unten im jeweiligen Anlegen-Menü erreichbar. Spieler sehen weiter keine Symbole, Kreise, Namen oder Werte.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-28)

## Nachtrag (Claude, 2026-11-28): S1 Prüfung der Bibliotheken, Szenen und Anzeige-Profile (Einheit 35)
Anlass: Merkposten N7 der Prüfung des Plans 34, Entscheidung Emil im Chat (E-131). Ergänzt die Akzeptanz von S1 aus dem Nachtrag vom 2026-11-17, der freigegebene Text bleibt stehen.
- Akzeptanz (Ergänzung): Der Prüfbefehl meldet jede Bibliothek (`bibliothek/vorlagen.json`, `bibliothek/licht.json`), die im Projekt liegt, aber in der Sicherung fehlt oder sich dort nicht laden lässt, und jede Szene oder jedes Anzeige-Profil, das im Projekt liegt, aber in der Sicherung fehlt. Autosave-Dateien und Dateien, die nach der Sicherung entstanden oder geändert worden sind, zählen nicht. Eine Bibliothek, die sich nach dem Sichern geändert hat, ist kein Fehler.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-28)

## Nachtrag (Claude, 2026-11-28): F6 Lichtbereiche (Einheit 36)
Anlass: Wunsch Emil, Plan 36 nach Prüfung, Entscheidungen Emil im Chat (E-132 bis E-135). Ändert im Nachtrag "F6 Lichtquellen (Einheiten 33a und 33b)" den Satz "Die Grundhelligkeit ist die Untergrenze", der freigegebene Text bleibt stehen.
- F6 (Präzisierung): Bereiche der Karte, durch Wände und Türen begrenzt, bekommen hell, dämmrig oder dunkel. Ein Klick mit dem Werkzeug "Lichtbereich" (Taste L, nur mit Grid wie die Wand-Werkzeuge, Stufe am Knopf daneben) zeigt eine Vorschau der Fläche bis zu den Wänden (Türen begrenzen immer, auch offen, der Kartenrand ebenso), ein zweiter Klick in die Vorschau übernimmt, ein Klick daneben zeigt die Vorschau der neuen Stelle, Esc bricht ab. "Zurück auf Grundhelligkeit" entfernt einen Bereich. Strg+Z nimmt die letzte Füllung zurück, nie den Fog. Im DM-Fenster getönt und mit "Lichter zeigen" ausblendbar.
- Wirkung: Ein Bereich ersetzt dort die Grundhelligkeit, außerhalb gilt die Grundhelligkeit (Korrektur: sie ist nicht mehr überall die Untergrenze). Lichtquellen machen es weiter heller, an jeder Stelle gilt das hellste Licht. Jede Stelle gehört zu der Seite einer Wand oder Tür, auf der sie liegt, nach derselben Regel wie die Sicht (E-135), es gibt keinen Streifen an der Wand. Füllt die Vorschau fast die ganze Karte, fragt der zweite Klick nach (vermutlich eine Lücke in der Wand). Bereiche ändern nur die aktuelle Sicht, Gedächtnis entsteht bei den bisherigen Ereignissen. Sie wirken nur bei eingeschalteter Sicht, auch ohne Grid. Werden Wände später geändert, bleiben die Bereiche, wo sie sind.
- Speichern: Eine Szene mit Lichtbereichen wird im Format 4 gespeichert, ältere Stände lehnen sie mit Meldung ab. Ohne Bereiche bleibt das bisherige Format. Eine fehlerhafte Bereichsmaske bricht das Laden ab.
- Akzeptanz: Bei heller Grundhelligkeit und dunkler Höhle sieht eine Figur ohne Dunkelsicht die Höhle nicht, auch kein Monster bündig an der Höhlenwand oder mit seinem Feld ganz auf der Höhlenseite bündig an der offenen Tür. Umgekehrt bei dunkler Grundhelligkeit und hellem Raum: Ein Monster im dunklen Gang bündig an der Raumwand bleibt unsichtbar. Eine Fackel in der Höhle beleuchtet sie wie bisher. Ein Bereich mit dem Wert der Grundhelligkeit ändert nichts. Bereiche bleiben nach Speichern und Laden erhalten, Strg+Z nach dem Laden ändert sie nicht. Spieler sehen nie die Fläche, nur die Wirkung. Vorschau auf der größten Karte unter 200 ms, Ablegen bis Spielerbild mit Bereichen unter 200 ms.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-28)

## Nachtrag (Claude, 2026-11-29): F5 Standardsicht neuer Tokens (Einheit 37)
Anlass: Anmerkung Emil im Praxistest F6, Entscheidung Emil im Chat (E-143). Ändert im F5-Text den Standard "unbegrenzt" für neue Tokens, der freigegebene Text bleibt stehen.
- Neue Tokens haben die Sichtweiten dämmrig unbegrenzt und dunkel 0 Fuß, auch Tokens aus der Bibliothek. Duplikate übernehmen die Sicht der Vorlage. Geladene Szenen behalten ihre Werte, fehlt die Sicht in der Datei, bleibt sie unbegrenzt.
- Akzeptanz: Eine neu gesetzte Spielerfigur sieht im Dunkeln ohne Licht nichts und im Dämmrigen unbegrenzt. Eine ältere Szene verhält sich nach dem Laden wie vorher.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-29)

## Nachtrag (Claude, 2026-11-29): W1 Einrasten am Kartenrand (Einheit 38)
Anlass: Anmerkung Emil im Praxistest F6, Entscheidung Emil im Chat (E-144). Ergänzt W1, der freigegebene Text bleibt stehen.
- Beim Zeichnen rastet jeder Wandpunkt in Fangweite auf dem Kartenrand ein und liegt nie außerhalb der Karte: Linienzug, Rechteck-Raum, Strg-Sperre, Alt-Gitter, Verschieben von Endpunkten. Ein bestehender Endpunkt in Fangweite geht vor, danach der Rand, dann eine Wand. Zieht die Maus über den Rand, endet die Wand am Rand, in ihrer Richtung abgeschnitten. Bestehende Wände über den Rand bleiben unverändert.
- Akzeptanz: Keine neu gezeichnete oder verschobene Wand reicht über den Kartenrand. Eine bis an den Rand gezeichnete Höhle lässt sich mit dem Lichtbereich füllen, ohne auszulaufen.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-29)

## Nachtrag (Claude, 2026-11-29): F6 Lichtbereiche, Grenze beim Übernehmen großer Bereiche
Anlass: Messung 39a und Probe 39b, Entscheidung Emil im Chat (E-146). Ändert im Nachtrag "F6 Lichtbereiche (Einheit 36)" die Akzeptanz "Ablegen bis Spielerbild mit Bereichen unter 200 ms" für einen Sonderfall, der freigegebene Text bleibt stehen.
- Übernehmen eines Bereichs über 90 Prozent der größten Karte (5800 x 5800) bis Spielerbild: unter 300 ms statt 200 ms. Gemessen 283 bis 288 ms auf einer Karte mit zufälligen Farben. Kleinere Bereiche und das Ablegen von Tokens bleiben bei 200 ms.
- Bekannte Grenze bis zu einem Umbau des Spielerbilds (Vorschlag E-147): Wird jede Kachel neu gemischt (z. B. Grundhelligkeit umschalten ohne Wände bei Figur mit dämmrig unbegrenzt), braucht das Spielerbild etwa 640 ms.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-29)

## Nachtrag (Claude, 2026-11-30): S1 Sicherung, Robustheit (Plan 40a)
Anlass: Analyse 2026-11 (Befunde B-07, B-23, B-26, B-27), Prüfung des Plans 40, Entscheidung Emil im Chat (E-154). Ergänzt S1, der freigegebene Text bleibt stehen.
- Ausschlüsse: In szenen/, assets/, einstellungen/ und bibliothek/ wird nie etwas ausgeschlossen. __pycache__ und *.egg-info bleiben in jeder Tiefe draußen, .venv, .pytest_cache, .ruff_cache, build und dist nur auf oberster Ebene. Der Prüfbefehl nutzt dieselbe Regel.
- Dateien mit Änderungszeit vor 1980 oder nach 2107 brechen die Sicherung nicht ab, in der ZIP-Datei steht dann 1980 bzw. 2107, der Inhalt bleibt vollständig.
- Dateien im Zielordner mit Sicherungsnamen, aber ungültigem Datum gelten nicht als eigene Sicherung: Sie werden nie gelöscht, zählen nicht als neueste und verhindern keinen Start.
- Scheitert nur das Löschen alter Sicherungen, gilt die Sicherung als gelungen, der Fehler steht im Protokoll.
- Jeder Fehler der Sicherung erscheint als Meldung. Beim Schließen wird das Programm danach trotzdem beendet.

- [x] Nachtrag stimmt (Emil im Chat, 2026-11-30, mit Plan 40a)

## Nachtrag (Claude, 2026-12-01): K7 automatische Sicherung, Verwerfen und Wiederherstellen (Plan 40b)
Anlass: Analyse 2026-11 (B-08, B-21, B-24), Prüfung des Plans 40b, Entscheidungen Emil im Chat (E-153, E-155). Ergänzt K7, der freigegebene Text bleibt stehen.
- Esc und Schließkreuz bei "Automatische Sicherung wiederherstellen?" stellen wieder her, nur ein ausdrückliches Nein löscht.
- Verwerfen löscht die automatische Sicherung erst nach gelungenem Wechsel. Scheitert der Wechsel, bleibt sie, und die alte Szene wird weiter gesichert. Wird nach Verwerfen dieselbe Szene geladen, wird die verworfene Sicherung nicht angeboten. Beim Schließen wird sie sofort gelöscht.
- Scheitert das Wiederherstellen einer ungespeicherten Szene beim Start, bleibt sie erhalten und wird nie überschrieben. Bis zum Programmende haben ungespeicherte Szenen dann keine automatische Sicherung, ein festes Feld der Statuszeile zeigt das. Beim nächsten Start wird sie wieder angeboten.

- [x] Nachtrag stimmt (Emil im Chat, 2026-12-01)

## Nachtrag (Claude, 2026-12-06): T1 Token-Bilder mit rotem Ring (Plan 42)
Anlass: Wunsch Emil im Chat mit zwei Beispielbildern, Entscheidungen Emil im Chat (E-156). Ergänzt T1 und den Nachtrag T1 vom 2026-11-16, der freigegebene Text bleibt stehen.
- Hat ein Token-Bild einen roten Ring, wird es so skaliert, dass der Außenrand des Rings auf dem Token-Rand liegt. Bildteile darüber hinaus sind sichtbar, im Spielerfenster wie das Token auf den gesehenen Bereich zugeschnitten (F8). Der schwarze Rand entfällt.
- Spielerfiguren und Bilder ohne Ring bleiben wie bisher (ganz im Kreis, schwarzer Rand). Klick- und Greiffläche bleibt der Token-Kreis.
- Akzeptanz: Bei beiden Beispielbildern liegt der rote Ring im DM- und im Spielerfenster auf dem Token-Rand, die Federn des Aarakocra ragen sichtbar darüber hinaus, außerhalb des gesehenen Bereichs ist im Spielerfenster nichts davon zu sehen.

- [x] Nachtrag stimmt (Emil im Chat, 2026-12-06)

## Nachtrag (Claude, 2026-12-07): G1 Geländehöhen, Vorschlag
Anlass: Idee Emil im Chat (2026-12-07), Einschätzung Claude mit Recherche zu bestehenden Systemen (Foundry: Terrain Height Tools, Elevated Vision, Wall Height, Levels). Noch nicht freigegeben, nur als Vorschlag erfasst (E-159).

| ID | Feature | Phase | Risiko |
|---|---|---|---|
| G1 | Geländehöhen: Bereiche einer Karte bekommen Höhen, die die Sicht beeinflussen | Gruppe 3, nach M2 und Session 1 (Vorschlag) | hoch |

- Gemeint ist Gelände in einer Karte (Hügel, Senken, Plateaus), keine Stockwerke (Antwort Emil im Chat, 2026-12-07).
- Der DM weist Bereichen Höhen zu. Nicht zugewiesene Bereiche gleichen den Höhenunterschied zwischen angrenzenden Bereichen aus (glatter Übergang).
- Höheres Gelände verdeckt, was dahinter tiefer liegt. Die Höhensicht wirkt zusätzlich zur Wandsicht: Sichtbar ist nur, was beide freigeben.
- Höhen sind DM-Daten und erscheinen nur im DM-Fenster.
- Stufen: 0 Messprobe der Laufzeit, 1 Höhen anlegen ohne Wirkung, 2 Sicht der Figuren, 3 Licht. Später zu entscheiden: Wandhöhe, Token-Höhe (Antworten Emil im Chat, 2026-12-07).
- Offene Fragen für später: Trennen Wände den Ausgleich (Klippen)? Höhenauflösung und Bedienung des Werkzeugs. Augenhöhe der Figuren.
- Vor dem ersten Plan: Prüfung der Architektur in frischer Sitzung.

- [ ] Nachtrag stimmt

## Nachtrag (Claude, 2026-12-08): B4 Fehler sichtbar im DM-Fenster (E-157)
Anlass: Prüfung nach dem Bau zu 41 und 42 (N3), E-157, gesammelte Befunde zu Fehlerwegen nach E-158 (Prüfungen zu 43b, 43c, 47 N5, 48 N2).

| ID | Feature | Phase | Risiko |
|---|---|---|---|
| B4 | Fehler sichtbar im DM-Fenster | 3, vor M2 | gering |

- Jede nicht abgefangene Ausnahme aus Klick, Taste, Takt oder Listener erscheint im DM-Fenster, nie im Spielerfenster.
- Beim ersten Auftreten einer Fehlerart ein Hinweis mit kurzem Text (was, Tool läuft weiter, Speichern empfohlen). Danach zählt ein festes rotes Feld in der Statuszeile ("Fehler: 3"), ohne weitere Hinweise.
- Die vollständige Fehlerausgabe zusätzlich in `protokoll/fehler.log` im Projektordner und weiter auf die Konsole (E-166).
- Der Fehlerfang deckt nichts auf und ändert keine Szene. Das Spielerfenster behält nach einem Fehler den letzten gültigen Stand oder deckt zu, nie mehr auf.
- Akzeptanz: Eine absichtlich ausgelöste Ausnahme in Klick, Takt und Listener ergibt je einen Hinweis. Hundert gleiche Fehler ergeben einen Hinweis und Zähler 100. Das Tool bleibt danach bedienbar. Im Spielerfenster nichts. Whitelist-Test grün.

- [x] Nachtrag stimmt (Emil im Chat, 2026-12-08)

## Nachtrag (Claude, 2026-12-09): K7 Spieler ausblenden und B1 Mauszeiger aus (V3-01, V3-02a der Analyse 3)
Anlass: Analyse 3 (Funktionen), V-01 und V-02a, Gruppe 3 der Einordnung. Nur diese zwei vor M2 (E-167).

| ID | Feature | Phase | Risiko |
|---|---|---|---|
| K7 (Nachtrag) | Spieler ausblenden (Pause) | 3, vor M2 | gering |
| B1 (Nachtrag) | Mauszeiger im Spielerfenster aus | 3, vor M2 | gering |

- Spieler ausblenden: Knopf "Spieler ausblenden" und Kürzel Strg+Umschalt+P sperren das Spielerbild wie nach dem Laden. Das Spielerfenster ist einfarbig in der Fog-Farbe (E-054), bis "Szene zeigen" (Strg+Umschalt+Eingabe) kommt. Danach blendet die Karte aus der Fog-Farbe ein wie nach dem Laden (E-084).
- Fog, Sicht, Lichter, Tokens und der Schalter "Automatische Sicht" bleiben unverändert. Keine Rückfrage. Wirkt auch bei ausgeschalteter automatischer Sicht.
- Während der Sperre entsteht kein Erkundungsgedächtnis (E-067, wie nach dem Laden). Die Statuszeile zeigt "Spieler ausgeblendet", "Szene zeigen" ist hervorgehoben wie nach dem Laden.
- Die Sperre wird nicht gespeichert. Eine geladene Szene ist ohnehin gesperrt (E-042).
- Mauszeiger aus: Über der Kartenfläche des Spielerfensters erscheint nie ein Mauszeiger, im Vollbild und im Fenstermodus. Titelleiste und Rahmen im Fenstermodus behalten den Zeiger von Windows.
- Nicht enthalten: Spielerfenster nimmt keine Aktivierung an (V-02b). Das nähme Esc im Vollbild und braucht eine eigene Entscheidung nach Session 1.
- Akzeptanz Spieler ausblenden: In der Sperre Token ziehen, Tür öffnen, Fog aufdecken, Licht setzen. Das Spielerfenster bleibt einfarbig. Nach "Szene zeigen" sehen die Spieler den aktuellen Stand. Kein neues Feld im Snapshot, Whitelist-Test grün.
- Akzeptanz Mauszeiger aus: Maus über dem Spielerfenster zeigt keinen Pfeil, im DM-Fenster bleibt er. Prüfung im Fenstermodus und am Beamer (M2).

- [x] Nachtrag stimmt (Emil im Chat, 2026-12-09)
