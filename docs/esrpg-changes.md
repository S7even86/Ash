# Änderungen an ESRPG-Assets (Content/EasySurvivalRPG)

Jede Änderung an einem Asset unter `Ash/Content/EasySurvivalRPG/` wird hier eingetragen (Spec v2 §2, Upgrade-Sicherheit). Bei einer neuen ESRPG-Fassung werden diese Zeilen erneut angewendet. Referenzstand der Tabellen: `Tools/ash_tables/`.

| Datum | Asset | Änderung | Grund |
|---|---|---|---|
| 2026-09-27 | DT_CraftingLists, DT_LootLists, DT_StartingEquipment | 18 moderne Items + 4 Rezepte entfernt (`Tools/disabled_items.csv`); Captain-Startausrüstung: Pistole/Munition raus, `Equipment_ElegantCutlass` rein | Fantasy-Setting |
| 2026-09-28 | DT_Skills | Zeilen `Firearms`, `Blunderbuss` entfernt (15 → 13) | Fantasy-Setting (Fragerunde 1.12a) |
| 2026-09-28 | UI_SkillTree | Plätze `Skill_Firearms`, `Skill_Blunderbuss` auf Visibility = Collapsed | Ohne Tabellenzeile blieb der Platz leer und anklickbar |
