# Änderungen an ESRPG-Assets (Content/EasySurvivalRPG)

Jede Änderung an einem Asset unter `Ash/Content/EasySurvivalRPG/` wird hier eingetragen (Spec v2 §2, Upgrade-Sicherheit). Bei einer neuen ESRPG-Fassung werden diese Zeilen erneut angewendet. Referenzstand der Tabellen: `Tools/ash_tables/`.

| Datum | Asset | Änderung | Grund |
|---|---|---|---|
| 2026-09-27 | DT_CraftingLists, DT_LootLists, DT_StartingEquipment | 18 moderne Items + 4 Rezepte entfernt (`Tools/disabled_items.csv`); Captain-Startausrüstung: Pistole/Munition raus, `Equipment_ElegantCutlass` rein | Fantasy-Setting |
| 2026-09-28 | DT_Skills | Zeilen `Firearms`, `Blunderbuss` entfernt (15 → 13) | Fantasy-Setting (Fragerunde 1.12a) |
| 2026-09-28 | UI_SkillTree | Plätze `Skill_Firearms`, `Skill_Blunderbuss` auf Visibility = Collapsed | Ohne Tabellenzeile blieb der Platz leer und anklickbar |
| 2026-09-29 | DT_Items | +21 Zeilen `Ash_*` (Kopien von ESRPG-Vorlagezeilen, deutsche Namen/Texte, Platzhalter-Symbole); Quelle `Tools/ash_tables/ash_items_slice.csv` | Paket 5 Überleben-Content |
| 2026-09-29 | DT_Blueprints | +14 Rezepte `Ash_Recipe_*`; Quelle `Tools/ash_tables/ash_recipes_slice.csv` | Paket 5 |
| 2026-09-29 | DT_CraftingLists | Rezepte angehängt: Character +3, Workbench +7, Campfire +1, Mortar +3 | Paket 5 |
| 2026-09-29 | DT_StartingEquipment | +Zeile `Ash_Start` (nur `Weapon_Torch` in der Schnellleiste) | Paket 5: Start nur mit Fackel |
| 2026-09-29 | BP_Character_Player_{Survivor,Corsair,Captain,Archer,Guard} | Klassen-Standardwert `StartingEquipmentHandle` → `Ash_Start` (vorher `<Figur>_StartingItems`, Survivor leer); `Tools/set_start_equipment.py` | Paket 5: alle wählbaren Figuren starten nur mit Fackel |

Einspielen: `Tools/ash_tables/apply_slice.py` (im Editor, über CSV – **nicht** über die MCP-DataTableTools, die bei Tabellen mit Spalte `Name` alle Anzeigenamen überschreiben).
