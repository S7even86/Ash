# ESRPG-Crafting von innen (05.10.2026)

Zweck: Als Fakten festhalten, wie das Herstellen in ESRPG intern arbeitet. Damit lässt sich ehrlich schätzen, wie schwer ein Crafting nach ARK-Art darauf aufzubauen ist (Stations-Inventar, Warteschlange, freischaltbare Rezepte, Qualität, Berufe).

Nur gelesen. Nichts geändert, nichts kompiliert, nichts gespeichert, kein Spielstart.

## Quellen und Kennzeichnung

| Kürzel | Bedeutung |
|---|---|
| **belegt (Graph)** | im Blueprint-Graphen gelesen (`Tools/archiv-altes-ash/ash_dsl_read.mjs`), Fundstelle steht dabei |
| **belegt (Datei)** | Standardwert oder Replikations-Kennzeichen direkt aus der `.uasset`-Datei auf der Platte gelesen (Namens-Tabelle + Eigenschafts-Einträge). Nicht im Editor gegengeprüft |
| **belegt (Tabelle)** | aus `Tools/ash_tables/*.json` (Export 29.09./04.10.) |
| **abgeleitet** | aus mehreren belegten Stellen gefolgert, nicht im Spiel getestet |
| **nicht geprüft** | konnte ich nicht nachweisen |

Die DSL zeigt bei „Break Struct“-Knoten nicht, welches Feld gelesen wird. Feldnamen stammen deshalb aus den Struct-Dateien. Wo die Zuordnung nur aus dem Zusammenhang folgt, steht „abgeleitet“.

Nichts wurde im laufenden Spiel getestet. Alle Aussagen zum Verhalten sind aus Graphen gelesen.

---

## Übersicht

| Frage | Antwort kurz | sicher? |
|---|---|---|
| 1a Gibt es eine Warteschlange? | Ja, in `BP_CraftingComponent` (Liste `BlueprintsQueue`). Jeder Eintrag = ein Rezept × Anzahl | belegt (Graph) |
| 1b Wie viele Plätze? | Länge unbegrenzt (keine Prüfung). Gleichzeitig bearbeitet wird nur 1 Eintrag (`MulticraftCount` = 1), Takt 0,1 s | Länge: belegt (Graph); Werte 1 und 0,1: belegt (Datei) |
| 1c Je Station oder je Spieler? | Je Bauteil. Jede Station hat ein eigenes, die Figur hat auch eins | belegt (Graph) |
| 1d Läuft sie weiter bei geschlossenem Fenster / wenn man weggeht? | Ja. Ein Server-Timer am Bauteil tickt; das Fenster trägt den Spieler nur in `ActivePlayers` ein (für die Anzeige). Eine Abstandsprüfung gibt es nicht | belegt (Graph) |
| 1e Auch wenn der Spieler sehr weit weg ist (Kartenteil entladen)? | – | nicht geprüft |
| 1f Wird der Fortschritt gespeichert? | Station: ja, Warteschlange samt Restzeit. Figur: nein | Station: belegt (Graph); Figur: abgeleitet |
| 2a Wo müssen die Zutaten liegen? | Zuerst wird der Behälter der Station geprüft, sonst das Spieler-Inventar. Kein Mischen aus beiden | belegt (Graph) |
| 2b Hat die Station ein eigenes Inventar? | Ja, jede Station hat ein `ContainerComponent` | belegt (Graph) |
| 2c Wohin geht das Ergebnis? | In den Behälter des Crafting-Bauteils: bei Stationen in die Station, bei der Figur ins Inventar. Voll → fällt auf den Boden | belegt (Graph) |
| 3 Brennstoff | Ofen und Lagerfeuer stellen nur her, solange sie brennen. Brennstoff wird je Brennzyklus verbraucht (1 Stück aus dem Stations-Behälter), nicht je Rezept. Beide arbeiten automatisch, ohne Herstellen-Knopf | belegt (Graph); „automatisch = an“: belegt (Datei) |
| 4a Woher kommt die Rezeptliste? | Variable `CraftingListHandle` am Crafting-Bauteil = Zeile in `DT_CraftingLists`, als Standardwert je Station gesetzt | belegt (Graph + Datei) |
| 4b Wird vor der Anzeige gefiltert? | Nein, nichts wird versteckt. Es wird nur **ergänzt**: gelernte Rezepte und Rezepte aus Fertigkeiten kommen dazu. Kein Level, keine Fertigkeit, kein Tag als Sperre | belegt (Graph) |
| 4c Was tut `BP_Ability_AddBlueprint`? | Trägt beim Spieler ein Paar {Liste, Rezept} in `AdditionalBlueprints` ein und zeigt „New blueprint: …“ | belegt (Graph) |
| 4d Wo gespeichert, repliziert? | `BP_PlayerManagerComponent.AdditionalBlueprints` (am Controller). Repliziert: ja. Gespeichert: ja, im Spieler-Spielstand | Graph (Speichern), Datei (Replikation) |
| 4e Wo erscheint ein gelerntes Rezept? | Genau an der Liste, die beim Lernen angegeben wurde – Figur **oder** eine Station. Beispiel ESRPG: Knochenstaub landet in der Liste `Mortar` | belegt (Graph + Datei) |
| 5 Wofür sind Rezept-`Tags`? | Nur für die Reiter im Rezeptfenster (Alle, Gebäude, Ausrüstung, Brennstoff, Werkzeug, Waffen, Munition, Material). Sonst keine Verwendung gefunden | Reiter: belegt (Graph); „sonst keine“: nur in den gelesenen Graphen |
| 6a Was tun die 13 Fertigkeiten? | Geben Kennwerte (Attribut × Stufe + Bonus je Stufe). Gelernt per Klick mit Fertigkeitspunkten; Voraussetzung Level und Attribute | belegt (Graph + Tabelle) |
| 6b `BonusBlueprints` | Technik vorhanden: Rezepte der **aktuellen** Stufe werden an die Liste angehängt. Überall leer | belegt (Graph + Tabelle) |
| 6c Erfahrung je Fertigkeit durch Tun? | Nein. Es gibt nur Level-Erfahrung; Level-Aufstieg = +2 Punkte | belegt (Graph) |
| 6d Wohin geht Crafting-Erfahrung? | Nur in die Charakter-Erfahrung. An Stationen nur an Spieler, die das Fenster gerade offen haben | belegt (Graph) |
| 7a Mehrere Ergebnisse / Anzahl > 1? | Ja, `ResultItems` ist eine Liste, jede Zeile mit Anzahl. 7 Rezepte haben Anzahl > 1 | belegt (Graph + Tabelle); mehrere verschiedene Ergebnisse: kein Rezept nutzt es |
| 7b Qualität / Daten je Gegenstand? | Keine Qualität. Je Gegenstand gibt es genau 4 Werte: Anzahl, Ladungen, Haltbarkeit, Verderb. Kein freies Feld | belegt (Struct-Dateien + Graph) |
| 8a Reparatur-Kit | Kit auf den Gegenstand ziehen: + (Kit-Wert × maximale Haltbarkeit), also +50 %. Kostet 1 Ladung. Maximale Haltbarkeit sinkt nicht | belegt (Graph + Tabelle) |
| 8b Haltbarkeit 0 | Gegenstand bleibt im Inventar, ist aber unbenutzbar (Werkzeug, Waffe) bzw. wirkungslos (Rüstung) | belegt (Graph) |
| 8c Reparatur an einer Station? | Für Gegenstände: nein. Nur Bauteile lassen sich reparieren (Holzhammer) | belegt (Graph) |
| 9 Multiplayer | Alles Wirksame läuft auf dem Server. Warteschlange und Behälter-Inhalt sind **nicht** repliziert, sie kommen per Client-Nachricht an die Spieler mit offenem Fenster. Gelernte Rezepte sind repliziert, Fertigkeiten nicht | Graph + Datei |
| 10 Erweiterung | siehe „Aufwand je Vorhaben“ | – |

