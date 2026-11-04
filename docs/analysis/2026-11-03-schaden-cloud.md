# Kapitel 8 Schaden – Teil ohne Editor (Cloud-Sitzung 03.11.)

Abzweigung `cloud-schaden` (von `cloud-text`). Grundlage: Entwurf [2026-11-02-schaden-eine-stelle-design.md](../superpowers/specs/2026-11-02-schaden-eine-stelle-design.md), Bestandsaufnahme [schaden-werte.md](../reference/schaden-werte.md). Nichts davon ist im Editor gelaufen. Alle Aussagen über den Spielstand beruhen auf den Tabellen-Exporten in `Tools/ash_tables/DT_*.csv`, wie sie auf `cloud-text` liegen (**Annahme A1:** Die Exporte entsprechen dem Stand im Editor).

## Gebaut

| Commit | Inhalt |
|---|---|
| `c305f62eb` | `Tools/ash_tables/ash_schaden.csv` aus dem Bestand, keine Zahl geändert (367 Zeilen) |
| `ff406985f` | Antworten auf die vier Fragen eingetragen, alte Werte stehen in `bemerkung` (381 Zeilen); `ash_recipe_info.csv`, neue Datei `ash_schaden_streichen.csv` |
| `ebba82182` | `apply_schaden.py`, Lesehilfe `schaden_csv.py`, Erzeuger-Skripte und `apply_slice.py` lesen die CSV |
| `673ef586f` | `Tools/check_schaden.py` |

**Die Tabelle.** Spalten `bereich,ziel,wert,zahl,bemerkung`, Bereiche: waffe, bogen, werkzeug, kleidung, pfeil, rohstoff, gegner, tier, feuer, kampf, spieler, zustand, bau, stufe. Quellen: `DT_Items` (Slice-Zeilen und die ESRPG-Zeilen, die Ash nutzt oder per Rezept anbietet), `ash_weapons.csv`, `DT_AttributesPresets`, `DT_StatusEffects` und die Zahlen-Wörterbücher von `setup_bandits`, `create_wolf`, `create_tiere`, `setup_arrow`, `baum_setup`, `add_stone_mines`, `create_resources`, `setup_ash_campfire`, `kampf_setup`, `schwert_kampf`, `setup_sharpen`, `hausteile_plan` und `apply_quality`. Geerbte Vorlagen-Werte (Messer-Holz/Erz, Kleidungs-Rüstung) stehen jetzt ausdrücklich da. Damit ist Widerspruch 9 (Messer ohne eigene Werte) erledigt.

**Steuerzeilen** (Ziel beginnt mit `_`): `kleidung,_Formel,ArmorJeProzent` / `Gemessen`, `_Teil_<Körperteil>,Gewicht`, `_Stoff_<Stoff>,SchutzProzent`, `stufe,_Gut/_Meister`.

**Schreib-Skript `apply_schaden.py`** (Editor, kein Play, `--dry` möglich). Es schreibt:
- `DT_Items`: die einzelnen Zellen `EquipmentAttributes` und `MaxDurability`, auch an vorhandenen `_Gut`/`_Meister`-Zeilen. Die Rundung entspricht `apply_quality.py`, `CriticalDamage` wird nicht hochgerechnet. Es kopiert keine ganzen Zeilen, Modell und Symbol bleiben also.
- `DT_AttributesPresets` (`Character_Player_Base`), `DT_StatusEffects` und `DT_BuildingObjects` (Hausteile über `haltbarkeit()`).
- `DT_AshEnemyAttributes`: Alle übrigen Zeilen bleiben, das wird nachgeprüft.
- Standardwerte von `AC_AshWolf`, `AC_AshBandit`, `BP_AshCampfire`, `BP_AshArrowProjectile`, `BP_AshMine_Stone_*` und `BP_AshMine_Copper`.

Das Skript gibt je Wert „geschrieben“ oder „unverändert“ aus, sichert geänderte Zeilen nach `backup/` und bricht bei ungespeicherten Tabellen ab. Bäume, Kampf-Faktoren, Tier-Biss und Schärfen setzt es nicht selbst. Am Ende nennt es die Erzeuger-Skripte, die diese Werte setzen.

