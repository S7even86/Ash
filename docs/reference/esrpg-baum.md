# ESRPG-Baum heute: `BP_Tree_Base` (gelesen 16.10., nur gelesen, nichts verändert)

Pfad: `/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Trees/BP_Tree_Base` (Vater: `Actor`). Unsere Bäume: `BP_AshTree_*` (z. B. `/Game/Ash/Items/Resources/BP_AshTree_Oak`, Eltern `BP_Tree_Base_C`, keine eigenen Variablen, EventGraph/Konstruktion nur `Parent:`-Aufrufe).
Gelesen mit `read_graph_dsl` (Pfad für MCP-Aufrufe: `<Asset>.<Asset>`, also `…/BP_Tree_Base.BP_Tree_Base:HitTree`) plus `get_node_infos` an den Eintrags-Knoten. Die DSL zeigt Anzeigenamen (z. B. `SetwithNotifyDestructed` = Setzer der RepNotify-Variable `Destructed`; `TryAddInstanceinTransform` = Funktion `AddInstanceInTransform` des Foliage-Verwalters).

## 1. Bauteile und Variablen

Bauteile des Actors: `DefaultSceneRoot`, `BillboardComponent_1`, **`StaticMesh`** (StaticMeshComponent, Profil `BlockAllDynamic`, Kollision Abfrage+Physik; das ist das „Mesh“ der Aufgabe, es gibt keine Variable `Mesh`), **`DamageSystemComponent`** (`BP_DamageSystemComponent`, nur Widerstände, kein Leben).

| Variable | Typ | Replikation | Vorgabe `BP_Tree_Base` | `BP_AshTree_Oak` / Ash_Test_Eiche |
|---|---|---|---|---|
| `DefaultMesh` | StaticMesh | – | SM_Palm_001 | SM_Oak_Tree_a |
| `CuttedMesh` | StaticMesh | – | SM_Palm_Cut_001 | SM_Oak_Log_b (Ausmaß 94×92×41 cm, keine einfache Kollision, Kollision „Komplex“) |
| `Durability` | float | **Replicated** | 100 | 150 |
| `MaxDurability` | float | – | 100 | 150 |
| `Destructed` | bool | **RepNotify** → `OnRep_Destructed` | false | false |
| `FullyDestructed` | bool | **RepNotify** → `OnRep_FullyDestructed` | false | false |
| `SpawnedFromInstance` | bool | keine (nur Server) | false | false |
| `CanRespawn` | bool | – | true | true |
| `RespawnTime` | float (s) | – | 300 | 900 |
| `RespawnTimerHandle` | TimerHandle | – | – | – |
| `HitLootHandle` | DataTableRowHandle (DT_LootLists) | – | Tree_Hit | Ash_Tree_Oak_Hit |
| `DestructLootHandle` | ebenso | – | Tree_Destruct | Ash_Tree_Oak_Destruct |
| `DestructTopLootHandle` | ebenso | – | Tree_DestructTop | Ash_Tree_Oak_DestructTop |
| `FullDestructLootHandle` | ebenso | – | Tree_FullDestruct | Ash_Tree_Oak_FullDestruct |
| `HitLootSocketName` | Name | – | `HitLootSocket` | `HitLootSocket` (ohne Sockel am Mesh liefert `GetSocketLocation` den Ursprung der Komponente) |
| `InstancedComponentClass` | Klasse `BP_InstancedComponent_Base` | – | `BP_InstancedComponent_Tree_Base_C` | – |
| `Decals` | Array Decal-Komponenten | – | – | – |
| `CutDownSound` | SoundBase | – | SC_Palm_CutDown | – |
| `Experience` | float | – | 5 | – |
| `SaveID` | int | – | 0 | – |
| Ereignis-Verteiler `OnTreeDestructed`, `OnTreeFullyDestructed` | (Tree: BP_Tree_Base, Instigator: Controller) | – | | |

Beute-Zeilen der Eiche (`DT_LootLists`, Struktur `STR_Loot`, je Eintrag `ItemHandle`, `LootChance`, Min/MaxAmount …):
- `Ash_Tree_Oak_Hit`: Ash_Wood_Oak 30 % ×1, Component_Fiber 25 % ×1
- `Ash_Tree_Oak_Destruct`: Ash_Wood_Oak 100 % ×3–5, Ash_Wood_Oak 100 % ×2–4, Ash_Wood_Oak 50 % ×1–2
- `Ash_Tree_Oak_DestructTop`: Component_Wood 75 % ×2–3, Component_Fiber 50 % ×1–2
- `Ash_Tree_Oak_FullDestruct`: Ash_Wood_Oak 100 % ×2–3

