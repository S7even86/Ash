# Easy Building System v10 – Digest der Dokumentation

Quelle: `G:\Game\docs\reference\Easy Building System v10 Documentation EN.pdf` (54 Seiten, englisch; Seitenangaben unten = aufgedruckte PDF-Seiten). Gelesen am 2026-09-28. Text vollständig per Textextraktion erfasst; die Screenshots (Blueprint-Details-Panels, Viewport-Ansichten der Socket-Komponenten) konnten nicht gerendert werden – der Digest stützt sich auf den Text und die Bildunterschriften/Überschriften.

Zweck: (a) einschätzen, was EBS über das ESRPG-Bausystem hinaus bietet, (b) wissen, wie man EBS integriert/erweitert, (c) Ideen für unser ESRPG-basiertes Bauen in Ash übernehmen.

**Wichtigster Befund vorab:** Die Namen in EBS (`DT_EBS_BuildingObjects`, `STR_EBS_BuildingObjectSettings`, `SnapSettings`, `BPI_EBS_Ownership`, `BPI_EBS_Floor`, `BPI_EBS_Durability`, `UpgradeObject`, Block-Zonen, Claim) decken sich fast 1:1 mit den ESRPG-Namen (`DT_BuildingObjects`, `STR_SnapSettings`, `BPI_Ownership`, `BPI_Floor`, `BP_Building_Totem`, Bau-Sperrzonen). Beide Produkte stammen vom selben Anbieter („Easy Systems“, S. 1). Das ESRPG-Bausystem ist mit hoher Wahrscheinlichkeit eine Weiterentwicklung von EBS (mit Chaos statt Apex). EBS ist daher eher eine **Referenz/Ideenquelle** als ein echtes Add-on für Ash. (Inferenz aus der Namensgleichheit, nicht aus der Doku belegt.)

---

## 1. Überblick

- **Produkt/Version:** Easy Building System v10 (Titel, S. 1).
- **Engine:** Die Doku nennt ausdrücklich „a project for Unreal Engine 4“ (S. 1) und verlangt das **Apex Destruction**-Plugin (S. 50, S. 52). Apex ist in UE5 Legacy (siehe `docs/reference/asset-inventory.md`). Die Fab-Version ist laut Inventar als 5.8-kompatibel gelistet – die PDF ist offensichtlich **älter als die aktuelle Fab-Version**; Abweichungen (Chaos statt Apex, Enhanced Input, neue Funktionen) sind im Spike zu prüfen.
- **Umfang (S. 1):** modulares Bauen; Subsysteme: Interaktion mit Objekten, Upgrade & Reparatur, Zerstörung von Gebäuden, Speichern/Laden der Gebäude, „privatization of territory“ (Claim) für Multiplayer, Ressourcen-Komponente. Für First-Person, Third-Person **und Top-Down** geeignet. **100 % Blueprints.**
- **Struktur der Doku (S. 2–3):** 1 Interfaces · 2 Building system (BaseObject, Floor/Wall-Objekte, 15 modulare Teile, Building Component) · 3 Interaction system · 4 Guides (Integration, 8 Video-Tutorials).
- **Lizenz/Support:** Keine Lizenzangaben in der PDF (nur Marketplace-Link, S. 1). Support über YouTube-Kanal „EasySystemsUE“ und Discord (S. 1). Es gilt die Fab-Standardlizenz (Inventar).
- **Nicht in der Doku behandelt:** Replikationsdetails (nur „on the server“/„on the client“-Hinweise), World Partition, Performance, Save-Format, Lizenz, Änderungsliste.

---

## 2. Architektur

### 2.1 Interfaces (S. 4–5)

| Interface | Verantwortung |
|---|---|
| `BPI_EBS_BuildingWidget` | Steuer-/Update-Funktionen des Baumenüs; Widgets, die den Bauprozess steuern (S. 4) |
| `BPI_EBS_CodeLockWidget` | Steuerung des Code-Schloss-Widgets (S. 4) |
| `BPI_EBS_Durability` | Haltbarkeit; Objekte, die Schaden nehmen und zerstört werden können (S. 4) |
| `BPI_EBS_Floor` | Etagennummer eines Bauteils setzen/lesen (S. 4) |
| `BPI_EBS_InteractionObject` | Interaktionslogik; alle interagierbaren Objekte (S. 5) |
| `BPI_EBS_InteractionWidget` | Interaktions-UI (S. 5) |
| `BPI_EBS_Ownership` | „privatization of objects“ – Objekte, die Gebiet für ihre Besitzer beanspruchen (S. 5) |
| `BPI_EBS_Player` | Hauptsysteme steuern; am **Player Controller** (Bauen, Interaktion, Ressourcen) (S. 5) |
| `BPI_EBS_SaveGame` | Speichern/Laden; an der SaveGame-Klasse (S. 5) |
| `BPI_EBS_SaveObject` | Speichern/Laden pro Objekt (S. 5) |

