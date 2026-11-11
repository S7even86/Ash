# ASH – Ist/Soll-Analyse zum Konzeptstand V1

Stand: 2026-09-28. Grundlage: `LORE/ASH_Konzept_V1_Claude_Handoff.md` (Soll) gegen den Projektstand in `G:\Game` (Ist).
Vorgehen: Lese-Scan des Unreal-Projekts (Asset-Namen, Tabellen-Exporte, Config), der bestehenden Docs
(Spec, Plan, Ledger, Entscheidungen, Asset-Inventar) und der offiziellen ESRPG-V5-Featureliste.
Blueprint-Logik wurde **nicht** ausgewertet – wo nur der Name spricht, steht „unbekannt“.

Entschieden vom Nutzer am 28.09.: **V1 gilt.** Wo V1 den Beschlüssen vom 27.09. widerspricht, steht in
Abschnitt C meine Empfehlung; D–H bauen auf diesen Empfehlungen auf. Was der Nutzer beim Lesen kippt,
passe ich an. Die offenen Punkte aus V1 §48 bleiben offen (Abschnitt I).

Kürzel: **ESRPG** = `Ash/Content/EasySurvivalRPG`, **BP** = `ESRPG/Blueprints`, **MGE** = Medieval Game
Environment (Quixel, in `Ash/Content`, git-ignoriert), **SPEC** = `docs/archiv/vor-umps/superpowers/specs/2026-09-27-ash-vertical-slice-design.md`,
**PLAN** = `docs/archiv/vor-umps/superpowers/plans/2026-09-27-ash-phase0-phase1.md`, **INV** = `docs/reference/asset-inventory.md`,
**DEC1** = `docs/decisions/0001-world-partition.md`.

---

## A. Ist-Zustand des Projekts

### A.0 Technischer Rahmen

| Punkt | Stand | Fundstelle |
|---|---|---|
| Engine | UE **5.8.3**, Projekt `G:\Game\Ash\Ash.uproject`, reines Blueprint-Projekt (kein `Source/`, kein `Plugins/`) | `Ash.uproject`, Ledger |
| Basis | Easy Survival RPG V5 (4.566 Assets, 909 MB), kopiert aus `E:\Unreal Projekte Clean\EasySurvivalRPGV5` | SPEC:20 |
| ESRPG-Version | Store-Seite nennt UE 5.0–5.7; läuft unter 5.8.3 mit zwei bekannten Brüchen: AI-Controller referenzieren das entfernte `PawnActionsComponent`, `/Engine/EngineMeshes/Humanoid` fehlt | Ledger Z. 25 |
| Plugins aktiv | OnlineSubsystemSteam, Water, PCG, Landmass, PythonScriptPlugin, ModelContextProtocol, AllToolsets; FMOD aus | `Ash.uproject` Z. 6–39 |
| Netzwerk | SteamNetDriver, `DefaultPlatformService=Steam`, **SteamDevAppId=480** (Test-ID), Listen-Server; kein AdvancedSessions (MIT-Kopie liegt auf `E:\Plugins\Steam`, müsste kompiliert werden) | `DefaultEngine.ini` Z. 51–62 |
| Karten | `GameDefaultMap=/Game/Ash/Maps/L_AshValley` (World Partition, 6.063 externe Actors, Kopie von `MedievalVillage_P_WP`); `ServerDefaultMap` noch `Demo_Multiplayer` | `DefaultEngine.ini` Z. 5–14 |
| GameMode/GI | ESRPG `BP_GameMode_Game`, `BP_GameInstance` global gesetzt | `DefaultEngine.ini` Z. 11–13 |
| Rendering | DX12, SM6 (Nanite für Quixel); **`r.Shadow.Virtual.Enable=0`** – Virtual Shadow Maps sind aus, das passt schlecht zu Nanite; Lumen nicht explizit gesetzt | `DefaultEngine.ini` Z. 41–45, 259–263 |
| Input | Enhanced-Input-Klassen gesetzt, aber ESRPG nutzt 37 klassische Action/Axis-Mappings | `DefaultInput.ini` |
| Lokalisierung | `Language=en` (Editor-Sprache für die Blueprint-DSL); kein Localization-Target, keine Kulturen `de`/`en` angelegt | `DefaultEngine.ini` Z. 254–257 |
| Eigener Content | `Content/Ash`: nur `Maps/L_AshValley` und `Spike/Demo_WP`. **Keine eigenen Blueprints, keine eigenen Tabellen.** | Scan |
| Versionierung | GitHub `S7even86/Ash` (privat), LFS 10.639 Dateien, Branch `phase0-fundament`, Tags `week-01-start`, `week-01`; MGE (17 GB) nicht versioniert | `git`, `.gitignore` |
| Werkzeuge | `Tools/`: Tabellen-Export/Import (`export_tables.py`, 37 Tabellen als CSV/JSON in `Tools/ash_tables`), Deaktivierungs-Skripte, PIE-Koop-Check, WP-Zähler, Charakter-Inspektor | Scan |
| Erledigt | Woche 1 (Projekt, LFS, ESRPG aufgeräumt: 18 moderne Items aus Listen entfernt, 2-Spieler-PIE-Koop bestätigt), Task 5 (WP-Entscheidung), Task 6 teilweise (Karte, PlayerStarts, Standardkarten) | Ledger, DEC1 |
| Offen aus Plan | Task 6: GameMode-Override, PlayerStarts auf den Dorfplatz, ESRPG-Ressourcen, Koop-Test, Tag `week-02`; Task 7 (MetaHuman) und 8 (First Person) ausformuliert; Content-Struktur unentschieden | PLAN:516, `docs/proposals/2026-09-28-content-struktur.md` |

Reifegrad: ESRPG ist ausgereift (seit 2021 gepflegt, 4,8/5 bei 650+ Bewertungen, 300 Seiten Doku, aktiver Discord),
aber die mitgelieferte Optik ist Lowpoly/tropisch und muss komplett getauscht werden. Das Projekt selbst ist ein sauberes
Fundament ohne eigene Spiellogik. Der große Vorteil: Claude kann Blueprints über Epics Unreal MCP lesen und schreiben
(bestätigt, `docs/unreal-direct-access-research.md`).

### A.1 Systeme in ESRPG V5 (im Projekt vorhanden)

