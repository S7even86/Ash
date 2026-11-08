# Schritt A – Vorbereitung (Rest-Sicherung bei geschlossenem Editor)

Stand 09.10.2026 nachts. Teil 1 von Schritt A ist erledigt (Ash-Blueprints, MetaHuman, Doku eingecheckt und hochgeladen, `59b56f7ab`). Offen sind zwei Gruppen, beide **nur bei geschlossenem Unreal-Editor** und erst nach einem kurzen Ja von S7even.

## 1. Tal-Karte verwerfen (S7even 08.10.: „lass sie weg, war ja eh nur die von Brushify“)

- 349 geänderte und 75 gelöschte Kartenteile von `L_AshValley` → auf den eingecheckten Stand zurück (umkehrbar nur über diese Datei-Liste, daher vorher Ja).
- 25 neue, nie eingecheckte Kartenteile → **nicht löschen**, sondern nach `Ash/Saved/Tal-verworfen-2026-10-09/` verschieben (Saved ist nicht in Git; so bleibt der Rückweg).

```bash
mkdir -p "Ash/Saved/Tal-verworfen-2026-10-09"
git status --porcelain | grep "^?? .*L_AshValley" | cut -c4- | while read -r f; do mkdir -p "Ash/Saved/Tal-verworfen-2026-10-09/$(dirname "$f")"; mv "$f" "Ash/Saved/Tal-verworfen-2026-10-09/$f"; done
git status --porcelain | grep -E "^( M| D) .*L_AshValley" | cut -c4- | xargs -d "\n" git restore --
```

## 2. ESRPG-Dateien beiseitelegen (67)

Großteils Neuspeicherungen durch das Kompilieren unserer Blueprints oder Absturz-Wiederherstellung. Nicht hart verwerfen, sondern in einen Stash legen; danach Editor öffnen, alles kompilieren, Prüfungen laufen lassen. Bricht etwas: `git stash pop`.

```bash
git stash push -m "ESRPG-Reste 2026-10-09" -- $(git status --porcelain | grep "EasySurvivalRPG/" | cut -c4-)
```

Danach im Editor: Blueprints kompilieren (Ash/ und EasySurvivalRPG/), dann die Prüfungen auf der Testkarte (höchstens 3 Läufe mit 2 Spielern). Wenn alles grün: Stash nach einer Woche löschen (`git stash drop`).

Betroffene ESRPG-Dateien (Stand 09.10.):

- `Blueprints/AI/Controllers/BP_AIController_Base.uasset`
- `Blueprints/AI/Controllers/BP_AIController_Detour.uasset`
- `Blueprints/AI/Services/BP_AI_Service_Action_Base.uasset`
- `Blueprints/Abilities/Base/BP_Ability_AddBlueprint.uasset`
- `Blueprints/Abilities/Base/BP_Ability_ChangeState.uasset`
- `Blueprints/Abilities/Base/BP_Ability_Launch.uasset`
- `Blueprints/Characters/Base/BP_Character_Base.uasset`
- `Blueprints/Characters/Base/BP_Character_Player.uasset`
- `Blueprints/Components/BP_AbilitySystemComponent.uasset`
- `Blueprints/Components/BP_BuildingComponent.uasset`
- `Blueprints/Components/BP_ContainerComponent.uasset`
- `Blueprints/Components/BP_CraftingComponent.uasset`
- `Blueprints/Components/BP_FuelGeneratorComponent.uasset`
- `Blueprints/Components/BP_PlayerManagerComponent.uasset`
- `Blueprints/Components/QuestTasks/BP_QuestTaskComponent_Crafting.uasset`
- `Blueprints/Game/GameInstance/BP_GameInstance.uasset`
- `Blueprints/Game/GameSaves/BP_GameSave_Session.uasset`
- `Blueprints/Game/HUDs/BP_HUD_Game.uasset`
- `Blueprints/Game/HUDs/BP_HUD_MainMenu.uasset`
- `Blueprints/Game/Libraries/BP_BuildingSystemLibrary.uasset`
- `Blueprints/Game/Libraries/BP_GameLibrary.uasset`
- `Blueprints/Game/Libraries/BP_ItemsLibrary.uasset`
- `Blueprints/Game/Libraries/BP_SaveLibrary.uasset`
- `Blueprints/Game/PlayerControllers/BP_PlayerController.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Base/BP_Building_BaseObject.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Debug/BP_Building_Debug_CraftingChest.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_AlchemicalCauldron.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Chest.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_CompostBin.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Furnace.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_MillStone.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Mortar.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_PressBarrel.uasset`
- `Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_ResearchTable.uasset`
- `Blueprints/InteractionObjects/Collectable/BP_Collectable_Clay.uasset`
- `Blueprints/InteractionObjects/Containers/Base/BP_Container_Base.uasset`
- `Blueprints/InteractionObjects/Containers/Base/BP_LootContainer.uasset`
- `Blueprints/InteractionObjects/Items/BP_Item.uasset`
- `Blueprints/InteractionObjects/Misc/BP_DiggingActor_Base.uasset`
- `Blueprints/InteractionObjects/UsableItems/Presets/WateringCan/BP_UsableItem_WateringCan.uasset`
- `Blueprints/UserInterface/Elements/UI_Blueprint.uasset`
- `Blueprints/UserInterface/Elements/UI_Button.uasset`
- `Blueprints/UserInterface/Elements/UI_Item.uasset`
- `Blueprints/UserInterface/Elements/UI_ItemSlot.uasset`
- `Blueprints/UserInterface/Elements/UI_ItemToolTip.uasset`
- `Blueprints/UserInterface/Elements/UI_JournalNote.uasset`
- `Blueprints/UserInterface/Elements/UI_QueueBlueprint.uasset`
- `Blueprints/UserInterface/Elements/UI_SkillSlot.uasset`
- `Blueprints/UserInterface/HUD/UI_Character.uasset`
- `Blueprints/UserInterface/HUD/UI_CharacterState.uasset`
- `Blueprints/UserInterface/HUD/UI_Chat.uasset`
- `Blueprints/UserInterface/HUD/UI_Container_Furnace.uasset`
- `Blueprints/UserInterface/HUD/UI_Container_MillStone.uasset`
- `Blueprints/UserInterface/HUD/UI_CraftingList.uasset`
- `Blueprints/UserInterface/HUD/UI_CraftingQueue.uasset`
- `Blueprints/UserInterface/HUD/UI_HUD.uasset`
- `Blueprints/UserInterface/HUD/UI_Journal.uasset`
- `Blueprints/UserInterface/HUD/UI_LoadingScreen.uasset`
- `Blueprints/UserInterface/HUD/UI_LootContainer.uasset`
- `Blueprints/UserInterface/HUD/UI_Map.uasset`
- `Blueprints/UserInterface/HUD/UI_SelectedBlueprintInfo.uasset`
- `Blueprints/UserInterface/Menus/UI_DeathMenu.uasset`
- `Blueprints/UserInterface/Menus/UI_InputSettings.uasset`
- `Blueprints/UserInterface/Menus/UI_MainMenu.uasset`
- `Blueprints/UserInterface/Menus/UI_PauseMenu.uasset`
- `Blueprints/UserInterface/World/UI_WorldCharacterState.uasset`