**Erzeuger-Skripte.** Nur die Zahlen-Wörterbücher wurden ersetzt, jeweils durch eine `exec`-Zeile für `schaden_csv.py` und einen Lese-Ausdruck. Ohne Editor ist geprüft: Jeder Ausdruck liefert genau das alte Wörterbuch (Hiebe, Faust- und Schwert-Faktoren, Pfeil-Faktoren, Banditen-Zeilen, Hausteile, Stein-Ausnahmen, `TIERE` vollständig). Alle geänderten Dateien lassen sich kompilieren.

**`apply_slice.py`** (Entwurf §1): Die Werte aus `ash_schaden.csv` gewinnen jetzt in `item_row`. Die Schadens- und Haltbarkeitszellen in `ash_items_slice.csv` (71 Zellen) und die Kampfaxt-Zahlen in `ash_weapons.csv` sind geleert, es gibt keine zweite Quelle mehr. Eine Simulation von `item_row` mit dem `DT_Items`-Export ergibt für alle Slice-Zeilen dieselben Werte wie vorher. Das gilt, solange `Gemessen` = 0 ist.

**Prüf-Skript `check_schaden.py`.** Der Teil ohne Editor ist gelaufen und **grün**: 381 Zeilen, 87 Gegenstände, 0 Fehler, Exit 0. Er prüft:
- Format und doppelte Schlüssel
- Haltbarkeit unter 10
- stilles Erben, sowohl aus Slice-Vorlagen als auch aus Stufen-Rezepten (`ash_quality.csv`)
- keine zweite Quelle
- die Staffel je Stoff
- die Stufen-Zeilen
- die Wehrlos-Schwelle im DSL

Gegenprobe mit sechs eingebauten Fehlern: Alle sechs wurden gemeldet, Exit 4. Den Editor-Teil gibt es nur geschrieben, ausgeführt ist er nicht.

## Entscheidungen

**Geänderte Zahlen (alt → neu)**

Rüstung je Stoff (Frage 1a). Die Staffel gilt für den ganzen Satz eines Stoffs und wird nach 15/12/12/8/5 auf Körper/Beine/Füße/Hände/Kopf verteilt. Fehlt einem Stoff ein Teil, verteilt sich der Wert auf die vorhandenen Teile.

| Stoff (Satz) | Körper | Beine | Füße | Hände | Kopf |
|---|---|---|---|---|---|
| Leinen 10 % | 8 → 3 | 10 → 3 | 6 → 3 | – | 5 → 1 |
| Wolle 15 % | 15 → 5 | 4 → 4 | 12 → 4 | – | 5 → 2 |
| Leder 25 % | 15 → 7 | 12 → 6 | 12 → 6 (Schuhe 6 → 6) | 8 → 4 | 5 → 2 |
| Schurke 25 % (auch B-Teile, Maske) | 15 → 7 | 12 → 6 | 12 → 6 | 8 → 4 | 5 → 2 |
| Kette 40 % | 15 → 12 | 12 → 9 | 12 → 9 | 8 → 6 | 5 → 4 |
| Platte 55 % | 15 → 16 | 12 → 13 | 12 → 13 | 8 → 8 | 5 → 5 |
| Bürger 15 % | 15 → 7 | 10 → 6 | – | – | 5 → 2 |

- **Annahme A2:** 1 Armor-Punkt entspricht 1 % weniger Schaden, und die Teile addieren sich. Die Widerstandsformel ist nicht gemessen. Deshalb steht `kleidung,_Formel,Gemessen,0`, und solange das so ist, schreiben `apply_schaden.py` und `apply_slice.py` die Kleidungs-Rüstung **nicht**: Im Spiel bleibt die alte Rüstung, bis gemessen ist.
- **Annahme A3:** Bürgerkleidung zählt als Wolle (15 %). Bürger kam in der Staffel nicht vor, die Jacke ist laut Text eine Wolljacke.
- `_Gut`/`_Meister` rechnen weiter × 1,2 / × 1,4 aus den neuen Werten. Leinenhemd gut: 9,6 → 3,6.

