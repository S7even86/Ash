# Crafting, erste Ausbaustufe – Plan

> **Für agentische Arbeiter:** Pflicht-Skill: superpowers:subagent-driven-development oder superpowers:executing-plans. Schritte mit Checkbox (`- [ ]`).

**Ziel:** Herstellen bekommt einen roten Faden: Start-Rezepte, Freischalten über drei Berufe und gefundene Baupläne, Qualität als eigene Gegenstände, Reparatur an der Werkbank, aufgeräumte Rezeptlisten und die Inhalte der Stufe 1 (drei Wasserbehälter, Strohdach, Knochenwaffen, ein Stoff).

**Architektur:** ESRPG bleibt unverändert, wo es geht. Freischalten nutzt den vorhandenen Weg „Rezept nicht in der Stationsliste, dafür dem Spieler beigebracht“ (`AddBlueprintToList_BPI`). Neu sind ein Bauteil `AC_AshProfessions` am Spieler (Berufe, Erfahrung, Lernen, Reparatur-Befehl, Merkliste für Stations-Aufträge), eine Tabelle `DT_AshRecipeInfo` (Stufe, Beruf, Freischalt-Art je Rezept) und Werkzeuge, die Tabellenzeilen aus Listen erzeugen. Alle Inhalte kommen aus Dateien unter `Tools/ash_tables/`, nichts wird von Hand in Tabellen getippt.

**Tech Stack:** UE 5.8, ESRPG-Blueprints, Blueprint-DSL über MCP (`Tools/add_*.mjs`, englische Editor-Oberfläche), Editor-Python über `Tools/ue_remote.py`, Prüfläufe im Editor mit 2 Spielern über `Tools/run_check.sh`.

**Spec:** `docs/archiv/vor-umps/superpowers/specs/2026-10-05-crafting-stufe1-design.md` (freigegeben von S7even am 05.10.). Entscheidungen: `docs/archiv/vor-umps/analysis/2026-10-05-brainstorm-crafting.md`. Leiter: `docs/archiv/vor-umps/analysis/2026-10-05-crafting-leiter.md`. ESRPG-Befunde: `docs/archiv/vor-umps/analysis/2026-10-05-esrpg-crafting-intern.md`. Rezept-Gruppen: `docs/archiv/vor-umps/analysis/crafting-gruppen.json` (erzeugt von `Tools/archiv-altes-ash/crafting_gruppen.py`).

## Global Constraints

- Sprache: Deutsch, einfache Wörter, echte Umlaute. Meldungen im Spiel auf Deutsch.
- ESRPG-Dateien nur ändern, wenn es keinen Weg über eigene Kindklassen, eigene Bauteile oder Tabellenzeilen gibt; jede Änderung in `docs/reference/esrpg-lehren.md` eintragen.
- „Raus“ heißt immer: nur aus `DT_CraftingLists` nehmen. Gegenstände und Rezeptzeilen bleiben in den Tabellen.
- Tabellen nie von Hand ändern: Quelle sind Dateien in `Tools/ash_tables/`, eingespielt mit einem `apply_*.py`, das alle übrigen Zeilen unverändert lässt (Muster `apply_loot.py`).
- Nichts in `Content` anlegen, ohne dass der Ort hier steht: Bauteile und Widgets unter `/Game/Ash/Systems/Crafting/`, Tabellen unter `/Game/Ash/Systems/Crafting/Data/`, neue Gegenstände wie bisher über die Slice-Dateien.
- Keine Low-Poly-ESRPG-Optik für neue sichtbare Gegenstände (Trinkschlauch, Tonkrug, Strohdach); Modelle aus den vorhandenen Packs. Fehlt ein Modell, wird der Gegenstand mit Platzhalter gebaut und in der Handtest-Liste als offen markiert – nicht mit einem unlizenzierten Asset.
- Andere Sitzungen (Mapbau, P6) arbeiten im selben Projekt: vor Schreibzugriff auf `BP_AshPlayerCharacter`, `L_AshTests` und gemeinsame Tabellen Bescheid geben; nie „Compile“ oder Schreiben, während jemand Play laufen hat; `L_AshTests` nicht speichern, wenn S7even daran arbeitet.
- Werte (entschieden 05.10.): Berufe Holz und Bauhandwerk, Leder und Schneidern, Schmieden; 5 Stufen; Qualität gut = +50 % Haltbarkeit, +20 % Wirkung, Kosten 1,5-fach; meisterhaft = doppelte Haltbarkeit, +40 % Wirkung, Kosten 2-fach; Behälter 3 / 5 / 8 Schlucke; Trinkschlauch nach 2 Stunden Echtzeit leer; Baupläne dauerhaft; Reparatur = Anteil fehlender Haltbarkeit × halbe Herstellkosten, aufgerundet.
- Commits lokal, je Task, nur eigene Dateien per Pfad, kein Push.
- Jeder neue Regler bekommt einen Abschnitt in `docs/anleitungen/editor-einstellungen.md`.

