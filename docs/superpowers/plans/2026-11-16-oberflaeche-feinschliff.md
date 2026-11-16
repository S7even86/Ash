# Plan: Oberfläche, Feinschliff (Mängel aus der Bildschirm-Probe)

Vorbereitet am 16.11. nachts ohne Editor (Editor gehörte dem Test-Chat). Grundlage: [Bildschirm-Probe](https://claude.ai/artifact/HoGKaGpocjyPejFEB1g3iH), Bilder in `H:/ASH/Saved/qa/b8/shots/` (123 Bilder, 1280×720 bis 2560×1080). Kapitel „Oberfläche“ in der [Roadmap](../../ROADMAP.md).

## Ziel

Jede Seite mit Schrift ist bei 1280×720 bis 3440×1440 lesbar: nichts überlappt, nichts ragt aus dem Rahmen, kein Knopf ist abgeschnitten.

## Voraussetzungen

- Editor frei (Sperre `H:/ASH/Saved/ash_editor.lock`), kein Play läuft.
- Urteile von S7even auf der Bildschirm-Probe: bis 16.11. 02:15 nur eines („Herstellen per Hand“ bei 1280×720: passt nicht, ohne Notiz). Vor Aufgabe 7 die Seite neu auslesen (`ArtifactData list`, Sammlung `urteil`).
- Englisch ist die Quelle, Deutsch die Übersetzung (Regel 09.11.): Texte nur über `ST_AshUI`, deutsche Fassung über `Game.po`.

## Aufgaben

Reihenfolge nach Schwere. Je Aufgabe: Prüfung = Bild bei 1280×720 und 3440×1440 (die beiden Ränder), dazu 1920×1080.

### 1. Kiste: Knopfleiste überlappt (alle Auflösungen)
- Bild: `kiste_1280x720.png`, `kiste_1920x1080.png`. „Alles nehmen T“, „Alles einlagern G“, „Gleiche stapeln“, „Sortieren F“ schieben sich ineinander, Tasten-Kästchen liegen auf fremdem Text.
- Schritte: Knöpfe der Kisten-Ansicht (über `BP_BigChest`, Lager-Widget der Kisten) in eine `WrapBox` oder zwei Reihen setzen; Breite aus dem Inhalt statt fest. Gleich prüfen: Werkbank-, Brunnen-, Wasserspeicher-, Stall-Behälter (`WBP_AshWorkbenchContainer`, `WBP_AshWellContainer`, `WBP_AshWaterStorageContainer`, `WBP_AshStallContainer`), falls sie dieselbe Leiste nutzen.
- Nebenbei laut Roadmap: 20 Fächer in 7 Spalten ergeben 7/7/6. Spaltenzahl passend zur Fächerzahl (5 × 4).
- Commit: „Oberfläche: Kisten-Knöpfe ohne Überlappung“.

### 2. Lager „Welt-Einstellungen“ öffnet die falsche Seite
- Bild: `lager_welteinstellungen_1280x720.png`. Es öffnet `WBP_AshCoop` (Freunde/Beitreten); das Lager-Band bleibt darüber stehen, beides überlagert sich.
- Ursache laut `Tools/u5_u6_05b_lager_eintrag.py` Kopf: Welt-Einstellungen ist auf `WBP_AshCoop` verdrahtet.
- Schritte: wie `HmEinstAuf` in `Tools/hm_menue.py` (Zeile ~396) `WBP_AshNewWorld` im Änderungs-Modus (`HmModus`) für die laufende Welt öffnen; Lager-Band solange ausblenden (`SetRenderOpacity 0`, wie im Hauptmenü). Für Gäste ausgegraut lassen.
- Gleich mitziehen: englische Reste im Lager bei Deutsch („not ready yet“, „Back“, „Own World“).
- Commit: „Oberfläche: Lager-Welteinstellungen öffnen New World“.

### 3. Pausenmenü: Einträge überlappen (1280×720)
- Bild: Hintergrund von `hilfe_1280x720.png`, `pause_1280x720.png`. „Einstellungen“ ragt in die Mitte, „Sicherung an…“ abgeschnitten, Hinweiszeilen („nur im Bett oder im Dorf“) liegen zwischen den Einträgen.
- Schritte: `WBP_AshPauseMenu` Schriftgröße der Einträge an die Höhe koppeln (Scale Box oder kleinere Stufe unter 900 Pixel Höhe), Hinweise als kleine Zeile unter dem Eintrag mit festem Abstand.
- Commit: „Oberfläche: Pausenmenü passt bei 1280×720“.

### 4. Karte: Rahmen und rechte Spalte
- Bild: `karte_1280x720.png`. Blaue Fläche hinter der Karte überdeckt die Reiterleiste, Karte nicht mittig; „Marker setzen Leertaste“ rechts abgeschnitten.
- Schritte: `WBP_AshMapView` Karte unterhalb der Reiterleiste mittig einpassen; Knöpfe in `WBP_AshMapInfo` untereinander statt nebeneinander.
- Commit: „Oberfläche: Karte und Kartenknöpfe passen“.

### 5. Hilfe: linke Spalte zu schmal
- Bild: `hilfe_1280x720.png`. „Fenster und Tasten“ läuft über die Trennlinie; Knopf heißt „Schliessen“.
- Schritte: `WBP_AshHelpWindow` linke Spalte breiter oder Text verkleinern (Auto-Wrap aus); deutsche Übersetzung „Schließen“ in `Game.po`.
- Commit: „Oberfläche: Hilfe-Spalte und Schließen“.

### 6. Laden und Sicherungen: Hinweis über den Knöpfen
- Bild: `sicherungen_1280x720.png`. „Diese Welt läuft gerade.“ kollidiert mit „Version Slice 0.1“ und der Knopfreihe.
- Schritte: `WBP_AshSaveWindow` Hinweis als eigene Zeile über der Knopfreihe, Werte-Liste darf scrollen.
- Commit: „Oberfläche: Sicherungen-Hinweis eigene Zeile“.

### 7. Herstellen per Hand (Urteil „passt nicht“, 1280×720)
- Bild: `herstellen_hand_1280x720.png`. Notiz fehlt. Kandidaten: Rezeptliste zeigt nur sechs Einträge, Mengenzeile „– 1 + 10 0 Alle A“ gedrängt, viel Leerraum im Rucksack-Feld.
- Schritte: erst Notiz von S7even auslesen. Ohne Notiz: Mengenzeile in zwei Zeilen, Rezeptliste höher (Rucksack-Feld kürzer). Tasten an den Knöpfen bleiben (Entscheidung Herstellen U4a, Fassung 4).
- Commit: „Oberfläche: Herstellen bei 1280×720“.

### 8. Bilder nachholen
- Den Bilder-Lauf von Bauer 8 für alle acht Auflösungen wiederholen, auch die fehlenden (1280×800, 1920×1200, 2560×1440, 3440×1440, Rechtsklick-Menü, Rückfrage „Alle ablegen“).
- Seite neu veröffentlichen (gleiche Adresse), Urteile bleiben erhalten.

## Abschluss

- Testkarte `L_AshTests_V2`: nichts nachzuziehen (nur Layout), außer Aufgabe 2 ändert einen Prüfpunkt im Menü-Hof.
- STAND.md: Kapitel Oberfläche Teil 1 mit Commits; Handtest = Urteile auf der Bildschirm-Probe.
- Nicht dabei (eigene Punkte der Roadmap): Schriftgrößen neu festlegen, „Text size“ für Menüs, Controller in Menüs.
