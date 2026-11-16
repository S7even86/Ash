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

### Funde der drei Prüfer (16.11. nachts, ohne Editor)

Prüfer Layout 1280×720 (`ue-umg-specialist`, ux-review), Prüfer Skalierung (`ui-programmer`, game-ui-ux), Prüfer Texte (localize, consistency-check). Gemeinsame Ursache laut Layout-Prüfer: feste Pixelbreiten und absolute Positionen statt Fill-Slots, WrapBox, SizeBox; wechselnde Fensterbreiten zwischen den Reitern. Die Skalierung selbst passt (wächst linear mit der Höhe, 21:9 mittig, Schriften bei 1920/2560 nicht zu groß, aber ohne Reserve). Verworfen: „UIScaleRule=ScaleToFit ungültig“ (ist ein gültiger Wert).

Ergänzungen zu Aufgaben 1–7:
- Zu 1: Werkbank-Knopfreihe „Alles nehmen / Reparieren / Alles reparieren“ überlappt das Raster und ragt über den Rahmen (kritisch); Rucksack-Feld an der Werkbank nur 4 Spalten mit halber dritter Reihe. Kisten-Titel heißt „Lager“, richtig ist „Kiste“ (Lager = nur das Spielerlager).
- Zu 2: Lager-Texte sind feste Literale („Back“, „not ready yet“, „Own world“, „Host's camp“, „host only“, „you are ready“, „Setting out in“); Schlüssel `hm.back`, `lobby.not_ready_yet`, `lobby.own_world` gibt es schon.
- Zu 3: Hauptmenü- und Pausen-Band ohne Reserve („Koop beitreten“, „Sicherung anlegen“ fast an der Trennlinie); Untertitel als zweite Zeile im selben Eintrag, gleiche Abstände, Block „Gruppe · 1 von 4“ abtrennen.
- Zu 6: letzte Listenzeile abgeschnitten.
- Zu 7 (Gründe für „passt nicht“): Fensterränder springen beim Reiterwechsel (Herstellen 52–1229, Inventar 65–1215); Rahmen Rucksack und Warteschlange stoßen aneinander, Überschrift Warteschlange größer als die übrigen; gewähltes Rezept „Stock“ ist in der Liste nicht zu sehen und nicht markiert; ungleicher Leerraum (Liste unten, Raster, rechte Spalte); Mengenzeile gedrängt, „Material fehlt“ kaum lesbar (Kontrast).

Neu:
- 9. **Handel:** Knopf „Handel abschließen [Enter]“ ragt über den Rand, Text abgeschnitten (kritisch).
- 10. **Welten-Liste und Einstellungen:** Hauptmenü scheint durch (stärker abdunkeln oder ausblenden), achte Zeile abgeschnitten, Knopfreihe eng.
- 11. **Gemeinsame Fensterhülle** für Inventar, Herstellen, Station, Tagebuch, Fertigkeiten (gleiche Breite, Spalten per Fill). Kleiner: Inventar-Hinweiszeile bricht um, Tagebuch ohne Abstand zwischen den Feldern und leere Questliste, Fertigkeiten-Karten ungleich breit, Station links mit Leerraum, Aussehen-Knopfreihe am Rand, Rückfrage-Dialog zu schmal, Koop-Beitreten Liste abgeschnitten.
- 12. **Schrift zu klein:** HUD-Questtext und Kompass (8–9 px bei 1080), Datumszeilen, Tasten-Kästchen im Inventar; Mindestgröße etwa 12 px, Kontrast.
- 13. **Texte:** „Schließen“ (`help.close`, `src:Close`); „Geschick“ statt „Gewandtheit“ (`hm.ch.skills_line`, `frame.agility`); Gegenstandsnamen auf Charaktere und Welten laufen am Text-Schlüssel vorbei (zeigen englische Rohnamen); Weltname „My New Save 61194“ englisch; `Game.po` hinkt der Tabelle nach (108 fehlen, 173 weichen ab, z. B. Kiste/Truhe); Tippfehler „Night Vission“, „Medieval water Bag“; Begriffe festlegen: Kiste (nicht Truhe/Lager), Spielstand gegenüber Sicherung, Geschick, Quest.

Aufteilung: Bauer f1 = 1, 2 (läuft). f2 = 3, 5, 6, 10 (Menüs). f3 = 4, 7, 9, 11, 12 (Spiel-Fenster). f4 = 13 (Texte, Sprache sammeln und kompilieren). f5 = Kamera nach dem Wiederbeleben (Übergabe Punkt 4). f6 = Bilder-Lauf (Aufgabe 8), danach Gegenprüfung durch neue Prüfer.

### 8. Bilder nachholen
- Den Bilder-Lauf von Bauer 8 für alle acht Auflösungen wiederholen, auch die fehlenden (1280×800, 1920×1200, 2560×1440, 3440×1440, Rechtsklick-Menü, Rückfrage „Alle ablegen“).
- Seite neu veröffentlichen (gleiche Adresse), Urteile bleiben erhalten.
- Befund 16.11.: Die Rohbilder der großen Auflösungen (`qa/b8/shots/raw/*_3440x1440.png` usw.) zeigen den richtigen Inhalt, auch wenn das Fenster größer als der Bildschirm ist; es fehlte nur Zuschnitt und Liste. Nachholen ohne neuen Lauf: `python H:/ASH/Saved/qa/f6/zuschnitt.py <shots-Ordner> <Breite> <Höhe>` (an einer Kopie für 3440×1440 geprüft, 36 von 36). Nach den Umbauten f1–f4 trotzdem neu fahren.

## Abschluss

- Testkarte `L_AshTests_V2`: nichts nachzuziehen (nur Layout), außer Aufgabe 2 ändert einen Prüfpunkt im Menü-Hof.
- STAND.md: Kapitel Oberfläche Teil 1 mit Commits; Handtest = Urteile auf der Bildschirm-Probe.
- Nicht dabei (eigene Punkte der Roadmap): Schriftgrößen neu festlegen, „Text size“ für Menüs, Controller in Menüs.