Rezepte (Frage 4a, `ash_recipe_info.csv`). Diese zwölf Rezepte stehen jetzt auf Raus: Metallhammer, Metallstangenwaffe, grobes Eisenschwert und elegantes Entermesser, jeweils einfach, gut und meisterhaft.
- Vorher einfach: `Schmieden,3–4,Beruf,30.0,Workbench`
- Vorher gut: `Schmieden,4–5,Beruf,45.0`
- Vorher meisterhaft: `Schmieden,0,Fund,60.0`
- Jetzt: `,0,Raus,0.0,` (wie die übrigen gestrichenen Rezepte)

Die Rezept- und Gegenstandszeilen bleiben, die Schadenswerte auch (ESRPG).

Beute (Frage 4a, `ash_schaden_streichen.csv`): Das grobe Eisenschwert verschwindet aus den ESRPG-Listen `Human_Weapons` und `Human_Weapons_Melee`. Die drei anderen Waffen stehen laut Export in keiner Beuteliste.

**Ohne geänderte Zahl**
- Frage 2a: Die Spieler-Grundwerte stehen als `spieler,Character_Player_Base,*` in der Tabelle, `apply_schaden.py` schreibt sie: Leben 100, Regeneration 0, Grundschaden 5, Krit 5 % × 1,5, Rüstung 0, Holz und Erz je 1.
- Frage 3a: Der Wolf ist `Ash_Wolf` mit 80 Leben und Biss 20. `WolfEinzel` (120/25) ist als „ENTFÄLLT“ markiert, die Werte bleiben, bis die Klasse im Editor entfernt ist.
- Widerspruch 1 (drei Kleidungsstücke) war schon am 02.11. behoben. Die Exporte zeigen 150/220/150.
- Widerspruch 4 (Baum-Leben): `create_resources.py` und `add_brushify_trees.py` schreiben kein Baum-Leben mehr, das tut nur noch `baum_setup.py werte`. **Annahme A4:** Neue Baum-Klassen laufen ohnehin danach durch `baum_setup.py werte`. Das sagt die Anleitung so.
- Widerspruch 8 (Wehrlos-Schwelle): Sie steht als `gegner,AC_AshBandit,WehrlosBelowHealth,0.25` in der Tabelle. Die Zahl bleibt fest im DSL, `check_schaden.py` vergleicht beide. Auf `FleeBelowHealth` umzustellen hätte das Verhalten geändert: Das DSL setzt `FleeBelowHealth` im Spiel um (`add_bandit.mjs` Zeile 276).
- Kampfaxt: Die Werte 24/25/0 stehen jetzt in `ash_schaden.csv`, die Zeile in `ash_weapons.csv` behält nur noch Notiz und Kennzeichen.

## Gelernt
- Die Stufen-Rundung von `apply_quality.py` gilt nur für Damage, Holz, Erz und Armor (und Kälte/Hitze). `CriticalDamage` bleibt in `_Gut`/`_Meister` gleich. Der erste Entwurf von `apply_schaden.py` hätte die Bogen-Krits hochgerechnet. Der Trockenlauf gegen den Export hat das gefunden.
- Die ESRPG-Rezepte über der Leiter stehen in keiner Stationsliste. Sie kommen über `ash_recipe_info.csv` (Beruf, Fund). Streichen heißt deshalb Unlock „Raus“, nicht die Liste ändern.

## Fehler
- **Gefunden und behoben (Nachtrag 03.11.):** `setup_bandits.py` füllte `DT_AshEnemyAttributes` mit `fill_data_table_from_json_string` nur aus seinen fünf Zeilen. Ein erneuter Lauf hätte alle Tier-Zeilen `Ash_<Tier>` von `create_tiere.py` gelöscht. Jetzt schreibt das Skript die übrigen Zeilen unverändert mit. Aus dem Code gelesen, im Editor nicht geprüft.
- Eigener Fehler, vor dem Commit behoben: der Krit-Faktor in den Stufen (siehe Gelernt).

