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
| E-004 | 2026-11-12 | Eine Anwendung mit zwei Fenstern (DM, Spieler) | Einfachste Synchronisation ohne Netzwerk | gültig, im Prototyp am 2026-11-14 technisch bestätigt, Vollbild auf dem Monitor als zweitem Bildschirm im Praxistest am 2026-11-14 bestätigt |
| E-005 | 2026-11-12 | Stack PySide6 | Mehrere Views auf eine Szene, Multi-Screen-Unterstützung | im Prototyp bestätigt (Python 3.14, PySide6 6.12.0, Windows 11). Bleibt nach E-018 anpassbar |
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
| E-028 | 2026-11-14 | Der Monitor läuft am Laptop als erweiterter Bildschirm. B1 im Vollbild wird damit schon vor dem Beamer getestet | Antwort Emil Q-14 | gültig. Zuordnung zu M1a abgelehnt, bleibt M2 (E-033) |
| E-029 | 2026-11-14 | Planungsordner heißt `docs/planung` statt `docs/D&D Tool` | `&` im Pfad bricht Werkzeuge, wie schon bei E-024. Antwort Emil Q-15 | gültig, umgesetzt am 2026-11-14 |
| E-030 | 2026-11-14 | Claude schreibt freigegebene Fassungen des [[CLAUDE.md Entwurf]] selbst in die Repo-`CLAUDE.md`. Voraussetzung ist Emils Haken. Den Commit macht Emil | Spart den fehleranfälligen Kopierschritt (Anlass: alte Fassung im ersten Commit). Entscheidung Emil im Chat | ersetzt durch E-036 |
| E-031 | 2026-11-14 | Freigaben und Antworten gibt Emil im Chat. Claude setzt die Haken und füllt die Antwortfelder mit Vermerk `(Emil im Chat, Datum)`. Obsidian nur zum Lesen | Obsidian überschreibt Claudes Änderungen mit alten Ständen, sobald Emil dort editiert. Entscheidung Emil im Chat | gültig, ersetzt Regeln 1, 2, 3, 5, 7 der Kommunikationsregeln. Seit E-035 ist der Chat der Chat mit Claude Code |
| E-032 | 2026-11-14 | T6 Token-Notizen in Phase 1, Meilenstein M1b. Die Notiz hängt an der Token-Instanz in der Szene, nicht an der Vorlage | Antwort Emil im Chat | gültig |
| E-033 | 2026-11-14 | Abnahme von B1 im Vollbild bleibt in der Beamer-Abnahme M2, nicht in M1a | Vorschlag Claude abgelehnt, Entscheidung Emil im Chat | gültig |
| E-034 | 2026-11-14 | Zwei getrennte Szenen (DM, Spieler), befüllt von einem Renderer aus einem Qt-freien Modell. Die Spieler-Szene enthält nur, was der Renderer ausdrücklich hineinlegt | Ergebnis Prototyp Phase 0. Setzt die Whitelist technisch durch: Neue Elemente erscheinen nie von selbst bei den Spielern. Sync 7 µs pro Bewegung | gültig (Emil im Chat, 2026-11-14) |
| E-035 | 2026-11-14 | Alle Kommunikation, Planung, Freigaben und Dokupflege laufen über Claude Code. Rolle und Regeln im Abschnitt "Rolle und Kommunikation" der `CLAUDE.md` | Direkter Zugriff auf Repo, Tests und Git, kein Übertragen zwischen Chat und Rechner. Risiko: keine unabhängige Prüfung mehr, deshalb Risiko und Alternative zu jedem Plan. Entscheidung Emil im Chat | gültig |
| E-036 | 2026-11-14 | [[CLAUDE.md Entwurf]] abgeschafft. Die `CLAUDE.md` im Repo ist die einzige Quelle der Arbeitsregeln. Änderungen nur nach Freigabe im Chat, Diff über Git. Emils Arbeitsstil steht projektbezogen dort, nicht global | Zwei Dateien synchron zu halten war eine Fehlerquelle. Entscheidung Emil im Chat | gültig, ersetzt E-030 |
| E-037 | 2026-11-14 | Python immer über `.venv\Scripts\python` aufrufen, nie über `python`. Ausnahme: `py -3.14` nur zum Anlegen der `.venv`. Werkzeuge wie in der README (`.venv\Scripts\python -m pytest`, `.venv\Scripts\ruff`). Regel in der `CLAUDE.md` | `python` ist auf dem Laptop nur der Store-Alias. Beantwortet die Rückfrage vom 2026-11-13. Entscheidung Emil im Chat | gültig |
| E-038 | 2026-11-14 | Neues Modul `ui_common`, nur mit der Kamera-Basis (Zoom, Verschieben) für beide Fenster. Token-Grafik bleibt pro Fenster getrennt. `ui_common` importiert weder `ui_dm` noch `ui_player` noch Modelltypen aus `core`, abgesichert durch einen Import-Test. Kamerazustand in `core` erst mit B2 (M1b) | Gemeinsamer Token-Code hat im Prototyp DM-Schalter in den Spielerteil gezogen. Prüfung in frischer Sitzung (Befund M2), Variante Claude. Entscheidung Emil im Chat | gültig, Anpassung von E-018 |
| E-039 | 2026-11-14 | Spielersicht als Momentaufnahme: reine Funktion `project(scene) -> PlayerSnapshot` in `core`, unveränderliche Werte (`frozen`), keine Referenz aufs Modell. Der Spieler-Renderer bekommt nur Snapshots, nie das Modell oder die Projektion. `ui_player` importiert aus `core` nur Spielertypen (Import-Test). Fog getrennt mit Versionszähler | Ereignisübersetzung braucht Zustand und ist bei Sonderfällen fehleranfällig. Ohne diese Regeln wäre der Schutz nur Disziplin. Prüfung in frischer Sitzung (Befunde H1, M1). Entscheidung Emil im Chat | gültig, präzisiert E-034 |
| E-040 | 2026-11-14 | Fog: Neue, geladene und gewechselte Karten sind für Spieler vollständig zugedeckt. Unbekannte Bereiche sind im Spielerfenster immer voll deckend, die Deckkraft aus B3 gilt nur im DM-Fenster und ab Phase 2 für die Stufe "erkundet". Tokens, deren Mittelpunkt unter Fog liegt, filtert `project()` heraus | Der Fog ist der eigentliche Informationsschutz von M1a. Überdecken allein verrät Tokens bei einem Darstellungsfehler. Prüfung in frischer Sitzung (Befund H2). Entscheidung Emil im Chat | gültig, präzisiert durch E-064 (Spielerfiguren nicht nach Sicht gefiltert). Bei eingeschalteter Sicht Standort-Regel nach E-071, sonst Mittelpunkt |
| E-041 | 2026-11-14 | Akzeptanz K3: höchstens 2 % einer Zelle Abweichung bei Ecken, die mit mindestens 400 % Zoom gesetzt werden. Darunter Hinweis im DM-Fenster, Klick wird angenommen. Ursprung des Grids aus der Mitte zwischen beiden Ecken | Zwei Klicks mit 2 px Fehler auf der Karte erlauben grundsätzlich nur ca. 5 %. Variante A statt größerer Toleranz (B). Entscheidung Emil im Chat | gültig |
| E-042 | 2026-11-14 | Geladene Szenen stellen den vollen Zustand her, auch den Fog (K7). Das Spielerfenster bleibt aber schwarz, bis der DM einmal "Szene zeigen" klickt | Widerspruch zwischen K7 ("Neustart stellt den Zustand vollständig her") und E-040 ("geladene Karten zugedeckt"). Variante b: Der DM prüft nach Absturz oder Vorbereitung, bevor die Spieler etwas sehen. Entscheidung Emil im Chat | gültig, schränkt E-040 für geladene Szenen ein |
| E-043 | 2026-11-14 | Szenen liegen als Ordner unter `szenen/` im Repo, mit `scene.json` und Verweis auf die Karte (keine Kopie). Autosave alle 30 Sekunden bei Änderungen in eigene Datei `autosave.json`, die Git ignoriert | Verweis spart Speicher, bewusste Speicherungen sind per Git geschützt. Fehlt die Karte, fragt das Tool nach dem neuen Ort. Entscheidung Emil im Chat | gültig |
| E-044 | 2026-11-14 | Fog-Pinsel (F1) über eine Bitmaske in `core` mit 1/4 der Kartenauflösung, unabhängig vom Grid. Bedienung: Pinselmodus, linke Maustaste deckt auf, Shift deckt zu, Größe ½/1/2/4 Felder. Speichern als eigene Maskendatei neben `scene.json`, Format Version 2. Umsetzung in 7a (ohne Qt) und 7b (Darstellung, Pinsel) | Pixelgenaue Maske wird für Phase 2 ohnehin gebraucht. Ein altes Programm würde die Maske übersehen und zu viel zeigen, deshalb neue Formatversion (Regel M2). Entscheidung Emil im Chat | gültig, Speicherort ersetzt durch E-045 |
| E-045 | 2026-11-14 | Die Fog-Maske wird komprimiert (zlib, Base64) in `scene.json` gespeichert, nicht als eigene Datei. Eine fehlende oder kaputte Maske lädt die Szene vollständig zugedeckt mit Warnung. Fog-Pinsel nur mit Grid. Einheit 7 in vier Schritte geteilt (7a1 core und Snapshot, 7a2 Format 2, 7b1 Spielerbild in Kacheln, 7b2 Pinsel) | Ein einziger sicherer Schreibschritt beseitigt die Fehlerklasse aus Prüfbefund H1 und H2 (Namenskollision, gemischter Stand nach Absturz). Zugedeckt laden ist so sicher wie ein Abbruch, behält aber Tokens und Grid. Entscheidung Emil im Chat | gültig, ersetzt den Speicherort aus E-044 |
| E-046 | 2026-11-14 | Neues Feature F7 Rückgängig für Fog-Striche (Strg+Z, 20 Schritte) in Phase 1, M1b | Versehentliches Aufdecken im Pinselmodus lässt sich sonst nicht korrigieren. Vorschlag Claude, Entscheidung Emil im Chat | gültig |
| E-047 | 2026-11-14 | T1: Token-Bilder liegen in `assets/tokens/` (von Git ausgenommen), werden rund mit Rand in Token-Farbe gezeigt. Dateipfad nie in Snapshot oder Spieler-Szene. Datenweg der Bilder zum Spielerfenster wird vor der Umsetzung in frischer Sitzung geprüft | Dateinamen können DM-Wissen verraten. Entscheidung Emil im Chat | gültig, Datenweg entschieden in E-048 |
| E-048 | 2026-11-14 | T1-Datenweg Variante B: Bilddaten als unveränderliche `bytes` im Snapshot, nur für Tokens, die `project()` durchlässt. Bildpfad und Prüfsumme (sha256) sind DM-Felder im Modell (`Token.image_path`, `Token.image_sha256`), nie im Snapshot. Fehlende Bilddatei: Verweis bleibt erhalten, Token als Farbkreis, Warnung. Abweichende Prüfsumme: neues Bild laden, Warnung. `ui_common` darf zusätzlich reine Bildhelfer ohne Modellbezug enthalten (runder Zuschnitt), weiterhin ohne Import aus `dnd_tool`. Umsetzung in 8a (ohne Qt) und 8b (Qt) | Prüfung in frischer Sitzung (H1 bis H3, M1 bis M5): Ein Pfad außerhalb des Modells wäre ein Nebenzustand (E-034), ein zweiter Datenweg widerspräche E-039. Entscheidung Emil im Chat | gültig, ändert E-038 (Bildhelfer in `ui_common`) |
| E-049 | 2026-11-16 | M1a abgenommen. M1b um T7 (Token kopieren) und Nachträge zu T5 (Gleiten beim Einrasten), F1 (Strg sperrt Pinsel auf eine Achse), T1 (Token-Farbe hinter durchsichtigen Bildstellen) und K7 (beim Öffnen einer Karte vorhandene Szenen anbieten) erweitert | Probesession zur Abnahme von M1a, Wünsche Emil. Entscheidung Emil im Chat | gültig |
| E-050 | 2026-11-16 | Spieler-Kamera (B2): Zielbereich in Kartenpixeln statt Sichtbreite, ein einziger Schreiber (Modell zu Spielerfenster), Rückkanal nur für die Größe des Spielerfensters, sichtbarer Ausschnitt aus einer reinen Funktion in `core`. Spielerfenster ganz passiv, ohne Mausrad und Ziehen. Die Größenregel aus Variante A (Zoom relativ zur eingepassten Karte) gilt für das Spielerfenster nicht mehr, für das DM-Fenster weiter. `ui_player` bekommt keinen neuen Import (E-039 unverändert) | Prüfung in frischer Sitzung (H1 bis H4, M1, M5): Sichtbreite kann Hochformat-Karten nicht ganz zeigen, Rückkanal mit Ausschnitt erzeugt Schleifen und Drift. Emil zoomt nicht im Spielerfenster. Entscheidung Emil im Chat | gültig, technische Umsetzung nach zweiter Prüfung |
| E-051 | 2026-11-16 | Das Spielerfenster bekommt den sichtbaren Bereich als Ansichtsrechteck der View (`setSceneRect` an der Ansicht, nicht an der Szene), ohne Rand um die Spieler-Szene. Es ist ganz passiv (Maus, Rad und Tasten außer Esc werden verworfen). `ui_common` liefert dem Spielerfenster damit nur noch die Grundlage der Ansicht, Zoom und Verschieben nutzt nur das DM-Fenster | Zweite Prüfung (P1, P2, P5): Ein Rand um die Szene reicht nicht für jedes Seitenverhältnis, Qt verschiebt nicht über die Transformation. Entscheidung Emil im Chat (ohne dritte Prüfung) | gültig, präzisiert E-050 und E-038 |
| E-052 | 2026-11-16 | Kürzel (B2): eine zentrale Liste in `ui_dm` als einzige Quelle für Tastenbelegung, Tooltips und F1-Übersicht. Was den Spielern etwas zeigt oder verdeckt, nur mit Strg+Umschalt (Sichtbarkeit Strg+Umschalt+H statt H). Kürzel nur bei aktivem DM-Fenster, das Spielerfenster bleibt ohne Bedienung. Umschalt steht für die Spielerseite (Zoom, Grid, Ausschnitt). Pfeiltasten ohne Markierung ohne Wirkung | Versehentliches Auslösen am Spieltisch vermeiden, Spielerfenster seit E-051 passiv. Entscheidung Emil im Chat | gültig, Ausnahme Tür-Klick durch E-064 |
| E-053 | 2026-11-16 | Anzeige-Profile (B3), Rahmen: Datei `einstellungen/anzeige.json` im Repo, versioniert. Feste Profile "Monitor" und "Beamer". Standard-Zoom als Felder waagerecht (ohne Grid ganze Karte). Fog-Farbe der Spieler voll deckend, Auswahl Schwarz, Dunkelgrau, Dunkelblau. Kein Kürzel für den Dialog "Anzeige …". Modulaufteilung und Import-Regel folgen nach der Prüfung in frischer Sitzung | Beamer-Werte gesichert, wenig Bedienaufwand. Vorschläge Claude, Entscheidung Emil im Chat | gültig |
| E-054 | 2026-11-16 | Anzeige-Profile (B3) nach erster Prüfung: Zugedeckte Pixel, Fog-Fläche und Fensterhintergrund der Spieler haben genau die Fog-Farbe, eine gesperrte Szene ist einfarbig ("schwarz" in E-040 und E-042 heißt "Fog-Farbe"). Standard-Zoom gilt beim Start, Kartenwechsel, Laden und wenn eine Szene zum ersten Mal ein Grid bekommt, nicht beim Neu-Kalibrieren. Der Knopf im DM-Fenster zeigt das aktive Profil. `ui_player` bekommt die Werte als eigenen Wertetyp, E-039 bleibt unverändert | Prüfbefunde H1, H3, M5, N3: farbige Fog-Fläche hätte bei gesperrter Szene die Kartenform verraten, Standard-Zoom wäre sonst bei neuen Karten wirkungslos. Entscheidung Emil im Chat | gültig, präzisiert E-040, E-042, E-053 |
| E-055 | 2026-11-17 | Spieler-Kamera und B3 nach zweiter Prüfung: Standard-Zoom N Felder breit (höchstens Kartenbreite), Höhe aus dem Seitenverhältnis des Spielerfensters. Obergrenze des Zielbereichs: wachsen, bis die ganze Karte sichtbar ist (statt keine Seite größer als die Karte). Dialog bearbeitet beide Profile, OK speichert beide, Abbrechen verwirft alles, "Standard" nur für das gezeigte Profil. Standardwerte wie das bisherige Spielerfenster | Prüfbefunde P1, P3, P7: "ein Feld hoch" sperrte das Hineinzoomen, Hochformat-Karten waren per Zoom nicht ganz sichtbar. Lösung Claude statt Zoom auf dem sichtbaren Bereich (löst die Obergrenze nicht). Entscheidung Emil im Chat, kurze Prüfung nur zu P1 vor der Umsetzung | Obergrenze ersetzt durch E-056, sonst gültig, präzisiert E-054 |
| E-056 | 2026-11-17 | Spieler-Kamera (B2) und Standard-Zoom (B3) nach Prüfung zu P1: Obergrenze des Zielbereichs getrennt pro Achse (höchstens Kartenbreite, höchstens Kartenhöhe), ersetzt die Obergrenze aus E-055. Standard-Zoom wird einmal nachgerechnet, wenn die erste Fenstergröße nach ihm kommt und der DM die Spieler-Kamera noch nicht bedient hat. Spätere Größenwechsel behalten den Zielbereich (B1) | Prüfbefunde Q1, Q2: Die Obergrenze aus E-055 hing von der Fenstergröße ab. Begründung in E-055 gegen eine Grenze pro Achse war falsch, Zoom auf dem sichtbaren Bereich hätte zudem dieselbe Schwäche wie Q2 (Q7). Vorschlag der Prüfung, Entscheidung Emil im Chat, ohne weitere Prüfung | gültig, ändert E-055 |
| E-057 | 2026-11-17 | Abnahme M1b ohne die Hardware-Prüfpunkte: Vollbild-Knopf mit zweitem Bildschirm, Rahmen bei Windows-Skalierung 125 % und 150 %, Touchpad. Diese drei Punkte wandern in die Beamer-Abnahme M2 | Emil kann sie erst im Januar prüfen, sie hängen an Hardware, nicht an fehlenden Funktionen. Puffer zwischen M2 und Session 1 fängt späte Fehler auf. Vorschlag Claude, Entscheidung Emil im Chat | gültig |
| E-058 | 2026-11-17 | Spieler-Kamera beim Herauszoomen bleibt wie in E-056: ganz herausgezoomt ist die ganze Karte zu sehen, bei abweichendem Seitenverhältnis mit Füllfläche in Fog-Farbe. Kein Stopp, sobald die Karte das Fenster füllt | Wunsch aus der Abnahme M1b (keine Füllfläche) und ganze Karte sichtbar schließen sich bei abweichendem Seitenverhältnis aus. Füllfläche hat seit E-054 die Fog-Farbe. Variante c, Entscheidung Emil im Chat | gültig |
| E-059 | 2026-11-17 | M1b abgenommen. Checkliste Einheit 18 bestanden, Folgearbeiten aus der Abnahme umgesetzt (Spieler-Grid geglättet mit Zwischenspeicher, kein Kürzel für Speichern unter). Hardware-Prüfpunkte in M2 (E-057) | Probesession zur Abnahme M1b. Entscheidung Emil im Chat | gültig |
| E-060 | 2026-11-17 | Sicherung (Q-16, neues Feature S1): datierte ZIP-Dateien des ganzen Projektordners mit Git-Historie und Karten in `%OneDrive%\dnd-tool-backup`, die 10 neuesten bleiben. Auslösen per Abfrage beim Schließen des Tools und jederzeit per Hand. Hinweis beim Start bei Sicherung älter als 7 Tage. `szenen/` bleibt unversioniert, gesichert nur über das ZIP (präzisiert E-043) | Heute gibt es von allem nur eine Kopie auf dem Laptop. Repo nicht in OneDrive verschieben (Synchronisation während der Arbeit). Antworten Emil im Chat | gültig, präzisiert E-043 |
| E-061 | 2026-11-18 | Phase 2 startet vor der Beamer-Abnahme M2 (Phasenregel 4). Reihenfolge: W1, W2, W3 und F2 zuerst, F3 und F4 (Eingriff in den Spieler-Renderer) erst nach M2. Jede Einheit lässt das Tool spielbereit, neue Ebenen DM-only bis zur Abnahme. Git-Tag `m1b` als Rückfallstand für Session 1 | M2 prüft vor allem Hardware und Einstellungen, Phase 2 liegt größtenteils in anderen Modulen. F3 vor M2 hätte die Schwärzung zweimal kurz hintereinander geändert. Vorschlag Claude, Entscheidung Emil im Chat | gültig. Reihenfolge für Einheit 25 ersetzt durch E-076 |
| E-062 | 2026-11-18 | Phase 2, Rahmen der Sicht: Schalter "Automatische Sicht" pro Szene. Ist er an, kommt die aktuelle Sicht nur von Spielerfiguren (Markierung im Rechtsklick-Menü, nur für Spieler sichtbare Tokens). Pinsel aufdecken ergänzt das Erkundungsgedächtnis, zudecken entfernt daraus, die aktuelle Sicht verdeckt der Pinsel nicht. Neuberechnung beim Ablegen eines Tokens und beim Umschalten einer Tür (Klick im DM-Fenster), jeweils mit Überblendung im Spielerfenster. Erkundete Bereiche zeigen die Karte abgedunkelt ohne Tokens | E-008 (Pinsel als Override) war für die automatische Sicht nicht festgelegt. Vorschläge Claude, Antworten Emil im Chat. Prüfung des Architekturplans in frischer Sitzung folgt | gültig, präzisiert E-008. Überblendung nur der Karte und Spielerfiguren im Erkundeten durch E-064, Gedächtnis-Ereignisse durch E-065 |
| E-063 | 2026-11-18 | Phase 2 nach erster Prüfung des Architekturplans: Format 2 schreiben, solange eine Szene keine Wände hat und die automatische Sicht aus ist (Rückfall `m1b`). Eine Maske "bekannt" für Pinsel und Gedächtnis, Spieler-Snapshot mit Werten 0, 1, 2. Strg+Z und Strg+Y gemeinsam für Fog, Wände und Türen, gespeichert nur die Änderungen (erweitert F7). Einheit 25 (drei Stufen bei den Spielern) erst nach Session 1. W2 in Phase 2 nur Türen. "Sicht pro Feld" bleibt Plan B | Prüfbefunde H5, M1, M3, M4, M8, N1. Vorschläge Claude, Entscheidung Emil im Chat | gültig, Rückgängig und Laden mit kaputter Wandliste ersetzt durch E-064, Format-Regel verschärft durch E-064, Fog-Rückgängig nur geänderte Punkte durch E-065. Einheit 25 nach Session 1 ersetzt durch E-076 |
| E-064 | 2026-11-18 | Phase 2 vereinfacht nach zweiter Prüfung: Ausschalten der automatischen Sicht sperrt das Spielerbild bis "Szene zeigen". Gedächtnis nur am Ablageort. Figur mit Mitte auf Wand oder geschlossener Tür liefert keine Sicht (Hinweis). Überblendung nur für die Karte, Tokens sofort. Strahlen "im Zweifel blockieren". Strg+Z bleibt außerhalb des Wand-Werkzeugs reines Fog-Rückgängig (F7 unverändert), im Wand-Werkzeug eigene Liste. Laden mit kaputter Wandliste bricht ab. Format 3 wird nie zurück zu Format 2. Tür-Klick ohne Strg+Umschalt als bewusste Ausnahme von E-052 (Trefferbreite in Bildschirmpixeln, Bewegung unter 4 Pixeln, Rechtsklick-Menü). Spielerfiguren werden nicht nach Sicht gefiltert (präzisiert E-040) | Lösungen aus der ersten Runde (Weg-Gedächtnis, Herkunftsseite, gemeinsames Rückgängig) erzeugten neue Lücken. Einfache, sichere Regeln statt Sonderfälle. Vorschläge Claude, Entscheidung Emil im Chat | gültig, ersetzt Teile von E-063, präzisiert E-040 und E-052. Gedächtnis-Regel, Zieh-Signal, Laden und Schranke präzisiert durch E-065. Token-Sichtbarkeit durch E-071 |
| E-065 | 2026-11-18 | Phase 2 nach dritter Prüfung: Gedächtnis nur bei Ablegen einer Spielerfigur, Tür umschalten (nach Doppelklick-Zeit) und Sicht einschalten, Wand-Änderungen, Grid und Laden berechnen nur die aktuelle Sicht. Zieh-Signal aus `ui_dm` bis Ende des Gleitens, Timer prüft Maustaste, keine feste Zeit. Mitte auf Wand bis 0,5 Kartenpixel, Referenz gleich, Messung auf Cragmaw-Kopie vor Einheit 23, Plan B Sicht beider Seiten. Neue Wand an Türen geteilt, Bereinigung nach Anlegen und Verschieben, Tür auf Tür abgelehnt. Fog-Rückgängig nur geänderte Punkte. `mask` gleich neues Feld größer 0, Kachelvergleich über neues Feld, Überblenden nur wenn Punkte nur heller werden. Laden: nur Strukturfehler brechen ab, Sicherung erst nach erfolgreichem Laden löschen. Schranke: fehlende Punkte höchstens einen Maskenpunkt von Wand oder Endpunkt-Strahl. Warnung bei erstem Format 3, Session-1-Szene bis M2 ohne Wände und Markierungen. Sicht in `Scene` vor `_notify`. Kopie einer Spielerfigur ohne Markierung | Dritte Prüfung: H1 bis H4, M1 bis M9, N1 bis N6. Vorschläge Claude, Entscheidung Emil im Chat. Danach nur kurze Prüfung zu H1 und H3 | gültig, präzisiert E-062, E-063 und E-064. Bedingung für Gedächtnis, Toleranz und Plan B präzisiert bzw. verworfen durch E-067 |
| E-066 | 2026-11-18 | Beim Ausschalten der automatischen Sicht "Gedächtnis auf aktuelle Sicht reduzieren" anbieten | Prüfbefund M3 der dritten Prüfung, die Sperre ist sonst nur eine Pause. Neues Feature, nicht gebaut. Vorschlag Claude, Entscheidung Emil im Chat: nur eintragen | Vorschlag |
| E-067 | 2026-11-18 | Phase 2 nach vierter Prüfung: Gedächtnis nur bei eingeschalteter Sicht und freigegebener Szene, geprüft in der einen `core`-Methode, "Szene zeigen" als viertes Ereignis, Laden ist kein Ereignis, Einschalten hebt die Sperre nicht auf. Geöffnete Tür für Spieler erst nach Doppelklick-Zeit, Schließen sofort, Tür-Klick beendet Gleiten, Timer an der Szene. Pfeiltasten setzen Zieh-Signal, Moduswechsel beendet Ziehen, gezogene Figur zählt mit Startposition. Auf der Wand: 0,5 Kartenpixel zur Strecke mit Endpunkten, Wände und geschlossene Türen, Kartenrand liefert keine Sicht. Plan A mit Wand-Endpunkten nur an Gitterecken (Plan D), Plan B verworfen, Plan C bei mehr als 3 echten Standplätzen auf der Cragmaw-Kopie. Große Spielerfiguren kommen vor, Plan C wird vor Einheit 23 in frischer Sitzung geprüft | Vierte Prüfung: H-A bis H-C, M-A bis M-G, N-A bis N-E. Vorschläge Claude, Entscheidung und Antwort Emil im Chat | gültig, präzisiert E-065. Plan A, Plan D, Messung und Plan C ersetzt durch E-068. Kartenrand-Regel ersetzt durch E-071 |
| E-068 | 2026-11-18 | Organische Wände: Wand-Punkte frei, Einrasten nur an bestehenden Endpunkten und auf bestehenden Wänden, Gitter-Einrasten mit Alt. Ein Token ist für die Spieler sichtbar, sobald irgendein Teil seiner Felder in der aktuellen Sicht liegt (Tokens auf Wandfeldern gelten als im Raum). Spielerfigur mit Mitte auf einer Wand sieht vom größeren Teil ihrer Felder, bei genau halbiertem Feld keine Sicht und Hinweis. Genaue Regel vor Einheit 23 in frischer Sitzung prüfen | Karten mit organisch verlaufenden Wänden, Editor und später W5. Leck an dünnen Trennwänden (nur Token, nicht Karte) bewusst hingenommen. Wunsch und Entscheidung Emil im Chat, Varianten Claude | gültig, ersetzt Teile von E-067. Token-Regel und Definitionen ersetzt durch E-071 |
| E-069 | 2026-11-18 | Rechteck-Räume im Wand-Editor: Ecken rasten ohne Alt an Gitterecken ein, mit Alt frei. Linienzüge frei, Gitter mit Alt (E-068) | Gebaute Dungeons liegen fast immer auf dem Gitter, sonst müsste bei jedem Rechteck Alt gedrückt werden. Vorschlag Claude, Entscheidung Emil im Chat | gültig, ergänzt E-068. Endpunkt vor Gitter durch E-071 |
| E-070 | 2026-11-18 | Strg-Sperre im Wand-Linienzug: Achse pro Stück nach der größeren Mausbewegung, Sperre vor Einrasten, Endpunkt genau auf der gesperrten Linie fängt, Strg+Alt Gitterlinie. Nicht beim Verschieben von Endpunkten | Wunsch Emil, gerade Wände wie beim Pinsel. Vorschläge Claude, Entscheidung Emil im Chat | gültig, ergänzt E-068. Schnittpunkt mit Wand durch E-071 |
| E-071 | 2026-11-18 | Nach Prüfung von E-068: Standort-Regel für Tokens (Token steht im Teil seines Fußabdrucks, in dem sein Ursprung liegt, Variante C), Definitionen für Fußabdruck, Teile, Hälfte (2 Punkte oder 5 %) und Ursprung (2 px Abstand zur Wand, nächster zur Mitte), Kartenrand zählt nicht. Bei ausgeschalteter Sicht Mittelpunkt-Regel. Sicht verlängert sperrende Strecken um 1 px und nutzt Schnittpunkte von Kreuzungen. Strg-Sperre fängt Schnittpunkt mit naher Wand, Rechteck-Ecken rasten an Endpunkten, offene Enden in den Wand-Werkzeugen. vision liefert zusätzlich Status und Ursprung pro Figur (DM-Daten). Leistung 200 ms (120 Sicht, 80 Snapshot und Zeichnen), Messung mit 1500, 3000, 5000 Stücken. Ausweichplan heißt Feldsicht | Prüfung in frischer Sitzung: Editor erzeugt Kreuzungen und Spalten, Regel "irgendein Teil sichtbar" ließ weitere Lecks zu. Vorschläge Claude und Prüfung, Entscheidung Emil im Chat | gültig, ersetzt Teile von E-067 und E-068, ergänzt E-069 und E-070. Verlängerung, Standort und Leistungsgrenze ersetzt durch E-072. Token-Regel ersetzt durch E-078 |
| E-072 | 2026-11-18 | Nach Prüfung des Plans für Einheit 23: Verbindungsstücke bis 1 px statt Verlängerung (gleiche Regel wie offene Enden), Strahlen auf echte Endpunkte, Verbindungsenden und Schnittpunkte. Standort über die genaue Token-Mitte, größter Teil nur bei Mitte auf Wand. Halbiertes Token oder ohne Ursprung: nicht sichtbar. Festlegungen für Wand-Toleranz (0,5 px), Maskenpunkt-Abstand (4 px), Vierer-Nachbarschaft, Kartenrand, Gleichstand, Status. Leistung 120 ms für eine Figur, 250 ms für alle, Wandvorbereitung nur nach Form. Zweite kurze Prüfung des überarbeiteten Plans | Prüfung in frischer Sitzung: Verlängerung schloss Spalten an spitzen Ecken nicht, Standort konnte auf der falschen Wandseite liegen, Leistungsschätzung lag über der Grenze. Vorschläge Claude und Prüfung, Entscheidung Emil im Chat | gültig, ersetzt Teile von E-071. Verbindungsstücke und Tür-Regel präzisiert durch E-073. Token-Regel (halbiert, kein Ursprung) ersetzt durch E-078 |
| E-073 | 2026-11-22 | Nach zweiter Prüfung des Plans für Einheit 23: Verbindungsstücke für jeden Endpunkt (auch geteilte) zu jeder Strecke und zum Kartenrand bis 1 px, sperrt wenn eine der beiden Strecken sperrt. Schnittpunkte aller Strecken einschließlich Türen und Verbindungsstücken. Toleranz 1e-9 px, Nebenstrahlen 1e-6 bis 6e-4 rad. Festlegungen zum Standort und Vorrang beim Status. Vorbereitung eigene Grenze 300 ms, nicht in den 250 ms. Einheit 23 misst zuerst die Strahlprüfung, Stopp über 62 ms pro Figur. Keine dritte Prüfung, Leckfälle als Pflichttests | Zweite Prüfung in frischer Sitzung: Lecks an Türrahmen und Kartenrand, offene Festlegungen. Vorschläge Claude und Prüfung, Entscheidung Emil im Chat | gültig, präzisiert E-072. Leistungsgrenzen auf 1000 Stücke durch E-074 |
| E-074 | 2026-11-22 | Leistungsgrenzen der Sicht gelten bei 1000 Wandstücken statt 1500 (Option A), volle Genauigkeit. Zahl der Wandstücke im Wand-Werkzeug, Warnung über 1000. Schnellere Strahlprüfung (Winkel-Sweep) als Merkposten vor W5 | Messung Einheit 23: 1000 Stücke 45 ms je Figur, 1500 Stücke 104 ms, Aufwand etwa quadratisch. Emil schätzt deutlich unter 1000 Stücke je Karte. float32 nicht genau genug, ohne Mittelstrahl Leck. Vorschlag Claude, Entscheidung Emil im Chat | gültig, ändert E-071 bis E-073 |
| E-075 | 2026-11-22 | Sicht in der Szene über eine Rechenfunktion, die der Startpunkt (app.py) hereinreicht: `core` importiert `vision` nicht. Die Szene aktualisiert die Sicht vor allen Listenern und nur bei Änderungen, die sie betreffen. Bewegungen des DM (Ziehen, Gleiten, Pfeiltasten) rechnen bis zum Ende mit der Startposition. Spielerfigur über das Rechtsklick-Menü, Sicht-Vorschau im DM-Fenster mit Kürzel V, Standard an, helles Gelb mit 25 % Deckkraft | E-065 verlangte die Sicht in der Szene, ein direkter Import hätte core und vision im Kreis voneinander abhängig gemacht. Vorschlag Claude, Entscheidung Emil im Chat | gültig, präzisiert E-065 |
| E-076 | 2026-11-22 | Weiterbauen bis Session 1: Einheit 25 kommt vor Session 1, geteilt in 25a (Schalter Automatische Sicht, Gedächtnis, Snapshot mit drei Stufen, Spieler-Renderer mit erkundet, Token-Regel), 25b (Fog-Rückgängig für die Punkte des Strichs, verzögerte Tür, Speichern des Schalters) und 25c (Überblendung, schnellere Kacheln, Abnahme 200 ms), jeder Teil mit Plan, Prüfung und Praxischeck. Spielstand ist der Tag `phase2-vor-session1`. Neuere Stände gibt erst eine große Testsession am Beamer im Januar frei. Die Session-1-Szene wird im Spielstand vorbereitet und als Kopie gesichert. Neue Felder wenn möglich optional ohne neue Formatversion, damit der Spielstand die Szenen öffnet. Neue Ideen als Vorschlag mit Feature-ID, gebaut erst nach Freigabe | Zeit bis Session 1 nutzen, M2 prüft dann den endgültigen Stand. Vorschlag Claude und Emil, Entscheidung Emil im Chat | gültig, ersetzt Teile von E-061 und E-063 |
| E-077 | 2026-11-22 | Festlegungen zu 25a nach Prüfung: Token-Regel speichert nur den Standort, Speicher geleert bei Tür- und Wandänderung, Prüfung gegen die Sicht bei jedem Spielerbild. Token-Regel mit der aktuellen Position, auch beim Ziehen. Ein Weg zu den Listenern (Sicht, Gedächtnis bei gemeldetem Ereignis, Listener), das Ereignis Tür meldet nur das Umschalten. Alles zugedeckt und alles sichtbar aus den Stufen. Rückfall ohne Sicht: nur Gedächtnis abgedunkelt, keine Monster. Neues Gedächtnis ist eine Änderung. Erkundet mit der Fog-Farbe gemischt. DM-Fog zeigt bei Sicht an Stufe 0. Aktuelle Sicht sofort, nur das Gedächtnis wartet auf Ereignisse (zu E-067). Pinsel-Bereiche ohne Sicht bei Sicht an abgedunkelt ohne Monster (Folge von E-062, hingenommen). Kürzel Strg+Umschalt+U | Prüfung des Plans 25a in frischer Sitzung, H1 bis H3, M1 bis M9, N1 bis N6. Vorschläge Claude und Prüfung, Entscheidung Emil im Chat | gültig, präzisiert E-062, E-067, E-071. Token-Regel ersetzt durch E-078 |
| E-078 | 2026-11-22 | Halbe-Felder-Regel: Bei eingeschalteter Sicht ist ein Token (keine Spielerfigur) sichtbar, wenn mindestens die Hälfte der Punkte seines Felds (Quadrat in Token-Größe, in der Karte, nicht auf einer Wand) in der aktuellen Sicht liegt. Ersetzt die Standort-Regel für Tokens. Der Zwischenspeicher hält die Punkte des Felds und wird bei Tür- und Wandänderung geleert | Praxischeck 25a: Tokens erschienen schon bei einer winzigen sichtbaren Ecke. Wunsch und Entscheidung Emil im Chat (mindestens die Hälfte, ersetzt die Standort-Regel) | gültig, ersetzt Teile von E-071, E-072, E-077 |
| E-079 | 2026-11-23 | Quality of Life (Vorschlag): Schnittkanten an Tokens am Fog-Rand (F8) glatt statt in 4-px-Stufen, etwa über eine geglättete Kante der Zuschnitt-Region | Praxischeck F8: Kante stört nicht, Emil wünscht sie als Quality-of-Life-Idee festzuhalten. Nicht gebaut | Vorschlag |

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