## Review Focus

1. **Mitspieler (nicht Host):** sieht ein gelerntes Rezept an der Station, sieht ein fremd gelerntes nicht; bekommt Berufs-Erfahrung für seinen Auftrag, wenn er das Fenster geschlossen hat. → Prüfteile `lernen_koop`, `station_xp` (Task 4, 6).
2. **Speichern und Laden:** Berufsstufen, gelernte Rezepte, Merkliste offener Stations-Aufträge, Schlucke im Behälter bleiben erhalten. → Prüfteil `speichern` (Task 5, 6, 10).
3. **Tod:** gelernte Rezepte und Berufsstufen bleiben nach Tod und Wiedereinstieg. → Prüfteil `tod` (Task 5).
4. **Abbrechen eines Stations-Auftrags:** keine Erfahrung, Merkliste bleibt mit der Warteschlange im Takt (auch wenn der zweite von drei Aufträgen abgebrochen wird). → Prüfteil `abbrechen` (Task 6).
5. **Reparatur mit zu wenig Material oder voller Haltbarkeit:** nichts wird verbraucht, Meldung erscheint; Material teils in der Werkbank, teils beim Spieler. → Prüfteil `reparatur_grenzen` (Task 9).

---

### Task 0: Vorbereitung

- [ ] Arbeitsordner und Ledger anlegen (`sdd-workspace`), Plan und Spec lesen, Todos je Task.
- [ ] Mapbau und P6 informieren: Crafting-Arbeit beginnt, betroffen sind `DT_CraftingLists`, `DT_Blueprints`, `DT_Items`, später `BP_AshPlayerCharacter`.
- [ ] Tabellen-Exporte auffrischen (`Tools/archiv-altes-ash/export_tables.py`), damit `Tools/ash_tables/*.json` dem Projekt entsprechen; `python Tools/archiv-altes-ash/crafting_gruppen.py` → „30 Gruppen, 250 Rezepte“ (bei anderer Zahl: Gruppen nachziehen, im Ledger notieren).

### Task 1: Versuch – trägt das Freischalten? (Wegwerf-Versuch, entscheidet über den Rest)

**Files:** Create `Tools/archiv-altes-ash/check_crafting.py` (Teil `spike`), nichts Bleibendes im Projekt.

- [ ] **Schritt 1:** In `BP_PlayerManagerComponent` lesen, wie `AddBlueprintToList_BPI` und `RemoveBlueprintFromList_BPI` heißen und welche Eingänge sie haben (`Tools/archiv-altes-ash/ash_dsl_read.mjs`), Ergebnis ins Ledger.
- [ ] **Schritt 2 (Prüfung):** Teil `spike` im laufenden Spiel mit 2 Spielern, ohne etwas zu speichern: (a) Rezept `Workbench_MetalHatchet` zur Laufzeit aus der Liste der Test-Werkbank nehmen → bei Host und Mitspieler nicht mehr angeboten; (b) dem Mitspieler per `AddBlueprintToList_BPI {Workbench, Workbench_MetalHatchet}` beibringen → nur er sieht es an der Werkbank und kann es herstellen; (c) Mitspieler stirbt und steigt wieder ein → Rezept noch da; (d) dasselbe für ein Rezept der Figur (Liste `Character`).
- [ ] **Schritt 3:** Ergebnis ins Ledger. **Gate:** Schlägt (a) oder (b) fehl, stoppen und S7even den Befund mit zwei Auswegen vorlegen (eigener Filter in `GetAvailableBlueprints` = ESRPG-Eingriff; oder Rezeptliste je Spieler). Nicht weiterbauen.

### Task 2: Tabelle der Rezept-Angaben

