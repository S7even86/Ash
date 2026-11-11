# ESRPG-Community-Wissen (gefiltert für Ash)

Stand 2026-10-03. Ausgewertet wurden alle Tutorials auf dem ESRPG-Discord (Easy Systems) und alle dort verlinkten Videos und Dateien:

- 40 Index-Threads und 64 weitere Threads aus den Kanälen (Forum und Bugs)
- 77 Videos und 7 Links (Drive, Whimsical, Web)

Die Linkliste mit der Zuordnung zu den Paketen steht in [esrpg-tutorials.md](esrpg-tutorials.md). Was ESRPG intern macht (aus dem Projekt gelesen), steht in [esrpg-intern.md](esrpg-intern.md). Diese Datei sammelt nur, **was uns schneller und sicherer macht**, und gibt bei jedem Punkt die Quelle an:

- YouTube-ID, zum Beispiel `mjbfJkEDqvQ` → `youtu.be/mjbfJkEDqvQ`
- Discord-Thread-ID, zum Beispiel `1209543505056239658`

Statuswörter:

- **gelesen**: Transkript oder Thread komplett gelesen. Stumme Videos wurden Bild für Bild angesehen.
- **teilweise**: Nur der Titel oder die Beschreibung war verwertbar, oder nur Auszüge. Der Grund steht jeweils dabei.

Die offiziellen Easy-Systems-Videos sind fast alle **stumm**: Bildschirmaufnahmen ohne Ton und ohne Beschreibung. Ihre Inhalte habe ich aus Standbildern abgelesen.

---

## 1. Kampf (Paket 7)

### 1.1 Was ESRPG schon kann, und wo wir andocken

- **Der Treffer läuft auf dem Server.** Der Spieler trifft über `BP_Character_Player → Trace Deal Damage Server`. Gegner treffen über `Trace Deal Damage` mit Sphere-Trace → `Calculate Possible Damage` → `Make Common Damage Data` → `Apply Advanced Point Damage`. Jeder getroffene Actor kommt in eine Liste `LocalActors`, damit ein Schlag ihn **nur einmal** trifft. Für Ash heißt das: eigene Treffer-Logik nur auf dem Server, mit derselben Einmal-Regel. Quellen: `q9d4uY5feFg`, `PWPkgD9SDF0`, `GmekrroKzLo`.
- **Angriffe sind Montages mit ESRPG-NotifyStates.** Typische Belegung einer Angriffs-Montage:
  - `BP_NotifyState_InteractionState` „Attacking“ über die ganze Länge
  - zweiter InteractionState „UpperBody“
  - Notify `TraceDamage` am Trefferbild

  Weitere fertige NotifyStates: `ContinueAttack` (Kombo), `OverrideWalkSpeed`, `SetWeaponSocket`, `BlockSendSet`, `CheckChangeReloading`, `ContinueShooting`. Quellen: `7VgSo5dXcjo`, `mjbfJkEDqvQ`, `elPo7i5c-M8`.
- **„Gegner macht keinen Schaden“** hat fast immer eine von zwei Ursachen: In der Angriffsanimation fehlt das Schadens-Notify, oder das Damage-Setup weicht vom Tutorial ab. Quellen: `1447665081360842945`, `1138373050509828126`.
- **Notifies laufen auf Client und Server.** Dadurch werden Kosten doppelt abgezogen, zum Beispiel Munition 2× oder zwei Granaten. **Bei jedem eigenen Notify, das Ausdauer, Schaden oder Items ändert, die Autorität prüfen** (Owner → Has Authority). Quellen: `1278516253023277220`, `1428347173069787137`.
- **Haltungen (Stances)** bestimmen Animationen, Block und Lauftempo. Eine neue Haltung braucht fünf Schritte:
  1. Gameplay-Tag `EasyRPG.Items.Stance.<Name>` anlegen.
  2. Eintrag in `E_Stance` ergänzen.
  3. Den Tag in der Map in `BP_ItemsLibrary → Get Item Stance` zuordnen.
  4. Im `ABP` in jedem `Blend Poses (E_Stance)` einen neuen Pin anlegen (Idle/Run, Blocking, Jump_End, …).
  5. In `BP_Character_Player → Update Stance` das Lauftempo pro Haltung setzen; dazu je Haltung eine `HitReactionAnim`- und `BlockHitReactionAnim`-Variable.

  Quelle: `elPo7i5c-M8` (38 Min., Bild für Bild gelesen).
- **Waffen anlegen:** eine Zeile in `DT_Items` (Tags `Weapon Sword` + `Stance Sword`; Attribute Damage, AttackRange, Chopping, Gewicht). Das Mesh hat zwei Indizes: „Drop“ für die Welt und „Usable“ für die Hand. Der Socket-Name steht in `DT_UsableItems`, der Socket selbst am Skelett (`hand_r`). Fehlt der Eintrag, sitzt die Waffe falsch. Für Paket 7c heißt das: Sockets am **MetaHuman-Skelett** anlegen. Quellen: `9toAfr75xN8`, `LFnDljqNgSA`, `6Fco2ktdDe0`.
- **Blocken mit Schwert** läuft über Handles in `DT_Items`/`DT_UsableItems`. Die Antwort im Thread ist nur ein Bild. Quelle: `1483513625250496715`.
- **Wirkzeitpunkt** von Fähigkeiten und Items ist das AnimNotify `ItemUsed` in der Animation. Es geht auch in Angriffen, zum Beispiel für Gift auf der Klinge. Quelle: `VuRNn_Ma7sc`.

### 1.2 Ausweichen und Unverwundbarkeit (7a, schon gebaut, zum Abgleich)

- **I-Frames:** Am einfachsten geht das mit einem AnimNotifyState, der `Can Be Damaged` des Owners aus- und wieder einschaltet. Dann entfällt auch die Treffer-Reaktion. Quelle: `1209543505056239658`.
- **Replizierte Rolle:** BPI-Funktion → Server-Event (reliable) → replizierte Bools; `CheckDodgeRoll` ist eine Kopie von `CheckSprint` und läuft im Tick. Ablauf: Energie prüfen und abziehen, Richtung aus Velocity gegen Actor-Rotation bestimmen, Montage per `PlayAnimationMulticast` abspielen. Kein Ausweichen beim Schwimmen, Fallen, Blocken, Zielen oder bei Übergewicht. Quelle: `pmJIRqKzI_U`. Unser `AC_AshDodge` folgt demselben Muster. Die Sperren (Schwimmen, Fallen, Übergewicht) sollten wir **gegenprüfen**.
- **Muster für alle Bewegungsaktionen im Koop** (Rolle, Vault, Klettern): Eingabe → `Run on Server` → Multicast → erst dort laufen Traces und Montage. Ohne diesen Weg sieht der Host nichts. Quelle: `D3v2G76RroI`.

### 1.3 Treffer-Reaktion und Stunlock

- **Stunlock-Falle:** Eine Treffer-Reaktion bei jedem Treffer hält Gegner dauerhaft fest. Die Lösung ist eine Abklingzeit auf die Reaktion. Quellen: `1371518929498935448`, `mjbfJkEDqvQ`. Unser `AC_AshHitReact` sollte **diese Abklingzeit auch für Gegner** haben.
- **„Blocken“ als Ausweichen bei Tieren:** `HitBlock` mit InteractionState „Blocking“ über ein Ausweich-Zeitfenster legen. Quelle: `mjbfJkEDqvQ`.
- **Treffer-Partikel** sollen alle Spieler sehen. Das geht über ein repliziertes Event, sonst sieht sie nur der Server. Quellen: `1214859574335639593` (nur Bilder), `1245799871638667355`.
- **Effekte an der Waffe** (Fackel, später brennende Klinge): RepNotify-Variable `Particle` mit `OnRep → Set Template` statt Multicast. So sehen auch später beitretende Spieler den Effekt. Quelle: `dOjjYW87jEI`.

### 1.4 Kampfgefühl, günstig zu haben

- **Aim Offset im Nahkampf:** Im ABP den Pitch der Control Rotation ÷8 nehmen und auf `spine_01–03` legen (Transform Bone, „Add to Existing“). Dann folgt der Oberkörper dem Blick, und Schläge gehen nach oben oder unten. Beim MetaHuman die Knochennamen prüfen. Quelle: `CKWwUwU1r54`.
- **Kombo-Folgeanimationen „ducken“ nach dem Retarget** wegen der Fuß-IK. Mixamo-Animationen ohne Root-Knochen brauchen ein Extra-Setup. Quelle: `1189365634522435715`.
- **Retarget von ESRPG-Animationen:** Additive Animationen (Aim-Offset-Basis) blähen die Figur auf oder stauchen sie, wenn die Additive-Basis-Pose nicht auf die retargetete Referenz umgestellt wird. Das ist bei jeder weiteren ESRPG-Animation zu prüfen, die wir auf das MetaHuman holen. Quelle: `aRb1utOenqI`.
- **Kampf-Finisher, Idee:** Die Stealth-Takedown-Logik gilt dann auch von vorn, wenn der Gegner unter 30 % Leben hat. Quelle: `1406900422194757705`. Gehört nach P1.

### 1.5 Banditen (7b): Rezept aus dem offiziellen Gegner-Video

Quelle `7VgSo5dXcjo` (stumm, 24 Min., Bild für Bild gelesen) plus Ergänzungen:

1. `BP_Character_Undead` bzw. die Base duplizieren oder davon ableiten. Mesh setzen, eigenes ABP setzen.
   - **Falle:** Das Construction Script des Elternteils setzt die Undead-Teile. Deshalb im Kind ohne Parent-Aufruf überschreiben. Quellen: `1205306606548418580`, `mjbfJkEDqvQ`.
   - **5.6+-Falle:** Ein Override von `Character Init` im Kind wird nicht ausgeführt, über BeginPlay schon. Quelle: `1437383141848256554`. Das betrifft alle unsere Kind-BPs.
2. Waffen-Socket am Skelett (`hand_r`) mit Vorschau-Mesh ausrichten.
3. Variablen unter Settings/Anims mit eigenen Montages füllen: `HitReactionAnim`, `BlockHitReactionAnim`, `AttackAnims`, `TauntAnim`, `AFKAnim`, `DialogueAnim`.
4. `Try Attack`: `Is Can Interact` → zufällige Anim aus `AttackAnims` → `Play Animation (Multicast)`.
5. Die Montages bekommen die NotifyStates aus 1.1.
6. Spawn über `BP_SpawnPoint`: Character Class, Behavior Tree, Spawn Radius, Max Count, Respawn Time, Spawn Group, Player-Tag-Bedingungen. Der Spawnpoint kann die Fraktion überschreiben. Quelle: `1341828341149470831`.

Weitere Punkte zu den Banditen:

- **Fraktionen:** In `DT_Factions` (bzw. `E_Faction` + `DT_Relationships`) stehen pro Zeile `FriendlyFactions` und `EnemyFactions`. Für Ash heißt das: `Ash_Bandits` ist Feind von Player, `Ash_Wildlife` dito, und Spieler untereinander sind friedlich. Quellen: `q9d4uY5feFg`, `1413527762668486787`.
- **Bekannte KI-Fehler in V5:** Die KI zielt auf die Füße oder schlägt ins Leere, wenn sie von hinten ausgelöst wird. Fix: KI-Task duplizieren und `BT_Sub_Dynamic_Combat` anpassen (im Discord angepinnt). Quelle: `1257607300047310848`. Die KI zielt ungenau (Lösung nur als Bild): `1409571269317496992`.
- **Unbewaffneter Angriff** (Faust, Biss): eine unsichtbare Waffe oder ein Körperteil als Waffe, die sich nicht ablegen lässt. Quelle: `1208165374701342720`.
- **Fernkampf-KI:** Die Feuer-Routine des Spielers kopieren und verschlanken. `Human` ist ein Kind des Players. Der Thread hat das nicht gelöst. Quellen: `1252587692454051900`, `1325152688446640169` (unbeantwortet). Für Banditen-Bogenschützen ist **Eigenbau-Aufwand** einzuplanen.
- **Startausrüstung** der Gegner: `StartingEquipmentHandle` → `DT_StartingEquipment`, gesetzt an den Kind-Charakteren. Quellen: `1474410721424183482`, `1205162679854178404`.
- **Lager-Kisten nachfüllen:** Entweder pro Container `ShouldRespawn` + `LootRespawnTime`, mit „Check for respawn“ am Ende von BeginPlay und TryInteract (Quelle `1100086966311194697`). Oder ein Looping-Timer `RefreshLoot` (Quelle `FgfUUDNqcQM`).
- **XP und Loot beim Tod:** `AddExperience_BPI` über `GetControllerFromID` plus `LootList`-Handle (`DT_LootLists`/`DT_LootTables`). Quellen: `idTZgt6_dU4`, `q9d4uY5feFg`.
- **Überfälle auf die Basis** (Vision, später): Die KI schadet Gebäuden, wenn man `TraceDealDamage_Server` in den Gegner kopiert und `Check Ownership` behält (Quelle `GmekrroKzLo`). Außerdem die Bedrohungs-Funktion auf Gebäude erweitern (Quelle `1407656560372748309`).

### 1.6 Wolf (7d): Rezept aus dem offiziellen Tier-Video

Quelle `q9d4uY5feFg` (stumm, 37 Min., Bild für Bild; das Beispiel ist ausgerechnet ein **Wolf**), ergänzt durch `mjbfJkEDqvQ` (Keiler, V5/UE5.5, Transkript) und die Threads `1371518929498935448` und `1138373050509828126`:

1. `DT_Factions`: Zeile Wolf mit Freund Wolf/SmallAnimals und Feind Player/Human.
2. Wolf-BP als Kind der Character-Basis mit `AttributesComponent`, `AIPerception` und einer `DealDamageSphere` am Kopf.
3. Die Teile des Undead-Meshes unsichtbar schalten, die Verbindung im Construction Script trennen, Anim Class neu setzen.
4. ABP: Graph aus dem Tier-Paket übernehmen, BlendSpace 1D auf Speed (Idle 0 / Walk 200 / Run 400 = Walk/RunSpeed im BP). Unnötige Variablen (Aim, Charging, Blocking, Stance) löschen, `InAir` ergänzen.
5. `Try Attack` überschreiben → Angriffs-Montage. Die Montage bekommt Root Motion an, InteractionState „Attacking“ + „UpperBody“ und ein Notify `TraceDamage` am Biss.
6. `Trace Deal Damage` mit der `LocalActors`-Liste (siehe 1.1). Die lila Interface-Knoten erscheinen erst, wenn die BPI-Funktion einen Output hat (Quelle `1138373050509828126`).
7. Loot: `DT_LootTables`-Zeile `Wolf_Loot`. Für Ash wird das zu `BP_AshCarcass` (Paket 5).
8. **Größe:** die Check-Distanz im Melee-Behavior-Tree anpassen. **Ragdoll:** Physics Asset im BP setzen und den Knochennamen aus dem Skelett kopieren, nicht abtippen. Quelle: `1371518929498935448`.
9. Bekannte Schwächen:
   - Das Tier wechselt vom Rennen ins Gehen, dann ist das Ausweichen zu leicht.
   - Kleine Tiere sind schwer zu treffen (Hitbox).
   - Stunlock (Abklingzeit, siehe 1.3).

### 1.7 Tod, Grab, Wiederbeleben (7e)

- **Grab-Marker:** Im `BP_PlayerController` beim Tod ein Server-Event `SpawnDeathMark` → `SpawnActor BP_Mark` an der Pawn-Position. Werte: Owner = self, „Always spawn“, Höhe ~300 (bei 100 gab es Fehler), Lebensdauer 3600 s, auf der Weltkarte anzeigen. Funktioniert auf Client und Server. Quelle: `sRPJCkrTJlg`.
- **Leiche als Loot-Container** statt fallendem Beutel. Oder nach dem Despawn der Leiche ein Beutel-Mesh setzen, damit der Loot nicht verschwindet. Fallen in V5:
  - `Make Death Loot` gibt es nicht mehr, die Logik liegt in `BP_Character_Base` (`SpawnDeathLoot`).
  - Open Container muss über **BPI Player** laufen, nicht über BPI HUD, sonst ist das Ergebnis bei Mitspielern „not valid“.

  Quelle: `1191317414336536586`.
- **Offen in V5:** Rucksack-Plätze aktualisieren sich nach dem Tod nicht (`1546517355683774464`, ohne Text). Unser Tod-Override muss das **im Koop testen**.
- Respawn-Punkte: mindestens 2 in der Karte (siehe 4.1). Respawn am Bett: `BPI_RespawnPoint` (siehe esrpg-intern §7).

### 1.8 Lock-on, Kamera, Ich-Sicht

- ESRPG hat **kein Lock-on**. Es gibt keine Community-Lösung, unser `AC_AshLockOn` ist Eigenbau.
- **Freie Kamera / Charakter-Rotation entkoppeln:** replizierte Variablen in `BP_PlayerManagerComponent`/`BP_Character_Player`. Quelle: `1406938121425387540` (nur Bilder). Das hilft für „Figur dreht zum Ziel“.
- **True FPV, repliziert:** Kamera am Kopfknochen, Umschalten über PlayerController → PlayerManagerComponent → Server, repliziertes Bool. Quellen: `1407010084198027284`, Video `ye2U72adsZI`. Ist bei uns schon gebaut. Daraus übernehmen: **die Ansicht im Spielstand speichern** (Stufe 2 im Thread).
- **Geräusche aus Sicht der Figur:** den Audio-Listener auf den Charakter setzen statt auf die Kamera. Quelle: `1436222137953157170`. Das ist interessant für den Wechsel zwischen Ich- und Schulter-Sicht.
- Die FP-Serie von Dead End Interactive (separate FP-Arme) passt **nicht** zu unserem True First Person: `j-dlRSd9P0s`, `3XVWTFJTNrw`, `IqEy8Ia-mU4`, `aunzs2aJOO0`, `OSwKKfbdXTk`, `8cT9DU7dW4E`, `zAGccjdT3QY`.

### 1.9 Später: Schild, Beidhändigkeit, Magie, Wurfwaffen (P1, nicht im Slice)

- **Schild und Beidhändigkeit:** neue Haltung DualWield, Tags `Shield`/`Secondary`, zweites Mesh an `hand_l_shield`/`hand_l_sword`. In V2.5+ heißt das `UsableItemActorDual` + `UpdateUsableItemDual`. Beim Wechsel den Dual-Actor zerstören und die Attribute addieren. `IsUsingShield`/`IsDualWielding` gehen ans ABP. Quellen: `wbyGmHVrECo`, `cBj10aRrMZE`.
- **Schild-Mesh vom Hersteller:** Der Drive-Ordner von Easy Systems enthält „Shield (Mesh & Icon)“. Quelle: `drive.google.com/drive/folders/17ctx1HLsSRaj7FnlYve87ujo85dsXfvh`. Ein **lizenzsauberer Kandidat** für P1; vor der Nutzung im Lager die Lizenz notieren.
- **Zauber:** `DT_Abilities` → `DT_Item_Abilities` (Ability + Usable-Handle) → `BP_Projectile_X`. Fehlerbilder:
  - Das Projektil platzt sofort, weil es mit dem Spieler kollidiert oder Speed 0 hat.
  - `ItemUsed` steht zu früh in der Animation.

  Quellen: `1177405027497824341` (Video `eSoJ7JGIxBg`), `1134576917480222852`. Projektil zum Ziel: Look-At-Rotation (Quelle `1197581989977538683`).
- **Wurfwaffen:** `BP_Projectile_Item_Metal` duplizieren, dann Zeilen in `DT_Projectiles`, `DT_Abilities`, `DT_UsableItems` und `DT_Items` anlegen. Quelle: `1446965602819510375`. Bug: Die Wurfklinge wirft beim Client nicht (`1463736166787580015`), deshalb im Koop testen.
- **Bogen:** Pfeile verschwinden nach einer Zeit (Kind von BP_Item mit Delay + Destroy). Quelle: `5pP0zTMNHpA`. Bogen tauschen braucht das Skelett und eine Animation für dieses Skelett. Quelle: `1200485674114101299`.

---

## 2. Koop, Netzwerk, Steam und bekannte V5-Fehler

- **Steam für 5.6/5.7 (für 5.8 übernehmen):**
  1. AdvancedSessions in den Plugins-Ordner, Engine-Plugin SteamSockets einschalten.
  2. `DefaultEngine.ini`: NetDriverDefinitions → SteamSocketsNetDriver, `[OnlineSubsystemSteam]` mit AppId 480.
  3. **Eine C++-Klasse anlegen**, damit die Plugins gebaut und gepackt werden; in Build.cs `OnlineSubsystemSteam` eintragen.
  4. Die drei Create-Session-Knoten durch ein Makro ersetzen.

  Offene Probleme: Einladen geht nicht, und der Beitritt landet im Hauptmenü. Quelle: `1448546244812083321`. Ältere Quellen: `Edw5yOM5B30`, `zHubbyZSyn4`. Overlay im Export: `steam_appid.txt` neben die Binaries legen, Client als Shipping packen. Quelle: `Bdw2e13Xqu8`.
- **Interaktion nur beim Client** (UI öffnen statt Server-Aktion): `BPI_InteractionObject` mit `RunOnClient` + Event „Run on owning Client“. Das Demo-Beispiel ist ausgerechnet ein Duplikat von `BP_Building_Totem`, also **genau unser Weg für die Flagge**. Quelle: `1427108887445770271`.
- **Koop-Fallen aus Threads:**
  - Leerflasche nach dem Trinken: die Inventar-Referenz durchreichen, sonst bekommt immer der Host das Item. Quelle: `1067957655924117525`.
  - Kisten des Hosts zeigen beim Client entnommene Items als Geister. Quelle: `1295776499579752499`.
  - Item-Duplizierung per Drag&Drop: im OnDrop den alten Slot prüfen (Fix blueprintue `4ye6vihm`). Quelle: `1354313697304248362`.
  - Skill-Fortschritt von Clients wird nur gespeichert, wenn der Server speichert. Quelle: `1279554731454365727`.
  - Der Begleiter verteidigt erst nach Speichern und Laden. Quelle: `1241901255467601970`.
  - Gefällte Foliage-Bäume verschwinden auf Clients nicht (OnRep). Quelle: `1412158618211586219`, **wichtig für den Wald im Tal**.
  - Lagerfeuer-Timer laufen nach dem Laden doppelt. Fix in `LoadData_BPI`/`GenerationTick` von `BP_FuelGeneratorComponent`. Quelle: `1354937918933700626`.
