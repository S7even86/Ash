# UMPS-Fenster: Anbindung (U4a, Schritt 2)

## Zweck
- Hält fest, wie die UMPS-Fenster in H:\ASH an Inventar, Kiste, Herstellen, Ofen und Schnellleiste hängen.
- Grundlage für die Schritte 3 bis 7 des Plans [2026-11-05-u4a-schritte.md](../superpowers/plans/2026-11-05-u4a-schritte.md).
- Stand 06.11., nur aus Dateien gelesen (kein Editor). Zuordnung: `Tools/ash_tables/u4a_fenster.csv`.

## Quellen
- **Graphen als Text:** `H:/ASH/Saved/u4a_dsl/<Blueprint>__<Graph>.dsl` (W_HUD, W_InventoryHUD, W_Inventory, W_ItemSlot, W_DragItem, W_Hotbar, W_Crafting, W_CraftingQueue, W_CraftingListing, W_Refinery, W_PlayerStats, W_NearbyLoot, W_ArmorPanel u. a.).
- **BPC_PlayerInventoryComponent:** nur EventGraph, Create Inventory, Drop Item, Remove Item, Use Item Call, Consume Item (`*.txt`, Text in JSON verpackt).
- **Widget-Bäume:** `H:/ASH/Saved/u4a_tree_<Widget>.txt`.
- **Namenstabellen:** `grep -a` bzw. Auslesen der Namen aus `.uasset` unter `H:/ASH/Content` (zeigt nur, *dass* ein Name vorkommt, nicht wie er verdrahtet ist).
- **Nicht lesbar:**
  - `W_HUD__EventGraph` (Schleife im Datenfluss bei RInterpTo) – dort liegt die Logik von „Toggle Inventory HUD“.
  - `W_Crosshair__Update_Crosshair` (Schleife bei FInterpTo).
  - Vier Knopf-Ereignisse in W_Crafting (`BndEvt__…`, Syntaxfehler; der Inhalt steht aber im W_Crafting-EventGraph).
  - `BPC_PlayerInventoryComponent__Swap_Items` (leer).
  - Gar nicht exportiert: BPC_MasterInventoryComponent, BPC_ChestInventoryComponent, BPC_SharedActions, BPC_ItemRefinery, BP_Crafting_Master, BP_PlayerController, ThirdPersonCharacter, W_Inventory_ItemOptions_ActionButton, W_Refinery_Item. Davon gibt es nur die Graphen-Listen (`graphs.txt`) und die Namenstabellen.

## 1. Platznummern und Zieh-Paket
- **Platznummer = Index im Inventar-Feld.** `W_Inventory.Construct Inventory` legt für jeden Eintrag von `Inventory` (BPC_MasterInventoryComponent) ein `W_ItemSlot` an, Raster mit **7 Spalten** (Spalte = Nr. mod 7, Zeile = Nr. / 7). Die Kiste genauso in `ExternalInventoryGrid` (`Construct Chest Inventory`).
- Jeder Platz trägt `S_InventoryItem` mit **Cached Index** und **Inventory Reference** (welche Komponente). Daraus liest der Platz Ziel-Nr. und Ziel-Inventar.
- **Ausrüstung** hat negative Nummern (CLIENT Update Armor): Helm -2, Weste -3, Brust -4, Hose -5, Schuhe -6, Rucksack -7, Maske -8, Schild -9. Platzart `E_ItemSlotType`: 0 = Inventar, 1–7 und 9 = Ausrüstung, 8 = Reparatur-Platz.
- **Ziehen beginnen:** `W_ItemSlot.OnMouseButtonDown` (Linksklick) → `W_Inventory.Set Drag Item (At Index, From inventory, Item to Drag Type)` → legt `W_DragItem` an (Ebene 3 im Viewport) und merkt es in `W_Inventory.Item Drag Widget`.
- **Zieh-Paket = W_DragItem:** `Cached Index`, `Cached Inventory`, `Cached Type`, `Item ID`, `Amount`. Mit gedrückter linker Umschalttaste zeigt es die halbe Menge.
- **Ablegen auf einem Platz:** `W_ItemSlot.OnMouseButtonUp` → `Stop Split Action`:
  - Art 0 und Umschalttaste → `SERVER Split Stack (Cached Index, Cached Inventory, Ziel-Nr., Ziel-Inventar)` (BPC_PlayerInventoryComponent).
  - Art 0 ohne Umschalttaste → `SERVER Swap Items` (gleiche Werte, BPC_MasterInventoryComponent, auf der eigenen Komponente aufgerufen).
  - Ausrüstungsarten → `SERVER Drop Armor (Art, Ziel-Nr., Ziel-Inventar)`.
  - Ziel ist der Reparatur-Platz → `Update Repair Item`, kein Server-Aufruf.
