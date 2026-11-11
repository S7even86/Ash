# ESRPG von innen – Befunde aus den Blueprints (nur gelesen)

Stand: 30.09.2026 (Paket 6). Quelle: Blueprint-Graphen und Tabellen von Easy Survival RPG V5 im Projekt, gelesen über die Blueprint-DSL. Nichts davon wurde geändert. „Abgeleitet“ = aus den Graphen gefolgert, nicht im Spiel geprüft.

## 1. Speichern und Laden

### Schnittstelle `BPI_SaveData` (7 Funktionen)

```
GetSaveID_BPI()                      -> (Success: bool, SaveID: int)
SetSaveID_BPI(SaveID: int)           -> (Success: bool)
SaveData_BPI(SaveData: SaveGame)     -> (Success: bool)
LoadData_BPI(SaveData: SaveGame)     -> (Success: bool)
GetFormattedVariables_BPI()          -> (FormattedVariables: Array<String>)
DoesIgnoreSaveLoad_BPI()             -> (Result: bool)
GetComponentSaveID_BPI()             -> (Success: bool, ComponentSaveID: int)
```

Liefert `GetSaveID_BPI`, `SetSaveID_BPI`, `SaveData_BPI` oder `LoadData_BPI` `Success = false`, druckt ESRPG eine rote Fehlermeldung; ein Actor ohne `GetSaveID_BPI` wird übersprungen.

### Actors in der Welt

- **Speichern** (`BP_GameInstance.SaveLevelData`): alle Actors mit `BPI_SaveData` (`BP_SaveLibrary.FindAllSaveActors`), außer `DoesIgnoreSaveLoad_BPI = true`. SaveID ≥ 0 bekommt bei jedem Speichern eine neue Nummer, SaveID < 0 behält seine. Danach `SaveData_BPI` an jedem Actor.
- **SaveIDs:** In der Karte platzierte Actors haben feste negative Nummern (−1, −2, … von `BP_LevelUpdater.TryToSetUniqueSaveID`). Zur Laufzeit erzeugte Actors behalten 0 = „Laufzeit-Actor“.
- **Laden** (`BP_GameInstance.LoadLevelData`): Jeder vorhandene Actor mit SaveID ≥ 0 wird **zerstört** und aus `STR_SaveData_Actor.Class`/`.Transform` **neu erzeugt**. Actors mit SaveID < 0 bleiben und bekommen nur Daten. Zuletzt `LoadData_BPI` an allen.
- **Folge:** Ein Einzel-Actor mit SaveID 0 (z. B. ein vom GameState erzeugter Manager) würde beim Laden zerstört und neu erzeugt. Mit fester negativer SaveID bekommt er nur Daten.
- **Zeitpunkt:** `BP_PlayerController.BeginPlay` wartet 1,0 s, dann `InitGameForPlayer_Client` → (Host/Einzelspieler) `InitGameForHost_Server` → `TryToLoadCurrentGameSave_BPI` → `LoadLevelFromGameSave`. Geladen wird also ca. 1 s nach dem BeginPlay des GameState. Dedizierter Server: nicht geprüft.
- **Play direkt in der Karte** (ohne Hauptmenü → Neues Spiel/Laden): `IsGameStarted_BPI` ist falsch, es wird **nie geladen und nie gespeichert** (`CurrentGameSave` ungültig).
- **Freie Daten je Actor:** `STR_SaveData_Actor { Class, Transform, FormattedVariables: Array<String> }` über `BPI_GameSave.SetActorSaveData_BPI(SaveID, SaveData)` / `GetActorSaveData_BPI(SaveID) -> (Success, SaveData)`. Einträge sind Texte `"Name_/_Wert"`. Helfer in `BP_SaveLibrary`: `FormatFloatVariableToString(VariableName, Value)`, `FormatIntegerVariableToString`, `FormatNameVariableToString`, `GetFormattedVariableFloatValue(FormattedVariables, VariableName) -> (Success, Value)` und die Integer-/Name-Fassungen. Vorbild: `BP_SpawnPoint`; kleinstes Gerüst: `BP_DiggingActor_Base`.
- **Fallen:** Actor-Daten liegen je Karte (`LevelsData[LevelName]`) – ein Kartenwechsel nimmt sie nicht mit. Gespeichert wird nur auf dem Server bzw. im Einzelspiel. Ein Actor, der beim Speichern fehlt, verliert seinen Eintrag.

### Spieler

- Hunger/Durst stehen in `STR_SaveData_PlayerCharacter` (`BP_Character_Player.GetCharacterSaveData_BPI`), gehen über `BP_PlayerManagerComponent.GetPlayerSaveData` nach `STR_SaveData_Player` und liegen in der Sitzung unter `HostPlayerData` / `ClientPlayersData[]`, Schlüssel `PlayerID` (= Spielername). Zurück: `LoadPlayerData_Server` → `LoadCharacterData_BPI` → `BP_Character_Player.LoadCharacterData`.
- Die Figur ist zusätzlich ein Speicher-Actor der Karte (Laufzeit-SaveID), ihre `FormattedVariables` enthalten nur `PlayerID`.
- **Bauteile (Components) werden nicht von selbst gespeichert.** Es gibt nur typisierte Speicherplätze (z. B. `SetFuelGeneratorComponentSaveData_BPI`). Bauteil-Daten nicht in `SetActorSaveData_BPI` legen – der Lader würde für den Schlüssel einen Actor erzeugen.
- **Erweiterbar ohne Struct-Änderung:** (a) `FormattedVariables` der Figur über Overrides von `GetFormattedVariables_BPI`/`LoadData_BPI` in `BP_AshPlayerCharacter` – gilt nur für Speichern/Laden in derselben Karte, geht bei Tod, Abmelden und Kartenwechsel verloren. (b) `STR_SaveData_Player.Attributes` (Liste `STR_Attribute {GameplayTag, Value}`), geschrieben mit `ChangePlayerAttribute_Server(AttributeTag, Value, Operation)`; die Werte fließen in die Bonus-Kennwerte der Figur (Wirkung auf die Anzeige nicht geprüft).

## 2. Status-Effekte und Ausdauer

### Anwenden und Entfernen (nur auf dem Server)

An `BP_AbilitySystemComponent` (Variable `AbilitySystemComponent` an `BP_Character_Base`):

- `ApplyStatusEffect(EffectHandle: DataTableRowHandle, InstigatorPawn: Pawn) -> Success`
- `CheckStatusEffectByHandle(StatusEffectHandle) -> Result`
- `RemoveStatusEffectByHandle(EffectHandle) -> Success`
- außerdem `CheckStatusEffectByID(Name)`, `RemoveStatusEffectByID(Name)`, `ClearStatusEffects()`; in `BP_AbilitySystemLibrary` Fassungen mit einem Actor als Ziel (`ApplyStatusEffectToActor`, `DoesActorHasStatusEffectWithHandle`, `RemoveStatusEffectFromActorByHandle`).

Verhalten:

- Der Griff ist eine Zeile in `DT_StatusEffects`; die Spalte `Handle` der Zeile muss auf sich selbst zeigen. Anwenden erzeugt einen Actor der Klasse `EffectClass` mit der Figur als Besitzer. Effekt-Actors replizieren nicht.
- **Zweimal derselbe Griff:** der vorhandene Effekt bekommt `AddToStack(1, RefreshDuration)`, begrenzt durch `MaxStack`.
- **Gleiche `EffectID`, andere Zeile:** der alte Effekt wird ersetzt. `EffectID = None` = Zeilenname.
- **Falle bei `BP_StatusEffect_OverrideSpeed` (abgeleitet):** Wird ein aktiver Tempo-Effekt nochmal angewendet, schaltet der verworfene Zweit-Actor beim Zerstören das Tempo-Limit **aus**. Immer erst `CheckStatusEffectByHandle`, dann anwenden. Es gibt nur einen Tempo-Platz je Figur (endet „Trapped“, endet auch ein anderer Tempo-Effekt).
- **`Duration = 0` = unbegrenzt**, bis der Effekt entfernt wird; die Anzeige blendet dann die Uhr aus.
- Die Zeit läuft in Schritten von `TickInterval` (Standard 1 s).

### Spalten von `DT_StatusEffects` (Struct `STR_StatusEffectInstance`)

`Handle, EffectClass, EffectID, Name, Description, Icon, IsPositiveEffect, Duration, MaxStack, EffectAttributes, EffectAttributesMapped, InstigatorDependencies, InstigatorDependenciesMapped, Options, CharacterAttributes, CharacterAttributesMapped, EffectDependencies, EffectDependenciesMapped, Handles`

- `EffectAttributes(Mapped)`: Stellwerte des Effekts selbst (Takt, Schaden). Ist die Mapped-Spalte gefüllt, gewinnt sie.
- `CharacterAttributes`: werden der Figur zugerechnet, solange der Effekt läuft. **Nur absolute Werte, keine Prozent.**
- Tempo (`BP_StatusEffect_OverrideSpeed`): kommt nur aus den Klassen-Standardwerten `OverridedWalkSpeed` / `OverriddedWalkInterpSpeed` – also eigene Kindklasse. Der Wert ersetzt Gehen, Laufen und Sprinten (Ducken nicht).
- Schaden (`BP_StatusEffect_TickDamage`): Spalte `EffectAttributesMapped`, Kennwert `EasyRPG.Attributes.StatusEffect.Damage.ValuePerSecond`. Nicht geprüft: Rüstung könnte 1 Schaden auf 0 senken.
- Kennwerte der Figur: `BP_StatusEffect_ChangeState` mit `CharacterAttributes`, z. B. `EasyRPG.Attributes.Base.MaxEnergy` −30. Kette: `UpdateEffectAttributes` → `CalculateAttributes` → `UpdateStateSettings` → `SetEnergyValues`.
- Anzeige (Symbol, Name, Beschreibung, rot/grün) und Speichern/Laden laufen für Spieler von selbst. Nach dem Laden kommen gespeicherte Effekte von allein zurück → vor dem Anwenden prüfen.

### Tempo der Spielfigur

Gehen 250, Laufen 450 (Standard), Sprinten 600, Ducken 150. „Trapped“ setzt 0.

## 3. Tageszeit, Schlafen

- ESRPG hat **keine Tageszeit**. Die Tageszeit im Tal kommt von MGE `BP_TimeOfDay` (`/Game/Vendor/MedievalGameEnvironment/Blueprints/`): lokal, nicht repliziert; Ereignisse `SetTimeOfDayTime(Time)`, `SetTimeOfDayMode("Free"|"Frozen"|"Checkpointed")`; im Modus Free läuft `Time += TimeScale × dt` (0,016667 h/s = 24-Minuten-Tag). In `L_AshValley` steht einer, in `L_AshTests` keiner.
- ESRPG hat **kein Schlafen im Bett.** `BP_Building_Bed` ist nur Wiedereinstiegspunkt (`TryInteract_BPI` schaltet den Besitz um). `IsSleep` / `FallAsleep` an `BP_Character_Player` ist der Körper eines abgemeldeten Spielers (`LogoutAnim`, Kapsel-Kollision aus).
- Laufende Werte (Hunger, Durst, Energie) sind Variablen an der Figur; `DT_Attributes` beschreibt Kennwerte (MaxHealth, MaxEnergy …), keine Füllstände.

## 4. Lagerfeuer

- **Brennt es?** `BP_Building_Campfire.TurnedOn` (bool, RepNotify) gilt auf Server und Mitspielern; `OnRep_TurnedOn` → `UpdateTurnedOn` schaltet Ton, Licht und `FireParticles`. `IsTurnedOn_BPI()` liefert denselben Wert. `BP_FuelGeneratorComponent.IsTurnedOn` repliziert nicht (nur Server).
- **Löschen (Server):** Schnittstellen-Nachricht `TryTurnOff_BPI()` an das Lagerfeuer → `FuelGeneratorComponent.TryTurnOff()` → `StopBurnCycle()`. Der Brennstoff des laufenden Zyklus ist dann schon verbraucht (Holz 20 s, Laub 5 s je Zyklus).
- **Wieder anzünden:** E → `UI_Container_Campfire` → Knopf „Ignite“ → `BPI_Player.TryTurnOn_BPI` → `TryTurnOnObject(Server)` → `TryTurnOn_BPI()` → `TryStartBurnCycle()`; braucht Brennstoff im Behälter. Zwei Wege umgehen `TryTurnOn_BPI`: der Brenn-Timer ruft `TryStartBurnCycle` direkt, und `LoadData_BPI` des Bauteils startet die Timer nach dem Laden neu.
- **Tabelle:** `DT_BuildingObjects`, Zeile `Building_Campfire`, Spalte `Class` = `BP_Building_Campfire_C` (zerstörbare Fassung in `DestructibleClass`). `DT_Items.Building_Campfire` zeigt auf die Zeile, nicht auf die Klasse. Die Klasse wird sonst nur von Karten mit gesetzten Lagerfeuern benutzt (drei ESRPG-Demokarten, `L_AshTests`).
- **Kindklasse:** nichts Besonderes nötig (`PlacedOnLandscape` ist schon an). Gesetzte Lagerfeuer in Karten müssen getauscht werden.

## 5. Interaktion, Schlaf-Funktionen

- **Ablauf E-Taste:** `BP_PlayerController` `InputActionInteract` (nur Drücken) → `BP_InteractionComponent.TryInteract(Client)(Release = true)` → Ziel aus der Kamera-Abfrage → `TryInteract(Server)(Release, TargetActor)` → `TryInteract_BPI(Release, PlayerController)` am Objekt. `Release` ist bei der E-Taste immer wahr; es gibt kein Halten und keine zweite Interaktions-Taste.
- **Zwei Aktionen an einem Objekt:** kein allgemeiner Weg. `UI_InteractionSwitcher` (`BPI_Player.OpenInteractionSwitcher_BPI(InteractionObject)`, z. B. Standfackel) hat Knöpfe An/Aus → `TryTurnOn_BPI()` / `TryTurnOff_BPI()` am Objekt, ohne Spieler-Parameter. Das Holzhammer-Menü braucht den Holzhammer in der Hand.
- **Schlaf an der Figur (Server):** `FallAsleep()` setzt `IsSleep = true` und spielt `LogoutAnim` (`AM_Jess_Sleep_Start`); `WakeUp()` setzt `IsSleep = false`, stellt das Tempo wieder her und spielt `LoginAnim` (`AM_Jess_Sleep_End`). Nachrichten: `FallAsleep_BPI`, `WakeUp_BPI`, `GetSleepState_BPI` (`BPI_PlayerCharacter`). `OnRep_IsSleep` schaltet die Kapsel auf „keine Kollision“ und die Schwerkraft aus. Der Animations-Blueprint (`ABP_Jess`, `ABP_Jess_MH`) liest `GetSleepState_BPI`.
- **Wer benutzt `IsSleep`:** Abmelden (`SpawnSleepPlayerCharacter_Server` → `FallAsleep_BPI`), Anmelden (`WakeUp_BPI`), `LoadCharacterData` (`IsSleep = nicht gesteuert`), `UpdateCharacterRotation` (dreht nicht), `Death`. KI-Wahrnehmung, Schaden, Hunger/Durst lesen es in den gelesenen Graphen nicht.
- **Eingaben sperren:** ESRPG hat dafür nichts. `InputAxisMoveForward/Right` rufen immer `AddMovementInput`. Abgeleitet: Eine gesteuerte Figur mit abgeschalteter Kapsel fällt durch den Boden, wenn die Bewegung nicht abgeschaltet wird.

