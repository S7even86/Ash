# Schadens- und Haltbarkeitswerte in Ash (Bestandsaufnahme Kapitel 8)

Stand 02.11.2026, ohne Editor erhoben (nur Tabellen, Skripte und Unterlagen gelesen). Grundlage für das Kapitel 8 „Schaden (alle Werte an einer Stelle)“, Entwurf: [2026-11-02-schaden-eine-stelle-design.md](../superpowers/specs/2026-11-02-schaden-eine-stelle-design.md).

**Lesehinweis.** Spalten: Wert · Quelle (Datei und Spalte oder Blueprint laut Unterlagen) · gesetzt von (Skript, Chat, Datum) · Bemerkung. Wo eine ganze Familie nach einer Regel entsteht (Stufen „gut/meisterhaft“, Hausteile), steht die Regel statt jeder Zeile. „DT_Items“ meint `Tools/ash_tables/DT_Items.csv` (Export der Tabelle `/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items`), Spalte `EquipmentAttributes` (Kennwerte `EasyRPG.Attributes.Base.*`) und Spalte `MaxDurability`.

Umfang: DT_Items hat 220 Zeilen mit Schadens-, Rüstungs- oder Haltbarkeitswerten (664 Einzelwerte, davon 92 Zeilen abgeleitet nach der Stufen-Regel). Dazu kommen rund 90 Werte, die nur in Skripten oder Blueprint-Standardwerten stehen (Abschnitte 4 bis 9).

---

## 1. Waffen Nahkampf

Schaden eines Spieler-Treffers = Grundschaden der Figur (5) + `Damage` der Waffe in der Hand, dann × Kampf-Faktor des Schlags (Abschnitt 10). ESRPG-Zeilen, die Ash benutzt oder als Vorlage nimmt:

| Gegenstand (Zeile) | Damage | Holz | Erz | Reichweite | MaxDurability | gesetzt von | Bemerkung |
|---|---|---|---|---|---|---|---|
| Faust (keine Waffe) | 0 (+ Grundschaden 5) | – | – | 150 (Preset) | – | ESRPG `DT_AttributesPresets` `Character_Player_Base` | AttackRange im Spieler-Preset steht auf 0, der Trace nutzt den Waffenwert; ohne Waffe greift ESRPG-Standard |
| Weapon_Sword (Eisenschwert) | 18 | 2,5 | 1 | 200 | 115 | ESRPG, unverändert | Schwert-Kapitel Teil 1 (22.10.) ließ den Wert; Banditen tragen es |
| Weapon_Sword_Wood (Holzschwert) | 9 | 1 | 0,5 | 200 | 60 | `ash_items_slice.csv` → DT_Items, Schwert-Kapitel 22.10. | |
| Weapon_Sword_Steel (Stahlschwert) | 23 | 2,5 | 1 | 200 | 150 | `ash_items_slice.csv`, 22.10. | Holz/Erz von der Vorlage Weapon_Sword geerbt |
| Weapon_Sword_Legend (Ahnenklinge) | 31 | 2,5 | 1 | 200 | 300 | `ash_items_slice.csv`, 22.10. | |
| Weapon_Metal_Axe (Kampfaxt) | 24 | 25 | 0 | 275 | 180 | `ash_weapons.csv` (Paket 7c, S7even 10.10.) | „mehr Schaden als das Schwert, Holzschaden wie das Eisenbeil, kein Erzschaden“; `check_weapons.py` prüft es |
| Weapon_Club_001 (Holzkeule) | 15 | 2,5 | 1 | 200 | 70 | ESRPG | Rezept in Ash |
| Weapon_WoodenSpear / MetalSpear | 15 / 28 | 2,5 / 5 | 1 / 2 | 250 | 70 / 140 | ESRPG | Rezepte in Ash |
| Equipment_BigClub | 23 | 1 | 1 | 260 | 120 | ESRPG | |
| Weapon_Bone_Hammer / Bone_Polearm | 25 / 22 | 3 / 5 | 18 / 5 | 260 / 265 | 100 | ESRPG | |
| Weapon_Metal_Hammer / Metal_Polearm | 52 / 48 | 1 / 15 | 20 / 5 | 260 / 270 | 180 | ESRPG | höchste Nahkampfwerte im Spiel |
| Equipment_RoughIronSword / ElegantCutlass | 45 / 50 | 8 / 10 | 5 / 7 | 300 / 275 | 180 / 220 | ESRPG | Beute-Waffen; stärker als jedes Ash-Schwert |
| Weapon_Torch (Fackel) | 10 | 1 | 1 | 200 | 50 | ESRPG | |
| Weapon_ThrowingBlade | 15 | 1,5 | 1 | 150 | 0 | ESRPG | Wurfklinge, als Geschoss `Item_ThrowingBlade` 10 (DT_Projectiles) |
| Ash_Knife (Steinmesser) | 5 | 5 | 2,5 | 125 | 250 | `ash_items_slice.csv` (Vorlage Tool_SharpStone), Werkzeug-Kapitel 11.10. | |
| Ash_Knife_Copper / Iron / Steel | 7 / 9 / 11 | 5 | 2,5 | 125 | 350 / 450 / 600 | `ash_items_slice.csv`, Werkzeug-Leiter 11.10. | Holz/Erz vom Steinmesser geerbt |
| ESRPG-Schusswaffen (Pistol, Rifle, Blunderbuss, AssaultRifle, Devastator, GrenadeLauncher) | 15–25, Explosion 100–120 | – | – | 2500–5000 | 0–260 | ESRPG | nicht im Slice, Zeilen liegen noch in DT_Items |