## 2. Funktionen (Parameter genau)

| Funktion | Eingänge | Ausgänge | Inhalt |
|---|---|---|---|
| `HitTree` | `HitLocation: Vector`, `Damage: float`, `Instigator: Controller` | – | `Durability -= Damage`. **Nicht Destructed:** bei `Damage >= 10` `SpawnLootItems_BPI(HitLootHandle, GetSocketLocation(StaticMesh, HitLootSocketName), 50, 150, -25, 25)`; wenn `Durability <= 0` → `DestructTree(Instigator)` **und** `Durability = MaxDurability` (neue Runde für den Stumpf). **Destructed:** wenn `Durability <= 0` → `FullyDestructTree(Instigator)`. |
| `DamageTaken` | `DamageData: STR_DamageData (by ref)`, `InstigatedBy: Controller`, `DamageCauser: Actor`, `HitInfo: HitResult` | – | wenn `bCanBeDamaged` und Schaden ≥ 0: `ResultDamage = DamageSystemComponent.CalculateTakenDamage(Damage, DamageType)`, `StartReturnTreeTimer`, `HitTree(Ort aus HitInfo, ResultDamage, InstigatedBy)`, wenn nicht Destructed: `HitEffects(Multicast)(Ort, Rotation von DamageCauser)`; Schadenszahl über `CreateFloatingTextAtLocation_BPI` |
| `DestructTree` | `Instigator: Controller` | – | `Destructed = true` (RepNotify, Server ruft `OnRep` selbst), `OnTreeDestructed`-Verteiler, `PlayerDestructTree_BPI(Instigator, self)` (BPIPlayer), `SpawnLootItems_BPI(DestructTopLootHandle, Socket-Ort, 50, 150, -25, 25)`, `SpawnLootItems_BPI(DestructLootHandle, ActorLocation, 50, 150, 50, 100)`, `CheckRespawn(RespawnTime)`, `DestructEffects(Multicast)`. **Kein Fall, kein Fallschaden:** das Mesh wird sofort getauscht. |
| `FullyDestructTree` | `Instigator: Controller` | – | `FullyDestructed = true`, `OnTreeFullyDestructed`-Verteiler, `PlayerFullyDestructTree_BPI`, `SpawnLootItems_BPI(FullDestructLootHandle, ActorLocation, 0, 0, 50, 100)`; wenn `SpawnedFromInstance`: `CheckRespawn(RespawnTime)`, sonst `DestroyActor`. |
| `OnRep_Destructed` / `OnRep_FullyDestructed` | – | – | beide nur `UpdateTreeMesh()` |
| `UpdateTreeMesh` | – | – | `FullyDestructed` → `StaticMesh.SetStaticMesh(<kein Mesh>)` (Stumpf unsichtbar); sonst Mesh = `Destructed ? CuttedMesh : DefaultMesh` |
| `CheckRespawn` | `RespawnTime: float` | – | wenn `CanRespawn` und `RespawnTime > 0`: `RespawnTimerHandle = SetTimerByEvent(<Ereignis>, RespawnTime)`. Das Ziel-Ereignis zeigt die DSL nicht; nach dem Ablauf (`RespawnTree`) ist es mit Sicherheit `RespawnTree`. |
| `RespawnTree` | – | – | `MultiSphereTraceForObjects(ActorLocation, Radius 500, ObjectType WorldDynamic=ObjectTypeQuery2)`: liegt ein `BP_Building_Base`-Objekt mit Kollision darin → Timer erneut mit `RespawnTime`, Abbruch. Sonst `Destructed = false`, `FullyDestructed = false` (beide mit Benachrichtigung), `Durability = MaxDurability`; wenn `SpawnedFromInstance` → `ReturnTreeToInstance` und danach `DestroyActor`; sonst bleibt der Actor stehen (Mesh kommt über `OnRep` zurück). |
| `RemoveTreeInstance` | – | – | Foliage-Verwalter (`BP_FoliageManagerComponent` am GameState) `RemoveInstanceInTransform(InstancedComponentClass, ActorTransform)` |
| `AddTreeInstance` | – | – | `AddInstanceInTransform(InstancedComponentClass, ActorTransform)` (Anzeigename `TryAddInstanceinTransform`) |
| `SetSpawnedFromInstance` | – | – | `SpawnedFromInstance = true` |
| `OnTreeDestructed` / `OnTreeFullyDestructed` (Verteiler-Signatur) | `Tree: BP_Tree_Base`, `Instigator: Controller` | – | leer |