## 6. HUD

- **Balken:** `UI_CharacterState` (Instanz `CharacterStateBar` in `UI_HUD`), läuft über Tick: `UpdateHealth/Energy/Oxygen/Hunger/Thirst/Mana` holen die Werte über `BPI_Player.GetCharacterHunger_BPI(OwningPlayer)` usw. Aufbau: `SizeBox_0 > Border_0 > VerticalBox_0 > {BreathingBox, ManaBox, HealthBox, EnergyBox, HungerBox, ThirstBox}`; nur die Balken und Texte sind Variablen.
- **Widget holen (eigener Rechner):** `GetController → GetHUD → Cast BP_HUD_Game → Variable HUD` (= `UI_HUD`). Keine Schnittstellen-Funktion dafür.
- **`UI_HUD`:** Wurzel `CanvasPanel_0` (keine Variable; `GetRootWidget` ist in Blueprint nicht aufrufbar – Einstieg über eine Widget-Variable und `GetParent`, siehe Befunde Task 2 unten). Variablen-Behälter: `ActiveStatusEffectsBox` (oben links 15/60), `EventMessagesBox` (oben links 100/100, wird bei jeder neuen Meldung geleert), `PickedItemsBox` (unten rechts), `CharacterStateBar` (Anker Mitte, Position −897/332).
- **Kurze Meldung an den Spieler:** `BP_PlayerManagerComponent.AddEventMessage(Client)(Text, TextColor)` → `UI_HUD.AddEventMessage`; erreichbar über die Variable `ManagerComponent` des Controllers. Alternativen: `BPI_Player.CreateFloatingTextAtLocation_BPI(Location, Text, TextColor, TextType)`, `AddChatMessage_BPI(Message)`.

### Befunde Interface Task 2 (07.10.2026, Spike HUD-Gerüst, Entscheidung 0008)
- **Designer-Namen der `UI_HUD`-Bauteile** (Widget-Variablen, in Blueprints `Variables|UI_HUD|Get<Name>`): `InventoryContainer` (UI_Inventory), `CharacterInformation` (UI_Character), `HotBar` (UI_Hotbar), `Journal`, `Map`, `Minimap`, `Dialogue`, `CraftingList`, `CraftingQueue`, `SelectedBlueprintInfo`, `TradingList`, `SelectedTradingItemInfo`, `LootContainerWidgetBox` (SizeBox) > `LootContainer`, `InteractionSwitcher`, `BuildingMenu`, `MalletMenu`, `EmoteMenu`, `Codelock`, `Chat`, `ActiveQuests`, `CharacterStateBar`, `DurabilityBar`, `GrowthBar`, `ItemDropBorder` (Vollbild, nimmt abgelegte Fächer an), `CrosshairImage`, `InteractionTextLabel`, `SelectedItemLabel`. Ash-Code verlässt sich auf `InventoryContainer`, `CharacterInformation`, `HotBar`, `Minimap`, `CrosshairImage`; die Prüfung zusätzlich auf `LootContainerWidgetBox`, `LootContainer`.
- **Fensterzustand:** Bools in `UI_HUD` (Kategorie State): `HUDIsOpen`, `InventoryIsOpen`, `ContainerIsOpen`, `TradeIsOpen`, `CraftingIsOpen`, `JournalIsOpen`, `MapIsOpen` (+`MapEnabled`), `DialogueIsOpen`, `CodelockIsOpen`, `InteractionSwitcherIsOpen`, `BuildingMenuIsOpen`, `MalletMenuIsOpen`, `EmoteMenuIsOpen`, `ChatIsOpen`. Die Fenster hängen mit **Property-Bindungen** daran (`Bind_Inventory_Visibility`, `Bind_Diary_Visibility`, `Bind_Map_Visibility` …) – `OnVisibilityChanged` feuert dabei nie (nur `SetVisibility` löst es aus; gemessen: 0 Ereignisse beim Öffnen des Inventars). Nur Hammer-, Bau- und Emote-Menü nutzen `SetVisibility`. `CloseHUD` setzt alle Bools auf false. `OpenCrafting`/`OpenContainer` setzen die **Canvas-Größe von `CraftingList` selbst** (540×900 bzw. 540×470) – eine Ash-Anordnung muss nach dem Öffnen neu gesetzt werden. `OpenContainer` erzeugt das Behälter-Widget je `ContainerWidgetClass` neu (`AddChild` in `LootContainerWidgetBox`).
- **Fenster öffnen/schließen wie die Tasten:** Controller (`BP_PlayerController`, Graph Inputs): I/J/M = wenn HUD zu: Fenster auf bzw. `CloseHUD_BPI`; wenn HUD offen: anderes Fenster → `CloseHUD_BPI` dann `Open…_BPI`, eigenes → `CloseHUD_BPI`. Tab (`ToggleHUD`): HUD offen und kein Untermenü → `CloseHUD_BPI`, sonst `OpenInventory_BPI`. Q (`EmoteMenu`) nur bei geschlossenem HUD (`OpenSubMenu(Client)`). Esc/Pos1 = `OpenPauseMenu(Client)` (auch bei offenem Fenster). Enter (`ToggleChat`): HUD offen → `CloseChat_Client` (ruft `CloseHUD_Client`, schließt also auch ein offenes Fenster), sonst `OpenChat_Client` (ruft `OpenHUD_Client`: `HUDIsOpen` ist bei offenem Chat true) – über einem offenen Fenster öffnet sich der Chat nie (gemessen 07.10.: Enter bei offenem Inventar → Chat zu, Fenster zu). Die `BPI_Player`-Funktionen am Controller (`CloseHUD_BPI`, `OpenInventory_BPI` (Kategorie Interactions), `OpenJournal_BPI`, `OpenMap_BPI`) rufen Server-RPCs des `BP_PlayerManagerComponent` (`CloseHUD(Server)`, `OpenJournal(Server)` …), die als Client-RPC zurückkommen (`OpenJournal_Client` → `OpenHUD_Client` → `BP_HUD_Game.OpenHUD` + `UI_HUD.OpenJournal`). Lokale Funktionen `*_Client` gibt es als Graphen (für Prüfungen).
- **Fokus:** `BP_HUD_Game.OpenHUD` setzt `SetInputModeGameAndUI(HUD)`, aber `UI_HUD` ist nicht fokussierbar („PIE: Warning: The widget … does not support focus“) – die Tasten gingen bei ESRPG am HUD vorbei direkt an den Controller. Ein fokussierbares HUD-Widget (`WBP_AshHUD` schaltet `IsFocusable` zur Laufzeit ein; der Klassen-Standardwert kommt bei der Instanz nicht an) bekommt die Tasten zuerst; nicht behandelte Tasten laufen weiter an den Controller (gemessen mit Pos1 → Pausenmenü), **außer Tab und Pfeiltasten**: die macht `SWidget::OnKeyDown` eines fokussierbaren Widgets zu Slate-Navigation (Fokus springt weg, ESRPG bekommt nichts) – darum behandelt `WBP_AshHUD` Tab selbst (schließt wie `ToggleHUD`) und schluckt Pfeiltasten bei offenem Fenster.
- **Pausenmenü** (`UI_PauseMenu`) hält das Spiel an: Spielzeit und Welt-Zeitgeber (auch die des HUD) stehen; `BP_HUD_Game.ClosePauseMenu` allein hebt die Pause nicht auf (gemessen 07.10.).
- **Fächer:** `UI_ItemSlotsBox.SlotsPerRow` (öffentlich) bestimmt das Raster in `CreateSlots`/`ResizeSlots`; zur Laufzeit setzbar, vorhandene Fächer über ihre GridSlots neu einreihbar (gemessen, `WBP_AshHUD.SetSlotColumns`). Inventar hat 18 Fächer à 6 Spalten; die Fächer sind 96 px breit – bei 576 px Rahmenbreite passt die 6. Spalte nicht ganz. `UI_ItemSlot.ItemData` (Struct mit `ItemHandle.RowName`) zeigt den Inhalt; Ziehen/Ablegen ist Slate-Drag & Drop an `UI_ItemSlot` und funktioniert auch, wenn das Inventar in einen anderen Eltern-Container (NamedSlot) umgehängt wurde.
- **Kein Einstieg in UserWidgets:** `GetRootWidget`/`GetWidgetFromName` sind in 5.8 nicht Blueprint-aufrufbar. `BFL_AshUI.EntryOf` kennt je ESRPG-Widget-Klasse eine Widget-Variable (Tabelle `ENTRY` in `Tools/add_ui_style.mjs`, 80 Klassen); `FindRoot` steigt von dort mit `GetParent` zur Wurzel. Ohne Widget-Variable und darum nicht umfärbbar: `UI_DraggedItem` (das gezogene Fach-Bild), `UI_ItemDropBorder`.