- **Loslassen außerhalb eines Platzes:** `W_InventoryHUD.OnMouseButtonUp` / `OnMouseLeave` → `Stop Dragging Item` → `SERVER Drop Item (Cached Index, 99999, Cached Inventory)`, also **der ganze Stapel fällt auf den Boden**. Ausrüstung → `SERVER Drop Armor (…, -1)`.
- **Umschalt + Linksklick** (beim Drücken) → `W_ItemSlot.Fast Switch` → `SERVER Fast Switch` (Abschnitt 5). Teilen geht nur, wenn man ohne Umschalttaste zu ziehen beginnt und mit Umschalttaste loslässt.
- **Gamepad:** Taste unten = benutzen, Taste oben gedrückt halten = teilen (Start/Stop Split Action), Taste links = fallen lassen. Achtung: Taste links ruft `Drop Item` **direkt** (kein SERVER-Ereignis) auf der Komponente (`W_ItemSlot__OnKeyDown`).
- **Rechtsklick / Benutzen** → `Try Use` → `W_Inventory.Toggle Item Options Widget` (Aufklappmenü). Die Knöpfe darin (`W_Inventory_ItemOptions_ActionButton`) rufen laut Namenstabelle `Do Item Action` in BPC_PlayerInventoryComponent. Erst dieser Graph führt zu `SERVER Use Item`, `SERVER Split Item Amount`, `SERVER Decraft Item`, `SERVER Add Refinery Item` (nicht gelesen).
- **Nach Server-Änderung:** `CLIENT Update Inventory and Slots (Inventory, geänderte Nummern)` → `W_Inventory.Update Slot (At Index)` → `W_ItemSlot.Update Data`; danach `Local On Inventory Updated`. Ganz neu aufbauen: `CLIENT Reconstruct Inventory` → `Construct Inventory`.

## 2. Wer W_InventoryHUD öffnet und schließt
- **Lage:** `W_HUD.InteractableWidgets` (Widget-Switcher, anfangs versteckt) enthält `W_InventoryHUD` und `AdditionalWidgets`. Erreichbar über `BPI_PlayerController.BPI_GetMainUI` → `W_HUD.W_InventoryHUD`.
- **Öffnen:** Tasteneingaben in **BP_PlayerController**: `Tab`, `I`, `M`, `P`, `Escape`, `Enter`, Gamepad Special links/rechts, Gamepad Schultertasten, Mausrad (laut Graphen-Liste; Graph nicht lesbar). Sie rufen `BPC_SharedActions.Toggle Menu (Custom Index)` bzw. `Toggle Pause Menu`. `Toggle Menu` ruft `W_HUD.Toggle Inventory HUD (Toggle, Custom Index)`, dessen Rumpf im nicht lesbaren W_HUD-EventGraph liegt (Namen dort: `Load Inventory`, `Load Map`, `Close External Inventory`, `Toggle Menu`).
- Weitere Öffner: `CLIENT Open Chest Inventory` (`Toggle Menu` ohne Index), `CLIENT Open Crafting` (`Toggle Menu` mit Index 2), `CLIENT Refresh Refinery` mit „Open“ (`Toggle Menu`).
- **Ist es offen?** `W_HUD.Is Interactable Widget Visible` (sichtbar oder Animation `ToggleInventoryHUD` läuft).
- **Schließen:** `BPC_SharedActions.Close Inventory Menu`, aufgerufen von:
  - `W_InventoryHUD.OnKeyDown` (Gamepad Taste rechts; vorher wird ein offenes Aufklappmenü geschlossen).
  - `W_Crafting.OnKeyDown` (`Tab`).
  - ThirdPersonCharacter und BPC_ChestInventoryComponent (Namenstabelle).
- `Close Inventory Menu` nutzt laut Namenstabelle `Close External Inventory`, `SERVER Clear Current Storage` und „Close Inventory if it is opened“.
- **Reiter:** `W_InventoryHUD.WidgetSwitcher` mit 5 Seiten: 0 Inventar (`Load Inventory`), 1 Aufgaben (`Load Questlog`, Seite `W_Menu`), 2 Fähigkeiten (`Load Skill Tree`), 3 Karte (`Load Map`, `W_Bigmap`), 4 Gemeinschaft (`Load Social`).
  - Wechsel in `OnKeyDown`: **D** oder rechte Schultertaste = weiter, **A** oder linke Schultertaste = zurück, ringförmig 0–4. Nicht Q/E wie im Plan geprüft.
  - Mausklick auf `W_MenuInventory` usw. (Construct bindet `On Clicked`). `Active Tab Button` markiert den Reiter.
  - Jeder Wechsel ruft `Stop Dragging Item` (ein gezogener Gegenstand fällt dabei auf den Boden).
  - `Load Inventory` setzt außerdem die Suche zurück, ruft `W_Crafting.Category Crafting`, `W_Inventory.Toggle Refinery (aus)` und `Toggle Character View (an)` (spawnt `BP_CharacterView` bei 0/0/90000).

