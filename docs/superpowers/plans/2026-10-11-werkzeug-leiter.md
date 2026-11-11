# Werkzeug- und Pfeil-Leiter – Bauplan (11.10.2026)

> **Für ausführende Agenten:** Ausführung nativ in der Sitzung „Asset-Wechsel“ (S7even: „schreib und bau ein“). Schritte mit `- [ ]`.
> Vor JEDEM Editor-Lauf: Lager zu? Kein Play? (`is_in_play_in_editor()`), anderem Chat Bescheid. Keine Play-Ketten bei Bildschirm aus.

**Ziel:** Stiele, Stahl, Werkzeuge Kupfer/Eisen/Stahl, Pfeile Holz/Feuerstein/Eisen/Stahl, Stationen mit Erweiterungen (Löschtrog,
Blasebalg, Esse) und Schleifstein mit Schärf-Bonus ins Spiel bringen – Stand der Leiter vom 11.10.

**Architektur:** Gegenstände/Rezepte wie die Kupfer-Stufe über die CSV-Quellen (`Tools/ash_tables/ash_*.csv`) und die apply-Skripte.
Stahl-/Stiel-Aussehen = Kopien der Artisan-Modelle mit eigenen Materialien (`Tools/archiv-altes-ash/make_tier_meshes.py`). Stationsstufen = neues
Bauteil `AC_AshStationLevel` (zählt Erweiterungen im Umkreis, liefert Stufe), Rezepte bekommen eine Mindest-Stationsstufe, die
`AC_AshProfessions` beim Anzeigen prüft. Schärfen = ESRPG-Status-Effekt `Effect_AshSharpened` (`Damage.Melee%` 0,10) + Trefferzähler.

**Spec:** `docs/archiv/vor-umps/analysis/2026-10-05-crafting-leiter.md`, Abschnitt „Werkzeug- und Pfeil-Leiter“ (11.10.).

## Global Constraints

- Kette: Erz → Schmelzofen → Klumpen → Amboss → Barren; Stahl = 2 Eisenklumpen + 2 Holzkohle → Stahlklumpen (Schmelzofen + Esse).
- Amboss Stufe 1 allein (Kupfer) · Stufe 2 + Löschtrog (Eisen) · Stufe 3 + Blasebalg (Stahl); Umkreis 5 m (500 cm).
- Stiele: Holzstiel 2 Holz (Kupfer), Eichenstiel 2 Eichenholz (Eisen), Eschenstiel 2 Eschenholz (Stahl); Modell `WoodenWoodenBranch_Mesh`.
- Werkzeuge: Beil, Spitzhacke, Messer, Hacke, Hammer je Kupfer/Eisen/Stahl; Schaufel erst ab Eisen; je einfach/gut/meister.
- Pfeile: Stock + Spitze, je 5: Holz (1 Stock), Feuerstein (+1 Feuerstein), Eisen (+1 Eisenbarren, Amboss 2), Stahl (+1 Stahlbarren, Amboss 3).
- Schleifstein: eigene Station, kostenlos, +10 % Nahkampfschaden für 50 Treffer, stapelt nicht; nur Klinge/Spitze (Schwert, Axt, Messer, Speer, Beil).
- Eschenholz nur in der Testkiste (Baum kommt in Roadmap-Schritt H). Hammerform Kupfer = RoundedMallet, Eisen = IronHammer.
- Modelle aus Vendor nur verwenden, nicht verändern; eigene Kopien unter `/Game/Ash/Items/<Item>/`.

## Review Focus

1. Amboss ohne Erweiterung zeigt KEINE Eisen-/Stahlrezepte; Erweiterung abbauen → Stufe sinkt beim nächsten Öffnen (Check Task 5).
2. Zwei Ambosse nebeneinander / Erweiterung zwischen zwei Stationen: jede Station zählt selbst (Check Task 5).
3. Mitspieler (Client) sieht dieselbe Stufe wie der Gastgeber (Check Task 5, Play 2 Spieler).
4. Schärfen zweimal hintereinander: Zähler wieder 50, Bonus nicht doppelt (Check Task 6).
5. Bogen mit mehreren Pfeilarten im Inventar: schießt einen davon, Schaden je Art unterschiedlich (Check Task 3).

---

### Task 1: Modelle und Materialien (Stahl, Stiele, Pfeile)

**Files:** Create `Tools/archiv-altes-ash/make_tier_meshes.py`