Stufen „gut“ / „meisterhaft“ (`_Gut` / `_Meister`): siehe Abschnitt 7.

## 2. Bogen und Pfeile

Schaden eines Pfeils = Bogen-`Damage` × Spannung (Anteil 0–1 der Spannzeit) × Kraft (`ash_boegen.csv`) × Pfeil-Faktor, Kopftreffer × `CriticalDamage`; ESRPG streut danach (Abschnitt 10).

| Wert | Zahl | Quelle | gesetzt von | Bemerkung |
|---|---|---|---|---|
| Weapon_Bow (Holzbogen) Damage / CriticalDamage / MaxDurability | 25 / 2,5 / 150 | DT_Items | ESRPG; Kennzeichen Repairable über `ash_weapons.csv` (7c) | |
| Ash_Bow_Hunter (Hartholzbogen) | 28 / 2,5 / 175 | DT_Items, `ash_items_slice.csv` | Bogen-Leiter 19.10. | |
| Ash_Bow_Legend (legendärer Bogen) | 60 / 3,5 / 500 | DT_Items, `ash_items_slice.csv` | Bogen-Leiter 19.10. | mehr als doppelter Holzbogen |
| Weapon_Crossbow / _002 | 50 / 3 / 150 · 35 / 2,5 / 125 | DT_Items | ESRPG | Armbrust im Rezeptbuch (ash_quality), nicht im Slice entschieden |
| Spannzeit / Kraft / Pfeiltempo je Bogen | 1,0 s / 1,0 / 7000 (alle drei Bögen) | `ash_boegen.csv` → Bogen-BP-Standardwerte | Bogen-Kapitel 17.–19.10. | Gedächtnis nennt Tempo 5500 in `AC_AshBogen.BogenTempo` (§47) – nachmessen |
| Pfeil-Faktor je Pfeilart | Holz 0,67 · Feuerstein 1,0 · Eisen 1,5 · Stahl 2,0 | `Tools/archiv-altes-ash/setup_arrow.py` `ARROW_FACTORS` → Pfeil-BP `ArrowNames/ArrowFactors` | Werkzeug-Leiter 11.10. | Verhältnis 8 / 12 / 18 / 24 |
| Pfeil-Streuung `MinDamageMultiplier/MaxDamageMultiplier` | Bogen-BP, wird je Schuss mit Spannung × Kraft × Pfeil-Faktor multipliziert | `BP_AshPfeil` (ESRPG `BP_Projectile_Base`) | `add_bogen.mjs` AshAbschiessen, `add_arrow.mjs` | Grundwerte nur im Blueprint, Prüfung `check_bogen.py` setzt sie auf 1,0/1,0 und rechnet Eisen = 1,5 × voll gespannt |
| Kopftreffer | × 2 (ESRPG `CriticalDamageMultiplier`), Knochen `head` bei Bandit und Wolf | ESRPG `BP_Projectile_Base` `CriticalBoneNames` | `bogen_fakten.py` | `check_bogen.py` erwartet Kopf = 2 × Rumpf; der Bogen-Wert CriticalDamage 2,5/3,5 steht daneben – welcher gilt, ist nicht belegt (Abschnitt 11) |
| Bogen-Haltbarkeit je Schuss | −1 | `add_bogen.mjs` (`TryToChangeItemDurability −1`) | Bogen-Kapitel | `weapons_7c_werte.py` DUR_PER_SHOT |
| Pfeilbruch an Wand / an Figur | 10 % / 25 % | `setup_arrow.py` → Pfeil-BP `BreakChanceWorld/BreakChanceCharacter` | S7even 10.10. | steckt 600 s (`StuckLifetime`), 16 cm tief |
| ESRPG-Munition `Ammo_Bow_Arrow` BaseDamage | 0 (Schaden kommt vom Bogen) | `DT_Projectiles.csv` | ESRPG | Zeile wird von Ash weiterbenutzt |

## 3. Werkzeuge gegen Holz und Stein, Leben der Rohstoffe

Holz-/Erzschaden eines Hiebs = `WoodcuttingDamage` bzw. `MiningDamage` des Werkzeugs (+ Spieler-Grundwert 1) über `GetWoodcuttingDamage`/`GetMiningDamage`; Ash hängt `AshWerkzeugHolz/-Erz` dazwischen (Kamera-Stoß, kein Zahlwert).