**Files:** Create `Tools/ash_tables/ash_recipe_info.csv`, `Tools/archiv-altes-ash/build_recipe_info.py`, `Tools/ash_tables/apply_recipe_info.py`, Struktur `/Game/Ash/Systems/Crafting/Data/STR_AshRecipeInfo`, Tabelle `DT_AshRecipeInfo`.

**Interfaces – Produces:** `DT_AshRecipeInfo`, Zeilenname = Rezeptname; Spalten `Tier` (int 1–5), `Profession` (Name: `Holz`, `Leder`, `Schmieden`, leer), `ProfessionLevel` (int 0–5), `Unlock` (Name: `Start`, `Beruf`, `Fund`, `Raus`), `ProfessionXP` (float), `Quality` (Name: `Einfach`, `Gut`, `Meister`), `List` (Name der Rezeptliste).

- [ ] **Schritt 1:** `build_recipe_info.py` erzeugt die CSV aus `crafting-gruppen.json` und einer Regel-Tabelle im Skript (Gruppe → Stufe, Beruf, Freischalt-Art; Ausnahmen je Rezept wie in den Gruppentexten: Bogen = Holz 2, Dach/Treppen = Holz 2, Palisade = Holz 2, Leinen-Satz = Leder 2, Tasche = Leder 2, Eisenwerkzeug = Schmieden 2, Eisenwaffen/-rüstung = Schmieden 3, Armbrust = Holz 3, Truhen/Türen aus Eisen = Holz 4 …). Erfahrung: Stufe × 10 je Auftrag, „Start“-Rezepte 5.
- [ ] **Schritt 2 (Prüfung zuerst):** `Tools/archiv-altes-ash/check_recipe_info.py` (ohne Editor): jede der 250 Rezeptzeilen hat genau eine Zeile; `Raus` ⇔ Gruppe steht in der Raus-Liste der Spec; kein `Beruf`-Rezept ohne Beruf und Stufe; für jede Berufsstufe 2–5 gibt es je Beruf mindestens ein Rezept oder die Stufe ist im Ledger als „leer bis spätere Ausbaustufe“ notiert. Erst rot (CSV fehlt), dann grün.
- [ ] **Schritt 3:** Struktur und Tabelle anlegen, CSV einspielen; Gegenprobe: Zeilenzahl und drei Stichproben aus dem Editor lesen.
- [ ] **Schritt 4:** Commit `Crafting Task 2: Rezept-Angaben als Tabelle`.

### Task 3: Rezeptlisten aufräumen und sperren

**Files:** Create `Tools/ash_tables/apply_crafting_lists.py`; Modify `Tools/archiv-altes-ash/check_crafting.py` (Teil `listen`).

- [ ] **Schritt 1 (Prüfung zuerst):** Teil `listen`: für jede Liste in `DT_CraftingLists` – enthält genau die Rezepte mit `Unlock = Start` und passender `List`; kein `Raus`-, `Beruf`- oder `Fund`-Rezept steht in einer Liste. → rot.
- [ ] **Schritt 2:** `apply_crafting_lists.py` schreibt die Listen aus `DT_AshRecipeInfo` neu (alte Listen vorher nach `Tools/ash_tables/backup/` sichern). Landwirtschaft (g25) und ESRPG-Quests bleiben unverändert in ihren Listen (`Unlock = Start`).
- [ ] **Schritt 3:** Teil `listen` grün; im Spiel: Figur und Werkbank zeigen nur noch Start-Rezepte.
- [ ] **Schritt 4:** Commit.

### Task 4: Lernen und Rezeptbuch

**Files:** Create `Tools/setup_crafting.py`, `Tools/archiv-altes-ash/add_crafting.mjs`, Bauteil `/Game/Ash/Systems/Crafting/AC_AshProfessions`; Modify `BP_AshPlayerCharacter` (Bauteil anhängen).

**Interfaces – Produces:** `AC_AshProfessions.LearnRecipe(RecipeName) → bool` (Server; liest `List` aus `DT_AshRecipeInfo`, ruft `AddBlueprintToList_BPI`, Meldung „Neues Rezept: …“), `KnowsRecipe(RecipeName) → bool`.

- [ ] **Schritt 1 (Prüfung zuerst):** Teile `lernen` (Host lernt `Weapon_Bow` → an der Werkbank sichtbar, vorher nicht; zweimal lernen ändert nichts) und `lernen_koop` (Mitspieler lernt, Host sieht es nicht; Mitspieler stellt es her). → rot.
- [ ] **Schritt 2:** Bauteil anlegen, Funktionen schreiben, an die Spielfigur hängen.
- [ ] **Schritt 3:** Teile grün. Commit.

