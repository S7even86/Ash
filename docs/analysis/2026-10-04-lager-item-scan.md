# Lager-Scan: brauchbare Items und Props in den geprüften Packs (04.10.2026)

Auftrag S7even: die schwarz markierten (= geprüften) Lager-Ordner nach brauchbaren Items durchsuchen. Grundlage sind Datei- und Ordnernamen (3 Such-Agenten, nur gelesen). Optik, Polycount und Stil sind **nicht** im Editor geprüft.

Geprüfte Ordner: DarkFantasyPack_01, Dungeon, FantasyBundle, LakeTown, MAEOakForest, MedievalVillage (Rossi), Medieval_Environment, QuadrapedCreatures, ROG_Modular_Armor, Watermills, Windmills, UltimateFarming.

## Nach Bedarf im Slice

| Bedarf | Beste Funde (Pack) | Hinweis |
|---|---|---|
| **Schwert** | `SM_Sword_01–03` (DarkFantasyPack_01, 4K); Backsword, Falchion, Messer, Claymore, Zweihänder (Dungeon, je 4 MI: Default/Dirty/Bloody/Tint) | Ein Look für alle Slice-Schwerter wählen; Dungeon-Varianten als Loot-Stufen |
| **Speer** | `SM_Spear` (Dungeon) | einziger Speer |
| Axt, Bogen | – | fehlt (Spec: Free Fantasy Weapon Sample Pack, MGE, Third Person Archery) |
| Schild (P1) | `SM_Shield_01/02` (DarkFantasyPack_01) | nicht im Slice |
| Werkzeug | `SM_Pitchfork` (Windmills), Eimer (Rossi, Watermills, LakeTown) | Spitzhacke, Beil, Messer, Hammer, Sichel, Angel fehlen |
| **Fackel/Licht** | `BP_Torch` + `NS_Torch` (LakeTown), `SM_Torch_01/02` + `SM_Fire_holder_001` (Rossi), `SM_Torch` + Kerzen (Dungeon), Laternen (Windmills) | Fackel-BP von LakeTown hat fertige Flamme |
| **Essen** | Brot, Rind, Käse, Ei, Flaschen, Krüge, Becher (Dungeon `Medieval_Tavern_Props`); Brot, Apfel, Kartoffel, Roggen (Windmills); Einzelfrüchte + Steinpilz (UltimateFarming) | Fisch, Fleischstücke vom Tier fehlen |
| **Farming** | UltimateFarming: Weizen, Kartoffel, Karotte, Kohl, Rübe, Steckrübe, Zwiebel, Knoblauch, Erbse, Bohne, Flachs, Hanf, Salat, Spinat, Kräuter, Erdbeere, Heidelbeere, Beeren, Hasel – mit Wachstumsstufen (Starter → A–E → Harvested) | Neue-Welt/Tropen (Kakao, Mais, Tomate, Kürbis …) und Gewächshaus weglassen |
| **Ressourcen-Meshes** | Holzstücke, Bretter, Steine 01–15, Seil (FantasyBundle); Holzstapel (LakeTown); Stock `SM_Oak_Stick_a`, Äste `SM_Dead_Branch_*`, kleine Steine (MAE, Real_Landscape); Planken (MH_02); Heuballen (Windmills) | Erz, Barren, Felle, Leder fehlen |
| **Sammel-Pflanzen** | `SM_Winterberry_a/b` (Beere), `SM_Common_Plantago_*` (Kraut) (MAE); `SM_Plant_*` (Real_Landscape) | Abgleich mit Megaplants siehe `2026-10-04-megaplants-esrpg-abgleich.md` |
| **Behälter/Loot** | Truhe `SM_Dungeon_chest` (Dungeon); Kisten `SM_BoxA–D` (LakeTown), `SM_WoodenCrate` (UltimateFarming); Fässer (FantasyBundle, LakeTown, Rossi); Körbe; Kessel `BP_Cauldron_001` (Rossi) | Säcke fehlen hier (Brushify-Props: Kartoffelsäcke) |
| **Quest-Items** | Schlüssel `SM_Key_00–02`, Beutel `SM_Pouch_01` (Dungeon); Schädel/Knochen (Dungeon) | Bücher, Schriftrollen, Münzen, Schmuck fehlen |
| **Rüstung/Kleidung** | ROG_Modular_Armor (UE5-Manny-Rig): Umhänge mit Cloth-Sim (u. a. Wolf/Fox/Crow), Schultern/Handschuhe/Armschienen Light/Medium/Heavy, Hunt-Set (Helm, Brust, Hose, Stiefel), 75 SM_ als Pickup-Meshes | Nur `UE5_Mannequins` migrieren (Set liegt 5× für verschiedene Rigs vor, spart ~80 %). MetaHuman: Proportionen passen nicht, Refit nötig |
| **Gegner/Tiere** | **Barghest** (QuadrapedCreatures): Höllenhund, ~22 Animationen (Idle, Lauf, Biss, Treffer, Tod, mit Root-Motion-Varianten) | Centaur/Griffon/Drache = später. Wolf/Bär/Wildschwein/Hirsch fehlen hier (Wolf ist bereits in Ash) |
| NPC | `SK_Priest` (Dungeon, UE4-Skelett) | Retarget nötig |

## Level-Props (zusätzlich zur Auswahl vom 03./04.10.)
- **Krypta/Kerker:** Dungeon (modular, Folter, Ketten, Käfige, Knochen) + FantasyBundle (Sarkophag, Grabsteine, Cave-Set, Burgruine mit Efeu) ergänzen sich.
- **Verlassene Siedlung:** Rossi `*_abbandoned`-Varianten, kaputte Dächer, Holzschutt.
- **Fluss:** Boot `SM_Boat`/`BP_BoatA/B` (LakeTown, einziges Boot), Brücken/Stege (MH_02, FantasyBundle, LakeTown), Ufer/Stromschnellen/Wasserfall + Niagara (Watermills).
- **Banditenlager:** Waffenständer (Dungeon), Wagen, Planen, Flaggen (FantasyBundle). Zelte/Palisade kommen aus Brushify.
- **Wegdetails:** Radspuren `BP_Tracks`, Fußspuren `BP_Steps` (Rossi).

## Off-Theme / nicht nehmen
Kanonen (FantasyBundle), exotische Schwerter (Dungeon: Jian, Shamshir, Talwar …), Gewächshaus und Neue-Welt-Pflanzen (UltimateFarming), Gartenmöbel (Windmills), Winter-Assets (LakeTown, Schnee evtl. eingebacken – prüfen), Demo-Mannequins (Rossi), Kreuz/Glocke nur wenn Kirche in die Lore passt (Lore kennt keine Kirchen).

## Lücken (in keinem geprüften Pack)
Axt, Bogen/Pfeile, Spitzhacke, Beil, Messer, Hammer, Sichel, Angel, Erz/Barren, Felle/Leder, Fisch, Bücher/Schriftrollen/Münzen.