Weitere Interface-Funktionen, die der eigene Player Controller bereitstellen muss: `CheckRequirements_BPI`, `Get_Resources_BPI`, `CheckResources_BPI` (S. 51).

### 2.2 Klassen und Komponenten

| Klasse | Rolle |
|---|---|
| `BP_EBS_BuildingComponent` | Steuert den Bauprozess und die Modi (placing, repairing, upgrading, removing, destroying, rotating); am PlayerController **oder** Character (S. 6, S. 34) |
| `BP_EBS_Building_BaseObject` | Basisklasse aller Bauteile: Bauprüfung, Landschaftsprüfung, Support-Prüfung, Snap-Funktionen (S. 7) |
| `BP_EBS_Building_FloorObject` | Bauteile, die auf Boden/Landschaft stehen („Props“); `PlacedOnFloor`, `GridOffset`, `CheckFloor`, `CheckLandscape` (S. 17) |
| `BP_EBS_Building_WallObject` | Bauteile, die an Wänden hängen; `CheckWall` (S. 18) |
| 15 modulare Klassen `BP_EBS_Building_*` | Foundation, Foundation_Triangle, Ramp, Wall, DoorFrame, WindowFrame, Ceiling, Ceiling_Triangle, Stairs, Fence, RoofWall_Left/Right/Top, Roof, Roof_Top (S. 19–33) |
| `BP_EBS_InteractionComponent` | Zielsuche per Trace, Interaktion, Animations-Montagen, Stances (S. 41–46) |
| `BP_EBS_ResourceComponent` | Ressourcen des Spielers (nur in der Integration erwähnt, S. 50) |
| `BP_EBS_PlayerController` | Referenz-Controller mit fertiger Integration (S. 51–52) |
| `BP_EBS_BlockBuildingZone` | vorkonfigurierter Sperrzonen-Actor (Tag `BlockBuildingZone`) (S. 6) |
| `DT_EBS_BuildingObjects` | Bauteil-Tabelle auf Basis `STR_EBS_BuildingObjectSettings` (S. 9) |
| Editor Building Utility | Editor-Werkzeug zum Verschieben, Rotieren, Kopieren, Speichern/Laden von Gebäuden im Editor (nur Video, S. 54) |

### 2.3 Zuständigkeiten im Detail

