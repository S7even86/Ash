# Entwurf: Schaden – alle Werte an einer Stelle (Kapitel 8)

Stand 02.11.2026, Vorbereitung ohne Editor (Koordinator-Hilfsagent). Bestandsaufnahme: [reference/schaden-werte.md](../../reference/schaden-werte.md).

## Ziel

Jeder Schadens-, Rüstungs- und Haltbarkeitswert in Ash steht genau einmal, in einer Tabelle, die S7even lesen und ändern kann. Ein Skript schreibt die Tabelle in die ESRPG-DataTables und die Blueprint-Standardwerte, ein Prüfskript meldet jede Abweichung zwischen Tabelle und Spiel. Danach lässt sich die Balance (wie viele Hiebe ein Bandit aushält, wie viel ein Wolf beißt, wie lange ein Beil hält) an einem Ort abstimmen, ohne Blueprints zu öffnen.

Heute sind die Werte auf drei Tabellen (`DT_Items` über `ash_items_slice.csv` und `ash_weapons.csv`, `DT_AshEnemyAttributes` über `setup_bandits.py`, `DT_BuildingObjects` über `hausteile_plan.py`), zwölf Erzeuger-Skripte und ein gutes Dutzend Blueprint-Standardwerte verteilt (Liste in schaden-werte.md §11). Neun Widersprüche sind bekannt, darunter drei Kleidungsstücke, die nach zwei Treffern zerfallen, und Rüstung, die den Stoff nicht unterscheidet.

## Vorgaben von S7even

- Roadmap Kapitel 8 heißt „Kapitel Schaden (alle Werte an einer Stelle)“ (Entscheidung 0010, Kapitel-Reihenfolge). Mehr Vorgaben gibt es noch nicht; die Fragen unten holen sie ein.
- Frühere Entscheidungen, die bleiben: Kampfaxt mehr Schaden als das Schwert, Holzschaden wie das Eisenbeil, kein Erzschaden (10.10.); Banditen nach dem Handtest 04.10. („ohne Rüstung zu hart“) auf 90 / 70 / 180 Leben und Treffer ≈ 18 / 25; Pfeilbruch 10 % Wand / 25 % Figur (10.10.); Stufen gut/meisterhaft × 1,2 / × 1,4 Wirkung, × 1,5 / × 2 Haltbarkeit (Crafting Stufe 1); Bäume in Steinbeil-Hieben gezählt (5 / 10 / 15, 16.10.).
- Regeln aus CLAUDE.md: keine CSV-Dateien in `Ash/Content`; Werte über `Tools/ash_tables`; Testkarte `L_AshTests_V2` zieht mit (Prüfpunkte für Schaden gibt es schon: Testpuppe, Banditen-Hof, Rohstoff-Hof, Lagerfeuer).

## Lösung

### 1. Eine Quelle: `Tools/ash_tables/ash_schaden.csv`

Eine CSV mit den Spalten `bereich,ziel,wert,zahl,bemerkung`. `bereich` ist das Fach (waffe, bogen, pfeil, werkzeug, rohstoff, gegner, tier, kleidung, spieler, zustand, feuer, bau, stufe), `ziel` die Zeile oder Klasse (`Weapon_Sword_Steel`, `Ash_Bandit`, `BP_AshCampfire`, `BP_AshTree_*`), `wert` der Kennwert (`Damage`, `Armor`, `MaxDurability`, `BiteDamage`, `FireDamagePerSecond`, `HiebeJung` …). Beispiele:

```
waffe,Weapon_Sword_Steel,Damage,23,Stahlschwert
waffe,Weapon_Sword_Steel,MaxDurability,150,
gegner,Ash_Bandit,MaxHealth,90,Handtest 04.10.
tier,WolfEinzel,BiteDamage,25,
rohstoff,BP_AshTree_*,HiebeJung,5,× Holzschaden Steinbeil
feuer,BP_AshCampfire,FireDamagePerSecond,10,
stufe,_Gut,WirkungFaktor,1.2,
```

Gegenstände bleiben in `ash_items_slice.csv` (Name, Bild, Gewicht, Vorlage) – nur die Schadens- und Haltbarkeitsspalten ziehen nach `ash_schaden.csv` um und werden dort geführt; `ash_weapons.csv` (zwei Zeilen) geht ganz darin auf. Das ist die einzige Umstellung an bestehenden Tabellen. Die `_Gut`/`_Meister`-Zeilen bleiben abgeleitet (Regel in der Tabelle, nicht 92 Zeilen).

Keine zweite Tabelle für ESRPG-Grundwerte: Werte, die Ash nicht entscheidet (ESRPG-Schusswaffen, Explosionen, Vorlagen-Rüstung ohne Rezept), bleiben wo sie sind und werden vom Prüfskript nur als „nicht von Ash geführt“ gelistet. So bleibt die Tabelle auf die rund 200 Werte beschränkt, die im Slice vorkommen.