## 3. Kiste öffnen und schließen
- **Öffnen:** Kiste (BP_Chest, BP_BigChest, BP_StorageStash, BP_AirDrop, BP_LootSpawner, BP_Rafinery, BP_Recycler, BP_Turret, BP_AIBase) → `BPC_ChestInventoryComponent` → `Open Chest Inventory (Component, Open, Inventory)` auf der Spieler-Komponente → setzt `Current Opened Storage` auf dem Server und ruft `CLIENT Open Chest Inventory`.
- `CLIENT Open Chest Inventory` → `W_Inventory.Construct Chest Inventory (Inventory)` (füllt `ExternalInventoryGrid`, 7 Spalten, zeigt `ExternalInventoryHeader`/`ExternalInventoryOverlay`, startet die Such-Animation 2 s). Ist das Fenster zu → `Toggle Menu`. Setzt `Current Opened Storage` auch beim Client.
- **Aktualisieren:** `BPC_ChestInventoryComponent.Update All Clients Inventory` / `Update Inventory To All Clients`, Ereignis `On Storage Updated` (nur Namen).
- **Schließen:** `W_Inventory.Close External Inventory` (versteckt Kopf und Overlay, leert das Raster, stoppt den Zeitgeber), aufgerufen von BPC_SharedActions und W_HUD. Server: `SERVER Clear Current Storage` (setzt `Current Opened Storage` auf leer).
- **Alles nehmen / Alles einlagern:** **gibt es nicht.** Keine Namen wie Take All, Loot All, Transfer All in UI, Core, Buildings, World. Einziger Massenweg: Umschalt-Klick je Platz (`SERVER Fast Switch`). Also kommt `SERVER AshTransferAll` (Plan Schritt 6).
- **In der Nähe:** `W_Inventory.FIlter Found Nearby Loot` läuft jeden Tick, ruft `Scan Nearby Loot` und baut `W_NearbyLoot`-Zeilen in `NearbyLoot`. Aufheben über `BPC_AshPlayerInteractionComponent.SERVER Interact with Item`.

## 4. Herstellen, Stationen, Ofen
- **Ort:** `W_Crafting` sitzt in `W_Inventory` (rechte Seite), ebenso `W_Refinery`. `W_Inventory.Toggle Refinery (an/aus)` schaltet zwischen beiden.
- **Station öffnen:** `BP_Crafting_Master` (Elternklasse z. B. von BP_Workbench, Variable `Crafting Data Table`) ruft `CLIENT Open Crafting (Crafting Data Table)` → `Toggle Menu (2)` → `W_Crafting.Update Crafting List (Tabelle)`.
- **Liste:** `Update Crafting List (Tabelle, Suchtext, Typ, nach Typ suchen)` legt je Tabellenzeile `W_CraftingListing` an und wählt danach die erste Zeile (`Update Crafting Information`).
- **Kategorien:** Knöpfe `W_ItemCategoryButton_All/Armor/Other/Weapons/Food/Crafting/Repair`. Gefiltert wird nach `ItemType` von `DT_ItemData` (Food = 0, Armor = 1, Weapons = 2, Other = 3).
  - „Crafting“ setzt fest **DT_Crafting_Player**.
  - „Repair“ setzt **DT_Crafting_Repair** und Reparatur-Modus.
- **Rezept-Kasten:** `Update Crafting Information (Crafting ID)` legt je Zutat `W_CraftingRecipe` an. `Has Enough Items` sperrt den Knopf („NOT ENOUGH ITEMS“). Menge 1–10 über `AddAmount` / `Button_56`.
- **Herstellen:** Knopf `ButtonCraftItem` → `Craft` → neues `W_CraftingQueue` in `CraftingQueue`. **Die Warteschlange ist ein Fenster beim Spieler:** Zeitgeber zählt im Client sekundenweise, erst bei 0 kommt `SERVER Craft Item (ID, Tabelle, Menge)` bzw. `SERVER Repair Item (ID, Tabelle, Platz)`. Danach `Destroy` und `Hide Queue`. Die Station selbst hat keine Warteschlange.
- **Antwort:** `CLIENT Update Crafting` → `Update Crafting Information (Current Crafting ID)`.
- **Reparieren:** Gegenstand auf `W_ItemSlot_Repair` ziehen (Platzart 8) → `Update Repair Item` → `On Repair Item Updated`. Während der Reparatur wird der Inventarplatz gesperrt (`Lock for Time`).
- **Zerlegen:** `SERVER Decraft Item (At Index, In Inventory)` (Aufklappmenü „Decraft Items“).
- **Ofen und Feuer:** Station → `BPC_ItemRefinery.Update Refinery on Player` → `CLIENT Refresh Refinery (laufende IDs/Mengen, Current Fuel, Max Fuel, fertige IDs/Mengen, Komponente, Open)`.
  - Mit Open: `Toggle Menu` + `Toggle Refinery (an)` + `Current Refinery Component`.
  - Dann `W_Refinery.Initialize`: Listen laufend / Brennstoffe (`Fuel Types`) / fertig / unterstützte Rohstoffe.
  - `Update Fuel` zeigt „FUEL x / y“. Der Verbrauch wird im Client je Tick nur geschätzt.
  - Einlegen: `SERVER Add Refinery Item (At Index, In Inventory, Komponente, As Fuel, Amount)`. Brennstoff → `BPC_BasicFuelSystem.Add Fuel`, sonst `Add Item to Refine`, danach `Remove Item`.
  - Entnehmen: `W_Refinery_Item` → `SERVER Request Item Withdraw from Refinery (Item ID, Komponente)` → `Add or Drop Item`.