- **Bauteil (BaseObject) – Variablen (S. 7–8):** `BuildingObjectHandle` (Zeile in der Tabelle; leer = Klassen-Defaults), `Built` (true bei im Editor platzierten Teilen), `BuildingType` (für Snapping), `PlacedOnLandscape`, `IsFloor`, `RotateAngle` (0 = nicht drehbar), `IgnoredBuildingTypes`, `SocketName`, `SnapSettings`, Sounds (`BuildSound`, `DestructSound`, `RepairSound`, `UpgradeSound`, `RotateSound`), `BuildingObjectSettings` (aus Tabelle, `OnRep_BuildingObjectHandle`), `Durability`, `MaxDurability`, `FloorNumber`, `SocketTransforms` (automatisch generiert), `SaveID`, `ManualBuildTarget`, `ManualInputRotation` (Editor-Bauen).
- **Bauteil – Funktionen (S. 11–12):** Prüfungen `CheckBuildStatus`, `CheckSnap`, `CheckBuildCollisions`, `CheckActorCollisions`, `CheckSupport`, `CheckClaim`, `CheckOwnership`, `CheckRepair(Requirements)`, `CheckUpgrade(Requirements)`, `CheckRotate`; Snap `GetSnapTransform`, `GetSocketTransform`, `GetSocketTransforms`, `GetNearestSocketTransform`, `GetNearestTransform`, `CreateSocketTransforms`, `MakeSocketTransforms(Primitive)`, `BuildingObjectInSocket`, `GetSnappedObjects`; Aktionen `CompleteBuild`, `CompleteRepair`, `CompleteUpgrade`, `CompleteRemove` (prüft Support der angedockten Teile und entfernt sie bei Bedarf – Kaskade), `RemoveAttachedObjects` (z. B. Tür im Türrahmen), `CompleteDestruction` (Server), `CompleteRotate` (Server), `DestroyBuildComponents`, `SetFloorNumberByTargetActor`, `GetFloorWorldZ`; Editor: `ManualSnapToTarget`, `ManualSnapAndRotateNext/Prev`, `ManualRotate`, `CheckAndAttachToTarget`. Fast alle „can be overridden in child classes“.
- **Build Collisions (S. 13):** beliebige Kollisionskomponenten (Box/Sphere/Capsule) mit Tag `BuildCollision`, Preset `OverlapAllDynamic`; Überlappung = Bau unmöglich.
- **Build Components (S. 14):** Komponenten mit Tag `BuildComponent` (Bau-Kollisionen, Socket-Scene-Components) werden nach dem Platzieren automatisch entfernt (`DestroyBuildComponents`).
- **Socket-System (S. 15–16):** `SocketName` (Name des Objekts im Socket-System), `SnapSettings` (Array: welche Socket-Namen an dieses Objekt docken dürfen), `PrimitiveAmount` (Anzahl Mesh-Sockets, nur bei `UseMeshSockets`). Socket-Positionen = Scene-Components im Bauteil, die an die Zielposition geschoben und mit dem Socket-Namen als **Tag** versehen werden. Tipp: zur Kontrolle das Ziel-Mesh als Static Mesh an der Socket-Position anzeigen.
- **Support-Prüfung (S. 17–18):** Komponenten mit Tag `CheckSupport` (Preset `OverlapAllDynamic`); beim Platzieren müssen **alle** diese Komponenten Landschaft/Boden (Floor-Objekte) bzw. eine Wand (Wall-Objekte) überlappen. Beim Entfernen prüft `CompleteRemove` den Support der Nachbarn (S. 12). Das ist die gesamte „Statik“ – keine Lastberechnung.
- **Landschaft/Boden (S. 6, S. 48–49):** Landscape braucht `Generate Overlap Events`; andere Actors zusätzlich den Tag `IsLandscape`. „A landscape can be any actor with geometry“ mit diesen Einstellungen.
- **Sperrzonen (S. 6):** jeder Actor mit Trigger-Kollision und Tag `BlockBuildingZone` oder `BP_EBS_BlockBuildingZone`.
- **Ghost/Vorschau (S. 36, S. 38):** `CanBuildMaterial` / `CannotBuildMaterial` am Component; `SetBuildingObjectMaterials`, `SetCanBeBuilt` tauschen die Materialien.
- **Upgrade/Reparatur/Zerstörung (S. 9, S. 12):** `UpgradeObject` (Handle des Zielobjekts) + `UpgradeRequirements`; `RepairRequirements` + `RepairFactor` (Anteil von `MaxDurability`, der wiederhergestellt wird); `DestructibleMesh` + `CanBeDamaged`; `DestructChunksLifeTime` (S. 35).
- **Besitz/Claim:** `BPI_EBS_Ownership` (S. 5), `CheckClaim` („not claimed or claimed by target player“), `CheckOwnership` (S. 12). Wie das Claim-Objekt aussieht, beschreibt die PDF nicht.
- **Speichern:** `BPI_EBS_SaveGame`, `BPI_EBS_SaveObject` (S. 5), `SaveID` pro Bauteil (S. 8). Format/Ablauf nicht dokumentiert.
- **Multiplayer:** Aufteilung Client (Vorschau, `UpdateProcess`, `IsLocalPlayer`) / Server (`FinishBuild`, `TryStartBuildObject`, `Complete*`) und Dispatcher „on the server“/„on the client“ (S. 35, S. 38, S. 40). Details der RPCs nicht dokumentiert.
- **UI:** `BuildingWidgetClass`, `StartingBuildingList`, `ShowBuildingMenu`/`HideBuildingMenu`, `ShowMalletMenu`/`HideMalletMenu` (Hammer-Radialmenü), `UpdateBuildingList`, `ChangeBuildingWidget` (S. 35, S. 39); Widget muss `BPI_EBS_BuildingWidget` implementieren (S. 6).
- **Input/Steuerung (S. 34–37):** `TraceToMouseMode` (Maus statt Bildschirmmitte), `TraceDistance` mit Min/Max (dynamisch änderbar), `TopDownViewMode` + `TopDownTraceDistance`, `NearSnappingMode` (Socket nächst zur Kamera; sonst Socket-Wahl per Mausrad), `AutoStartBuildMode` (nach dem Platzieren gleiches Teil erneut), `GridMode`/`GridModeForProps` mit `GridFoundationOffset(Z)`, `GridPropsOffset`, `GridCorrectOffset`, Höhenversatz `InputBuildingOffsetZ` (`Min/MaxBuildingOffsetZ`, Schritt `BuildingOffsetHeigh`), Rotation `InputBuildingRotationZ` (Schritt `BuildingRotationStep`, auch im Socket-System), `FloorNumberLimit` (max. Etage), `DisplayedFloor` (Etagen ausblenden im Top-Down), `DebugMode`.
- **Event Dispatcher des Building Components (S. 40):** `OnBuildingModeChanged`, `OnBuildingMessageReceived`, `OnBuildingInteractionCompleted`, `OnBuildingCompleted`, `OnRemovingCompleted`, `OnDestructionCompleted`, `OnRepairingCompleted`, `OnUpgradingCompleted`, `OnRotationCompleted`, `OnTargetActorChanged`, `OnTargetBuildingObjectChanged`.
- **Interaktionssystem (S. 41–47):** `BP_EBS_InteractionComponent` mit `TraceByTick`, `InteractionRange`, `InteractionMontages`, `InteractionStance`, Charakterrotation zum Ziel (`StartRotateCharacter`), Notify-Bindung (`CompleteInteractionNotify`); Objekte implementieren `GetInteractionText_BPI`, `GetInteractionObjectName_BPI`, `IsCanInteract_BPI`, `TryInteract_BPI`, `CompleteInteractionNotify_BPI` (S. 47). Für Ash irrelevant (ESRPG hat ein eigenes Interaktionssystem).