- [ ] Steel-MI: Kopie der Artisan-Eisen-MI je Mesh, BaseColor heller/kühler, Rauheit niedriger, Metallic 1 → `/Game/Ash/Items/Steel/MI_AshSteel_<Teil>`.
- [ ] Mesh-Kopien `SM_AshSteel{Axe,PickAxe,Knife,Shovel,Hoe,Hammer,Lump,Ingot}` (aus Iron*) mit Steel-MI; Stiele
  `SM_AshHandle_{Wood,Oak,Ash}` aus `WoodenWoodenBranch_Mesh` mit drei Holz-MIs (Farbe: hell, Eiche mittelbraun, Esche hell-grau);
  Pfeile: `SM_AshArrow_Wood` (Primal `Arrow_LOD0`, gedreht wie `make_arrow_meshes.py`), `SM_AshArrow_Iron` (MGE `SM_Arrow`), `SM_AshArrow_Steel` (MGE + Steel-MI an der Spitze).
- [ ] Lauf: `ue_remote.py "G:/Game/Tools/archiv-altes-ash/make_tier_meshes.py" --timeout 600` → `ASH-TIERMESH n Modelle`. Kontrollbild über `render_icons` in Task 2.
- [ ] Commit (Skript + `/Game/Ash/Items/{Steel,Handles,Arrows}`).

### Task 2: Gegenstände, Rezepte, Qualität, BPs, Symbole, Testkiste

**Files:** Modify `Tools/ash_tables/ash_items_slice.csv`, `ash_recipes_slice.csv`, `ash_quality.csv`, `ash_meshes.csv`, `ash_recipe_extra.csv`,
`ash_loot_slice.csv`, `Tools/archiv-altes-ash/build_recipe_info.py` (ONE), `Tools/item_bps_plan.py`

- [ ] Gegenstände: `Ash_Handle_Wood/Oak/Ash`, `Ash_Wood_Ash` (Vorlage `Ash_Wood_Oak`), `Ash_Steel_Lump`, `Ash_Steel_Ingot`,
  Kupfer `Tool_CopperHoe`, `Tool_CopperHammer`; Eisen `Ash_Knife_Iron`, `Tool_IronHoe`, `Tool_IronHammer` (Beil/Hacke/Schaufel = vorhandene `Tool_Metal*`/`Tool_Shovel`);
  Stahl `Tool_Steel{Hatchet,Pickaxe,Shovel,Hoe,Hammer}`, `Ash_Knife_Steel`. Werte: Haltbarkeit Kupfer 75 / Eisen 100 / Stahl 150,
  Holz-/Erzschaden Stahl 30, Schaden Stahlbeil 16. Hacke/Hammer Vorlage `Tool_Mallet` (Hammer) bzw. `Tool_StoneShovel` (Hacke, ohne Aufgabe).
- [ ] Rezepte: Werkbank: Stiele, Holzpfeil (1 Stock → 5), Feuersteinpfeil umstellen (`Ammo_Arrow`: Stock + Feuerstein); Amboss: alle
  Metallwerkzeuge = Stiel der Stufe + 2–3 Barren; Eisenwerkzeuge aus Werkbank-Liste in `Anvil` umziehen (`Workbench_Metal*` → Raus,
  neue `Ash_Recipe_Iron*`); Schmelzofen: `Ash_Recipe_SteelLump`; Amboss: `Ash_Recipe_SteelIngot`; Pfeile Eisen/Stahl.
  Spalte **StationLevel** in `ash_recipe_info.csv` (neu, Standard 1): Eisen-Rezepte am Amboss 2, Stahl 3, Stahlklumpen am Ofen 2.
- [ ] Qualität (gut/meister) für alle Metallwerkzeuge; `item_bps_plan.py` je Hand-Werkzeug `_hand(...)`; `ash_meshes.csv`-Zeilen (Drehung wie die Eisen-Gegenstücke).
- [ ] Einspielen in dieser Reihenfolge: `apply_items` → `apply_recipes` → `apply_quality` → `build_recipe_info.py` + `gen_build_items.py`
  → `apply_crafting_lists` → `apply_recipe_info` → `apply_plans` → `setup_crafting` → `apply_meshes` → `setup_item_bps <Namen>` (bei
  leerem AshMesh `--force`) → `render_icons <Zeilen>` (L_AshTests geladen) → `apply_icons` → `apply_loot` (Testkiste 5 Metall, 4 Pfeile).
- [ ] Prüfen: `apply_meshes --check`, `check_icons`, `check_quality`, `check_crafting_lists` → alle PASSED. Commit.

### Task 3: Pfeile im Flug

**Files:** Modify `Tools/archiv-altes-ash/setup_arrow.py` (Zeilen je Pfeilart), `Tools/archiv-altes-ash/weapons_7c_werte.py` (Schaden)

