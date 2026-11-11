# GASP-Einbau (Mischform) – Aufbau und Wiederherstellung

> **Abgelöst am 12.10.2026** durch die eigene Bewegung: [bewegung-einbau.md](bewegung-einbau.md). GASP-Puppe entfernt; Rückweg Tag `vor-eigene-bewegung`.

Bauplan: [2026-10-11-gasp-bewegung-mischform.md](../superpowers/plans/2026-10-11-gasp-bewegung-mischform.md).
Probe davor: [2026-10-11-gasp-probe-bericht.md](../archiv/vor-umps/analysis/2026-10-11-gasp-probe-bericht.md) (Zweig `spike-gasp`).

## Herkunft

- Epic **Game Animation Sample (GASP) 5.8**, Fab `880e319a-a59e-4ed2-b268-b32dac7fa016`, Standard-Lizenz, Kennzeichen „NoAI“
  (nur im Spiel nutzen, nicht als KI-Trainingsmaterial).
- Kopie zum Umziehen: `G:/UnrealProjects/GASP_Umzug` (unverändertes Original). Umzug headless mit
  `UnrealEditor-Cmd.exe G:/UnrealProjects/GASP_Umzug/<Projekt>.uproject -run=pythonscript -script="G:/Game/Tools/archiv-altes-ash/gasp_move_vendor.py" -unattended -nullrhi`
  (`Tools/archiv-altes-ash/gasp_move_vendor.py`, seit 12.10. auch auf `phase0-fundament`), danach Ordner `Content/Vendor/GASP` nach `G:/Game/Ash/Content/Vendor/GASP` kopieren.
- `Ash/Content/Vendor/` ist **git-ignoriert** – GASP liegt nicht im Repo. Alle Anpassungen daran sind Skripte (unten).
- **Achtung:** `BP_AshPlayerCharacter` (Puppe, Puppen-ABP) und `ABP_AshPlayer_MH` verweisen fest auf `Vendor/GASP`. Ein frischer Klon
  ohne wiederhergestelltes `Vendor/GASP` bricht die Spielfigur – erst GASP wiederherstellen und patchen, dann öffnen.

## Patches an Vendor/GASP (Reihenfolge, nach jedem Wiederherstellen)

1. `ue_remote.py "G:/Game/Tools/archiv-altes-ash/gasp_vendor_patch.py" --project Ash` – GASP-Enum `E_Stance` → `E_GASPStance`
   (ESRPG hat ein gleichnamiges Enum; DSL-Kennung war mehrdeutig).
2. `node Tools/archiv-altes-ash/gasp_bewegung.mjs gehirn figur` – `SandboxCharacter_CMC_ABP.Update_PropertiesFromCharacter` liest die Werte direkt aus
   der Figur (Tempo, Beschleunigung, Boden/Luft, Ducken, Drehart aus `AshGASPRotationMode`). Die Chooser-Tabellen verlangen genau
   diese Klasse, eine Kopie geht nicht.
3. `node Tools/archiv-altes-ash/gasp_bewegung.mjs schritte` – GASPs Eltern-Fußmarke `BP_AnimNotify_FoleyEvent.Received_Notify` ruft ESRPGs
   `BP_FootstepComponent.TryToPlayFootstep` (Fuß links/rechts aus GASPs Seite, Schrittart nach Tempo: ≤300 Gehen, ≤520 Joggen, sonst Rennen).
   Vorher spielte die Marke ohne `AC_FoleyEvents` an der Figur einen **2D-Ton** (überall gleich laut, auch für fremde Figuren).
   Keine doppelten Schritte: `TryToPlayFootstep` vergleicht den Sockel mit dem eigenen `FootSocket` (je Fuß eine Komponente) und
   spielt nur beim passenden. Enum-Werte aus dem Editor gelesen: `E_FoleyEventSide` NONE 0 / LEFT 1 / RIGHT 2, `E_FootstepType`
   DEFAULT 0 / WALK 1 / JOG 2 / RUN 3 / JUMP 4 / LAND 5. Offen: GASPs Sprung-/Lande-Marken (Seite NONE) spielen keinen Ton.

## Projekt-Einstellungen

- Plugins in `Ash.uproject`: PoseSearch, Chooser, BlendStack, AnimationWarping, MotionWarping, AnimationLocomotionLibrary,
  CurveExpression, DrawDebugLibrary an; **Mover und MovieSceneAnimMixer stehen auf aus** (11.10.: GASPs ABP kompiliert ohne sie,
  Prüfung `grundlage` PASSED; beim Laden nur Linker-Warnungen „Failed to find script package … Mover/MovieSceneAnimMixer“).
- Konsolenvariablen in `Config/DefaultEngine.ini` Abschnitt `[/Script/Engine.DataDrivenConsoleVariableSettings]` (GASPs `DDCvar.*`).

## Aufbau der Mischform (Stand 12.10. nachts)

- **Puppe:** Bauteil `GASPPuppet` (UEFN-Modell `SKM_UEFN_Mannequin`, ABP `SandboxCharacter_CMC_ABP`), versteckt, Tag `GASPPuppet`,
  hängt am Körper `CharacterMesh0`. Anlegen: `Tools/archiv-altes-ash/gasp_setup.py puppe`.
- **Umrechner:** `/Game/Ash/Characters/Animations/GASP/RTG_AshUEFN_To_MH` (Quelle `IK_AshUEFN`, Beinkette bis zum Fußballen; Ziel
  `IK_MH_IKRig`, Root-Motion-Op auf `root`). Anlegen: `Tools/archiv-altes-ash/gasp_setup.py umrechner`.
