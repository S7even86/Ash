# Test Woche 5 – Überleben-Content (Paket 5)

Stand: 29.09.2026 · Tester: S7even · Karten: `L_AshTests` (Testkarte), `L_AshValley` · Abgehakt über die Seite [Ash Testlauf Woche 5](https://claude.ai/artifact/3pr8kepEBiaUmTVMcZabLD) (privat)

Tasten (ESRPG): **E** interagieren · **I** Inventar/Herstellen · **1–6** Schnellleiste · **Linksklick** benutzen/schlagen · **Rechtsklick** Zweitaktion (mit Holzhammer: Bau-Menü) · **Esc** Pause (Speichern/Laden).

Beim Schließen des Editors immer **„Don't Save“** wählen (einige ESRPG-Blueprints sind nur vom Lesen als geändert markiert).

---

## Teil A – Neues Spiel startet nur mit Fackel (1 Spieler, über das Hauptmenü)

1. Im **Content Browser** den Ordner `EasySurvivalRPG › Maps` öffnen und **`Demo_Menu`** doppelklicken. Fragt der Editor nach Speichern: **Don't Save**.
2. Oben im Play-Menü (drei Punkte neben ▶): **Number of Players = 1**, Net Mode **Play Standalone**, Modes **Selected Viewport** → ▶ **Play**.
3. Im Hauptmenü **Neues Spiel** (New Game) → beliebige Figur → Start.
   - [x] Das **Tal** (L_AshValley) lädt – nicht die ESRPG-Demoinsel (Editor-Log: `LoadMap /Game/Ash/World/Maps/L_AshValley` nach „Neues Spiel“).
   - [x] Schnellleiste: **nur eine Fackel**. Inventar (**I**) sonst leer, keine Kleidung.
4. Play beenden (Esc/Stop).

## Teil B – Koop auf der Testkarte `L_AshTests` (2 Spieler)

1. Im **Content Browser** `Ash › Dev › Maps › L_AshTests` doppelklicken (Speichern-Fenster: **Don't Save**).
2. Play-Menü (⋮): **Number of Players = 2**, **Net Mode → Play As Listen Server** → ▶.
3. Ihr steht am Anfang einer Gitter-Wiese und schaut auf die Reihen; über jedem Objekt steht ein Schild:
   - **Reihe 1:** Kisten „Material“ (Holz, Faser, Stein …, Werkbank/Lagerfeuer/Mörser als Bauplan), „Werkzeug“, „Paket 5“ (Fell, Sehne, Knochen, Wolle, Leinen, Leder, Eichenholz, Kräuter, Beeren, Fleisch, Messer, Mörser).
   - **Reihe 2:** Werkbank, Lagerfeuer, Mörser (schon aufgestellt), Brunnen (Wasser).
   - **Reihe 3:** Kadaver.
   - **Reihe 4:** Fichte, Eiche (Palmen-Platzhalter), Kupfer.
   - **Reihe 5:** Schafgarbe, Brennnessel, Moos, Beeren.

### Zerlegen (Reihe 3)
- [x] Ohne Messer in der Hand: Hinweis **„[E] Messer nötig“**, E öffnet nichts.
- [x] Messer in die Schnellleiste und auswählen → Hinweis **„[E] Zerlegen“**, E öffnet: Fleisch, Fell, Sehne, Knochen.
- [x] Messer selbst herstellen (Herstellen per Hand): **Scharfer Stein + 2 Holz + 3 Faser**.

### Ernten (Reihen 4 und 5)
- [x] **Fichte** fällen → **Holz** (+ Faser, manchmal Moos); Stumpf nochmal schlagen → Holz.
- [x] **Eiche** (*noch mit Palmen-Modell als Platzhalter*) fällen → **Eichenholz**.
- [x] **Kupfer** (grünlich getönter Fels) mit Spitzhacke abbauen → **Kupfererz** + Stein.
- [x] **Schafgarbe**, **Brennnessel**, **Moos** mit E sammeln.
- [x] **Beeren** sammeln → Strauch sieht danach abgeerntet aus.
- [x] *Im Tal:* Holz fällt nicht mehr durch Steinböden (`JapaneseShrineStoneFloor`) – Messung Claude, siehe Befunde.

### Herstellen (Reihe 2)
- [x] **Werkbank:** Leinen (4 Faser), Leinenhemd (6 Leinen), Lederwams (6 Leder + 2 Sehne).
- [x] **Lagerfeuer** (erst Holz hineinlegen und **anzünden**, sonst fehlt der Herstellen-Knopf): Leder (Fell + Eichenholz), gebratenes Fleisch, verbranntes Fleisch.
- [x] **Mörser:** Kräutertrank (2 Schafgarbe + Brennnessel), Brennnessel-Trank (3 Brennnessel + Beeren), Moosverband (3 Moos + Leinen).
- [x] Per Hand: **Verband** (2 Leinen + Schafgarbe → 2 Stück).

### Kleidung und Isolation
- [x] Leinen-, Woll- und Lederteile anlegen.
- [x] Tooltip (Maus über das Kleidungsstück) zeigt **„Isolation“**: Leinen +5, Wolle +15, Leder +10 je Teil.

### Schlafrolle
- [x] Herstellen per Hand: **2 Fell + 4 Leinen**, in die Schnellleiste, im Gelände setzen; liegt sauber auf dem Boden.
- [x] Hinschauen zeigt **„[E] Schlafrolle“** (Schlafen kommt in Paket 6).
- [x] Mit dem **Holzhammer**, **Rechtsklick** → Bau-Menü → **Aufheben**: Schlafrolle wieder im Inventar.
- [x] Die Schlafrolle ist **kein** Wiedereinstiegspunkt nach dem Tod.

### Hunger, Durst, Koop, Speichern
- [x] Hunger/Durst sinken mit der Zeit; Beeren/Fleisch/Tränke/Brunnen füllen sie wieder.
- [x] Spieler 2 sieht gefällte Bäume, gesammelte Pflanzen und den geöffneten Kadaver genauso; Spieler 2 kann selbst herstellen.
- [x] Esc → Speichern, Play beenden, neu starten, Esc → Laden: Zustand bleibt.

## Befunde (29.09.)

1. **Tal zum Testen unübersichtlich** (S7even) → eigene Testkarte `/Game/Ash/Dev/Maps/L_AshTests` mit allen Objekten in Reihen und Schildern (`Tools/create_test_map.py`).
2. **Lagerfeuer unsichtbar** → ESRPG-Bauteile holen Modell und Werte aus `DT_BuildingObjects` über `BuildingObjectHandle`; beim Aufstellen im Editor fehlte die Zeile (Werkbank/Mörser hatten zufällig ein Ersatzmodell). Behoben auf der Testkarte und im Tal (`Tools/archiv-altes-ash/fix_placed_buildings.py`).
3. **Lagerfeuer: kein Herstellen-Knopf** → kein Fehler: ESRPG schaltet Herstellen am Lagerfeuer nur frei, solange es brennt (`OnTurnedOn → SetCraftingEnabled`). Anleitung ergänzt.
4. **Isolation nicht im Charakterfenster** → das ESRPG-Fenster zeigt eine feste Attributliste; der Tooltip zeigt Ausrüstungswerte allgemein (mit Namen aus `DT_Attributes`). Summe aller Teile: Anzeige in Paket 6 (Temperatur-HUD).
5. **Schlafrolle nicht setzbar** → vom ESRPG-Bett geerbt: `PlacedOnLandscape = False` (Bett nur auf Fundament). `BP_AshBedroll` jetzt im Gelände und auf Fundamenten setzbar.
6. **Schlafrolle clippt ins Gelände** → flacher Teppich 3,8 × 2,2 m lag immer waagerecht. Bau-Zeile `Ash_Bedroll`: mit dem Gelände neigen (`RotateByNormal`), 3 cm höher, auf ca. 1 × 2 m verkleinert. S7even: „passt“.
7. **Holz fiel durch Steinböden (Woche 2)** → `Tools/archiv-altes-ash/fix_vendor_collision.py`: 237 MGE-Meshes auf Complex-as-Simple. Messung `Tools/archiv-altes-ash/check_floor_collision.py`: einfache Kollision (wie Physik) trifft 19 von 20 geprüften Bodenplatten; die eine ohne Treffer liegt in 4,3 m Höhe schräg verbaut.

Alle 30 Punkte bestanden. Beim direkten Play bekommen jetzt beide Spieler die Fackel (Startausrüstung `Ash_Start` an allen Figuren).
