# Vorab-Test Paket 7e – Tod, Grab, Wiederbeleben (10.10.2026, Teil 1 ohne Play)

Plan `docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md` Task 1. Nur gelesen (Python, MCP-Abzüge
`.superpowers/sdd/2026-10-08-eigene-gegenstands-bps/graphs/BP_PlayerManagerComponent__{Respawn…,Spawn…,Death_*}`,
`BP_LootContainer__*`, `BP_InteractionComponent__*`). **Offen** (beim Bau, Sitzung 1): (c) Überschreibbarkeit, (e) wer `IsAlive` liest,
(f) Ziel-Variable der Interaktion, (g) DSL-Knotennamen, (i) Python-Weg zum Ausrüsten, Step 2 (Zwei-Spieler-Messung) – heute
nicht gemacht (Rechner-Schonung nach vielen Play-Läufen).

## (a) PlayerState
- `BP_AshGameMode`: `PlayerStateClass` = **`/Script/Engine.PlayerState`** (Engine-Grundklasse, ESRPG hat keinen eigenen), Controller
  `BP_PlayerController` (ESRPG), GameState `BP_AshGameState`.
- **Entscheidung:** `BP_AshPlayerState` = Kind von `/Script/Engine.PlayerState`, im `BP_AshGameMode` eintragen. ESRPG castet auf keine
  eigene PlayerState-Klasse (es gibt keine).

## (b) Wiedereinstieg (ESRPG `BP_PlayerManagerComponent`)
- `RespawnPlayerCharacter_Server`: `SpawnPlayerCharacter_Server` → `InitCharacter_Server` → `LoadCharacterData_BPI` → `AddRespawnItems_BPI`.
  Der PlayerState hängt am Controller und überlebt das – er ist beim Aufruf gesetzt.
- **Wichtiger Fund:** `SpawnPlayerCharacter_Server` sucht zuerst alle Actors mit dem Interface **`BPI_RespawnPoint`**, deren Besitzer der
  Spieler ist (`CheckPlayerIsOwner_BPI`), und erzeugt die Figur an deren `GetRespawnTransform_BPI`. Erst ohne Treffer: Spieler-Start.
  `BP_Building_Bed` (Eltern von Bett und Schlafrolle) hat dieses Interface – **ESRPG weckt also schon heute am eigenen Bett auf**
  (am ersten gefundenen, nicht am zuletzt benutzten).
- **Empfehlung für Task 3 (einfacher als der Plan):** statt die Figur nach dem Wiedereinstieg zu versetzen (`AshMoveToWakeSpot`) in
  `BP_AshBed`/`BP_AshBedroll` `CheckPlayerIsOwner_BPI` überschreiben: wahr nur, wenn dieses Bett der `AshWakeSpot` des Spielers ist.
  Dann erzeugt ESRPG die Figur selbst am zuletzt benutzten Bett; ohne Bett → Spieler-Start (= „Startpunkt“). Prüfung in Task 3 bleibt gleich.
- `Death_Server` setzt die Erfahrung auf den Anfang der aktuellen Stufe zurück (Fortschritt innerhalb der Stufe geht verloren) –
  ESRPG-Verhalten, im Plan nicht erwähnt. **S7even 10.10.: bleibt erstmal – beim Bau von 7e und bei der Politur erneut fragen.**

## (d) `BP_LootContainer` (Grab-Eltern)
- Bauteile: Modell **`Mesh`** (ESRPG `SM_InventorySack_001`), Behälter **`ContainerComponent`**.
- Selbstzerstörung: beim **Schließen** (`OnClosed` des Behälters), wenn keine gültigen Gegenstände mehr drin sind → `DestroyLootContainer`
  (schließt bei allen Spielern das Fenster, zerstört den Actor). Außerdem Zeitgeber ab `BeginPlay` (nur Server) mit **`DestroyTime`**
  → Grab nach 3 Spieltagen = `DestroyTime` setzen (bestätigte Änderung), kein eigener Zeitgeber nötig.
- Für das Austragen beim Besitzer reicht das Ereignis `Destroyed` des Grabs (deckt Leeren und Zeitablauf ab) – `AshCheckEmpty` am
  Dispatcher ist dann unnötig.