### 2. Schreib-Skript `Tools/ash_tables/apply_schaden.py`

Liest `ash_schaden.csv` und schreibt je `bereich`:
- waffe, bogen, werkzeug, kleidung, pfeil-Gegenstand → `DT_Items` (`EquipmentAttributes`, `MaxDurability`) über den vorhandenen Tabellen-Weg (`ash_tables/`-Import wie heute `ash_items_slice.csv`), danach `apply_quality.py` für die Stufen;
- gegner, tier (Leben, Grundschaden) → `DT_AshEnemyAttributes`;
- spieler → `DT_AttributesPresets` `Character_Player_Base` (nur, wenn Frage 2 das erlaubt);
- zustand → `DT_StatusEffects`;
- bau → `DT_BuildingObjects` über `hausteile_plan.py HALTBAR` (das Wörterbuch liest künftig die CSV);
- rohstoff, tier-Biss, feuer, pfeil-Faktor, kampf-Faktor → Blueprint-Standardwerte über `set_editor_property` am CDO, wie es `baum_setup.py werte`, `create_wolf.py`, `setup_ash_campfire.py`, `setup_arrow.py`, `kampf_setup.py werte` heute schon tun. Diese Skripte lesen ihre Zahlen künftig aus der CSV statt aus eigenen Wörterbüchern (chirurgisch: nur das Wörterbuch wird ersetzt, der Rest bleibt).

Ein Lauf, Ausgabe je Zeile „geschrieben / unverändert“, danach speichern. Läuft im Editor ohne Play.

### 3. Prüf-Skript `Tools/check_schaden.py`

Ohne Play: liest dieselbe CSV, holt jeden Wert aus Tabelle oder CDO und meldet Abweichungen (Exit 4, wie `run_check.sh` es kennt). Zusätzlich zwei Plausibilitäts-Regeln, die die bekannten Fehler verhindern: Haltbarkeit eines Gegenstands unter 10 ist ein Fehler (fängt die Gewicht/Haltbarkeit-Vertauschung), und jede Zeile in `ash_items_slice.csv` mit Vorlage, die Schaden oder Rüstung hat, braucht eine Zeile in `ash_schaden.csv` (fängt stilles Erben).

Mit Play, als Ergänzung zu `check_trainingdummy.py`: eine Messreihe an der Testpuppe (Faust, Holzschwert, Stahlschwert, Bogen voll gespannt) und gegen einen Banditen mit 0 / Leder / Platte, die die ESRPG-Widerstandsformel einmal festhält. Das Ergebnis kommt als Absatz in `schaden-werte.md` §10.

### 4. Reihenfolge beim Bau

1. Widersprüche beheben, die keine Entscheidung brauchen: drei Kleidungsstücke (Haltbarkeit 150 / 220 / 150), Baum-Leben nur noch aus `baum_setup.py`, Flucht-/Wehrlos-Schwelle einmal als Standardwert.
2. `ash_schaden.csv` aus dem Bestand erzeugen (Skript liest DT_Items, DT_AshEnemyAttributes, die Erzeuger-Wörterbücher) – keine Zahl wird dabei geändert.
3. `apply_schaden.py` und `check_schaden.py`; Prüfung muss ohne Änderung grün sein.
4. Erst dann die Werte nach den Antworten unten abstimmen (Rüstung je Stoff, Wölfe, Beute-Waffen), Testkarte: Prüfpunkt „Schaden“ am Banditen-Hof mit Schild (Treffer-Erwartung je Waffe).
5. Handtest-Seite mit Urteils-Knöpfen (Regel „Handtests interaktiv“).

Geschätzter Aufwand: Schritt 1 eine Stunde, Schritte 2 und 3 vier bis sechs Stunden (zwölf Quellen, Tabellen-Import ist vorhanden), Schritt 4 je nach Antworten zwei bis vier Stunden, Messreihe und Handtest zwei Stunden. Zusammen 9 bis 13 Stunden, ein Bau-Chat mit zwei Abenden.

### 5. Ergänzungen aus Crimson Desert (12.11., Vorschläge)

Aus `docs/reference/fremde-spiele-analyse.md` §3.2a, abgeglichen mit dem Balance-Bericht vom 11.11. (`docs/analysis/2026-11-11-balance-check-kampf.md`). Noch nicht von S7even entschieden.