### Befunde Interface Task 3 (07.10.2026, HUD „Hexer-Grundriss“)
- **`UI_HUD` tickt im Kind nicht:** `UI_HUD.EventTick` ruft `UpdateInteractrionText`, `UpdateDurabilityBar`, `UpdateGrowthBar`; im Kind `WBP_AshHUD` (kein eigener Tick) lief das nicht – der Interaktionstext blieb leer (gemessen: Ziel gültig, `CheckCanInteract_BPI` true, Text erst nach einem Aufruf von Hand). `WBP_AshHUD.HudTick` (0,1 s) ruft die drei Funktionen jetzt selbst. Betraf seit Task 2 auch die Haltbarkeits-/Wachstumsleiste.
- **Interaktionstext:** `UpdateInteractrionText` leert `InteractionTextLabel` nicht, wenn das Ziel wegfällt (nur bei `CheckCanInteract` false); Ash leert ihn ohne Ziel selbst. Format „[{Taste}] {Text}“.
- **Schnellleiste:** Größe = `Slots` der Komponente `HotbarContainer` (`BP_HotbarComponent`, geerbt von `BP_Character_Player`); `UI_HUD.InitPlayerContainers` legt die Fächer danach an (`UI_ItemSlotsBox.SlotsPerRow` 6). Platzwahl der Tasten 1–6: `BP_PlayerController` Inputs → `BP_PlayerManagerComponent.TryToSelectHotbarSlot(Server)(TargetSlot)`; Rückweg `UI_HUD.HotbarSlotSelected(HotbarSlot)` → `UI_ItemSlot.SetSelected` tauscht nur die Rahmen-Textur (`T_UI_Button_Frame_003`/`_002`). `UI_HUD.SelectedHotbarSlot` = gewähltes Fach (Widget), `UI_ItemSlot.SlotNumber`.
- **Meldungen:** `UI_HUD.AddEventMessage` leert `EventMessagesBox` und hängt alle Einträge der Liste `EventMessages` neu an – wer eine Meldung entfernen will, muss sie auch aus `EventMessages` nehmen. `OnItemPicked(Item: STR_Item)` erzeugt `UI_Item` in `PickedItemsBox` (Ash ersetzt das durch eigene Log-Zeilen).
- **Zustände:** `UI_HUD.AddStatusEffect(StatusEffectData)` hängt `UI_StatusEffect` (100 × 100, `BlueprintSizeBox`, `Background`, `Icon`, `Frame`; Zeit/Anzahl ohne Variable) an `ActiveStatusEffectsBox` (VerticalBox).
- **Quests:** `UI_ActiveQuests` (`TitleTextBox`, `ActiveQuestsBox` mit `UI_ActiveQuest`: `QuestNameLabel`, `QuestProgressLabel`), neu aufgebaut in `UI_HUD.UpdateActiveQuests`.
- **Gegner-Leiste:** `UI_WorldCharacterState` (Tick → `UpdateHealth`; `CharacterNameLabel`, `HealthBar`, `HealthLabel`; Wurzel `SizeBox_0` 400 breit) ist die `StateWidget`-Klasse; sichtbar macht sie bei Ash `AC_AshLockOn.UpdateBars` (Lock-on, Lebensverlust oder Treffer vor weniger als `TargetBarSeconds` = 5 s).
- **Versions-Banner:** `Border_0` (gedreht, „ESRPG Version 5.0“) oben rechts in `UI_HUD`, keine Variable – Ash blendet es über den Namen aus.

## 7. Kampf (gelesen 04.10.2026 für Paket 7a)