(E-009 ist durch E-017 ersetzt. E-011 bis E-018 und E-021 bis E-036 stammen (E-034 ist noch ein Vorschlag) aus deinen Antworten oder Entscheidungen und brauchen keinen Haken.)

Anmerkungen Emil:

Umgesetzt (Claude, 2026-11-13): Status von E-019 und E-020 nach deinen Haken auf gültig gesetzt. E-004 als gültig markiert, technische Bestätigung folgt im Prototyp. Neu: E-021 (`storage`), E-022 (Spielerfenster-Zoom unabhängig), E-023 (Windows 11).

Umgesetzt (Claude, 2026-11-14): E-025 (Planung im Repo) und E-026 (Feature T6) neu. Beide stammen aus deinen Antworten und brauchen keinen Haken.

Umgesetzt (Claude, 2026-11-14, vierte Durchsicht): E-027 (Umfang April), E-028 (Monitor als zweiter Bildschirm), E-029 (Ordner `docs/planung`) neu. Status von E-025 angepasst.

Umgesetzt (Claude, 2026-11-14, nach dem ersten Commit): Status von E-015 (Änderungslog geschlossen) und E-029 (Ordner umbenannt) aktualisiert.

Umgesetzt (Claude, 2026-11-14): E-030 neu.

Umgesetzt (Claude, 2026-11-14): E-031 neu. Haken in diesem Dokument setzt künftig Claude nach deiner Freigabe im Chat.

