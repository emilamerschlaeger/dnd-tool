---
zweck: Vollständige Checkliste für den Beamer-Termin (Meilenstein M2). Sammelt alle Prüfpunkte, die in Nachträgen und Entscheidungen auf den Beamer verschoben wurden. Claude legt sie am Termin Schritt für Schritt im Chat vor.
sichtbarkeit: intern - Claude pflegt die Liste, Emil gibt sie frei und antwortet im Chat
---

# Checkliste Beamer-Abnahme M2

Stand: Claude, 2026-11-29. Quellen: [[Implementierungsroadmap]] (M2 und Nachträge vom 2026-11-16, 2026-11-17, 2026-11-25, 2026-11-28), [[Entscheidungslog]] (E-019, E-033, E-057, E-076, E-090, E-095, E-099, E-107, E-108, E-116, E-120, E-121, E-127, E-146, E-148), [[Features und Integrationen]] (B1, B3, F2), [[Kartenbestand]].

So läuft der Termin: Claude stellt die Abschnitte nacheinander im Chat vor, mit Prüfschritten und je einer Ja-Nein-Frage pro Punkt. Antworten und Ergebnisse trägt Claude danach in den [[Bearbeitungslog]] und unten unter "Ergebnis" ein. Haken nur nach Freigabe im Chat.

## 0. Vorbereitung durch Claude (vor dem Termin, ohne Beamer)
- Ganze Testsuite grün, Ausgabe in Datei.
- Langfassungen beider Dauertests (`DND_LANGTEST=1`, mit und ohne Sicht), Pflicht vor dem Beamer-Termin (E-120).
- CPU-Last vor jeder Zeitmessung prüfen, Hintergrundprogramme (Java, Medal) vorher schließen lassen.
- Git-Stand notieren (Rückfallstand für die Testsession, wie Tag `m1b`).

## 1. Vorbereitung durch Emil (am Laptop, Beamer angeschlossen)
- Windows-Anzeige mit Win+P auf "Erweitern" stellen, Laptop als Hauptbildschirm festlegen (Nachtrag 2026-11-16).
- Karte "LMoP 1-01 Goblin Ambush" (Session 1) und die Testkarte "LMoP 2-01/2-02 Town Square" (größte Karte mit Raster) bereithalten.
- Windows-Skalierung zunächst auf 100 Prozent.

## 2. Fenster und Vollbild (B1, E-033, E-057)
- App starten. Das Spielerfenster liegt ohne Handarbeit im Vollbild auf dem Beamer.
- DM-Fenster und alle Dialoge (Token-Notiz, Lichtbibliothek, Anzeige-Profil, Rückfragen) erscheinen auf dem Laptop, der Beamer zeigt nur das Spielerfenster.
- Vollbild-Knopf im DM-Fenster schaltet das Vollbild des Spielerfensters aus und wieder ein (F11).
- Esc im Spielerfenster verlässt das Vollbild.
- Beamer-Kabel bei Spielerfenster im Vollbild ziehen: Spielerfenster wird ein normales Fenster auf dem Laptop, Statuszeile meldet "Beamer getrennt", Vollbild-Knopf aus. Kabel wieder anstecken: Knopf wieder an, kein Vollbild von selbst, erst F11 bringt es zurück (B-15, Plan 46a).

## 3. Anzeige-Profil "Beamer" (B3, E-019)
- Profil "Beamer" anlegen oder wählen. Helligkeit, Kontrast, Fog-Farbe (Schwarz, Dunkelgrau, Dunkelblau), Grid-Stärke und -Farbe, Token-Größe und Standard-Zoom am Beamer einstellen.
- Profilwechsel ändert die Darstellung sofort, Werte überleben einen Neustart.
- Zugedeckte Stellen zeigen bei jeder Einstellung nur die Fog-Farbe.
- Profil speichern, während die Profildatei schreibgeschützt ist (Eigenschaften, "Schreibgeschützt"): Meldung statt Absturz, danach Schreibschutz wieder entfernen (B-02).