## (h) Entsättigung
- `M_AshDeathDesaturate` hat die Domäne **Post Process** (richtig). Ursache des Nicht-Wirkens also nicht das Material → beim Bau das
  Blendable an die Kamera-Komponente der Figur hängen (Plan-Erwartung).

# Teil 2 (10.10. abends, mit einer Zwei-Spieler-Messung)

## (c) Überschreibbarkeit in `BP_AshPlayerCharacter`
- Das MCP-Werkzeug `list_overridable_functions` gibt es in 5.8 nicht. Überschreiben geerbter Funktionen per `add_function_graph`
  mit dem geerbten Namen klappt nachweislich: `CheckBlocking` (an der Spielerfigur, Paket 7b) und `DoesIgnoreSaveLoad_BPI`
  (Interface-Funktion am Wolf, Paket 7d). **Entscheidung:** `ChangeHealth`, `MakeDeathLoot`, `AddRespawnItems_BPI`, `TryInteract`,
  `CheckCanInteract_BPI`, `GetInteractionText_BPI` auf demselben Weg überschreiben; kein Wegwerf-Kind nötig.

## (e) Wer liest `IsAlive`
- `ABP_Jess_MH`: liest `IsAlive_BPI` in `UpdateStateVariables`; bei `false` (oder Schlaf) werden nur die Bewegungs-/Zielwerte nicht
  mehr aufgefrischt – **keine eigene Tod-Haltung** im Animations-Blueprint (der Tod kommt bei ESRPG über Montage/Ragdoll).
- KI: `CheckThreatInRange` wirft Bedrohungen mit `IsAlive_BPI = false` aus der Liste; `UpdatePerceptionTarget` nimmt nur lebende Ziele.
- **Entscheidung: Weg A** (am Boden `IsAlive = false`). `WakeUp` wird in Task 4 geprüft (Prüfteil `boden`).

## (f) Interaktions-Ziel
- `BP_InteractionComponent`: Variable **`TargetActor`** (gesetzt von `SetTargetActor`, Dispatcher `OnTargetActorChanged`).
  `TryHitObject` ist ein reiner Strahl (Kamera bzw. Maus), **ohne** `CheckCanInteract_BPI`.

## (g) DSL-Knotennamen
- `Game|Player|IsInputKeyDown`, `Variables|Pawn|GetPlayerState` (am Pawn) bzw. `Class|Controller|GetPlayerState`,
  `Game|FindPlayerStart`, `Rendering|AddorUpdateBlendable`, `GameState|GetServerWorldTimeSeconds`; an einer fremden Figur
  `Class|BPCharacterBase|GetIsAlive :self p` (genutzt in Paket 7d).

## (i) Python-Weg Ausrüstung
- `pawn.call_method("GetPlayerContainers_BPI")` liefert in dieser Reihenfolge: **Inventar, Ausrüstung, Schnellleiste**.

## Messung (1 Lauf, 2 Spieler, ohne Handarbeit)
- **Eigenbeschuss heute: ja** – `ChangeHealth(-10)` mit dem Host als Verursacher senkt das Leben des Mitspielers 100 → 90 (Task 5 nötig).
- **Strahl trifft schlafende Figur: nein** – Interaktions-Ziel des Hosts bleibt leer (1,5 m davor, Blick auf die Figur). Task 4: den
  Rückfall aus dem Plan nehmen (Mesh-Antwort auf Visibility im Liegen auf Block, Ausgangswert in Task 4 messen); das Aufheben selbst
  sucht die Figur über den Abstand.
- **Tageslänge:** `BP_AshWeatherManager.DayLengthMinutes` = 60 → `GraveDays` 3 = **10 800 s** `DestroyTime` (in Task 2 aus dem
  Manager rechnen, nicht fest eintragen).
- **AfterRespawnDelay = 0,0** (Teil 1 (b): PlayerState hängt am Controller und ist beim Wiedereinstieg gesetzt).
- Schlafen per `FallAsleep_BPI` aus Python wirkt (IsSleep wahr).