| Werkzeug | Damage | Holz | Erz | MaxDurability | gesetzt von |
|---|---|---|---|---|---|
| Tool_SharpStone (scharfer Stein) | 5 | 5 | 2,5 | 350 | ESRPG |
| Tool_StoneHatchet / StonePickaxe | 10 | 15 / 5 | 5 / 15 | 50 | ESRPG |
| Tool_CopperHatchet / CopperPickaxe | 12 | 20 / 8 | 8 / 20 | 75 | `ash_items_slice.csv`, Kupfer-Stufe 11.10. |
| Tool_MetalHatchet / MetalPickaxe (Eisen) | 15 | 25 / 10 | 10 / 25 | 100 | ESRPG |
| Tool_SteelHatchet / SteelPickaxe | 18 | 32 / 12 | 12 / 32 | 150 | `ash_items_slice.csv`, Werkzeug-Leiter 11.10. |
| Tool_Mallet (Holzhammer) | 5 | 2,5 | 2,5 | 80 | ESRPG |
| Tool_CopperHammer / IronHammer / SteelHammer | 6 / 7 / 8 | 3 | 3 | 100 / 130 / 180 | `ash_items_slice.csv`, 11.10. |
| Tool_Shovel / StoneShovel / SteelShovel, Hacken (Hoe) | – | – | – | 120 / 85 / 180; Hacken 75 / 100 / 150 | ESRPG bzw. slice | kein Schaden, nur Haltbarkeit |
| Werkzeug-Haltbarkeit je Hieb | −1 je Treffer (Metallbeil, Kampfaxt, Schwert) | ESRPG `TraceDealDamage_Server` → `TryToChangeItemDurability` | `weapons_7c_werte.py` DUR_PER_HIT | falscher Rohstoff vor der Figur (Beil am Stein): Haltbarkeit ein zweites Mal (`add_werkzeug.mjs`, S7even 15.10.) |

Leben der Rohstoffe (ESRPG `MaxDurability` am Rohstoff-Blueprint, kein Tabellenwert):

| Rohstoff | Leben | Quelle | gesetzt von | Bemerkung |
|---|---|---|---|---|
| Bäume (Ash-Baum-BPs) | jung 5 · mittel 10 · groß 15 Steinbeil-Hiebe × Holzschaden des Steinbeils (15) = 75 / 150 / 225 | `Tools/archiv-altes-ash/baum_setup.py` HIEBE, liest WoodcuttingDamage aus DT_Items | Ressourcen-Kapitel 16.10. | Kommentar im Skript: „Kapitel Schaden stimmt ab“; Anleitung §Bäume |
| Baum-Stücke (liegender Stamm) | 40 je Stück, jung 2 · mittel 3 · groß 4 Stücke | `baum_setup.py` ZERLEGEN_VORGABEN, STUECKE | 16.10. | |
| Ältere Baum-BPs (Brushify-Kiefer/Fichte 100, Eiche/Buche 150) | 100 / 150 | `add_brushify_trees.py`, `create_resources.py` | 04.10. | von `baum_setup.py werte` überschrieben, sobald es lief; Doppelquelle |
| Fallender Baum trifft Figur | 25 % ihrer Max-Gesundheit, ohne Block und Widerstand | `baum_setup.py` FALL_VORGABEN `FallSchadenAnteil` → Baum-BP | 16.10. | Umwerfen mit Kraft 600 |
| Stein-Brocken (BP_AshMine_Stone_*) | 120 | `add_stone_mines.py` | 04.10. | Kern bleibt stehen (Kapitel 3 Befund) |
| Kupfer-Erz (BP_AshMine_Copper) | 120 | `create_resources.py` | 04.10. | Eisen: ESRPG `BP_Mine_Iron` unverändert |
| Spieler-Grundwert Holz / Erz | 1 / 1 | ESRPG `Character_Player_Base` | ESRPG | kommt zu jedem Hieb dazu |

## 4. Gegner und Tiere