- **Version 5.6+:**
  - Animationsfehler im Mehrspieler; Fix-Dateien gibt es von TonHamks, und 5.7.1 soll das Problem lösen. Nebenwirkung: Werkzeug löst doppelt aus. Quelle: `1428347173069787137`.
  - Die Karte lädt nicht (OnShow-Animation im Ladebildschirm; Fix angepinnt). Quelle: `1385287123552174183`.
  - NPC-Interaktion funktioniert nicht (vor dem offiziellen Update). Quelle: `1397978700397674579`.
  - Schwarze Landschaft ab 5.5. Quelle: `1361365821078638792`.
- **Weitere V5-Fehler, die wir kennen sollten:**
  - Halten der Maustaste friert die Haupt-Aktion ein. Quelle: `1434861399112421537` (Video `6hsyWduWWbo`).
  - Erneuter Angriffsklick vor Animationsende beim Client. Quelle: `1462700591246741525`.
  - Ausrüstung tauschen: `QuickActionContainerSlot_Server`. Quelle: `1302826384422600744`.
  - Nachladen mit leeren Händen. Quelle: `1243641113584341222`.
  - Interaktions-Bug, gelöst über eine Variable in `SelectedItemChanged`. Quelle: `1366878905293738076`.
  - Die Figur stirbt im Hauptmenü: Flag „preview“ setzen. Quelle: `1510720042218553514`.
  - Das Aufnahme-Icon bleibt stehen (5.7, ungelöst). Quelle: `1483093284330147932`.
  - Das Hammer-Symbol am Icon bedeutet: Haltbarkeit aufgebraucht. Quelle: `1541666544248029255`.
- **Ohne Lösung im Text** (nur Bilder oder 0 Nachrichten), zur Kenntnis:
  - Tastenbelegung wird nicht gespeichert. Quelle: `1511142517490454600`.
  - Gewicht. Quelle: `1188878345660809276`.
  - Inventargröße 5.4. Quelle: `1277715071790874748`.
  - Journal-Notiz entfernen. Quelle: `1277731120305143830`.
  - `DT_UsableItems` wird in der ItemsLibrary nicht benutzt. Quelle: `1366023180178817135`.
  - OnItemAdded bei Drag&Drop. Quelle: `1358530369326026792`.
  - Speicherort ändern geht nur mit Engine-Quellcode. Quelle: `1204215804288303164`.

## 3. Speichern und World Partition

- Das ESRPG-Standardspeichern unterstützt **World Partition nicht sauber**. Die Community nutzt Easy Multi Save oder World Partition Save (`BP_EMS_GameSave_session` ersetzt `BP_GameSave_session`). Quellen: `1403790186202009741`, `1546153288964120687` (vier technische Fragen, unbeantwortet). **Das betrifft L_AshValley direkt**: Speichern und Laden über Zellgrenzen früh testen (Paket 8).

## 4. Welt und Karte

### 4.1 Eigene Karte einrichten

- **Checkliste aus `bV8HjBMehf8`:**
  - Aus Demo_Multiplayer übernehmen: mindestens 2 Respawn-Punkte, den Level Updater und die Manager.
  - GameMode `BP_GameMode_Game`.
  - Ein Physics Volume (Water) pro Gewässer, so hoch, dass der Kopf über Wasser bleibt, plus ein Unterwasser-Postprocess.
- **Start-Map:** In `BP_GameInstance` die Variablen `SingleplayerStartLevel` / `MultiplayerStartLevel` / `MainMenuLevel` setzen. Quelle: `PQMN_w1yp1k`. Mit P6 abstimmen, falls hier noch Demo-Namen stehen.
- **Karte und Minikarte** erscheinen nur innerhalb von `BP_MapSelectionVolume`. Sie lassen sich verschachteln (Höhle ohne Karte). Marker gehen über `BP_Mark`. Quelle: `GUmaki7LewQ`.
- **GPS/Höhe:** aus der Landschaftsauflösung berechnen, Kapselhöhe abziehen. Quelle: `1498803565840437359`.
- Die Demo-Höhenkarte (`drive.google.com/file/d/1QFfFV6h5XBv5Y9iHyPwH5aGqBEo1-Jkw/view`) und freie Heightmaps (`1225200421530767522`) brauchen wir nicht, wir haben ein eigenes Tal.

### 4.2 Bäume, Steine, Wasser

- **Bäume** werden nur fällbar, wenn sie **über ESRPG-Foliage-Typen gemalt** sind. Pro Art drei Assets duplizieren: Baum-BP, Foliage Type, Instanced Component. Quellen: `vDPr_y2VSDY`, `fZWMX1Jv-bM`. Achtung Client-Bug `1412158618211586219` (siehe Abschnitt 2).
- **Steine und Erze** funktionieren genauso: `BP_InstancedComponent_Mine_Base` mit `MineClass`. Beim ersten Treffer ersetzt ein echter Actor die Instanz. Quelle: `PWPkgD9SDF0`.
- **Trinken am Fluss:** Der Wasser-BP bekommt `BPI_InteractionObject` mit `TryInteract` → Durst +X. Die Wasserfläche braucht die Kollision **Visibility = Block**. Quelle: `eGfvr66mA6Q`.
- **Unreal Water Plugin:** Kollisionsprofil anlegen, Ocean als `BP_Unreal_WaterPlane`, Sockets für „Kopf unter Wasser“ (Sauerstoff). Den Bereich über Ocean Extents ändern, nicht über Skalieren. Quelle: `1448964319214829648`. Oceanology als Alternative: `fHeYB0pKSSw`, `ePgcCGywG3Y` (nicht gekauft).

## 5. Bauen und Land-Claim (Flagge)

- **Neues Bauobjekt** (zum Beispiel Flagge): Kind von `BP_BuildingObject_Base` (FloorChecker, BuildCollision) plus eine Zeile in `DT_BuildingObjects`. Dort stehen Handle, Class, Icon, Mesh, `MaxDurability`, `CanBeDamaged`, Reparatur. Dazu ein Item in `DT_Items`. Quelle: `hF8kjIWTpwE`.
- **Baumenü:** `DT_BuildingLists` legt fest, welche Objekte ein Bauplan-Item anbietet (Building List Handle). Eigene Liste „Lager-Grundausstattung“ mit Flagge, Bettrolle und Lagerfeuer. Quelle: `r8xt-3Gui8o`.
- **Neue Bauteil-Formen** (Snap-Sockets, `Get Snap Position`, `Check Build Collisions`) sind aufwändig. Neue Optik derselben Form braucht nur Tabelle und Mesh. Quelle: `YOo4mcmNbx8`. Snap-Erweiterungen von Geeky Gek (P1, Hanglage): `jPM9GATJwqM`, `1GvL6XlFijQ`, `6R4-29uRooE`, `hx6sun-pvfM`, `4CzQyx2AqLM`, `977628373742415892`.
- **Deko aus mehreren Meshes:** bei großen Objekten mehrere Boden-Prüfpunkte, sonst sinkt das Objekt am Hang ein. Quelle: `zf-cbO4w7q8`.
- **Brennstoffe:** neuer Brennstoff in 8 Schritten (Enum, ItemsLibrary, Brenndauer, Tag, Item, Ofen, Container-Restriction, Tooltip). Quelle: `1411294439766360155`.
- Das EBS-Konzept steht separat in [easy-building-system-v10.md](easy-building-system-v10.md).

## 6. Quests und Dialoge

- **Ablauf:** Eine Quest ist ein Kind von `BP_Quest_Base` (QuestID = NoteID). Sie hat die Events `StartQuestStage` / `InitQuestStage` / `CompleteQuestStage`, jeweils **mit Parent-Aufruf**. Task-Komponenten: Building, ConsumeItem, CutTree, GameTags, ItemRequired, KillCharacters, PlayerTags, Crafting, DestructMine, TimeRemaining.
  - **`MainTask` vergessen = die Stage endet nie.**

  Quellen: `OAxrWaGaZaQ`, `1422852523068227624` (Yuki, mit den Videos `3sjL-3jA2kU`, `xtbCOW62_KI`, `6in6s3Tcg6g`, `A604IDz49Gw`).
- **Automatischer Start** im Level-Blueprint: `UpdatePlayerTags` → Gameplay Tag Query → `DoOnce` → `StartQuest_BPI`. Das läuft nur auf dem Server. Quellen: `jF4qPiM74zw`, `OAxrWaGaZaQ`.
- **„Erreiche Ort X“** geht über `BP_InterestPoint_Sphere` (Radius, Point Tag, Player Tag Query). Betreten setzt einen Tag, und die Quest geht weiter. Quelle: `DpdvsWbOgio`.
- **Quest-Items entfernen:** `Remove Required Item BPI`. Quellen: `1499381387319574639`, `1513236346490323035`.
- **Dialog-Diagramme** (Bedingungen und Events) auf Whimsical: `whimsical.com/esrpg-quest-dialogue-system-diagrams-6rn1ZFened8gyCo4CxuMN9`. Gut als Referenz, wenn wir Händler und Questgeber bauen.
- **NPC rekrutieren** bzw. Identität tauschen (Dialogoption + Event + Fraktion): `1413527762668486787`, `1409123561611853864`. Ziel-System: `1529020298857414676` (nur Frage).

## 7. Items, Crafting, Fähigkeiten, Ausrüstung

- **Items:** `DT_Items` basiert auf `STR_ItemInstance`. Felder:
  - Drop- und Usable-Mesh, Kleidungs-Meshes pro Charakter-Index
  - Tags, Attribute, Verfall, Gewicht, Ability

  Quelle: `9toAfr75xN8`. Kleidung (P1): Drop-Mesh immer mit **einfacher Box-Kollision**, nicht mit Complex as Simple. Quellen: `kZLQGw4nydA`, `l8XHQhhu_Hk`. Achtung, `LFnDljqNgSA` sagt für Rucksäcke das Gegenteil (Complex as Simple, sonst nicht aufhebbar). Im Zweifel beides testen.
- **Fähigkeiten:**
  - `BP_Ability_ChangeState` für Heilen, Essen, Trinken, auch über Zeit
  - `BP_Ability_AddBlueprint` zum Lernen von Bauplänen
  - `BP_Ability_AddExperience`

  Quelle: `VuRNn_Ma7sc`. Buff-Essen: `DT_StatusEffects` → `DT_Abilities` → `DT_Items`. Quelle: `1413441305496780953`. Skill-Abklingzeit in `DT_Abilities`, HUD-Anzeige clientseitig. Quelle: `1059865709687091311`. Attribute zurücksetzen: `1411765082085527632`. Skills und Zauber-UI: `1134576917480222852`.
- **Crafting:** `DT_CraftingLists` (Charakter, Werkbank, Lagerfeuer, Ofen) → IDs aus `DT_Blueprints` (Ergebnis, Zutaten, Zeit, XP). Quelle: `IodqydzOqH4`.
- **Item beim Verbrauch** zurückgeben (leere Flasche): `CheckConsumeForAddItem` mit „< 1“-Prüfung. Quellen: `1067957655924117525`, `1407302178485567588`.
- **Ausrüstung:**
  - Mehrteilige Rüstung über eigene Struktur + Handle + RepNotify-Meshes. Quelle: `1424834340445093958`.
  - Nur für bestimmte Charaktere tragbar: `UsablePlayers`-Tag-Container. Quelle: `1454070131444551732`.
  - Charakter-Vorschau im Ausrüstungs-UI (Koop-Bugs). Quelle: `1386044332385108094`.