---

## 1. Warteschlange

**Aufbau.** `BP_CraftingComponent` hält `BlueprintsQueue` (Liste von `STR_QueueBlueprint`: Rezept, `AmountRemaining`, `TimeRemaining`).

Einreihen – `BP_CraftingComponent.AddBlueprintToQueue`:

```
(Utilities|Array|Add _blueprintsqueue (Utilities|Struct|MakeSTRQueueBlueprint Blueprint Amount ...))
(if (== (Utilities|Array|Length _blueprintsqueue) 1)
  (bind _returnvalue (Utilities|Time|SetTimerbyEvent (EventDispatchers|CreateEvent) (Variables|Settings|GetCraftingTickTime) true))
```

Es gibt keine Prüfung auf eine Höchstlänge, weder hier noch in `StartCrafting`. Der Timer startet beim ersten Eintrag und wird in `RemoveBlueprintFromQueue` gelöscht, wenn die Liste leer ist.

**Wie viel gleichzeitig.** `BP_CraftingComponent.CraftingTick`:

```
(if (Variables|Settings|GetCraftingEnabled)
  ...
  (if (< _output_get_1 (Variables|Settings|GetMulticraftCount))
    (if (> _returnvalue 0.0)   ; Restzeit minus Takt
```

Nur Einträge mit Index kleiner als `MulticraftCount` laufen. Standardwerte aus der Datei `BP_CraftingComponent.uasset`: `MulticraftCount` = 1, `CraftingTickTime` = 0,1, `CraftingEnabled` = wahr. Keine Station überschreibt `MulticraftCount` (der Name kommt in den Stations-Dateien nicht vor). Folge: überall wird ein Eintrag nach dem anderen abgearbeitet.

Rezepte mit Zeit 0 gehen nicht in die Warteschlange, sondern werden sofort fertig (`StartCrafting`: `(if (!= (BreakSTRBlueprint ...) 0.0) AddBlueprintToQueue … else CompleteCrafting`).

**Je Station oder Spieler.** Jede Station hat ein eigenes Bauteil (`BP_Building_Workbench` EventGraph: `InitComponent (GetCraftingComponent) _containercomponent`). Die Figur hat ebenfalls eins (`BP_Character_Player.InitComponents`: `InitComponent (GetCraftingComponent) (GetInventoryContainer)`). Zwei Spieler an derselben Werkbank teilen sich also eine Warteschlange.

**Fenster zu / weggehen.** Das Öffnen ruft nur `AddPlayer(Server)`, das Schließen `RemovePlayer(Server)` (`BP_PlayerManagerComponent.OpenCrafting_Server` / `CloseCrafting_Server`). `ActivePlayers` wird nur für Anzeige-Nachrichten und für die Erfahrung benutzt. Der Timer hängt nicht daran. Eine Abstandsprüfung gibt es in keinem der Graphen.

Nicht geprüft: Was passiert, wenn der Kartenteil mit der Station auf dem Server entladen wird (World Partition). Dann existiert das Bauteil nicht mehr und der Timer mit ihm.

**Abbrechen.** `CancelCrafting` gibt die Zutaten für die restliche Anzahl zurück – in den Behälter des Bauteils (`TryAddItemsOrDrop (GetContainer) …`). An einer Station landen sie also in der Station, auch wenn der Spieler aus dem eigenen Inventar bezahlt hat.

**Speichern.** `BP_CraftingComponent.SaveData_BPI`:

```
(MakeSTRSaveDataCraftingComponent (GetCraftingEnabled) (GetAutocrafting) (GetCraftingTickTime) (GetMulticraftCount) (GetBlueprintsQueue))
```