| Bereich | Stand | Was da ist (Auszug, Pfade unter `BP/`) |
|---|---|---|
| Attribute, Level, XP, Skilltree | **vorhanden** | `Components/BP_AttributesComponent`; `DT_Attributes` (17 Zeilen: MaxHealth, MaxEnergy, MaxMana, ManaRegeneration, MaxWeight, Armor, **Level**, …); Charakterwerte Strength/Agility/Stamina/Intelligence/Luck; `DT_Skills` (15 Skills mit `RequiredSkillPoints`, `RequiredCharacterLevel`; enthält noch **Firearms** und **Blunderbuss**); `BP_Ability_AddExperience(_Book/_Scroll)`; `UI_SkillTree`, `UI_Character` |
| Überleben | **teilweise** | Hunger, Durst, Sauerstoff als Status-Effekte (Tags `EasyRPG.Attributes.StatusEffect.Hunger/Thirst/Oxygen`), Energie (= Ausdauer), Blutung (`Effect_Bleeding`), **Verderben von Essen** (`DT_Items`: `CanDecay`, `DecayTime`, `DecayItem`, 17 Items; `BP_Building_Fridge`), Bett + Schlaf-Animationen. **Fehlt:** Temperatur, Schlaf/Erschöpfung als Wert, Verletzungszonen, Krankheit |
| Inventar | **vorhanden** | `BP_ContainerComponent`, `BP_HotbarComponent`; Gewicht (MaxWeight 300) + Slots (18); 2 Rucksäcke; Behälter (Fass, Kiste, Sack, Truhe, `BP_LockedChest`, `BP_LootContainer`); `DT_Items` 257 Zeilen (Building 83, Component 39, Usable 35, Equipment 34, Weapon 31, Quest 12, Tool 9, Ammo 8). **Fehlt:** Volumen |
| Ausrüstung, Haltbarkeit | **vorhanden** | `BP_EquipmentComponent`; Slots Head/Body/Pants/Hands/Feet/Backpack (**kein Offhand/Schild, keine Kleidungsschichten**); Haltbarkeit (`BPI_Durability`, 70 Items), Reparatur-Kits, `T_UI_Broken`; Rüstungsständer |
| Crafting, Kochen, Alchemie | **vorhanden** | `BP_CraftingComponent` mit Warteschlange; `DT_Blueprints` 236 Rezepte (Spalten `RequiredTime`, `Experience`); Stationen: Character, Workbench, Mortar, Furnace, Campfire, MillStone, AlchemicalCauldron, PressBarrel, ResearchTable, Well, WaterStorage; Rezepte lernen über `BP_Ability_AddBlueprint` und `BP_Building_ResearchTable`. **Fehlt:** Qualitätsstufen nach Material/Skill |
| Bauen | **vorhanden** | `BP_BuildingComponent`, Snapping (`STR_SnapSettings`), `DT_BuildingObjects` 119 Zeilen (Holz/Stein: Fundament, Wand, Dach, Treppe, Rampe, Tür-/Fensterrahmen, Dreieck-Varianten), Upgrade (`UpgradeObject`), Haltbarkeit/Reparatur, Chaos-Zerstörung (83 Geometry Collections), Claim-Totem (`BP_Building_Totem`, `BPI_Ownership`), Bau-Sperrzonen, Code-Schloss, Spiked Walls, Bärenfalle, Möbel/Deko. **Fehlt:** Gebäudevorlagen, Statik (nur `BPI_Floor`, unbekannt), Terraforming (nur `BP_DiggingActor_Base` für Sand/Ton) |
| Landwirtschaft | **vorhanden** | Crop Plots (3 Größen), 5 Pflanzen mit Wachstumsstufen, Gießkanne, Dünger, Kompost, `UI_GrowthBar`. **Fehlt:** Jahreszeiten-, Boden-, Bewässerungslogik |
| Tierhaltung | **teilweise** | Hühner- und Schweinestall, Futtertröge, Zucht (Ei → Küken), Behavior Trees `BT_Hen/Rooster/Pig/Swine/Piglet`. **Fehlt:** Zähmen wilder Tiere, Krankheit, Weiden |
| Reittiere | **fehlt** | keine Assets; owned: Horse Starter Kit (nur Fab), AAlpha-Pferd (Lizenz ❓) |
| Angeln | **vorhanden** | Angel, `BP_FishingPlace_*`, Loot-Listen `Fishing_*`, Köder `Ammo_Worms`, Aquarium. **Fehlt:** Bedingungen Region/Jahreszeit/Tageszeit |
| Jagd, Holz, Bergbau | **vorhanden / teilweise** | Tiere geben Loot-Listen; `BP_Tree_Base` (+ Save-Daten für Respawn), `BP_Mine_Iron` (4 Chaos-Stufen), Sammelobjekte (Ton, Sand, Münzen); Werkzeugverschleiß. **Fehlt:** Zerlegen mit Werkzeug, Spurenlesen/Wind, Holzarten |
| Magie | **vorhanden**, anderes Modell | Attribute MaxMana/ManaRegeneration (**persönlicher Manapool**); 10 Zauber (`DT_Items_Abilities`: Fireball, Meteor, Armageddon, MagicShield, …); `UI_SpellBook`; Magie-Items Fire/Healing/**Teleportation/CreateFood/CreateWater** |
| Kampf | **vorhanden**, ohne Ausweichen | `BP_DamageSystemComponent`; Schadensarten Melee/Ranged/Fire/Explosive mit Widerständen; Kombos Einhand/Zweihand/Speer/Stangenwaffe/Faust; Blocken (Animationen); Bogen, Armbrust, leichte Armbrust, Wurfwaffen; Trefferreaktionen, Kamera-Shakes, Krit, Floating Text. **Fehlt:** Spieler-Dodge, Parieren (Zeitfenster), Schild als eigener Slot; Ausdauerkosten im Kampf unbekannt |
| KI | **vorhanden**, ohne Bosse | `BT_Base` + Subtrees Melee/Ranged/Bow, Scared/NoThreat/Orders; `BT_Human`, `BT_Undead`; 12 Decorators, 19 Services, 27 Tasks; Gegner Untote (Melee/Archer), Menschen (Melee/Archer/Ranged); Tiere Ratte, Krabbe, Huhn, Hahn, Küken, Schwein; Patrouillen, `BP_SpawnPoint` + `DT_SpawnSettings` (RespawnTime/Count). Begleiter mit Befehlen (`E_Order`, `BT_Sub_Orders_Base`, `UpdateGuardLocation`). **Fehlt:** Boss-Phasen, sprechende Bosse |
| NPCs: Handel, Dialog, Quest | **vorhanden** | `BP_TradeComponent`, `DT_TradeLists`; Dialoge `BP_Dialogue_Base`, `DT_Dialogues`, `DT_DialogueReplies`, `UI_Dialogue`; Quests `BP_Quest_Base` + 9 Demo-Quests, **11 Quest-Task-Komponenten** (KillCharacter, Crafting, ItemRequired, TimeRemaining, …), `DT_JournalNotes` (79), `UI_Journal`, `BP_InterestPoint_Sphere`. **Unbekannt:** Bedingungen an Dialog-Antworten (Skill/Ruf) |
| Fraktionen, Ruf, Schleichen, Recht | **teilweise / fehlt** | `E_Faction`, `DT_Relationships` (8 Fraktionen, Freund/Feind-Listen). **Fehlt:** Rufwerte, Schleichen (nur Ducken + `InSight`-Decorator), Diebstahl/Kopfgeld/Gefängnis |
| Tag/Nacht, Wetter, Jahreszeiten | **fehlt in ESRPG** | ESRPG hat nur `MPC_Weather`, Wolken-Textur, lokalen Nebel. **MGE** bringt `BP_TimeOfDay`, `BP_TimeOfDayTrigger`, Donner-Ambiente, Regen-Plane, `NS_Wind`, `NS_FallingLeaves`, `BP_MusicManager` (git-ignoriert, aber im Projekt). Jahreszeiten: nichts |
| Karte, Schnellreise | **vorhanden / teilweise** | `BP_MapRenderActor`, `UI_Map`, `UI_Minimap`, Markierungen (`BP_Mark`, `UI_MapMark`), Interest Points; Portale (`BP_Portal`, `BP_LevelPortal`). **Fehlt:** Aufdecken durch Erkunden, kaufbare Karten |
| Speichern | **vorhanden**, WP-Regeln geprüft | `BP_GameSave_Session/Settings`, `BP_SaveLibrary`, `BPI_SaveData`, 19 `STR_SaveData_*`, Autosave-Modi; Regel: Save-Actors **nicht räumlich laden**; Speichertest auf WP-Karte bestanden; Koop-Laden aus dem Pausemenü ist nur Singleplayer (offener Befund) | DEC1, `docs/archiv/vor-umps/tests/week-01-checkliste.md` |
| Mehrspieler | **vorhanden** | Steam-Sessions-UI, Chat, `BP_GameState_Base`, 124 Server-RPCs (INV:36), LAN/P2P/Steam/Dedicated laut Hersteller; 2-Spieler-PIE bestätigt |
| Tod, Respawn | **vorhanden** | `UI_DeathMenu`, `BPI_RespawnPoint`, `Default_RespawnItems`, Loot-Bag als Grab (SPEC:49) |
| Charaktererstellung | **teilweise** | 5 Startklassen (nur Startausrüstung); modulare Jess-Meshes (Köpfe, Haare, Körper, Hosen, Stiefel, UE4-Skelett); Erstellungs-UI im Scan nicht gefunden |
| HUD, UI, Einstellungen | **vorhanden** | `BP_HUD_Game`, `UI_HUD`, Hotbar, Pause/Haupt-Menü, Grafik/Audio/Input-Einstellungen, Debug-Widgets; Präfix `UI_` (nicht `WBP_`) |
| Lokalisierung | **teilweise** | String Tables für Demo-Dialoge/Quests, `NSLOCTEXT` in Tabellen; kein Localization-Target |
| Boote, Karren, Klettern, Siedlung, Arbeiter | **fehlt** | nur Deko-Meshes (`SM_Boat_001`); Schwimmen/Tauchen vorhanden |
| Emotes, Zonen | vorhanden | `UI_EmoteMenu`; Schadens-/Heilzonen (`InteractionObjects/Zones`) – nützlich für Verderbnis- und Mana-Zonen |

### A.2 Eigene Docs und Entscheidungen (27./28.09.)

Gültig und mit V1 verträglich: UE 5.8.3, ESRPG als Basis, nur Blueprints (C++ nur mit Nachweis), Claude über MCP,
englische Editor-Sprache, nur Assets aus der eigenen Fab-Bibliothek, Deutsch zuerst mit `ST_Ash_*`, Präfixe `*_Ash*`,
60 FPS in 1440p, Neues nur unter `Content/Ash/`, World Partition (DEC1), GitHub + LFS, ein Commit pro Arbeitspaket,
MetaHuman-Spieler (Task 7), First Person über `DT_StanceCameraSettings` (Task 8).

Mit V1 in Konflikt (Details in C): Level + Mini-Skilltree, Witcher-Kampf, Manapool + Zauberbuch, Statik-Solver,
begrenztes Terraforming, Koop 2–10, Biom-Stufen mit Boss-Toren, Mehrheits-Abstimmung, mein Lore-Vorschlag (Aschfall/Glut/Wiederkehrer),
Prolog-Abstimmung „Flüchtlinge oder Vorräte“, 12-Wochen-Slice.

### A.3 Nutzbare Assets aus der Bibliothek (Auszug aus INV, ✅ = in der Fab-Bibliothek)

| Bedarf laut V1 | Vorhanden |
|---|---|
| Startregion Wald/Dorf/Ruine | ✅ MGE (WP-Dorf, Nanite) → `L_AshValley`; ✅ Medieval Dungeon (Ruine/Arena); ✅ ProceduralBiomes, Megascans Trees, Stone Pine, MAE Oak Forest; ✅ Medieval Houses Vol 2, Medieval Castle, Medieval Village (nur Fab) |
| Weitere Biome | ✅ Landscape Mountains, Moab Desert, Lava Field, Dragon Cave; Sumpf ❌ |
| Himmel/Wetter | ✅ Dynamic Volumetric Sky, Weather System (nur Fab); UMSP-Wettermanager mit Jahreszeiten (Referenz, Synty-Lizenz ❓); MGE `BP_TimeOfDay` |
| Kreaturen/Gegner | ✅ Animal Variety Pack, Skeleton Knight Modular, Werewolf, Quadruped Fantasy Creatures, Fantasy Characters Pack, Paragon, Infinity Blade |
| Reittiere | ✅ Horse Starter Kit (nur Fab) |
| Charakter | ✅ MetaHuman Creator im Editor (5.8), 2 MetaHumans aus UMSP-Projekt; ✅ GASP, ALS V4, MoveIt |
| Kampf-Animationen | ✅ Close Combat Animset, MCO Mocap Basics, Combat Magic Animations, Third Person Archery; ⚠️ WeTransfer-Sets nur mit geklärter Lizenz |
| Bauen | ✅ Easy Building System V10, Replicated Building System, Modular Building Set (nur Fab) – als Ersatz/Ergänzung zu ESRPG |
| Quest/Dialog/NPC | ✅ Easy Quests, Dialogue Tree, World Director NPC PRO (nur Fab) |
| Farming | ✅ Ultimate Farming (nur Fab) |
| VFX/Audio | ✅ Mega Magic VFX, M5 VFX, Realistic Starter VFX, Sound Phenomenon Fantasy Orchestra, Surface Footstep System; MGE-Musikmanager |
| Netzwerk | ✅ AdvancedSessions (MIT, kompilieren nötig); OnlineSubsystemSteam |
| Nicht besessen | ACF Ultimate, Narrative Pro (zu teuer bei < 500 € Budget); Hyper Combat, RPG System AIO, SGK V2, Brushify: ❌ nicht in der Bibliothek → nicht verwenden |

---

## B. Soll-vs.-Ist-Gap-Analyse

Aufwand in Arbeitswochen à 10 h (grob). Risiko: niedrig / mittel / hoch. Empfehlung bezogen auf V1 (Hauptspiel), Prio aus G.

| # | Feature | Soll laut V1 | Ist | Wiederverwendbar? | Aufwand | Risiko | Empfehlung |
|---|---|---|---|---|---|---|---|
| 1 | First/Third Person | frei wechselbar | Third Person; FP als Task 8 ausformuliert (SpringArm 0, `DT_StanceCameraSettings`) | ja | 1 | niedrig | P0, wie Plan Task 8 |
| 2 | Koop gemeinsame Welt | eigener Charakter/Inventar/Skills; Welt/Story/Siedlung gemeinsam | ESRPG: server-side Saves, pro Spieler Inventar/Attribute; Weltzustand als System fehlt | ja | in #22 | niedrig | P0 mit 2–4 Spielern |
| 3 | Koop-Skalierung | Gegner-HP, Ressourcen/Loot nach Gruppengröße | fehlt | Multiplikator in `DT_SpawnSettings`/Damage-Factor | 0,5 | niedrig | P1 |
| 4 | Gruppen-Entscheidungen | Zustimmung **aller** | fehlt; `AC_AshVote` (Mehrheit) geplant | Plan-Entwurf anpassen | 1 | niedrig | P0 (eine Abstimmung im Slice) |
| 5 | Zeit überspringen | nur wenn alle schlafen | Bett vorhanden, keine Zeitlogik | Bett + Wettermanager | 0,5 | niedrig | P0 (nach Wettermanager) |
| 6 | Völker | viele NPC-Völker, mehrere spielbar mit Vor-/Nachteilen | ein Rig (Jess, UE4-Skelett); MetaHuman geplant | MetaHuman-Varianten für menschenähnliche Völker; andere brauchen eigene Rigs + Retargeting | 3–4 pro Volk | hoch | V1: Menschen spielbar; weitere Völker nur MetaHuman-basiert, P2 |
| 7 | Große Open World, viele Biome | handgebaut + prozedurale Wildnis, sehr groß | 1 Tal (MGE), WP steht, PCG-Plugin aktiv | ja | 6–10 pro Region | hoch | Region für Region; V1 = 2–3 Regionen |
| 8 | Kein Level-Scaling | Gefahr nach Region/Zeit/Wetter | ESRPG skaliert nicht; Spawns fest pro `BP_SpawnPoint` | ja | 1 (Spawn-Bedingungen Tageszeit/Zustand) | niedrig | P0 |
| 9 | Tag/Nacht | echter Zyklus | ESRPG: nichts; MGE `BP_TimeOfDay` | MGE als Basis oder Dynamic Volumetric Sky | 1 | niedrig | P0 |
| 10 | Wetter | Temperatur, Sicht, Reisen, Extremwetter | fehlt | Weather System / DVS | 1–2 | mittel | P0 einfach (klar/Regen/Nebel/Sturm), Extremwetter P1 |
| 11 | Jahreszeiten | 4 echte, beeinflussen Nahrung, Ressourcen, Krankheiten, Tiere | fehlt | Wettermanager um Jahreszeit erweitern; Material-Parameter für Schnee/Laub; Foliage-Wechsel | 4–6 | hoch (Optik) | P1, aber die **Variable** ab P0 im Wettermanager |
| 12 | Hunger/Durst/Ausdauer | Kernsystem | vorhanden | ja | 0 | niedrig | P0 |
| 13 | Temperatur (Kälte/Hitze) | Kern | fehlt; `AC_AshTemperature` ausformuliert (PLAN:637) | Plan | 1 | niedrig | P0 |
| 14 | Schlaf/Erschöpfung | Schlafdauer wählbar, Qualität des Schlafplatzes | Bett, Animationen | Attribut „Müdigkeit“ + Bettqualität | 1 | niedrig | P0 einfach |
| 15 | Verletzungen nach Körperbereich | einzelne Bereiche, nicht überkompliziert | Blutung als Status-Effekt | Status-Effekte Wunde/Bruch/Blutung statt echter Zonen | 1 | niedrig | P0: Blutung; P1: Bruch/Wunde |
| 16 | Krankheiten | Themen, Heilmittel | fehlt | Status-Effekt + Alchemie-Item | 1 | niedrig | P1 |
| 17 | Verderben, Vorratshaltung | ja | vorhanden (Decay, Kühlschrank) | ja | 0 | niedrig | P0 |
| 18 | Gewicht + Volumen | beides | Gewicht + Slots | Slots als „Volumen“ deuten | 0 | niedrig | Volumen streichen |
| 19 | Behälter (Köcher, Satteltaschen) | ja | Rucksack-Slot, 2 Rucksäcke | neue Rucksack-Items | 0,5 | niedrig | P1 |
| 20 | Sichtbare Ausrüstung | Waffe, Rucksack, Köcher, Werkzeug | Sockets für Waffe/Rucksack/Fackel vorhanden | ja | 0,5 | niedrig | P0 |
| 21 | Rüstung: Schichten, Trefferzonen, Material | mehrere Schichten, Zonen | ein Slot pro Körperteil, ein Rüstungswert, Haltbarkeit | Isolation als Item-Wert; Schichten = zweiter Slot-Satz | 2 | mittel | P0: Isolation; P1: 2 Schichten; Trefferzonen streichen (V1) |
| 22 | Weltzustand (Regionen, Siegel, Verderbnis, Mana) | zentrale Story-Mechanik | fehlt komplett | neu: `BP_AshWorldState` + Data Layers | 3 | mittel | **P0** (Kern der Identität) |
| 23 | Siegel + Artefakte | Siegel wahrnehmen, reparieren, Vision | fehlt | neu, ESRPG-Interaktion + Level Sequence | 2 | niedrig | P0 (ein Siegel) |
| 24 | Mana-Wahrnehmung | leuchtende Ströme, Suche | fehlt | Post-Process-Material + Niagara, Toggle | 1 | niedrig | P0 |
| 25 | Magie: Welt-Mana, feste Zauber, Kosten | keine persönliche Reserve; starke Magie mit Folgen | persönlicher Manapool, 10 Zauber | Manapool als „aufgenommenes Welt-Mana“ umdeuten (C.3); Zauber kuratieren | 2 | mittel | P0: 1–2 Zauber; Rest P1 |
| 26 | Kampf Soulslike | langsam, Ausdauer, Dodge, Parry, tödlich | Kombos, Blocken, Fernkampf; kein Dodge/Parry | `AC_AshDodge` (Plan) + Parry-Fenster + Ausdauerkosten + Tuning | 3 | mittel | P0 |
| 27 | Schilde | ja | kein Offhand-Slot | Slice: Schwert+Schild als ein Waffen-Item; P1: Offhand-Slot | 1 / 2 | mittel | P0 Kompromiss, P1 richtig |
| 28 | Waffenarsenal | Schwerter, Äxte, Speere, Stangen, Bögen, Armbrüste, Dolche, improvisiert | Waffenarten vorhanden, Meshes tropisch/modern | Animationen ja; Meshes aus Bibliothek | 2 (Content) | niedrig | P0: 5 Waffen; Rest P1 |
| 29 | Bosse, Generäle | selten, Phasen, Schwächen erforschbar, sprechen | keine Bosse | BT + Phasen-Tags + Dialog | 2 pro Boss | mittel | P0: ein General |
| 30 | Progression ohne Gesamtlevel | Fertigkeiten durch Nutzung, Bücher, Lehrer | Level + XP + Skillpunkte (`RequiredCharacterLevel`) | Skill-UI und XP-Pipeline umleiten (C.1) | 2 + Spike | mittel (ESRPG-Kern) | P0: 4 Fertigkeiten |
| 31 | Loot-Philosophie | glaubwürdig, Material/Zustand/Qualität, Unikate | Loot-Listen pro Kreatur/Behälter; Zustand ja; Qualität nein | Qualität = 3 Item-Zeilen pro Waffe, Wahl per Skill | 1 | niedrig | P1 |
| 32 | Verschleiß, Reparatur, kein Hochleveln | ja | vorhanden (Haltbarkeit, Kits, Bruch) | ja | 0 | niedrig | P0 |
| 33 | Berufe/Stationen | Schmieden, Holz, Leder, Kochen, Alchemie, Bogenbau, Schneidern, Bau, Landwirtschaft, Fallen, Heilkunde | 11 Stationstypen, 236 Rezepte, Lernen per Buch/Forschungstisch | ja, neue Stationen als Tabellenzeilen (Amboss, Gerbgestell, Webstuhl) | 2 (Content) | niedrig | P0: 3 Stationen; P1 alle |
| 34 | Jagd: Spuren, Wind, Zerlegen | ja | Tiere fliehen (`BT_Sub_Dynamic_Scared`), Loot beim Tod | Zerlegen = Loot-Container mit Werkzeugpflicht | 1 / 3 | niedrig / hoch | P0: Zerlegen einfach; Spuren/Wind P2 |
| 35 | Tierwelt: Rudel, Reviere, Tagesrhythmus | begrenzt | Spawns mit Anzahl; Tagesrhythmus fehlt | Spawn-Bedingungen (Tageszeit) | 1 | niedrig | P0 |
| 36 | Angeln nach Region/Zeit | ja | Angeln vorhanden | Loot-Listen mit Bedingung | 0,5 | niedrig | P1 |
| 37 | Kräuter, Holzarten, Erze | regional, saisonal | Collectables, ein Baumtyp, ein Erz | Kindklassen + Loot-Listen | 1 (Content) | niedrig | P0: 3 Kräuter, 2 Hölzer, 2 Erze |
| 38 | Landwirtschaft mit Jahreszeit/Boden | ja | Farming vorhanden | Wachstumsfaktor aus Jahreszeit | 0,5 (+ #11) | niedrig | P1; Boden/Bewässerung streichen |
| 39 | Tierhaltung | füttern, Produkte, Krankheit, Ställe | Hühner/Schweine mit Zucht | ja | 1 | niedrig | P1 |
| 40 | Basebuilding | freie Platzierung + Vorlagen, Erweitern | freie Platzierung mit Snapping, Upgrade | ja; Vorlagen = Zeilen mit Ganzhaus-Meshes | 1 | niedrig | P0 frei; Vorlagen P1 |
| 41 | Statik / Terraforming | **nicht gefordert** | Statik-Solver geplant (SPEC:58), Terraforming (27.09.) | – | – | – | **streichen** (spart das riskanteste geplante System) |
| 42 | Bewohner helfen beim Bau | ja | fehlt | Orders-System + Bau-Warteschlange | 2 | mittel | P1 |
| 43 | Siedlungsverwaltung | Bewohner, Nahrung, Berufe, Sicherheit; Wirtschaft einfach | fehlt | neu `AC_AshSettlement`; NPC-Basis aus ESRPG (`BT_Human`, Orders); World Director NPC PRO prüfen | 4–6 | hoch | P1 klein (3–5 Bewohner, 3 Berufe) |
| 44 | Bewohner mit Name/Persönlichkeit | Rettung/Quests | fehlt | Data Asset pro Bewohner | Content | niedrig | P1 |
| 45 | Verteidigung, Wachen | Mauern, Tore, Türme, Fallen, Wachen | Spiked Walls, Bärenfalle; Orders `UpdateGuardLocation` | ja | 1 | niedrig | P1 |
| 46 | Bauen außerhalb, Besitzrecht, Häuser kaufen | Wildnis frei, Orte mit Erlaubnis | Totem-Claim, Bau-Sperrzonen, `BPI_Ownership` | Sperrzone + Kauf schaltet frei | 1 | niedrig | P1 |
| 47 | Möbel, Trophäen | frei platzierbar | Deko-Bauteile vorhanden | ja | Content | niedrig | P1 |
| 48 | Reittiere | Futter, Pflege, Gepäck, Tod | fehlt | Horse Starter Kit + ESRPG-Inventar am Tier | 3 | mittel | P1 |
| 49 | Karren/Wagen | Zugtiere, stecken bleiben | fehlt | Chaos-Fahrzeug im Multiplayer = heikel | 4+ | hoch | P2, ggf. als „Packtier mit Inventar“ vereinfachen |
| 50 | Boote | baubar, reparierbar | Water-Plugin aktiv, Buoyancy vorhanden | Boot als Pawn mit Buoyancy | 3 | hoch (Replikation) | P2 |
| 51 | Schwimmen/Tauchen | ja | vorhanden | ja | 0 | niedrig | P0 |
| 52 | Klettern frei | wie moderne Open Worlds | fehlt; GASP hat Traversal (Mantle/Vault) | Mantling statt Freiklettern | 2 | hoch (frei) | P1 Mantling; Freiklettern streichen |
| 53 | Schnellreise glaubwürdig | Kutschen, Schiffe, bekannte Orte | Portale (Fantasy-Teleport) | Portale als Kutschenstation umbauen | 1 | niedrig | P1 |
| 54 | Karte aufdecken, kaufbare Karten | ja | Karte + Marks; kein Aufdecken | Render-Target-Maske | 1–2 | mittel | P1 |
| 55 | Questlog mit Kategorien, Notizen | ja | Journal (79 Notizen), Marks | ja | 0,5 | niedrig | P0 Basis |
| 56 | Tod: Teil bleibt am Todesort | ja | Loot-Bag als Grab (alles) | Drop-Regel „Teil“ | 0,5 | niedrig | P0 |
| 57 | Speichern: Autosave + manuell nur an sicheren Orten | ja | Autosave-Modi, manuell überall | Sperre außerhalb Bett/Siedlung | 0,5 | niedrig | P0 |
| 58 | Schwierigkeitsgrade, Hardcore | ja | fehlt | Multiplikatoren | 0,5 / 1 | niedrig | P1 / P2 |
| 59 | Schleichen (Licht, Geräusch, Untergrund) | ja | Ducken, Sicht-Decorator | neu, mittelgroß | 3 | mittel | P2 vereinfacht |
| 60 | Diebstahl, Schlösser, Rechtssystem | Kopfgeld, Zeugen, Gefängnis | `BP_LockedChest`, Besitz | neu, groß | 5+ | hoch | P2 stark vereinfacht (verbotene Zonen + Wachen) |
| 61 | Dialoge mit Skill-/Ruf-Optionen, Lügen, Überreden | ja | Dialoge + Antworten; Bedingungen unbekannt | Bedingungsspalte an `STR_DialogueReply` oder Dialogue Tree | 1–2 + Spike | mittel | P0 Spike, P1 voll |
| 62 | Ruf/Sympathie | einfach | fehlt | Werte im Weltzustand pro Fraktion/NPC | 1 | niedrig | P1 |
| 63 | Begleiter zeitweise | ja | Orders-System vorhanden | ja | 1 | niedrig | P1 |
| 64 | Quests mit mehreren Lösungswegen | ja | lineare Task-Ketten, Quest-Tags | Verzweigung über Tags + Weltzustand | Content | mittel | P0: 1 Verzweigung |
| 65 | Prolog (Auftraggeber, Siedlung, Ruine, General, Siegel, Vision) | Kapitel 1 | fehlt | ESRPG-Quests + neue Siegel-Actors + Sequencer | 4–5 | mittel | **P0** |
| 66 | Orden: Neugründung, Sitz, Ausbau, Depots | Hauptstory | fehlt | Ordenssitz = Bau-Upgrade-Stufen + Data Layers | 4 | mittel | P1 |
| 67 | Midpoint, Verräter, Finale, mehrere Enden | Hauptstory | fehlt | Flags/Zähler im Weltzustand | Content-lastig | mittel | P1/P2 |
| 68 | Weltreaktion (Flüchtlinge, Handelswege, Nester) | dynamischer im Verlauf | fehlt | globale Bedrohungsstufe → Spawn-Tabellen | 2 | mittel | P1 |
| 69 | Wissen/Lore: Bücher, Chroniken, Schwächen | ja | Journal-Notizen, `ST_InformationNotes`, Widerstände pro Schadensart | Buch-Item öffnet Notiz; Schwäche als Flag | 1 | niedrig | P0 Basis |
| 70 | Handel einfach, eine Währung | ja | Händler, `Resource_Coins` | ja | Content | niedrig | P0 |
| 71 | Musik dynamisch, Sound spielrelevant | ja | MGE-Musikmanager, ESRPG-Footsteps | ja | 1 | niedrig | P0 Basis; Geräusch-KI P2 |
| 72 | HUD klassisch | ja | vorhanden, Optik tauschen | ja | 1 | niedrig | P0 |
| 73 | Lokalisierung DE/EN | Deutsch zuerst | String Tables, kein Target | Localization Dashboard | 0,5 | niedrig | P0 |
| 74 | Konsolen später | denkbar | Legacy-Input, UI ohne Gamepad-Navigation | Enhanced Input + Common UI | 3 | mittel | P2; Architektur jetzt nicht ändern |

---

## C. Konflikte zwischen Projektstand und V1 – mit Entscheidungsvorschlag

**C.1 Gesamtlevel vs. Fertigkeiten durch Nutzung** (auch die Konsistenzfrage aus V1 §11)
- Ist: ESRPG hat `Level`/`ExtraLevel` als Attribut, XP-Abilities, Skillpunkte, `DT_Skills` mit `RequiredCharacterLevel`; die Spec vom 27.09. plante Level + Mini-Skilltree 3×3.
- Soll: keine Klassen, kein Gesamtlevel; Fortschritt über Fähigkeiten, Nutzung, Training, Bücher, Lehrer, Ausrüstung, Wissen.
- Vorschlag (konsistentes Modell ohne Charakterlevel): **Fertigkeitsstufen.** Jede Fertigkeit (V1: Nahkampf, Bogen, Überleben, Handwerk; V1-Hauptspiel dazu Schmieden, Heilkunde, Schleichen) hat eigene Erfahrung und Stufe 1–10. Erfahrung kommt aus Nutzung (Treffer mit Waffentyp, gefertigtes Rezept über die vorhandene Spalte `Experience`, gesammelte Ressourcen, Behandlungen) und aus Büchern/Lehrern (die vorhandene `BP_Ability_AddExperience_Book` bekommt einen Fertigkeits-Tag). Jede Stufe schaltet Vorteile in dieser Fertigkeit frei (ESRPG-Skills, gefiltert nach Fertigkeit, `RequiredCharacterLevel` → `RequiredSkillLevel`). Keine freien Skillpunkte. Charakterwerte Strength/Agility/… werden ausgeblendet oder aus Fertigkeiten abgeleitet. Das Level-Attribut bleibt intern auf 1 und wird nicht angezeigt.
- Nötig: Spike (1 Tag), ob die Level-Sperre in `BP_AbilitySystemComponent`/`UI_SkillTree` sauber ersetzbar ist; sonst eigene `AC_AshSkills` + eigenes Skill-UI.
- Bewertung: spielerisch die einzige Variante, die V1 §11 und §49.4 erfüllt; technisch der eine Punkt, an dem ESRPG-Kern angefasst wird → **Änderungs-Log `docs/reference/esrpg-lehren.md`** führen (Upgrade-Sicherheit).

**C.2 Witcher-Action-Kampf (27.09.) vs. Soulslike**
- Ist: ESRPG-Kombos/Blocken; Spec: „Action-Kampf mit Dodge/Block, Werte zählen“.
- Soll: langsam, schwer, taktisch, Ausdauer, Parieren, wenige Treffer entscheiden.
- Vorschlag: V1. Technisch dieselbe Basis; Unterschied = Dodge (`AC_AshDodge`, Plan), Parry-Fenster im Block (`BP_NotifyState_AshParryWindow` → Gegner taumelt), Ausdauerkosten pro Angriff/Block/Dodge über die vorhandene Ability-Cost-Pipeline, und Zahlen (Spieler 100 HP, Bandit trifft 25–35). Kein neues Kampfsystem.

**C.3 Persönlicher Manapool + Zauberbuch vs. Welt-Mana**
- Ist: `MaxMana`/`ManaRegeneration`, `UI_SpellBook`, 10 Zauber, Magie-Items Teleportation/CreateFood/CreateWater.
- Soll: Magie webt aus dem Mana der Welt; Entzug schwächt Siegel; starke Magie hat Folgen; keine Magierschule.
- Vorschlag: **Umdeutung statt Umbau.** Die ESRPG-Manaleiste = „aufgenommenes Welt-Mana“. Ihre Regeneration ist eine Funktion des Mana-Werts der aktuellen Region (0–100 im Weltzustand). Jeder Zauber zieht zusätzlich vom Regionswert ab (normal 0,1–0,5, stark 5–10) und erhöht einen „Aufmerksamkeits“-Zähler (Kreaturen suchen den Spieler). Starke Zauber setzen zusätzlich einen Status-Effekt (Erschöpfung/Verletzung). Zauberbuch bleibt als UI, wird aber nur durch Artefakte/Ruinen gefüllt. Teleportation, CreateFood, CreateWater, Meteor, Armageddon **aus den Listen entfernen** (wie die Schusswaffen); Fireball, Healing, MagicShield bleiben als Elementar-/Schutzmagie.
- Bewertung: erfüllt die Lore mechanisch mit ~2 Wochen Aufwand und lässt alle ESRPG-Zauberpfade intakt.

**C.4 Lore: Aschfall/Glut/Wiederkehrer (Vorschlag 28.09.) vs. Wesen/Siegel/Nachfahren (V1)**
- Ist: meine Vorschläge (unentschieden) in `docs/archiv/vor-umps/brainstorming/2026-09-28-vorschlaege.md`.
- Soll: V1 §24–43.
- Vorschlag: V1. Meine Lore-Vorschläge gelten als verworfen. **Behalten** wird nur die Mechanik hinter USP A („Region hat einen Zustand: befallen / umkämpft / befreit, Siedler kehren zurück“) – sie ist exakt die Umsetzung von V1 §30 (Verderbnis, Heilung sichtbar/dauerhaft/langsam) und §42 (Weltreaktion). Der Name „Ash“ ist im V1-Konzept nicht erklärt → offener Punkt (Namen sind laut §48 ohnehin offen).

**C.5 Respawn-Erklärung**
- Ist: Vorschlag „Wiederkehrer an Glutschreinen“. Soll: Respawn an sicherem Punkt, ohne Lore-Begründung.
- Vorschlag: V1 (Bett/Siedlung als Respawn über `BPI_RespawnPoint`). Ob der Respawn eine Lore-Erklärung bekommt (z. B. Nachfahren-Bindung an Siegel), bleibt offen.

**C.6 Jahreszeiten**
- Ist: Spec schließt sie aus dem Slice aus. Soll: Kernsystem.
- Vorschlag: Slice weiterhin ohne Jahreszeiten-**Optik**, aber der Wettermanager hat die Jahreszeit ab dem ersten Tag als Variable (Tageszähler / Tage pro Jahreszeit) und liefert Temperatur-Basis und Wachstumsfaktor daraus. Optik (Schnee, Laub) in P1.

**C.7 Koop-Spielerzahl**
- Ist: 2–10 (Spec, README). Soll: offen.
- Vorschlag: Slice und V1 auf **4** (Listen-Server über Steam, das funktioniert heute), Systeme für maximal **8** auslegen (Siedlung, Abstimmung, Skalierung). Dedicated Server P2 (braucht Server-Build, also Engine-Source oder Build-Tools).

**C.8 Biom-Stufen mit Boss-Toren vs. Gefahr ohne Level-Scaling**
- Vorschlag: V1. Regionen werden durch Gefahr, Vorbereitung (Kälteschutz, Ausrüstung) und Story (Siegel) erschlossen, nicht durch harte Tore. Passt zu World Partition und „eine Region nach der anderen“.

**C.9 Statik-Solver und Terraforming**
- Ist: `AC_AshStructuralIntegrity` mit Tests geplant (SPEC:58, PLAN:672); begrenztes Terraforming (27.09.).
- Soll: V1 nennt beides nicht.
- Vorschlag: **beide streichen.** Das entfernt das riskanteste geplante Eigen-System und den ersten C++-Kandidaten. Bau-Grenzen kommen aus ESRPG (Snapping, Fundamente, Bau-Sperrzonen).

**C.10 Charakter und Völker**
- Ist: MetaHuman-Spieler (Task 7). Soll: viele Völker, mehrere spielbar.
- Vorschlag: MetaHuman bleibt. V1 spielbar nur Menschen. Weitere spielbare Völker nur, wenn sie MetaHuman-basiert sind (Elfen, Halblinge über Proportionen/Ohren); Zwerge/Orks bräuchten eigene Rigs und doppelte Animationen → P2 oder NPC-only. `DA_AshRace` (Meshes, Attribute-Preset, Tags für Dialoge) von Anfang an vorsehen, damit Volk später nur Daten ist.

**C.11 Abstimmung: Mehrheit vs. Zustimmung aller**
- Vorschlag: V1 (Einstimmigkeit). `AC_AshVote`: einer schlägt vor, alle bestätigen; Zeitablauf = nicht entschieden, Dialog bleibt offen. Im Slice genau eine Abstimmung.

**C.12 Prolog-Inhalt**
- Ist: „Prolog-Quest in 3 Schritten“ + „Flüchtlinge oder Vorräte“. Soll: Banditenauftrag → verschwundener Auftraggeber → verlassene Siedlung → Rettung → Ruine → General → Artefakt → Siegel → Vision.
- Vorschlag: V1, Kette in Abschnitt F. Die Abstimmung wird in die Kette gelegt (Vorschlag dort, keine Festlegung).

**C.13 Slice-Umfang und Zeit**
- Ist: 12 Wochen. Soll: der V1-Slice (§50 F) ist größer (Questkette, Siegel, Ruine, General, Mana-Wahrnehmung, Fertigkeiten).
- Vorschlag: ehrlich **20–26 Wochen** bei 10 h/Woche, mit einem Zwischenstand „Spielschleife“ nach ~8 Wochen (Überleben + Kampf + Bauen + Koop, entspricht der alten Woche 6). Wöchentlich spielbar bleibt Pflicht.

**C.14 Kleinere Bereinigungen**
- `DT_Skills`: Firearms/Blunderbuss entfernen (wie Items). Magie-Items Teleportation/CreateFood/CreateWater aus Listen nehmen (C.3).
- Spec §4.2 First Person (zweite Kamera) vs. Plan Task 8 (SpringArm 0): Plan-Ansatz gilt.
- `Ash/Content/Ash/Spike/Demo_WP.ini` verstößt gegen die README-Regel (keine Nicht-Assets unter Content) → löschen.
- `r.Shadow.Virtual.Enable=0` bei Nanite-Assets prüfen (Task 6/Performance-Pass).
- `ServerDefaultMap` noch `Demo_Multiplayer` → `L_AshValley`.
- Content-Struktur ist seit 28.09. unentschieden und blockiert Task 7 (Pfade `/Game/Ash/Characters` usw. sind im Plan gesetzt).

---

## D. Technische Zielarchitektur (UE 5.8, Blueprint)

Grundsätze: ESRPG bleibt unter `Content/EasySurvivalRPG` möglichst unberührt; Erweiterungen als Kind-Blueprints, neue
Komponenten und Tabellenzeilen unter `Content/Ash/`; jede Änderung an ESRPG-Kern in `docs/reference/esrpg-lehren.md`.
Alle Spielregeln server-autoritativ, Zustand repliziert, Speichern über `BPI_SaveData` (nicht räumlich geladen, DEC1).

| System | Zielarchitektur |
|---|---|
| **Character** | `BP_AshPlayerCharacter` als Kind von `BP_Character_Player_Survivor` (PLAN:600); MetaHuman-Meshes, ESRPG-Animationen per IK-Retargeter (Task 7); FP/TP über `DT_StanceCameraSettings`-Zeile + `AC_AshCameraMode` (Task 8). Volk später als `DA_AshRace` (Mesh-Set, Attribute-Preset, Gameplay-Tags). |
| **Inventory** | ESRPG `BP_ContainerComponent`/`BP_HotbarComponent` unverändert. Köcher/Satteltaschen = Rucksack-Typ-Items. Kein Volumen. |
| **Equipment** | ESRPG `BP_EquipmentComponent`. Neu pro Item: `Insulation` (Kälte/Hitze) als Zeile in `DT_AshItemExt` (Erweiterungstabelle, damit `DT_Items` unangetastet bleibt). P1: Offhand-Slot (Schild) und zweite Kleidungsschicht. |
| **Survival** | ESRPG-Attribute + Status-Effekte. Neu: `AC_AshTemperature` (Plan Task 10, Eingaben: Tageszeit, Wetter, Jahreszeit, Wärmequellen `BPI_AshHeatSource`, Isolation, Unterstand) → Status-Effekte Kalt/Erfrierend/Heiß; Attribut „Müdigkeit“ (Tick, Bett mit `BedQuality`); Verletzungen als Status-Effekte (Blutung vorhanden; Wunde = −MaxHealth, Bruch = −Speed) mit Heilmittel-Items und Heilkunde-Bonus; Krankheit = Status-Effekt mit Kur. |
| **Skills** | `AC_AshSkills` (repliziert, am Charakter, gespeichert): Map `Ash.Skill.*` → {XP, Stufe}. Ereignis-Hooks: `BP_DamageSystemComponent` (Treffer → Waffen-Tag), `BP_CraftingComponent` (Rezept `Experience` → Handwerk), Sammeln (Überleben), Heilen (Heilkunde). Vorteile über ESRPG-`DT_Skills` mit `RequiredSkillLevel`; `UI_SkillTree` mit Reiter pro Fertigkeit. Ergebnis des Spikes entscheidet, ob ESRPG-Ability-System erweitert oder umgangen wird. |
| **Combat** | ESRPG-Schadenssystem + `AC_AshDodge` (Plan Task 11) + Parry-Fenster (AnimNotifyState im Block) + Ausdauerkosten (Ability-Cost-Tags) + Tuning-Tabelle `DT_AshCombatTuning`. Schilde: Slice als kombiniertes Item, P1 Offhand-Slot. |
| **AI** | ESRPG `BT_Base`-Familie. Neu: `BT_AshCreature` (Kreaturen mit Tag-Spawn nach Tageszeit/Regionszustand), `BT_AshBoss` (Phasen über Gameplay-Tags, Phasenwechsel bei HP-Schwellen), `BP_AshSpawnPoint` als Kind von `BP_SpawnPoint` mit Bedingungen (Tageszeit, Regionszustand, Bedrohungsstufe). |
| **Creatures / Generals** | `BP_AshCreature_*` als Kinder von `BP_Character_Undead`/`_Human` (Meshes: Skeleton Knight, Quadruped Fantasy, Werewolf). General = Boss + `BP_Dialogue_*` beim Annähern + Hooks in den Weltzustand (Tod → Region vorübergehend sicher, Wesen „bemerkt“ Spieler). Schwächen = Widerstände in `DT_DamageTypes` + Wissens-Flag. |
| **Quests** | ESRPG `BP_Quest_Base` + 11 Task-Komponenten. Neu: `BP_QuestTaskComponent_AshWorldState` (wartet auf Zustand: Siegel repariert, Region befreit), `BP_QuestTaskComponent_AshVote`. Verzweigung über Quest-Tags am Spieler (vorhanden) + Flags im Weltzustand. Bei Bedarf Spike „Easy Quests“ (besessen) als Ersatz – erst wenn ESRPG-Quests zu starr sind. |
| **Dialogue** | ESRPG-Dialoge (`DT_Dialogues`, `DT_DialogueReplies`). Neu: Bedingungsspalte (Fertigkeitsstufe, Ruf, Tag) an Antworten – Spike, ob als Erweiterung möglich; sonst „Dialogue Tree“ (besessen) evaluieren. Texte in `ST_Ash_*` (de/en). |
| **Reputation** | Werte im Weltzustand: Ruf pro Fraktion (Gruppe teilt ihn, weil Welt/Story geteilt sind) + Sympathie pro wichtigem NPC. `DT_Relationships` bleibt für Freund/Feind. |
| **World State** | **`BP_AshWorldState`** (Actor, vom GameMode gespawnt, repliziert, `BPI_SaveData`): Array `FAshRegionState` {RegionTag, Mana 0–100, Verderbnis 0–100, Siegelzustand, Bedrohung 0–5}, Story-Flags, Zähler (Magie-Nutzung gesamt, Generäle getötet/verschont), Ruf. Einziger Ort für Weltwahrheit; alle anderen Systeme fragen ihn. Tick pro Spielstunde vom Wettermanager. |
| **Seasons** | Teil von `BP_AshWeatherManager` (GameState-Actor, server-autoritativ): Tageszähler → Jahreszeit; liefert `TemperatureBase`, `GrowthFactor`, `DayLengthFactor`. Optik über `MPC_AshSeason` (Schnee, Laubfarbe) + Foliage-Parameter. Zeit überspringen, wenn alle Spieler im Bett. |
| **Weather** | `BP_AshWeatherManager`: `DT_AshWeather` (klar, Regen, Nebel, Sturm, Schnee) mit Gewichten pro Jahreszeit/Region; steuert Himmel (Dynamic Volumetric Sky oder MGE `BP_TimeOfDay`), Sichtweite, Temperatur-Modifikator, Feuer (Lagerfeuer geht bei Sturm aus), Niagara Regen/Schnee (MGE, M5 VFX). |
| **Mana ecology** | Regionswert im Weltzustand. Pro Spielstunde: +Regeneration (Basis × Lebendigkeit der Region) − Siegel-Entzug − Magie-Nutzung. Spieler-Manaregen = f(Regionswert). Schwellen: < 40 Pflanzen-Parameter, < 20 mehr Kreaturen, < 10 „tot“. Aufforstung/Reinigung erhöhen Lebendigkeit. Mana-Wahrnehmung: Post-Process-Material + Niagara-Adern an `BP_AshManaSource`-Actors, Toggle-Taste. |
| **Seals** | `BP_AshSeal` (Kind der ESRPG-Interaktionsbasis, nicht räumlich geladen): Zustände intakt/beschädigt/gebrochen; Reparatur benötigt `Quest_`-Item (Artefakt) und Nachfahren-Flag; startet Level Sequence (Vision); schreibt in Weltzustand; Stabilität sinkt mit Mana-Entzug. |
| **Corruption** | Ableitung aus dem Regionszustand. Sichtbar über **World-Partition-Data-Layers** (Runtime) pro Region: `DL_<Region>_Healthy`, `_Corrupted`, `_Recovering` (Foliage, Nester, Wasser-Material, Post-Process-Volume); Spawn-Tabellen pro Zustand; Zonen-Actors (ESRPG Zones) für Schaden in Nestern. |
| **Basebuilding** | ESRPG `BP_BuildingComponent` + Tabellen. Neue Bauteile als Zeilen (Meshes aus Medieval Houses/Castle/MGE). Vorlagen = Zeilen mit Ganzhaus-Meshes + Bauplan-Rezept. Besitz: Totem (Wildnis frei), Bau-Sperrzonen in Orten, Kauf hebt Sperre auf. Keine Statik, kein Terraforming. |
| **Settlement NPCs** | `BP_AshResident` (Kind von ESRPG-NPC, `BT_Human` + Orders) mit `DA_AshResident` (Name, Persönlichkeit, Geschichte, Beruf). `AC_AshSettlement` (am Siedlungs-Actor, gespeichert): Bewohnerliste, Berufe (Wache, Bauer, Sammler, Handwerker), Nahrungsverbrauch pro Tag aus Siedlungslager, Bau-Warteschlange (Bewohner „Bauen“ vollendet Geister-Bauteile aus dem Lager). Wirtschaft = Zähler, keine Ketten. World Director NPC PRO nur nach Spike. |
| **Farming** | ESRPG-Farming; Wachstum × `GrowthFactor` der Jahreszeit; Winter = 0. Tierhaltung: ESRPG-Ställe; Krankheit als Status-Effekt am Tier. |
| **Crafting** | ESRPG-Crafting; neue Stationen als Zeilen; Qualität = drei Item-Zeilen (grob/gut/meisterhaft), Auswahl über Fertigkeitsstufe beim Herstellen (`AC_AshSkills` → Rezept-Auswahl). Rezepte lernen über `BP_Ability_AddBlueprint` (Bücher, Funde). |
| **Savegame** | ESRPG-Speichersystem (Session/Settings). Weltzustand, Siegel, Siedlung, Wettermanager implementieren `BPI_SaveData`. Manuelles Speichern nur an sicheren Orten (Bett/Siedlung/Lager); Autosave-Modus aus `E_AutosaveMode`. Koop-Laden (bekannter Befund) in P0 beheben. Zellen-Speichern erst > 2.000 Save-Actors (DEC1). |
| **Multiplayer** | ESRPG-Replikation, Steam-Listen-Server, 4 Spieler (Ziel), 8 (Auslegung). Eigene Actors: Zustand auf dem Server, `RepNotify` für UI. Koop-Skalierung als Multiplikator im Spawn/Schaden nach `NumPlayers`. Dedicated Server P2. AdvancedSessions nur, wenn die ESRPG-Sessions-UI für Freundesliste nicht reicht. |
| **World Partition** | Bestätigt (DEC1). Eine Region = ein Bereich der einen Welt-Karte mit eigenen Data Layers und HLOD; Wildnis-Füllung per PCG-Graphen (Megascans-Bäume). Nicht räumlich geladen: alles mit `BPI_SaveData`, Siegel, Weltzustand, Siedlungs-Actor. Level Instances für Ruinen/Höhlen. |
| **Data Assets / Data Tables** | ESRPG-Muster (DataTables, Export in `Tools/ash_tables`) für Massen-Daten (Items, Rezepte, Bauteile, Spawns, Wetter). **Primary Data Assets** für wenige, reiche Objekte: `DA_AshRegion`, `DA_AshSeal`, `DA_AshResident`, `DA_AshRace`, `DA_AshGeneral`. |
| **Gameplay Tags** | Ja, ESRPG nutzt sie bereits. Eigener Baum `Ash.Region.*`, `Ash.Seal.*`, `Ash.Skill.*`, `Ash.Faction.*`, `Ash.Story.*`, `Ash.Weather.*`, `Ash.Creature.*` in `DT_AshGameplayTags`. |
| **GAS** | **Nein.** ESRPG hat ein eigenes Ability-System (`BP_AbilitySystemComponent`, `DT_Abilities`); GAS daneben wäre ein Neubau und braucht C++. |
| **Modular Game Features** | **Nein.** Ohne Plugin-/C++-Infrastruktur kein Nutzen für einen Solo-Entwickler; Kapitel werden über Data Layers und Quest-Flags getrennt. |
| **Lokalisierung** | Localization Target `Ash` mit Kulturen `de` (Quelle) und `en`; alle Texte über `ST_Ash_*` oder `NSLOCTEXT`. Editor bleibt Englisch. |
| **Input / Konsole** | Slice mit ESRPG-Legacy-Input (neue Aktionen in `DefaultInput.ini`). Enhanced-Input-Migration + Gamepad-UI erst P2, vor einer Konsolenfassung. |

---

## E. Solo-Dev-Risikoanalyse

| Feature | Einstufung | Begründung / Vereinfachung für V1 |
|---|---|---|
| Große Open World, viele Biome | **sehr riskant** | Jede handgebaute Region kostet 6–10 Wochen. V1: 2–3 Regionen (Tal, Hochland/Schnee, eine dritte nach Story), PCG-Wildnis, Reisezeit statt km². „Sehr groß“ ist ein Ziel für Kapitel-Updates nach V1. |
| Survival tief | ambitioniert | Realistisch, wenn es Status-Effekte bleiben: Hunger, Durst, Temperatur, Müdigkeit, Blutung, Verderben (P0); Krankheit, Wunde/Bruch (P1). **Streichen:** Volumen, echte Trefferzonen. |
| Freie Bauwelt | realistisch | ESRPG kann es. Ohne Statik/Terraforming. |
| Siedlungsmanagement | **sehr riskant** | Neu, viel KI und UI. V1: 3–5 Bewohner, 3 Berufe, Nahrungszähler, Wachen über Orders. Bauhilfe P1. Keine Produktionsketten. |
| Persistenter Koop | realistisch (2–4) | ESRPG-Basis, bereits getestet. Risiken: Koop-Laden (offen), MetaHuman-Performance mit 4 Spielern, eigene Actors sauber replizieren. Dedicated Server P2. |
| Dynamische Jahreszeiten | ambitioniert | Zahlen sind billig, Optik teuer. V1: Zahlen + Schnee-Parameter + Laub-Farbe; kein vollständiger Foliage-Wechsel. |
| Ökologie / Mana | realistisch in Zahlenform | Regionswerte + Schwellen sind klein. Teuer wird nur die Optik → Data Layers mit 3 Zuständen pro Region, nicht stufenlos. |
| Weltveränderung sichtbar | realistisch | Data Layers + Spawn-Tabellen. Dauerhaft und gespeichert über den Weltzustand. |
| Viele Völker | **sehr riskant** | Jedes nicht-MetaHuman-Volk verdoppelt Animationen. V1: Menschen; P2: 1–2 MetaHuman-Varianten. NPC-Völker nur als Meshes ohne Spielbarkeit. |
| 40–70 h Story | **sehr riskant** | Ein Kapitel mit Quests, Dialogen, Orten ≈ 2–3 Monate Solo. V1 = Prolog + Kapitel 1 (5–8 h) als „Early Access“-Kern; weitere Kapitel als Updates. |
| Viele Questpfade | ambitioniert | Maximal 2 Lösungswege pro Schlüsselquest; Skill-Optionen in Dialogen sind billig, ganze Alternativpfade nicht. |
| Reittiere | ambitioniert | Horse Starter Kit + Inventar am Tier; P1. |
| Karren, Boote | **sehr riskant** | Physik im Multiplayer. P2; Karren ggf. als Packtier vereinfachen. |
| Freiklettern | **sehr riskant** | Neues Bewegungssystem. Ersatz: Mantling/Vault aus GASP (P1). |
| Schleichen, Diebstahl, Recht | riskant | P2, stark vereinfacht (verbotene Zonen, Wachen reagieren auf Sicht, Kopfgeld als Zahl). |
| Bosse mit Phasen, sprechende Generäle | realistisch | BT + Tags + Dialog. Teuer ist nur Inszenierung/Animation. |
| MetaHuman + Nanite + 4 Spieler bei 60 FPS | mittel | Task-7-Abnahme prüft es; Rückfall Manny/Quinn (SPEC:138). VSM-Einstellung prüfen. |
| ESRPG unter 5.8 | mittel | Zwei bekannte Brüche; ESRPG-Update auf eine 5.8-Fassung prüfen, bevor Kern-Änderungen (C.1) beginnen. |

---

## F. Vertical Slice „Der verschwundene Auftraggeber“

Ziel: 2–3 Stunden Inhalt, die die Identität zeigen (Überleben + fordernder Kampf + Siegel/Mana + Koop), spielbar mit 1–4 Spielern
über Steam, 60 FPS in 1440p. Koop bleibt im Slice, weil die Basis es heute schon kann.

**Region:** Startregion (Arbeitsname „Tal“, `L_AshValley` aus MGE), ca. 1,5 × 1,5 km: Dorf (MGE), Wald (Megascans/ProceduralBiomes),
Banditenlager, verlassene Siedlung (MGE-Ruinen oder Medieval Village), überwucherte Ruine mit Innenraum (Medieval Dungeon als Level Instance),
ein Siegel in der Ruine. Fluss (Water-Plugin).

**Systeme im Slice:**
1. FP/TP-Wechsel, MetaHuman-Spieler (2 Presets, Mann/Frau), keine Völkerwahl.
2. Überleben: Hunger, Durst, Temperatur (Kälte nachts/bei Regen), Müdigkeit, Blutung, Verderben; Lagerfeuer, Bett.
3. Sammeln/Jagen: Holz (2 Arten), Stein, 2 Erze, 3 Kräuter, Beeren; Wolf und Wildschwein/Hirsch (Animal Variety Pack); Zerlegen mit Messer; Angeln bleibt ESRPG-Standard.
4. Crafting: Werkbank, Lagerfeuer, Mörser; ~25 Rezepte (Werkzeuge, 5 Waffen, Verbände, Trank, Kleidung mit Isolation).
5. Bauen: ESRPG-Holzset (Fundament, Wand, Tür, Dach, Treppe), Kiste, Bett, Lagerfeuer, Zaun; frei in der Wildnis, gesperrt im Dorf.
6. Fertigkeiten durch Nutzung: Nahkampf, Bogen, Überleben, Handwerk; je 2–3 Vorteile.
7. Kampf: Ausdauer, Dodge, Block, Parry-Fenster, tödlich (3–4 Treffer); Waffen: Schwert(+Schild), Axt, Speer, Bogen, Dolch.
8. Gegner: Bandit (Nahkampf), Bandit (Bogen), Banditenführer; Wolf; 2 „alte Kreaturen“ (Skeleton Knight Modular als hohle Wächter, eine Quadruped-Kreatur); **ein General** (Boss, 2 Phasen, spricht einen Satz vor dem Kampf).
9. Weltzustand: eine Region mit Mana-Wert; Mana-Wahrnehmung (Toggle) nach dem Erwachen; ein Siegel (beschädigt → repariert); Vision als 30–45-s-Sequenz.
10. Magie: nach dem Erwachen genau ein Zauber (Heilung oder Funke), der sichtbar Welt-Mana zieht.
11. Quests/Dialoge/Journal: ESRPG; NPCs: Händler, Wirt, Heiler, Auftraggeber; eine Gruppen-Abstimmung (einstimmig).
12. Tag/Nacht + Wetter (klar, Regen, Nebel); Zeit überspringen, wenn alle schlafen.
13. Tod: Respawn im Bett/Dorf, Teil der Ausrüstung im Grab; Speichern/Laden (auch im Koop); Autosave.
14. Deutsch/Englisch über String Tables; HUD in eigener Optik.

**Questkette (Vorschlag, Namen sind Platzhalter):**
1. Auftrag im Dorf: Banditen aus dem Lager vertreiben (Kampf-Tutorial, Loot glaubwürdig).
2. Rückkehr: Auftraggeber verschwunden; Pergament mit Symbol + Hinweis (Journal-Notiz).
3. Verlassene Siedlung finden (nicht auf der Karte; Interest Point mit Radius, Landmarken).
4. Spuren des Auftraggebers → Lager der Kreaturen → Befreiung (schwer verletzt; Heilkunde/Verbände).
   *Abstimmung (Vorschlag):* ihn sofort zur Ruine begleiten lassen (er hilft mit Wissen, stirbt aber bei Fehlern) **oder** erst ins Dorf bringen (sicher, kostet einen Tag, Kreaturen verstärken die Ruine).
5. Am Siegel-Ort: erste Mana-Wahrnehmung, Siegel reagiert → Zauberfähigkeit erwacht.
6. Ruine: Kreaturen, Chronik-Fragmente (Journal), General als Boss → Artefakt.
7. Siegel reparieren → Vision (Sequencer) → Auftraggeber erklärt: mehrere Siegel, Spieler ist Nachfahre.
8. Ausblick: Karte mit Hinweis auf die Ordensruine (Ende des Slice).

**Nicht im Slice:** Jahreszeiten-Optik, Reittiere, Siedlungsverwaltung, Ruf, Schleichen/Recht, Orden, weitere Völker,
Boote/Karren/Klettern, Schnellreise, Karten-Aufdecken, Qualitätsstufen, Kleidungsschichten, Schwierigkeitsgrade, Dedicated Server.

**Abnahme:** 1–4 Spieler spielen die Kette in 2–3 h durch, ohne Absturz, mit Speichern/Laden im Koop; Kampf fühlt sich fordernd, aber fair an;
Siegel/Mana ist verständlich ohne Erklärung außerhalb des Spiels; 60 FPS.

---

## G. Roadmap

### P0 – Vertical Slice (20–26 Wochen ab jetzt, Reihenfolge = Abhängigkeiten)

| # | Paket | Baut auf | Wochen |
|---|---|---|---|
| 0 | Entscheidungen (dieses Dokument, Content-Struktur), Spec/Plan v2 | – | 0,5 |
| 1 | Task 6 abschließen: `L_AshValley` spielbar, Ressourcen, Koop-Test, `week-02` | – | 1 |
| 2 | Task 7 MetaHuman-Spieler + Retargeting | 1 | 2 |
| 3 | Task 8 First Person | 2 | 1 |
| 4 | Spikes (je ≤ 1 Tag): Fertigkeiten ohne Level in ESRPG; Data-Layer-Umschaltung + Speichern; Dialog-Bedingungen; ESRPG-5.8-Update | 1 | 1 |
| 5 | Überleben-Content: Ressourcen, Rezepte, Werkzeuge, Kleidung mit Isolation | 1 | 2 |
| 6 | Wettermanager (Tag/Nacht, Wetter, Jahreszeit als Variable), Temperatur, Müdigkeit, Schlafen überspringt Zeit | 5 | 2 |
| 7 | Kampf: Dodge, Parry, Ausdauer, Tuning; 5 Waffen; Banditen + Wolf | 3 | 3 |
| 8 | Bauen (ESRPG-Set, Dorf-Sperrzone), Grab-Regel, Speicher-Sperre, Koop-Laden-Fix | 1 | 1 |
| — | **Zwischenstand „Spielschleife“** (Überleben + Kampf + Bauen + Koop, 20 min) | 5–8 | ~ Woche 12 |
| 9 | Fertigkeiten durch Nutzung (4 Fertigkeiten, Vorteile, UI) | 4, 7 | 2 |
| 10 | Weltzustand, Siegel, Mana-Wahrnehmung, 1 Zauber mit Welt-Mana | 4, 6 | 3 |
| 11 | Ruine (Level Instance), 2 Kreaturen, General mit Phasen | 7, 10 | 3 |
| 12 | Questkette, Dialoge, NPCs, Abstimmung, Vision-Sequenz, Journal | 10, 11 | 3 |
| 13 | Politur: HUD-Optik, Menü, Lokalisierung DE/EN, Performance (VSM), Automation-Tests | alle | 2 |
| 14 | Freundes-Test, Bugfix, Tag `slice-01` | 13 | 2 |

### P1 – Hauptspiel Kapitel 1 (nach dem Slice, Reihenfolge nach Nutzen)

Ordensruine als Sitz (Upgrade-Stufen, Data Layers) → Siedlung klein (Bewohner, Berufe, Wachen, Bauhilfe) → Jahreszeiten-Optik + Farming/Tierhaltung mit Jahreszeit →
Ruf + Dialog-Bedingungen voll → Qualitätsstufen, Offhand-Slot, Kleidungsschichten, alle Stationen → Reittiere → zweite Region (Hochland/Schnee) mit Verderbnis-Zuständen →
Weltreaktion (Bedrohungsstufe) → Schnellreise (Kutsche), Karten-Aufdecken → Schwierigkeitsgrade → Kapitel-1-Quests, weitere Generäle, Verräter-Einführung.

### P2 – Ausbau

Weitere Regionen/Biome (Sumpf, Küste, Inseln, Unterwelt) → Boote → Karren (oder Packtiere) → Schleichen/Diebstahl/Recht vereinfacht →
weitere spielbare Völker (MetaHuman-basiert) → Dedicated Server → Enhanced Input + Gamepad-UI → Konsolen → Midpoint/Finale/Enden → Hardcore-Modus → Voice.

---

## H. Nächste Schritte (maximal 10)

1. **Nutzer:** Abschnitt C lesen und kippen, was nicht passt (besonders C.1, C.3, C.7, C.9, C.13).
2. **Nutzer:** Content-Struktur entscheiden (`docs/proposals/2026-09-28-content-struktur.md`, 4 Fragen) – blockiert Task 7.
3. **Claude:** Spec v2 + Plan v2 schreiben (Slice aus F, Pakete aus G); alte Slice-Punkte Level/Statik/Terraforming streichen; `LORE/`-Dokument nach `docs/konzept/` übernehmen und committen.
4. **Claude:** Task 6 abschließen (GameMode-Override, PlayerStarts Dorfplatz, ESRPG-Ressourcen, `ServerDefaultMap`, `Demo_WP.ini` löschen, Koop-Test, Tag `week-02`).
5. **Claude:** Spike „Fertigkeiten ohne Level“ in ESRPG (1 Tag): Level-Sperre in `UI_SkillTree`/Ability-System lesen, Umleitung testen → Entscheidung `docs/decisions/0002-fertigkeiten.md`.
6. **Claude:** Spike „Data Layers + Speichern“ (½ Tag): Runtime-Data-Layer auf `L_AshValley` umschalten, speichern, laden.
7. **Claude:** Spike „Dialog-Bedingungen“ (½ Tag): `STR_DialogueReply`/`BP_Dialogue_Base` lesen; Entscheidung ESRPG erweitern oder Dialogue Tree.
8. **Nutzer:** ESRPG-Version prüfen (Fab-Bibliothek: gibt es eine 5.8-Fassung?) und ggf. Update-Weg mit Claude planen, bevor C.1 umgesetzt wird.
9. **Claude:** Task 7 MetaHuman, dann Task 8 First Person (wie im Plan, unverändert gültig).
10. **Claude:** `docs/reference/esrpg-lehren.md` anlegen und ab der ersten Kern-Änderung führen.

---

## I. Offene Punkte (nicht entschieden)

Aus V1 §48 unverändert offen: Hauptfigur-Persönlichkeit, Zahl der Siegel, alle Namen (Welt, Reiche, Völker, Generäle, Orden, Artefakte),
Ursache des Erstkontakts, Hintergrundzweck des Banditenauftrags, maximale Koop-Zahl (Vorschlag C.7), Bewohner-Permadeath, Camping,
Vertonung, Endgame, Kapitelzahl, Umgang mit Magiebegabten, Preis spezieller Magie, Siedlung vs. politische Fraktion, Tiefe der Siedlungswirtschaft,
Anzahl spielbarer Völker, Berufe-Liste, Zauberliste, Lore-Begriffe.

Neu aus dieser Analyse:
- Bedeutung des Titels „Ash“ in der V1-Lore.
- Lore-Erklärung für den Respawn (oder bewusst keine).
- Inhalt der einen Slice-Abstimmung (Vorschlag in F.4).
- Zeitplan-Realität: 20–26 Wochen für den Slice akzeptabel?
- Schild im Slice als kombiniertes Item akzeptabel?
- World Director NPC PRO / Easy Quests / Dialogue Tree: nur nach Spikes, keine Vorentscheidung.
