# Crafting, erste Ausbaustufe – Beschreibung (Entwurf 05.10.2026)

**Status:** freigegeben von S7even am 05.10. („Passt“); gebaut 05./06.10. nach `docs/superpowers/plans/2026-10-05-crafting-stufe1.md` (Stand und Abweichungen im Ledger `.superpowers/sdd/2026-10-05-crafting-stufe1/progress.md`). Offen nur die Endstufe (Lore).

**Grundlagen:** Entscheidungen `docs/archiv/vor-umps/analysis/2026-10-05-brainstorm-crafting.md` (Nr. 1–15), Leiter
`docs/archiv/vor-umps/analysis/2026-10-05-crafting-leiter.md`, Rezept-Gruppen `docs/archiv/vor-umps/analysis/crafting-gruppen.json` (von S7even am 05.10.
durchgegangen), ESRPG-Befunde `docs/archiv/vor-umps/analysis/2026-10-05-esrpg-crafting-intern.md`, ARK-Regeln
`docs/archiv/vor-umps/analysis/2026-10-05-ark-crafting-recherche.md`.

## 1. Ziel

Herstellen in Ash bekommt einen roten Faden: Man beginnt mit wenigen Rezepten, schaltet weitere durch Berufe und Funde frei,
stellt bessere Qualität her, wenn man sein Handwerk beherrscht, und Stationen arbeiten selbstständig. Vorbild für das Gefühl ist
ARK; nachgebaut werden nur Spielregeln, kein Code und keine Inhalte.

Die erste Ausbaustufe liefert die Technik für alles Weitere und füllt **Stufe 1 (Stein und Holz)** der Leiter. Die vorhandenen
Eisen-Rezepte werden dem Beruf Schmieden zugeordnet. Kupfer/Bronze, Stahl und die Endstufe sind spätere Ausbaustufen.

## 2. Umfang

**Dabei:**
1. Rezepte freischalten (Start-Rezepte, Berufsstufe, Funde)
2. Drei Berufe, die beim Herstellen steigen: Holz und Bauhandwerk, Leder und Schneidern, Schmieden
3. Qualität als eigene Gegenstände: einfach, gut, meisterhaft
4. Gefundene Baupläne (lehren ein Rezept)
5. Reparieren an der Werkbank gegen Material
6. Rezeptlisten aufräumen (rund 51 Rezepte raus, Schmuck nur als Fund)
7. Inhalte Stufe 1: drei Wasserbehälter, Strohdach, Knochenwaffen, zusammengelegter Stoff
8. Berufs-Erfahrung geht an den, der den Auftrag gestartet hat

**Nicht dabei:** neue Metall-Stufen, Steinmetzbank und Steinquader, Gerbgestell, fehlende Eisenrüstungs-Teile, Alchemie, Kochen
als Beruf, Landwirtschaft, Jagd und Tierquellen, Lernpunkte wie in ARK, Qualität als Wert je Einzelstück, Abschaffen des
Charakter-Levels, Lernmenü, Handel.

## 3. Was ESRPG schon kann und so bleibt

- Jede Station hat ein eigenes Inventar und eine eigene Warteschlange. Zutaten kommen zuerst aus der Station, das Ergebnis landet dort.
- Die Warteschlange läuft auf dem Server weiter, auch wenn niemand das Fenster offen hat, und wird mit Restzeit gespeichert.
- Lagerfeuer und Schmelzofen arbeiten nur, solange sie brennen.

Daran ändert die erste Ausbaustufe nichts. (Aufwand: keiner.)

## 4. Bausteine

### 4.1 Rezeptbuch und Freischalten — Aufwand klein

- Jede Station und die Figur zeigen ihre Liste aus `DT_CraftingLists` plus die Rezepte, die der Spieler gelernt hat.
- **Start-Rezepte** bleiben in den Listen: Jeder kann sie sofort.
- **Alle anderen** werden aus den Listen genommen und dem Spieler gezielt beigebracht (ESRPG `AddBlueprintToList_BPI`: je Spieler,
  wird an Mitspieler übertragen und gespeichert, gilt für Figur und Stationen).
- Im Koop hat jeder sein eigenes Rezeptbuch. Wer ein Rezept nicht kann, sieht es an der Station nicht.
- Eine eigene Tabelle **`DT_AshRecipeInfo`** sagt je Rezept: Stufe der Leiter, Beruf, nötige Berufsstufe, Art des Freischaltens
  (Start / Beruf / Fund), Berufs-Erfahrung, Qualitätsstufe. Quelle ist `crafting-gruppen.json`.
- Bekannte Schwäche: Der ESRPG-Server prüft beim Start eines Auftrags nicht, ob der Spieler das Rezept kennt. Für ein Koop-Spiel
  unter Freunden ist das hinnehmbar; eine eigene Prüfung wird als Zusatz notiert.

### 4.2 Berufe — Aufwand mittel