| Figur | Leben | Grundschaden | Angriff | Quelle | gesetzt von | Bemerkung |
|---|---|---|---|---|---|---|
| Ash_Bandit (Nahkämpfer) | 90 | 0 + Waffe (Weapon_Sword 18) | Schwerthieb ca. 18 | `Tools/archiv-altes-ash/setup_bandits.py` ROWS → `DT_AshEnemyAttributes` | Paket 7b, Handtest 04.10. („Stufe 1 ohne Rüstung zu hart“) | 4 Schwerthiebe des Spielers à ca. 23 |
| Ash_BanditArcher | 70 | 5 | Bogen 25 × Spannung, gemessen 19–44 | `setup_bandits.py` | 04.10. | |
| Ash_BanditLeader | 180 | 7 | Schwert; Ansturm `ChargeDamage` 30 | `setup_bandits.py`, Ansturm in `AC_AshBandit` | 04.10. (Ansturm 40 → 30) | Ansturm alle 8 s, 0,6 s Ausholen |
| Ash_BanditTraining | 5000 | −14 (Schwert 18 − 14 ≈ 4) | | `setup_bandits.py` | 04.10. | Übungs-Angreifer |
| Banditen-Flucht / Betäubung | unter 25 % Leben; einmal 4 s wehrlos unter 25 % | `AC_AshBandit` `FleeBelowHealth` 0,25, Schwelle 0,25 fest im DSL | `setup_bandits.py`, `add_bandit.mjs` | 7b, 01.11. | zweiter Wert nur im Blueprint-Code |
| Block-Bruch der Banditen | 3 Treffer innerhalb je 3 s | `add_combat.mjs` / Anleitung §43 | Kampf-Kapitel | nur im Blueprint |
| Ash_Wolf (Paket 7d, `BP_AshWolf`) | 80 | 0 | Biss 20 (`AC_AshWolf.BiteDamage`), Reichweite 190, alle 3 s | `setup_bandits.py` (Leben), `create_wolf.py` AW_VALUES (Biss) | 10.10. | Flucht unter 25 % |
| Tiere (`BP_AshAnimal_*`, 30.10.) | Leben / Biss: WolfEinzel 120/25 · Alphawolf 300/40 · Bär 400/50 · Barghest 300/40 · Ripper 180/30 · Krokodil 250/35 · Viper 20/15 · Skorpion 20/12 · Wildschwein 150/25 · Wildsau 120/20 · Hirsch 140/25 · Stier 300/35 · Eber 150/22 · Ziegenbock 90/18 · Hahn 15/3 · Fluchttiere (Hirschkuh 90, Hase 15, Fuchs 35, Huhn 12, Schwein 100, Kuh 200, Schaf 70, Ziege 70, Ratte 5, Frosch 3, Krabbe 8, Krake 15, Krähe 6, Gans 15) ohne Biss | `Tools/archiv-altes-ash/create_tiere.py` TIERE → `DT_AshEnemyAttributes` (Leben) und `BiteDamage` am Bauteil | Tier-Kapitel 30.10. | Tabelle nur im Skript-Kopf |
| ESRPG-Presets (Character_Base 100 Leben / Damage 10 / Armor 0 / Krit 5 % × 1,5; Undead 100 / 10 / Armor 2, +50 Leben je Extra-Stufe; Hen/Rooster 60, Pig 80, Piglet 40, Small 10) | | `DT_AttributesPresets.csv` | ESRPG | Vorlage für `DT_AshEnemyAttributes`; ESRPG-Tiere laufen noch bis zum Umbau |
| Testpuppe (`BP_AshTrainingDummy`) | nie kaputt, zählt Treffer | `add_trainingdummy.mjs` | 13.10. | Kampf_Puppe_A hatte 129 Leben (`weapons_7c_werte.py`) |

## 5. Rüstung und Kleidung

`Armor` aus `EquipmentAttributes` summiert sich über alle angelegten Teile und wirkt als Widerstand (Abschnitt 10). Dazu `Insulation` (Ash-Kennwert Kälteschutz), der nichts mit Schaden zu tun hat, aber in derselben Spalte steht.

| Teil (Zeile) | Armor | Insulation | MaxDurability | gesetzt von | Bemerkung |
|---|---|---|---|---|---|
| Leinen: Body / Legs / Feet / Head | 8 / 10 / 6 / 5 | 5 / 5 / 5 / 3 | 80 / 80 / 100 / 80 | `ash_items_slice.csv` (Vorlagen Equipment_TShirt, Pants, LeatherShoes, Head), Kleidung-Kapitel 25.–27.10. | Armor von der Vorlage geerbt, nicht selbst entschieden |
| Wolle: Body / Legs / Feet / Head | 15 / 4 / 12 / 5 | 15 / 15 / 12 / 6 | 120 / 120 / 140 / 100 | slice (Vorlagen Equipment_Body, BluePants, LightLeatherBoots, Head) | Wollhose Armor 4 (Vorlage BluePants), Wollwams 15 (Vorlage Body): Wolle schützt am Körper mehr als Leder-Hose |
| Leder: Body / Legs / Feet / Shoes / Head / Hands | 15 / 12 / 12 / 6 / 5 / 8 | 10 / 10 / 10 / 6 / 5 / 4 | 200 / 200 / 200 / 160 / 180 / 160 | slice | |
| Schurke: Body / Legs / Feet / Hands / Head / HeadB / HeadMask / BodyB / FeetB | 15 / 12 / 12 / 8 / 5 / 5 / 5 / 15 / 12 | 10 / 6 / 8 / 4 / 5 / 4 / 6 / 10 / 6 | 220 / 180 / 200 / 180 / 150 / 150 / 150 / 220 / 180 | slice, Kleidung 27.10. | |
| Kette: Body / Legs / Feet / Hands / Head | 15 / 12 / 12 / 8 / 5 | 10 / 6 / 8 / 4 / 3 | 400 / 350 / 300 / 300 / 300 | slice | Armor gleich wie Leder – nur Haltbarkeit höher |
| Paladin (Platte): Body / Legs / Feet / Hands / Head | 15 / 12 / 12 / 8 / 5 | 12 / 7 / 8 / 4 / 4 | 600 / 500 / 500 / 500 / 500 | slice | Armor gleich wie Leder und Kette |
| Bürger: Body / Legs / Head | 15 / 10 / 5 | 8 / 5 / 2 | 150 / 120 / 100 | slice | |
| ESRPG-Vorlagen (Equipment_Pants 10, Head 5, Hands 5, Feet 10, Body 15, TShirt 8, MetalJacket 17, GoldJacket 18, LightLeather 8–12, DarkLeather 12–15, Rope 3–8, Hüte 4–10, MagicHat 9) | | – | 50–480 | ESRPG | Vorlagen; Banditen-Ausrüstung kommt aus `RandomizeEquipment` (ESRPG) |
| Stufen gut / meisterhaft | Armor × 1,2 / × 1,4; Insulation × 1,2 / × 1,4; Haltbarkeit × 1,5 / × 2 | `Tools/ash_tables/apply_quality.py` LEVELS | Crafting Stufe 1, 05.10. | nur für Rezepte in `ash_quality.csv` |