## Offen (im Editor, in dieser Reihenfolge)
1. `cloud-schaden` lokal in `phase0-fundament` übernehmen.
2. `apply_recipe_info.py` und `apply_crafting_lists.py` ausführen, wegen der zwölf Raus-Rezepte. Dann `apply_streichen.py ash_schaden_streichen.csv`.
3. `apply_schaden.py --dry`. Erwartet sind 0 „geschrieben“. Weicht etwas ab, stimmt Annahme A1 nicht: erst klären, dann ohne `--dry` laufen lassen.
4. `Tools/run_check.sh Tools/check_schaden.py ASH-SCHADENCHECK`, Editor-Teil. Der ist nie gelaufen: Pfade, Bauteil-Namen (`AshWolf`, `AshSharpen`) und der Trockenlauf-Aufruf sind ungeprüft.
5. **Messreihe** Widerstandsformel: Treffer 20 gegen Armor 0 / 10 / 50, dazu die Testpuppe mit Faust, Holzschwert, Stahlschwert und voll gespanntem Bogen, und ein Bandit ohne Rüstung, mit Leder und mit Platte.
   - Ergebnis nach `schaden-werte.md` §10.
   - Dann `ArmorJeProzent` setzen und die Armor-Zeilen mit `python Tools/ash_tables/schaden_staffel.py` neu rechnen (alter Wert landet in `bemerkung`; die Prüfung meldet jede Staffel, die nicht passt).
   - `Gemessen` = 1 setzen, `apply_schaden.py` laufen lassen, prüfen.
6. Widersprüche 5 und 6 nachmessen: Gilt der Krit-Faktor des Bogens oder × 2 am Geschoss? Ist das Pfeiltempo 7000 oder 5500?
7. `BP_AshAnimal_WolfEinzel` aus Herden, Spawns und der Testkarte nehmen (Frage 3a). Danach die Zeile in der CSV streichen.
8. Testkarte `L_AshTests_V2`: Prüfpunkt „Schaden“ am Banditen-Hof mit Schild (Treffer-Erwartung je Waffe). Die gestrichenen Fundwaffen von Tischen und aus Kisten nehmen, falls sie dort liegen.
9. Handtest: Liste steht in [2026-11-03-schaden-handtest.md](../tests/2026-11-03-schaden-handtest.md); Seite mit Urteils-Knöpfen und Kontrollbild im Editor bauen.
10. Fragen an S7even:
    - Wie viel Rüstung bekommen die ESRPG-Kleider mit Rezept (Seil, Holzhut, Eisenjacke 17, Eisenhut)? Sie stehen nicht in der Staffel, die Eisenjacke liegt über dem Plattenharnisch.
11. Bogenwerte (Erinnerung in STAND „Kapitel Schaden“, S7even 21.10.): Spannzeit, Kraft und Tempo stehen weiter in `ash_boegen.csv` und `AC_AshBogen`, nicht in `ash_schaden.csv`. Ob sie an die Bogen-Blueprints wandern, ist noch zu entscheiden.

## Für STAND.md und ROADMAP (lokal eintragen)

Die Cloud-Sitzung durfte `docs/STAND.md`, `docs/ROADMAP.md` und das Gedächtnis nicht ändern. Diese Zeilen trägt der lokale Chat ein.

- **STAND, unter „Kapitel 8 Schaden“ ergänzen:** Teil ohne Editor fertig (Cloud 03.–04.11., Abzweigung `cloud-schaden`): `ash_schaden.csv` (381 Zeilen), `apply_schaden.py`, `check_schaden.py` (CSV-Teil grün), Erzeuger lesen die CSV, Rüstungs-Staffel eingetragen, aber gesperrt bis zur Messung, Fundwaffen auf Raus, `setup_bandits.py` löscht keine Tier-Zeilen mehr. → [Bericht](analysis/2026-11-03-schaden-cloud.md), [Handtest](tests/2026-11-03-schaden-handtest.md).
- **STAND, „Nächste Schritte“:** im Editor die Schritte aus dem Bericht abarbeiten (Offen 1–9).
- **STAND, „Wartet auf S7even“:** Rüstung der ESRPG-Rezeptkleider (Seil, Holzhut, Eisenjacke, Eisenhut); Bogenwerte an die Bogen-Blueprints?
- **ROADMAP, Kapitel 8:** Stand „Vorbereitung ohne Editor fertig, Bau im Editor offen“, Handtest offen.
