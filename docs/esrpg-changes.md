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
| 2026-09-29 | DT_LootLists | +15 Zeilen `Ash_*` (Bäume, Kupfer, Kräuter, Beeren, Kadaver-Test, Test-Kiste Paket 5); Quelle `ash_loot_slice.csv` | Paket 5 Ernte/Zerlegen |
| 2026-09-29 | DT_Attributes | +2 Zeilen `Ash.Attributes.Insulation` („Isolation“), `Ash.Attributes.HeatResist` („Hitzeschutz“); Quelle `ash_attributes_slice.csv` | Paket 5 Kleidung (Anzeige im Charakterfenster) |
| 2026-09-29 | DT_BuildingObjects | +1 Zeile `Ash_Bedroll` (Klasse `BP_AshBedroll`, Mesh `SM_Carpet_003`, Haltbarkeit 100, Aufheben → Item `Ash_Bedroll`); Quelle `ash_building_slice.csv` | Paket 5 Schlafrolle |
| 2026-09-29 | BP_GameInstance | Klassen-Standardwerte `SingleplayerStartLevel`/`MultiplayerStartLevel` → `L_AshValley` (vorher `Demo_Singleplayer`/`Demo_Multiplayer`); `Tools/set_start_level.py` | Neues Spiel startet im Tal (offener Punkt Paket 1) |
| 2026-09-29 | BP_GameInstance | Klassen-Standardwerte `PlayerCharacterClass` → `BP_AshPlayerCharacter`, `PlayerCharacterClasses` → nur `BP_AshPlayerCharacter` (vorher Survivor, Corsair, Captain, Archer, Guard); `Tools/set_player_class.py` | Paket 2: MetaHuman-Spielfigur |
| 2026-09-30 | DT_StanceCameraSettings | +1 Zeile `Player_FirstPerson` (Federarm 0, Kamera 2 cm vor dem Drehpunkt, Blick ±80°, für normale und Ziel-Kamera gleich); `Tools/setup_first_person.py` (über CSV, 16 alte Zeilen unverändert) | Paket 3: First Person |
| 2026-09-30 | BP_GameSave_Settings | +Variable `AshFirstPerson` (Bool, Kategorie „Ash“): gemerkte Sicht je Rechner; `Tools/add_first_person.mjs` | Paket 3: Sicht bleibt nach Neustart |
| 2026-09-30 | DT_StatusEffects | +3 Zeilen `Ash_Cold` („Unterkühlt“, Klasse `BP_AshStatusEffect_Cold`: Tempo 300), `Ash_Freezing` („Frierend“, 1 Schaden/s), `Ash_Exhausted` („Erschöpft“, MaxEnergy −30); Dauer 0 = bis zum Entfernen; Symbole sind ESRPG-Platzhalter; `Tools/ash_tables/apply_paket6.py` (über CSV, 9 alte Zeilen unverändert) | Paket 6: Temperatur und Müdigkeit |
| 2026-09-30 | DT_BuildingObjects | Zeile `Building_Bed`: Spalte `Class` → `BP_AshBed` (Kind von `BP_Building_Bed`; vorher `BP_Building_Bed`); `Tools/ash_tables/apply_paket6.py` (über CSV, 119 andere Zeilen unverändert). Folge: E am eigenen Bett = schlafen statt „Bett freigeben“; freigeben nur noch durch Abbauen | Paket 6: Schlafen überspringt die Nacht |
| 2026-10-01 | MM_Base, MM_Rocks (Materials/Masters) | Dynamic-Volumetric-Sky-Funktion `MF_SnowandRain` eingesetzt (MM_Base: Grundfarbe/Metall/Glanz/Rauheit/Normale → Attribute bündeln → Funktion → aufteilen, Einzelwerte über R-Kanal; MM_Rocks: hinter `MakeMaterialAttributes`). Nass/verschneit über `MPC_SnowandRain` (RainAmount/SnowAmount, stellt `BP_AshSkyDriver`); bei 0 wie vorher. `Tools/setup_weather_ground.py` | Wetter am Boden: Nässe und Schnee auch auf Bauteilen und Felsen |
| 2026-10-02 | UI_GraphicSettings | +1 Zeile `AshLumenOption` (Widget `WBP_AshLumenOption`, „Lumen-Beleuchtung: Aus/An“) als letztes Kind von `VerticalBox_1`; keine Graph-Änderung. Sicherung `Ash/Saved/VendorBackup/2026-10-02/`; `Tools/setup_lumen_option.py` + `Tools/add_lumen_option.mjs` | Grafik-Einstellung „Lumen aus“ für schwächere PCs |
| 2026-10-02 | BP_FoliageManagerComponent | Funktionen `RemoveInstanceInTransform` und `AddInstanceInTransform` neu: suchen in allen InstancedFoliageActors statt im einen gemerkten; Hinzufügen in dem der Zelle, die den Ort enthält (Zellmitte ±1600 cm), sonst im ersten mit dem Bauteil. Sicherung `Ash/Saved/VendorBackup/2026-10-02/`; `Tools/fix_foliage_manager.mjs`, Prüfung `Tools/check_foliage_resources.py` | World Partition (Tal: 924 Foliage-Actors): gemalte Ressourcen verschwanden beim Mitspieler nicht und kamen nach 60 s nicht zurück |