- Neues Bauteil **`AC_AshProfessions`** am Spieler. Drei Berufe, je mit Erfahrung und Stufe 1 bis 5 (entschieden 05.10.: 5 Stufen,
  mittleres Tempo – Stufe 2 nach etwa 20 hergestellten Dingen, Stufe 5 nach einigen Spielabenden; die Schwellen stehen in einer Tabelle).
- Erfahrung gibt es für jeden fertigen Auftrag (Wert aus `DT_AshRecipeInfo`). Höhere Stufen und bessere Qualität geben mehr.
- Beim Stufenaufstieg lernt der Spieler automatisch die Rezepte dieser Berufsstufe (über 4.1) und bekommt eine Meldung.
- Anzeige (entschieden 05.10.): Meldung beim Aufstieg („Schmieden Stufe 2 – neue Rezepte“) über die vorhandene ESRPG-Meldung, dazu ein
  eigenes kleines Fenster mit den drei Berufen und Balken, per Taste zu öffnen (eigenes Widget, kein Eingriff in ESRPG-Fenster).
- Die ESRPG-Erfahrung der Rezepte wird auf 0 gesetzt; Herstellen füttert nicht mehr das Charakter-Level.
- Speichern: Stufen und Erfahrung werden mit dem Spieler gespeichert (ESRPG `PlayerAttributes` oder eigener Speicherteil – im Plan).

### 4.3 Wer bekommt die Erfahrung an Stationen — Aufwand mittel

- Der Auftrag merkt sich den Spieler, der ihn gestartet hat. Bei Fertigstellung bekommt dieser Spieler die Berufs-Erfahrung, auch
  wenn er das Fenster geschlossen hat oder weit weg ist.
- ESRPG speichert in der Warteschlange keinen Besitzer. Lösung: eigene Merkliste je Station (Reihenfolge wie die Warteschlange),
  gefüttert beim Einreihen, abgearbeitet beim ESRPG-Ereignis „Auftrag fertig“. Abbrechen entfernt den Eintrag.
- Ist der Spieler nicht im Spiel, wird die Erfahrung gutgeschrieben, sobald er wieder da ist (einfache Warteliste).

### 4.4 Qualität — Aufwand klein bis mittel (Datenarbeit)

- Drei Stufen als eigene Gegenstände: **einfach** (heutige Werte), **gut**, **meisterhaft**.
- Werte (entschieden 05.10., „deutlicher Unterschied“): gut = +50 % Haltbarkeit und +20 % Wirkung (Schaden, Schutz, Wärme, Abbau-Tempo);
  meisterhaft = doppelte Haltbarkeit und +40 % Wirkung. Kosten: gut 1,5-fach, meisterhaft 2-fach.
- „Gut“ ist ein eigenes Rezept, das die Berufsstufe freischaltet. „Meisterhaft“ gibt es nur über einen gefundenen Bauplan.
- Nur für Werkzeuge, Waffen, Rüstung und Kleidung. Bauteile, Möbel, Nahrung und Material haben keine Qualität.
- Anzeige: Name mit Zusatz („Gutes Steinbeil“) und farbiger Rand am Bild.

### 4.5 Gefundene Baupläne — Aufwand klein

- Entschieden 05.10.: einmal gelernt, immer herstellbar. Ein Bauplan ist ein Gegenstand. Benutzen lehrt das Rezept dauerhaft und verbraucht den Bauplan (ESRPG kann das schon, es gibt drei Beispiele).
- Quellen: Truhen, Banditen-Lager, später Quests und Händler. Schmuck-Baupläne (Teppiche, Bilder) sind die häufigen Funde,
  meisterhafte Stücke die seltenen.
- Im Koop: Wer den Bauplan benutzt, kann das Rezept. Baupläne lassen sich vorher weitergeben.

### 4.6 Reparieren an der Werkbank — Aufwand mittel

- An der Werkbank gibt es ein Reparatur-Feld. Gegenstand hineinlegen, Kosten werden angezeigt, „Reparieren“ stellt die Haltbarkeit
  voll wieder her.
- Kostenregel (wie in ARK): Anteil der fehlenden Haltbarkeit × die halben Herstell-Materialien, aufgerundet, mindestens 1 von der
  ersten Zutat. Beispiel: Steinbeil (5 Holz, 1 scharfer Stein, 1 Stoff) bei halber Haltbarkeit → 2 Holz, 1 scharfer Stein, 1 Stoff.
- Materialien kommen aus der Werkbank, sonst aus dem Inventar des Spielers.
- Eisen-Gegenstände lassen sich nur an der Werkbank (später Schmiede) reparieren; das leichte Reparatur-Kit bleibt als Notlösung
  für unterwegs, das große Kit entfällt.

### 4.7 Rezeptlisten aufräumen — Aufwand klein