- **Klassenkette:** `BP_AshPlayerCharacter` → `BP_Character_Player_Survivor` (leer) → `BP_Character_Player` → `BP_Character_Base` → Character. KI-Nahkämpfer: `BP_Character_Human_Melee` → `BP_Character_Human` → `BP_Character_Base`.
- **Schadensweg (Server):** alles läuft über `BP_DamageSystemLibrary.ApplyAdvancedPointDamage(DamagedActor, DamageData, HitFromDirection, HitResult, EventInstigator, DamageCauser)` → prüft `bCanBeDamaged` → `BPI_DamageSystemActor.ApplyPointDamage_BPI` → `BP_Character_Base`-EventGraph: `if CheckBlocking(...) → HitBlocked(...) else DamageTaken(...)`. **`HitFromDirection` ist die Position des Angreifers**, keine Richtung. `STR_DamageData`: Damage, DamageTypeClass, IsCriticalHit, ShowDamageText, BreakBlock, InterruptAnimation, ShowPlayerReactionEffects. Nahkampf (Spieler und KI) und Pfeile/Fallen nehmen denselben Weg.
- **Haken für Kinder:** `CheckBlocking(DamageData, InstigatedBy, DamageCauser, HitInfo) → bool` (ESRPG: `IsBlocking AND NOT BreakBlock`) – einziger Punkt für Block-Kegel, Parieren, Block-Kosten. `DamageTaken` (false ohne Eltern-Aufruf = Treffer ignoriert), `HitBlocked`, `CalculateTakenDamage` sind ebenfalls überschreibbar. `BP_DamageSystemComponent` ist nur Rechnung (Resistenzen), kein Haken.
- **Block:** Rechte Maustaste → `ItemSubInteraction` → `SetBlockingMode(true)` setzt `ShouldBlocking`; die Anim-Blueprints spielen Block_Start → Cycle → End. **`IsBlocking` setzt erst die Block_Cycle-Animation** (NotifyState Zustand 3) – während Block_Start schützt nichts. Geblockt = 100 % abgefangen („Blocked!“), keine Richtungsprüfung, keine Ausdauerkosten. Ein nicht geblockter Treffer ruft `ResetInteractionStates` (setzt auch `ShouldBlocking` zurück).
- **Angriff:** kein GAS. Linke Maustaste → `ItemMainInteraction` → `TryAttack` spielt `FirstAttackAnims[Haltung]` (Zeilen in `DT_AshAnimations_Player`, Schwert `Attack_Sword_A1–A3`, Slot „Shooting“), Kombo über `TryContinueAttack`/`BP_NotifyState_ContinueAttack`. Zustände: `IsAttacking`, `UpperBody`, `InCombatStance` (5 s nach Angriff). Trefferprüfung: `BP_Notify_TraceDamage` → `TraceDealDamage(Server)` = Box-Abfrage vor der Figur (Reichweite Attribut `AttackRange`, Standard 75), keine Waffen-Sockel.
- **Ausdauer:** `Energy`, `MaxEnergy`, `EnergyRegeneration` (Base, Attribut, **nie pausiert**), am Spieler `BaseEnergyRestoration` (pausiert durch `BlockEnergyRestoration`, das `ChangeEnergy` bei jedem Verbrauch für `BlockEnergyRestorationTime` setzt), `AttackEnergyConsumption`, `SprintEnergyConsumption`, `IsTired` (< 5, halber Schaden).
- **Treffer-Reaktion:** `DamageTaken` spielt bei `InterruptAnimation` `HitReactionAnims[Haltung]` oder `DefaultHitReactionAnim` (`HitReaction_Default` → `A_Jess_Combat_OH_Hit_01`) über `TryPlayMontageOrAnimation`; **keine Richtungslogik**.
- **Anzeige:** Lebensbalken über Figuren = Widget-Bauteil `StateWidget` (`UI_WorldCharacterState`) an `BP_Character_Base`, sichtbar bei `ShowCharacterState` und Spieleinstellung `ShowEnemyCharacterStates`. Schadenszahlen = `BP_FloatingText` über `CreateFloatingTextAtLocation_BPI`, Spieleinstellung `ShowFloatingText`, je Treffer `DamageData.ShowDamageText`.
- **Kein Lock-on** in ESRPG. Nutzbar: `SetAimingMode`/`ShouldAiming`, `UpdateCharacterRotation` (Figur folgt der Kamera), `IsBlockRotation`.
- **Tod:** `BP_Character_Player.Death` → Eltern-Tod (IsAlive false, bCanBeDamaged false), bei `ClearItemsOnRespawn` `MakeDeathLoot` (Inventar + Ausrüstung + Schnellleiste in `BP_LootContainer`). Respawn: erster eigener Actor mit `BPI_RespawnPoint` (nur `BP_Building_Bed`), sonst PlayerStart.
- **Tod in Ash (Paket 7e, 10.10.2026):** `BP_AshPlayerCharacter` überschreibt `ChangeHealth`, `MakeDeathLoot` (ereignisförmig -> Ereignis ruft
  `AshMakeDeathLoot`), `AddRespawnItems_BPI`, `TryInteract`, `CheckCanInteract_BPI`, `GetInteractionText_BPI` – vollständige Kopien Stand V5
  10.10.2026 ohne Eltern-Aufruf (`Tools/add_tod_grab.mjs`), bei ESRPG-Update abgleichen. Ablauf: `ChangeHealth` bei 0 Leben -> `AshHealthZero`:
  im Koop mit einem stehenden Mitspieler und nicht schwimmend am Boden (`AC_AshDowned`, 30 s, IsAlive aus = Weg A), sonst ESRPG `Death`.
  `AshMakeDeathLoot`: Inventar + Schnellleiste in `BP_AshGrave` (Jutesack ohne Physik am Boden, 3 Spieltage), Ausrüstung bleibt am
  `BP_AshPlayerState` (`AshKeptEquipment`) und kommt nach dem Wiedereinstieg über `AddRespawnItems_BPI` -> `AshAfterRespawn` zurück; dort auch
  das Versetzen an den Aufwachpunkt (`AshWakeKind`/`AshWakeLocation`). Grab-Ort, Aufwachpunkt und Am-Boden-Zustand sind repliziert; die
  Anzeigen lesen sie selbst. Schaden von einem anderen Spieler-Controller zählt nicht (`ChangeHealth`).
- **Prüf-Falle Netz:** Netz-Nachrichten, die in einem aus Python angestoßenen Aufruf entstehen (z. B. `Death(Client)` nach `Death` per
  `call_method`), kommen beim Mitspieler nie an. Prüfungen lösen Netzwege über Blueprint-Zeitgeber aus (`AC_AshDowned.ServerTick` -> `Expire`).
- **Server-Befehle (RPC):** ESRPG-Ereignisse heißen „Name (Server)“ (Leerzeichen!). Eigene Server-Ereignisse: per MCP `add_event` anlegen, Kennzeichen „Run on Server“ + „Reliable“ über die Editor-Oberfläche setzen (`Tools/ash_rpc.mjs`; DSL und Python können das nicht). **Aus Python aufgerufene Server-/Multicast-Befehle kommen nie an** (Python läuft außerhalb des Netz-Zusammenhangs des Fensters) – in Prüfungen über einen Blueprint-Timer auslösen.

## 8. KI (gelesen 03.10.2026, für Paket 7b)

Quelle: DSL der KI-Blueprints, Baumstruktur der Behavior Trees und Klassen-Standardwerte (Python, nur gelesen). „Abgeleitet“ = aus den Graphen gefolgert, nicht im Spiel geprüft.