## 5. SERVER Fast Switch und Schnellleiste
- **SERVER Fast Switch (From Index, From Inventory)** ist **Umlagern mit Umschalt-Klick** zwischen Rucksack und offener Kiste, nicht die Schnellleiste. Ziel-Inventar: kommt der Gegenstand aus dem eigenen Inventar, ist das Ziel `Current Opened Storage`, sonst das eigene Inventar. Die eigentliche Funktion `Fast Switch` (freien Platz suchen) ist nicht gelesen.
- **Grenze / Fehler:** Der Server holt `Current Opened Storage` über `Get Player Controller (0)`. Auf dem Gastgeber ist das immer dessen eigener Controller. **Beim Gast landet Umschalt-Klick vermutlich in der Kiste des Gastgebers oder nirgends.** Im Koop-Test prüfen, bei Ash-Umbau über die eigene Komponente (self) lösen.
- **Schnellleiste = Inventarplätze 0 bis 5.** `W_Hotbar` hat eine Variable `Index` und zeigt `Inventory[Index]` (Symbol, Menge, Haltbarkeit, Munition bei Fernwaffen). Ausgewählt = `Current Holdable Index` (BPC_PlayerInventoryComponent) gleich `Index`.
- **Wo die 6 steht:**
  - Sechs fest gesetzte Widgets `W_Hotbar` … `W_Hotbar_5` in `W_PlayerStats` (HorizontalBox `Hotbar`), gesammelt im Feld `Hotbars` (befüllt im eingeklappten `OnConstruct`, nicht lesbar).
  - Sechs Eingaben `IA_Slot_01` bis `IA_Slot_06` in ThirdPersonCharacter.
  - Gamepad-Auswahl `Switch Gamepad Selection` nimmt `Last Index` von `Hotbars`, ist also nicht fest.
  - Für 9+1 (Frage 2) braucht es: mehr W_Hotbar-Widgets **und** mehr IA_Slot-Eingaben; die Inventar-Nummern 0 bis N-1 laufen mit.
- **Aktualisieren:** `W_PlayerStats.Update Hotbar` (gerufen von BPC_PlayerInventoryComponent und BP_Holdable_RangeWeapon) → `W_Hotbar.Update` je Platz. Halten/Wechseln: `Async Load Holdable` → `CLIENT Set Used Item` / `CLIENT Set Holdable Index`.

## 6. Nicht umbenennen, nicht löschen
Diese Namen nutzen andere Blueprints. Herkunft: **D** = in den DSL-Graphen gesehen, **N** = nur in der Namenstabelle des Aufrufers (sehr wahrscheinlich, aber nicht verdrahtet gesehen).

**W_HUD**
- `W_InventoryHUD` (D: BPC_PlayerInventoryComponent, W_ArmorPanel, W_CraftingQueue, W_DragItem, W_InventoryHUD, W_ItemSlot, W_NearbyLoot, W_PlayerStats; 25 Zugriffe)
- `InteractableWidgets` (D: BPC_PlayerInventoryComponent)
- `Is Interactable Widget Visible` (D: BPC_PlayerInventoryComponent; N: BP_PlayerController, BPC_PlayerComponent, BPC_SharedActions, ThirdPersonCharacter, BP_Holdable_RangeWeapon)
- `Toggle Inventory HUD`, `Playing Inventory Animation` (N: BPC_SharedActions)
- `Set Additional Widget` (N: BP_PlayerController, BPC_AshDialoguePlayer, BPC_MissionComponent, BPC_SharedActions)
- `Create Notification` (N: BPC_MissionComponent, BPC_Player_ExperienceComponent)
- `Add Screen Marker`, `Marker Data` (N: BPC_MissionComponent, BP_Checkpoint)
- `W_Crosshair` (N: BPC_GameState_ProjectileManager, BPC_ShootingHandler, BP_Projectile_Arrow, ThirdPersonCharacter, BP_Holdable, BP_Holdable_MeleeWeapon, BP_Holdable_Spear, BP_Holdable_RangeWeapon)
- `W_Minimap` (N: BPC_MissionComponent, BP_EnemyCamp), `IngameHud` (N: BPC_MissionComponent), `SecondaryWidgets` (N: BP_PlayerCharacter_Drone)
- `On Damaged`, `UI Settings` (N: BP_PlayerController; UI Settings auch W_PlayerStats), `FadeFromBlack` (N: Fahrzeug-Blueprint im Paketordner)
- `W_PlayerStats` (Weg zu allen W_PlayerStats-Aufrufen unten)

