# Test Woche 5 – Überleben-Content (Paket 5)

Stand: 29.09.2026 · Tester: S7even · Karte: `L_AshValley`

Tasten (ESRPG): **E** interagieren · **I** Inventar/Herstellen · **1–6** Schnellleiste · **Linksklick** benutzen/schlagen · **Rechtsklick** Zweitaktion (mit Holzhammer: Bau-Menü) · **Esc** Pause (Speichern/Laden).

Beim Schließen des Editors immer **„Don't Save“** wählen (einige ESRPG-Blueprints sind nur vom Lesen als geändert markiert).

---

## Teil A – Neues Spiel startet nur mit Fackel (1 Spieler, über das Hauptmenü)

1. Im **Content Browser** den Ordner `EasySurvivalRPG › Maps` öffnen und **`Demo_Menu`** doppelklicken. Fragt der Editor nach Speichern: **Don't Save**.
2. Oben im Play-Menü (drei Punkte neben ▶): **Number of Players = 1**, Net Mode **Play Standalone**, Modes **Selected Viewport** → ▶ **Play**.
3. Im Hauptmenü **Neues Spiel** (New Game) → beliebige Figur → Start.
   - [ ] Das **Tal** (L_AshValley) lädt – nicht die ESRPG-Demoinsel.
   - [x] Schnellleiste: **nur eine Fackel** (S7even, 29.09.). Inventar (**I**) sonst leer, keine Kleidung.
4. Play beenden (Esc/Stop). Danach `Ash › World › Maps › L_AshValley` wieder öffnen.

## Teil B – Koop auf der Testkarte `L_AshTests` (2 Spieler)

1. Im **Content Browser** `Ash › Dev › Maps › L_AshTests` doppelklicken (Speichern-Fenster: **Don't Save**).
2. Play-Menü (⋮): **Number of Players = 2**, **Net Mode → Play As Listen Server** → ▶.
3. Ihr steht am Anfang einer Gitter-Wiese und schaut auf die Reihen; über jedem Objekt steht ein Schild:
   - **Reihe 1:** Kisten „Material“ (Holz, Faser, Stein …, Werkbank/Lagerfeuer/Mörser als Bauplan), „Werkzeug“, „Paket 5“ (Fell, Sehne, Knochen, Wolle, Leinen, Leder, Eichenholz, Kräuter, Beeren, Fleisch, Messer, Mörser).
   - **Reihe 2:** Werkbank, Lagerfeuer, Mörser (schon aufgestellt), Brunnen (Wasser).
   - **Reihe 3:** Kadaver.
   - **Reihe 4:** Fichte, Eiche (Palmen-Platzhalter), Kupfer.
   - **Reihe 5:** Schafgarbe, Brennnessel, Moos, Beeren.

Im Tal (`L_AshValley`) stehen dieselben Objekte zusätzlich verteilt im Dorf – dort teste ich später nur noch, ob alles an seinem Platz ist.

### Zerlegen (Reihe 3)
- [ ] Ohne Messer in der Hand: Hinweis **„[E] Messer nötig“**, E öffnet nichts.
- [ ] Messer in die Schnellleiste und auswählen → Hinweis **„[E] Zerlegen“**, E öffnet: Fleisch, Fell, Sehne, Knochen.
- [ ] Messer selbst herstellen (Herstellen per Hand): **Scharfer Stein + 2 Holz + 3 Faser**.

### Ernten (Reihen 4 und 5)
- [ ] **Fichte** fällen → **Holz** (+ Faser, manchmal Moos); Stumpf bleibt, Stumpf nochmal schlagen → Holz.
- [ ] **Eiche** (*noch mit Palmen-Modell als Platzhalter*) fällen → **Eichenholz**.
- [ ] **Kupfer** (grünlich getönter Fels) mit Spitzhacke abbauen → **Kupfererz** + Stein.
- [ ] **Schafgarbe** (weiße Blüten), **Brennnessel** (grüne Blattpflanze), **Moos** (flach am Boden) mit E sammeln.
- [ ] **Beeren** (Strauch mit roten Früchten) sammeln → Strauch sieht danach abgeerntet aus.
- [ ] *Im Tal (später):* Holz fällt nicht mehr durch Steinböden (z. B. `JapaneseShrineStoneFloor`) – Befund aus Woche 2.

### Herstellen (Reihe 2)
- [ ] **Werkbank** – 3 probieren, z. B. **Leinen** (4 Faser), **Leinenhemd** (6 Leinen), **Lederwams** (6 Leder + 2 Sehne).
- [ ] **Lagerfeuer** – **Leder** (Fell + Eichenholz), **gebratenes Fleisch**, **verbranntes Fleisch**.
- [ ] **Mörser** – **Kräutertrank** (2 Schafgarbe + Brennnessel), **Brennnessel-Trank** (3 Brennnessel + Beeren), **Moosverband** (3 Moos + Leinen).
- [ ] Per Hand: **Verband** (2 Leinen + Schafgarbe → 2 Stück).

### Kleidung und Isolation
- [ ] Leinen-, Woll- oder Lederteile anlegen. Im **Charakter-/Attributfenster** erscheint **„Isolation“**: je Teil Leinen 5, Wolle 15, Leder 10 (z. B. Wollwams + Wollhose = 30).

### Schlafrolle
- [ ] Herstellen per Hand: **2 Fell + 4 Leinen**, in die Schnellleiste, setzen (wie ein Bauteil).
- [ ] Hinschauen zeigt **„[E] Schlafrolle“**. E macht noch nichts – **Schlafen kommt in Paket 6**.
- [ ] Mit dem **Holzhammer** (per Hand: 3 Holz) auf die Schlafrolle, **Rechtsklick** → Bau-Menü → **Aufheben**: Schlafrolle ist wieder im Inventar.
- [ ] Optional: ESRPG-Bett mit E „nehmen“ = Wiedereinstieg dort nach dem Tod; die Schlafrolle darf **kein** Wiedereinstiegspunkt sein.

### Hunger, Durst, Koop, Speichern
- [ ] Hunger/Durst sinken mit der Zeit; Beeren/Fleisch/Tränke füllen sie wieder.
- [ ] Spieler 2 sieht gefällte Bäume, gesammelte Pflanzen und den geöffneten Kadaver genauso; Spieler 2 kann selbst herstellen.
- [ ] Esc → Speichern, Play beenden, neu starten, Esc → Laden: gefällte Bäume/abgeerntete Pflanzen bleiben so.

## Ergebnis
Bitte melde mir einfach die Punkte, die **nicht** klappen (mit kurzer Beschreibung oder Screenshot) – alles andere hake ich ab.

## Befunde
*(trage ich nach deiner Rückmeldung ein)*
