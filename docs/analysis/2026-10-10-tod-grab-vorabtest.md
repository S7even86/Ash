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