`LoadData_BPI` setzt die Liste zurück und startet den Timer neu, wenn sie nicht leer ist. Aufgerufen wird das vom Bauobjekt: `BP_Building_BaseObject.SaveData_BPI` geht alle Bauteile mit `BPI_SaveData` durch (`for … GetComponentsByClass … (SaveData_BPI _array_element …)`).

Die Figur tut das nicht: `BP_Character_Player.SaveData_BPI` speichert nur Klasse, Ort und `FormattedVariables`; `BP_GameInstance.SaveLevelData` kennt nur Actors. Der Spieler-Spielstand (`STR_SaveData_Player`) hat kein Feld für eine Warteschlange. Abgeleitet: Eine laufende Warteschlange der Figur geht beim Speichern/Laden verloren, die Zutaten sind dann weg.

## 2. Zutaten, Stations-Inventar, Ergebnis

`BP_PlayerManagerComponent.StartCrafting_Server`:

```
(Crafting|StartCrafting (GetCurrentCraftingComponent) Blueprint Amount (GetPlayerInventory))
```

`BP_CraftingComponent.StartCrafting (Blueprint Amount SubContainer)`:

```
(if (Container|Items|CheckRequiredItems (GetContainer) _output_get_2)
  (Container|Items|RemoveRequiredItems (GetContainer) ...)
  (else
    (Utilities|IsValid _localsubcontainer
      (if (Container|Items|CheckRequiredItems _localsubcontainer ...)
        (Container|Items|RemoveRequiredItems (GetLocalSubContainer) ...)
```

- `Container` = der Behälter, mit dem das Bauteil gestartet wurde: bei Stationen der Stations-Behälter, bei der Figur das Inventar.
- `SubContainer` = Inventar des Spielers.
- Reihenfolge: erst Station, sonst Spieler. Jede Prüfung verlangt **alle** Zutaten in einem Behälter. Halb Station, halb Inventar geht nicht.
- Die Zutaten werden beim Einreihen sofort abgezogen, für die ganze Anzahl.

Das Rezeptfenster färbt die Zutaten nach beiden Behältern (`UI_SelectedBlueprintInfo.CheckRequiredItems`: `MakeArray _inventorycontainer _lootcontainer`).

Stationen mit eigenem Behälter und Crafting-Bauteil (jeweils EventGraph, `OpenCraftingPlace_BPI PlayerController (GetCraftingComponent) (GetContainerComponent) …`): Werkbank, Ofen, Lagerfeuer, Forschungstisch, Mörser, Mühlstein, Kessel, Pressfass, Wasserspeicher. Der Behälter ist ein gewöhnliches `BP_ContainerComponent`, wird mit dem Fenster zusammen geöffnet und mit dem Bauobjekt gespeichert.

Ergebnis – `BP_CraftingComponent.CompleteCrafting`:

```
(bind _resultitems (ItemsLibrary|Utility|Calculations|MultiplyItems (BreakSTRBlueprint _output_get) (ToFloat _output_get_1)))
(Container|Items|TryAddItemsOrDrop (GetContainer) _resultitems)
```

An einer Station liegt das Ergebnis also in der Station, auch wenn der Spieler die Zutaten aus dem eigenen Inventar bezahlt hat. `TryAddItemsOrDrop` wirft heraus, was nicht passt (`SpawnDropItem`).

## 3. Brennstoff

`BP_Building_Furnace` und `BP_Building_Campfire`, EventGraph:

```
(event OnTurnedOn(FuelGeneratorComponent)
  (|SetwithNotifyTurnedOn true)
  (Crafting|SetCraftingEnabled (GetCraftingComponent) true))
(event OnTurnedOff(FuelGeneratorComponent)
  (|SetwithNotifyTurnedOn false)
  (Crafting|SetCraftingEnabled (GetCraftingComponent)))
```

`CraftingTick` tut nichts, solange `CraftingEnabled` falsch ist. Die Warteschlange bleibt dann stehen und läuft beim nächsten Anzünden weiter. Standardwert in beiden Dateien: `CraftingEnabled` = falsch, `Autocrafting` = wahr.

Verbrauch – `BP_FuelGeneratorComponent.TryStartBurnCycle`: sucht im Stations-Behälter den ersten Gegenstand mit passendem Brennstoff-Kennzeichen, nimmt davon weg (`RemoveAmountFromSlot`) und startet einen Timer mit der Zykluszeit der Brennstoffart (`GetWoodCycleTime` / `GetFoliageCycleTime`; Variablen für Kohle und Flüssigbrennstoff gibt es auch). Nach Ablauf beginnt der nächste Zyklus. Findet er nichts, geht das Feuer aus (`TryTurnOff`). Der Verbrauch hängt nur an der Zeit, nicht am Rezept. Menge je Zyklus: nicht geprüft (Standardwert des Knotens, vermutlich 1).

Automatik – `BP_CraftingComponent.AutoStartCrafting` (jede Sekunde, nach leerer Warteschlange nach 3 s):

```
(for _array_element (Crafting|GetCraftingBlueprints)
  (if (Container|Items|CheckRequiredItems (GetContainer) (MakeBlueprintRequiredItems _output_get))
    (Crafting|StartCrafting (GetLocalBlueprint))
```

Es startet das erste Rezept der Liste, dessen Zutaten im Stations-Behälter liegen. Ofen, Lagerfeuer, Mühlstein und Wasserspeicher öffnen ihr Fenster mit `DisableManualCrafting = true` (letzter Parameter von `OpenCraftingPlace_BPI`); `UI_HUD.OpenCrafting` versteckt dann den Herstellen-Knopf. Man legt also Zutaten hinein und zündet an. Der Mühlstein nutzt dieselbe Automatik mit einem An/Aus-Schalter statt Brennstoff.

Auffällig (abgeleitet): Brennstoff und Zutaten liegen im selben Behälter. Ein Rezept, das Holz als Zutat braucht (unser `Ash_Recipe_Leather` mit Eichenholz am Lagerfeuer), konkurriert mit dem Feuer um dasselbe Holz.