**W_InventoryHUD**
- `W_Inventory` (D: BPC_PlayerInventoryComponent, W_CraftingQueue, W_DragItem, W_ItemSlot, W_NearbyLoot; 21 Zugriffe)
- `CharacterView Actor` (D: W_ArmorPanel)
- `W_Bigmap` (N: BPC_MissionComponent), `W_Social` (N: BPC_SocialSystem)
- `W_Menu` (N: W_InviteMenu, W_QuestInformation, W_QuestLogCategory, W_Quest_InQuestLog)
- `W_SkillTree` (N: W_Skill, W_SkillCategory, W_SkillTreeMenu)
- `Update Level Data` (N: W_PlayerStats), `Load Inventory`, `Load Map` (N: W_HUD)

**W_Inventory**
- `W_Crafting` (D: BPC_PlayerInventoryComponent, W_CraftingQueue, W_InventoryHUD, W_ItemSlot), `W_Refinery`, `W_ArmorPanel` (D: BPC_PlayerInventoryComponent, W_ItemSlot; N: BP_CharacterView)
- `Item Drag Widget`, `Cached Index` (D: W_InventoryHUD, W_ItemSlot), `InventoryGrid` (D: W_CraftingQueue), `NearbyLoot` (D: W_NearbyLoot), `W_Inventory_ItemOptions` (D: W_InventoryHUD)
- Funktionen: `Construct Inventory`, `Construct Chest Inventory`, `Toggle Refinery` (D: BPC_PlayerInventoryComponent), `Close External Inventory` (N: BPC_SharedActions, W_HUD), `Set Drag Item` (D: W_DragItem, W_InventoryHUD, W_ItemSlot), `Toggle Item Options Widget` (D: W_InventoryHUD, W_ItemSlot; N: ActionButton), `Update Hover Details`, `Set Cached Index` (D: W_ItemSlot), `Get Slot` (D: über Get Local Player Inventory UI), `Update Slot`, `Update Weight` (N: BPC_MasterInventoryComponent, BP_Holdable_RangeWeapon)

**W_Crafting**
- `Current Crafting ID`, `Update Crafting List`, `Update Crafting Information` (D: BPC_PlayerInventoryComponent, W_CraftingListing)
- `Search`, `Category Crafting` (D: W_InventoryHUD), `Craft` (D: W_CraftingListing), `Hide Queue` (D: W_CraftingQueue), `On Repair Item Updated` (D: W_ItemSlot), `W_ItemSlot_Repair` (N: BPC_PlayerInventoryComponent)

**W_PlayerStats**
- `Update Hotbar` (N: BPC_PlayerInventoryComponent, BP_Holdable_RangeWeapon), `Hotbar` (N: BPC_CompanionComponent), `Switch Gamepad Selection` (N: BP_PlayerController)
- `Toggle Restricted Area` (N: BP_PlayerController, BPC_Player_ExperienceComponent, BP_EnemyCamp), `Add Experience` (N: BPC_AI_DataComponent, BPC_Player_ExperienceComponent, BP_EnemyCamp), `Welcome Area` (N: BP_EnemyCamp), `Add Elimination` (N: BPC_SharedActions)
- `Add Subtitle`, `Subtitles` (N: BPC_AshDialoguePlayer), `ShortNotifications` (N: W_HUD)
- `Revived`, `Update Knocked State`, `StatsVerticalBox`, `W_Ability_SurvivalSense` (N: ThirdPersonCharacter), `W_Ability_Drone` (N: BP_PlayerCharacter_Drone), `BossHealthbars` (N: BPC_AI_DataComponent)
- `W_Chat`, `W_Interaction` (N: BP_PlayerController; W_Chat auch W_HUD), `vbInteractionMenu` (N: BP_Holdable_GasTank, BP_Holdable_BuildingPlan), `W_Ammo` (N: BP_Holdable_RangeWeapon)

**Nebenbei (Teile der Fenster):** `W_DragItem`: `Cached Index`, `Cached Inventory`, `Cached Type`. `W_ArmorPanel`: `W_ItemSlot_Helmet/Vest/Chest/Bottom/Shoes/Backpack/Mask/Shield`, `Update Damage Reduction`, `Set Body Part Visibility`. `W_ItemSlot`: `Update Data`, `Set Used`, `Lock for Time`, `Clear Repair Item`. `W_Hotbar`: `Select Hotbar`.

**Rückgabetyp:** `BPI_PlayerController.BPI_GetMainUI` liefert W_HUD; rund 40 Dateien nennen den Namen (Liste: Namenstabellen-Suche nach „BPI_GetMainUI“). Bei Weg B müssen alle oben genannten Pfade umziehen.

## 7. Abgleich der U4a-Zeilen der CSV
„bestätigt“ = Quelle, Server-Befehl und Client-Ereignis existieren unter diesem Namen. „berichtigt“ = in der CSV geändert.

