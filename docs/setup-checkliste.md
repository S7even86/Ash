# Setup-Checkliste: Werkzeuge, Plugins, Assets

> Stand: 2026-09-27 · UE 5.8.3 unter `G:\Unreal Engine\UE_5.8` · Windows 11
> Regel: Assets, die **nicht** in deiner Epic/Fab-Bibliothek liegen, gelten nur als **Platzhalter** (🟡) und werden vor dem Release ersetzt oder gekauft.

## Teil A: Was ich brauche, um mit Blueprints zu arbeiten

Das ist die Pflicht-Liste. Ohne A1 bis A3 kann ich den Editor nicht steuern.

| # | Was | Wo / wie | Status |
|---|---|---|---|
| A1 | **Unreal MCP** aktivieren | Editor → *Edit → Plugins* → suchen „Unreal MCP“ → Enabled. Danach **„All Toolsets“** ebenfalls aktivieren (zieht Toolset Registry, Python Editor Script Plugin, Editor Scripting Utilities automatisch mit). Editor neu starten. | ☐ |
| A2 | MCP-Server automatisch starten | *Edit → Editor Preferences → Plugins → Model Context Protocol* → **Auto Start Server** an, Port 8000, Pfad `/mcp` belassen. Prüfen: Konsole (`~`) → `ModelContextProtocol.StartServer` meldet den Start. | ☐ |
| A3 | Claude-Code-Konfiguration erzeugen | Konsole → `ModelContextProtocol.GenerateClientConfig ClaudeCode`. Das schreibt eine `.mcp.json` ins Projekt (`http://127.0.0.1:8000/mcp`). Alternativ sage ich dir den Befehl für die Kommandozeile. | ☐ |
| A4 | **Epics Claude-Code-Plugin „Unreal Engine Skills“** aktivieren | In Claude Code: Plugin-Katalog (Anthropic Directory) → „Unreal Engine Skills“ (Epic Games, v3.0.4) → aktivieren. Git for Windows ist bereits installiert (wird für den Session-Hook gebraucht). | ☐ |
| A5 | Python Remote Execution (Rückfallweg) | *Edit → Project Settings → Plugins → Python* → **Enable Remote Execution** an. Multicast-Gruppe `239.0.0.1:6766` belassen. | ☐ |
| A6 | Git LFS fürs Projekt | Einmalig in PowerShell: `git lfs install`. Ich lege die `.gitattributes` (`*.uasset`, `*.umap` u. a.) an, sobald das Projekt steht. | ☐ |
| A7 | Vor jeder Sitzung mit mir | Projekt speichern, `git commit`. Ich arbeite nie mit `--dangerously-skip-permissions`. Ein Editor pro Sitzung. | Regel |

**Nicht jetzt nötig:** Visual Studio 2022 Build Tools (nur wenn wir C++ oder Community-MCP-Plugins einsetzen), Semantic Search (braucht OpenAI-kompatiblen API-Schlüssel), Community-MCPs wie VibeUE oder db-lyon/ue-mcp (nur falls Epics Blueprint-Werkzeuge nicht reichen).

## Teil B: Engine-Plugins für das Spiel

Alle sind in UE 5.8.3 enthalten und werden im Projekt unter *Edit → Plugins* eingeschaltet.

| Plugin | Zweck | Wann |
|---|---|---|
| **Online Subsystem Steam** | Steam-Koop (Test-AppID 480, später eigene) | Projektstart |
| **Advanced Sessions** + **Advanced Steam Sessions** (mordentral, MIT) | Session-Suche, Freundesliste, Einladungen in Blueprints. 5.8.2-Binaries: https://vreue4.com/advanced-sessions-binaries , Quelle: https://github.com/mordentral/AdvancedSessionsPlugin . ESRPG bringt eigene Session-Knoten mit; Advanced Sessions nur, falls die nicht reichen | bei Bedarf |
| **World Partition** | Ist Kern-Engine, kein Plugin. Neue Level als „Open World“ anlegen oder per *Tools → Convert Level* umstellen | Projektstart |
| **Procedural Content Generation (PCG)** | Wald und Vegetation verteilen | Welt-Aufbau |
| **Water** | Flüsse, Seen, Boote | Welt-Aufbau |
| **Landmass** | Landschafts-Brushes (Brushify ist 🟡 Platzhalter; besessene Alternative: Landscape Pro 2.0) | Welt-Aufbau |
| **MetaHuman** (Plugin + SDK) | Realistische Menschen für NPCs und Charaktererstellung. „MetaHuman Plugin“ ist in deiner Bibliothek | Charaktere |
| **Gameplay Abilities (GAS)** | Nur falls wir Werte und Fähigkeiten auf GAS umstellen. ESRPG hat ein eigenes System | später, optional |
| **Fab** und **Quixel Bridge** | Bereits installiert (Fab 0.0.17, Bridge 2025.0.1) | vorhanden |
| **Electronic Nodes** | Komfort: schönere Blueprint-Verbindungen. In deiner Bibliothek und im Engine-Ordner `Plugins\Marketplace` | optional |