Das Lagerfeuer erzeugt zusätzlich Abfall: `OnWasteGenerationTick` legt bei einer bestimmten Brennstoffart `WasteGenerateItems` in den Behälter. Welche Gegenstände das sind: nicht geprüft.

## 4. Rezeptlisten, Filter, Lernen

**Liste.** `BP_CraftingComponent.GetCraftingBlueprints`:

```
(return (ItemsLibrary|Utility|Other|GetBlueprintsFromCraftingList (Variables|Settings|GetCraftingListHandle)))
```

Standardwerte aus den Dateien: Werkbank `Workbench`, Ofen `Furnace`, Lagerfeuer `Campfire`, Mörser `Mortar`, Mühlstein `MillStone`, Wasserspeicher `WaterStorage`, Figur `Character`. Damit ist die offene Frage 10 aus dem Ist-Stand beantwortet: Der Listenname steht als Standardwert am Crafting-Bauteil der jeweiligen Station.

**Was angezeigt wird.** `BP_PlayerManagerComponent.GetAvailableBlueprints (CraftingComponent)`:

```
(SetLocalBlueprints (Crafting|GetCraftingBlueprints CraftingComponent))
(bind _output_get (SetLocalAdditionalBlueprints (Variables|PlayerData|GetAdditionalBlueprints)))
(for _array_element (Variables|State|GetSkillsData)
  (Utilities|Array|AppendArray (GetLocalAdditionalBlueprints) (GameLibrary|Skills|GetSkillDataBlueprints _array_element)))
(for _array_element_1 _output_get
  (if (GameLibrary|Utility|HandlesAreEquals (BreakSTRAdditionalBlueprint _array_element_1) (GetCraftingListHandle CraftingComponent))
    (Utilities|Array|Add (GetLocalBlueprints) (BreakSTRAdditionalBlueprint _array_element_1))))
```

Anzeige = ganze Liste der Station + alle gelernten Paare, deren Liste dieser Station entspricht + Rezepte aus Fertigkeitsstufen. Es wird nichts entfernt. Level, Fertigkeit und Tags werden nicht abgefragt. `UI_CraftingList` filtert danach nur noch nach Reiter und Suchtext.

Aufgerufen wird die Funktion auf dem Rechner des Spielers (`OpenCrafting_Client`).

Der Server prüft beim Herstellen nicht, ob das Rezept in der Liste steht: `StartCrafting_Server` reicht das Rezept ungeprüft weiter. Verstecken wäre also reine Anzeige. Für Koop unter Freunden genügt das.

**Lernen.** `BP_Ability_AddBlueprint`, EventGraph:

```
(event EventUse
  (Interfaces|BPIPlayer|ItemsAndResources|AddBlueprintToList_BPI (Pawn|GetController _returnvalue)
     (select (Map|Find (BreakSTRAbilityInstance (GetAbilitySettings)) "CraftingList") … (GetTargetBlueprintList))
     (select (Map|Find (BreakSTRAbilityInstance (GetAbilitySettings)) "Blueprint") … (GetTargetBlueprint)))
  (Actor|DestroyActor))
```

Liste und Rezept kommen aus den Fähigkeits-Einstellungen (Schlüssel `CraftingList` und `Blueprint`), sonst aus den Klassen-Standardwerten `TargetBlueprintList` / `TargetBlueprint`. ESRPG nutzt die Standardwerte: `BP_Ability_AddBlueprint_BoneDust` hat Liste `Mortar`, Rezept `Quest_BoneDust` (aus der Datei). Ob der Weg über die Einstellungen ohne eigene Kindklasse funktioniert (Zeile in `DT_Abilities`): nicht geprüft.

Der Gegenstand selbst wird danach wie jedes Verbrauchsgut entfernt (`BP_Character_Player.ItemUsed_Server`: `TryToUseAbility` → bei Erfolg `TryToConsumeItem_BPI`).

Ziel – `BP_PlayerManagerComponent.AddBlueprintToList_Server`:

```
(Utilities|Array|AddUnique (Variables|PlayerData|GetAdditionalBlueprints) (MakeSTRAdditionalBlueprint TargetBlueprintList Blueprint))
(CallFunction|AddEventMessage(Client) (FormatText "New blueprint: {Value}" …))
```

- Struct `STR_AdditionalBlueprint`: `ListHandle`, `BlueprintHandle`.
- Es gibt auch `RemoveBlueprintFromList_Server` (über `RemoveBlueprintFromList_BPI` am Controller).
- Repliziert: `AdditionalBlueprints` trägt das Replikations-Kennzeichen (Datei `BP_PlayerManagerComponent.uasset`).
- Gespeichert: `GetPlayerSaveData` schreibt `(GetAdditionalBlueprints)` in `STR_SaveData_Player`, `LoadPlayerData_Server` liest es zurück.
- Gilt je Spieler, nicht je Welt oder Station.
- Ob gelernte Rezepte den Tod überstehen: nicht geprüft (sie liegen am Controller, nicht an der Figur – das spricht dafür).

## 5. Rezept-Tags

`UI_CraftingList.ShowBlueprintsByCategory (CategoryName TagQuery)`:

```
(if (GameplayTags|DoesContainerMatchTagQuery (BreakSTRBlueprint (GetBlueprint _array_element)) TagQuery)
  … (Widget|SetVisibility …)
  (else (Widget|SetVisibility … "Collapsed")))
```

Jeder Reiter (`CategoryAll`, `CategoryBuildings`, `CategoryEquipment`, `CategoryFuel`, `CategoryTools`, `CategoryWeapons`, `CategoryAmmo`, `CategoryComponent`) trägt eine Tag-Abfrage; Rezepte, deren `Tags` nicht passen, werden ausgeblendet. Die Tags sind dieselben Kennzeichen wie an den Gegenständen (`EasyRPG.Items.Usable`, `…Building`, `…Component` usw.). Welche Abfrage hinter welchem Reiter steckt: nicht geprüft (steht in den Widget-Einstellungen, nicht im Graphen).