| Zeile (ash_widget) | Ergebnis |
|---|---|
| Style (Ordner) | nicht betroffen (keine Befehle) |
| WBP_AshStatusRing | berichtigt: W_ShortStat zeigt Gewicht, Rüstung und Rüstungswärme aus BPC_PlayerInventoryComponent (`Update Short Stats`), nicht BPC_PlayerStatsComponent |
| WBP_AshKeyHints | bestätigt (IA_GamepadDetection / IA_KeyboardDetection in BP_PlayerController) |
| WBP_AshHint | berichtigt: BPC_AshPlayerInteractionComponent (Current Interaction Tag, Current Local Interaction Data); neu SERVER Interaction Hold, SERVER Interact with Item |
| WBP_AshReticle | teilweise bestätigt: W_Crosshair hängt an Is Aiming (ABP_Human) und `Set Crosshair`; BPC_HoldableComponent nur indirekt (Aufsätze/Zielfernrohr). CSV unverändert |
| WBP_AshCompass | berichtigt: Marker über `Add Marker` → W_HUD.`Add Screen Marker` |
| WBP_AshLogLine | berichtigt: CLIENT Add Notification gehört zu BPC_MissionComponent, endet in W_HUD.`Create Notification`; Inventar ist nur ein Aufrufer |
| WBP_AshFigure | bestätigt (BP_CharacterView, gespawnt von W_InventoryHUD) |
| WBP_AshWindowFrame | berichtigt: W_InventoryHUD hängt an W_HUD, nicht an BPC_MasterInventoryComponent; Öffnen über BPC_SharedActions.Toggle Menu |
| WBP_AshGroupHeader, WBP_AshConfirm, WBP_AshActionButton | nicht betroffen (nur Verweis) |
| WBP_AshInventory | bestätigt (Inventory and Slots, Inventory Size, Maximum Weight in BPC_MasterInventoryComponent; alle Befehle und Ereignisse vorhanden); Hinweis: UMPS-Raster hat 7 Spalten |
| WBP_AshItemSlot | berichtigt: dazu SERVER Fast Switch und SERVER Drop Armor; Zieh-Paket eingetragen |
| WBP_AshItemTooltip | nicht geprüft (W_Testing_ItemInfo nicht als Graph gelesen) |
| WBP_AshInvFilter | bestätigt (Filter nach ItemType wie in W_Crafting) |
| WBP_AshItemValues | berichtigt: Quelle BPC_PlayerInventoryComponent (Armor, Armor Reduction, Armor Temperature); CLIENT Update Armor bestätigt |
| WBP_AshCharacterValues | bestätigt (Namen und OnRep_Health in BPC_PlayerStatsComponent); UMPS fragt aber `BPI_PlayerStats.Get Player Stats` laufend ab |
| (Ausrüstungsplätze) | berichtigt: Variable heißt `Armor` (Plätze -2 bis -9); SERVER Apply Armor liegt in BPC_PlayerComponent (nur Aussehen); SERVER Drop Armor, CLIENT Update Armor, OnRep_Armor bestätigt |
| WBP_AshRecipePanel | bestätigt (SERVER Craft Item, CLIENT Update Crafting, CLIENT Open Crafting) |
| WBP_AshCrafting | bestätigt (SERVER Craft/Decraft/Repair Item) |
| (Warteschlange) | berichtigt: W_CraftingQueue beim Spieler, Zeitgeber im Client, SERVER Craft Item / SERVER Repair Item erst nach Ablauf, kein eigenes Client-Ereignis |
| WBP_AshStationBox | bestätigt (BP_Crafting_Master) |
| WBP_AshPinnedRecipe | nicht betroffen |
| WBP_AshWorkbenchContainer | bestätigt (BP_Workbench erbt CLIENT Open Crafting von BP_Crafting_Master) |
| (Feuer und Ofen) | bestätigt (Current Fuel, Max Fuel, Fuel Types in BPC_ItemRefinery; Befehle vorhanden) |
| WBP_AshLootFrame | berichtigt: dazu SERVER Fast Switch; „Alles nehmen“ fehlt sicher |
| WBP_AshHUD | berichtigt (Hinweis): rund 40 statt rund 20 Dateien |
| WBP_AshVitals | berichtigt: ersetzt W_Stat in W_PlayerStats; W_Health_Bar ist der Balken über Gegnern und Bossen |
| WBP_AshStatusRings | berichtigt: ersetzt W_Stat (Hunger, Durst, Temperatur, Gift); SERVER Update Stats als Name vorhanden |
| (Zustände) | bestätigt (DT_CharacterEffects, AddCharacterEffect) |
| WBP_AshToolBox | berichtigt: Current Holdable Index und CLIENT Set Holdable Index liegen in BPC_PlayerInventoryComponent; BPC_HoldableComponent ist für Waffen-Aufsätze |
| WBP_AshHotbarLabels | berichtigt: kein Server-Befehl; Auswahl über IA_Slot_01–06; SERVER Fast Switch ist Umlagern |
| WBP_AshPlaceHint | teilweise: W_BuildingInfo sitzt in W_PlayerStats; BP_Holdable_BuildingPlan greift über `vbInteractionMenu` zu. CSV unverändert |
| WBP_AshWorldCharacterState | bestätigt (Current Local Time, On Weather Changed in BP_WeatherManager) |
| (Quest-Block) | bestätigt (Current Objectives, Current Objectives Progress, CLIENT Update Sequence, CLIENT Start Mission) |
| (UMPS bleibt) | nicht betroffen; W_Chat liegt in W_PlayerStats, nicht direkt in W_HUD |

