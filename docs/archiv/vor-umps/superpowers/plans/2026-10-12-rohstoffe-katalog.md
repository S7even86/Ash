# Rohstoffe-Katalog – Bauplan (S7even 12.10.2026)

**Ziel:** Alle ESRPG-Komponenten durch eigene Ash-Gegenstände ersetzen. Für jeden Rohstoff bekommt S7even **mindestens 3 Modellvorschläge mit Bild**
(Quellen: Ash, AshLager, Fab-Bibliothek, Quixel/Megascans, bei Lücken Fab-Shop mit Preis). Wo nichts passt: **Selbstbau-Vorschlag mit Bild**
(Blender). Entscheidung trifft S7even; bis dahin wird nichts importiert oder umgebaut.

**Gegenstände (16):** Holz/Baumstamm, Brett, Stock/Ast, Faser/Garn/Seil, Stein, Feuerstein, Eisenerz, Eisenbarren, Kohle/Holzkohle, Ton/Lehm,
Stoff/Tuch, Harz/Pech, Federn, Salz, Sand/Kalk, Münzen. (Kupfer, Stahl, Fell, Leder, Pflanzen sind fertig; nur auf Wunsch dabei.)

## Schritte
1. **Kandidaten sammeln** (ohne Editor): `Tools/rohstoffe/suche.py` – Dateinamen in Ash+Lager (12 806 Meshes), Titel der Fab-Bibliothek (704 Pakete),
   Quixel/Megascans-Pakete. Ergebnis `Tools/rohstoffe/treffer.json`. Die Treffer sind verrauscht (z. B. „ore“ in „store“) → von Hand je Gegenstand auf 6–10 prüfen.
2. **Bilder rendern** (Editor, kein Play, kein Speichern): `Tools/archiv-altes-ash/capture_candidates.py` auf eigener Bühne außerhalb der Karte, je Kandidat ein Bild
   in fester Belichtung. Ash-Kandidaten im offenen Ash-Editor; Lager-Kandidaten im Lager-Editor (nur einer der beiden Editoren gleichzeitig,
   Speicherlage!). Fab-Pakete ohne Mesh im Projekt: Galeriebild des Pakets aus der Fab-Bibliothek (Vorschau-URL).
3. **Kontaktbögen** je Gegenstand (Nummern, Paket, Lizenz); ich sichte und wähle die besten 3–5.
4. **Lücken:** Fab-Shop (Preis, Lizenz, Vorschau) und Quixel/Megascans; sonst **Selbstbau-Vorschlag**: Blender-Vorschau (Maße, Form, Material) je Gegenstand.
5. **Ergebnisseite** (Artifact): je Gegenstand 3+ Vorschläge mit Bild, Quelle, Lizenz, Aufwand; Knöpfe für S7evens Wahl (Speicher `urteile`).
6. **Danach (nach S7evens Wahl, eigener Plan):** Import in Ash, Tabelle „ESRPG-Item → Ash-Item“, Rezepte/Beute/Händler umstellen, Ressourcen im Gelände.

## Regeln
- Lizenz je Kandidat prüfen (`docs/reference/lager-lizenzen.md`); ❌/❓ nur zeigen, nie einbauen. Keine Low-Poly-ESRPG-Optik (Regel 03.10.).
- Content-Ordner nur nach Absprache (`content-folder-structure`); Tests ohne Play, Editor-Stand vorher prüfen (PIE-Check).
- Kein Import in Ash vor S7evens Auswahl.

## Offen
- Darf ich den Ash-Editor für die Bildaufnahmen nutzen (kein Play, nichts gespeichert) und später das Lager öffnen?