Umgesetzt (Claude, 2026-11-14): E-032 (T6) und E-033 (B1 bleibt in M2) neu, Status E-028 angepasst.

Umgesetzt (Claude, 2026-11-14): Status E-004 und E-005 nach dem Prototyp aktualisiert. E-034 (Szenenmodell) als Vorschlag neu.

Umgesetzt (Claude, 2026-11-14): E-035 und E-036 neu, E-030 ersetzt, Hinweis zu E-031.

Umgesetzt (Claude, 2026-11-14): E-034 nach Freigabe im Chat auf gültig gesetzt. E-037 (Python-Aufruf) neu.

Umgesetzt (Claude, 2026-11-14): E-038 (`ui_common`), E-039 (Snapshot-Projektion) und E-040 (Fog-Grundsätze) neu nach Prüfung in frischer Sitzung und Freigabe im Chat.

Umgesetzt (Claude, 2026-11-14): E-041 (Genauigkeit K3) neu.

Umgesetzt (Claude, 2026-11-14): E-042 (Fog beim Laden) und E-043 (Szenenordner, Kartenverweis, Autosave) neu. Status E-040 unverändert, Einschränkung steht in E-042.

Umgesetzt (Claude, 2026-11-14): E-044 (Fog-Maske) neu.

Umgesetzt (Claude, 2026-11-14): E-045 neu, Status E-044 angepasst.