Im Crafting-Bauteil, im Spieler-Bauteil und in der Bibliothek werden die Rezept-Tags nicht gelesen.

## 6. Fertigkeiten

**Daten** (`DT_Skills`, 13 Zeilen: Magic, Wizard, Pyromancer, Mining, Woodcutting, Destroyer, Melee, Crit, Executioner, Ranged, Carrying, Mule, Strongman). Felder je Zeile (`STR_SkillInstance`): Name, Beschreibung, Symbol, `Attribute` (Kennwert-Tag + Wert), `MaxLevel`, `RequiredSkillPoints`, `RequiredCharacterLevel`, `RequiredCharacterAttributes`, `SkillLevels`. Je Stufe (`STR_SkillLevelData`): Beschreibung, Voraussetzungen, `BonusAttributes`, `BonusBlueprints`.

**Wirkung.** `BP_GameLibrary.GetSkillDataAttributes`: Kennwert der Fertigkeit × Stufe, dazu `BonusAttributes` der aktuellen Stufe. Die Kennwerte werden an anderer Stelle gelesen, z. B. `BP_Character_Player.GetMiningDamage`: Abbau-Schaden × (1 + 0,5 × `EasyRPG.Attributes.Skills.Mining`).

**Lernen.** `UI_SkillSlot.LeftMouseAction` → `TryToLearnCharacterSkill_BPI` → `BP_PlayerManagerComponent.TryToLearnCharacterSkill_Server`:

```
(if (and _result (>= (GetAvailableSkillPoints) _requiredskillpoints))
  (SetAvailableSkillPoints (- (GetAvailableSkillPoints) _requiredskillpoints))
  (bind _resultskilldata (GameLibrary|Skills|UpSkillDataLevel (GetLocalSkillData)))
```

Stufen kommen nur durch Ausgeben von Punkten. Punkte kommen nur vom Level: `IncreaseCharacterLevel_Server` → `SetAvailableSkillPoints (+ … 2)`. Eine Erfahrung je Fertigkeit gibt es nicht; `STR_Skill` hat nur `Handle` und `Level`.

**`BonusBlueprints`.** `BP_GameLibrary.GetSkillDataBlueprints` gibt die Rezepte der Stufe `Level − 1` zurück, also nur der **aktuellen** Stufe. Rezepte niedrigerer Stufen verschwinden beim Aufstieg wieder, wenn man sie nicht in jeder Stufe wiederholt. Die Einträge sind Paare {Liste, Rezept} wie beim Lernen. In `DT_Skills` sind sie überall leer.

Achtung Koop (abgeleitet): `SkillsData` und `CharacterSkills` sind **nicht** repliziert (Datei), `GetAvailableBlueprints` läuft aber auf dem Rechner des Spielers. Bei einem Mitspieler, der nicht Gastgeber ist, wäre `SkillsData` dort leer. Rezepte aus `BonusBlueprints` erschienen bei ihm vermutlich nicht. Nicht im Spiel geprüft.

**Crafting-Erfahrung.** `BP_PlayerManagerComponent.PlayerCompleteCrafting_Server`:

```
(Bindings|CallOnPlayerCompleteCrafting Blueprint Amount)
(Player|Progress|AddExperience_Server (* (BreakSTRBlueprint Blueprint) (ToFloat Amount)))
```

`AddExperience_Server` erhöht `CurrentExperience` und ruft `IncreaseCharacterLevel_Server`, solange die Schwelle erreicht ist (Schwelle je Level: Summe aus Level × 500).

Wer bekommt sie? `BP_CraftingComponent.CompleteCrafting`:

```
(if (Variables|Settings|GetCompleteEventBinds)
  (Bindings|CallOnCraftingCompleted _localblueprint _localamount)
  (else
    (for _array_element (Variables|Private|GetActivePlayers)
      (Interfaces|BPIPlayer|ItemsAndResources|CompleteCrafting_BPI _array_element _localblueprint _localamount))))
```

- Figur: `CompleteEventBinds` = wahr (Datei) → die Figur meldet es ihrem eigenen Controller. Immer.
- Stationen: alle Spieler, die das Fenster in dem Moment offen haben. Ist es zu, bekommt niemand Erfahrung. Haben es zwei offen, bekommen beide die volle Erfahrung.
- Die Warteschlange merkt sich nicht, wer den Auftrag gegeben hat (`STR_QueueBlueprint` hat kein Spieler-Feld).

`OnPlayerCompleteCrafting` ist ein Ereignis am Spieler-Bauteil, an das man sich von außen binden kann. `BP_QuestTaskComponent_Crafting` tut genau das.

## 7. Ergebnis-Menge, Qualität, Daten je Gegenstand

Ein Rezept-Ergebnis ist eine Liste von `STR_Item` mit den Feldern `ItemHandle`, `Amount`, `Charges`, `Durability`, `Decay` (−1 = Standardwert des Gegenstands). `CompleteCrafting` vervielfacht jede Zeile mit der Anzahl und legt alle ab. Mehrere verschiedene Ergebnisse je Rezept sind damit technisch möglich (z. B. leerer Krug zurück), im Spiel aber ungetestet – kein Rezept nutzt es. Rezepte mit Anzahl > 1: `Ammo_Arrow` 5, `Ammo_Bolt` 5, `Ash_Recipe_Bandage` 2, `Component_ShreddedCorn` 10 und drei Munitions-Rezepte.

Ein Rezept kann seinem Ergebnis eine feste Haltbarkeit oder Ladung mitgeben. Mehr nicht.

Daten je Gegenstand:

| Struct | Felder |
|---|---|
| `STR_Item` (Rezepte, Beute) | ItemHandle, Amount, Charges, Durability, Decay |
| `STR_ItemData` (im Behälter) | alle Spalten der Tabellenzeile + Amount, Charges, Durability, Decay |
| `STR_ItemTransferData` (Speichern, Netz) | ItemHandle, Amount, Charges, Durability, Decay |
| `STR_SaveData_Item` (liegender Gegenstand) | Handle, Amount, Charges, Durability, Decay, Transform, Class, CanDecay, InfinityItem, SimulatePhysics |

Es gibt kein Qualitätsfeld und kein freies Feld (keine Tag-Liste, keine Zusatzwerte je Stück). `MaxDurability` und die Ausrüstungs-Kennwerte kommen immer aus der Tabellenzeile. Zwei Stücke derselben Zeile unterscheiden sich nur in Haltbarkeit, Ladung und Verderb. Beim Speichern wird ein Gegenstand auf die fünf Werte verkürzt und beim Laden aus der Zeile neu gebaut (`ItemDataToTransfer` / `ItemTransferToData` → `MakeItemByHandle`).

Stapeln prüft nur die Zeile (`ItemsCanStack`: gleiche Zeile + stapelbar).

## 8. Reparatur und Haltbarkeit

**Kit.** Auslöser ist Ziehen und Ablegen: `UI_ItemSlot.OnDrop`:

```
(if (and (ItemsLibrary|State|ItemIsRepairable (GetItemData)) (ItemsLibrary|State|ItemIsRepairKit (GetItemData _asbp_dragged_item)))
  (Interfaces|BPIPlayer|ItemsAndResources|TryToRepairItem_BPI …))
```

`BP_PlayerManagerComponent.TryToRepairItem_Server`:

```
(Container|Items|ChangeItemDurability (GetLocaltoContainer) (GetLocaltoSlot)
   (select (ItemIsRepairKit _output_get_4)
           (* (GetItemDurability (GetLocalfromItem)) (GetItemMaxDurability (GetLocaltoItem)))
           (GetItemDurability (GetLocalfromItem))))
(Container|Items|ConsumeItem (GetLocalfromContainer) (GetLocalfromSlot))
```

- Der „Wert“ des Kits ist seine eigene Haltbarkeit (Tabelle: `MaxDurability` 0,5 bei beiden Kits).
- Mit Kennzeichen `EasyRPG.Items.RepairKit.Ratio`: Zuwachs = 0,5 × maximale Haltbarkeit des Ziels. Ohne `Ratio` wäre es ein fester Wert.
- Begrenzt auf die maximale Haltbarkeit (`Clamp` in `BP_ItemsLibrary.ChangeItemDurability`). Die maximale Haltbarkeit sinkt nie.
- Kosten: eine Ladung. `RepairKit_Light` hat 1 Ladung, `RepairKitAdvanced` 3.
- `ItemIsRepairable` prüft nur Zahlen (`MaxDurability > 0` und `Durability < MaxDurability`), nicht das Kennzeichen `EasyRPG.Items.Repairable`. Jeder Gegenstand mit Haltbarkeit lässt sich also reparieren. Wozu das Kennzeichen sonst dient: nicht geprüft.
- Kein Werkzeug, keine Station, kein Material nötig.

**Verschleiß.** `BP_Character_Player.TryToChangeItemDurability` wird aufgerufen bei Treffer mit Waffe oder Werkzeug, beim Graben und – für alle angelegten Teile – bei jedem erlittenen Treffer (`DamageTaken`: `for … GetItems _equipmentcontainer … TryToChangeItemDurability`). Betrag je Aufruf: nicht geprüft (Standardwert des Parameters).

**Bei 0.** `BP_ContainerComponent.ChangeItemDurability`:

```
(if _wasbroken
  (if (not (ItemsLibrary|State|ItemIsRepairable _resultitem))
    … RemoveFromItemAmount … SetItem …
```

Ein Gegenstand mit Haltbarkeit 0 gilt immer als reparierbar, wird also nicht entfernt. Er bleibt liegen. `ItemIsNotBroken` sperrt ihn dann:

- Werkzeug: `TryToolInteraction` verlangt `ItemIsNotBroken`.
- Waffe: der Angriff in `TryMainInteraction` verlangt `ItemIsNotBroken`.
- In der Hand: `SelectedItemChanged` behandelt einen kaputten Gegenstand wie eine leere Hand.
- Rüstung: `EquipmentChanged` nimmt kaputte Teile aus der Kennwert-Rechnung (`ExcludeBrokenItems`) und blendet das Mesh aus.

Der Schaden sinkt vorher nicht mit der Haltbarkeit – in `GetBaseDamage`, `GetWoodcuttingDamage` und `GetMiningDamage` kommt die Haltbarkeit nicht vor.

**Stationen.** Für Gegenstände gibt es keine Reparatur an einer Station.

**Bauteile** (Antwort auf Frage 8 im Ist-Stand): `BP_Building_BaseObject.CheckRepairRequirements` gibt bei leerem `RepairBlueprint` einfach „wahr“ zurück. `CompleteRepair` zieht die Zutaten des Reparatur-Rezepts aus dem Spieler-Inventar und erhöht die Haltbarkeit um `MaxDurability × RepairFactor`. Da `RepairBlueprint` bei allen 120 Bauobjekten leer ist und `RepairFactor` 1: Bau-Reparatur ist heute kostenlos und stellt alles auf einmal wieder her. Bedingung ist nur das Baurecht (`CheckClaim`).

## 9. Multiplayer

Server:

- Alle Befehle des Spielers sind Server-Ereignisse am Spieler-Bauteil: `StartCrafting(Server)`, `CancelCrafting(Server)`, `OpenCraftingPlace(Server)`, `AddBlueprintToList(Server)`, `TryToRepairItem(Server)`, `TryToLearnCharacterSkill(Server)`.
- Die Bauteile der Stationen werden nur auf dem Server gestartet (`SwitchHasAuthority :Authority … InitComponent`). Timer, Zutaten, Ergebnis, Brennstoff, Speichern: alles Server.