### Task 5: Berufe

**Files:** Modify `Tools/archiv-altes-ash/add_crafting.mjs`, `Tools/setup_crafting.py`, `Tools/ash_tables/apply_recipe_info.py` (setzt `Experience` der Rezepte in `DT_Blueprints` auf 0), `Tools/archiv-altes-ash/check_crafting.py`.

**Interfaces – Produces:** `AC_AshProfessions`: replizierte Felder `XP` und `Level` je Beruf; `AddProfessionXP(Profession, Amount)` (Server), `GetLevel(Profession) → int`, `GetProgress(Profession) → (XP, NextXP)`; Stellwerte `LevelThresholds` = 0 / 100 / 300 / 700 / 1500 (Stufe 2 nach rund 20 einfachen Aufträgen).

- [ ] **Schritt 1:** Lesen, wie `OnPlayerCompleteCrafting` heißt und was es mitgibt (Befund in `esrpg-crafting-intern.md`); wie `PlayerAttributes` speichert. Ins Ledger.
- [ ] **Schritt 2 (Prüfung zuerst):** Teile `beruf` (Figur stellt 2 Start-Rezepte her → Berufs-Erfahrung laut Tabelle, Charakter-Erfahrung unverändert), `aufstieg` (Erfahrung knapp unter Schwelle setzen, 1 Auftrag → Stufe 2, alle `Beruf`-Rezepte der Stufe 2 dieses Berufs gelernt, Meldung), `tod` (nach Tod und Wiedereinstieg Stufe und Rezepte noch da), `speichern` (Speichern, Laden: Stufen und Rezepte noch da). → rot.
- [ ] **Schritt 3:** Umsetzen. Beim Spielstart lernt der Spieler alle `Beruf`-Rezepte bis zu seiner Stufe nach (heilt alte Spielstände).
- [ ] **Schritt 4:** Teile grün; Regression `check_survival.py`, `check_combat.py`. Commit.

### Task 6: Erfahrung für Stations-Aufträge

**Files:** Modify `Tools/archiv-altes-ash/add_crafting.mjs`, `Tools/archiv-altes-ash/check_crafting.py`.

- [ ] **Schritt 1:** Lesen, an welcher Stelle ein Auftrag eingereiht, fertig und abgebrochen wird (`BP_CraftingComponent`: `StartCrafting`, `CompleteCrafting`, Abbrechen) und welche Ereignisse von außen hörbar sind. Entscheiden: Merkliste über hörbare Ereignisse (bevorzugt) oder kleiner ESRPG-Eingriff (Besitzer in den Queue-Eintrag). Ruling ins Ledger.
- [ ] **Schritt 2 (Prüfung zuerst):** Teile `station_xp` (Mitspieler reiht an der Werkbank 2 Aufträge ein, schließt das Fenster, läuft 30 m weg → nach Fertigstellung hat er die Erfahrung, der Host nicht), `abbrechen` (3 Aufträge, den zweiten abbrechen → Erfahrung nur für 2, richtige Spieler), `speichern` erweitert (offener Auftrag über Speichern/Laden → Erfahrung kommt an). → rot.
- [ ] **Schritt 3:** Umsetzen; Gutschrift für abwesende Spieler in einer Warteliste, die beim Wiedereinstieg ausgezahlt wird.
- [ ] **Schritt 4:** Teile grün. Commit.

### Task 7: Gefundene Baupläne

**Files:** Modify `Tools/ash_tables/ash_items_slice.csv`, `ash_loot_slice.csv`, `Tools/archiv-altes-ash/add_crafting.mjs`; Create Fähigkeit `/Game/Ash/Systems/Crafting/BP_AshAbility_LearnRecipe` (Kind von `BP_Ability_AddBlueprint`), `Tools/build_blueprint_items.py`.

