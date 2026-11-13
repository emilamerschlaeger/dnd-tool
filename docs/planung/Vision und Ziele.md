---
zweck: Ziel, Zielgruppe, Rahmenbedingungen, Nicht-Ziele und Erfolgskriterien des Projekts
sichtbarkeit: intern - Claude und Emil bearbeiten gemeinsam, Änderungen am Zielbild nur mit Emils Freigabe
---
# Vision und Ziele

## Zweck
Ein selbst gebautes, kostenloses Tool, mit dem Emil als Dungeon Master Karten per Beamer an die Wand wirft. Spieler sehen nur, was ihre Figuren wissen können. Der DM sieht alles und steuert am Laptop.

## Warum Eigenbau
- Gedruckte Karten sind teuer und verraten zu früh Informationen.
- Kein gefundenes kostenloses VTT bietet alle gewünschten Funktionen.
- Priorität ist ein spielbares Ergebnis. Lernen, Bauen und die Freiheit, jederzeit Dinge zu ergänzen oder zu ändern, sind wesentlicher Bestandteil (E-012).

## Rahmenbedingungen
- Gespielt wird vor Ort, ein Laptop, ein Beamer als erweiterter Bildschirm.
- Kein Netzwerk, keine Spieler-Clients.
- Karten sind fertige Karten von Kreativen mit eingebranntem Grid, meist ohne Wanddaten.
- Kein Budget für Software. Es ist unklar, wie oft gespielt wird.
- Entwicklung in VS Code mit Claude Code, Planung in Obsidian.

## Termine und Verfügbarkeit
- Session 1 wünschenswert Mitte bis Ende Januar 2027, keine Pflicht (E-011).
- Tool spätestens Anfang April 2027 fertig (E-011). Umfang von "fertig" siehe [[Offene Fragen]] Q-12.
- Beamer erst ab Mitte Januar verfügbar. Bis dahin Ersatz durch zweiten Bildschirm oder Fenstermodus (Vorschlag E-019).
- Nur Quadratraster (E-013). Bis zu 14 Tokens gleichzeitig (E-014).
- Ob die Planung dauerhaft in Obsidian bleibt oder vollständig in Git wandert, ist offen und hängt vom bewährten Workflow ab (Anmerkung Emil).

## Erfolgskriterien
1. **Session 1 läuft mit dem Tool.** Karte, Tokens, Beamerfenster und manueller Fog funktionieren ohne Absturz über 3 Stunden.
2. Spieler sehen nie DM-Informationen (Monster außerhalb der Sicht, DM-Notizen, verdeckte Bereiche).
3. Vorbereitung einer neuen Karte dauert unter 15 Minuten ohne Wände, unter 45 Minuten mit Wänden. [Vermutung] Richtwerte, an realen Karten prüfen.
4. Bedienung am Laptop ist während des Spiels ohne Suchen möglich (Tastaturkürzel für häufige Aktionen).

## Nicht-Ziele
- Kein Online-Multiplayer, keine Spieler-Accounts.
- Keine Charakterbögen, kein Regelwerk, kein Würfel- oder HP-System (extern lösen).
- Automatische Wanderkennung nicht vor Abschluss aller anderen Phasen. Sie ist die letzte Erweiterung, wenn alles andere funktioniert (E-017).
- Kein Kartenerstellungswerkzeug.
- Keine Animationen und Effekte vor Abschluss aller Phasen davor.

## Freigabe durch Emil
- [x] Zweck und Warum-Eigenbau stimmen
- [x] Rahmenbedingungen stimmen
- [x] Erfolgskriterien 1 bis 4 stimmen (Zeitrichtwerte in Kriterium 3 sind Schätzungen)
- [x] Nicht-Ziele stimmen
- [x] Nebenziel "Lernen und Bauen" bestätigt oder gestrichen (siehe [[Offene Fragen]] Q-02)
- [x] Abschnitt "Termine und Verfügbarkeit" stimmt

Anmerkungen Emil: Ob Planung am Ende vollständig in Obsidian erfolgt oder ausgelagert wird wie z.B. Git ist noch offen und am Ende abhängig welcher Workflow am Besten geeignet ist
Ich möchte die automatische Wanderkennung anhand von Strukturelementen in den Karten nicht vollständig ausschließen sondern ganz ans Ende als Erweiterung stellen wenn alles andere funktioniert. 

Umgesetzt (Claude, 2026-11-13): Planungsort als offener Punkt unter "Termine und Verfügbarkeit" aufgenommen, Vorschlag zur Entblockung in Q-07. Wanderkennung als letzte Erweiterung in E-017, Nicht-Ziele angepasst, Feature W5 in [[Features und Integrationen]] auf "Später" gesetzt. Nebenziel-Text an Antwort Q-02 angepasst. Abschnitt "Zeitbudget" durch "Termine und Verfügbarkeit" ersetzt.

## Nachtrag (Claude, 2026-11-13, zweite Durchsicht, noch nicht freigegeben)
Nach Regel 6 als eigener Abschnitt, damit deine Freigaben oben gültig bleiben.
- E-019 ist jetzt gültig, der Zusatz "(Vorschlag E-019)" oben ist damit überholt.
- Ersatz bis Mitte Januar ist der Fenstermodus auf einem Bildschirm (Q-11). Ein zweiter Bildschirm ist nur möglich, wenn der Monitor am Laptop als erweiterter Bildschirm läuft (Q-14).
- Engpass etwa vom 18. Dezember bis 8. Januar (Q-13). Session 1 bleibt Wunschtermin Ende Januar, realistisch auch Anfang Februar.
- Plattform ist ein Laptop mit Windows 11 (E-023).

- [x] Nachtrag stimmt

Umgesetzt (Claude, 2026-11-13): Nachtrag angelegt.

Umgesetzt (Claude, 2026-11-14, dritte Durchsicht): Haken zum Nachtrag ausgewertet. Freigabevermerk aus der Überschrift "Termine und Verfügbarkeit" entfernt, weil dein Haken gesetzt ist. Zum Planungsort: Start mit Variante A, Planung im Repo (E-025). Die langfristige Frage Obsidian oder reines Git bleibt wie gewünscht offen. Beides nutzt dieselben Dateien.

Umgesetzt (Claude, 2026-11-14, vierte Durchsicht): Q-12 entschieden (E-027). "Fertig" Anfang April heißt Phase 2 abgeschlossen, Phase 3 ist Kür. Ein zweiter Bildschirm ist über den Monitor am Laptop verfügbar (E-028).