Replikation (aus den Dateien):

| Was | Repliziert? | Wie es beim Spieler ankommt |
|---|---|---|
| `BP_CraftingComponent.BlueprintsQueue`, `ActivePlayers`, `CraftingEnabled` | nein | Client-Nachrichten `UpdateCraftingQueue(Client)` und `UpdateCraftingQueueBlueprint(Client)` an alle in `ActivePlayers`, bei jeder Änderung und jedem Takt |
| `CraftingListHandle` | nein | ist ein Standardwert, auf jedem Rechner gleich |
| `BP_ContainerComponent.Items` | nein (nur `Slots`, `Resources`, `Weight` …) | Client-Nachrichten je Fach an Spieler mit offenem Fenster |
| `AdditionalBlueprints`, Level, Erfahrung, Fertigkeitspunkte, `PlayerAttributes`, `PlayerTags` | ja | automatisch |
| `SkillsData`, `CharacterSkills` | nein | nur für die Anzeige per `UpdateCharacterSkill(s)(Client)` |
| Ofen/Lagerfeuer `TurnedOn`, Forschungstisch/Mörser `CraftingOn` | ja, mit Benachrichtigung | Feuer, Licht, Animation bei allen |
| Werkbank `CraftingOn`, `Opened` | ja | – |
| `BP_FuelGeneratorComponent` | nichts | nur Server |

Folgen:

- Die Rezeptliste wird auf dem Rechner des Spielers zusammengestellt (`OpenCrafting_Client` → `GetAvailableBlueprints`). Gelernte Rezepte kommen dort an, weil sie repliziert sind. Rezepte aus Fertigkeiten vermutlich nicht (siehe 6).
- Wer das Fenster nicht offen hat, erfährt nichts über die Warteschlange. Eine Anzeige „Station arbeitet“ über der Station müsste man selbst replizieren.

## 10. Erweiterungspunkte

Rahmen: Ash hat eine eigene Figur (`BP_AshPlayerCharacter`) und ein eigenes Lagerfeuer (`/Game/Ash/Items/BP_AshCampfire`). Controller, Spieler-Bauteil und HUD sind die von ESRPG; ein eigenes Kind davon habe ich in `/Game/Ash` nicht gefunden. Die Crafting-Bauteile sind fest in die ESRPG-Stationen und die ESRPG-Figur eingebaut. Ein Kind-Blueprint kann die Klasse eines geerbten Bauteils nicht austauschen, wohl aber dessen Standardwerte ändern (Liste, `MulticraftCount`, Takt, `Autocrafting`) und sich an dessen Ereignisse binden.

| Vorhaben | Wo einhaken | ESRPG ändern nötig? |
|---|---|---|
| (a) Rezepte verstecken, bis gelernt | Gar nicht filtern, sondern umdrehen: das Rezept aus der Zeile in `DT_CraftingLists` nehmen und per `AddBlueprintToList_BPI(Controller, Liste, Rezept)` freischalten. Das Paar ist je Spieler, repliziert und gespeichert. Ein echter Filter säße in `BP_PlayerManagerComponent.GetAvailableBlueprints` | nein (nur Tabellen + ein Aufruf). Der echte Filter: ja, 1 Funktion |
| (b) Berufsstufe, die beim Herstellen steigt und Rezepte freigibt | Eigenes Bauteil bindet sich an `OnPlayerCompleteCrafting` (wie `BP_QuestTaskComponent_Crafting`). Stand speichern z. B. als Kennwerte über `ChangePlayerAttribute_Server` (`PlayerAttributes` ist repliziert und gespeichert, siehe `esrpg-intern.md` §1). Bei Stufenaufstieg `AddBlueprintToList_BPI` für die neuen Rezepte. Zuordnung Rezept → Beruf über eigene Rezept-Tags oder eigene Tabelle | nein für den Kern. Ja (1 Funktion), wenn die Erfahrung nicht mehr zusätzlich ins Level fließen soll – oder `Experience` in den Rezepten auf 0 setzen. Ja, wenn auch Aufträge bei geschlossenem Stations-Fenster zählen sollen (die Warteschlange kennt den Auftraggeber nicht) |
| (c) Qualität am Ergebnis | Als Wert am Stück: `STR_Item`, `STR_ItemData`, `STR_ItemTransferData`, `STR_SaveData_Item` haben kein Feld dafür; betroffen wären `MakeItem`, `MakeItemsDataFromItem`, `ItemDataToTransfer`, `ItemTransferToData`, Stapeln, Tooltip, Kennwert-Rechnung. Als eigene Zeilen (grob/gut/meisterhaft je Gegenstand + je ein Rezept): reine Tabellenarbeit. Zufällige Stufe beim Fertigstellen: `BP_CraftingComponent.CompleteCrafting` | Wert am Stück: ja, tief (Structs + Bibliothek). Eigene Zeilen: nein. Zufall: ja, 1 Funktion |
| (d) Station arbeitet weiter, eigenes Inventar | Ist schon so (Abschnitte 1 und 2). Stellschrauben als Standardwerte im Kind: `MulticraftCount`, `Autocrafting`, Behältergröße | nein |
| (e) Gefundene Baupläne | Lehren: `BP_Ability_AddBlueprint` als Kindklasse je Rezept (so macht es ESRPG) + Zeile in `DT_Items` + Beuteliste. Begrenzte Anzahl: eigener Zähler am Ereignis `OnPlayerCompleteCrafting`, danach `RemoveBlueprintFromList_BPI` (gibt es) | nein |
| (f) Reparatur an der Werkbank gegen Material | Eigener Server-Befehl in einem eigenen Bauteil an der Figur (Muster `AC_AshWater`): `ItemIsRepairable` prüfen, Material mit `CheckRequiredItems` / `RemoveRequiredItems` abziehen, `BP_ContainerComponent.ChangeItemDurability(Slot, Wert)` aufrufen. Bedienung: eigenes Fenster; `ContainerWidgetClass` am Stations-Behälter ist eine Variable und im Kind setzbar | nein für die Logik. Für die Bedienung reicht ein eigenes Widget |