## 6. Spieler: Lebenspunkte, Grundwerte, Zustände

| Wert | Zahl | Quelle | gesetzt von | Bemerkung |
|---|---|---|---|---|
| MaxHealth / HealthRegeneration | 100 / 0 | `DT_AttributesPresets.csv` `Character_Player_Base` | ESRPG | Regeneration 0: Leben kommt nur über Essen/Heilung |
| MaxEnergy / EnergyRegeneration | 100 / 0 | ebd. | ESRPG | Ausdauer; Regeneration läuft in ESRPG über eigene Timer |
| Damage (Grundschaden) | 5 | ebd. | ESRPG | wird zu jedem Waffenwert addiert |
| CriticalChance / CriticalDamage | 5 % / × 1,5 | ebd. | ESRPG | Nahkampf-Krit; Bogen hat eigenen Wert je Bogen |
| Armor (Grundrüstung) | 0 | ebd. | ESRPG | |
| WoodcuttingDamage / MiningDamage | 1 / 1 | ebd. | ESRPG | |
| Charakteristik-Abhängigkeiten (Stärke → Schaden und Tragkraft, Geschick → Krit-Schaden und Rüstung, Ausdauer → Leben, Intelligenz → Holz-/Erzschaden, Glück → Krit-Chance) | je Punkt x, Werte in Spalte `Dependencies` | `DT_Attributes.csv` | ESRPG | im Slice ohne Stufenaufstieg wirkungslos; Paket 9 entscheidet |
| Ash-Zustände: Ash_Cold | kein Schaden, eigene Klasse `BP_AshStatusEffect_Cold` | `DT_StatusEffects.csv` | Überleben-Chat | |
| Ash_Freezing | 1 Schaden je Sekunde, ohne Ende | `DT_StatusEffects.csv` `Damage.ValuePerSecond` 1,0 | Überleben-Chat | Hinweis esrpg-intern: Rüstung könnte 1 auf 0 drücken – ungeprüft |
| Ash_Exhausted | MaxEnergy −30 | `DT_StatusEffects.csv` | Überleben-Chat | |
| Effect_AshSharpened (geschärfte Klinge) | +10 % Nahkampfschaden (`Damage.Melee%` 0,10) für 50 Treffer | `DT_StatusEffects.csv`, `setup_sharpen.py`, `AC_AshSharpen.HitsPerSharpen` | Werkzeug-Leiter 11.10. | Trefferzahl nur im Bauteil |
| ESRPG-Effekte: Effect_Bleeding 5/s 10 s; Effect_Beet Melee +15 (30 s); Effect_Pumpkin Melee-Widerstand 30 % (60 s); Effect_Cabbage MaxHealth +25 (60 s); Effect_MagicShield Widerstand 50 % (30 s); Effect_Healing 5 % MaxHealth/s 5 s; Corn/Beet/Pumpkin/Cabbage Leben 0,15–0,5 %/s | | `DT_StatusEffects.csv` | ESRPG | Beet/Pumpkin/Cabbage/Corn sind ESRPG-Essen, im Essen-Umzug teils gestrichen |
| Hunger / Durst / Luft bei 0 | Leben wird abgezogen (`CheckHunger/CheckThirst/CheckOxygen`) | ESRPG `BP_Character_Player` | ESRPG | Höhe und Takt nur im Blueprint, in keiner Tabelle |
| Wiederbeleben (Koop) | `ReviveHealth` (Prozent), `DownedSeconds`, `GiveUpSeconds` | `AC_AshDowned`-Standardwerte | Paket 7e 10.10. | Zahlen nur im Bauteil |
| Kein Schaden von Mitspielern | ChangeHealth-Override ignoriert Spieler-Verursacher | `add_tod_grab.mjs` | 7e | |

## 7. Haltbarkeit, Bruch, Reparatur, Stufen