## Offene Punkte
- Im Editor nachlesen (erst wenn ein Editor-Kapitel ohnehin läuft):
  - W_HUD-EventGraph (Toggle Inventory HUD, Bedeutung von Custom Index)
  - BP_PlayerController (welche Taste welchen Index öffnet)
  - BPC_SharedActions.Close Inventory Menu
  - BPC_PlayerInventoryComponent: `Fast Switch`, `Do Item Action`, `Swap Items`
  - W_PlayerStats.OnConstruct (Befüllung von `Hotbars`)
- Koop-Prüfung SERVER Fast Switch beim Gast (Abschnitt 5).
- Gamepad-Taste links ruft `Drop Item` ohne Server-Ereignis: beim Gast prüfen, ob etwas fällt.
- Loslassen außerhalb eines Platzes und jeder Reiterwechsel werfen den ganzen Stapel weg: für Ash entscheiden, ob das so bleiben soll.
- Warteschlange beim Spieler: Zutaten werden erst am Ende geprüft und abgezogen; zwei Spieler an einer Station arbeiten unabhängig.
- Plan Schritt 3 prüft „Q/E wechselt die Reiter“, UMPS nutzt A/D und Schultertasten.

## 8. Menüs (U4b, Schritt 1)
Stand 08.11., im Editor gelesen (H:\ASH 720901c), nichts gespeichert. Graphen als Text: `H:/ASH/Saved/u4b_dsl/<Blueprint>__<Graph>.dsl`, dazu `__graphs.txt` und `__vars.txt` je Blueprint (18 Blueprints, 145 Graphen, alle lesbar). Lese-Skript: `Tools/u4b_ablesen.py`.

### Welt eröffnen, laden, beitreten
- **Sitzung:** `BP_LobbyController.AshSteamSitzung` (BeginPlay, 1 s Verzug, nur lokal und mit Autorität): DestroySession → CreateAdvancedSession (4 Plätze). Das Menü kann es selbst rufen.
- **Start im Lobby-Menü** (`W_LobbyMenu.Start`): Host öffnet `W_SaveSelector`, sonst nur Bereit umschalten. Läuft der Countdown, stoppt Start ihn.
- **Spielstand wählen** (`W_SaveSelectorItem.Select`): `BPI_GameInstance_SetServerSaveName` → `W_LobbyMenu.StartGame(Level aus S_SaveSelectorData)`.
- **StartGame:** nur Host; alle bereit (`IsEverybodyReady`) → `BPC_LobbyComponent.StartHostCountdown(Level, HostCountdownTime)`, sonst Chat „Players are not ready!“. Gast: Bereit umschalten.
- **StartHostCountdown → HostGame(Level, Delay):** `CLIENTOnHosted` an alle Lobby-Controller (Abblenden, Pods aus, Eingabe nur Spiel), dann `servertravel <Level>?listen` per Konsole. Kein OpenLevel.
- **Beitreten mit Einladung:** `BP_AshGameInstance.OnSessionInviteAccepted` → DestroySession → JoinSession.
- **Beitreten mit Suchergebnis:** `BPC_LobbyComponent.JointoSession(Session)` → DestroySession → JoinSession → `CLIENTOnHosted(1)`; Fehler nur als PrintString.
- **Sitzungen suchen:** gibt es nicht (kein `FindSessionsAdvanced`), bleibt Aufgabe für Schritt 7.
- **Feste Ziele im Menü:** `OpenTutorial` → `StartHostCountdown("L_AshWorld")`, `PlayDemo` → `servertravel L_AshWorld?listen`. `OpenServerMenu` und `AddFriendsMenu` sind leer (PrintString "").
- **Kick:** `IssueKickPlayer(UniqueID)` → `Disconnect` beim Betroffenen: `OpenLevel(<aktuelle Karte>, listen)`.

### Wer OpenLevel ruft
| Blueprint | Ereignis | Ziel |
|---|---|---|
| `BP_PlayerController` | `BPI_PlayerController_Disconnect` (lokal) und `CLIENTDisconnect` | `L_Redirector` |
| `BPC_LobbyComponent` | `Disconnect` (Kick) | aktuelle Karte, Option `listen` |
- Alle übrigen Kartenwechsel laufen über `servertravel` (oben).
- Die Kartenwahl im Spielstand-Fenster kommt nicht aus einem Graphen: `W_SaveSelector.GetSelectedLevel` liest den gewählten `W_LevelChooser`-Eintrag (dessen Feld `LevelName` steht im Widget-Baum). Darum fand die Byte-Suche `L_AshTests`, `L_Demo` und `L_Showcase` in `W_SaveSelector`, aber keinen Graphen dazu.
- `L_AshTests`, `L_Demo` in `BP_PlayerController` (Byte-Suche) stehen in keinem Graphen: Reste in Feldern oder Standardwerten, in Schritt 2 im Editor prüfen.