---

## Aufwand je Vorhaben

| Vorhaben | Aufwand | Grund aus den Belegen |
|---|---|---|
| (a) Rezepte verstecken, bis gelernt | **klein** | Die Anzeige ist „Liste + gelernte Paare“ (`GetAvailableBlueprints`). Was nicht in der Liste steht und nicht gelernt ist, ist unsichtbar. Lernen ist je Spieler, repliziert und gespeichert, und funktioniert für Figur und Stationen. Arbeit: Listen umbauen, Freischalt-Aufrufe setzen. Schwäche: der Server prüft nicht nach |
| (b) Berufsstufe durch Herstellen | **mittel** | Haken ist da (`OnPlayerCompleteCrafting`), Speicherplatz ist da (`PlayerAttributes`), Freischalten ist da (a). Zu bauen: eigenes Bauteil, Zuordnung Rezept → Beruf, Stufenkurve, Anzeige. Zwei Haken: Stations-Aufträge bei geschlossenem Fenster geben niemandem etwas (kein Auftraggeber in der Warteschlange), und die ESRPG-Erfahrung fließt weiter ins Level, solange man sie nicht abstellt. `BonusBlueprints` in `DT_Skills` taugt dafür nicht: Stufen nur per Punkt, Rezepte nur der aktuellen Stufe, nicht repliziert |
| (c) Qualität | **groß** als Wert am Stück – **klein bis mittel** als eigene Zeilen | Ein Gegenstand trägt nur Anzahl, Ladung, Haltbarkeit, Verderb. Ein fünfter Wert heißt vier ESRPG-Structs und alle Umwandlungs-Funktionen ändern, dazu Speichern, Netz, Stapeln, Anzeige und die Kennwert-Rechnung (die liest nur die Tabellenzeile). Drei Zeilen je Gegenstand mit je einem Rezept sind dagegen reine Daten und lassen sich über (a)/(b) freischalten; zufällige Qualität bräuchte einen Eingriff in `CompleteCrafting` |
| (d) Station arbeitet selbst weiter | **klein** | Schon vorhanden: eigener Behälter, Zutaten zuerst aus der Station, Ergebnis in die Station, Server-Timer ohne Bezug zum Fenster, Warteschlange mit Restzeit im Spielstand. Offen bleibt nur das Entladen von Kartenteilen (nicht geprüft) und der Feinschliff (mehr als 1 gleichzeitig = Standardwert `MulticraftCount`) |
| (e) Gefundene Baupläne | **klein** (lehren) / **mittel** (begrenzte Anzahl) | Lehren gibt es fertig mit drei Beispielen. Für „noch 3 Herstellungen“ fehlt ein Zähler; Wegnehmen eines Rezepts gibt es (`RemoveBlueprintFromList_Server`), das Zählen müsste ein eigenes Bauteil tun. Ein Bauplan als Gegenstand, der in der Station liegen muss (ARK), ist nicht vorgesehen – das wäre ein eigener Filter und damit ein Eingriff in `GetAvailableBlueprints` |
| (f) Reparatur an der Werkbank | **mittel** | Die Bausteine gibt es alle auf dem Server (`ChangeItemDurability`, `CheckRequiredItems`, `RemoveRequiredItems`, `ItemIsRepairable`). Es fehlen: Kostenregel je Gegenstand (kein Feld dafür; z. B. Anteil der Rezept-Zutaten, dazu braucht man die Zuordnung Gegenstand → Rezept), ein eigener Server-Befehl und eine Bedienung. Kein ESRPG-Eingriff nötig |

---

## Nicht geprüft

- Verhalten im laufenden Spiel überhaupt – alles hier ist aus Graphen und Dateien gelesen.
- Ob eine Station weiterarbeitet, wenn ihr Kartenteil auf dem Server entladen ist (World Partition), und was auf einem dedizierten Server gilt.
- Ob Rezepte aus `BonusBlueprints` bei einem Mitspieler (nicht Gastgeber) erscheinen. Abgeleitet: nein.
- Ob die Warteschlange der Figur beim Speichern/Laden und beim Abmelden wirklich verloren geht. Abgeleitet: ja.
- Ob gelernte Rezepte den Tod überstehen.
- Betrag des Haltbarkeits-Verlusts je Benutzung und Brennstoff-Menge je Zyklus (Standardwerte von Parametern, in der DSL nicht sichtbar).
- Welche Tag-Abfrage hinter welchem Reiter im Rezeptfenster steckt.
- Ob `BP_Ability_AddBlueprint` ohne Kindklasse nur über eine Zeile in `DT_Abilities` (Schlüssel `CraftingList`, `Blueprint`) einstellbar ist.
- Wozu das Kennzeichen `EasyRPG.Items.Repairable` dient (die Reparatur-Prüfung liest es nicht).
- Was das Lagerfeuer als Abfall erzeugt (`WasteGenerateItems`).
- Standardwerte und Replikations-Kennzeichen stammen aus den `.uasset`-Dateien, nicht aus dem Editor. Bei Kessel, Pressfass und Forschungstisch habe ich die Standardwerte nicht einzeln ausgelesen.
- Mehrere verschiedene Ergebnisse in einem Rezept: im Graphen unterstützt, von keinem Rezept benutzt.
- Offene Fragen 9, 12 und 13 aus dem Ist-Stand (Schusswaffen-Rezepte, Beute von Eisen/Lehm, Beute von Buche/Kiefer) waren nicht Teil dieses Auftrags.