### Gerüst
- **Klassen:** `BP_Character_Human_Melee/_Archer/_Ranged` sind leere Kinder von `BP_Character_Human`, sie unterscheiden sich nur in den Waffen-Standardwerten. Die KI-Logik liegt in `BP_Character_Base` (Gruppe „AI“), die Combat-Wahl in `BP_Character_Human.UpdateBehaviorTree`.
- **Controller:** Human = `BP_AIController_Detour` (DetourCrowd = Ausweichen untereinander), `AutoPossessAI` = platziert oder gespawnt. `BeginPlay` (Server): `UseBlackboard BB_Base`, 0,1 s warten, `RunAI_BPI` → `RunAI` schreibt GuardLocation (= Startpunkt), ChasingDistance, ThreatDistance, Reach-/Melee-/RangeDistance ins Blackboard und startet über `EnableAI` → `UpdateBehaviorTree` den Baum (`OverriddenBehaviorTree`, sonst `DefaultBehaviorTree` = `BT_Base`; `BT_Human` ist gleich gebaut, aber unbenutzt).
- **Wahrnehmung** (Bauteil am Controller-Asset, gilt für alle): Sicht 1000 (verlieren 1100), 70°, MaxAge 15 s; Gehör 300, MaxAge 3 s; alle Zugehörigkeiten. `OnTargetPerceptionUpdated` → `UpdatePerceptionTarget_BPI`. Ein Sichtverlust löscht das Ziel nicht.
- **`ActionsComp` (PawnActions, in 5.8 entfernt):** in keinem Graphen der Controller, Tasks, Services, Decorators oder Figuren benutzt → ungefährlich.
- **Baum `BT_Base`:** `IsEnabledAI` → Selector: `CurrentOrder` gesetzt → Orders | `ThreatActor` gesetzt → { `TargetActor` gesetzt → **Combat** | `IsScared` → **Scared** | sonst `UpdateThreat` (300) } | kein ThreatActor → **NoThreat**. Die vier Zweige sind `RunBehaviorDynamic`. Sie werden per `InjectSubBehaviorTree(Tag)` aus der Map `SubBehaviorTrees` gefüllt (`EasyRPG.BehaviorTree.Combat/Scared/Orders/NoThreat` → `BT_Sub_Combat_Melee_Base`, `BT_Sub_IsScared_Base`, `BT_Sub_Orders_Base`, `BT_Sub_NoThreat_Base`). Human überschreibt beim Start den Combat-Eintrag je nach `Stance` der Waffe mit `MeleeBehavior` / `RangedBehavior` / `BowBehavior`. Das sind **Behavior-Tree-Verweise, keine Structs**. Eigenes Verhalten heißt: BT duplizieren und im Kind eintragen.
- **NoThreat:** Mit PatrolPoint (= Spawnpunkt) gibt es Patrouille und AFK-Animation. Ohne PatrolPoint läuft die Figur alle paar Sekunden 3–5 m zufällig um GuardLocation und rennt zurück, wenn sie mehr als 10 m entfernt ist.

### Feind erkennen (Frage 1)
- `UpdatePerceptionTarget(Actor, Override)` (Server, nur bei `IsEnabledPerception`): Das Ziel muss leben und `TargetIsThreat` sein. Gilt `CanAttack` und (`IsAggressive` oder `TargetIsEnemy`) und Abstand ≤ `AggressionDistance` → `UpdateTargetActor`. Sonst bei Abstand ≤ `ThreatDistance` nur `UpdateThreatActor`.
- `TargetIsEnemy` = Fraktion in `Relationships.EnemyFactions` oder in `AggressiveActors`, nicht in `GroupActors`. `TargetIsThreat` = Fraktion **nicht** in `FriendlyFactions` oder in `AggressiveActors`. `TargetIsFriendly` = in `FriendlyFactions` oder in der Gruppe. `Relationships` kommt aus `RelationshipsHandle` (Zeile in `DT_Relationships`, Struct `STR_Relationships {FriendlyFactions, EnemyFactions: Array<E_Faction>}`).
- `E_Faction`: Player 0, Undead 1, SmallAnimals 2, Human 3, Chickens 4, Pigs 5. `DT_Relationships` (F = freundlich, E = Feind): Player F(SmallAnimals) E(Undead); Human F(SmallAnimals, Human) E(Undead); Undead F(Undead, SmallAnimals) E(Player, Human); Undead_Trader und Undead_Npc nur F; Chickens/Pigs E(Undead).
- Human-Standard: `IsAggressive` false, `CanAttack` false, `CanDefend` true (`InitCharacter` setzt CanAttack = CanDefend OR CanAttack), `AggressionDistance` 5000, `ThreatDistance` 300, `ChasingDistance` 5000 ab GuardLocation (`CheckChasingDistance` an). Der Spieler ist für Humans also nur eine „Bedrohung“. Erst ein Treffer (`ApplyPointDamage_BPI`/`AnyDamage` → `AddAggressiveActor`) macht ihn zum Ziel.
- **Für Banditen:** einen neuen Eintrag in `E_Faction` anlegen (z. B. `Bandit`), dazu eine Zeile in `DT_Relationships` mit F(Bandit) E(Player, Human …). Im Kind `Faction` und `RelationshipsHandle` setzen und `IsAggressive` auf false lassen (true würde alles Nicht-Freundliche angreifen, auch Tiere). Ohne neue Klasse geht es auch am Spawnpunkt über `OverrideRelationships` + `SpawnFaction` + `RelationshipsHandle`. Sicht 1000 ist für Bogenschützen zu kurz → eigenes Controller-Kind mit größerem Sichtradius.

### Kampf (Frage 2)
- Distanzen an der Figur (gehen ins Blackboard): `ReachDistance` 50, `MeleeDistance` 100 (Undead 200), `RangeDistance` 1000, `ThreatDistance` 300. Tempo: Gehen 250, Laufen 450.
- **`BT_Sub_Combat_Melee_Base`:** Services sind CheckTarget (alle 0,1 s: Ziel tot oder weiter als ChasingDistance → Ziel löschen) sowie Abstand und Drehung (alle 0,25 s). Die Zweige in Reihenfolge:
  1. Abklingzeit + InRange 500 → `TryTaunt` (Humans haben keinen Taunt, `TryTaunt` liefert false).
  2. Befehl HoldPosition → stehen bleiben, angreifen und blocken.
  3. Abstand ≤ 500 → gehen. Bei ≤ MeleeDistance warten, sonst `MoveToTarget` (Radius MeleeDistance − 50). Dazu zwei Services: `Action_Attack` (≤ MeleeDistance, ±15°, Abklingzeit „Attack“ 0 s → `TryAttack_BPI` alle 0,1 s, Kombo über `TryContinueAttack`) und `Action_Block` (Ziel im Zustand Attacking, ≤ MeleeDistance + 200, ±30°, Abklingzeit 5 s, `TryBlock(0,8 s)` = `ShouldBlocking`).
  4. Sonst zum Ziel rennen.
- **Nahkämpfer umkreisen das Ziel nicht und verteilen sich nicht darum.** `BP_AI_Task_MoveStrafe` steckt nur im Hahn-Baum; `MoveBack` und der `TryBlock`-Task werden nirgends benutzt.
- **`BT_Sub_Combat_Bow_Base`** (Archer-Waffe `Weapon_Bow`):
  - Innerhalb RangeDistance bleibt der Schütze stehen. `Action_BowCharge` (Abklingzeit 1 s) spannt den Bogen, `Action_BowRelease` schießt bei ±10° und Abklingzeit „Shoot“ 3 s.
  - Näher als ThreatDistance + 100 → `UpdateTargetLocation` (100–300 weiter weg, 0–5°), er weicht zurück und schießt dabei.
  - `TargetIsBlocked` (Kugel-Trace) → seitlich um 10–15° versetzen. Sonst alle paar Sekunden um ±100 und 15–30° umsetzen.
  - Außerhalb der Reichweite → zum Ziel rennen.
  - Der Abstand hängt also nur an `RangeDistance` und `ThreatDistance`.
- `BT_Sub_Combat_Ranged_Base` = Schusswaffen (Aiming/Shoot/Reload), für uns unwichtig.