### Wo die Einstellungen gespeichert werden
- Spielstand-Platz `SAVE_LocalData`, Klasse `SAV_Options` (Felder Video Settings, Control Settings, UI Settings, Saves, Current Selected Save). Angelegt und geladen in `BP_AshGameInstance.Init`, Variable `Local Save`; geschrieben über `BPI_GameInstance_RequestLocalSave`.
- Video, Steuerung und UI sind Maps (Aufzählung → Wert). Geschrieben wird in den Knöpfen `W_OptionButton_*` (nicht ausgelesen), die Seiten `W_Option_*` zeigen nur Beschreibungen.
- **Ton** steht in der Map Control Settings: Schlüssel 9 = Gesamt, 13 Musik, 14 Welt, 15 Effekte, 16 Sprachchat, 17 Vertonung; `BPC_LobbyComponent.LoadOptions` setzt damit `SCM_Master` (je Klasse Wert × Gesamt). Video: je Eintrag `sg.*`-Konsolenbefehl.
- **Tastenbelegung:** Enhanced Input User Settings (`IMC_Default` registriert in `BP_LobbyController.BeginPlay`), nicht in `SAV_Options`.
- Fest in `BP_AshGameInstance.Init`: `sg.resolutionquality 90`, `t.maxfps 120`, `r.Streaming.Poolsize 0` u. a.; überschreibt bei jedem Start.
- Ash-Felder (Spiel-Seite, Lebensanzeige) kommen in Schritt 6 als neue Schlüssel in dieselben Maps oder als eigene Felder in `SAV_Options`.

### Spielstand: was es für „Tag · Uhrzeit · Ort“ gibt
- **Liste der Stände:** `SAV_Options.Saves` (Map Platzname → `S_SaveSelectorData`). Felder nur `SaveName`, `CreatedTimestamp`, `LastPlayedTimestamp`, `Level`. Bild je Karte über `BFL_Ash.GetLevelSaveImage(Level)`.
- **Welt-Stand:** eigener Platz je Stand (`SAVE_<Zeitstempel>`), Klasse `SAV_ServerData` (Players Save, Build Saves, Vehicle Saves). Geladen von `BPC_ServerSaveSystem.LoadSave` über den Namen aus der GameInstance; gespeichert verzögert (`SaveServerData`, AsyncSaveGameToSlot) oder sofort.
- **Je Spieler** (`S_PlayerSave` in Players Save): u. a. `Time`, `RespawnPoint`, `RespawnBuilding`, `Level`, `Health`, Inventar.
- **Ergebnis:** Uhrzeit gibt es (`S_PlayerSave.Time`, je Spieler). **Tag und Ort fehlen.** Für die Zeile braucht Schritt 4 neue Felder in `S_SaveSelectorData` (Tag, Uhrzeit, Ortsname, Herkunft Autospeichern/Bettrolle/Bett, Spielzeit), beim Speichern mitgeschrieben. `LastPlayedTimestamp` wird beim Anlegen auf `2025.01.01-00.00.00` gesetzt, ob es später nachgeführt wird, ist nicht ausgelesen.
- „Weiterspielen“ (neuester Stand) muss nach `LastPlayedTimestamp` sortieren, sobald das nachgeführt wird.

### Pause
- `W_PauseMenu`: Weiter (`TogglePauseMenu` in `BPC_SharedActions`), Einstellungen (`W_Options` im SecondaryMenu), Disconnect (Host „Exit Game“, Gast anderer Text) → `BPI_PlayerController_Disconnect` → `L_Redirector`, Viewmode (wird Hilfe), Respawn (9 999 999 Schaden), Credits leer, Featureslist → Ash-Discord.
- Ein leerer `LaunchURL` (623b49d) steht nicht im gelesenen Graphen, das Ereignis Credits ist leer; ob ein unverbundener Knoten liegt, in Schritt 5 im Editor ansehen. Der verbliebene `LaunchURL` (Featureslist, auch `W_LobbyMenu.OpenCredits`) ist der Ash-Discord `discord.gg/da2UfGsZff` von Platz 14, kein Paket-Link.
- Gruppe: kein Teil der Pause, kommt in Schritt 5 neu (`GameState.PlayerArray`).

### Karte und Händler (Kurzblick)
- `W_Bigmap`: Marker über `Add Bigmap Marker`, Zoom, Ziehen, Doppelklick; einziger Aufruf in die Missionen: `ToggleCheckpointMarker`. Felder `Map Data`, `Marker References`, `Bigmap Material`.
- `W_Shop`: nur `Update Buy List`, `Update Sell List`, `OnKeyDown`; keine Server-Ereignisse im Fenster selbst (Kauf und Verkauf liegen in `W_Shop_Item` und `BPC_PlayerInventoryComponent`, Schritt 10).

### Beim Beenden des Editors
- `read_graph_dsl` markiert die 18 gelesenen Blueprints als ungespeichert: im Fenster „Save Content“ **Don't Save**.