### Ereignisse (EventGraph)
- `EventPointDamage` (Damage: float, DamageType, HitLocation, HitNormal, HitComponent, BoneName, ShotFromDirection, InstigatedBy: Controller, DamageCauser: Actor, HitInfo) → `MakeObjectDamageData(Damage, DamageType)` → `DamageTaken`.
- `BPIDamageActor.ApplyPointDamage_BPI` (DamageData, HitFromDirection, HitInfo, EventInstigator, DamageCauser) → `DamageTaken(DamageData, EventInstigator, DamageCauser, HitInfo)`.
- `BPIDiggingActor.TryToDig_BPI` (Instigator: Controller, Value: float): wenn `Destructed` → `FullyDestructTree(Instigator)` (Stumpf ausgraben).
- `BeginPlay`: `Parent:BeginPlay`, `RemoveTreeInstance`, `StartReturnTreeTimer`.
- `StartReturnTreeTimer` (nur Autorität): Timer 60 s auf `ReturnTreeToInstance`. Jeder Schaden und `BeginPlay` setzen ihn neu (60 s ohne Treffer).
- `ReturnTreeToInstance` (nur Autorität): wenn `SpawnedFromInstance` und nicht `Destructed` → `AddTreeInstance`, dann `DestroyActor`; sonst nichts (Stumpf bleibt bis `RespawnTree`).
- `HitEffects(Multicast)` (HitLocation: Vector, Rotation: Rotator): Partikel `PS_CuttingTree` (Ort+25 cm Höhe), Decal `MI_Decal_002` (60 s), Decal in `Decals`.
- `DestructEffects(Multicast)` (ohne Parameter): Ton `CutDownSound` am Actor, alle `Decals` zerstören und leeren.

### Auf dem Server laufen (nach Aufbau der Aufrufe)
Schadensereignisse laufen dort, wo der Schaden angewendet wird (Server). `HitTree`, `DestructTree`, `FullyDestructTree`, `CheckRespawn`, `RespawnTree` haben keine eigene Autoritätsprüfung (sie hängen am Schaden bzw. an Timern, die nur auf dem Server gesetzt werden: `CheckRespawn` wird nur aus `DestructTree`/`FullyDestructTree`/`LoadData_BPI` gerufen); nur `StartReturnTreeTimer` und `ReturnTreeToInstance` prüfen `SwitchHasAuthority`. Clients erfahren Fall und Stumpf nur über die Wiederholung von `Destructed`/`FullyDestructed` (→ `OnRep` → `UpdateTreeMesh`) und `Durability`; `HitEffects`/`DestructEffects` sind Multicast.

## 3. Speichern/Laden (Aktor `BPI_SaveData`)

- `STR_SaveData_Tree` (`/Game/EasySurvivalRPG/Blueprints/Structures/SaveData/STR_SaveData_Tree`): **`Durability: float`**, **`Destructed: bool`**, **`RespawnTimeRemaining: float`** (genau diese drei; Schlüsselnamen in der Struktur tragen Suffixe `_28_…`, `_25_…`, `_24_…`, per Make/Break-Knoten benutzen).
- `SaveData_BPI(SaveData: SaveGame) -> Success: bool`: `SetActorSaveData_BPI(SaveGame, SaveID, MakeSTRSaveDataActor(Klasse, ActorTransform, FormattedVariables))` und `SetTreeSaveData_BPI(SaveGame, SaveID, MakeSTRSaveDataTree(Durability, Destructed, GetTimerRemainingTimeByHandle(RespawnTimerHandle)))`; gibt `true` zurück.
- `GetFormattedVariables_BPI() -> FormattedVariables: String[]`: `FullyDestructed`, `SpawnedFromInstance` als Text (Aktor-Datensatz).
- `LoadData_BPI(SaveData: SaveGame) -> Success: bool`: `GetTreeSaveData_BPI(SaveGame, SaveID) -> (Success, SaveData: STR_SaveData_Tree)`; bei Erfolg `Durability` setzen, `Destructed` mit Benachrichtigung setzen und, wenn `Destructed`, `CheckRespawn(RespawnTimeRemaining)`; ohne Erfolg `false`. Danach aus dem Aktor-Datensatz `FullyDestructed` (mit Benachrichtigung) und `SpawnedFromInstance`.
- `SetSaveID_BPI(SaveID: int) -> Success`, `GetSaveID_BPI() -> (Success, SaveID: int)`, `DoesIgnoreSaveLoad_BPI`, `GetComponentSaveID_BPI` (nicht gelesen, Standard).
- Ablage in der Sitzung: `BP_GameSave_Session.SetTreeSaveData_BPI(SaveID: int, SaveData: STR_SaveData_Tree) -> Success` fügt in die Map `TemporaryLevelData.SavedTreesData` ein; `GetTreeSaveData_BPI(SaveID: int) -> (Success, SaveData)` liest daraus. Die Schnittstelle `BPI_GameSave` hat die gleichen Signaturen.
- **Lücke für Task 5:** `RespawnTimeRemaining` wird nur gespeichert, wenn der Timer läuft (sonst -1); ein „Verrotten“-/Fall-Zustand (Baum liegt) steckt heute nirgends im Datensatz.