| Regel | Wert | Quelle | gesetzt von | Bemerkung |
|---|---|---|---|---|
| Abzug je Nahkampf-/Werkzeug-Treffer | −1 | ESRPG `TraceDealDamage_Server` → `TryToChangeItemDurability` | ESRPG | nicht vorschaltbar (Ereignis), `AC_AshSharpen` zählt darüber die 50 Treffer |
| Abzug je Schuss (Bogen) | −1 | `add_bogen.mjs` | Bogen-Kapitel | |
| Abzug an Ausrüstung bei erlittenem Treffer | ESRPG-eigen, Höhe nicht erfasst | ESRPG `DamageTaken` | ESRPG | Lücke |
| Stufen gut / meisterhaft | Haltbarkeit × 1,5 / × 2; Wirkung (Damage, Holz, Erz, Armor, Insulation, HeatResist) × 1,2 / × 1,4; Zutaten × 1,5 / × 2 aufgerundet | `Tools/ash_tables/apply_quality.py` LEVELS, Rezeptliste `ash_quality.csv` (50 Rezepte) | Crafting Stufe 1, 05.10.; Prüfung `check_quality.py` | erzeugt die 92 `_Gut/_Meister`-Zeilen in DT_Items; Anleitung §Stufen |
| Reparatur an der Werkbank | je Zutat aufgerundet Rezept-Menge × 0,5 × fehlender Anteil | `AC_AshProfessions` › Repair Share 0,5 | Crafting Stufe 1 | Anleitung Zeile 389/803 |
| ESRPG RepairKit_Light / Advanced | stellt 0,5 (Anteil) wieder her | DT_Items `MaxDurability` 0,5 (Feld zweckentfremdet) | ESRPG | nicht im Slice |
| Pfeilbruch | 10 % Wand / 25 % Figur | `setup_arrow.py` | S7even 10.10. | |
| Hausteile: Haltbarkeit je Form (Holz) | Fundament/Rampe 2500 · Wand/Tür-/Fensterrahmen/Schrägwand 2000 · Decke/Treppe 1500 · Geländer 1200 · Dach/Tür 1000 · Fenster 600 · Boden 300; × Faktor der Form (ganz 1, halb 0,5, klein 0,25, doppelt 2) | `Tools/hausteile_plan.py` HALTBAR → `DT_BuildingObjects` `MaxDurability` | Kapitel 6, 28.10. | Prüfung `check_hausteile.py` |
| Hausteile Stroh / Stein | Stroh = Holz / 2; Stein = Holz × 2, außer Dach 2500 und Tür 1500 | `hausteile_plan.py` STEIN_HALTBAR | 28.10. | |
| ESRPG-Bauteile (Stationen, Möbel, Kisten) | 0–35000 (117 Zeilen ohne die 125 Hausteile, 24 davon Ash; Tabelle gesamt 242) | `DT_BuildingObjects.csv` | ESRPG / Stationen-Chats | kein Ash-Maßstab; Stationen `CanBeDamaged` je Zeile |
| Gegenstände beim Spawn / in der Beute | `Durability −1` = voll; Beuteliste kennt Spanne `von-bis` | `ash_loot_slice.csv` Format `Zeile:Chance:Min-Max[:Haltbarkeit von-bis]` | Paket 7b | |

## 8. Feuer-, Fall-, Ertrink-, Hungerschaden

| Art | Wert | Quelle | gesetzt von | Bemerkung |
|---|---|---|---|---|
| Lagerfeuer (BP_AshCampfire, Kugel 65 cm) | 10 je Sekunde, Takt 0,5 s, nur Spieler, Schadensart Feuer | `Tools/archiv-altes-ash/setup_ash_campfire.py` VALUES → Bauteil-Standardwerte | 03.10. (S7even: „direkt im BP vom Lagerfeuer“) | Prüfung `check_campfire_damage.py`; Feuer-Widerstand gäbe es als Kennwert (`Resistance.Fire`), nutzt niemand |
| Fallender Baum | 25 % Max-Leben | Abschnitt 3 | 16.10. | |
| Sturz des Spielers | ESRPG `CheckFallingDamage` (Höhe, Schwelle) | `BP_Character_Player`, überschrieben | ESRPG | Zahlen nur im Blueprint, nicht erfasst |
| Ertrinken | Luft wird verbraucht, bei 0 Leben abgezogen; Effekt `Effect_UnderwaterBreathing` +2,5 Luft/s | ESRPG `CheckOxygen`, `DT_StatusEffects` | ESRPG | Höhe nur im Blueprint |
| Hunger / Durst bei 0 | Leben abgezogen | ESRPG `CheckHunger/CheckThirst` | ESRPG | Höhe nur im Blueprint |
| Frieren | 1/s (Ash_Freezing) | Abschnitt 6 | | |
| Explosion / Fallen | ESRPG `Item_Bomb*`, Explosionswerte in DT_Items (Devastator 100, Granatwerfer 120) | `DT_Projectiles.csv`, DT_Items | ESRPG | nicht im Slice |

## 9. Kampf-Faktoren des Spielers (Ash-Zusatz)

Ash multipliziert den ESRPG-Grundschaden je Schlag-Rolle (`AC_AshKampf.AshSchadenFaktor`, Override `GetBaseDamage` → `AshSchadenMal`):