Nach `crafting-gruppen.json`: raus aus den Listen gehen die Gruppen g09, g11, g17, g23, g28, das große Reparatur-Kit, die
Knochen-Armbrust, Krabbenfleisch, goldener Degen, Kolben und der Forschungstisch. Teppiche und Bilder (g20) nur noch über Baupläne.
Die Gegenstände bleiben in den Tabellen. Schusswaffen und Sprengstoff (g29) bleiben wie heute draußen.

### 4.8 Inhalte der Stufe 1 — Aufwand mittel

- **Wasserbehälter mit Fassungsvermögen:** Leder-Trinkschlauch, Tonkrug, Glasflasche (der heutige Krug). Jeder Behälter hat
  Schlucke (ESRPG-„Ladungen“, wie die Gießkanne). Entschieden 05.10.: Trinkschlauch 3, Tonkrug 5, Glasflasche 8. Ein Schluck = heutige
  Wirkung eines Wasserkrugs. Füllen am Wasser, Brunnen und Wasserspeicher füllt ganz auf. Leer bleibt der Behälter im Inventar.
- **Der Trinkschlauch verliert langsam Wasser:** Entschieden 05.10.: ein voller Schlauch ist nach 2 Stunden leer (1 Schluck je 40 Minuten;
  Annahme: echte Spielzeit am Bildschirm, nicht Zeit der Spielwelt). Gilt immer, egal ob er im Inventar oder in einer Truhe liegt. Eigene kleine Server-Uhr; ESRPG-Verfall kann nur ganze Gegenstände umwandeln.
- **Tonkrug:** Lehm formen (Hand) und am Lagerfeuer brennen. **Glasflasche:** Stufe 3, sobald es Sand gibt.
- **Strohdach:** Stroh aus Faser (Werkbank); Dach-Bauteile kosten Holz und Stroh statt Palmblätter.
- **Knochenwaffen:** Zutaten auf `Ash_Bone` umgestellt.
- **Stoff:** ESRPG-„Cloth“ und `Ash_Linen` werden ein Material (Leinen); alle Rezepte nutzen danach dasselbe.

## 5. Prüfung

Automatische Prüfungen wie beim Wasser (`Tools/archiv-altes-ash/check_crafting.py`, Testkarte, 2 Spieler):
Start-Rezepte sichtbar, gesperrte unsichtbar · Rezept lernen (Beruf, Bauplan) macht es sichtbar, nur bei diesem Spieler · Auftrag
an der Station läuft ohne Fenster fertig · Berufs-Erfahrung beim Starter, auch mit geschlossenem Fenster · Stufenaufstieg lehrt
Rezepte · gute und meisterhafte Gegenstände haben die höheren Werte · Reparatur kostet nach Regel und stellt Haltbarkeit her ·
Trinkschlauch: Schlucke, Füllen, Verlust über Zeit · aufgeräumte Listen enthalten nichts Gestrichenes · Speichern und Laden.

Dazu eine Handtest-Seite zum Anklicken und Abschnitte in `docs/anleitungen/editor-einstellungen.md` für alle neuen Regler.

## 6. Risiken und Ungeprüftes

- Alle ESRPG-Aussagen stammen aus gelesenen Graphen, nichts davon ist im Spiel getestet. Erste Aufgabe im Plan: ein kleiner Versuch,
  ob „aus der Liste nehmen und beibringen“ an einer Station bei Host und Mitspieler wirklich so wirkt.
- Station in einem entladenen Kartenbereich: ob sie weiterarbeitet, ist ungeprüft.
- Die Warteschlange der Figur (nicht der Stationen) wird vermutlich nicht gespeichert.
- Ob gelernte Rezepte den Tod überstehen, ist ungeprüft.
- Bauteile (Wände, Dach) sind keine Rezepte, sondern Baukosten. Ob sich einzelne Bauteile sperren lassen, muss gelesen werden;
  bis dahin gelten Berufsstufen nur für hergestellte Dinge, nicht fürs Bauen.
- Qualität als eigene Gegenstände vervielfacht Tabellenzeilen (rund 40 Gegenstände × 2 zusätzliche Stufen). Das Werkzeug dafür
  erzeugt sie aus einer Liste, damit niemand sie von Hand pflegt.
- Trinkschlauch, Tonkrug und Stroh brauchen Modelle und Bilder (Vorgabe: keine Low-Poly-ESRPG-Optik).

## 7. Offene Fragen an S7even

1. ~~Fassungsvermögen~~ entschieden: 3 / 5 / 8 Schlucke.
2. ~~Wasserverlust~~ entschieden: 2 Stunden bis leer.
3. ~~Berufsstufen~~ entschieden: 5 Stufen, mittleres Tempo.
4. ~~Werte für gut und meisterhaft~~ entschieden: deutlicher Unterschied (+50 % / +100 % Haltbarkeit, +20 % / +40 % Wirkung).
5. ~~Baupläne~~ entschieden: dauerhaft.
6. ~~Berufs-Anzeige~~ entschieden: Meldung beim Aufstieg und eigene kleine Übersicht.
7. Endstufe: Name und Material – bleibt offen (Lore).