### Fliehen (Frage 3)
- `UpdateThreatActor` setzt `IsScared` nur, wenn `CanAttack` false und `CanBeScared` true ist. Humans haben wegen `CanDefend` immer CanAttack → sie **fliehen nie**. Eine **Lebens-Schwelle gibt es nirgends**. `BT_Sub_IsScared_Base`: rennen, `RunAway` 4–5 m vom Ziel weg, `UpdateThreat`(300), dann von vorn.
- Combat steht im Baum **vor** Scared, also muss zum Fliehen das Ziel weg. Abgeleitet: Im Kind bei Leben < 25 % `CanAttack` auf false setzen, `ClearTargetActor`, `SetScared(true)` und den Threat setzen; den RunAway-Abstand im eigenen Baum vergrößern.

### Gruppen und Alarm (Frage 4)
- `FriendlyAlarm(Ziel)` läuft bei einem neuen Ziel und bei Schaden: eine Kugel mit `AlarmRadius` (500) auf Pawns. Jeder, der `TargetIsFriendly` ist, bekommt `AddAggressiveActors_BPI` + `SetAlarmTarget_BPI` und greift dasselbe Ziel an. Das läuft über die Fraktion → ein Lager-Alarm geht mit gleicher Fraktion und größerem `AlarmRadius`.
- `GroupLeader`/`GroupActors`/`GroupFaction`/`CurrentOrder` gehören zum **Gefährten-System** (`AddCompanionToGroup_BPI`, `SetOrder…_BPI`; der Zweig Orders hat Vorrang). `E_Order`: None, MoveToLocation, AttackLocation, FollowTarget, AttackTarget, GuardTarget, HoldPosition. Gruppenmitglieder übernehmen Fraktion und Beziehungen des Anführers. Es gibt keinen Anführer-Angriff und keine Formation.

### Spawnen (Frage 5)
- `BP_SpawnPoint` (`/Game/EasySurvivalRPG/Blueprints/Misc/NpcSystem/`, Kind von `BP_PatrolPoint`, mit NavigationInvoker). Variablen:
  - `SettingsHandle` = Zeile in `DT_SpawnSettings`; **überschreibt beim Init alle Einzelwerte**.
  - `CharacterClass`/`RandomClasses`, `SpawnRadius` 300, `MaxSpawnCount` 1, `InitialSpawnCount` 1, `InitialSpawnMax`.
  - `RespawnTime` 5 s (DT-Zeilen: 60 s), `RespawnCount`, `RespawnToMax`, `StartRespawnOnCount`, `StartRespawnOnAnyDeath`.
  - Level-Bereich, `OverriddenLootList`, `OverriddenBehavior`, Fraktions-Override.
  - `ActivateOnBeginPlay`; `ActivateByPlayerCollision` + `DeactivationDistance` (zerstört die Gespawnten, wenn kein Spieler mehr da ist); Spieler- und Spiel-Tag-Abfragen.
  - Eine Tageszeit-Bedingung gibt es nicht.
- Ablauf: `Spawn` an `GetRandomReachablePointInRadius` (**braucht Navmesh**) → `InitSpawnedCharacter` (`SetSpawnSettingsAI`: PatrolPoint = Spawnpunkt, Behavior, Fraktion; `OverrideLootHandle`; bindet `OnDeath`/`OnDestroyed`). Tod → `RemoveSpawnedCharacter` → `CheckRespawn` → Timer `RespawnTime` (in Sekunden) → `TryRespawn`.
- Speichern: Der Spawnpunkt hält `SpawnedCharacters` (Save-IDs), den Rest-`RespawnTimer`, `IsActivated` und `SpawnCount`. Figuren speichern IsAlive, Leben, GuardLocation, Level, Gruppe, Befehl, PatrolPoint und AggressiveActors. Tote Laufzeit-Figuren werden nicht gespeichert.

### Tod, Beute, Erfahrung (Frage 6)
- `Death`: IsAlive false, `OnDeath`, `PlayerKillCharacter_BPI(Killer)`, `SpawnDeathLoot`, `DisableAI`, Zerstören nach `DestroyCharacterTimer` (60 s). Humans spielen zusätzlich die Todes-Animation `Death_Default` oder fallen in den Ragdoll.
- Human-Beute: Die Waffe fällt als Gegenstand (`DropWeaponItemOnDeath`). Dazu kommen die `LootHandle`-Zeile (bei Humans leer; die Zeile `Human_Loot` gibt es) und die Ausrüstung (`DropEquipmentItemsOnDeath`), alles in einem `BP_LootContainer` an der Leiche.
- Erfahrung: `GetExperienceForKilling` = `ExperienceForKillingInitial` (Human 100, Undead 50) + PerLevel × Level.

### Ausrüstung und Mesh (Frage 8)
- Waffe: `RandomizeWeapon` wählt eine zufällige Zeile aus `RandomWeaponSets` (DT_LootLists: Melee `Human_Weapons_Melee`, Ranged `Human_Weapons_Ranged`, Basis alle drei) und legt `WeaponItem` in die Schnellleiste. Archer hat eine leere Liste und fest `Weapon_Bow`. Rüstung: `RandomizeEquipment` wählt aus `RandomEquipmentSets` (`Mannequin_GoldedSet/MetalSet/RopeSet`). Beides läuft im Construction Script (Server).
- Mesh: modulares „Jess“ (`SK_Jess_Skeleton`). Das Haupt-Mesh ist `SK_Jess_Accessory_001` mit `ABP_Jess`; Head/Body/Pants/Hands/Feet folgen per Leader Pose. Das Construction Script baut Material-Instanzen und würfelt `Random*Meshes` und Farben. Ausrüstungs-Meshes hängen an `EquipmentCharacterID` = „Jess“. Für ein fremdes Mesh: Construction Script im Kind ohne Parent-Aufruf, `RandomizeMeshes`/`RandomizeEquipment` aus, eigenes ABP. `UpdateCharacterMeshes` lässt sich per DSL nicht lesen (Zyklus-Fehler).

## Wasser, Luft, Trinken (abgelesen 04.10.2026, Wasser-Plan)

- **Schwimmen:** Engine-Mechanik über ein Physics Volume mit „Water Volume“. `BP_Character_Human.CheckSwimming` (jedes Bild) regelt Tempo, Tauchen (`ShouldDive`) und das Auftauchen von selbst (ohne Tauch-Taste ist die Figur nach ca. 0,5 s oben).
- **Luft:** `CheckSwimming` schießt beim Schwimmen einen Objekt-Strahl (Objekttyp **Water** = `ECC_GameTraceChannel6`) von 50 cm über bis 50 cm unter `BreathPoint`. Treffer und Fläche höchstens 20 cm über dem Kopf: keine Luft verbraucht. **Kein Treffer: Luft wird verbraucht** – ohne Wasserfläche also auch an der Oberfläche. `CheckOxygen`: Verbrauch 2,5/s, Erholung 50/s, bei 0 Luft 20 % Leben je Sekunde.
- **Wasserfläche:** `BP_WaterPlane.InitCollisionSettings` setzt alle Bauteile auf QueryOnly, Objekttyp Water, alles ignorieren, `WaterTrace` (Kanal 5) = Block, WorldDynamic = Overlap. Die Kollision liegt ca. 30 cm über der sichtbaren Fläche. Die Actor-Bounds enthalten das Editor-Symbol (256 cm) – Spiegelhöhe = Actor-Höhe.
- **Interaktion (E):** `BP_InteractionComponent.TryHitObject` = Strahl von der Kamera auf Kanal **Visibility**; Ziel braucht `BPI_InteractionObject`; `TryInteract(Server)` ruft `TryInteract_BPI(Release, PlayerController)` **auf dem Server**, beim Drücken (Release = false) und Loslassen (true).
- **Durst/Hunger:** `BP_Character_Player.ChangeThirst(Value, Percent)` / `ChangeHunger`. Gegenstände wirken über Zeit (`BP_Ability_ChangeState`, z. B. Wasserkrug ca. +1,25 Durst je Sekunde).
- **Gegenstand benutzt:** `ItemUsed` (lokal) -> RPC `ItemUsed(Server)` -> Funktion `ItemUsed_Server`: Fähigkeit auslösen (`TryToUseAbility`), Verbrauchbares über `TryToConsumeItem_BPI` am Controller verbrauchen. **Ash überschreibt `ItemUsed_Server` in `BP_AshPlayerCharacter` – Kopie des ESRPG-Originals (Stand ESRPG V5, 04.10.2026) plus `AC_AshWater.OnItemUsed`; bei einem ESRPG-Update abgleichen** (`Tools/add_water.mjs` §4, Prüfung `check_water.py benutzen`).
- **Inventar:** `BP_ContainerComponent`: `TryAddItemsorDrop(Items)`, `CheckRequiredItems`, `RemoveRequiredItems` nehmen `STR_Item` (Zeile in `DT_Items` + Anzahl; `ItemsLibrary.ItemIDToHandle`), `GetItemList` = Map ID -> Anzahl, `GetItem(Slot)`.
- **Per Skript nicht möglich:** ein Interface an ein Blueprint hängen; ein Blueprint von `PhysicsVolume` ableiten.