---

## 3. Datenmodell

### 3.1 Tabellenzeile `STR_EBS_BuildingObjectSettings` (S. 9)

`Handle` · `Name` · `Class` (Bauteil-Klasse) · `Icon` · `Description` · `StaticMesh` · `DestructibleMesh` · `MaxDurability` · `CanBeDamaged` · `UseMeshSockets` · `CorrectMeshTransform` (Korrekturversatz des Meshes) · `BuildingRequirements` (Handle in einer Anforderungs-Tabelle) · `UpgradeObject` (Handle) · `UpgradeRequirements` · `RepairRequirements` · `RepairFactor`.

Die Einstellungen werden beim Initialisieren des Actors über `BuildingObjectHandle` geladen; ohne Handle gelten die Klassen-Defaults. Andere Tabellen auf derselben Struktur sind erlaubt (S. 9).

### 3.2 Neues Bauteil anlegen (aus S. 7–18, S. 53 zusammengesetzt)

1. **Klasse wählen/ableiten:** modulares Teil → Kind einer `BP_EBS_Building_*`-Klasse oder direkt von `BP_EBS_Building_BaseObject`; Bodenobjekt (Kiste, Bett, Lagerfeuer) → Kind von `BP_EBS_Building_FloorObject`; Wandobjekt (Fackel, Regal) → Kind von `BP_EBS_Building_WallObject` (S. 7, S. 17, S. 18). Für vorhandene Klassen reicht eine neue Tabellenzeile (Video 4.2.3, S. 53).
2. **Klassenvariablen setzen:** `BuildingType`, `PlacedOnLandscape`/`PlacedOnFloor`, `IsFloor`, `RotateAngle`, `IgnoredBuildingTypes`, Sounds (S. 7).
3. **Bau-Kollisionen:** Box/Sphere/Capsule, Tag `BuildCollision`, Preset `OverlapAllDynamic` (S. 13).
4. **Support-Komponenten:** Kollisionen mit Tag `CheckSupport`, `OverlapAllDynamic` (S. 17–18).
5. **Sockets:** `SocketName` vergeben; Scene-Components an die Andockpositionen schieben, Tag = Name des andockenden Objekts; `SnapSettings` mit den erlaubten Socket-Namen füllen; alternativ `UseMeshSockets` + `PrimitiveAmount` für Sockets aus dem Static Mesh (S. 15–16).
6. **Wegwerf-Komponenten** mit Tag `BuildComponent` markieren (S. 14).
7. **Tabellenzeile** in `DT_EBS_BuildingObjects` anlegen (Felder s. 3.1) (S. 9).
8. **Menü:** Liste der Handles bilden und im Bau-Widget bzw. `StartingBuildingList` des Components eintragen (S. 35, Video 4.2.3 S. 53). Kategorien/Gruppen werden in der PDF nicht beschrieben.
9. **Im Editor vorplatzierte Teile:** `Built = true` (S. 7); manuelles Andocken über `ManualBuildTarget`/`ManualInputRotation` und die `ManualSnap*`-Funktionen (S. 8, S. 11, Video 4.2.7 S. 54).

