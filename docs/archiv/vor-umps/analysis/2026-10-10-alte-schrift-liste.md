# Alte ESRPG-Schrift in Widget-Vorlagen – Liste (10.10.2026)

Nur gelesen, nichts geändert. Gesucht: Textblöcke mit der Schrift `F_ESRPG__RU_EN__Font` in den **Vorlagen** aller 159 Widget-Blueprints
unter `/Game/EasySurvivalRPG` und `/Game/Ash` (Editor-Stand, nicht im Spiel). **Wichtig:** Viele ESRPG-Vorlagen werden im Spiel zur
Laufzeit umgefärbt (Restyle/Sweep in `Tools/add_windows.mjs`, statische Umstellung in `Tools/restyle_esrpg_templates.mjs`) – ein Eintrag
hier heißt nicht, dass der Spieler die alte Schrift sieht. Was S7even im Spiel gesehen hat, ist seit 10.10. behoben (Block 6/7).

Ergebnis: **76 Widget-Blueprints** mit alter Schrift in der Vorlage (Zahl = Textblöcke).

## Ash-eigene Widgets (sollten die Ash-Schrift fest in der Vorlage haben)
- `/Game/Ash/UI/WBP_AshLumenOption` – 1 Textblöcke
- `/Game/Ash/UI/WBP_AshProfessions` – 7 Textblöcke
- `/Game/Ash/UI/WBP_AshWaterStorageContainer` – 1 Textblöcke
- `/Game/Ash/UI/WBP_AshWellContainer` – 1 Textblöcke
- `/Game/Ash/UI/WBP_AshWorkbenchContainer` – 1 Textblöcke
- `/Game/Ash/UI/Windows/WBP_AshStyleProbe` – 5 Textblöcke

## ESRPG-Debug-Menüs (nur Entwicklung, unwichtig)
- `Debug/UI_DebugAttributesMenu` – 5
- `Debug/UI_DebugCharacterMenu` – 15
- `Debug/UI_DebugContainersMenu` – 2
- `Debug/UI_DebugItemsMenu` – 6
- `Debug/UI_DebugLevelsMenu` – 5
- `Debug/UI_DebugLootItem` – 10
- `Debug/UI_DebugMenu` – 1
- `Debug/UI_DebugMenuValue` – 2
- `Debug/UI_DebugSpawnCharacter` – 1
- `Debug/UI_DebugSpawnMenu` – 14

## ESRPG-Vorlagen (Bausteine, HUD, Fenster, Menüs, Welt-Anzeigen)
- `Elements/UI_ActiveQuest` – 2
- `Elements/UI_AttributeValue` – 2
- `Elements/UI_Blueprint` – 2
- `Elements/UI_ChatMessage` – 2
- `Elements/UI_DialogueReply` – 1
- `Elements/UI_DraggedItem` – 1
- `Elements/UI_EventMessage` – 1
- `Elements/UI_InputSelector` – 1
- `Elements/UI_Item` – 1
- `Elements/UI_ItemSlot` – 1
- `Elements/UI_JournalNote` – 1
- `Elements/UI_MapMark` – 2
- `Elements/UI_QueueBlueprint` – 2
- `Elements/UI_RequiredItem` – 1
- `Elements/UI_Session` – 3
- `Elements/UI_SkillLevelDescription` – 2
- `Elements/UI_SkillSlot` – 1
- `Elements/UI_SpellBook` – 3
- `Elements/UI_StatusEffect` – 2
- `Elements/UI_TradingItem` – 2
- `Elements/UI_Value` – 2
- `HUD/UI_ActiveQuests` – 1
- `HUD/UI_BuildingMenu` – 3
- `HUD/UI_Character` – 3
- `HUD/UI_CharacterState` – 6
- `HUD/UI_Codelock` – 5
- `HUD/UI_Container_Campfire` – 3
- `HUD/UI_Container_CompostBin` – 1
- `HUD/UI_Container_Fringe` – 1
- `HUD/UI_Container_Furnace` – 3
- `HUD/UI_Container_MillStone` – 1
- `HUD/UI_Container_WaterStorage` – 1
- `HUD/UI_CraftingList` – 2
- `HUD/UI_CraftingQueue` – 1
- `HUD/UI_Dialogue` – 4
- `HUD/UI_DurabilityBar` – 1
- `HUD/UI_EmoteMenu` – 2
- `HUD/UI_GrowthBar` – 1
- `HUD/UI_HUD` – 4
- `HUD/UI_InteractionSwitcher` – 1
- `HUD/UI_InterestPoint` – 1
- `HUD/UI_Inventory` – 3
- `HUD/UI_Journal` – 5
- `HUD/UI_LootContainer` – 1
- `HUD/UI_MalletMenu` – 3
- `HUD/UI_Map` – 2
- `HUD/UI_SelectedBlueprintInfo` – 6
- `HUD/UI_SelectedTradingItemInfo` – 5
- `HUD/UI_TradeList` – 2
- `Menus/UI_AudioSettings` – 5
- `Menus/UI_DeathMenu` – 1
- `Menus/UI_GameSettings` – 8
- `Menus/UI_GraphicSettings` – 11
- `Menus/UI_InputSettings` – 1
- `Menus/UI_MainMenu` – 6
- `Menus/UI_SessionsMenu` – 1
- `World/UI_FloatingText` – 1
- `World/UI_WorldCharacterState` – 2
- `World/UI_WorldMark` – 1
- `World/UI_WorldProgressState` – 2

## Vorschlag
- Die 6 Ash-eigenen Widgets statisch auf die Ash-Schrift stellen (klein, ohne S7even machbar, mit `check_hud`/`check_windows` danach).
  `WBP_AshStyleProbe` ist eine Stil-Probe (Absicht, bleibt).
- ESRPG-Vorlagen: im Plan „ESRPG ablösen“ Stufe 1+2 (`docs/archiv/vor-umps/superpowers/plans/2026-10-10-esrpg-abloesen-stufe1-2.md`) mit abarbeiten –
  zuerst die, die der Spieler ohne Umfärben sieht (Welt-Anzeigen `UI_FloatingText`, `UI_WorldMark`, `UI_WorldProgressState`,
  `UI_InterestPoint`, `UI_DurabilityBar`, `UI_GrowthBar`, Dialog, Handel). Debug-Menüs nie.