1. **Rüstung als Prozent-Abzug auf eingehenden Schaden.** Löst „Leder = Kette = Platte“ (Befund 3) und stützt Option (a) bei Frage 1.
2. **Krit als zwei Zeilen:** `spieler,*,KritChance` und `spieler,*,KritMultiplikator` (heute 5 % × 1,5 in der Vorlage). Nichts neu bauen, nur führen. Stützt Option (a) bei Frage 2.
3. **Material-Bonus allgemein:** Bereich `waffe` bekommt je Zielmaterial einen Faktor (Axt gegen Holz, Hacke gegen Stein). Damit lässt sich Befund 1 lösen: Kampfschaden der Axt senken, Holzbonus behalten.
4. **Schadenszahlen nur zum Testen** an der Testpuppe (`check_trainingdummy.py`), nie im Spiel. Passt zu „Lebensbalken und Schadenszahlen“ unten (Paket 14).
5. **Benannter Ablehnungsgrund:** Wird Schaden verworfen, schreibt das Spiel eine Log-Zeile mit Grund (Ziel nicht schadbar, eigener Treffer, Rüstung 100 %). Hilft im Koop bei der Fehlersuche.
6. **Erst prüfen, ob nur der Host rechnet.** Ob die ESRPG-Vorlage Schaden nur auf dem Server berechnet, ist nicht geprüft. Gehört zur Messreihe in Abschnitt 3.

Nicht hier, sondern im Schwert-Kapitel: Super-Rüstung bei schwerer Kombo und Aufladen, Treffer nur im Animations-Fenster.

### 6. Ergänzungen aus der ReaAnalyse (15.11., Vorschläge)

Aus der [Einplanung](../../analysis/2026-11-15-reaanalyse-einplanung.md), Punkte 2 bis 6 und 14: Werkzeugschaden je Stoff, Anfälligkeit des Ziels je Schadensart, Rüstungs-Durchschlag, Spalten `gruppe` und `stufe` je Gegner, Todesursache im Schadensweg, Krit in zwei Werten (genauer ansehen). Noch nicht von S7even entschieden.

### 7. Entschieden am 15.11. (Werte-Formeln)

Die Vorschläge aus §5 und §6 sowie offene Frage 1 (Rüstung je Stoff: Minderung in %, Leinen 10 bis Platte 55 %) und Frage 2 (Spieler-Grundwerte als Zeilen `spieler,*`) sind im [Entwurf Werte-Formeln](2026-11-15-werte-formeln-design.md) entschieden. Dieses Kapitel baut dazu `AC_AshVorteile` und übernimmt die Parameter aus `Tools/ash_tables/formeln_pruefung.py`.

## Was nicht dazugehört

- Ausdauer-Kosten je Schlag und Haltung „müde“ (Kapitel 7).
- Neue Schadensarten (Kälte als eigener Typ, Gift) und Feuer-/Giftpfeile (Bogen Runde 4, Paket 9).
- Fertigkeiten und Stufen-Punkte (Paket 9); die ESRPG-Abhängigkeiten in `DT_Attributes` bleiben unangetastet.
- Rüstungs-Modelle, Kleidung am MetaHuman (Kapitel 13) – hier nur die Zahlen.
- Stein-Fehler (Kapitel 3) und die Leben-Werte der ESRPG-Tiere, die noch nicht auf `BP_AshAnimal_*` umgezogen sind.
- Lebensbalken und Schadenszahlen im Ash-Stil (Paket 14).

## Offene Fragen

1. **Wie soll Rüstung je Stoff gestaffelt sein?** Heute Leder = Kette = Platte. (a) Eine Staffel über den ganzen Körper: Leinen 10 %, Wolle 15 %, Leder 25 %, Schurke 25 %, Kette 40 %, Platte 55 % Schadensminderung, umgerechnet auf Armor-Punkte, sobald die Formel gemessen ist. (b) Nur Haltbarkeit und Kälteschutz unterscheiden, Rüstung bleibt gleich (Kampf bleibt wie im Handtest). (c) Platte und Kette schützen stark, kosten aber Ausdauer oder Tempo (gehört dann mit Kapitel 7 zusammen).
2. **Dürfen ESRPG-Grundwerte des Spielers in die Tabelle?** Leben 100, Grundschaden 5, Krit 5 % × 1,5, Regeneration 0. (a) Ja, als Zeilen `spieler,*` – dann ist alles an einer Stelle, und `Character_Player_Base` wird von Ash geschrieben. (b) Nein, die ESRPG-Vorlage bleibt eingefroren (Entscheidung 0009) und die Tabelle führt nur Ash-Werte.
3. **Welcher Wolf bleibt?** (a) `BP_AshWolf` aus Paket 7d (80 Leben, Biss 20, Rudel-Revier) ist der Wolf, `WolfEinzel` aus dem Tier-Kapitel fällt weg. (b) Der Tier-Wolf (120 / 25) ersetzt ihn, das Revier zieht auf die Tier-Klasse um. (c) Beide bleiben als zwei Arten (Einzelwolf stärker, Rudelwolf schwächer).
4. **Was passiert mit den ESRPG-Beutewaffen über der Ash-Leiter?** RoughIronSword 45, ElegantCutlass 50, Metal_Hammer 52 gegen Ahnenklinge 31. (a) Aus den Beutelisten und Rezepten streichen, im Slice gibt es nur die Ash-Leiter. (b) Werte auf die Ash-Leiter drücken (Beutewaffe höchstens Stahlschwert-Niveau 23–25). (c) Lassen, sie sind selten genug.