### 3.3 Snap-Matrix der mitgelieferten Teile (S. 19–33)

| Teil | Snappt an | Ist Ziel für | Besonderheit |
|---|---|---|---|
| Foundation | Foundations | Foundations, Ramps, Walls, Fences, Stairs, Roofs | auf Landschaft; Support für Floor-Objekte |
| Foundation_Triangle | Foundations | Foundations, Walls, Fences, Ramps | wie oben |
| Ramp | Foundations | – | prüft Landschafts-Support |
| Wall / DoorFrame / WindowFrame | Foundations, Ceilings, Walls, DoorFrames, WindowFrames | Walls, Ceilings, Fences, Roofs | Support für Wall-Objekte |
| Ceiling | Ceilings, Walls, DoorFrames, WindowFrames | Ceilings, Walls, Fences, Roofs, Stairs | Support für Floor-Objekte |
| Ceiling_Triangle | wie Ceiling | Ceilings, Walls, Fences | |
| Stairs | Foundation, Ceiling | – | |
| Fence | Foundations, Ceilings, Walls, DoorFrames, WindowFrames | – | |
| RoofWall_Left/Right/Top | Foundations, Ceilings, Walls, DoorFrames, WindowFrames | Roofs | Support für Wall-Objekte |
| Roof | Foundations, Ceilings, Walls, DoorFrames, WindowFrames, RoofWalls | Roofs | |
| Roof_Top | Foundations, Ceilings, RoofWall_Top | Roof_Tops | |

---

## 4. Integration

### 4.1 Hauptintegration – eigener Player Controller vorhanden (S. 50–51)

1. Ordner `EasyBuildingSystem/Content/EasyBuildingSystem` in `Content` kopieren.
2. Plugin **Apex Destruction** aktivieren (UE4-Stand; in UE5 → Chaos, im Spike prüfen).
3. Eigenen Player Controller: Interface `BPI_EBS_Player` hinzufügen.
4. `BP_EBS_BuildingComponent`, `BP_EBS_InteractionComponent`, `BP_EBS_ResourceComponent` hinzufügen und in `BuildingComponent`, `InteractionComponent`, `ResourceComponent` umbenennen.
5. Aus `BP_EBS_PlayerController` den mit `Integration` kommentierten Block in den eigenen `BeginPlay` kopieren; bei Fehlern „Refresh Nodes“ (S. 51).
6. Fehlende Variablen per „Create Variable“ anlegen, kompilieren.
7. Interface-Funktionen `CheckRequirements_BPI`, `Get_Resources_BPI`, `CheckResources_BPI` aus `BP_EBS_PlayerController` übernehmen.
8. Landschaften/Meshes gemäß 4.1.0 konfigurieren (`Generate Overlap Events`, Tag `IsLandscape`) (S. 48–49).

### 4.2 Einfache Integration – kein eigener Controller (S. 52)
Ordner kopieren, Apex aktivieren, im GameMode `BP_EBS_PlayerController` als Player Controller Class setzen, Landschaft konfigurieren.