## 4. Lesbarkeit aus 3 bis 4 Metern (Phase 2 Teil B, E-099; F6, E-127)
- Fog-Kante glatt und klar erkennbar.
- "Erkundet" deutlich von "unbekannt" und von "sichtbar" unterscheidbar.
- Überblendung beim Aufdecken und von sichtbar zu erkundet ruckelfrei im Vollbild.
- Lichtstufen hell, dämmrig und dunkel im Spielerbild unterscheidbar (Grundhelligkeit umschalten, Fackel setzen, Lichtbereich dunkel).
- Tokens und Spielerfiguren lesbar, Grid sichtbar, aber nicht störend.
- Echtes Monster-Bild mit großem Überstand über sein Feld hinaus: wirkt der Überstand im Spielerbild richtig, ohne Teile unter dem Fog zu zeigen (N3 zur Prüfung von 43b).

## 5. Tempo im Vollbild (Phase 2 Teil B, E-095, E-128, E-146)
- Ablegen einer Spielerfigur bis fertiges Spielerbild unter 200 ms (Abnahmemessung durch Claude, 1000 Wandstücke). Am Beamer neu messen, ob der Testspielraum von 210 ms nötig bleibt (E-095).
- Teilgrenze Spielerfenster beim Ablegen (125 ms).
- Abnahmemessung mit 10 Lichtquellen: Ablegen bis Spielerbild und Türklick (E-127, E-128).
- Lichtbereich über 90 Prozent der größten Karte bis Spielerbild unter 300 ms (E-146).
- Bekannte Grenze: Neumischen aller Kacheln (Grundhelligkeit umschalten ohne Wände, Figur mit dämmrig unbegrenzt) etwa 640 ms. Nur beobachten, ob es am Tisch stört (E-146, E-148).

## 6. Windows-Skalierung 125 und 150 Prozent (E-057, E-099)
- Rahmen des Spieler-Ausschnitts im DM-Fenster stimmt bei 125 und bei 150 Prozent.
- Automatische Sicht und Spielerbild bei 125 und bei 150 Prozent richtig.

## 7. Touchpad (E-057)
- Zwei-Finger-Zoom zoomt das DM-Fenster.
- Umschalt und Scrollen zoomt die Spieler.

## 8. Beamer-Test einer Karte (Kartenbestand)
- Karte "LMoP 1-01 Goblin Ambush" am Beamer: Felder pro Bildschirm, passende Zoomstufe, Lesbarkeit. Ergebnis in [[Kartenbestand]] unter "Ergebnis Beamer-Test".

## 9. Entscheidungen am Beamer (nach den Prüfpunkten)
- Darstellung von dämmrig im Spielerbild (E-116, E-127).
  Vorlage R-05 der Analyse 2 für diese Entscheidung: (a) dämmrig leicht abgedunkelt, (b) Dunkelsicht in Graustufen. Beides wäre eine neue Ebene im Spielerbild mit großem Aufwand und hängt am Umbau E-147/E-148.
- Fog-Kante mit 2 px statt 4 px Verlust, Varianten B und C (E-090, E-108).
- Merkposten 28b und E-094 (Token-Zuschnitt folgt der radialen Überblendung), beide bis nach dem Beamer-Test zurückgestellt (E-107).
- Umbau des Spielerbilds (E-147, Variante B, E-148): Ist die heutige Kantenform am Beamer gut? Danach Probe S0 ja oder nein.
- Merkposten E-121: Darstellung im DM-Fenster (wann Tokens zu sehen sind, Farben von hell und dämmrig).

## Nachtrag (Claude, 2026-12-09): Spieler ausblenden und Mauszeiger (Plan 55, Nachtrag K7 und B1)
Gehört zu Abschnitt 2, am Termin direkt nach dem Esc-Prüfpunkt vorlegen.
- Maus vom Laptop auf den Beamer fahren, Spielerfenster im Vollbild: Auf dem Beamer ist kein Pfeil zu sehen.
- Spielerfenster im Vollbild, Strg+Umschalt+P im DM-Fenster: Der Beamer wird einfarbig in der Fog-Farbe, das Vollbild bleibt. "Szene zeigen" blendet die Karte wieder ein.

- [x] Nachtrag stimmt (Emil im Chat, 2026-12-09)

## 10. Abschluss
- Haken "Beamer-Abnahme bestanden" in der [[Implementierungsroadmap]] und "Beamer-Test mit mindestens einer Karte" im [[Kartenbestand]] nur nach Freigabe im Chat.
- Danach gibt die Testsession am Beamer den neuen Spielstand frei (E-076).

## Ergebnis
(wird am Termin ausgefüllt)
