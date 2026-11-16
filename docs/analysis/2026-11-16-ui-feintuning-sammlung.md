# UI-Feintuning: Sammlung für ein späteres Kapitel (Stand 16.11.)

Gehört zum Kapitel **Oberfläche** in der [ROADMAP](../ROADMAP.md) und dort zum Punkt „Schriftgrößen der Menüs neu festlegen“. Diese Datei bündelt alles aus dem Feinschliff vom 16.11., damit das Kapitel nicht von vorn anfangen muss.

## Vorgabe von S7even (16.11.)
- **Knöpfe und Schrift sind generell zu groß.** Das gilt für alle Fenster, nicht nur für eine Auflösung.
- Schon am 15.11. hatte S7even die Schrift der Menüs ×1,35 als „schon fast zu groß“ bezeichnet.
- Die Meldung „Schrift bei 3440×1440 zu klein“ war ein Messfehler. Die Schrift wächst mit der Bildschirmhöhe und ist bei 3440×1440 etwa 1,33-mal so groß wie bei 1920×1080 (Vergleichsbild unten).

## Wo die Unterlagen liegen
- **Bilder:** 36 Fenster in 8 Auflösungen, im eigenständigen Spiel auf Deutsch aufgenommen.
  - Ordner: `H:/ASH/Saved/qa/ui-feintuning-2026-11-16/bilder/`, Dateinamen `<seite>_<BxH>.png`, Titel je Seite in `liste_<BxH>.json`.
  - Stand: 1280×720, 1920×1080 und 3440×1440 nach Bauer f8; 2560×1080 nach f7; 1280×800, 1600×900, 1920×1200 und 2560×1440 vor f7.
  - Das Rechtsklick-Menü und die Rückfrage „Alle ablegen“ fehlen bei 2560×1440 und 3440×1440, weil das Skript die Stelle dort nicht trifft.
- **Galerie zum Durchklicken mit Urteils-Knöpfen:** [Bildschirm-Probe](https://claude.ai/artifact/HoGKaGpocjyPejFEB1g3iH). Die Monitore stehen im echten Größenverhältnis, ein Klick zeigt das Bild 1:1.
- **Vergleichsbild Schriftgröße** (3440 gegen 1920, beide 1:1): `H:/ASH/Saved/qa/ui-feintuning-2026-11-16/vergleich_schrift_3440.png`.
- **Prüferberichte:** `H:/ASH/Saved/qa/ui-feintuning-2026-11-16/berichte/`
  - `pruefer1.md`: Layout über alle Auflösungen
  - `pruefer2.md`: Texte und Übersetzung
  - `pruefer3.md`: Abnahme gegen den Plan
  - `pruefer4.md`: Suche nach Rückschritten nach f7

  Die Berichte 1–3 sind vor den Behebungen f7 und f8 entstanden. Was davon erledigt ist, steht im Prüfbericht unten.
- **Prüfbericht mit Behebungen und Commits:** [2026-11-16-oberflaeche-feinschliff-pruefbericht.md](2026-11-16-oberflaeche-feinschliff-pruefbericht.md).
- **Plan des Feinschliffs:** [2026-11-16-oberflaeche-feinschliff.md](../superpowers/plans/2026-11-16-oberflaeche-feinschliff.md).
- **Bilder-Lauf zum Wiederholen:** `H:/ASH/Saved/qa/f6/w/chain.sh`
  - Die Auflösungen stehen in der Zeile `for r in …`.
  - Nach dem Lauf `zuschnitt.py` und das Galerie-Bauskript ausführen.
  - Spielstände und Einstellungen werden automatisch gesichert und zurückgestellt.
  - Den Lauf nicht bedienen, er tippt ins Spielfenster.

## Offene Punkte für das Kapitel
1. **Schriftgrößen und Knopfgrößen insgesamt kleiner.** Das ist der Hauptauftrag. Vorschlag:
   - Eine zentrale Stellschraube, also die DPI-Kurve in den Projekt-Einstellungen oder ein gemeinsamer Schriftstil. Nicht jedes Fenster einzeln anpassen.
   - Dazu „Text size“ in den Einstellungen auch für die Menüs.
   - Vorher an der Galerie entscheiden, welche Größe passt.
2. **Gemeinsame Fensterhülle.** Die Fensterbreite wechselt von Reiter zu Reiter (Tagebuch, Fertigkeiten, Station, Inventar, Herstellen).
3. **Leere Flächen.** Viel Leerraum im Herstellen-Rucksack, an der Station und im Tagebuch. Bei 21:9 nutzen Karte und Fertigkeiten nur einen Teil der Breite.
4. **„MATERIAL FEHLT“** ist kontrastarm.
5. **Kleine Beschriftungen** unter den Ausrüstungsplätzen (KOPF, BRUST …) und kleine Tasten-Kästchen. Bei kleinerer Gesamtschrift muss hier eine Mindestgröße gelten.
6. **Listenende angeschnitten** bei 1280×720 und 1280×800 (Welten-Liste, Koop beitreten). Der Eintrag ist über die Bildlaufleiste erreichbar.
7. **Texte:**
   - Die Rückfrage „Repair all damaged items?“ ist fest eingebaut englisch.
   - Uneinheitliche Begriffe: Host/Gastgeber, Können/Fertigkeiten, Quest/Aufgabe, ABBRECHEN/NEIN, kg/KG.
   - Die „Über“-Seite hat Knöpfe ohne Funktion.
8. **Das Rechtsklick-Menü** verdeckt die Mengenzahlen der Nachbarfelder. Seine Schrift ist größer als die der Fußleiste.
9. **Die Sicherungen** brauchen bei 1280×720 für „Figur“ und „Version“ die Bildlaufleiste.

## Lehren für das Kapitel
- **Deutsch prüfen:** Im Editor-Play erscheinen die deutschen Spieltexte nicht. Deutsch nur im eigenständigen Spiel prüfen (Bilder-Lauf).
- **SizeBox:** Die Breite wirkt nur mit gesetztem Häkchen „Width Override“.
- **Nach jedem Layout-Umbau** einen frischen Prüfer auf Rückschritte ansetzen, alle Seitenverhältnisse. Bauer f7 hatte die Sicherungen so unbemerkt überall verschmälert.
- **Schrift messen:** Nur am Bild 1:1 in Pixeln, nie an einem verkleinerten Übersichtsbild.