- [ ] Sonde: wie ESRPG die Munition wählt (`DT_Projectiles`-Zeile je Munitions-Gegenstand? erster passender Inventarplatz?) – Ergebnis
  als Kommentar in `setup_arrow.py`.
- [ ] Je Pfeilart eine Geschoss-Zeile (Klasse `BP_AshArrowProjectile`, Modell im Flug = eigenes Modell), Schaden Holz 8 / Feuerstein 12 /
  Eisen 18 / Stahl 24 (Feuerstein = heutiger Wert, falls anders: Verhältnis halten).
- [ ] Play-Check (1 Spieler, kurz): je Pfeilart ein Schuss auf den Übungs-Banditen, Schaden aus dem Log. Commit.

### Task 4: Erweiterungen und Schleifstein als Bauobjekte

**Files:** Create `Tools/archiv-altes-ash/setup_station_parts.py` (verallgemeinert `Tools/archiv-altes-ash/setup_anvil.py`)

- [ ] Je Teil: BP `/Game/Ash/Items/<Teil>/BP_Ash<Teil>` (Kind von `BP_Building_Mortar` wie der Amboss, ohne Rezeptliste – Löschtrog,
  Blasebalg, Esse; Schleifstein mit eigener Interaktion aus Task 6), Modell (`SM_Washtub`, `SM_OldBellows`, `SM_Furnace_Low`+Kamin,
  `S_GrindWheel`), Bauzeile `Ash_<Teil>` + Bau-Gegenstand `Ash_Build_<Teil>` + Werkbank-Rezept (Kosten laut Leiter; Schleifstein 10 Stein, 5 Holz, 2 Kupferbarren).
- [ ] Gameplay-Tag `Ash.Station.Extension.<Teil>` auf jedem Erweiterungs-BP (Actor-Tag reicht: `QuenchTrough`, `Bellows`, `Forge`).
- [ ] `BP_AshFurnace` = Kind von `BP_Building_Furnace` (Muster `BP_AshAnvil`), Bauzeile `Building_Furnace.Class` umstellen.
- [ ] Symbole, Testkiste 5. Prüfen: setzen/abbauen im Editor-Skript wie `check_item_bps` Stationsteil. Commit.

### Task 5: Stationsstufe

**Files:** Create `Tools/archiv-altes-ash/add_station_level.mjs`; Modify `Tools/setup_crafting.py` (Liste `RecipeStationLevel`)

- [ ] Sonde (`read_graph_dsl`): wo `AC_AshProfessions` / Werkbank-Fenster die Rezepte einer Station filtert (`RecipeList1/2` gegen die
  `CraftingListHandle`-Zeile der offenen Station). Fundstelle notieren.
- [ ] `AC_AshStationLevel` (ActorComponent, repliziert nicht nötig – rechnet überall gleich): Variablen `Needs` (Array Name = Actor-Tags je
  Stufe ab 2), `Radius` 500; Funktion `GetLevel()` = 1 + Anzahl erfüllter Stufen in Reihenfolge (Sphere-Overlap/`GetAllActorsWithTag` + Abstand).
  Anvil: Needs = [QuenchTrough, Bellows]; Furnace: Needs = [Forge].
- [ ] Filter erweitern: Rezept sichtbar nur wenn `RecipeStationLevel[i] <= Station.AC_AshStationLevel.GetLevel()` (Station ohne Bauteil = Stufe 1).
- [ ] Check `Tools/archiv-altes-ash/check_station_level.py` (Play 2 Spieler, ≤ 1 Lauf): Amboss allein → keine Eisenrezepte; + Löschtrog → Eisen; + Blasebalg → Stahl;
  Löschtrog weg → Stufe 1; Client sieht dasselbe; zwei Ambosse zählen getrennt. Commit.

### Task 6: Schärfen

**Files:** Create `Tools/archiv-altes-ash/add_sharpen.mjs`; Modify `Tools/ash_tables/` (Status-Effekt-Zeile, Skript `apply_status_effects.py` oder in `setup_station_parts.py`)

- [ ] `DT_StatusEffects.Effect_AshSharpened` (Vorlage `Effect_Beet`): Duration 3600, CharacterAttributes `Damage.Melee%` = 0,10, Name „Geschärft“, MaxStack 1.
- [ ] Schleifstein-Interaktion: Waffe in der Hand hat Tag Klinge/Spitze (Liste der Item-Tags Schwert/Axt/Messer/Speer/Beil) → Effekt
  geben (vorhandenen ersetzen), Zähler `SharpHits` = 50 am Spieler (`AC_AshCombat` oder neues Bauteil am Spieler), Meldung „Klinge geschärft“.