Umgesetzt (Claude, 2026-11-14): E-046 (F7) neu.

Umgesetzt (Claude, 2026-11-14): E-047 (T1) neu.

Umgesetzt (Claude, 2026-11-14): E-048 (T1-Datenweg, Bildhelfer in `ui_common`) neu, Status E-047 angepasst.

Umgesetzt (Claude, 2026-11-16): E-049 (Abnahme M1a, Erweiterung M1b) neu.

Umgesetzt (Claude, 2026-11-16): E-050 (Spieler-Kamera) neu.

Umgesetzt (Claude, 2026-11-16): E-051 (Ansichtsrechteck, passives Spielerfenster) neu.

Umgesetzt (Claude, 2026-11-16): E-052 (Kürzel) neu.

Umgesetzt (Claude, 2026-11-16): E-053 (Anzeige-Profile, Rahmen) neu.

Umgesetzt (Claude, 2026-11-16): E-054 (Fog-Farbe einheitlich, Standard-Zoom nach erster Kalibrierung, Profilanzeige) neu.

Umgesetzt (Claude, 2026-11-17): E-055 (Spieler-Kamera Obergrenze und Standard-Zoom, Dialog, Standardwerte) neu.

Umgesetzt (Claude, 2026-11-17): E-056 (Obergrenze pro Achse, Standard-Zoom nachrechnen) neu, Status E-055 angepasst.