- **Komfort:**
  - Automatisch aufheben (lieber über den Interaktions-Trace). Quelle: `1436612998784614471`.
  - Nur das anvisierte Objekt hervorheben (`Update Target Actor`). Quelle: `1121676688607162489`.
  - Hotbar per Mausrad. Quelle: `1037751407979278336`.
  - Hotbar zur Laufzeit vergrößern. Quelle: `1399674880047448125`.
  - Seltenheits-Rahmen. Quelle: `1245844934318100562`.
  - Drop-Effekt nach Seltenheit (repliziert). Quelle: `1245799871638667355`.
- **Icons:** Icon Maker 2.0 von GeekyGek ist kostenlos und rendert Item-Icons im Editor. In 5.2.1 wurde ein Absturz beim Speichern gemeldet. Quelle: `1121193703881576538`. **Kandidat für unsere Icon-Lücke.**
- **Ducken** in 8 Schritten: `1134147326559141999`.

## 8. Charakter, Retarget, Animation

- **Jess ersetzen** (Spieler und NPC):
  - Spieler und NPCs teilen sich **eine** `DT_Animations_Player`. Vorher duplizieren (Original → `DT_Animations_NPC`).
  - Per CSV-Suchen/Ersetzen umstellen.
  - Sockets am neuen Skelett nachziehen.
  - Modulare Teile per Leader Pose Component anhängen.

  Quelle: `1451585980040741047`. Für Ash haben wir das schon gelöst; die Regel „eine gemeinsame Tabelle“ ist trotzdem wichtig für die Banditen.
- **Skalierungsfehler nach dem ABP-Retarget** (Riesenkopf): Property Matrix. Quelle: `1253803740079587400`.
- **Anpassung im Charakter-Editor** (Body Type als Beispiel): Index → RepNotify → Mesh setzen, dazu das Feld in der Save-Struktur und `UI_MainMenu`. Quelle: `B1m1zgtV9Zo`. Für MH_Ash_M/W übernehmen.
- **Charakter-Klassen:** Corsair, Captain usw. sind Kinder von `BP_Character_Player`. Haare verschwinden auf Distanz, Abhilfe: Bounds Scale 3. Quellen: `VlWrzmjmAjA`, `COpJd5nhsTE`. Modulare Charaktere: `deFjDkafabU`.
- **Fremde Lokomotion bricht ESRPG-Kopplungen** (Schritte, Ausdauer, Blick): Fluid Motion (`1431654046024073287`), GASP-Mover-Pawn (`1471612809199616151`, `1460290789731995648`). Unsere Entscheidung „GASP nicht über Pawn-Umbau“ ist damit bestätigt.
- **Ältere Retarget-Wege** (UE4, Synty, Fantasy Knights, Mannequin-Packs aus dem Discord) sind für uns überholt, weil wir den IK Retargeter auf MetaHuman nutzen:
  - `i52cxuRbIfw`, `eP_oe8YH_7A`, `1163515686023344208`, `1343323238746296390`, `1421780418042003516`
  - `bit.ly/2OnAMyW` (→ YouTube `IIRZ9otmBx8`, UE4-Mannequin)
  - `drive.google.com/drive/folders/1kZ4hz06jE6TKomvlzNW_FtJPioTSIT9h` (UE4 Only)
  - `3lYGZ4pTOgY` (Sockets, V1)
  - `6Fco2ktdDe0` ist relevant für die Socket-Nacharbeit bei Fantasy-Characters-Banditen.

## 9. Nach dem Slice (Bewegung, Systeme, Plugins)

- **Klettern, Vault, Gleiten:**
  - The-Artisan-Reihe: `uUEW3YrHvHE`, `rxeWa7PVePU`, `0dOpPQ00eQA`, `MuOLjpTfpqg`, `D3v2G76RroI`
  - Leitern/Klettern: `1448579133507633186`, `1464458849762410769`
  - Custom Movement: `lcnZhkpMJmQ`
  - ALC/OWL: `phH0b1v4UGE`, `1467705661272887446`, `1465033308114260071`
  - ALC-Integration und Dateien: `1FGIYPjQXrw`, `jJ4AuzFBw-o`, `drive.google.com/file/d/1ko5B0i0XeHfcv5GUPJiMqY3Wl4xWeRMP/view`
  - Fliegen: `9JEGQejthk0`
- **Schleichen / Takedown:** `1406900422194757705`
- **Teleport / Dungeon:** `gtiH9Qogy-g`
- **Eigenes HUD:** `uC0VcEq_Iq4`
- **Tier-KI-Kit:** `idTZgt6_dU4`
- **Menschenmengen in Siedlungen:** `jRlexS-mC0o`
- **Nicht für uns** (Plugins nicht gekauft oder anderes Weltmodell):
  - RPG Indicator: `1396163940467081339`
  - Advanced Vehicle System: `1451140383970037824`
  - ESRPG + ETDT mergen: `1428217159300943962`
  - Ultra Dynamic Weather: `27Zd0d3006Y`
  - World Composition: `IUpqnjut-AA`
  - WorldScape: `xp44zQzUpDY`
  - Voxel Plugin: `docs.voxelplugin.com/1.2/`
  - Temperatur-Komponente (bei uns selbst gebaut): `jNAIdfcNhLE`
  - Projekt-Thumbnail: `1231260139181445160`

---

## 10. Konkrete Aufgaben für Ash aus dieser Auswertung

| # | Was | Wann | Quelle |
|---|-----|------|--------|
| 1 | Treffer-Reaktion der **Gegner** mit Abklingzeit (gegen Stunlock) | 7b/7d | `1371518929498935448`, `mjbfJkEDqvQ` |
| 2 | Eigene Notifies, die Werte ändern, nur mit Autorität ausführen | 7a–7e | `1278516253023277220` |
| 3 | Kind-BPs: Init-Logik in BeginPlay statt im Override `Character Init` (5.6+-Bug) | 7b | `1437383141848256554` |
| 4 | Construction Script der Undead-Basis im Gegner-Kind überschreiben | 7b/7d | `1205306606548418580` |
| 5 | KI-Zielfehler: `BT_Sub_Dynamic_Combat`-Fix aus dem Discord übernehmen, falls er auftritt | 7b | `1257607300047310848` |
| 6 | Bogenschützen-KI als Eigenbau einplanen (keine Community-Lösung) | 7b | `1252587692454051900` |
| 7 | Grab-Marker über `BP_Mark` (Server-Event im Controller) | 7e | `sRPJCkrTJlg` |
| 8 | Tod-Loot: Open Container über BPI Player; Rucksack-Plätze nach dem Tod im Koop prüfen | 7e | `1191317414336536586`, `1546517355683774464` |
| 9 | Ausweich-Sperren (Schwimmen, Fallen, Übergewicht) in `AC_AshDodge` gegenprüfen | 7f | `pmJIRqKzI_U` |
| 10 | Aim Offset Oberkörper im Nahkampf (spine) als günstige Verbesserung | nach 7f | `CKWwUwU1r54` |
| 11 | Flagge: `RunOnClient`-Interaktion + eigene Bauliste | Flagge | `1427108887445770271`, `r8xt-3Gui8o` |
| 12 | Wald/Steine über ESRPG-Foliage-Typen; Client-Fällbug im Koop testen | Karte (P6) | `vDPr_y2VSDY`, `1412158618211586219` |
| 13 | Speichern über World-Partition-Zellen früh testen (ESRPG-Speichern ist nicht WP-fest) | Paket 8 | `1403790186202009741` |
| 14 | Steam: C++-Klasse + SteamSockets-ini nach Thread | Woche 11 | `1448546244812083321` |
| 15 | Icon Maker 2.0 für fehlende Item-Icons ausprobieren | bei Bedarf | `1121193703881576538` |

## Anhang: alle Quellen mit Status

Die vollständige Liste (124 Quellen + 64 Zusatzfunde) mit Status und Kurznotiz steht unten. Sie wird aus der Arbeitsliste erzeugt.

### A. Discord-Index-Threads (40)