| Rolle | Faktor | Quelle | gesetzt von |
|---|---|---|---|
| Faust leicht L / schwer H / Lauf / Konter / Bogen-Schlag B / B4, B5 / Schuss S | 1,0 / 1,8 / 1,3 / 2,0 / 0,4 / 0,8 / 1,0 | `Tools/archiv-altes-ash/kampf_setup.py` FAKTOR → `AC_AshKampf.Faktor[]` | Kampf-Kapitel 13.–17.10., Anleitung §43 Tabelle |
| Schwert W / WH (schwer) / WLauf / WKonter | 1,0 / 2,0 / 1,3 / 1,5 | `Tools/archiv-altes-ash/schwert_kampf.py` FAKTOR | Schwert Teil 2, 23.10. |
| Schwert Aufladen | × (1 + 1,0 × Anteil), höchstens 1,5 s | `schwert_kampf.py` LADE_BONUS, LADE_MAX | 23.10. |
| Starker Schuss (Wucht) | Faktor 1,01 als Kennzeichen für Rückstoß, kein Schadensplus | `add_bogen.mjs` | Bogen Runde 3 |
| Parade | Angreifer taumelt, kein Schaden; Block fängt 100 % (ESRPG) | `add_combat.mjs` CheckBlocking | Kampf-Kapitel |
| Ausweichen | unverwundbar `DodgeIFrames` s (`bCanBeDamaged`) | `AC_AshDodge`-Standardwerte | 7c | Dauer nur im Bauteil |

## 10. Wie ESRPG rechnet (in eigenen Worten, nach esrpg-v4-doku §3.8–3.9 und esrpg-intern)

1. **Kennwerte zusammenrechnen.** `BP_AttributesComponent` addiert fünf Listen: Grundwerte des Presets (`DT_AttributesPresets`, bei Ash-Gegnern `DT_AshEnemyAttributes`), gewählte Stufen-Punkte, angelegte Ausrüstung, laufende Status-Effekte und den Gegenstand in der Schnellleiste. Jede Änderung löst `CalculateAttributes` aus; danach kommen die Abhängigkeiten aus `DT_Attributes` dazu (Stärke → Schaden usw.). Ergebnis sind unter anderem `Damage`, `Armor`, `WoodcuttingDamage`, `MiningDamage`, `AttackRange`, `CriticalChance`, `CriticalDamage`.
2. **Treffer finden.** Im Schlag-Bild steht die Marke `BP_Notify_TraceDamage`; `TraceDealDamage_Server` zieht einen Kasten vor der Figur (Länge `AttackRange`). Trifft er einen Rohstoff, zieht er `WoodcuttingDamage`/`MiningDamage` vom Leben des Rohstoffs ab (`HitTree`/`HitMine`); trifft er eine Figur, baut er `STR_DamageData` (Schaden, Art, kritisch, Block brechen, Animation unterbrechen, Zahl zeigen, Reaktion zeigen). Der Schaden kommt aus `GetBaseDamage` (Ash: × `AshSchadenFaktor`), mit ESRPG-Streuung (gemessen ±20 %, `setup_bandits.py`) und Krit-Würfel (`CriticalChance` → × `CriticalDamage`). Pro Treffer −1 Haltbarkeit am Gegenstand in der Hand.
3. **Verursacher-Seite.** `CalculatePossibleDamage` erhöht den Wert um die Bonus-Kennwerte der Schadensart (`DamageSystem.Damage.<Art>` absolut, `<Art>%` in Prozent, `Overall` immer dazu). Arten: Melee, Ranged, Fire, Explosion. Dann `ApplyAdvancedPointDamage(DamagedActor, DamageData, HitFromDirection, HitResult, EventInstigator, DamageCauser)`.
4. **Ziel-Seite.** `ApplyAdvancedPointDamage` prüft `bCanBeDamaged` (Ausweichen, Tod) und ruft `ApplyPointDamage_BPI`. `BP_Character_Base` fragt `CheckBlocking` (ESRPG: blockt und Treffer bricht den Block nicht; Ash: Parade-Kegel, Taumeln): wahr → `HitBlocked`, 100 % abgefangen; sonst `DamageTaken` → `CalculateTakenDamage` zieht Widerstände ab (`Armor` fließt als `Resistance.Overall` ein, dazu `Resistance.<Art>` und `<Art>%` aus Kleidung und Effekten) → `ChangeHealth`. Ash-Override: bei 0 Leben im Koop „am Boden“ statt Tod, Schaden von Mitspielern wird verworfen.
5. **Pfeile.** `BP_Projectile_Base` liest beim Abschuss den Schaden des Schützen (`UpdateBaseDamage`, Bogen-`Damage`), Ash multipliziert `Min/MaxDamageMultiplier` mit Spannung × Kraft × Pfeil-Faktor; Treffer am Knochen aus `CriticalBoneNames` → × `CriticalDamageMultiplier`; dann derselbe Weg wie Schritt 3 und 4.
6. **Zustandsschaden.** `BP_StatusEffect_TickDamage` zieht `Damage.ValuePerSecond` im `TickInterval` ab, ebenfalls über den Schadensweg (Widerstände wirken, ungeprüft). Hunger, Durst und Luft bei 0 ziehen Leben direkt über die Prüf-Timer der Spielerfigur ab.

Die genaue Formel für Widerstand (ob `Armor` abgezogen oder prozentual gerechnet wird) steht nicht in der Doku; nur im Blueprint `BP_DamageSystemComponent` nachlesbar. Für Kapitel 8 muss sie im Editor einmal gemessen werden (Treffer 20 gegen Armor 0 / 10 / 50).

## 11. Widersprüche und Lücken