- [ ] Trefferzähler: am Nahkampf-Treffer des Spielers (Hook aus `add_combat.mjs`) `SharpHits -= 1`, bei 0 Effekt entfernen, Meldung „Klinge stumpf“.
- [ ] *ponytail:* Bonus hängt am Spieler, nicht an der einzelnen Waffe (Waffenwechsel behält ihn) – Upgrade: Zähler im Item-Datensatz, wenn S7even es will.
- [ ] Check (Play 1 Spieler): schärfen → Effekt da, 50 Treffer (Skript) → weg; zweimal schärfen → 50, ein Effekt. Commit.

### Task 7: Abschluss

- [ ] `export_tables.py`, `check_item_bps` (Play 2 Spieler), Handtest-Liste für S7even (Werkbank-Stiele, Schmiede-Ecke aufbauen,
  Stufen sehen, Pfeile schießen, Schärfen), Leiter-Stand + Memory, Commit, Push nach Absprache.

## Stand 11.10. abends

- **Task 1 ✔** (077b424cf, Materialfix in 415a8bf9d), **Task 2 ✔** (415a8bf9d), **Task 4 ✔** (a8f6785ab), **Task 5 ✔** (d04e4f946, `check_station_level` PASSED).
- **Task 3 offen – Befund:** In ESRPG bestimmt der Bogen (Fähigkeit `Item_Launch_Ammo_Arrow` → `DT_Projectiles.Ammo_Bow_Arrow`) Flugkörper und
  Schaden; welche Munition verbraucht wurde, merkt sich niemand (`BP_Character_Player.CheckAmmo*`), und `BP_Projectile_Arrow` legt beim
  Stecken fest `Ammo_Arrow` ab. Eigene Pfeilarten brauchen also: verbrauchte Munition am Spieler merken (BP_Character_Player – hat gerade
  ein anderer Chat ungespeichert offen) → Geschoss liest sie (Schaden-Faktor, abgelegter Gegenstand). Bis dahin: alle Pfeile fliegen wie
  der Feuersteinpfeil und werden beim Aufheben zu Feuersteinpfeilen.
- **Task 6 offen – Befund:** Bonus geht über `Effect_AshSharpened` (`Damage.Melee%`) + `AbylitySystemLibrary|StatusEffects|ApplyStatusEffecttoActor`;
  Schleifstein-Interaktion wie die Schlafplätze (`add_paket6.mjs` wireInteract). Offen ist der Trefferzähler: Spieler-Treffer laufen über
  ESRPG `BP_Ability_Trace`-Kinder (CheckHit) – Ash-Kind der Nahkampf-Fähigkeit nötig.

## Abschluss 11.10. nachts

- **Task 3 ✔** (6d82ce6e6): `BP_AshPlayerCharacter.CheckAmmo` (Überschreibung, ESRPG-Figur unverändert) merkt `AshLastAmmo`; `BP_AshArrowProjectile`
  übernimmt die Art im Aufbau-Skript (Faktor Holz 0,67 / Feuerstein 1 / Eisen 1,5 / Stahl 2 auf Min-/MaxDamageMultiplier) und stellt den
  steckenden Pfeil über ESRPG `ConstructionInit` um. Im Flug sehen alle Pfeile gleich aus (Geschoss-Modell aus `DT_Projectiles`).
- **Task 6 ✔** (bfa09a218): Schleifstein auf Mörser-Vorlage (Deko-Topf hat keine Interaktion), `AC_AshSharpen` am Spieler; „50 Treffer“ =
  50 verbrauchte Haltbarkeitspunkte der geschärften Waffe (jeder Nahkampf-Treffer kostet ESRPG 1 Punkt; ein direkter Treffer-Haken geht
  nicht, `TryToChangeItemDurability` ist ein Ereignis ohne DSL-Eltern-Aufruf). Waffenwechsel/anderer Platz beendet den Bonus.
- **Task 7 ✔**: `check_item_bps` (2 Spieler), `check_weapons pfeilarten` + `pfeil` + `schaerfen`, `check_station_level` PASSED; ESRPG-Figuren
  danach auf HEAD zurückgesetzt (anderer Chat, S7even) und erneut geprüft.
- Handtest S7even offen: Stiele/Werkzeuge in der Hand (Drehungen der Hacken/Hämmer geschätzt), Schmiede-Ecke aufbauen und Herstellmenü
  je Stufe ansehen (neuer Schmelzofen nötig), Pfeile schießen und aufheben, Schleifstein E.