- [ ] **Schritt 1:** Lesen, ob eine Fähigkeit ihr Rezept aus der Gegenstandszeile bekommen kann (ein Fähigkeits-Blueprint für alle Baupläne) oder je Bauplan eine Kindklasse braucht. Ruling ins Ledger.
- [ ] **Schritt 2 (Prüfung zuerst):** Teil `bauplan`: Bauplan „Teppich 1“ benutzen → Rezept gelernt, Bauplan verbraucht; noch einmal einen benutzen → Meldung „kennst du schon“, Bauplan bleibt. → rot.
- [ ] **Schritt 3:** `build_blueprint_items.py` erzeugt für jedes `Fund`-Rezept einen Bauplan-Gegenstand (`Ash_Plan_<Rezept>`, Name „Bauplan: …“) und Beute-Zeilen: Schmuck häufig, meisterhafte Stücke selten; Test-Kiste „Baupläne“ auf der Testkarte.
- [ ] **Schritt 4:** Teil grün. Commit.

### Task 8: Qualität

**Files:** Create `Tools/ash_tables/ash_quality.csv` (Liste der Gegenstände mit Qualität), `Tools/build_quality_items.py`; Modify `Tools/ash_tables/ash_items_slice.csv`, `ash_recipes_slice.csv`, `ash_recipe_info.csv`.

- [ ] **Schritt 1:** Lesen, welche Spalten in `DT_Items` Wirkung tragen (Schaden, Schutz, Wärme, Abbau, `MaxDurability`) und wie Rand/Farbe eines Bildes gesetzt werden kann. Ins Ledger.
- [ ] **Schritt 2 (Prüfung zuerst):** `check_recipe_info.py` erweitert: für jeden Gegenstand in `ash_quality.csv` gibt es `_Gut` und `_Meister` mit Haltbarkeit ×1,5 / ×2 und Wirkung ×1,2 / ×1,4 (gerundet), Rezept-Kosten ×1,5 / ×2 aufgerundet, `Unlock` = `Beruf` (eine Berufsstufe über dem einfachen) bzw. `Fund`. Teil `qualitaet` im Spiel: gutes Steinbeil hat die höheren Werte und den Namen „Gutes Steinbeil“. → rot.
- [ ] **Schritt 3:** Werkzeug schreiben und einspielen. Umfang Stufe 1: alle Werkzeuge, Waffen und Kleidungsstücke der Gruppen g01, g07, g08, g12, g27; dazu die Eisen-Gruppen g14–g16.
- [ ] **Schritt 4:** Prüfungen grün. Commit.

### Task 9: Reparieren an der Werkbank

**Files:** Modify `Tools/archiv-altes-ash/add_crafting.mjs`, `Tools/setup_crafting.py`; Create Widget `/Game/Ash/Systems/Crafting/WBP_AshRepair`, Kindklasse `/Game/Ash/Systems/Crafting/BP_AshWorkbench` (falls das Fenster nur so einhängbar ist – Schritt 1 klärt es).

**Interfaces – Produces:** `AC_AshProfessions.GetRepairCost(Item) → Liste`, `RepairItem(Station, Slot)` (Server-Befehl, Muster `AC_AshWater`).

- [ ] **Schritt 1:** Lesen: `ChangeItemDurability`, `CheckRequiredItems`, `RemoveRequiredItems`, `ItemIsRepairable`; wie die Werkbank ihr Fenster wählt (`ContainerWidgetClass`). Ins Ledger.
- [ ] **Schritt 2 (Prüfung zuerst):** Teile `reparatur` (Steinbeil auf halbe Haltbarkeit → Kosten 2 Holz, 1 scharfer Stein, 1 Stoff; danach volle Haltbarkeit, Material weg) und `reparatur_grenzen` (zu wenig Material → nichts verbraucht; volle Haltbarkeit → nichts; Material halb in der Werkbank, halb beim Spieler → klappt; Mitspieler repariert). → rot.
- [ ] **Schritt 3:** Umsetzen; großes Reparatur-Kit ist seit Task 3 aus der Liste.
- [ ] **Schritt 4:** Teile grün. Commit.

### Task 10: Inhalte der Stufe 1

**Files:** Modify Slice-Dateien, `Tools/archiv-altes-ash/add_water.mjs`, `Tools/archiv-altes-ash/check_water.py`, `Tools/archiv-altes-ash/check_crafting.py`.

