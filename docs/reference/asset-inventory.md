# Asset- & Vorlagen-Inventar

> Stand: 2026-09-27 · erstellt per Read-only-Scan (nichts wurde verändert)
> Zweck: Überblick, welche vorhandenen Vorlagen, Assets und Projekte für **Game** (realistisches UE-5.8-Koop-Survival-RPG, Dark High Fantasy) nutzbar sind.

> **Neu 12.11.:** Die Paket-Sammlung liegt jetzt sortiert in `J:\Assets` (deutsche Hauptordner). Katalog dazu: `docs/reference/asset-katalog-j/` (zuerst `Asset-Paketkatalog.html`). Große Suchdateien (Dateinamenindex 30 MB, Bauteile im Detail, Suchkarte, JSON-Protokolle) liegen nur in `C:\Users\s7eve\Documents\Codex\2026-11-12\ich\outputs`. Pfade weiter unten können veraltet sein.

## ⚠️ Lizenz-Hinweis (vor jeder kommerziellen Nutzung prüfen)

Für den Steam-Verkauf muss **jedes** Asset über das eigene Konto lizenziert sein (Fab / Epic Marketplace / Hersteller).

| Befund | Betroffen | Status |
|---|---|---|
| Datei `UNITYUNREAL.COM - get more!.url` im Archiv → typisches Zeichen einer Raubkopie-Quelle | `E:\wetransfer_animations-zip_2024-01-09_2209.zip` (Sword & Shield, Bow Mocap, Traversal, Demon, Zombie, FPP Melee, Brutal Axe Shield, Resource Gathering) | ❓ Besitz über Fab-Bibliothek bestätigen |
| Keine Lizenz-/Readme-Dateien | Brushify, ProceduralBiomes, Animal_pack_ultra, AdventureAnimset, OpenWorldAnimset/Locomotion, MocapCMU, Food_Pack_01, VFX-Packs (M5VFX, Realistic Starter VFX, sA_Megapack), AS-Studios-Importe | ❓ mit Fab-Bibliothek abgleichen |
| UMSP enthält Synty-Studios-Assets (Credits) | UMSP V5/V6 | ✅ UMSP von S7even gekauft (bestätigt 30.09.2026); Synty-Meshes vor Nutzung einzeln prüfen (das Wettersystem enthält keine Meshes) |
| MetaHumans nur innerhalb Unreal Engine nutzbar | `G:\Fresh\...\MetaHumans` | ✅ ok für UE-Spiel |
| AdvancedSessions: MIT-Lizenz | diverse Kopien | ✅ ok |

---

## 1. Hauptvorlagen