## 4. Tausch Instanz ⇄ Actor (`BP_InstancedComponent_Tree_Base`)

- Elternklasse `BP_InstancedComponent_Base`; Variable `TreeClass` (Actor-Klasse, die entsteht).
- `Interact(InstanceIndex: int) -> Success: bool` (Basis): Transform der Instanz lesen, `RemoveInstanceHidden(InstanceIndex)` (Instanz entfernen, bei `CanBeHidden` aus `HiddenLocations` austragen), `CheckSpawn()`; bei Erfolg `Spawn(Transform)`.
- `CheckSpawn() -> Success: bool`: `false`, wenn `SpawnOnServerOnly` und kein Server, oder dedizierter Server ohne `SpawnOnDedicatedServer`; sonst `true`.
- `SpawnTree(Index: int) -> SpawnedTree: BP_Tree_Base` (Tree_Base): Transform lesen, `RemoveInstanceHidden(Index)`, `SpawnActor(TreeClass, Transform, AlwaysSpawn)`, auf dem neuen Baum `SetSpawnedFromInstance`, gibt ihn zurück.
- **Actor → Instanz zurück:** Der Actor entfernt beim `BeginPlay` die Instanz am gleichen Transform (`RemoveTreeInstance`). Zurück geht es auf zwei Wegen: (a) `ReturnTreeToInstance` 60 s nach dem letzten Treffer, wenn `SpawnedFromInstance` und nicht `Destructed`; (b) `RespawnTree` nach `RespawnTime` (Abbruch und neuer Timer, wenn im Umkreis 500 cm ein Bauteil mit Kollision steht). Beide fügen die Instanz über `AddInstanceInTransform` wieder ein und zerstören den Actor. Nicht aus einer Instanz entstandene Bäume (`SpawnedFromInstance = false`) bleiben als Actor, werden bei `RespawnTree` zurückgesetzt und bei `FullyDestructTree` zerstört.
- Foliage-Verwalter (`BP_FoliageManagerComponent`, am GameState): `AddInstanceInTransform(InstancedClass, Transform: by ref) -> Success`, `RemoveInstanceInTransform(InstancedClass, Transform)` (sucht in allen `InstancedFoliageActor` nach einer Instanz in 5 cm Toleranz, `RemoveInstanceDelayed`).

## 5. Schaden an Figuren, Leben, Boden-Gegenstände