### 4.3 Platzierung der Komponenten (S. 6, S. 41)
- Nur Input-gesteuert → Component am **Character**; Steuerung aus Widgets/Moduswechsel → am **PlayerController**.
- Interaction Component muss am selben Ort wie der Building Component liegen, wenn beide zusammenarbeiten; für Animationen zwingend am Character (S. 41).
- Widgets: Bau-Widget implementiert `BPI_EBS_BuildingWidget`, PlayerController `BPI_EBS_Player` (S. 6).
- Manuelle Initialisierung möglich: `ManualInit` + `InitComponent` (S. 34, S. 37).

### 4.4 Multiplayer, Save, World Partition, Performance
- Multiplayer: Client führt Vorschau/Trace (`UpdateProcess`, `IsLocalPlayer`), Server spawnt und schließt ab (`FinishBuild`, `TryStartBuildObject`, `CompleteBuild/…`); Dispatcher sind je Client/Server markiert (S. 35, S. 38, S. 40). Keine Aussage zu Dedicated Server, Relevanz oder Bandbreite.
- Save: über `BPI_EBS_SaveGame`/`BPI_EBS_SaveObject` und `SaveID` (S. 5, S. 8); Editor-Utility kann Gebäude speichern/laden (S. 54). Keine weiteren Angaben.
- World Partition, Streaming, Performance: **nicht behandelt**.

---

## 5. Features im Vergleich zu ESRPG

ESRPG-Spalte nach `docs/archiv/vor-umps/analysis/2026-09-28-konzept-v1-ist-soll-analyse.md` und Editor-Befunden; „?“ = in ESRPG noch nicht geprüft.

| Feature | EBS (Doku) | ESRPG (soweit bekannt) | Nutzen für Ash |
|---|---|---|---|
| Socket-Snapping mit Tags/`SnapSettings` | ja (S. 15–16) | ja (`STR_SnapSettings`) | vorhanden |
| Tabellengetriebene Bauteile | `DT_EBS_BuildingObjects` (S. 9) | `DT_BuildingObjects`, 119 Zeilen | vorhanden |
| Upgrade-Kette | `UpgradeObject` + Anforderungen (S. 9) | `UpgradeObject` | vorhanden |
| Haltbarkeit/Reparatur | `Durability`, `RepairFactor` (S. 8–9) | ja | vorhanden |
| Zerstörung | Apex `DestructibleMesh`, `DestructChunksLifeTime` (S. 9, S. 35) | Chaos (83 Geometry Collections) | ESRPG ist moderner |
| Claim/Besitz | `BPI_EBS_Ownership`, `CheckClaim` (S. 5, S. 12) | `BP_Building_Totem`, `BPI_Ownership` | vorhanden |
| Bau-Sperrzonen | Tag `BlockBuildingZone` (S. 6) | ja | vorhanden – Dorf-Sperrzone (Spec §4.4) |
| Code-Schloss | `BPI_EBS_CodeLockWidget` (S. 4) | ja | vorhanden |
| Support-Prüfung (Statik light) | `CheckSupport`-Komponenten, Kaskade beim Entfernen (S. 12, S. 17–18) | Support-Check laut Inventar; `BPI_Floor` | vorhanden; echte Statik hat keiner |
| Etagen-System | `FloorNumber`, `FloorNumberLimit`, `DisplayedFloor`, Etagen ausblenden (S. 8, S. 36–38) | `BPI_Floor` vorhanden, Umfang ? | Etagen-Limit als einfache Höhenregel; Ausblenden nur für Top-Down |
| Top-Down-Modus | `TopDownViewMode`, Maus-Trace (S. 34) | ? (vermutlich nein) | nicht nötig (Third Person) |
| Gitter-Modus | `GridMode`, `GridModeForProps`, Offsets (S. 34, S. 36) | ? | Idee: Grid für Fundamente in der Wildnis, damit Häuser gerade stehen |
| Höhenversatz beim Platzieren | `InputBuildingOffsetZ` mit Min/Max (S. 34–35) | ? | nützlich für Fundamente am Hang (statt Terraforming) |
| Rotation in Schritten / nachträglich drehen | `RotateAngle`, `BuildingRotationStep`, `TryRotate`, Modus „rotating“ (S. 7, S. 36, S. 38) | Rotation beim Bauen ja; nachträglich ? | nachträgliches Drehen von Möbeln prüfen |
| Socket-Wahl per Mausrad vs. Kamera-nah | `NearSnappingMode` (S. 34) | ? | Komfort; prüfen, was ESRPG macht |
| Auto-Weiterbauen | `AutoStartBuildMode` (S. 34) | ? | Komfort für Zäune/Wände |
| Ghost-Materialien | `CanBuildMaterial`/`CannotBuildMaterial` (S. 36) | ja | vorhanden |
| Mesh-Sockets statt Klassen-Sockets | `UseMeshSockets`, `PrimitiveAmount` (S. 9, S. 15) | ? | spart Scene-Components bei neuen Meshes (Medieval Houses) |
| Editor-Bau-Utility (verschieben, kopieren, speichern/laden im Editor) | ja (S. 54) | ? | **stark**: vorgefertigte Häuser für Dorf/Banditenlager aus Bauteilen setzen |
| Manuelles Andocken im Editor | `ManualBuildTarget`, `ManualSnap*` (S. 8, S. 11) | ? | Leveldesign mit Spieler-Bauteilen |
| Vorlagen/Prefabs zur Laufzeit | **nein** (nur Editor-Utility) | nein | eigene Lösung nötig (Spec: Ganzhaus-Zeilen + Bauplan) |
| Freie Platzierung ohne Snap | Floor-Objekte auf Landschaft/Boden (S. 17) | ja (Möbel/Deko) | vorhanden |
| Terrain-Ausrichtung/Deformation | nein | nein | P2 |
| Abriss-Rückerstattung | nicht erwähnt | ? | eigene Regel |
| Speichern/Laden | Interfaces + `SaveID` (S. 5, S. 8) | MP-Speichern vorhanden | vorhanden |
| Interaktionssystem mit Montagen/Stances | ja (S. 41–47) | eigenes System | nicht übernehmen |