- [ ] **Schritt 1 – Stoff:** Rezepte, die `Component_Cloth` brauchen, auf `Ash_Linen` umstellen; `Workbench_Cloth` aus der Liste. Prüfung: kein angebotenes Rezept verlangt mehr `Component_Cloth`.
- [ ] **Schritt 2 – Knochenwaffen:** Zutaten auf `Ash_Bone`. **Strohdach:** `Ash_Straw` (aus Faser, Werkbank), Dach-Baukosten Holz + Stroh. Prüfung über die Tabellen.
- [ ] **Schritt 3 – Wasserbehälter (Prüfung zuerst):** `check_water.py` Teile `behaelter` (Trinkschlauch 3, Tonkrug 5, Glasflasche 8 Schlucke; ein Schluck wirkt wie bisher ein Krug; leerer Behälter bleibt; Füllen am Wasser füllt ganz) und `schlauch_leck` (Uhr vorstellen: nach 40 Minuten 1 Schluck weniger, nach 2 Stunden leer; Tonkrug verliert nichts). → rot.
- [ ] **Schritt 4:** Gegenstände anlegen (`Ash_Waterskin`, `Ash_ClayJug`, Glasflasche = heutiger Krug mit Ladungen), Rezepte (Trinkschlauch: Leder + Sehne, Leder 1; Tonkrug: Lehm formen, am Lagerfeuer brennen), `AC_AshWater` auf Ladungen umbauen, Leck-Uhr auf dem Server.
- [ ] **Schritt 5:** Alle Wasser-Prüfteile und die neuen grün. Commit.

### Task 11: Berufs-Anzeige

**Files:** Create `/Game/Ash/Systems/Crafting/WBP_AshProfessions`; Modify `Tools/archiv-altes-ash/add_crafting.mjs`.

- [ ] **Schritt 1:** Lesen, wie P6 eigene Tasten angebunden hat (`add_paket6.mjs`) und welche Taste frei ist; mit P6 abstimmen.
- [ ] **Schritt 2 (Prüfung zuerst):** Teil `anzeige`: Fenster öffnen → drei Zeilen mit Beruf, Stufe, Balken laut Bauteil; beim Mitspieler seine eigenen Werte. → rot.
- [ ] **Schritt 3:** Umsetzen. Commit.

### Task 12: Handtest, Anleitung, Abschluss

- [ ] `Tools/archiv-altes-ash/check_crafting_all.sh` mit allen Teilen grün, Regressionen (`check_water_all.sh`, `check_survival.py`, `check_combat.py`).
- [ ] Handtest-Seite „Ash Testlauf Crafting“ (zum Anklicken) und `docs/tests/week-09-crafting-checkliste.md`.
- [ ] `docs/anleitungen/editor-einstellungen.md`: Abschnitte Berufe (Schwellen, Erfahrung), Qualität (Faktoren), Reparatur (Kostenregel), Behälter (Schlucke, Leck-Zeit), Rezepte einsortieren (Gruppen-Datei).
- [ ] `docs/analysis/2026-10-01-offene-punkte.md`, `docs/reference/esrpg-lehren.md`, Projektgedächtnis.
- [ ] Abschluss-Durchsicht durch einen frischen Prüfer über den ganzen Zweig, Befunde nach Wirkung einstufen, wichtige in einem Durchgang beheben.
- [ ] Bericht an S7even mit allen Rulings und zurückgestellten Kleinigkeiten.

---

## Self-Review

- **Spec-Abdeckung:** §4.1 → Task 1–4; §4.2 → Task 5, 11; §4.3 → Task 6; §4.4 → Task 8; §4.5 → Task 7; §4.6 → Task 9; §4.7 → Task 3; §4.8 → Task 10; §5 → Prüfteile je Task und Task 12; §6 (Ungeprüftes) → Task 1 und Review Focus.
- **Bewusst offen (wie im Wasser-Plan):** genaue DSL-Namen der ESRPG-Funktionen stehen nicht im Plan, weil sie erst im Editor lesbar sind. Jeder betroffene Task beginnt mit einem Lese-Schritt, dessen Ergebnis ins Ledger kommt.
- **Nicht im Plan, weil nicht im Umfang:** Sperren von Bauteilen nach Berufsstufe (Bauteile sind Baukosten, keine Rezepte) – Stufen gelten vorerst nur für hergestellte Dinge; Rohstoff-Quellen im Tal (Kadaver, Wolle, Sand); Modelle für Trinkschlauch und Tonkrug können Platzhalter bleiben.
- **Typen:** `DT_AshRecipeInfo`-Spalten in Task 2 festgelegt und in Task 3–8 so benutzt; Berufsnamen `Holz`, `Leder`, `Schmieden` überall gleich.