- **Schaden geben:** `BPI_DamageSystemActor.ApplyPointDamage_BPI(DamageData: STR_DamageData, HitFromDirection: Vector, HitInfo: HitResult, EventInstigator: Controller, DamageCauser: Actor)`. Schaden-Daten bauen mit `DamageSystemLibrary|MakeDamageData|MakeObjectDamageData(Damage: float, DamageType: Klasse)`. An Figuren (`BP_Character_Base`) prüft das Ereignis Blocken (`CheckBlocking`), rechnet über `CalculateTakenDamage(DamageData)` (Widerstände der Figur) und zieht Leben über `ChangeHealth(-Schaden)` ab; Nachricht `AddAggressiveActor(DamageCauser)`. Auch das Engine-Ereignis `EventPointDamage` (ApplyPointDamage der Engine) landet dort.
- **Direkt Leben ändern (ohne Widerstand, ohne Blocken):** `BP_Character_Base.ChangeHealth(Value: float, Percent: bool, InstigatedBy: Controller) -> Success` (negativ = Schaden; bei `Health <= 0` ruft es `Death(InstigatedBy)`).
- **Max-Gesundheit lesen:** Variable `MaxHealth` (und `Health`, `HealthRegeneration`, `IsAlive`) auf der Figur (`BP_Character_Base`), in Python `figur.get_editor_property("MaxHealth")` (Muster check_bandits.py), in Blueprint `GetHealthInfo_BPI() -> (Health, MaxHealth, HealthRegeneration)`. Setzen: `SetHealthValues(MaxHealth: float, HealthRegeneration: float)`. Die Attribute-Liste (`BP_AttributesComponent.GetAttributeValue(Attribute: GameplayTag) -> float`) ist die Rechenbasis, nicht der Lebensspeicher. `BP_DamageSystemComponent` (an Figur und Baum) hat **kein** Leben: nur `CalculateTakenDamage(Damage: float, DamageTypeClass) -> ResultDamage`, Widerstände/Multiplikatoren, `MinimalDamage`.
- **`SpawnLootItems_BPI`** (`BPI_GameInstance`, umgesetzt in `BP_GameInstance.SpawnLootItems`): `(LootHandle: DataTableRowHandle, Location: Vector, MinRange: float, MaxRange: float, MinHeight: float, MaxHeight: float)`. Es ruft `SpawnItems(Items, Location, …)`: je Stück ein Actor an `Location + (±Zufall(MinRange..MaxRange) in X, ± in Y, Zufall(MinHeight..MaxHeight) in Z)`, zufällige Drehung, Kollision `AdjustIfPossibleButAlwaysSpawn`. **Ja, es kann an jeder Lage spawnen** (`Location` ist frei wählbar); mit `MinRange = MaxRange = 0` genau an der Lage (nur Höhe streut).
- **Boden-Gegenstand:** Klasse `/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item_C` (Vater `Actor`), nur wenn die Zeile in `DT_Items` keine eigene `ItemClass` hat (alle unsere Holz-/Faser-Zeilen haben keine). Variablen `ItemHandle`, `Amount` (Vorgabe -1, beim Spawn gesetzt), `Charges`, `Durability`, `Decay`, `SimulatePhysics` (true), `InWater`, `DecayTickTime` (0,25), `ItemData`, `SaveID`, `DestroyTime` (300 s), `CanDecay` (true), `InfinityItem`. **Verrotten:** `BP_Item` zerstört sich bei `SimulatePhysics` schon selbst nach `DestroyTime` (300 s) per `DestroyItem` über einen Timer im `BeginPlay`; für Holz am Boden (länger liegen lassen) müsste `DestroyTime` je Gegenstand gesetzt oder der Timer verändert werden.

## 6. Messung heute (Steinbeil, `Ash_Test_Eiche`, Prüfteil `baum_mess_bew`)

- Der Hieb zählt nur bei **jedem zweiten Klick im 1,2-s-Takt** (Hieb-Animation `AS_1H_Attack_01/02_Seq_Beil_MH` läuft länger als 1,2 s; dazwischen „-“): in 40 s Prüfzeit etwa ein Hieb je 2,4 s.
- Schaden je Hieb schwankt (Zufall/Krit): 13,5 bis 19,1, Mittel etwa 16,5 (Lauf 2 mit 150 Leben: 17,4, 19,1, 16,9, 17,0, 14,7, 14,7, 16,7, 17,0, 16,1). **Beim 10. wirksamen Hieb fällt der Baum** (9 Hiebe bringen das Leben auf 0,4 bis 24; der zehnte setzt `Destructed`), danach steht `Durability` sofort wieder auf 150. In den drei Läufen mit Ausdauer-Auffüllung fiel der Baum jeweils beim 19. Klick (Probe 19) (zweiter Klick wird jeweils verschluckt, siehe oben).
- Ausdauer: ohne Auffüllen kamen nach 4 wirksamen Hieben keine mehr (Lauf 1, vermutlich leere Ausdauer); der Prüfteil füllt sie je Klick mit `ChangeEnergy(1000)` (in `wz_vor`) wieder auf.
- Stumpf (`CuttedMesh`) erscheint **im selben Moment**, kein Fall. Beute zum Fallzeitpunkt am Boden (Umkreis 700 cm): Ash_Wood_Oak 8–10, Component_Fiber 1–5, Component_Wood 0–3 (zufällig, Beute der Trefferrunden eingerechnet; Component_Wood = „Oberteil“-Beute, rollt/fällt teils weg). Nichts kommt ins Inventar (Aufheben nur per Interaktion).
- **Treffer auf den gefällten Stumpf wirken heute nicht:** nach dem Fall spielt der Spieler `AS_1H_Attack_03_Seq_Beil_MH` (tiefer Hieb), `Durability` bleibt 150 und `FullyDestructed` wird in 21 Schwüngen nie gesetzt, weder aus 120 cm noch aus 60 cm Abstand. Ursache offen (Stumpf nur 41 cm hoch, Kollision „Komplex“ ohne einfache Formen; der Werkzeug-Strahl trifft den Stumpf vermutlich nicht). Task 3 (Zerlegen) darf sich nicht auf einen Beil-Treffer am Stumpf verlassen, bevor das geklärt ist.