Fazit: Über ESRPG hinaus bietet EBS laut Doku im Wesentlichen **Gitter-Modus, Höhenversatz, Etagen-Limit/-Anzeige, Top-Down, Auto-Weiterbauen, Socket-Wahl per Mausrad und die Editor-Bau-Utility**. Keine Vorlagen, keine Statik, kein Terraforming, kein moderneres Zerstörungssystem.

---

## 6. Einschränkungen, Stolperfallen, empfohlene Einstellungen

- **UE4-Doku, Apex-Pflicht (S. 1, S. 50, S. 52):** Die PDF beschreibt nicht den Fab-5.8-Stand. Vor jeder Entscheidung die aktuelle Version im Editor prüfen (Chaos? Enhanced Input? neue Felder?).
- **Landschaft:** `Generate Overlap Events` am Landscape zwingend, sonst kein Bauen (S. 48). Andere Böden (Felsen, Straßen, Level-Instances) brauchen zusätzlich Tag `IsLandscape` (S. 6, S. 49). In `L_AshValley` mit World Partition betrifft das jede Landscape-Proxy bzw. jeden Boden-Actor.
- **Kollisions-Presets:** Bau- und Support-Kollisionen müssen `OverlapAllDynamic` sein (S. 13, S. 17–18); falsches Preset = Bau immer/nie möglich.
- **Tags sind der Vertrag:** `BuildCollision`, `CheckSupport`, `BuildComponent`, `IsLandscape`, `BlockBuildingZone`, Socket-Namen als Komponenten-Tags (S. 6, S. 13–16). Tippfehler brechen still.
- **Support = alle Komponenten:** Jede `CheckSupport`-Komponente muss überlappen (S. 17); zu viele/zu große Komponenten machen Hang-Platzierung unmöglich. Support-Kaskade bei `CompleteRemove` (S. 12) kann große Gebäude einreißen – bewusst gestalten.
- **Editor-platzierte Teile:** `Built = true` setzen (S. 7), sonst gelten sie als Vorschau.
- **`RotateAngle = 0`** sperrt die Rotation komplett (S. 7).
- **Component-Ort:** Widget-gesteuertes Bauen → am PlayerController; Interaction Component für Animationen → am Character (S. 6, S. 41). Beide zusammen → gleicher Ort.
- **Integration erzeugt Kompilierfehler**, die per „Refresh Nodes“ und „Create Variable“ behoben werden (S. 51) – Copy-Paste-Integration, nicht steckbar.
- **Empfohlene Defaults (aus der Doku ableitbar):** `ManualInit = false` (Auto-Init, S. 34, S. 37); `NearSnappingMode = true` für Gamepad/Third-Person (kein Mausrad nötig, S. 34); `FloorNumberLimit` > 0 als Höhenbegrenzung (S. 36); `DebugMode` beim Einrichten der Sockets (S. 35).
- **Nicht dokumentiert:** Replikationsdetails, Save-Format, Performance, World Partition, Lizenz, Kategorien im Baumenü, Aussehen des Claim-Objekts.