### UMSP – Ultimate Multiplayer Survival Pack V6 (Dreamrise Studios)
- **Beste Kopie:** `E:\Unreal Projekte Clean\UMSP` (V6, sauber, Engine 5.8 zugeordnet) · Doku: `E:\UMSP_Documentation_V6.pdf`
- **Typ:** reines Blueprint-Projekt, kein C++, kein GAS · 0,75 GB · 4 Maps (kein World Partition)
- **Thema/Grafik:** modern-postapokalyptisch (Zombies, Schusswaffen, Autos), Synty-Low-Poly, UE4-Skelett, kein Nanite → **passt optisch nicht**
- **Stark (als Referenz):** Tag/Nacht + Wetter + Jahreszeiten (`BP_MultiplayerDynamicWeatherManager`, `DT_Weather`, `S_Season_Settings`), Temperatur-Zonen, Quests (`DT_Missions`), Dialoge + Händler (`DT_Dialogues`, `DT_ShopList`), 3 Skilltrees, Farming mit Wachstumsstufen, Crafting inkl. Schmelzofen, FP/TP-Kamera, Todes-Beutel + Wiederbelebung, durchgängig repliziert
- **Schwach:** Kampf (2 Angriffe, kein Ausweichen/Parieren), keine Magie/Reittiere/Statik/Terraforming, Steam in V6 **nicht** fertig angebunden, ~1.500 Assets aus UE4, Legacy-Input, Cheat-anfällige Movement-Flags
- **Kopien:** V5-Kopien (`E:`/`G:\UMSPV5__5_53_Metahuman_Steam`, `…5_54_Metahuman`) und `G:\0_SoloProject` = Standard ohne eigene Spielarbeit. `G:\Fresh` = + MetaHuman „Ash“, Intro-Video. `G:\Inferno` = + ALS, Kletter-Pack, Steam-Pack, Building-Extension.
- **Add-ons:** `E:\Projekte Clean Saves\UMSP\` (SteamPack_V5, ClimbingPack, ModularBuildingExtensionUE5, AdvancedSessions-Zips), `E:\UMSPV5_Patch.zip`
- **Urteil:** 📘 **Referenz & Bauplan, nicht Code-Basis**

### Easy Survival RPG V5 (Easy Systems)
- **Beste Kopie:** `E:\Unreal Projekte Clean\EasySurvivalRPGV5` · Doku (v4): `F:\UnrealAssets\Templates\Easy Survival RPG v 4 5.0\…\Features List.pdf`, `Patch Notes.pdf`, `Road Map.pdf`
- **Typ:** reines Blueprint-Projekt, kein C++, eigenes BP-Ability-System (kein GAS) · 0,9 GB · 4.575 Assets
- **Thema/Grafik:** stilisiert Low-Poly, tropisch/Piraten, Schusswaffen → **passt optisch nicht**
- **Stark (als Referenz):** sauberer Server-RPC-Multiplayer (124 Server-RPCs), Inventar/Hotbar/Ausrüstung/Gewicht, Crafting-Stationen mit Warteschlange + Haltbarkeit + Verderb, Bauen mit Snap + Support-Check + Chaos-Zerstörung + Schlösser/Claim-Totem, Skilltree + Zauberbuch (9 Zauber), Quests (11 Task-Komponenten) + Dialoge + Journal + Handel, Fraktions-KI mit Begleitern, Farming, Angeln, Zucht, MP-Speichern
- **Schwach:** kein Tag/Nacht/Wetter/Temperatur, kein First-Person, kein Ausweichen, keine Reittiere, kein World Partition, riesige monolithische Blueprints (`BP_Character_Player` 7,8 MB)
- **Eigene Arbeit gefunden:** `E:\Projekte Clean Saves\EasySurvivalRPG\RPG_Survival` (v4, UE 5.2) – + Brushify, ProceduralBiomes, `0_Alpha` (NewWorld-Map, Regen/Schnee-Niagara), umgezielte Animationen, AdvancedSessions, Shipping-Build
- **Urteil:** 📘 **Referenz für die RPG-Schicht** (Quests, Dialoge, Skilltree, Zauber, Datenstrukturen) – **nicht mit UMSP fusionieren** (inkompatible Item-/Inventar-/Speichersysteme)

---

## 2. Top-Assets für Game

| # | Asset | Pfad | Nutzen | Integration |
|---|---|---|---|---|
| 1 | **Brushify** (komplett, 20,9 GB) | `G:\UnrealProjects\Brushify\Content\Brushify` | Landschafts-Brushes für alle 4 Biome, 44 Horizont-Bergmeshes, Auto-Landschaftsmaterial, Himmel/Nebel/Wasser | Landmass-Plugin nötig; Material nutzt alte Tessellation → anpassen; Nanite aktivieren |
| 2 | **ProceduralBiomes** (5,2 GB) | `E:\Projekte Clean Saves\EasySurvivalRPG\RPG_Survival\Content\ProceduralBiomes` | Nordische Wälder (Birke, Kiefer, Eiche…), Büsche, Felsen, Landschafts-Layer, prozedurale Foliage | UE 5.2, teils Nanite ✅ – **ideal fürs erste Tal** |
| 3 | **Animal_pack_ultra** (~30 Tiere) | `G:\UE_Share\Alive-Surviveinprogress\Backup\ASStudiosUE5.2\Content\Animal_pack_ultra` | Bär, Wolf, Hirsch, Wildschwein, Nutztiere, Fische → Jagd, Angeln, Zähmen | UE 4.18, ältere Qualität · **einzige Kopie – sichern!** |
| 4 | **Pferd + Reiter-Animationen** | `G:\UE_Share\AS_Studios_Survival\AS_Studios_Survival_5_2\Content\AAlpha\Characters\Animals\Horse` | Reittiere (Auf-/Absteigen, Gangarten, Sprung) | Reiter-Anims auf UE5-Skelett retargeten |
| 5 | **Mittelalterliche Bauteile** | `…\AAlpha\Meshes\BuildParts` | Palisaden, Tore, Türme, Holz-/Steinbau, Werkbänke, Möbel, Truhen | kein Nanite; Unterordner `Buildings` (modern) weglassen |
| 6 | **Wald-/Schnee-Foliage** | `…\AAlpha\Meshes\Foliage`, `…\Content\0_Import\Clean` | Bäume, Winterwald, Felsen, Beerensträucher | kein Nanite; Scrap/Trains/Explosive weglassen |
| 7 | **Primitive Waffen & Werkzeuge** | `…\AAlpha\Meshes\Equip` | Bogen, Pfeile, Armbrust, Eisen-/Stein-Werkzeuge & -Waffen | Schusswaffen weglassen |
| 8 | **Ressourcen/Nahrung** | `…\0_Import\Ressourcen`, `…\AAlpha\Meshes\Consumable`, `…\0_Import\Food_Pack_01` | Felle, Seile, Holz, Brot, Fleisch, Gemüse | moderne Snacks weglassen |
| 9 | **Survival-Sounds** (~850) | `…\AAlpha\Effects\audio` | Ambiente, Tiere, Schritte, Bauen, UI, Musik | Dschungel/Hai weglassen |
| 10 | **AdventureAnimset** | `G:\UnrealProjects\Animations\Content\AdventureAnimset` | Schwert, Bogen, Treffer, Tod | UE4-Skelett → retargeten |
| 11 | **OpenWorldAnimset / -Locomotion** | `G:\UnrealProjects\Animations\Content\OpenWorld*` | Klettern, Leitern, Schwimmen, Rollen; Locomotion (UE5-Skelett!) | teils UE4 → retargeten |
| 12 | **VFX** | `E:\Projekte Clean Saves\Scar001\Content\FX` | Niagara-Feuer, Blut, Zerstörung, Glühwürmchen, Fußspuren; stilisierte Magie als Platzhalter | UE 5.1 |
| 13 | **MetaHumans** (Ash, Kevin) | `G:\Fresh\UMSPV5__5_53_Metahuman_Steam\Content\MetaHumans` | realistische Menschen-Basis für NPCs/Charaktererstellung | MHC 3.1.0 |
| 14 | **MocapCMU-InPlace** (730 Clips) | `G:\UnrealProjects\Animations\Content\MocapCMU-InPlace` | NPC-Alltagsanimationen | nummeriert → kuratieren |
| 15 | **WeTransfer-Animationen** | `E:\wetransfer_animations-zip_2024-01-09_2209.zip` | Schwert & Schild, Bogen, Traversal, Dämon (Boss?), Untote | ⚠️ **Lizenz klären, sonst nicht verwenden** |

## 3. Weitere Projekte (G:/E:)

| Projekt | Pfad | Inhalt | Wert |
|---|---|---|---|
| AS Studios Survival (eigenes, UMSP-basiert, UE 5.2) | `G:\UE_Share\AS_Studios_Survival\AS_Studios_Survival_5_2` | `AAlpha` = Haupt-Fundgrube (siehe oben), WP-Maps (TheIsland, NewMap, DemoMap) · GitHub `S7even86/AS_Studios_Survival` | Hoch (Asset-Quelle) |
| Alive_Survive (UE 5.4) | `G:\UE_Share\Alive_Survive\ASStudiosUE5.2` | späterer Zweig, meist Duplikate · GitHub `fischkopf1290/Alive_Survive` | Mittel |
| Alive-Survive (Backup) | `G:\UE_Share\Alive-Surviveinprogress\Backup\ASStudiosUE5.2` | nur wegen Animal_pack_ultra | Hoch (Einzelstück) |
| Scar001 (TP_FP_Survival, UE 5.3) | `E:\Projekte Clean Saves\Scar001` | VFX, Animationen, rohe MocapOnline-FBX | Mittel |
| ALS V4 | `G:\UnrealProjects\ALSystem` | Locomotion-Referenz (beste Einzelkopie) | Niedrig–Mittel |
| `G:\UnrealAssets` | – | **leer** | – |

## 4. Nicht verwenden (Thema passt nicht)

Schusswaffen & Feuerwaffen-Animationen (Rifle/Pistol-Packs, FPS_Weapons_Pack), moderne Gebäude/Fahrzeuge/Züge/Schrott, moderne Charaktere (Survivor, Soldat, PMC, Zombies), Wurfwaffen (Granaten, Molotow, Minen), Gym-/Yoga-Animationen, Car-Interact-Animationen, Brushify Mars/Mond/Tropisch, OldWest-Materialien, moderne Snacks, `Riverology_Plugin` (leer).

## 5. Plugins

| Plugin | Stand | Hinweis für 5.8 |
|---|---|---|
| AdvancedSessions / AdvancedSteamSessions (MIT) | 5.1 / 5.4 (u. a. `E:\Plugins\Steam\AdvancedSessions-5-4.zip`) | alte Binaries laden nicht → neu kompilieren oder in C++ direkt OnlineSubsystemSteam nutzen |
| ApexDestruction | Legacy (UE4) | durch Chaos ersetzen |
| Landmass | Engine-Plugin | nötig für Brushify-Brushes |

## 6. Allgemeine Integrationshinweise

- Fast alle Animationen liegen auf dem **UE4-Mannequin-Skelett** → mit dem **IK Retargeter** auf UE5-Manny/MetaHuman übertragen.
- Inhalte aus UE 4.18–4.27 müssen über ein UE5-Projekt geöffnet & neu gespeichert werden (4.27-Packs ggf. erst 4.27→5.x).
- Nur ProceduralBiomes ist teilweise Nanite-fähig; übrige Meshes: Nanite aktivieren bzw. LODs prüfen (Foliage mit Masken vorsichtig testen).
- Keines der Pakete enthält eigenen C++-Code.

---

## 7. Laufwerke I: und F:

Umfang: `F:\UnrealAssets` enthält etwa 324 GB in Ordnern und etwa 16 GB Archive, die Spiele-Ordner auf I: etwa 150 GB. Keines der Projekte hat eigenen C++-Code. C++ steckt nur in den Plugins Riverology und Oceanology sowie in den Archiven von Motion Symphony und IWALS.

### Top-Funde

| # | Asset | Pfad | Nutzen |
|---|---|---|---|
| 1 | ⭐ **Medieval Game Environment** (UE 5.3, 21 GB) | `I:\MedievalGameEnvironment` | **Beste Basis für das erste Tal.** Enthält eine **World-Partition**-Dorfkarte (`MedievalVillage_P_WP` mit DataLayers und HLOD) und Nanite-Megascans (152 von 179 Meshes). Dazu Mauern, Burgmauer, Schmiede, Palisade, Gräber, Farm (Brunnen, Windmühle, Vogelscheuche), Strohdachhäuser, Wald und 19 Pflanzenarten, außerdem Ambiente-Audio, Tageszeit-Blueprint und VFX. Die `.uproject` ist als „Samples“ markiert, vermutlich Epics kostenloses Quixel-Sample. Das lässt sich über Fab prüfen. |
| 2 | **Elite Landscapes** (23,5 GB) | `I:\Import5_2\Content\Elite_Landscapes` | 24 Landschaften: Täler, felsige Wiesen, Hügel, Wüste, jeweils mit und ohne Lumen, dazu Heightmaps |
| 3 | **ProceduralBiomes** (weitere Kopie) | `I:\Import5_2\Content\ProceduralBiomes` | nordische Wälder, teils Nanite |
| 4 | **Leaf Tree Forest Biome** | `F:\UnrealAssets\Landscape\Envoirment\Leaf Tree Forest Biome` | Laubwald. Die 4.27-Kopie enthält zusätzlich einen **Winterwald** für das Schnee-Biom |
| 5 | **The Forest V1.5** (Archiv) | `F:\UnrealAssets\The Forest V1.5 4.26.zip` | Mammutbäume, Farne, Felsen, Fluss und See, Nebel |
| 6 | **Swamp** (Archiv) | `F:\UnrealAssets\Swamp.rar` | direkt passend fürs **Sumpf-Biom** |
| 7 | **The_Island 5.0** (32 GB) | `F:\UnrealAssets\Templates\The_Island 5.0` | Megascans in 8K mit Nanite: Vulkan-Klippen, Eis, Schnee und **MedievalDungeon** (Krypta, Mausoleum) |
| 8 | **Modular Medieval** und **Village Houses** | `F:\UnrealAssets\Modular medieval asset pack`, `…\Village Houses Modular Pack` | Burg, Stadt und 692 modulare Hausteile für Siedlungen |
| 9 | **Undead Pack** und **Modular Skeleton** (Archive) | `F:\UnrealAssets\Mesh\Chars\` | Goblin, Ghul, Lich, Skelette als **Gegner für den Slice** |
| 10 | **Monster** | Creature Devourer und 56 Creature Animations (`I:\UnrealAssets\Animations`), Ripper Dog (`F:` Wurzel), Demon Anims | Kandidaten für Monster und den Boss |
| 11 | **Nahkampf-Animationen** | Sword & Shield Animset Pro, SwordAnimsetPro, Essential Sword & Shield, Brutal Axe Shield, **FPP Melee Animset** (First-Person), Two Sword | Schwert und Schild in First- **und** Third-Person |
| 12 | **Bogen-Set** | Archer Animset Pro, Bow MocapAnimPack, **LongBow Pack 5.0**, Adventure Game Animset | kompletter Bogen-Satz |
| 13 | **Sammeln und Klettern** | Resource Gathering und Ultimate Traversal (im WeTransfer-Ordner) | Survival-Animationen |
| 14 | **Wasser** | Riverology 5.2, Oceanology 5.1.3 (C++-Plugins), LakeSideCabin (Hütte, Steg, **Boot**) | Flüsse, Meer, Boote. Plugins für 5.8 neu kompilieren |
| 15 | **Landschafts-Werkzeuge** | Brushify (F:-Kopie vollständig), CGDealers AutoMaterial RVT, Unreal_PCG_Forest_Pro | Auto-Material und prozeduraler Wald |
| 16 | **Charakter-Basis** | Hairstyles Pack Female, Male Mega Realistic Character Pack | Haare, Augen und Haut für die Charaktererstellung. Die Kleidung ist modern |
| 17 | **Kleintiere mit KI** | `I:\Templates\clean\Small Animal Behavior Pack…zip` | Kaninchen, Eichhörnchen, Ratte |

### Vorlagen als Referenz (alle in Blueprints)

| Vorlage | Pfad | Passende Systeme | Multiplayer | Referenzwert |
|---|---|---|---|---|
| **Hyper Combat Framework v2** | `F:\UnrealAssets\Templates\Hyper` | Kombos, Zielerfassung, **Ausweichen**, Blocken. Schwert, Schwert mit Schild, Doppelschwert, Bogen, **Stab (Magie)**. Attribute inkl. Temperatur, Ausrüstung, Crafting, Loot, Level, Schwimmen, KI | ✅ | **Hoch.** Beste Vorlage für das **Kampfsystem**. Weitere Hyper-Module als Archive: Building, Choppable Trees, Skills, Swimming | ⚠️ *Korrektur 01.10.: Stab ist reiner Nahkampf, Bewertung höchstens „nur Ideen“ – siehe `docs/reference/hyper-pakete.md`.*
| **RPG System All-In-One** | `F:\UnrealAssets\Templates\RPG System - All-In-One (5.0)` | Quests (Log, Tracker, Belohnungen), **Magie** (Blitz, Meteor, Tornado), Skilltree, Crafting, Händler, Begleiter, Party | ✅ | **Hoch.** Quests, Skills, Magie |
| **Survival Game Kit V2** | `F:\UnrealAssets\Templates\Survival Game Kit V2\…5.1` (SmartAI auf I:) | Bauen, Crafting mit Warteschlange, Kochen, Ressourcen, Hunger und Durst, Speichern, Server-Browser | ✅ | **Hoch.** Survival und Bauen |
| Modern RPG Bundle | `F:\…\Modern RPG BUNDLE v6.1 (5.2)` | Dialoge, Quests, Skilltree, Klettern, Schleichen | ✅ | Mittel. Dialog-Referenz |
| MMO Kit | `F:\…\MMO Kit (5.1)` | Dedicated-Server-Architektur, Charaktererstellung, AbilitySystemComponent | ✅ | Mittel |
| RPG Inventory & Interaction | `F:\…\RPG Inventory and Interaction System 4.26 v1.6` | Inventar, Haltbarkeit, Zufallsbeute, Fähigkeitenbaum | ❌ | Mittel–Hoch. UI- und Datendesign |
| ThirdPersonArchery | `I:\ThirdPersonArchery` | Bogenvarianten, Pfeil-Aufsammeln, Köcher | teilweise | Mittel–Hoch. Bogenschießen |
| Advanced Fishing Template | `F:\…\Advanced Fishing Template` | Angeln mit Seltenheiten | ❌ | Mittel |
| RPG_Tutorial_Series | `I:\RPG_Tutorial_Series` | Questgeber, Dialoge, Boss-KI (einfach und lesbar) | ❌ | Mittel |

### ⚠️ Lizenz: großflächiges Problem
In **etwa 25 Paketen** liegen `.url`-Verknüpfungen zu **game-asset.info, game-asset.net, game-asset.cc bzw. unitystr.com**. Das sind Weiterverbreitungs-Seiten, keine offiziellen Quellen. Betroffen sind u. a.:
- Leaf Tree Forest Biome
- Modular Medieval, Village Houses
- The Forest, Swamp
- Modular Skeleton, Creature Devourer
- Archer Animset Pro, Adventure Game Animset
- Advanced Fishing Template, Modern RPG Bundle, RPG Inventory & Interaction

Im Abandoned-City-Pack liegt zusätzlich eine VK-Gruppen-Notiz: „kommerzielle Nutzung erfordert Kauf bei Epic“. **Diese Pakete dürfen nur ins verkaufte Spiel, wenn sie in der eigenen Fab-Bibliothek liegen.**

### Duplikate
Gelöscht wurde nichts. Die wichtigsten Duplikate:

- **Brushify** liegt mehrfach vor: entpackt auf F: (vollständig), als `.rar` und als 11-teiliges `.rar` auf F:, teilweise entpackt und doppelt als Archiv auf `I:\Templates`. Behalten sollte man die entpackte F:-Kopie, die übrigen etwa **97 GB sind redundant**.
- **Weitere Pakete gibt es jeweils entpackt und als Archiv**, z. B. Hyper, Riverology, Oceanology, Orca, Samurai, LongBow, Archer, Male Mega, Modern RPG, MMO Kit und RPG AIO. Die entpackte Fassung genügt.
- **Die Kopien in `I:\Import5_2`** sind UE-5.2-Neuspeicherungen von F:-Paketen, z. B. Animal Pack Ultra, Devourer und die Zombies.
- **Survival Game Kit V2:** Am besten ist die 5.1-Kopie auf F:, dazu SmartAI aus `I:\Templates`.
- **Leaf Tree Forest Biome:** die 5.3-Kopie für den Wald, WinterForest aus der 4.27-Kopie.
- **The_Island:** Die Kopien haben unterschiedlichen Inhalt. Infinity-Blade-Inhalte stecken in der alten Kopie, Megascans und Dungeon in der 5.0-Kopie.

### Nicht relevant
Postapokalyptische und moderne Umgebungen (City, Supermarket, Industrial, Military Base usw.), Unterwasser, Low-Poly, moderne Charaktere, Zombies, alle Schusswaffen und Militär-Gegenstände, Shooter-Vorlagen (TPSCS, Third Person Remastered, MCO), BOQOLA, Mythril2D (Unity), Tutorial-Projekte.

Zu **UMSP** gibt es auf I: und F: keine eigene Projektkopie, nur `I:\Saves2024\UMSPV5_Patch.zip`, die Doku und `F:\UnrealAssets\ModularBuildingExtensionUE5.zip`.

## 8. GitHub (S7even86)

**Kernergebnis:** In keinem Repo steckt selbst geschriebener C++-Code. Alle Projekte sind Blueprint-Projekte auf Basis von Marketplace-Vorlagen, dazu kommen eigene Anpassungen. Die Commit-Nachrichten sagen kaum etwas aus (meist „1“ oder Versionsnummern). Die Kennzeichnung „C++“ auf GitHub kommt nur vom Quellcode des Drittanbieter-Plugins AdvancedSessions. Kein Repo nutzt Git LFS: Dateien über 100 MB wurden per `.gitignore` ausgeschlossen, die Stände sind also unvollständig.

**Entwicklungslinie:** ue5_exchange (Dez 2023, handgebaut) → ASS_Survival (SurvivalGameKitV2) → AS_Studios_Survival (UMSP). Parallel lief Fantasy (EasySurvivalRPG) → Backup (Snapshot) → Alive-Survive → fischkopf1290/Alive_Survive (letzter Stand, Mai 2024).

| Repo | Basis | UE | Zeitraum | Eigenes, lokal nicht vorhanden? | Wert |
|---|---|---|---|---|---|
| **S7even86/Fantasy** | EasySurvivalRPG v4 („AS Survival“) | 5.2 | Jan 2024 | ✅ ca. 9 GB | **Mittel** |
| **S7even86/ASS_Survival** | SurvivalGameKitV2, SmartAI, ArcherySystem, PlayerFarmingSystem | 5.3 | Dez 2023 | ✅ 15,7 GB | **Mittel** |
| fischkopf1290/ue5_exchange | eigenes ThirdPerson-Projekt „TP_FP_Survival“ | 5.3 | Dez 2023 | ✅ 14 GB | Niedrig–Mittel |
| S7even86/AS_Studios_Survival | UMSP, ALS, Brushify | 5.2 | Jan 2024 | ❌ lokal identisch bzw. weiter (ca. 100 nicht committete Änderungen) | Niedrig |
| S7even86/Alive-Survive | UMSP, ALS | 5.2 | Jan–Feb 2024 | ❌ lokal identisch bzw. weiter | Niedrig |
| fischkopf1290/Alive_Survive | UMSP, ALS, IconMakerV2 | 5.2 | Feb–Mai 2024 | ❌ lokal identisch | Niedrig |
| S7even86/Backup | Teil-Snapshot von Fantasy und AS_Studios | 5.2 | Jan 2024 | nur ca. 1,2 GB, davon 878 Sounds | Niedrig |
| fischkopf1290/ue5new | – | – | – | leer | – |

### Fantasy: lohnende Teile
- **`RPG_Survival/Content/0_Import/Ship`:** 901 mittelalterliche Requisiten, z. B. Taverne, Karren, Laternen, Fässer, Schwerter, Folterinstrumente, Boote und Leuchtturm-Insel. **Das ist der fantasy-tauglichste Fund überhaupt.**
- **`0_Import/Mining`:** Erz-Felsen-Materialien für Kohle, Kupfer, Eisen, Silber und Gold.
- **`0_Alpha/Items/Equip`:** Bögen, Langbögen, Schwerter, Stein- und Metallwerkzeuge.
- **`0_Alpha/Animations/Human`:** Bogen-Animationen (Aim Offsets und Fortbewegung) sowie Zweihand-Angriffe und -Block.
- **`0_Import/Animatios`:** Essential Sword & Shield, Bow Mocap und OpenWorldAnimset. ⚠️ Das sind dieselben Pakete wie im WeTransfer-Archiv, also gilt auch hier die offene Lizenzfrage.
- **Nicht übernehmen:** die Charaktere (modern) und die angepassten EasySurvivalRPG-Blueprints.

### ASS_Survival: lohnende Teile
- **`AS_Survival/Content/Tamplates/Medieval_Environment`:** Medieval Houses Vol2 mit 8 Wikinger-Häusern, Brücken, Unterständen und Real_Landscape.
- **`Armor`:** Bronze-Plattenrüstung.
- **`ArcherySystem/Assets`:** Bogenschießen.
- **`PlayerFarmingSystem`:** Landwirtschaft.
- **`Animations/CloseCombatAnimSet`** und **`MCO_Mocap_Basics`.**
- Die `changelog.txt` dokumentiert, was schon umgesetzt war: Raster-Inventar, Kochen, Ofen, SmartAI mit fliehenden bzw. angreifenden Hirschen, Soldaten und einem **Magier-Gegner**.

### ue5_exchange: lohnende Teile
- **`Animal_pack_ultra`:** zweite Quelle für die Tiere.
- **`Arbeitsplatz/TP_FP_Survival/Content/FX/sA_Megapack_v1`:** Skill-, Eis- und Projektil-Effekte, gut als Magie-Platzhalter.
- **`M5VFXVOL2`** und **`A_Surface_Footstep`.**

### Abholen, ohne 12 bis 30 GB zu klonen
Weil kein LFS genutzt wird, genügt ein Teil-Klon:

```bash
git clone --filter=blob:none --sparse <repo-url>
git sparse-checkout set <pfad>
```

Oft ist es aber **sauberer, die Marketplace-Pakete direkt aus der eigenen Fab-Bibliothek neu in das UE-5.8-Projekt zu laden**. Dann ist auch die Lizenz eindeutig belegt.

**Spiel-Logik aus diesen Repos wird nicht übernommen.** Sie besteht aus Blueprints, die fest an UMSP, EasySurvivalRPG bzw. SurvivalGameKitV2 gebunden sind.

---

## 9. Nachtrag 2026-09-28 (Zweit-Scan: Fab, Laufwerke, Repos, alte Projekte)

Quelle: drei Read-only-Scans am 28.09., Details in `docs/archiv/vor-umps/analysis/2026-09-28-fragerunde-konzept-v1.md` (4.14, 4.17a–c). Neue Fab-CSVs: `docs/fab-library/*_2026-09-28.csv`.

**Lizenz-Regel (Nutzer, 28.09.):** Pakete mit unsicherer Lizenz (❓/⚠️) dürfen in der Entwicklung als Platzhalter dienen, **müssen aber vor dem Release ersetzt sein**. Die Release-Checkliste prüft diese Liste.

### Korrekturen an diesem Dokument
- „575 Titel“ → **532** (Legacy- und Fab-Einträge desselben Produkts zusammengeführt; entspricht `vaultItems=532`).
- `Weather System` (Frey) ist nur bis UE 4.27 → **nicht verwenden**.
- `Game Animation Sample` (GASP) ist **nicht** in der Bibliothek → kostenlos auf Fab beziehen.
- `I:\RPG_Tutorial_Series` existiert nicht; richtig: `I:\Templates\RPG_Tutorial_Series_Git\RPG_Tutorial_Series_Git` (Zips auf I: und F:).
- §1/§2: `0_Alpha/Effects/NS_Rain`, `NS_Snow` sind **Kopien aus ProceduralBiomes**, keine eigene Arbeit. Die „umgezielten Animationen“ in ESRPG v4 stammen aus den Hersteller-Patches (`7. v4.0 - Jess`, `8. v4.0 - Undead`). Scar001 enthält **keine** selbst gebauten Niagara-Systeme.
- §2 Nr. 4 (AAlpha-Pferd): bleibt ❓; Reittiere kommen aus dem Horse Starter Kit (Fab ✅, 5.8).

### Eigene Arbeit (belegt, übernehmbar)
- Karten: `E:\Projekte Clean Saves\EasySurvivalRPG\RPG_Survival\Content\0_Alpha\Maps\NewWorld.umap` (braucht Brushify ❌), `G:\UE_Share\AS_Studios_Survival\…\AAlpha\Maps\TheIsland.umap` und `NewMap.umap` (WP, an UMSP/AAlpha gebunden).
- Item-Icons (~43, selbst gerendert): `…\AS_Studios_Survival_5_2\Content\AAlpha\Meshes\Icons\`, Repo ASS_Survival `AS_Survival/Content/Alpha/Meshes/Icons/`.
- AS-Studios-Branding: `Splash\*`, `SM_ASStudio_Logo`, `Movies\AS_Unreal_Intro.mp4`.
- MetaSounds: Repo ASS_Survival `Content/Audio/Bow/MS_Bow_Shoot`, `Audio/Sword_Hits/MS_SwordHit` (Waves ❓).
- Kleinkram: `BP_AS_WaterPlane`, `BP_DrinkingVolume` (Fantasy), RenderTarget-Charakteransicht (Alive_Survive).
- Nur Referenz (an Vorlagen gebunden): ESRPG `BP_Weapon_BasicBow`/`ABP_Bow1`, geänderte `UI_MainMenu`/`UI_SessionsMenu`; UMSP `BP_As_*` Bauteile; SGK `BP_ASPSaveSystem`, `AS_ItemList`.

### Herkunft geklärt
- **Fantasy `0_Import/Ship` (901 Meshes):** kein einzelnes Pack, sondern ~15 kleine Prop-Packs eines nicht namentlich belegbaren Anbieters (Importpfade `Baskic`, `milos`, `Filip`, `pc`, `Agnieszka`, 2022–2023; Serien `SM_Pirate_*`, `SM_Medieval_Weapons_*`, `SM_Medieval_Cart_*`, „Paket_Boats_01_LA“, „PACKS/33- wooden beams“). Keiner der Pack-Namen in der Fab-Bibliothek → **❓ ohne Kaufnachweis nicht verwenden.** *Nachtrag 01.10.:* Der Anbieter ist PackDev. Dieselben Importpfade stecken in den besessenen PackDev-Packs „Ultimate Ship Package / 110+ Assets“ (im Lager als `Ship`, `Barrels`, `Wood_Beam`, `Rocks`, ✅) und „Dungeon Environment“. Teile der Altkopie sind damit über diese Käufe belegt; die übrigen der 901 Meshes bleiben ❓ (Details `docs/reference/lager-lizenzen.md`). Neue Nutzung nur aus dem Lager-Download, nicht aus der Altkopie.
- **ASS_Survival `Content/Armor` (Bronze-Rüstung):** aus „UE5 RPG Tutorial Series – Resources“ (`armor.fbx`, 2023-09) → Tutorial-Ressource, **❓ nicht verwenden**.

### Fab-Bibliothek (Stand 28.09.)
- Keine neuen Käufe seit 27.09. **134 Titel zeigen jetzt UE 5.8**, darunter ESRPG V5, Easy Building System V10, Replicated Building System, Easy Quests, Ultimate Farming, Dynamic Volumetric Sky, Horse Starter Kit, World Director NPC PRO, Mega Magic VFX, Medieval Houses Vol 2, Procedural Biomes, Stone Pine Forest, Third Person Archery, Fantasy Characters Pack, Lyra, Electronic Nodes.
- Nicht 5.8 (sequenziell migrieren): Close Combat Animset 5.6, MAE Oak Forest 5.7, Skeleton Knight Modular 5.7, Quadruped Fantasy Creatures 5.5, Animal Variety Pack 5.5, Dialogue Tree 5.4, MoveIt 5.3, MGE 5.3.
- **Übersehen, sofort 5.8-tauglich:** Modular Lost Ruins Kit, Modular Medieval Town with Interior, Modular Old Town, Ithris Cemetery, UCreate Gothic Cathedral, Watermills, Countryside Windmills & Barns, [VP] Temples of Cambodia, Fantasy Interior Environment, Soul: Cave, Mediterranean Coast, Water Materials, Clouds & Skies, Clouds Lighting System, Good SKY, Slay Animation Sample, Electric Dreams Env (PCG), Crowd Simulation System Pro, Defender Animated Dialogue System, Moore's RPG Template, Stats & Achievements Integration, Did it hit (Trace), Replicated Grab System, Procedural Spline Walls, Free Fantasy Weapon Sample Pack, ROG Modular Medieval Accessories and Robes, Adventure Character/Female, Primitive Characters, VFX Bundle 2, Luos's Eight elements, Blink and Dash VFX, Character Body FX, Basic Pickups VFX, Line Of Sight (Schleichen), Advanced Flock System (Fische), MAUT, Environments Bundle 6 Maps, Workshop Tools And Props.
- **Übersehen, ≤ 5.4 (neu speichern):** Project-Nature-Serie (20 Pakete: Spruce Forest, Fern, Foliage, Ground Foliage, Meadow Flowers, Grass Library, Conifer Bushes, Wild Berries, Forest Landscape Materials, interactive Open World Foliage, Dynamic Ivy, Tree Bark …), Harrington-Lab-Sumpf-Brushes (11), Quixel Forest Floors/Path/Undergrowth/Meadow/Lush Plants, Craft Resources Icons, Cloudscape Seasons (5.1), Ancient Golem, Dungeon Lamps, Sunset Medieval Brick Buildings (5.2), VaultIt.
- **Ohne Engine-Angabe (im Launcher öffnen):** Medieval Castle, Medieval Village, Dragon Cave, Werewolf, Combat Magic Animations, Dodge It Component, [SCANS] Ruined Crypt, Atlantis Ruins, Sewer Dungeon, Dark Ruins, Old Mine, Dwarven City, White castle, Dark Knight, Paladin RPG Set, Pack of tree ents, Laketown, Abandoned Lighthouse Island, Melee Weapon Aura VFX, RPG Crafting & Environment VFX, Ultimate Difficulty Scaling, LXR Light Detection.
- **Lücken in der Bibliothek:** kein Fantasy-HUD/Icon-Kit, keine Mittelalter-SFX (Waffen, Ambiente), keine MetaHuman-Kleidung/Grooms, kein Sessions-/Steam-Plugin (AdvancedSessions bleibt GitHub), kein Schwert-&-Schild-/Parier-Animset, kein Bootsfahr-System, kein Speicher-/Lokalisierungs-Plugin.
- Lizenztyp steht nicht im Cache → `fab_library.json` per Browser-Konsole (Research §4.2) bleibt nötig.

### Laufwerke (Stand 28.09.)
- **Keine neuen Asset-Pakete seit 27.09.**
- Im Inventar fehlten (Relevanz hoch/mittel): `F:\UnrealAssets\Templates\The_Island\Content\{SoulCave, AnimalVarietyPack (Krähe, Hirsch, Fuchs, Schwein, Wolf), GoodSky, InfinityBladeIceLands/GrassLands/Weapons/Effects}`; `I:\MedievalGameEnvironment\Content\ThirdParty\PN_interactiveSpruceForest` (722 MB); `F:\UnrealAssets\Templates\Hyper\{Mineable Rocks v2, Equipment Manager v2, Attribute Manager, Interactive Foliage, Scalable Interaction}`; `E:\Projekte Clean Saves\EasySurvivalRPG\8. v4.0 - Undead`; `F:\UnrealAssets\Animations\{Mobility Basic MoCap v27B2, Fight Animations Pack (5.0), 105 Zombie Animations Mocap 4.27}`; `I:\UnrealAssets\Animations\{Character Interaction 4.18, MovementAnimsetPro}`; `F:\UnrealAssets\world partition maps` (Heightmap-Kacheln); `F:\UnrealAssets\Templates\Moore's RPG Template 5.1.7z`. Alle bis auf die Epic-Gratispakete ❓ (Fab-Abgleich).
- **Saubere Lizenz belegt:** `F:\UnrealAssets\base_bow.zip` und `stone_cutting_tool.zip` (CC-BY 4.0, Namensnennung), `I:\Templates\clean\UE5Landscape_v2.zip` (Unreal Sensei, kommerziell in UE ok), Fab-Downloads UMSP V6 / ESRPG V5 (`VaultCache\FabLibrary\listings_v1.db`).
- Weitere ⚠️-Funde (game-asset.info-`.url`): Village Houses Modular Pack, Modular medieval asset pack, Leaf Tree Forest Biome, Advanced Fishing Template, Character Wound System, Creature Devourer.
- Launcher-Format (`data\` + `manifest`) ist **kein** Besitznachweis.

### Repos (Stand 28.09.)
- Keine Commits seit 27.09. außer `S7even86/Ash`. Nicht in §8: `S7even86/ATLAS` (Python-KI-Assistent, kein Spielprojekt) und `fischkopf1290/ue5` (leer, **öffentlich** → privat stellen oder löschen).

### Lizenzabgleich mit `fab_library.json` (28.09., 632 Einträge, Datei `docs/fab-library/fab_library_2026-09-28.csv`)

Lizenztypen laut Fab: **Personal / Professional / UE Marketplace License** = kommerzielle Nutzung in eigenen Spielen erlaubt (Personal bis 100 k $ Jahresumsatz, danach Professional); **CC-BY 4.0** = erlaubt mit Namensnennung (14 Titel, u. a. `Dialogue Tree and Quest System`, `Dark Fantasy Bundle 01`, `Fantasy Music Collection FREE`, `Free Action RPG Music Pack`, `Omni NPC System`, `Gothic props (pack 1)`, `FREE Sword + Animation`, `HighPoly Tree Model` → Credits-Liste führen).

**Jetzt ✅ belegt (vorher ❓):** Procedural Biomes, Food Pack 01, M5 VFX Vol2, Realistic Starter VFX Vol2, Surface Footstep System, Niagara Footstep VFX, ANIMAL VARIETY PACK, AFRICAN ANIMALS PACK, Ultimate Multiplayer Survival Pack V6 (Dreamrise; Synty-Anteil bleibt intern), Easy Survival RPG V5, Medieval Village Megascans Sample (= MGE), Game Animation Sample (GASP, heute bezogen), Slay Animation Sample, Modular Lost Ruins Kit, Modular Medieval Town with Interior, Crowd Simulation System Pro, Defender Dialogue System, Did it hit, Line Of Sight, Luos's Eight elements, Free Fantasy Weapon Sample Pack, ROG Medieval Robes, Skeleton Knight Modular, Quadruped Fantasy Creatures, Werewolf (Personal), Close Combat Animset, Combat Magic Animations (Professional), Third Person Archery, Horse Starter Kit, Mega Magic VFX, Medieval Dungeon, Fantasy Characters Pack, Dodge It Component (Professional), Project-Nature-Serie, Soul: Cave, Infinity Blade (6), Good SKY, Dynamic Volumetric Sky, Easy Quests, Dialogue Tree, World Director NPC PRO, Ultimate Farming, Stone Pine Forest, MAE Oak Forest, Sound Phenomenon Fantasy Orchestra, Craft Resources Icons, Moore's RPG Template, Workshop Tools And Props Barrels Boxes, Pirate (Charakter), Abandoned Lighthouse Island, Gathering Resources - Advanced System.

**❌ Nicht in der Bibliothek → nicht verwenden, vor Release ersetzen (falls als Platzhalter genutzt):** alle WeTransfer-Sets (Essential Sword & Shield, Bow Mocap, Traversal, Demon, Zombie, FPP Melee, Brutal Axe Shield, Resource Gathering Anims), AdventureAnimset, OpenWorldAnimset/Locomotion, MocapCMU, MovementAnimsetPro, SwordAnimsetPro, Two Sword AnimSet, Brushify, Hairstyles Pack Female, sA Megapack, Scavengers Loot Pack, Modular medieval asset pack, Village Houses Modular Pack, Leaf Tree Forest Biome, Advanced Fishing Template, Character Wound System, Creature Devourer / 56 Creature Anims / Ripper Dog, Animal_pack_ultra, Synty-Pakete, Hyper-Pakete (Mineable Rocks, Equipment Manager …), die ~15 Prop-Packs aus `0_Import/Ship` (Tavern, Torture, Wooden Beams, Carts, Buckets, Ropes, Lanterns, Boats, Medieval Weapons), `Content/Armor` (Tutorial), RPG System AIO, SGK V2, Hyper Combat, Modern RPG Bundle.

**Neu seit dem Launcher-Cache (heute bezogen, „Personal“):** ca. 100 Gratis-Titel vom 28.09., darunter Game Animation Sample, MetaHuman Crowd Sample, Zombie Animation Pack: Standard, Viking Village, ElderBoom Hollow Medieval Village, Megaplants (European Beech/Aspen/Spindle/Hornbeam, English Oak, Huckleberry Oak), MHC Groom „Nomad Wave Undercut“, Deadly Creatures SFX, Dark Fantasy Bundle 01 (CC-BY), Gothic props (CC-BY), Fantasy Music Collection FREE (CC-BY). Vor Nutzung Engine-Version im Launcher prüfen.

### Fab-Pakete im Projekt (Stand 30.09., `Ash/Content/Vendor/`, nicht versioniert)

Wiederherstellung: im Epic Launcher bzw. Fab-Fenster „Add to Project“ → Ordner aus dem Content-Wurzelordner nach `Content/Vendor/<Ordner>/` schieben (Editor zu); die `[CoreRedirects]` in `Ash/Config/DefaultEngine.ini` biegen die alten Pfade um. Prüfung: `Tools/archiv-altes-ash/check_vendor_packs.py` („VENDOR CHECK PASSED“). Danach `Tools/archiv-altes-ash/fix_vendor_collision.py` (MGE) erneut ausführen.

| Paket (Fab) | Ordner unter `Vendor/` | Fab-Version | Assets | Größe | Lizenz |
|---|---|---|---|---|---|
| Medieval Game Environment | `MedievalGameEnvironment/` | 5.3 | – | 17 GB | ✅ |
| Free Fantasy Weapon Sample Pack | `Weapon_Pack/` | 5.8 | 155 | 1,2 GB | ✅ |
| MAE Oak Forest | `MAEOakForest/` | 5.7 | 482 | 4,5 GB | ✅ |
| Temperate Vegetation: Wild Berries | `PN_WildBerries/` | 5.4 | 153 | 635 MB | ✅ |
| Modular Lost Ruins Kit | `ModularLostRuinKit/` | 5.8 | 356 | 1,4 GB | ✅ |
| Food Pack 01 | `Food_Pack_01/` | 5.3 | 347 | 885 MB | ✅ |
| Craft Resources Icons | `CraftResourcesIcons/` | 5.4 | 432 | 83 MB | ✅ |
| Fantasy Interior Environment | `FantasyInterior01/` | 5.8 | 852 | 3,4 GB | ✅ |
| Basic Pickaxe | `BasicPickaxe/` | ? | 7 | 11 MB | „Personal“ → Release-Liste |

Hersteller-Eigenheiten (kein Fehler des Umzugs): MAE-Wind-Symbole (`BP/Wind/Geometry/Icon_*`) ohne Material (Verweis auf nicht mitgelieferten Pfad); Food Pack enthält einen leeren Redirector `Materials/T_Food_Veg_Corn_01`; einzelne Materialien nennen Fremdpfade (`Ranger_Weapon_Pack`, `MAEPineForest`, `FoodItems`).