## Folgerungen für Tasks 1–5

- `BP_AshTree_Base` erbt von `BP_Tree_Base` und überschreibt/ergänzt: Einstieg für Schaden ist `DamageTaken(DamageData: STR_DamageData by ref, InstigatedBy: Controller, DamageCauser: Actor, HitInfo: HitResult)` und `HitTree(HitLocation: Vector, Damage: float, Instigator: Controller)`; „Leben“ = `Durability` (replicated float) mit `MaxDurability`, nicht `DamageSystemComponent`.
- `DestructTree(Instigator: Controller)` ist der Fall-Haken (heute: sofortiger Meshwechsel, `Destructed` RepNotify, zwei Beute-Würfe über `SpawnLootItems_BPI(LootHandle, Location, MinRange, MaxRange, MinHeight, MaxHeight)`); `FullyDestructTree(Instigator: Controller)` löscht den Stumpf; `OnRep_Destructed`/`OnRep_FullyDestructed` → `UpdateTreeMesh()` (nur Mesh-Auswahl, kein Parameter). Fall und Fallschaden müssen vor/um `DestructTree` einhängen und über eine eigene replizierte Variable laufen, weil `Destructed` am Client nur „Stumpf zeigen“ bedeutet.
- Schaden an Figuren: `ApplyPointDamage_BPI(DamageData, HitFromDirection: Vector, HitInfo: HitResult, EventInstigator: Controller, DamageCauser: Actor)` am Ziel; Max-Leben: Variable `MaxHealth` (float) auf der Figur. Prozentschaden: `ChangeHealth(Value, Percent = true, InstigatedBy)` rechnet Value mal MaxHealth (aber ohne Widerstand/Blocken).
- Zerlegen und Verrotten: `BP_Item` (`/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item_C`) wird über `SpawnLootItems_BPI(LootHandle, Location, 0, 0, MinHeight, MaxHeight)` an jeder Lage erzeugt; `DestroyTime` (300 s) steuert das Verschwinden.
- Speichern (Task 5): die drei Felder von `STR_SaveData_Tree` (`Durability`, `Destructed`, `RespawnTimeRemaining`) reichen für „steht/Stumpf“, nicht für „liegt“; `FullyDestructed` und `SpawnedFromInstance` liegen als Text im Aktor-Datensatz (`GetFormattedVariables_BPI`). Ablage: Map `TemporaryLevelData.SavedTreesData` (SaveID → Struktur) in `BP_GameSave_Session`.
- Instanz-Tausch: Actor entfernt die Instanz bei `BeginPlay`, 60 s ohne Treffer (und nicht gefällt) → `AddTreeInstance` + `DestroyActor`; gefällte Bäume bleiben bis `RespawnTree` (Timer `RespawnTime`, 900 s bei Eiche, Abbruch bei Bauteil im Umkreis 500 cm). Eigene Bäume aus Instanzen: Klasse `TreeClass` in `BP_InstancedComponent_Tree_Base`, `SetSpawnedFromInstance` setzt das Flag; ein Baum ohne das Flag (z. B. von Hand gesetzt, `Ash_Test_Eiche`) bleibt stehen/liegen und wird nie zur Instanz.
- Prüfen im Spiel: Klicktakt 2,4 s je wirksamem Hieb, Eiche braucht heute 10 wirksame Hiebe; Prüfteil `baum_mess_bew` mit `Tools/run_check.sh "Tools/check_gasp_bewegung.py baum_mess_bew" ASH-GASPBEW` (die Aufgabenvorgabe nannte `ASH-GASPCHECK`; die Datei meldet unter `ASH-GASPBEW`).