## Teil C: Assets aus deiner Bibliothek (✅ besessen) vorbereiten

Über den Epic Games Launcher → *Fab-Bibliothek* bzw. Fab-Fenster im Editor → **Add to Project**. Hinweis: Seit 5.7 blockiert Fab „Add to Project“, wenn ein Paket nicht für 5.8 freigegeben ist. Workaround: in ein Projekt der letzten freigegebenen Version laden, Projekt auf 5.8 heben, dann in unser Projekt migrieren.

| Priorität | Asset | Wofür |
|---|---|---|
| 1 | **Easy Survival RPG V5** (liegt schon im VaultCache) | Kandidat für das Fundament |
| 1 | **Ultimate Multiplayer Survival Pack V6** (liegt schon im VaultCache) | Wetter, Jahreszeiten, Temperatur, Quests als Referenz und Bausteine |
| 1 | **Medieval Game Environment** (Quixel; liegt auf `I:\MedievalGameEnvironment`) | Basis für das Tal, World-Partition-Karte, Nanite |
| 1 | **Procedural Biomes** · **Elite Landscapes Bundle** | Wald, Landschaft |
| 2 | **Easy Building System V10** (gleicher Hersteller wie ESRPG) | Bauen |
| 2 | **Weather System** · **Dynamic Volumetric Sky** | Wetter, Tag/Nacht |
| 2 | **Horse Starter Kit** | Reittiere |
| 2 | **Easy Quests** · **Dialogue Tree** | Quests, Dialoge (Vergleich mit ESRPG-Bordmitteln) |
| 2 | **Ultimate Farming** | Landwirtschaft |
| 2 | **World Director NPC PRO** | NPC-Simulation für die lebendige Welt |
| 2 | **Game Animation Sample (GASP)** · **MoveIt! Multiplayer Locomotion V2** | Fortbewegung, Klettern |
| 3 | **Medieval Houses Modular Vol 2** · **Medieval Castle** · **Medieval Village** · **Modular Medieval Town with Interior** | Siedlung |
| 3 | **Fantasy Characters (Pack)** · **Skeleton Knight Modular** · **Quadruped Fantasy Creatures** · **„Werewolf“** · **Dragon Cave** | Gegner, Boss, Kreaturen |
| 3 | **Combat Magic Animations** · **Mega Magic VFX Bundle** · **M5 VFX Vol2** · **Realistic Starter VFX** · **Niagara Footstep VFX** | Magie, Effekte |
| 3 | **MetaHumans** · **Male Mega Realistic**? (nein: 🟡) | Menschen |
| 3 | **Megascans** (Medieval Tools, Forest Floors, Fantasy Fort, Trees) · **Stone Pine Forest** · **MAE Oak Forest** · **Landscape Mountains** · **Lava Field** · **Moab Desert** | Biome |
| 3 | **Sound Phenomenon Fantasy Orchestra** · **Infinity Blade** (Effekte, Waffen) · **Animal Variety Pack** · **Third Person Archery** · **Close Combat Animset** | Musik, Waffen, Tiere, Bogen |

## Teil D: Platzhalter (🟡, nicht in der Bibliothek)

Dürfen während der Entwicklung genutzt werden, müssen vor Release ersetzt oder gekauft werden. Ich führe sie im Asset-Inventar mit Status 🟡:
Brushify · Animal Pack Ultra · Leaf Tree Forest Biome · The Forest · Swamp · Village Houses · Modular medieval asset pack · Undead Pack · Modular Skeleton · Devourer · Ripper Dog · alle Schwert-/Schild-/Bogen-/Traversal-Animationspakete (Sword & Shield Animset Pro, SwordAnimsetPro, Essential Sword & Shield, Brutal Axe Shield, Bow Mocap, Archer Animset Pro, LongBow Pack, Adventure Game Animset, Resource Gathering, Ultimate Traversal, Demon Anims, FPP Melee, Open World Animset, OWLS, MocapCMU, Orca, Movement Animset Pro, Two Sword, Fight Animations, Samurai) · Hyper Combat Framework · RPG System AIO · Survival Game Kit V2 · Modern RPG Bundle · SmartAI · Advanced Fishing Template · RPG Inventory & Interaction · Advanced Inventory & Weapon · Riverology · Oceanology · Male Mega Realistic · Hairstyles Female · Small Animal Behavior Pack.

## Teil E: Konten und Sonstiges

| Was | Wann |
|---|---|
| **Steamworks-Partnerkonto** (100 $ einmalig, eigene AppID) | Erst für öffentliche Tests; bis dahin Test-AppID 480 |
| **Fab-Export für Lizenztypen** (Browser-Schnipsel, Abschnitt 4.2 der Recherche) → `G:\Game\docs\fab-library\fab_library.json` | Wenn du 2 Minuten hast; klärt „Legacy“ vs. „Standard“ pro Paket |
| **Epic Developer Assistant** (Editor-Plugin „AI Assistant“) | Optional, für dich als zweite Meinung im Editor; nicht für meine Arbeit nötig |