- **Körper-ABP `ABP_AshPlayer_MH`** = Kopie von `ABP_Jess_MH` (Original bleibt):
  - Funktion `AshFindPuppet` (EventGraph ruft sie vor `UpdateVariables`) sucht die Puppe per Tag → Variable `Puppet`.
  - AnimGraph: `RetargetPoseFromMesh` (Quelle `Puppet`, Umrechner oben) → Zwischenspeicher **`GASPPose`**.
  - **Weiche** `BlendPosesByBool` (Schalter `IsSwimming`) zwischen `MainStateMachine` und `Slot_3`: schwimmt → alte Maschine
    (Zustand `Swimming`), sonst `GASPPose`. Darüber unverändert: `StanceStateMachine` (Gegenstands-Oberkörper), `AimOffsetStateMachine`,
    `DeathStateMachine`, alle Slots, Ich-Sicht-Kette (TwoBoneIK/ModifyBone).
  - Bauen: `node Tools/archiv-altes-ash/gasp_bewegung.mjs abp1` → `ue_remote.py Tools/archiv-altes-ash/gasp_abp_props.py` → `node Tools/archiv-altes-ash/gasp_bewegung.mjs abp2`.
  - Werkzeug-Grenze: In Zustandsgraphen (`MainStateMachine.<Zustand>`) lassen sich per MCP keine Knoten anlegen
    („Cannot cast AnimStateNode to Blueprint“) → Umbau nur auf AnimGraph-Ebene.
  - DSL-Grenze: Anweisungen **nach** einem `if`/`IsValid`-Makro werden nicht angehängt → Extra-Logik als eigene Funktion davor.
- **Reihenfolge:** Körper rechnet nach der Puppe (`AddTickPrerequisiteComponent` in `AshGASPMove`), sonst 90°-Verdreher.
- **Prüfungen:** `Tools/archiv-altes-ash/check_gasp_bewegung.py` Teile `grundlage`, `haltung(_normal)`, `kampf(_normal)`, `wasser_neu(_normal)`,
  `lenken`, `souls_figur`, `laufen_figur`, `lenken_figur`; Vergleichswerte der alten Figur in `Ash/Saved/gasp_vergleich.json`.

## Offene Fragen (für S7even)

- Zustände `Bombs` (Bombe, Fernzünder, Sprengzünder) und `RangeWeapon` (Schusswaffen, **Armbrust**, leichte Armbrust) aus der Kopie
  löschen? Armbrust behalten oder auch weg?
- Wasser: Mischform tritt im Wasser 11° geneigt, alte Figur 1° – im Handtest ansehen.

## Was noch an ESRPG hängt (Landkarte für das Kapitel „Eigene Figuren“, Stand 12.10.)

`ABP_AshPlayer_MH` holt alle Spielzustände über ESRPG-Schnittstellen der Figur (`UpdateStateVariables`, `UpdateMovementVariables`,
`UpdateAimOffset`, gelesen 12.10.):

| ESRPG-Aufruf | liefert | Ersatz-Idee eigene Figur |
|---|---|---|
| `BPI_Character.IsAlive_BPI` | lebt (Tod-Zustandsmaschine) | Ash-Lebens-Bauteil, Ereignis „gestorben/am Boden“ |
| `BPI_PlayerCharacter.GetSleepState_BPI` | schläft | Ash-Schlaf (`AC_AshFatigue`) |
| `BPI_PlayerCharacter.GetFishingState_BPI` | angelt | später Angeln (aufgeschoben) |
| `BPI_Character.GetInteractionState_BPI` (Oberkörper, Zustand 15) | Oberkörper-Sperre, Prozedur-Versätze | eigener Aktions-Zustand |
| `BPI_Character.GetAnimCombatStates_BPI` | Haltung, Block, Zielen, Spannen, geladen, Kampfhaltung | Ash-Waffen-/Haltungs-Bauteil (aus `DT_UsableItems.EquipmentStance`) |
| `BPI_PlayerCharacter.GetSprintingState_BPI` | sprintet | GASP-Gangart aus Tempo reicht |
| `BPI_Character.GetAnimAimStates_BPI` | Figur-/Kamera-Drehung für Blick-Versatz | direkt aus Pawn/Controller |

Dazu: `AshGASPMove` liest ESRPGs `ShouldBlocking`, `ShouldAiming`, `IsBlockRotation` (Figur) und überschreibt ESRPGs
`UpdateCharacterRotation` (`BP_Character_Human`, drehte nur auf dem Server weich zur Kamera). Angriffe/Block/Sprünge kommen weiter als
ESRPG-Montagen in den Slots `Shooting`, `Blocking`, `StateSlot`. Fußschritte über ESRPGs `BP_FootstepComponent` (links/rechts).

## Jess-Animationen, die der Spieler nicht mehr abspielt (Kandidaten ESRPG-Abbau – nichts gelöscht)

Nur noch in den abgeschalteten Zuständen der `MainStateMachine` von `ABP_AshPlayer_MH` (Liste `Ash/Saved/gasp_tote_anims.json`):
- Stehen/Gehen: `BS_Jess_IdleRun_{Common,Combat,Bow,Pistol,Rifle,Blunderbuss}_MH`
- Ducken: `BS_Jess_IdleRun_Crouch_MH`
- Sprung: je 20 `…Jump_Cycle_MH` / `…Jump_End_MH` (alle Haltungen)

**Achtung:** `ABP_Jess_MH` (Original) und damit evtl. Banditen auf Jess nutzen sie weiter – vor dem Löschen Verweise prüfen.
Die Oberkörper-Mischräume `BS_Jess_IdleRun_Upper_*_MH` (Gegenstands-Haltungen) bleiben in Benutzung.