**Widersprüche (doppelte oder unstimmige Werte)**
1. **Erledigt 02.11.: Drei Kleidungsstücke mit Haltbarkeit unter 2** (`Ash_Cloth_Rogue_HeadB`, `Ash_Cloth_Rogue_BodyB`, `Ash_Cloth_Civil_Body`). Ursache war ein Komma in der Beschreibung ohne Anführungszeichen in `ash_items_slice.csv`: Alle Spalten danach rutschten um eins, auch der Kälteschutz fehlte. Jetzt 150 / 220 / 150, Gewicht 0,4 / 1,6 / 1,0, Kälteschutz 4 / 10 / 8.
2. **Rüstung unterscheidet die Stoffe nicht:** Leder, Schurke, Kette und Paladin haben alle Armor 15 / 12 / 12 / 8 / 5 (Body/Legs/Feet/Hands/Head), weil alle dieselben ESRPG-Vorlagen erben; nur Haltbarkeit und Kälteschutz steigen. Plattenharnisch schützt so viel wie ein Lederwams. Die Wollhose (Vorlage BluePants) hat Armor 4, die Leinenhose 10.
3. **Zwei Wölfe mit zwei Wertesätzen:** `BP_AshWolf` (Paket 7d) 80 Leben, Biss 20; `BP_AshAnimal_WolfEinzel` (Tier-Kapitel 30.10.) 120 Leben, Biss 25. Beide liegen in `DT_AshEnemyAttributes`.
4. **Baum-Leben aus zwei Skripten:** `create_resources.py`/`add_brushify_trees.py` setzen 100/150 fest, `baum_setup.py werte` rechnet Hiebe × Steinbeil-Holzschaden (75/150/225). Welcher Wert gerade im Blueprint steht, hängt davon ab, welches Skript zuletzt lief.
5. **Kopftreffer doppelt definiert:** ESRPG `CriticalDamageMultiplier` am Geschoss (Prüfung erwartet × 2) und `CriticalDamage` je Bogen in DT_Items (2,5 / 2,5 / 3,5). Ob der Bogenwert überhaupt gelesen wird, ist nicht belegt.
6. **Pfeiltempo:** `ash_boegen.csv` 7000, Gedächtnis/Anleitung §47 nennt 5500 in `AC_AshBogen.BogenTempo`.
7. **Beute-Waffen stärker als die Ash-Leiter:** ESRPG RoughIronSword 45, ElegantCutlass 50, Metal_Hammer 52 gegen Ahnenklinge 31 und Stahlschwert 23. Wer eine ESRPG-Beutewaffe findet, überspringt die Leiter.
8. **Banditen-Schwellen doppelt:** Flucht 0,25 als Standardwert (`FleeBelowHealth`), Wehrlos-Schwelle 0,25 fest im DSL-Code von `add_bandit.mjs`.
9. **Ash_Knife ohne Attribute in der Slice-Tabelle:** `equip_attrs` leer, die Werte (5/5/2,5) kommen nur über die Vorlage Tool_SharpStone; die Kupfer-/Eisen-/Stahlmesser tragen nur `Damage`, Holz/Erz erben sie still.

**Werte nur im Blueprint oder Skript (ohne Tabelle)**
- Baum-Leben, Stück-Leben, Fall-Anteil (`baum_setup.py` → Baum-BPs); Stein/Erz 120 (`add_stone_mines.py`, `create_resources.py`).
- Tier-Leben und Biss (`create_tiere.py` Kopf-Tabelle; Leben landet in `DT_AshEnemyAttributes`, Biss nur am Bauteil).
- Wolf-Biss, Reichweite, Takt (`create_wolf.py`); Banditen-Ansturm 30 (`setup_bandits.py` → `AC_AshBandit`).
- Kampf-Faktoren Faust und Schwert (`kampf_setup.py`, `schwert_kampf.py` → `AC_AshKampf`-Arrays).
- Pfeil-Faktoren, Bruch, Steckzeit (`setup_arrow.py` → Pfeil-BP); Spannzeit, Kraft, Tempo (`ash_boegen.csv` ist zwar eine Tabelle, aber eine eigene).
- Lagerfeuer 10/s (`setup_ash_campfire.py` → BP_AshCampfire).
- Geschärft 50 Treffer (`AC_AshSharpen`), Ausweich-Unverwundbarkeit (`AC_AshDodge`), Wiederbeleben (`AC_AshDowned`).
- ESRPG-eigene Zahlen ohne jede Ash-Quelle: Schadens-Streuung, Widerstandsformel, Sturzschaden, Ertrinken, Hunger/Durst-Abzug, Haltbarkeitsabzug an getroffener Ausrüstung, Kopftreffer-Faktor 2.

**Werte in Tabellen, aber ohne Entscheidung von S7even**
- Alle ESRPG-Grundwerte (Waffen, Werkzeuge, Vorlagen-Rüstung, Presets 100 Leben / Damage 5 / Krit 5 %).
- Die Ash-Kleidung erbt Armor nur von der Vorlage.

**Nicht erfasst (gehört nicht zu Schaden):** Ausdauer-Kosten je Schlag (`AC_AshKampf.Ausdauer[]`), Tragkraft, Hunger-/Durst-Takt, Essens-Werte. Ausdauer kommt in Kapitel 7.
