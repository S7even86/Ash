# Vorab-Prüfung Paket 7d – Wolf (10.10.2026)

Plan `docs/superpowers/plans/2026-10-10-paket-7d-wolf.md` Task 1. Nur gelesen (`Tools/archiv-altes-ash/probe_wolf.py`, MCP `list_variables`/`list_graphs`,
Abzüge in `.superpowers/sdd/2026-10-08-eigene-gegenstands-bps/graphs/BP_Character_Base__*`), nichts geändert oder gespeichert.

## V1 Wolf-Modell (`/Game/Vendor/AnimalVarietyPack/Wolf/Meshes/SK_Wolf`)
- Grenzen: Mitte (0, −8,5, 48,6), halbe Ausdehnung (17,6 / 97,8 / 49,1) → ~35 cm breit, ~196 cm lang (mit Schwanz), ~98 cm hoch,
  Fußpunkt am Ursprung (unten z ≈ −0,5).
- Kopf zeigt nach **+Y** (Kopf-Knochen y +63, Schwanz y −93) → Modell-Drehung **yaw −90**.
- **Festlegung Kapsel:** Radius **20 cm** (halbe Breite, gerundet), halbe Höhe **50 cm**, Modell-Versatz z **−50**.
  Hinweis für Task 3: Die Kapsel ist viel kürzer als der Wolf (Länge ~1,3 m ohne Schwanz) – für Einkreisen/Navigation ggf. Radius 35
  ausprobieren (Kollision mit Figuren), Festlegung bleibt 20 bis Task 3 misst.
- Animationen (alle **ohne** Root Motion; `_RM`-Fassungen gibt es zusätzlich): Bite 0,67 s, Death **2,07 s** (→ `CarcassDelay` **2,17 s**),
  GetHitFront/Left/Right 0,67 s, Howl 2,83 s, IdleAggressive/IdleBreathe 2,0 s, JumpBite 0,83 s, Run 0,53 s, RunBite 0,53 s,
  RunTurnL/R 0,53 s, Walk 1,0 s, WalkTurnL 1,0 s, Rest/Sleep 2,0 s.
- 34 Knochen (`root`, `Wolf_-Pelvis`, `Wolf_-Spine…`, `Wolf_-Head`, `Wolf_-Tail…`).

## V2 ESRPG-Grundfigur `BP_Character_Base`
- Bauteile: `CharacterMesh0` (Haupt-Skelett, leer), `CollisionCylinder`, `CharMoveComp`, `StateWidget`, `Audio`, `WaterSplashCollision`,
  `NavigationInvoker`, `DamageSystemComponent`, `AbilitySystemComponent`, `AttributesComponent`. **Keine Jess-Bauteile** – die
  Kleidungs-/Körperteile gehören erst zu `BP_Character_Human`.
- Construction Script: nur Zustands-Anzeige (`StateWidget`) + Eltern-Aufruf – **setzt kein Modell** → kein Überschreiben nötig.
- Namen (Plan → ESRPG): `WalkSpeed` 200, `RunSpeed` 400, `MeleeDistance` 200, `ThreatDistance` 300, `AggressionDistance` 1000,
  `ChasingDistance` 2000, `AlarmRadius` 500, `DestroyCharacterTimer` 60, `LootHandle`, `Faction`, `RelationshipsHandle`, `IsAlive`
  – alle vorhanden. **Nicht vorhanden** an der Grundfigur (nur an `BP_Character_Human`): `RandomizeMeshes`, `RandomizeEquipment`,
  `DropEquipmentItemsOnDeath`, `UseEquipmentAttributes`, `FirstAttackAnims`, `HitReactionAnims`.
  **Festlegung:** Task 3 setzt diese sechs nicht (die Grundfigur hat keine Angriffs-/Treffer-Animationen und keine Ausrüstung);
  die Treffer-Reaktion (Plan Task 4, `HitReactionAnims`-Zeile) entfällt bzw. kommt aus `AC_AshWolf` selbst.
- `TryAttack` (Grundfigur) setzt nur Zustände (`IsAttacking`/`TryContinueAttack`), spielt nichts ab → der Biss aus `AC_AshWolf` ist
  der einzige Angriff, kein Rückfall-Override nötig.
- `SpawnDeathLoot`: bei leerem `LootHandle` passiert nichts (kein Beutel) → passt, der Kadaver kommt aus Task 6.
- KI-Controller: `BP_AIController_Base`, `AutoPossessAI` = platziert oder gespawnt.

## V3 Kadaver `BP_AshCarcass`
- Bauteile: **`Mesh`** (ESRPG `SM_InventorySack_001` – im Wolf-Kind unsichtbar), `ContainerComponent`; keine eigene Interaktions-Kugel
  (Interaktion über das Modell). Werte: `ContainerName` „Kadaver“, `DestroyTime` 1800 s, `RequiredToolTag` leer, `InitialLootHandle` leer.

## V4/V5 Knoten- und DSL-Kennungen
- Nicht vorab gelesen: werden beim Bau in Task 3/4 mit `find_node_types` am jeweiligen Graphen nachgeschlagen (Routine, Muster
  `unreal-mcp-howto`). Ledger-Ruling.

## V6 Fraktionen
- `E_Faction`: PLAYER, UNDEAD, SMALL_ANIMALS, HUMAN, CHICKENS, PIGS, **BANDIT (Index 6)** → **Wolf wird Index 7** (neuer Eintrag).
- `DT_Relationships`: Player ↔ SmallAnimals freundlich, Feinde Undead/Bandit; SmallAnimals Feinde Player/Undead; … (Wolf-Zeile neu, Task 2).

## V7 Testgelände
- Kampfecke-Plattform Mitte (16500, 0), 30 × 30 m; Testgelände-Navigation Mitte (1750, 0), 103 × 80 m; Übungsplatz (6600, 800), 14 × 14 m.
- Sichtweite der Banditen-KI: **10 m** (verliert Sicht bei 11 m, Blickwinkel 70°), Hören 3 m → kleiner als 15 m: `FIELD_Y` bleibt wie im Plan.