### Angeln (gelesen 04.10., noch nicht ausprobiert – Spike zurückgestellt)

- Angel `Usable_FishingRod` (`BP_UsableItem_FishingRod`), Köder `Ammo_Worms`. Auswerfen = Fähigkeit `BP_Ability_Launch_Floater`: der Schwimmer `BP_Projectile_Floater` ist ein **Projektil**.
- Der Schwimmer hat eine Komponente `CheckWaterCollision`; ihr Überlappen (Server) startet `StartFishing` + `WaterHit`. Ein gewöhnlicher Treffer (`EventHit`) zerstört den Schwimmer. **Offen für den Spike:** worauf `CheckWaterCollision` anspricht (Objekttyp Water? Physics Volume?) – unsere Fläche `WaterSurface` überlappt nur WorldDynamic und blockt WaterTrace/Visibility.
- `StartFishing`: Kugel-Suche (1 cm, Objekttyp `ObjectTypeQuery2` = WorldDynamic) am Schwimmer nach `BP_FishingPlace_Base` → Zeit bis zum Biss aus dem Platz (`GetRandomCatchFishTime`, Min/Max), Beute aus `CatchFishLootHandles` des Platzes. Ohne Platz: nur wenn `UseOnlyFishingPlaces` aus ist, dann mit den Werten des Schwimmers (überall angeln möglich).
- Biss: `FishOnTheHook` (Schwimmer-Animation `A_Floater_Take`), nach `FishOffTime` wieder weg. Einholen = `TryCatchFish` (über AnimNotify `BP_Notify_CatchFish`): Beute per `TryAddItems` ins Inventar, Schwimmer weg. Schnur reißt ab `FishingLineMaxDistance`.
- `BP_FishingPlace_Sphere` = Basis + Kugel `FishingSphereCollision` (Radius `SphereRadius`), sonst leer.

### Befunde Interface Task 4 (08.10.2026, Fenster Teil 1)
- **Inventar:** `UI_Inventory` hat keinen Kategorie-Filter (`UI_CategorySelector` gibt es nur in `UI_CraftingList`), keine Sortier-,
  Wegwerf- oder Mengenfunktion. `UI_Character`: nur 6 Ausrüstungsplätze (`Equipment_Head/Body/Pants/Hands/Feet/BackpackSlot`), Waffen
  liegen in der Schnellleiste; `CharacterRenderImage` (Umschalter-Index 1) hat keinen Pinsel und wird nie gewählt → keine Vorschau.
  `OpenInventory_Server` öffnet immer auch das Handwerk der Figur (`CraftingIsOpen` true mit dem Inventar); an Stationen
  `OpenCraftingPlace_Server` = Handwerk + Behälter (`ContainerIsOpen` + `CraftingIsOpen`).
- **BPI-Pins** (für Ash-Knöpfe): `QuickActionContainerSlot_BPI(Container, Slot)` (= Rechtsklick), `TryDropItemFromSlot_BPI(FromContainer,
  FromSlot, FromSlotType, Amount)`, `StartCrafting_BPI(Blueprint, Amount)`, `CancelCrafting_BPI(IndexInQueue)`,
  `UpdateQuestTrackingState_BPI(QuestNoteID, QuestIsTracked)`, `GetJournalNotes_BPI` → `STR_JournalNote {NoteID, NoteType
  (E_JournalNoteType: 0 aktiv, 1 erledigt, 2 gescheitert, 3 Hinweis), Name, Text, QuestProgressText, QuestIsTracked}`.
- **Tagebuch:** `UI_Journal` startet in der Kategorie „Information“; Auswahl = `UpdateNoteCategory(Typ)` + `NoteSelected(Widget)`;
  Fortschritt „- Collect Stones [ 0 / 3 ]“ je Aufgabe, Zeilen mit CRLF. `StartQuest_Server(QuestClass)` lässt sich auf dem Host direkt
  rufen (Demo `BP_Quest_Training`).
- **Karte:** `UI_Map` zeigt die Marken als Liste (`MarksScrollBox`), auf dem Bild sind es Sprites der `BP_Mark`-Actors im Render-Target
  `RT_Map` (`M_RenderMap` liest es direkt, ohne Parameter). `BP_MapRenderActor` folgt der Figur, Aufnahme senkrecht (Nick −90°, Gier 0:
  oben = +X, rechts = +Y), Breite = `CurrentRenderWidth` = OrthoWidth (Karte offen `MapRenderWidth` 8000, sonst Minikarte 4200; Mausrad-Achse `MapNavigationZoom` am Controller → `ChangeMapRenderWidth_Client`). Ohne `BP_MapSelectionVolume` (z. B. L_AshTests)
  bleibt `MapEnabled` false und `OpenMap_Client` tut nichts.
- **Brennstoff:** `BP_FuelGeneratorComponent.BurnCycleTimerHandle` ist privat; von außen nur an/aus (`IsTurnedOn_BPI`).
- **DSL (Unreal MCP):** `MakeArray` hat nur einen Eingang (Felder über Variablen füllen); `switch int` braucht lückenlose Fälle ab 0,
  `switch` über Enums hat kein `:Default`; ein Schalter oder Cast beendet den Ablauf (auch hinter einem `if`); ein echter Zeilenumbruch
  in einer DSL-Zeichenkette bricht den Leser; Namen vergleichen über `EqualExactly(String)` der ToString-Werte (kein Name-Knoten im
  Katalog); `Appearance|SetAutoWrapText`/`GetDynamicMaterial` sind mehrdeutig; Widget-Variablen anderer Klassen heißen mit Unterstrich
  (`Class|UICharacter|GetEquipment_HeadSlot`); `select` wertet beide Zweige aus (ESRPG `MakeItemByHandle` mit leerer Zeile druckt dann
  „Server: Wrong ItemID!“ jeden Takt – Ursache des roten Textes im ersten Entwicklungsbild).