| Thread-ID | Titel | Status | Kurz |
|---|---|---|---|
| `1451585980040741047` | Retarget to UE5 skeleton Undead and Player | gelesen | Schritte: Mesh + AnimGraph setzen, alle Animationsreferenzen ersetzen; vorher Backup von BP_Character_Player; DT_Animations_Player duplizieren → Original wird … |
| `1253803740079587400` | Fix For Scaling Issues After Retargeting | gelesen | Riesenkopf/kurze Beine nach ABP-Retarget in 5.4: Lösung über Property Matrix (Retarget-Einstellungen mit Original-Sequenzen vergleichen) oder in 5.3 retargeten… |
| `1431654046024073287` | Retarget for Fluid Motion | gelesen | AnimGraph von ABP_UEFN in ABP_FluidMotion zusammenführen, Komponente+Interface in BP_Character_Player, Sprint/Strafe/Aim-Events. Nutzer melden Folgefehler: kei… |
| `1421780418042003516` | Merge two skeleton meshes into one UE 5.5 | gelesen | Zwei Skeletal-Mesh-Teile → Static Mesh konvertieren, im Editor mergen, neues Skeletal Mesh mit Basis-Skelett erstellen, „Transfer Weights“ vom Basis-Skelett, P… |
| `1407010084198027284` | True FPV, replicated and switchable | gelesen | Kamera am Kopf-Knochen mit Use Pawn Control Rotation, Umschalt-Input → BP_PlayerController → BP_PlayerManagerComponent → Server-Event, bool repliziert, damit d… |
| `1406938121425387540` | Free Cam, Camera Orbit, Unlock Character Rotation | gelesen | In BP_PlayerManagerComponent/BP_Character_Player Variablen repliziert setzen, um Charakter-Rotation von der Kamera zu entkoppeln (Freie Kamera/Orbit). Nur Bild… |
| `1411294439766360155` | Adding New Fuel | gelesen | Neuer Brennstoff in 8 Schritten: Enum erweitern, Fuel-Typ in BP_ItemsLibrary, Brenndauer im Fuel-Generator-Component, Gameplay-Tag in DT_GameplayTags_Items (z.… |
| `1067957655924117525` | Add item to player inventory on consumption | gelesen | Funktion CheckConsumeForAddItem (Input STR_Item_Data, im Aufruf lokale Var LocalItem) im BP_PlayerManagerComponent; „< 1“-Prüfung nicht vergessen, sonst entste… |
| `1191317414336536586` | Loot Enemies Without Loot Bags | gelesen | Leiche selbst als Loot-Container statt fallender Beutel; Variante: nach Despawn der Leiche Beutel-Mesh setzen, damit Loot nicht verschwindet. Stolperfallen V5:… |
| `1448546244812083321` | Steam Advanced Sessions UE5.6 and UE5.7 | gelesen | AdvancedSessions in Plugins-Ordner, Engine-Plugin SteamSockets an, DefaultEngine.ini: NetDriverDefinitions=ClearArray + SteamSocketsNetDriver, [OnlineSubsystem… |
| `1177405027497824341` | Making New Spell (Magic) With Custom Damage | gelesen | Video youtube eSoJ7JGIxBg. V5: Magie-Anims über BP_Character_Player > Settings > Anims > UseMagicAnims; eigener Schadenstyp im Projektil unter Init Projectile … |
| `1134576917480222852` | Skills & Magic UI Setup | gelesen | Zauber: DT_Abilities-Zeile → DT_Item_Abilities mit 2 Handles (Ability aus DT_Abilities, Usable aus DT_UsableItems z. B. Magic_Fireball = Haltung) → in UI_Spell… |
| `1448964319214829648` | Unreal Water Plugin UE5.5 | gelesen | Water-Plugin, Kollisionsprofil per Warnungs-Link anlegen, Water Body Ocean → als BP_Unreal_WaterPlane (Simulation Generates Hit Events), Funktion im BP_Charact… |
| `1371518929498935448` | New Animal Enemy V5 | gelesen | Ergänzung zum Video mjbfJkEDqvQ: Treffer-Reaktion mit Abklingzeit, damit man Gegner nicht dauerhaft „stunlocken“ kann (Variablen+Funktionen im Bild). Größe des… |
| `1163515686023344208` | Retargeting Jess To Synty | gelesen | IKRig für Quelle und Ziel, Ketten zuordnen, Retargeter, Anims + AnimBP ersetzen; ganzer Körper: modulare Teile verstecken, Mesh in das Parent (Jess-Halskette) … |
| `1343323238746296390` | Real-Time Retargeting (Jess → Synty) | gelesen | Laufzeit-Retarget-Knoten (5.5+): Kind-Mesh mit Retarget als neuen Leader im Construction Script setzen; modulare Teile hängen am Leader. Probleme bei Haaren/Bä… |
| `1448579133507633186` | Ladder and Climbing Movement | gelesen | Custom-Movement-Ordner migrieren, Linked Anim Graph retargeten und in ABP_Jess einbinden, Interface + Komponente in BP_Character_Player. Läuft zusammen mit Man… |
| `1406900422194757705` | Stealth Take Down | gelesen | Mixamo-Anims (Täter/Opfer) aufs Jess- und Undead-Skelett, Montage, Zeile in DT_Animations_Player; BPI_PlayerCharacter 2 Funktionen; Box-Kollision am Rücken von… |
| `1409123561611853864` | Swap Identities with a NPC | gelesen | BPI_Character-Funktion, BP_Character_Human Interface-Event, Dialogoption in DT_DialogueReplies_Stranger + Custom Event in BP_Dialogue_Stranger. Nebenbei: Hilfs… |
| `1451140383970037824` | Advanced Vehicle System | gelesen | Lange Schrittfolge zum Verschmelzen eines fremden Demo-Charakters/Controllers mit BP_PlayerController/BP_Character_Player. Muster nützlich: Funktionen kopieren… |
| `1396163940467081339` | RPG Indicator | teilweise | Thread lud 0 Textnachrichten (nur Medien); Plugin „RPG Indicator“ nicht gekauft → nicht weiter verfolgt. |
| `1100086966311194697` | Loot Container Respawn | gelesen | Pro Container wählbar: ShouldRespawn (bool), LootRespawnTime (float), RespawnTimer (Timer-Handle); „Check for respawn“ am Ende von BeginPlay und TryInteract. L… |
| `1436612998784614471` | Auto Pickup certain BP_Items | gelesen | Bool AutoPickup in STR_ItemInstance (erscheint in DT_Items), Kugel-Overlap im BP_Item → Get Player Container BPI → TryAddItem. Besser laut Antwort: über den vo… |
| `1407302178485567588` | Required Item On Equip with Item On Consume | gelesen | Neuer Tag in DT_GameplayTags_Items, Handles+Tags am Item in DT_Items, CheckConsumeForAddItem im BP_PlayerManagerComponent, Funktion im BP_Character_Player (nur… |
| `1413441305496780953` | Almost invincible food item | gelesen | Muster für Buff-Essen: DT_StatusEffects-Zeile → DT_Abilities-Zeile → neues Item in DT_Items. Zeigt die Kette Status-Effekt → Fähigkeit → Item. |
| `1411765082085527632` | Reset Attributes Skill Scroll | gelesen | Funktion in BPI Player + BP_PlayerManagerComponent, Events über Player Controller, neue BP_Ability als Duplikat; Code auf blueprintue.com verlinkt. |
| `1424834340445093958` | Modular Equipment Handle Config | gelesen | Eigene Struktur mit mehreren Meshes + Datentabelle; in DT_Items Handle pro Ausrüstungstyp (z. B. ModularBody) auf diese Tabelle; in BP_Character_Player „Equipm… |
| `1446965602819510375` | Throwable eggs | gelesen | Wurf-Item-Kette: BP_Projectile_Item_Metal duplizieren, Mesh setzen, PlayHitEffects überschreiben (Decal), DT_Projectiles-Zeile (Kopie Item_ThrowingBlade), DT_A… |
| `1245799871638667355` | Niagara Drop VFX by Item Rarity | gelesen | Funktion im Item setzt Niagara-Effekt je Seltenheit; Koop: Aufruf in repliziertem Event, sonst nur beim Server sichtbar. |
| `1413527762668486787` | Recruit Stranger into Team | gelesen | BPI_Character 2 Funktionen, E_Faction um Teams erweitern, DT_Relationships Einträge, Dialogoption in DT_DialogueReplies_Stranger + Custom Event in BP_Dialogue_… |
| `1436222137953157170` | Character-Based Sound Positioning | gelesen | Audio-Listener auf Position/Rotation des Charakters statt der Kamera setzen (Mesh + Third-Person-Kamera als Bezug) – Geräusche klingen dann aus Sicht der Figur. |
| `1427108887445770271` | Client Side Interact | gelesen | BPI_InteractionObject-Funktion bekommt bool RunOnClient; BP_InteractionComponent ruft Interface auf + Custom Event „Run on owning Client“. Demo: BP_Building_To… |
| `1386044332385108094` | Equipment Tab with Character Model | gelesen | Charakter-Vorschau im Ausrüstungs-UI; Koop-Bugs: Clients sehen Server-Figur, Waffe nur beim Server, nachts dunkel. Mehrere Clients auf einem PC verfälschen den… |
| `1245844934318100562` | Item Rarity UI | gelesen | UI_ItemSlot: Funktion Update Frame (Select nach Seltenheit → Set Brush from Texture), Aufruf in Update Item Data, zusätzlich in Set Selected für die Hotbar. |
| `1399674880047448125` | Resize hotbar | gelesen | Hotbar-Größe zur Laufzeit; Fragen zu Ausrichtung der Icons, Lösung nur in Bildern. |
| `1231260139181445160` | Project Thumbnail | gelesen | PNG 192×192 in den Projektordner, Project Settings > Description > Project Thumbnail. |
| `1121193703881576538` | Icon Maker 2.0 | gelesen | Kostenloses Werkzeug für ESRPG-Nutzer, rendert Item-Icons im Editor; Absturz in 5.2.1 beim Speichern gemeldet (Texture-Compiler-Assertion). Download im Thread … |
| `1225200421530767522` | Heightmaps | gelesen | 8 ZIPs mit Heightmaps, frei von GeekyGek; Lizenz: „made by me, won't be using them“. |
| `1428217159300943962` | Merge ESRPG and ETDT | gelesen | Zwei Vorlagen zusammenführen: Gameplay-Tags mergen, Inputs mergen, Ordner kopieren, Projekteinstellungen zusammenführen, Neustart. |
| `977628373742415892` | Floating Structure Fix (Discord) | teilweise | Einzelne Bild-Nachricht „Part 3 – floating structure fix“ von GeekyGek im alten Kanal easy-survival-rpg-2 (2022, ESRPG 3.0); Teil der Snapping-Reihe, veraltet. |

### B. Videos (77)

| Video-ID | Titel | Status | Kurz |
|---|---|---|---|
| `GUmaki7LewQ` | How to work with maps | gelesen | Transkript gelesen (offiziell). Karte/Minikarte erscheinen nur in BP_MapSelectionVolume (Ordner MapRenderSystem): Größe, MapEnableInVolume, MinimapEnableInVolu… |
| `PQMN_w1yp1k` | How to change start multiplayer map | gelesen | Stumm, als Bilder gelesen (3 Bilder). Start-Map für Multiplayer ändern: BP_GameInstance → Variablen unter Settings: SettingsGameSaveSlot, SingleplayerStartLeve… |
| `bV8HjBMehf8` | Creating Your Own Map | gelesen | Transkript gelesen (Anfang/Mitte/Ende). Eigene Karte mit ESRPG: aus Demo_Multiplayer Respawn-Punkte (mind. 2), Level Updater (für Quests) und weitere Manager k… |
| `i52cxuRbIfw` | How to retarget in UE4 | teilweise | Teilweise (stumm, nur Titel). Oleg Rostokin (ESRPG-Autor): Animationen vom UE4-Mannequin auf das ESRPG-Skelett retargeten (UE4-Retarget-Manager). Für Ash überh… |
| `aRb1utOenqI` | Retargeting Animations to UE5 in ESRPG (Synty + Additive Fixes) | gelesen | Transkript gelesen (Anfang, Mitte, Ende von 24 000 Zeichen). Retarget Jess → UE5-Manny/Synty: IKRigs + Retargeter, Animationen mit Suffix (_Retargeted) exporti… |
| `deFjDkafabU` | How to set up modular character | teilweise | Teilweise: Untertitel bestehen nur aus [Music] (stummes Video). Inhalt laut Titel/Beschreibung: modularen Charakter (Stylized Modular Character) in ESRPG einri… |
| `9toAfr75xN8` | How to work with items | gelesen | Transkript gelesen (offiziell, alt aber gültig). BP_Item (Blueprints/InteractionObjects/Items) in die Welt ziehen, RowName aus DT_Items wählen; Stack, Haltbark… |
| `VuRNn_Ma7sc` | How to work with item abilities | gelesen | Transkript gelesen (offiziell). Abilities in Blueprints/Abilities: BP_Ability_Base (Basis, Funktion Use überschreiben, Instigator = Benutzer, am Ende Destroy),… |
| `fZWMX1Jv-bM` | How to add a new tree | teilweise | Teilweise: Untertitel nur [Music] (stumm, 2 Min.). Siehe Standbild-Auswertung unten, falls ergänzt; Prinzip laut Community-Video vDPr_y2VSDY (Bäume einrichten). |
| `PWPkgD9SDF0` | How to create mine instance | gelesen | Stumm, als Bilder gelesen (3 Bilder). Abbaubare Steine/Erze als Instanzen (wie Bäume): BP_InstancedComponent_Mine_Base (Instanced Static Mesh Component) mit Va… |
| `vDPr_y2VSDY` | Environment Setup: Trees | gelesen | Transkript gelesen (Anfang/Mitte/Ende). Eigene fällbare Bäume: pro Baumart drei Assets duplizieren: Baum-BP (InteractionObjects/Trees, z. B. Palm Tree 1), Foli… |
| `eGfvr66mA6Q` | Drinking Zone Setup | gelesen | Transkript gelesen. Trinken am Wasser: Wasser-BP (Water Plane) bekommt Interface BPI_InteractionObject; Event TryInteract_BPI → Controller → Pawn gültig → Durs… |
| `jNAIdfcNhLE` | Temperature Component Integration | teilweise | Teilweise: Untertitel laut YouTube vorhanden, das Transkript-Panel lieferte aber zweimal 0 Segmente; nur Titel/Beschreibung ausgewertet (Integration einer Mark… |
| `elPo7i5c-M8` | How to add new stance/moveset | gelesen | Stumm, als Bilder gelesen (alle 1,5–4 min). ESRPG V2.5/V3, Beispiel neue Haltung "LightCrossbow". Schritte: (1) DT_GameplayTags neuer Tag EasyRPG.Items.Stance.… |
| `pmJIRqKzI_U` | Multiplayer Dodge & Roll Setup | gelesen | Transkript gelesen. ESRPG V2: Dodge-Roll repliziert. Input-Action DodgeRoll (L-Ctrl). BPI_Character Funktion SetShouldDodgeRoll_BPI (Kategorie State, bool) → C… |
| `7VgSo5dXcjo` | How to add a new enemy | gelesen | Stumm, als Bilder gelesen (alle ~2,5 min). ESRPG V2.5, neuer humanoider Gegner mit Schwert: (1) BP_Character_Undead/Base duplizieren → BP_Character_NewEnemy, M… |
| `q9d4uY5feFg` | How to add new animal enemy | gelesen | Stumm, als Bilder gelesen (~5 min Abstand). ESRPG V3, Beispiel WOLF (Tierfreunde-Asset, z. B. "Animal Variety Pack"-Wolf): (1) DT_Factions: neue Zeile Wolf mit… |
| `mjbfJkEDqvQ` | Creating a New Animal Enemy in ESRPG V5 (UE5) | gelesen | Transkript gelesen (25 000 Zeichen, vollständig). V5/UE5.5 Tier-Gegner (Keiler): BP_Character_Undead (Blueprints/Characters/Base) duplizieren, Mesh-Teile Weapo… |
| `sRPJCkrTJlg` | Death Loot Marker Setup | gelesen | Transkript gelesen. Todes-Markierung: im BP_PlayerController beim Player-Death-Event Custom Event SpawnDeathMark (Run on Server, reliable) → SpawnActor BP_Mark… |
| `hF8kjIWTpwE` | How to add new building object | gelesen | Stumm, als Bilder gelesen (3 Bilder). Neues Bau-Objekt (Beispiel Kanone): (1) BP_Building_Cannon als Kind von BP_BuildingObject_Base (Komponenten Mesh, FloorCh… |
| `YOo4mcmNbx8` | How to add new modular building object | gelesen | Stumm (Musik), als Bilder gelesen (5 Bilder). Modulares Bauteil (Beispiel Iso-/Dreiecks-Fundament, Rampe): (1) DT_BuildingObjects neue Zeile Building_Modular_S… |
| `r8xt-3Gui8o` | How to change building menu list | gelesen | Stumm, als Bilder gelesen (4 Bilder). Baumenü-Liste ändern: DT_BuildingLists (STR_BuildingList) – Zeile z. B. BuildingList_Default mit BuildingListHandle und A… |
| `Edw5yOM5B30` | How to setup Advanced Session Plugin | teilweise | Teilweise: stummes Video (automatische Untertitel sind Hindi-Fehlerkennung von Musik). Laut Titel Einrichtung des Advanced-Sessions-Plugins (ESRPG V3/4-Zeit). … |
| `Bdw2e13Xqu8` | Fixing Steamworks Overlay on Export | gelesen | Transkript gelesen (Auszüge). Steam-Overlay im Export: Advanced-Sessions-Knoten in GameInstance/Hauptmenü (CreateAdvancedSession, Server-Name exakt gleiche Sch… |
| `zHubbyZSyn4` | Steam Dedicated Server Setup | gelesen | Transkript gelesen (Auszüge, UE4.25-Zeit). Dedicated Server mit Steam: Engine aus Quellcode bauen (Visual Studio, GitHub-Zugang über Epic-Konto), Steamworks-SD… |
| `OAxrWaGaZaQ` | Quest system – Main | gelesen | Transkript gelesen (offiziell, wichtig für Prolog-Quest). Quest = Kind von BP_Quest_Base: QuestID (= NoteID im Journal, eindeutig), DefaultQuestStage, Start/Co… |
| `jF4qPiM74zw` | Level Updater | gelesen | Stumm, als Bilder gelesen (3 Bilder). Level-Blueprint als Quest-Steuerung ("Level Updater"): Event BeginPlay → Set Current Level Name (Level Name z. B. Demo_Mu… |
| `DpdvsWbOgio` | Points and Tags | gelesen | Stumm, als Bilder gelesen (3 Bilder). Quest-Punkte und Tags: Ordner Blueprints/Misc/QuestSystem mit BP_InterestPoint_Base, BP_InterestPoint_Sphere, BP_LevelUpd… |
| `B1m1zgtV9Zo` | How to add new character customization | gelesen | Stumm, als Bilder gelesen (4 Bilder). Neue Anpassungs-Option (Beispiel Body Type): (1) BP_Character_Player: replizierte Integer-Variable (z. B. BodyTypeIndex, … |
| `27Zd0d3006Y` | Ultra Dynamic Weather Integration | teilweise | Teilweise: Transkript-Panel lieferte 0 Segmente; laut Beschreibung veraltet (Dez. 2024: Knoten Dynamic_Landscape_Weather_Effects geändert, Fehler). Ultra Dynam… |
| `phH0b1v4UGE` | ESRPG + ALC + OWL (Glider & Climbing) | gelesen | Transkript gelesen (Auszüge, 22 000 Zeichen). ESRPG + ALC (Advanced Locomotion Component) + OWL (Open World Locomotion: Klettern, Gleiten, Vaulting) in UE5.5: … |
| `IodqydzOqH4` | Blueprints | gelesen | Transkript gelesen (offiziell; Titel 'blueprints' = Crafting-Baupläne). Crafting-Component am BP_Character_Player: CraftingListHandle (DT_CraftingLists), Craft… |
| `dOjjYW87jEI` | Particle to any weapon | gelesen | Stumm, als Bilder gelesen (4 Bilder). Partikel an Waffen/Werkzeug (Beispiel Fackel): (1) Item-Struktur STR_ItemData um Feld Particle (ParticleSystem) erweitern… |
| `1FGIYPjQXrw` | Advanced Locomotion Component – Integration | teilweise | Teilweise (stumm, nur Titel). CT Game: ESRPG v5 mit Advanced Locomotion Component (ALC) verbinden. Für Ash nicht geplant (wir bleiben bei ESRPG-Bewegung + Meta… |
| `9JEGQejthk0` | Universal Flight System – Integration | teilweise | Teilweise: Transkript-Panel lieferte 0 Segmente. Laut Titel/Beschreibung: Universal Flight System (Marktplatz, nicht gekauft) in ESRPG integrieren, Integration… |
| `jJ4AuzFBw-o` | ALC, Riding & Flight – Integration | teilweise | Teilweise (stumm, nur Titel). CT Game: ESRPG v5 + ALC + Reiten + Fliegen. Reiten wäre P2-Thema (Pferd); Serie zeigt, dass ALC und ESRPG v5 zusammen laufen. Für… |
| `COpJd5nhsTE` | Introduction to ESRPG | gelesen | Transkript gelesen (Auszüge). Einführung der StormRend-Reihe: ESRPG hat Lernkurve; Jess und Skelett-Gegner nutzen eigenes Skelett, nicht das UE-Mannequin; Disc… |
| `VlWrzmjmAjA` | Character Mesh Setup | gelesen | Transkript gelesen (Auszüge). Charakteraufbau: alle Klassen (Corsair, Captain, Archer, Guard) sind Kinder von BP_Character_Player (Blueprints/Characters/Base) … |
| `kZLQGw4nydA` | Creating Character Clothing Items | gelesen | Transkript gelesen (Auszüge). Kleidungs-Items: in DT_Items eine Equipment-Zeile (z. B. Equipment_TShirt) duplizieren, Icon, Drop-Mesh, SkeletalMeshes-Eintrag p… |
| `l8XHQhhu_Hk` | Clothing: Collision & Best Practices | gelesen | Transkript gelesen (Auszüge). Fortsetzung Kleidung: Physik-Fehler 'simulating physics with complex-as-simple collision' → Kollision auf Projekt-Standard und ei… |
| `uUEW3YrHvHE` | Teil 1 | teilweise | Teilweise gelesen (Anfang/Ende von 44 000 Zeichen, 66 Min.). Reihe 'Making Jess more human' (The Artisan), Teil 1: Abrollen nach Sturz/Sprung – Fallgeschwindig… |
| `rxeWa7PVePU` | Teil 2 | teilweise | Teilweise gelesen (Anfang/Ende von 66 000 Zeichen, 99 Min.). Teil 2: Taste (Left Alt) löst eine Reihe Line-Traces aus, die Höhe und Breite eines Hindernisses m… |
| `0dOpPQ00eQA` | Teil 3 | teilweise | Teilweise gelesen (Anfang/Ende von 30 000 Zeichen, 53 Min.). Teil 3: Klettern an Kanten aufbauend auf den Traces aus Teil 2; Platzhalter-Animationen; Zahlen mü… |
| `MuOLjpTfpqg` | Teil 4 | teilweise | Teilweise gelesen (Anfang/Ende von 12 600 Zeichen, 21 Min.). Teil 4: Aufräumen in Funktionen/Makros, eine ALS-Animation für Klettern ersetzt die eigenen (Mixam… |
| `D3v2G76RroI` | Teil 5 | gelesen | Transkript gelesen. Replikation von Vault/Mantle/Klettern: die Eingabe ruft ein Event 'Run on Server' (reliable), der Server ruft ein Multicast/Client-Event, e… |
| `eP_oe8YH_7A` | Retarget Synty | gelesen | Transkript gelesen (Anfang/Ende von 30 000 Zeichen). Jess → Synty-Skelett mit Ton (ESRPG V2-Zeit): Knochenstruktur erklären, IKRigs + Bone-Mapping-Datei (Downl… |
| `IUpqnjut-AA` | World Composition & Tiles | teilweise | Teilweise: Transkript-Panel lieferte 0 Segmente. Laut Beschreibung: World Composition/Tiles, damit Bauen auf gekachelten Landschaften funktioniert (UE4-Technik… |
| `6Fco2ktdDe0` | V4 → Fantasy Knights Retargeting | gelesen | Transkript gelesen (Auszüge). Retarget ESRPG V4 auf Fantasy Knights in UE5: zuerst Jess/Undead durch die UE4-Skelett-Varianten aus der Discord-Dokumentation er… |
| `zf-cbO4w7q8` | Home Decoration Actor | gelesen | Transkript gelesen (Auszüge). Deko-Objekt aus mehreren Static Meshes: vorhandenes Deko-BP (Blueprints/InteractionObjects/BuildingObjects/Decorations) in eigene… |
| `5pP0zTMNHpA` | Destroyable Arrows | gelesen | Transkript gelesen. Pfeile verschwinden nach Zeit: Kind von BP_Item (BP_Item_DestroyArrows) mit Delay + DestroyActor im BeginPlay; in DT_Items beim Ammo_Arrow … |
| `FgfUUDNqcQM` | Spawnable Loot Crate | gelesen | Transkript gelesen. Kiste füllt sich nachträglich neu: in der Container-Kiste (Kind von Container Base) Float-Variable LootRefreshTime (Instance editable), im … |
| `LFnDljqNgSA` | Custom Weapons & Backpack (Sockets & Usable DataTable) | gelesen | Transkript gelesen. Eigene Waffe/Rucksack: neue Zeile in DT_Items (bestehende Waffe duplizieren), Tags bestimmen die Animation (Stance-Tag z. B. Spear/Polearm … |
| `uC0VcEq_Iq4` | HUD Switching | teilweise | Teilweise (stumm, nur Beschreibung). Geeky Gek nach Anleitung von TonHamks: ESRPG-HUD gegen ein anderes HUD tauschen; Schritte stehen in der Videobeschreibung … |
| `gtiH9Qogy-g` | Multiplayer Dungeon Teleport | gelesen | Transkript gelesen (Auszüge). Teleport/Portal (Dungeon) im Koop ohne Levelwechsel: Portal-BP mit Schlüssel-Item (aus Inventar entfernen), PlayerController-Even… |
| `idTZgt6_dU4` | Animal Behavior Kit Pro | gelesen | Transkript gelesen (Auszüge). Animal Behavior Kit Pro (nicht gekauft) in ESRPG: Kit-Ordner in den Content kopieren; vorher optional Jess-Animationen durch Mann… |
| `jRlexS-mC0o` | NPC Crowd System | teilweise | Teilweise (stumm, 3 min, nur Titel). Gökhan Çalışkan: NPCCrowdSystem (Marktplatz-Plugin) in EasyRPG eingebunden – Menschenmengen/Dorf-NPCs. Für Ash später für … |
| `fHeYB0pKSSw` | Swimming (V3.0) | teilweise | Teilweise (stumm, nur Titel). Galidar Studio: Oceanology-Wasser mit ESRPG v3 Schwimmen verbinden (Water-Volumen/Swim-Trigger an Oceanology-Ozean). Für Ash: fal… |
| `ePgcCGywG3Y` | God Rays | teilweise | Teilweise: Transkript-Panel lieferte 0 Segmente. Laut Beschreibung: God Rays mit Oceanology 5 + Ultra Dynamic Sky (nicht gekauft), keine ESRPG-Integration. Für… |
| `jPM9GATJwqM` | Ceiling & Foundation Snapping 1 | teilweise | Teilweise (stumm, nur Titel). Geeky Gek: Decken an Fundamente snappen (ESRPG 3.0) – Erweiterung der Snap-Funktionen (Get Snap Position/Check Snap, siehe YOo4mc… |
| `1GvL6XlFijQ` | Ramp Snapping 2 | teilweise | Teilweise (stumm, nur Titel). Geeky Gek: Rampen an Decken snappen (ESRPG 3.0). Bau-Feinschliff P1. |
| `6R4-29uRooE` | Ceiling-to-Wall 3 | teilweise | Teilweise (stumm, nur Titel). Geeky Gek: Decken leichter an Wände snappen (ESRPG 3.0). Bau-Feinschliff P1. |
| `hx6sun-pvfM` | Stackable Foundations | teilweise | Teilweise (stumm, nur Titel). Geeky Gek: stapelbare Fundamente (ESRPG 3.0) – Fundament auf Fundament für Hanglagen. Für Ash interessant, weil das Tal hügelig i… |
| `4CzQyx2AqLM` | Ramps for Stackable Foundations | teilweise | Teilweise (stumm, nur Titel). Geeky Gek: Rampen für stapelbare Fundamente (ESRPG 3.0). P1 zusammen mit hx6sun-pvfM. |
| `j-dlRSd9P0s` | Teil 1 | teilweise | Teilweise (stumm, 3 Bilder überflogen). Dead End Interactive: First-Person mit eigenen FP-Armen – FP-Animationsliste (Beschreibung 'List of anims'), Animatione… |
| `3XVWTFJTNrw` | Teil 2 | teilweise | Teilweise (nur Titel/Serie, stumm). Teil 2 der Dead-End-FP-Serie: Funktionen für FP-Arme einrichten. Für Ash nicht nötig (True First Person entschieden, siehe … |
| `IqEy8Ia-mU4` | Teil 3 | teilweise | Teilweise (nur Titel/Serie, stumm). Teil 3: Aufheben-Animation in FP. Für Ash: Idee merken – Aufheben-Montage auch in True FP sichtbar machen; Umsetzung der Se… |
| `aunzs2aJOO0` | Teil 4 | teilweise | Teilweise (nur Titel/Serie, stumm). Teil 4: Ausrüsten/Ablegen in FP. Für Ash nur als Hinweis, dass Equip/Unequip-Montages auch in FP gebraucht werden (Schwert … |
| `OSwKKfbdXTk` | Teil 5 | teilweise | Teilweise (nur Titel/Serie, stumm). Teil 5: Ausrüsten auf die Hotbar in FP. Für Ash nicht relevant (Hotbar-Logik bleibt ESRPG-Standard). |
| `8cT9DU7dW4E` | Teil 6 | teilweise | Teilweise (nur Titel/Serie, stumm). Teil 6: Gegenstand wechseln in FP. Für Ash nicht relevant (True FP). |
| `zAGccjdT3QY` | Teil 7 | teilweise | Teilweise (nur Titel/Serie, stumm). Teil 7: Werkzeug benutzen in FP (Abbau-Montage). Für Ash: Werkzeug-Schläge in True FP prüfen wir im eigenen Handtest; Serie… |
| `xp44zQzUpDY` | WorldScape (V3.0) | teilweise | Teilweise (stumm, nur Titel). iolaCorp: ESRPG v3 mit WorldScape-Plugin (riesige/planetare Welten). Für Ash nicht relevant (World Partition / feste Talkarte). |
| `wbyGmHVrECo` | Dual Wield & Shields (V2.0) | gelesen | Transkript gelesen. ESRPG V2: Schild + Beidhändigkeit. Neue Haltung DualWield in den Stances; Tags Shield, Secondary, Stance DualWield; BP_ItemsLibrary: Shield… |
| `cBj10aRrMZE` | Dual Wield Hotbar (V2.5) | gelesen | Transkript gelesen. Update auf ESRPG 2.5: statt MeshActor gibt es UsableItemActor → duplizieren zu UsableItemActorDual, Funktion UpdateUsableItem → UpdateUsabl… |
| `CKWwUwU1r54` | AO Melee Combat (V2.0) | gelesen | Transkript gelesen. Aim Offset für Nahkampf: im ABP_Jess Event Graph Control Rotation → Pitch (über 180: 360-Pitch, ×-1), ÷8 → Rotator-Variable AimRotation; im… |
| `lcnZhkpMJmQ` | Custom Movement (V2.0) | gelesen | Transkript gelesen (Auszüge). Custom Movement (Marktplatz, nicht gekauft) in ESRPG: Ordner migrieren, Linked Anim Graph aufs Jess-Skelett retargeten und ins AB… |
| `GmekrroKzLo` | AI Destruction System (V2.0) | gelesen | Transkript gelesen. KI beschädigt Bäume/Steine/Gebäude: In BP_Character_Undead die Funktion TraceDealDamage_Server vom BP_Character_Player kopieren; Locals per… |
| `3lYGZ4pTOgY` | New Socket Setup (V1.0) | teilweise | Teilweise: automatische Untertitel sind deutsche Fehlerkennung englischer Sprache (unbrauchbar). Laut Titel: neue Sockets am Charakter (ESRPG V1.0, veraltet). … |

### C. Dateien und Webseiten (7)

| Quelle | Titel | Status | Kurz |
|---|---|---|---|
| `whimsical.com/esrpg-quest-dialogue-system-diagrams-6rn1ZFened8gyCo4CxuMN9` | Quest/Dialog-Diagramme (Whimsical) | teilweise | Canvas-Board ohne lesbaren DOM-Text; Inhalt (aus items.sync gesehen): Ablaufdiagramme ESRPG-Dialog/Quest – Bedingungen (Tags, Items) und Events (Start Quest, Add Tags, Give Item). Nicht weiter ausgelesen (kein Reverse-E… |
| `drive.google.com/drive/folders/17ctx1HLsSRaj7FnlYve87ujo85dsXfvh` | 3D-Meshes: Schiff, Kanone, Rad, Schild (Google Drive) | gelesen | Ordner 'Additional Files' (Easy Systems): Unterordner 'Shield (Mesh & Icon)' und 'Ship, Modular Cannons & Wheel'. Schild-Mesh + Icon vom ESRPG-Hersteller selbst -> Kandidat für Schild in P1 (Lizenz: Zusatzdatei des Hers… |
| `drive.google.com/file/d/1ko5B0i0XeHfcv5GUPJiMqY3Wl4xWeRMP/view` | Integration Files V5 | gelesen | Datei ALC_ESRPGv5-Animations.zip (Integration Files V5 für ALC, gehört zu CT-Game-Videos 1FGIYPjQXrw/jJ4AuzFBw-o). Für Ash nicht nötig (kein ALC). Nicht heruntergeladen. |
| `drive.google.com/drive/folders/1kZ4hz06jE6TKomvlzNW_FtJPioTSIT9h` | Re-mapped Character & Animations (UE4, Drive) | gelesen | Ordner 'Re-mapped Character & Animations' mit Unterordner 'UE4 Only' – UE4-Version, für UE 5.8 + MetaHuman überholt. Nicht heruntergeladen. |
| `bit.ly/2OnAMyW` | Retarget UE4 Mannequin | gelesen | Kurzlink -> YouTube IIRZ9otmBx8 'Retarget Jess from Easy Survival RPG to the true UE4 Mannequin' (The Artisan, 21 min, en-Untertitel). UE4-Retarget Jess->Mannequin; für Ash überholt (IK Retargeter auf MetaHuman). |
| `drive.google.com/file/d/1QFfFV6h5XBv5Y9iHyPwH5aGqBEo1-Jkw/view` | Height Map (Drive) | gelesen | Datei Easy_Survival_RPG_Heightmap.tga – Höhenkarte der ESRPG-Demo-Insel. Für Ash nicht nötig (eigenes Tal L_AshValley). |
| `docs.voxelplugin.com/1.2/` | Voxel Plugin 1.2 | teilweise | Doku Voxel Plugin 1.2 (veraltete Version, zerstörbares/grabbares Terrain). Nur Titel geprüft; für Ash nicht geplant. |

### D. Zusatzfunde aus den Kanälen (64, Suchen: „Discord-Suche 'parry' (17 Treffer gelesen)“, „Discord-Suche 'dodge' (130 Treffer, erste Seite gelesen)“, „Forum #easy-survival-rpg-3 komplett gelistet (ca. 120 Posts, Titel + Tags)“, „Forum #submit-bugs-v5 komplett gelistet (48 Posts)“, „Forum #community-showcase geöffnet (nur alte Showcase-Posts, keine Anleitungen)“, „Forum #submit-bugs-v5: 32 von 48 Meldungen gelesen (Kampf/Koop/Speichern/5.6–5.7 ausgewählt)“)

| Thread-ID | Titel | Status | Kurz |
|---|---|---|---|
| `1209543505056239658` | IFrame (Invincibility Frame) Anim Notify State | gelesen | Kampf: AnimNotifyState setzt Owner 'Can Be Damaged' aus/an – einfachste Unverwundbarkeit beim Ausweichen, auch Treffer-Reaktion entfällt |
| `1483513625250496715` | Block with a sword / SetBlocking Mode | teilweise | Kampf: Blocken über Handles in DT_Items/DT_UsableItems (Antwort nur Bild) |
| `1208165374701342720` | body damage instead of weapons | gelesen | Unbewaffneter KI-Angriff: unsichtbare Waffe oder Körperteil als nicht ablegbare Waffe |
| `1189365634522435715` | Next Melee Animation Issue | gelesen | Kombo-Folgeanimationen 'ducken' nach Retarget = Fuß-IK; Mixamo ohne Root-Knochen braucht Extra-Setup |
| `1252587692454051900` | Enemy using spell ability | gelesen | NPC-Zauber: Feuer-Routine vom Spieler kopieren und verschlanken; Human ist Kind des Players; nicht gelöst |
| `1197581989977538683` | line trace to target | gelesen | Projektil zum Ziel: Spawn-Transform splitten, Zielposition per Look-At-Rotation ins Projektil; Ability_Launch erzeugt BP_Projectile in BP_AbilitySystemComponen… |
| `1200485674114101299` | Different Bow | gelesen | Bogen tauschen: Bogen braucht Skelett + Animation für dieses Skelett; Pivot beachten |
| `1407656560372748309` | How to make AI destroy player buildings | gelesen | Raids: Threat-Funktion in BP_Character_Base um Gebäude in Reichweite erweitern (Undead-BT aktualisiert Bedrohung); altes Video GmekrroKzLo funktioniert noch |
| `1205306606548418580` | add new enemy issue | gelesen | Kind von Undead: Construction Script des Elternteils macht Probleme → im Kind ohne Parent-Call überschreiben |
| `1546153288964120687` | Adding World Partition — 4 technical questions | gelesen | WP + ESRPG-Speichern: Fragen zu ClearTemporaryLevelData, TryToLoadData pro Zelle mehrfach, SaveLevelData nur für eine Zelle – unbeantwortet, betrifft Ash direkt |
| `1403790186202009741` | World Partition in ESRPG advice | gelesen | Community: ESRPG-Standardspeichern unterstützt WP nicht sauber; genutzt werden Easy Multi Save oder World Partition Save (BP_EMS_GameSave_session ersetzt BP_Ga… |
| `1460290789731995648` | How to integrate Game Animation Sample | gelesen | Nur Verweis auf community-showcase, keine Anleitung |
| `1471612809199616151` | Change Character class to Pawn (mover) | gelesen | GASP-Mover-Pawn statt Character bricht Komponenten-Referenzen ('None', Endlos-Ladebildschirm) – bestätigt: GASP nicht über Pawn-Umbau |
| `1428347173069787137` | Multiplayer animation issues UE5.6 | gelesen | ESRPG-MP-Animationsfehler in 5.6, Fix-Dateien von TonHamks; 5.7.1 soll es lösen; Nebenwirkung: Werkzeug/Waffe löst doppelt aus (zwei Granaten), Dedicated Serve… |
| `1422852523068227624` | Quest Tutorial - Task and Dialogues (Yuki) | gelesen | Vollständige Quest-Anleitung: Tags, DT_JournalNotes, BP_Quest (Start/Init/Complete-Stages), Task-Komponenten, Interest Points, Dialog-Events/Conditions, DT_Dia… |
| `1498803565840437359` | GPS & Elevation | gelesen | Koordinaten/Höhe aus Landschaftsauflösung, Kapselhöhe abziehen |
| `1467705661272887446` | ESRPG+ALC+OWL Glider & Climbing (mikee) | gelesen | Ausdauer für Gleiten/Klettern, Abbruch bei 'Is Tired' |
| `1454070131444551732` | Wearable items exclusive to certain characters | gelesen | Gameplay-Tag-Container UsablePlayers in DT_Items, beim Ausrüsten prüfen |
| `1361365821078638792` | Black Landscape in Unreal 5.5+ | teilweise | nur Bild/Titel; bekanntes Problem schwarze Landschaft ab 5.5 |
| `1214859574335639593` | replicated Damage Hit Particles | teilweise | nur Bilder: Treffer-Partikel repliziert |
| `1205162679854178404` | Spawning with initial equipment | gelesen | Startausrüstung über DT_StartingEquipment / AddStartingItems BPI, nicht über Load Character Data |
| `1204215804288303164` | Changing Save Game Location | teilweise | 0 Textnachrichten; laut Titel nur mit Engine-Quellcode |
| `1134147326559141999` | Simple 8 Step Crouching | gelesen | Ducken: Character Movement Component + Input, Bilder |
| `1121676688607162489` | Outlines and Radial Scan Effect | gelesen | Nur anvisiertes Objekt hervorheben: BP_InteractionComponent 'Update Target Actor' (jeder Frame) + Interface an/aus |
| `1037751407979278336` | Scrollable Hotbar ESRPG v4 | gelesen | Hotbar mit Mausrad, Konflikt mit Bau-Rotation/Höhe beachten |
| `1188878345660809276` | Weight bug | teilweise | 0 Textnachrichten |
| `1465033308114260071` | Locomotion Systems (Climbing, Gliding & Vaulting) | gelesen | ALC einfach (Integrationsdateien vom CT-Game-Server), OWL kostet Charakterrotation (OWL_Base), Enhanced Input |
| `1464458849762410769` | Adding Ledge Climbing | gelesen | Verweis auf Ladder-and-Climbing-Thread |
| `1529020298857414676` | Multiplayer Objective system | gelesen | nur Frage, keine Antwort |
| `1474410721424183482` | StartingEquipment structure | gelesen | StartingEquipmentHandle → DT_StartingEquipment (STR_StartingEquipment), an den Kind-Charakteren gesetzt |
| `1059865709687091311` | How to set skill cooldown | gelesen | Abklingzeit in DT_Abilities; Anzeige im HUD clientseitig per eigenem Timer (bei hohem Ping ungenau) |
| `1138373050509828126` | Adding New Animal Enemy (V4) | gelesen | Trace-Schaden über BPI_Character-Funktion (lila Interface-Knoten erscheinen erst nach Output im BPI) |
| `1462700591246741525` | [Bug V5] Client: Angriff vor Animationsende erneut klicken | teilweise | nur Verweis auf Lösung in anderem Kanal |
| `1463736166787580015` | [Bug V5] Listen-Server: Wurfklinge wirft beim Client nicht | teilweise | Lösung per Link (nicht lesbar) – Wurfwaffen im Koop testen |
| `1354313697304248362` | [Bug V5] Item Duplication | gelesen | Drag&Drop-Duplizierung: beim OnDrop prüfen, ob Item/Menge im alten Slot noch stimmen; Fix blueprintue 4ye6vihm; Shift-Teilen dann prüfen |
| `1278516253023277220` | [Bug V5] Replication shooting bug client | gelesen | AnimNotify feuert auf Client UND Server → doppelte Abzüge (Munition 2×). Bei eigenen Notifies Autorität prüfen (Owner → Has Authority) |
| `1409571269317496992` | [Bug V5] AI cannot aim accurately | teilweise | gelöst, Lösung nur im Bild |
| `1257607300047310848` | [Bug V5] Undead and Human AI Issue | gelesen | KI zielt auf Füße / Angriff ins Leere beim Auslösen von hinten; Fix: KI-Task duplizieren + BT_Sub_Dynamic_Combat anpassen (angepinnt) |
| `1241901255467601970` | [Bug V5] Companion not defending player | gelesen | Begleiter verteidigt erst nach Speichern/Laden; auf Dedicated Server weiter defekt |
| `1437383141848256554` | [Bug V5] UE5.6 Child Actors Not Inheriting Functions | gelesen | Override von 'Character Init' im Kind wird nicht ausgeführt (5.6) – über BeginPlay schon; Risiko für unsere Kind-BPs |
| `1412158618211586219` | [Bug V5] OnRep not on client for Foliage-Tool trees | gelesen | Mit Foliage-Tool gesetzte Bäume: beim Fällen verschwindet Mesh nur auf dem Server, Client sieht Baum weiter – Bäume als Actor/Spawner statt Foliage oder Fix nö… |
| `1354937918933700626` | [Bug V5] Fuel Component Timer after Save/Load | gelesen | Nach Laden laufen Lagerfeuer-Timer doppelt/schneller; Fix in LoadData_BPI und GenerationTick von BP_FuelGeneratorComponent (TonHamks, Bild) |
| `1397978700397674579` | [Bug V5] UE 5.6 NPC interactions not working | gelesen | Vor offiziellem 5.6-Update; Swarm-Dateien fehlen bei Lichtbau |
| `1483093284330147932` | [Bug V5] Added Items icon after multiple pickups (5.7) | gelesen | Aufnahme-Icon wird nach Ausblenden nicht entfernt; ungelöst in 5.7 |
| `1499381387319574639` | [Bug V5] Quest item remove on complete | gelesen | Verweis auf Bananen-Quest-Fix: Remove Required Item BPI |
| `1513236346490323035` | [Bug V5] Quest bug Where are all bananas fix | teilweise | 0 Textnachrichten (Bild) |
| `1546517355683774464` | [Bug V5] Backpack slots don't update after death | teilweise | 0 Textnachrichten; offenes Problem Rucksack nach Tod |
| `1510720042218553514` | [Bug V5] Character dies in the main menu | gelesen | Menü-Level: im Construction Script bool 'preview' setzen, Tick überspringt Hunger/Durst |
| `1541666544248029255` | [Bug V5] Add New Item (hammer icon) | gelesen | Hammer-Symbol am Icon = Haltbarkeit aufgebraucht; Animationen hängen an Gruppen im Spieler/AnimBP |
| `1511142517490454600` | [Bug V5] Key bindings not saving | teilweise | 0 Textnachrichten; offenes Problem |
| `1385287123552174183` | [Bug V5] UE5.6 map doesn't load | gelesen | UI_LoadingScreen OnShow führt OpenLevel nicht aus (Animations-Events in Widgets); Fix angepinnt |
| `1447665081360842945` | [Bug V5] Enemy does no harm | gelesen | Fast immer: Schadens-Notify fehlt in der Angriffsanimation bzw. Damage-Setup seit Tutorial geändert |
| `1434861399112421537` | [Bug V5] Main action not completed when mouse held | gelesen | Als Client: Haupt-Aktion friert beim Halten ein, Klick-Spam schneller als vorgesehen (Video 6hsyWduWWbo) |
| `1366878905293738076` | [Bug V5] Item Main Interaction Bug | teilweise | gelöst über Variable in SelectedItemChanged (Bild) |
| `1302826384422600744` | [Bug V5] Unable to replace equipment | gelesen | Ausrüstung tauschen: QuickActionContainerSlot_Server in BP_PlayerManagerComponent ändern |
| `1295776499579752499` | [Bug V5] Chest Item Data Replication | gelesen | Listen-Server: Client sieht entnommene Items als Geister in Kisten des Hosts |
| `1277731120305143830` | [Bug V5] Remove Journal Note | teilweise | Lösung nur Bilder |
| `1243641113584341222` | [Bug V5] Reload with empty hands error | gelesen | Validated Get prüfen, ob etwas in der Hand ist |
| `1366023180178817135` | [Bug V5] DT_UsableItems not used in BP_ItemsLibrary | teilweise | nur Bild |
| `1358530369326026792` | [Bug V5] On Item Added not called on drag&drop | teilweise | 0 Textnachrichten; laut Titel: Event fehlt bei Drag&Drop |
| `1341828341149470831` | [Bug V5] Character_Human aggressiv machen | gelesen | Über Relationship/Faction bzw. Kind-BP; Spawnpoint kann Fraktion überschreiben |
| `1325152688446640169` | [Bug V5] Human pistol | gelesen | unbeantwortet |
| `1279554731454365727` | [Bug V5] Skill Tree replication and Load/Save | gelesen | Client-Daten werden nur gespeichert, wenn der Server speichert; Client trennt zwischen Saves → Fortschritt weg bzw. dupliziert (Level 1) |
| `1277715071790874748` | [Bug V5] Cant change inventory slot count 5.4 | teilweise | Temp-Fix nur Bild |