Umgesetzt (Claude, 2026-11-17): E-057 (Abnahme M1b, Hardware-Punkte nach M2) neu.

Umgesetzt (Claude, 2026-11-17): E-058 (Herauszoomen bleibt, Füllfläche in Fog-Farbe) neu.

Umgesetzt (Claude, 2026-11-17): E-059 (Abnahme M1b) neu.

Umgesetzt (Claude, 2026-11-17): E-060 (Sicherung, S1) neu.

Umgesetzt (Claude, 2026-11-18): E-061 (Phase 2 vor M2, Tag m1b) neu.

Umgesetzt (Claude, 2026-11-18): E-062 (Rahmen der Sicht in Phase 2) neu.

Umgesetzt (Claude, 2026-11-18): E-063 (Phase 2 nach erster Prüfung) neu.

Umgesetzt (Claude, 2026-11-18): E-064 (Phase 2 vereinfacht) neu, Status E-040 und E-063 angepasst.

Umgesetzt (Claude, 2026-11-18): E-065 (Phase 2 nach dritter Prüfung) und Vorschlag E-066 neu, Status E-052, E-062, E-063, E-064 angepasst.

Umgesetzt (Claude, 2026-11-18): E-067 (Phase 2 nach vierter Prüfung) neu, Status E-065 angepasst.