---

## 7. Empfehlung

### 7.1 Konzepte für unser ESRPG-Bauen übernehmen (ohne EBS zu integrieren)

1. **Gitter-Modus für Fundamente** (`GridMode`, `GridFoundationOffset`, `GridCorrectOffset`, S. 34, S. 36): als optionaler Modus im ESRPG-Building-Component nachbauen; hilft, dass Wildnis-Häuser gerade stehen und an Nachbarfundamente passen.
2. **Höhenversatz beim Platzieren** (`InputBuildingOffsetZ`, Min/Max, Schritt, S. 34–36): ersetzt Terraforming am Hang; im ESRPG-Component prüfen, ob es das gibt, sonst nachrüsten.
3. **Etagen-Limit** (`FloorNumberLimit`, `SetFloorNumberByTargetActor`, S. 12, S. 36): einfache Regel „max. 2 Etagen“ über das vorhandene `BPI_Floor`.
4. **Auto-Weiterbauen** (`AutoStartBuildMode`, `LastBuildingObjectHandle`, S. 34–35): Komfort für Zaun/Wand-Reihen; kleine Ergänzung im Building-Component.
5. **Tag-basierte Support-Prüfung als Muster** (`CheckSupport`-Komponenten, Kaskade bei `CompleteRemove`, S. 12, S. 17–18): falls wir „Statik light“ wollen (Spec P2), reicht dieses Muster – keine Lastberechnung.
6. **Editor-Bau-Utility als Vorbild** (S. 54): ein Editor Utility Widget/Blueprint, das eine Gruppe ESRPG-Bauteile als „Vorlage“ speichert (Handles + relative Transforms) und im Spiel als Bauplan wieder spawnt – das schließt die Lücke „Gebäudevorlagen“ (Spec §4.4, Ist-Soll-Analyse Zeile Bauen).
7. **`UseMeshSockets`/`CorrectMeshTransform`** (S. 9): wenn wir Medieval-Houses-Meshes als ESRPG-Bauteile nutzen, Sockets im Static Mesh definieren statt Scene-Components pro Klasse – prüfen, ob ESRPG das bereits unterstützt.

### 7.2 Was ein EBS-Spike prüfen müsste

1. **Versionsstand:** Ist die Fab-Version wirklich 5.8-nativ (Chaos statt Apex, Enhanced Input, World-Partition-fähig)? Welche Funktionen kamen seit dieser PDF hinzu (Vorlagen? Kategorien? Replikation)?
2. **Verwandtschaft mit ESRPG:** Sind `BP_EBS_BuildingComponent`/`DT_EBS_BuildingObjects` funktional identisch mit ESRPGs `BP_BuildingComponent`/`DT_BuildingObjects`? Wenn ja: Was ist der Mehrwert – nur Grid/Offset/Editor-Utility?
3. **Koexistenz:** Kollidieren Tags (`IsLandscape`, `BlockBuildingZone`), Interfaces (`BPI_Ownership` vs. `BPI_EBS_Ownership`) und Save-Systeme, wenn EBS neben ESRPG liegt? Lässt sich nur die Editor-Utility isoliert nutzen?
4. **Multiplayer:** Funktionieren Platzieren, Entfernen, Upgrade und Claim im Listen-Server-Koop (2 Spieler) ohne Nacharbeit, inkl. Join-in-Progress und Laden?
5. **Landschaft/World Partition:** Reicht `Generate Overlap Events` auf den Landscape-Proxies von `L_AshValley`, und wie verhält sich der `IsLandscape`-Tag mit gestreamten Boden-Actors?

**Empfehlung:** EBS **nicht** integrieren; ESRPG-Bauen behalten (Spec §4.4) und die Punkte 7.1.1–7.1.6 als eigene Ergänzungen einplanen. Der Spike lohnt sich nur, um Frage 2 (Mehrwert) und die Editor-Utility (Frage 3) zu klären.