Umgesetzt (Claude, 2026-11-18): E-068 (organische Wände) neu, Status E-067 angepasst.

Umgesetzt (Claude, 2026-11-18): E-069 (Rechteck-Räume) neu.

Umgesetzt (Claude, 2026-11-18): E-070 (Strg-Sperre im Wand-Linienzug) neu.

Umgesetzt (Claude, 2026-11-18): E-071 (Sicht nach Prüfung von E-068) neu, Status E-040, E-064, E-067, E-068, E-069, E-070 angepasst.

Umgesetzt (Claude, 2026-11-18): E-072 (Sicht nach Prüfung des Plans für Einheit 23) neu, Status E-071 angepasst.

Umgesetzt (Claude, 2026-11-22): E-073 (Sicht nach zweiter Prüfung des Plans) neu, Status E-072 angepasst.

Umgesetzt (Claude, 2026-11-22): E-074 (Leistungsgrenze 1000 Wandstücke) neu, Status E-073 angepasst.

Umgesetzt (Claude, 2026-11-22): E-075 (Sicht über Rechenfunktion vom Startpunkt) neu.

Umgesetzt (Claude, 2026-11-22): E-076 (Weiterbauen bis Session 1) neu, Status E-061 und E-063 angepasst.

Umgesetzt (Claude, 2026-11-22): E-077 (Festlegungen zu 25a) neu.

Umgesetzt (Claude, 2026-11-22): E-078 (Halbe-Felder-Regel) neu, Status E-071, E-072, E-077 angepasst.

Umgesetzt (Claude, 2026-11-23): E-079 (Quality of Life: glatte Schnittkanten, Vorschlag) neu.
