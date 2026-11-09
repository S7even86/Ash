# Gegenprobe A – Bewegungs-Sichtung (MetaHuman-Einbindung und Animationen)

Datum 09.11.2026 · geprüfter Bericht: `G:\Game\.claude\worktrees\metahuman-ash-movement-review-942465\docs\analysis\2026-11-09-bewegung-metahuman-vergleich.md` (Abschnitte Runde 1b, Runde 5, Einbau-Einschätzung, Anhang)
Methode: nur gelesen. Namens-Tabellen und Referenzskelette der `.uasset` per Python geparst (`uasset_names.py`, `refskel.py`, `refpose.py`, `rotdiff.py`, `classify.py` im Scratchpad), Byte-Suche mit grep, Textdateien gelesen. Kein Editor, kein Play, nichts geändert.

---

## 1 Eigene Befunde (vor dem Lesen des Berichts erhoben)

### 1.1 Skelette

| Skelett | Datei | Knochen | Verhältnis zu UMPS-Manny (161) |
|---|---|---|---|
| UMPS-Träger UE5-Manny | `H:\ASH\...\Mannequins\UE5\Meshes\SK_Mannequin.uasset` | **161** | – |
| UEFN-Mannequin (GASP) | `G:\UnrealProjects\GameAnimationSample\Content\Characters\UEFN_Mannequin\Meshes\SK_UEFN_Mannequin.uasset` | **91** | 87 gemeinsam; **4 nur UEFN** (`attach`, `poi`, `prop_01`, `props_root`, alle unter `root`); **74 nur Manny** (alle Twist-/Korrektur-Helfer: `*_twistCor_*`, `*_correctiveRoot_*`, `thigh/upperarm/lowerarm_{bck,fwd,in,out}`, `clavicle_{out,pec,scap}`, `wrist_{inner,outer}`, `upperarm_{bicep,tricep}`, `spine_04_latissimus`, `thigh_twist_02`, `calf_twistCor_02`, `center_of_mass`, `interaction`). Eltern aller gemeinsamen Knochen identisch. Knochen-Reihenfolge anders (nur 2 gleiche Indexpositionen). |
| MetaHuman-Körper | `H:\ASH\Content\MetaHumans\Common\Female\Medium\NormalWeight\Body\metahuman_base_skel.uasset` | **354** | enthält 150 der 161 Manny-Knochen (fehlen: `ik_foot_*`, `ik_hand_*`, `ik_foot_root`, `ik_hand_root`, `ik_hand_gun`, `weapon_l/r`, `center_of_mass`, `interaction`); +204 eigene (Finger-Helfer, Zehen, `*_dyn`). Eltern identisch. |
| AAMS-Träger | `E:\Testprojekte\ActionAdventureMovement\...\SK_Mannequin.uasset` | **197** | = Manny 161 + 36 `*_end` + `attach`; Obermenge, Eltern identisch → „Manny-Träger“ stimmt. |

**Bindepose UEFN gegen Manny** (lokale Drehung je gemeinsamem Knochen, `rotdiff.py`): Mittel **10,4°**, 56 von 87 Knochen > 5°, **21 Knochen > 15°**: `hand_l/r` 25,3°, `thumb_01` 28,5°, `pinky_metacarpal` 28,4°, `index_02` 22,7°, `middle_01` 21,9°, `weapon_l/r` 20,7°, `spine_01` 18,4°, `ik_hand_l` 36°. Längen: Unterarm 27,3 vs 22,4 cm, Oberschenkel 43,3 vs 39,1, Rumpf pelvis–neck 57,0 vs 49,5, Becken 95,9 vs 93,1, Kopf 162,6 vs 152,0.
**Bindepose MetaHuman gegen Manny:** Mittel **3,7°**, nur 4 Knochen > 15° (`wrist_inner/outer` 43°, Helfer). Manny→MetaHuman ist also die „nahe“ Umrechnung, UEFN↔Manny die „ferne“.

Keines der vier Skelette hat `CompatibleSkeletons` eingetragen (Name fehlt in allen Namens-Tabellen). Epic selbst nutzt in GASP für Manny **keinen** Kompatibel-Eintrag, sondern den IK-Umrechner `RTG_UEFN_to_UE5_Mannequin` (Quelle `SKM_UEFN_Mannequin`, Ziel `SKM_Manny`) über `ABP_GenericRetarget` (`Blueprints/RetargetedCharacters/BP_Manny.uasset`).

**Urteil Frage 1:** „UEFN als kompatibles Skelett eintragen“ ist technisch möglich (Namen und Eltern passen), liefert aber **ohne Umrechnung sichtbar falsche Posen**: Hände 25°, Finger 20–28°, `spine_01` 18°, `weapon_r` 21° verdreht; Becken 2,8 cm tiefer, Rumpf 7,5 cm kürzer → Griffe/Sockel (`hand_rSocket`, `weapon_r`, `SOCKET_Shield`) sitzen schief, Füße sinken/schweben. Es bricht: Handhaltung und Griffe (am auffälligsten), Fingerstellung, Oberkörperneigung, Fußhöhe. Twist-Knochen brechen nicht (bleiben in Bindepose, Träger ist unsichtbar). Dazu: alle 33 Pose-Search-Schemata (`PSS_*`) und 169 Datenbanken hängen an `SK_UEFN_Mannequin` – ob der Motion-Matching-Knoten auf einem Manny-Mesh sauber sucht, ist nur im Editor prüfbar. **Es braucht IK-Umrechnung.**

### 1.2 UMPS-eigene Animationen (`H:\ASH\Content\Ash\Shared\BaseAssets\Animations`, 270 Dateien)

| Ordner | Dateien | Sequenzen | Montagen | Blendspaces | ABP/Sonstiges | Skelett |
|---|---|---|---|---|---|---|
| `UE5_Manny` | 171 | **120** | **40** | 7 (`BS_Mannequin_Loco`, `_Walk`, `_Crouching`, `BS_Manequin_Loco_Sprint`, `_Ladder`, `BS_Mannequin_Swim`, `_SwimFP`) | 4 ABP (`ABP_Human`, `ABP_SPFP_Manny_FirstPerson`, `ABP_LobbyCharacter`, `ABP_ModelViewer`) | `SK_Mannequin` (UE5) – **alle am Träger** |
| `UE4_Manny` | 69 | 57 | 8 | 4 | – | `UE4_Mannequin_Skeleton` – nicht am Träger |
| `Metahuman` | 29 | 16 Gesicht | 10 Gesicht | – | `ABP_Retarget_Metahuman`, `IK_Metahuman`, `RTG_UE5Manny_Metahuman` | `Face_Archetype_Skeleton` (Gesicht) |
| Wurzel | 1 | – | – | – | `C_EyeAnimation` (CurveFloat) | – |

Kategorien `UE5_Manny` (Sequenzen + Montagen):
- **Fortbewegung** ≈ 44: `A_Neutral_Stand_Idle_Loop`, Walk/Run/Crouch-Loops in 8 Richtungen, Sprint F/FL/FR, `Crouch_Idle`, `Unarmed_Crouch_Exit`, `Unarmed_Jump_Fall_Loop`, `A_Roll`/`AM_Roll` (Root Motion, DefaultSlot), `A_Pose_Slide`, `A_MantleSnapshot`, `A_ClimbingUp/Down_Ladder`, `A_Gliding_Loop`, 5 Blendspaces.
- **Schwimmen** 12: `A_Swim_Idle/Fwd/Bwd/L/R` + 5 `_FP` + 2 Blendspaces.
- **Liegen** 2: `A_Prone_Idle`, `A_Prone_Move`.
- **Werkzeuge/Fällen/Abbauen** ≈ 14: `Pickaxe_Attack_01`, `Pickaxe_HeavyAttack_01` (+2 AM, UpperBody), `A_Pose_Pickaxe`, `A_Pose_Hammer`, `A_Fishing_Idle/Move`, `Knife_Attack_01/02` (+2 AM), `Spear_Attack_01` (+AM), `A_Throw`/`AM_Throw`, `A_Throw_Aim_Spear`, Posen Spear/Spear_Aim/Knife/Holdable_Idle.
- **Schwert/Nahkampf** ≈ 15: `A_Attack_Sword_01–03` + `AM_Attack_Sword_01–03` (Root Motion, DefaultSlot), `A_Sword_Attack_01/02`, `AM_Sword_Attack_01/02`, `AM_Sword_HeavyAttack_01` (UpperBody), `A_SwordShield_Block` (+FP), `A_Pose_Sword`, `Punch_01/02` (+2 AM), `A_Punch_Idle`, `Unarmed_Idle_Ready/ReadyF`.
- **Bogen** 5: `A_Bow_Stance`, `A_Bow_Reload`/`AM_Bow_Reload`, `A_Pose_Bow`, `A_Pose_BowAim`.
- **Schusswaffen** ≈ 30: Pistol/Rifle/Shotgun/Revolver Fire/Reload/Equip/Dequip (+13 AM), ADS-Idles, 9 Waffenposen, Molotov-Posen.
- **Emotes/Dialog** ≈ 20: Wave, Thumbs_Up/Down, Emote_02, Dialogue_01/02, Eating, Healing, Surrender_Loop (+FP-Fassungen, +13 AM).
- **Ich-Sicht** 11 `*_FP`-Sequenzen + `BS_Mannequin_SwimFP` + eigenes ABP `ABP_SPFP_Manny_FirstPerson` (Linked Anim Layer in `ABP_Human`, Mesh `SKM_Manny_Simple`).
- **Fahrzeug** 1: `A_Passenger` (+ `BPI_VehicleSystem_GetPose` in `ABP_Human`).
- **Tod**: keine Sequenz; `ABP_Human` hat `Ragdoll`/`RagdollSnapshot` → Tod = Ragdoll.

Montagen-Slots (40 UE5): **33 `UpperBody`**, **7 `DefaultSlot`** (`AM_Attack_Sword_01–03`, `AM_Emote_02`, `AM_Roll`, `AM_Wave_FP`, `AM_Attack_Sword_*`). Root Motion gesetzt: `A_Attack_Sword_01–03`, `A_Roll`.
`ABP_Human` (3,2 MB) verweist direkt auf 26 Anim-Assets, Slots `DefaultSlot`/`UpperBody` (Name `LowerBody` vorhanden), Zustände Swimming, Prone, Ladder, Gliding, Vehicle, Ragdoll, Crouch, Leaning, Aiming Layer, Hand-IK, `CR_Mannequin_BasicFootIK`, Linked Anim Layer zum FP-ABP, Interfaces `BPI_CharacterAnimation`, `BPI_Holdable`, `BPI_VehicleSystem`.

**Was läuft weiter, was muss umgerechnet werden (Frage 2):**
- Weg A (kompatibles Skelett, Träger bleibt Manny): alle 171 UMPS-Assets unverändert; die GASP-Clips laufen dafür verdreht (1.1).
- Weg B (Träger → UEFN): **alle 171 `UE5_Manny`-Assets betroffen**, nicht „rund 50 Montagen“: 120 Sequenzen umrechnen (IK-Umrechner UE5→UEFN existiert nicht, nur die Gegenrichtung; müsste gebaut werden), 7 Blendspaces neu anlegen, 40 Montagen neu auf die umgerechneten Sequenzen zeigen, 4 ABP auf das neue Skelett umhängen (`ABP_Human`, FP-ABP, Lobby, ModelViewer), `CR_Mannequin_BasicFootIK` neu, Sockel (`hand_rSocket`, `foot_l/r_Socket`, `SOCKET_Shield`, `weapon_r_muzzle`, virtuelle Knochen `VB hand_l/r`, `VB ik_hand_gun`) auf `SKM_UEFN_Mannequin` übertragen und wegen der 25°-Handdrehung neu ausrichten. Dazu MetaHuman-Kette umhängen (1.3). UE4 (69) und Gesicht (26) unberührt.
- Weg C (GASP → Manny): 1 970 GASP-Sequenzen + 143 Montagen umrechnen, 169 Datenbanken + 33 Schemata neu; UMPS unberührt.
- Weg D (Puppe, siehe 1.4): **0** UMPS- und **0** GASP-Animationen umrechnen.

Gute UMPS-Animationen, die der Bericht übersieht oder gefährdet: Schwimmen (12 Clips + 2 Blendspaces, davon 5 Ich-Sicht) nennt der Bericht als „UMPS Zustand Swimming“ pauschal; Liegen (2), Leiter (2 + Blendspace), Gleiten, Fahrzeug-Pose, `A_MantleSnapshot`, Rolle mit Root Motion, die 11 Ich-Sicht-Clips und das eigene FP-ABP fehlen in der Aufzählung ganz. Alle hängen an `SK_Mannequin` (UE5) → bei Weg B jeweils Umrechnung oder Verlust.

### 1.3 MetaHuman-Kette

- `ABP_Retarget_Metahuman.uasset`: `AnimNode_RetargetPoseFromMesh`, Quelle `ERetargetSourceMode::ParentSkeletalMeshComponent`, `IKRetargeterAsset` = **`RTG_UE5Manny_Metahuman`** (nicht `RTG_metahuman`).
- `RTG_UE5Manny_Metahuman.uasset`: Quelle `SKM_Manny` / `IK_Mannequin` (`.../UE5/Rigs/IK_Mannequin`), Ziel **`/Game/MetaHumans/Oskar/Male/Tall/NormalWeight/Body/m_tal_nrw_body`** / `IK_Metahuman`; Ops PelvisMotion, FKChains, RunIKRig, AlignPoleVector, SpeedPlanting, StrideWarping. Zielskelett `/Game/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel`.
- `RTG_metahuman` liegt in H:\ASH unter `/Game/MetaHumans/Common/Common/` (Epics Common-Asset, auch in GASP) – es ist **nicht** Teil der UMPS-Kette; der Bericht nennt den falschen Namen.
- GASP: `RTG_UEFN_to_Metahuman_nrw` (Ziel `m_med_nrw_body_mocap`) und `_ovw` (Ziel `f_med_ovw_body_mocap`) + `IK_Metahuman_Retarget`, genutzt von `ABP_GenericRetarget` (mit BlendToSource für Hände). Vorhanden, wie im Bericht.
- `MH_Ash_M` (`G:\Game\Ash\Content\MetaHumans\MH_Ash_M`): **kein fester Körpertyp** (`m_tal_nrw`/`m_med_nrw`), sondern MetaHuman-Creator-Körper (parametrisch): Mesh `SKM_MH_Ash_M_BodyMesh`, Skelett **`/MetaHumanCharacter/Female/Medium/NormalWeight/Body/metahuman_base_skel`** (Plugin-Inhalt). Das ist ein **anderes USkeleton-Asset** als Oskars `/Game/MetaHumans/Common/.../metahuman_base_skel` (gleiche 354 Knochennamen). Gesicht: `/Game/MetaHumans/Common/Face/Face_Archetype_Skeleton` = gleicher Pfad wie in H:\ASH → die 26 UMPS-Gesichts-Clips passen.
- Plugin `MetaHumanCharacter`: in `G:\Game\Ash\Ash.uproject` aktiv, in `H:\ASH\Ash.uproject` **nicht** (`EnabledByDefault: false` im uplugin) → ohne Plugin verliert `SKM_MH_Ash_M_BodyMesh` in H:\ASH sein Skelett. `ABP_Retarget_Metahuman` ist an Oskars Skelett gebunden → für den MH_Ash_M-Körper braucht es Plugin + Kompatibel-Eintrag oder Skelett-Umhängen des Körpers. Der Umrechner arbeitet nach Knochennamen (läuft), aber die Retarget-Pose ist `m_tal_nrw` → Beckenhöhe/Füße am Creator-Körper prüfen (Lehre 86 cm). GASPs `_nrw`-Umrechner passt grob (normalgewichtig), gleiche Prüfung.

### 1.4 Kopplung des GASP-Anim-Blueprints (Byte-Suche `G:\UnrealProjects\GameAnimationSample\Content\Blueprints`, 176 Dateien)

| Gesucht | Treffer |
|---|---|
| `SandboxCharacter_CMC_ABP` | `BP_NotifyState_EarlyTransition`, `SandboxCharacter_CMC`, `SandboxCharacter_CMC_ABP`; außerhalb: 5 Chooser `CHT_CMCCharacterAnimations`, `CHT_PoseSearchDatabases` (+`_Dense`, `_Sparse`, `_ExtremeSparse`) unter `Characters/UEFN_Mannequin/Animations` |
| `BPI_SandboxCharacter_Pawn` | 11: `AC_TraversalLogic`, `STT_SetCharacterInputState`, `BP_NotifyState_MMI_MotionWarping`, `BP_NotifyState_MontageBlendOut`, `CameraDirector_SandboxCharacter`, `SandboxCharacter_CMC`, `_CMC_ABP`, `_Mover`, `_Mover_ABP`, `_Mover_Ragdoll` |
| `BPI_SandboxCharacter_ABP` | 8: `AC_TraversalLogic`, `BP_NotifyState_EarlyTransition`, `BP_NotifyState_MMI_IK`, `_CMC_ABP`, `_Mover_ABP`, `_Mover_Ragdoll`, `AC_SmartObjectAnimation` |
| `S_CharacterPropertiesForAnimation` | 7: `BP_NotifyState_MontageBlendOut`, `BPI_SandboxCharacter_Pawn`, `S_…`, `_CMC`, `_CMC_ABP`, `_Mover`, `_Mover_ABP` |

- `BPI_SandboxCharacter_Pawn` Funktionen: `Get_PropertiesForAnimation`, `Get_PropertiesForCamera`, `Get_PropertiesForTraversal`, `Get_PropertiesForRagdoll`, `Get_MMIResult`, `IsPlayingRootMotion`, `Set_IsPlayingRootMotion`, `Set_CharacterInputState`, `Set_PhysicsProfile`, `AddTarget`, `RemoveTarget`. `S_CharacterPropertiesForAnimation` hat **19 Felder**: ActorTransform, AimingRotation, BasedMovementDelta, CurrentMaxAcceleration, CurrentMaxDeceleration, Gait, GroundLocation, GroundNormal, InputAcceleration, InputState (5 Wants-Flags), JustLanded, LandVelocity, MovementDirection, MovementMode, OrientationIntent, RotationMode, Stance, SteeringTime, Velocity.
- `BPI_SandboxCharacter_ABP` (vom ABP implementiert, von Notifies und `AC_TraversalLogic` aufgerufen): `Get_Gait`, `Get_Trajectory`, `Get_PoseHistory`, `Get_InteractionTransform`, `Set_InteractionTransform`, `Set_NotifyTransition_ReTransition/ToLoop`, `Update_MMIConstraints`.
- `SandboxCharacter_CMC_ABP` verweist **nicht** auf die Klasse `SandboxCharacter_CMC`; Zugriff läuft über `TryGetPawnOwner` → `K2Node_DynamicCast_AsBPI_Sandbox_Character_Pawn`. Das Interface auf `ThirdPersonCharacter` genügt dem ABP. Die 5 Chooser binden aber die Kontextklasse `SandboxCharacter_CMC_ABP` (Lehre 11.10. bestätigt). Der ABP importiert `/Script/Mover`, `/Script/MovieSceneAnimMixer`, `/Script/PoseSearch`, `/Script/Chooser`, `/Script/BlendStack`, `/Script/AnimationWarpingRuntime`, `/Script/CurveExpression`, `/Script/DrawDebugLibrary` → diese Plugins müssen in H:\ASH an, **auch Mover**. Das Füllen der 19 Felder steckt in `SandboxCharacter_CMC` (`UpdateMovement_PreCMC`, `CalculateDirection`, `GetDesiredGait`, `CalculateMaxSpeed/Acceleration/BrakingDeceleration/GroundFriction`, `OnLanded`, `Curve_StrafeSpeedMap`) und muss nach `ThirdPersonCharacter` portiert werden (≈ 1 Tag, nicht „abbilden“).

**Ist „GASP-ABP unverändert als Linked Anim Graph in `ABP_Human`“ realistisch?** Nur mit Einschränkungen:
1. Ein Linked Anim Graph verlangt dasselbe oder ein kompatibles Skelett wie der Besitzer – `SK_UEFN_Mannequin` gegen `SK_Mannequin` → geht **nur nach Weg A oder B**, nicht eigenständig.
2. Notifies der GASP-Clips (`EarlyTransition`, `MMI_IK`, `MMI_MotionWarping`, `MontageBlendOut`) rufen `BPI_SandboxCharacter_ABP` auf der **besitzenden** Anim-Instanz (= `ABP_Human`) → laufen ins Leere, außer Propagation ist an und das Interface wird in `ABP_Human` nachgebaut.
3. `AC_TraversalLogic` holt `GetAnimInstance` der Mesh (= `ABP_Human`) und spielt UEFN-Traversal-Montagen auf dem Träger → wieder Weg A/B nötig.
4. Namensgleichheit `E_MovementMode` (UMPS `/Game/Ash/Core/Enums/` ↔ GASP `/Game/Blueprints/Data/`) wie `E_Stance` am 11.10.

**Schonendere Alternative (Weg D, „Puppe“):** unsichtbare `SKM_UEFN_Mannequin`-Komponente an `ThirdPersonCharacter` mit **unverändertem** `SandboxCharacter_CMC_ABP` (Chooser zufrieden, Notifies und Interface bleiben intern), `ThirdPersonCharacter` implementiert `BPI_SandboxCharacter_Pawn`, `MotionWarping` + `AC_TraversalLogic` als Bauteile; `ABP_Human` bekommt vor seinen Zustandsautomaten einen `RetargetPoseFromMesh`-Knoten (Quelle Puppe, Umrechner **`RTG_UEFN_to_UE5_Mannequin` liegt fertig in GASP**) als Bodenbewegungs-Pose; Swimming, Prone, Ladder, Gliding, Vehicle, Ragdoll, Overlay, Aiming, Hand-IK, Slots, Ich-Sicht bleiben wie heute; MetaHuman folgt wie heute über `RTG_UE5Manny_Metahuman`. Das ist Epics eigenes Muster (`BP_Manny`) und das der Probe vom 11.10. Kosten: eine zweite Laufzeit-Umrechnung je Spielerfigur, Tick-Reihenfolge Träger nach Puppe, null umgerechnete Animationen.

### 1.5 Frühere Lehren (gasp-probe-bericht 11.10., `gasp.md`, `metahuman-retarget-lessons.md`), die im Bericht fehlen

Im Bericht nur erwähnt: Chooser-Klassenbindung, Puppe als Notlösung, Becken 86 cm, Mittelhand-Ketten. **Fehlen:**
- `RetargetPoseFromMesh` liefert bis zum ersten Update T-Pose (Quelle bei InitializeAnimation noch nicht angemeldet).
- Bein-Kette des Umrechners bis zum Fußballen, sonst Einsinken/abgeknickter Fuß.
- **Tick-Reihenfolge**: Körper muss nach der Puppe ticken (`AddTickPrerequisiteComponent`), sonst 1–2 Bilder 90° verdreht, Fuß bis 104 cm daneben.
- Drehrate am Boden 540°/s statt sofort (sonst Schief-/Rückwärtslaufen); UMPS dreht wie ESRPG zur Kamera? – nicht geprüft, gleiche Falle möglich.
- Fußschritt-Brücke: GASPs `BP_AnimNotify_FoleyEvent_*` → UMPS `AN_Footstep` (eine Elternklasse statt 1 970 Clips).
- Enum-Namenskonflikt (damals `E_Stance`, jetzt zusätzlich `E_MovementMode`).
- Der GASP-ABP verlangt die Plugins Mover und MovieSceneAnimMixer (bestätigt: `/Script/Mover` im 5.8-CMC-ABP) – der Bericht schreibt „Mover wird nicht gebraucht“.
- Root-Motion-Op des Umrechners muss auf `root` zielen (sonst Becken am Boden, „Nachthemd“); Umrechnungs-Läufe nie Container überschreiben (`_MH1`-Falle); erst Knochenhöhen messen, dann beheben.
- Koop: Trajektorie der Fremdspieler, 11.10. „ok“ im Zwei-Fenster-Test der Puppe – der Bericht veranschlagt neu 1 Tag Glättung, nennt den bestandenen Test nicht.

---

## 2 (a) Behauptungen des Berichts gegen Befund

| Behauptung im Bericht | Befund | Beleg | Urteil |
|---|---|---|---|
| Weg A: UEFN als kompatibles Skelett, „gleiche Knochennamen, andere Proportionen … GASP-Clips laufen direkt auf dem Manny-Träger, kleine Fußfehler per IK; billigster Weg“ | 87/91 Namen gleich, aber Bindepose-Drehungen Mittel 10,4°, Hände 25°, Finger bis 28°, `spine_01` 18°; nicht nur Proportionen. Epic nutzt für Manny einen IK-Umrechner, kein Kompatibel-Eintrag. | `rotdiff.py` auf `SK_Mannequin.uasset` (H:\ASH) und `SK_UEFN_Mannequin.uasset`; `BP_Manny.uasset` → `ABP_GenericRetarget`, `RTG_UEFN_to_UE5_Mannequin` | **zu optimistisch** – Hände/Griffe brechen; Probe-Halbtag wird scheitern oder Hand-Umrechnung erzwingen |
| Risiko „Kompatibles Skelett verbiegt Pose-Suche oder Füße: mittel“ | 33 Schemata + 169 Datenbanken an `SK_UEFN_Mannequin`; Bindepose-Abstand groß | `gasp_count.py`: `PSS_` 33, `PSD_` 169, alle mit `/SK_UEFN_Mannequin` | **zu optimistisch** (hoch) |
| Weg B: „rund 50 UMPS-Montagen mit dem IK-Umrechner UE5→UEFN umrechnen (GASP liefert den Umrechner in Gegenrichtung) … 1 Tag Mehrarbeit“ | Betroffen: 120 Sequenzen, 7 Blendspaces, 40 Montagen, 4 ABP, Control Rig, Sockel/virtuelle Knochen; Umrechner UE5→UEFN muss erst gebaut werden; Hände 25° anders → Griffe neu | `anims_class.tsv`; `SK_Mannequin`-Namens-Tabelle (Sockel); nur `RTG_UEFN_to_UE5_Mannequin` vorhanden | **zu optimistisch** (eher 3–4 Tage, dazu Handtest aller Griffe) |
| „nur rund 50 Montagen hängen am Träger“ | 171 Assets hängen an `SK_Mannequin` (UE5): 120 Seq + 40 AM + 7 BS + 4 ABP. UE4-Montagen (8) hängen am UE4-Skelett, Gesichts-Montagen (10) am Gesichtsskelett | `classify.py`-Spalte Skelett | **falsch** (Zählung mischt drei Skelette) |
| „Die MetaHuman-Kette (`ABP_Retarget_Metahuman`, `RTG_metahuman`) bleibt in jedem Fall unverändert“ | Kette ist `ABP_Retarget_Metahuman` → `RTG_UE5Manny_Metahuman` (Quelle `SKM_Manny`); bei Weg B muss sie auf `RTG_UEFN_to_Metahuman_nrw` umgehängt werden (steht im Bericht selbst in Nahtstelle 1). `RTG_metahuman` ist ein anderes Asset. | Namens-Tabellen `ABP_Retarget_Metahuman.uasset`, `RTG_UE5Manny_Metahuman.uasset` | **falsch** für Weg B, Name falsch; stimmt für A und D |
| MetaHuman folgt zur Laufzeit; `MH_Ash_M` ersetzt Oskar, Kette unverändert | `MH_Ash_M`-Körper hängt am Plugin-Skelett `/MetaHumanCharacter/...`, Oskar am `/Game/MetaHumans/Common/...`; Plugin in H:\ASH aus; Retarget-Pose `m_tal_nrw` vs Creator-Körper | `SKM_MH_Ash_M_BodyMesh.uasset`, `m_tal_nrw_body.uasset`, `Ash.uproject` beider Projekte, `MetaHumanCharacter.uplugin` | **offen / zu optimistisch** – u2/u3 brauchen Plugin + Skelett-Zuordnung; Beckenhöhe prüfen |
| „GASPs ABP als verknüpften Anim-Graph in `ABP_Human` einhängen … Interface `BPI_SandboxCharacter_Pawn` auf UMPS-Werte abbilden“ | ABP ist nur ans Interface gekoppelt (stimmt), aber: Linked Graph braucht kompatibles Skelett (= Weg A/B), Notifies/Traversal rufen `BPI_SandboxCharacter_ABP` auf `ABP_Human`, 19 Felder müssen aus `SandboxCharacter_CMC`-Logik portiert werden | `SandboxCharacter_CMC_ABP.uasset` (kein `SandboxCharacter_CMC`-Verweis, `DynamicCast_AsBPI_…`), `BPI_SandboxCharacter_ABP.uasset`, `S_CharacterPropertiesForAnimation.uasset` | **zu optimistisch** – Puppe (Weg D) ist der realistische Weg, nicht die Notlösung |
| „Interface: Geschwindigkeit, Beschleunigung, Gangart, Haltung, Bodenkontakt“ | 19 Felder + 5 Input-Flags + weitere 10 Interface-Funktionen | s. o. | **zu optimistisch** (Umfang) |
| „Mover wird nicht gebraucht“ / „Mover bleibt außen vor“ | `SandboxCharacter_CMC_ABP` importiert `/Script/Mover` und `/Script/MovieSceneAnimMixer` → Plugins müssen an (Lehre 11.10.) | Namens-Tabelle CMC-ABP | **falsch** (Plugin an, Mover-Pawn ungenutzt) |
| Plugins fehlen: PoseSearch, Chooser, MotionWarping, AnimationWarping, AnimationLocomotionLibrary, BlendStack, CurveExpression | stimmt; zusätzlich Mover, MovieSceneAnimMixer, DrawDebugLibrary, GameplayTags (Engine) | `H:\ASH\Ash.uproject` (14 Plugins, keines davon) | **stimmt**, unvollständig |
| UMPS-Zahlen 171/40, 69/8, 29/10 | bestätigt | `anims_class.tsv` | **stimmt** |
| `ABP_Human`: Swimming, Crouch, Sprint, Ragdoll, Overlay, Fahrzeug, Slots DefaultSlot/UpperBody | bestätigt; dazu Prone, Ladder, Gliding, Hand-IK, Control Rig Fuß-IK, Linked Anim Layer FP | Namens-Tabelle `ABP_Human.uasset` | **stimmt**, unvollständig (Liegen/Leiter/Gleiten/Ich-Sicht nicht als gefährdet genannt) |
| GASP: 2050 Sequenzen, 155 Datenbanken, 15 Chooser, 143 Montagen | nach Dateinamen: 1 970 Sequenzen/Posen, 169 `PSD_`, 33 `PSS_`, 143 Montagen, 14 `CHT_` + 1 Chooser in Blueprints | `find` unter `Characters/UEFN_Mannequin/Animations` (2 345 Dateien) | **stimmt in der Größenordnung** |
| Koop: Fremdspieler-Trajektorie offen, 1 Tag Glättung | Probe 11.10. Handtest 3: Koop (2 Fenster, Listen-Server) „ok“ mit Puppe | `2026-10-11-gasp-probe-bericht.md`, Handtest 3 | **zu pessimistisch**, Beleg nicht genannt |
| Chooser verlangen genau `SandboxCharacter_CMC_ABP` | bestätigt (5 Chooser referenzieren die Klasse) | grep `CHT_*.uasset` | **stimmt** |
| Epic geht für MetaHuman Weg 1 (Laufzeit, Kellan) | bestätigt (`RTG_UEFN_to_Metahuman_nrw/ovw`, `ABP_GenericRetarget`) | Dateien unter `MetaHumans/Common/Common/Rigs` | **stimmt** |
| AAMS: Manny-Träger | 197 Knochen = Manny + `_end` + `attach`, Obermenge | `refskel.py` | **stimmt** |
| Aufwand Schritt 2 „2–3 Tage, kann auf 4 wachsen“ | mit Weg A/B plus Interface-Port, Notify-Routing, Enum-Konflikt, Plugins, Tick-Reihenfolge eher 4–5; mit Weg D 2–3 | 1.4, 1.5 | **zu optimistisch** für A/B, stimmt für D |

## 3 (b) Eigene Schätzung: Was geht kaputt / muss umgerechnet werden

| Weg | UMPS-Animationen betroffen | GASP-Animationen betroffen | Weitere Brüche |
|---|---|---|---|
| **A** kompatibles Skelett (Träger Manny, Linked Graph) | 0 umrechnen; aber 40 Montagen + Posen laufen weiter nur auf UMPS-Zuständen | 0 umrechnen, **alle ≈ 2 100 GASP-Clips laufen verdreht** (Hände 25°, Finger 20–28°, `spine_01` 18°, Becken −2,8 cm); 169 Datenbanken auf fremdem Skelett ungeprüft | Griffe/Sockel am Träger schief → MetaHuman greift schief; Notify-/Traversal-Routing; Mover-Plugin trotzdem an |
| **B** Träger UEFN | **171** (120 Seq umrechnen, 7 BS neu, 40 AM neu zeigen, 4 ABP umhängen); Umrechner UE5→UEFN erst bauen; 10 Sockel + 3 virtuelle Knochen übertragen und wegen Handdrehung neu ausrichten; Control Rig neu | 0 | MetaHuman-Kette auf `RTG_UEFN_to_Metahuman_nrw` umhängen (Retarget-Pose für `MH_Ash_M` neu), Ich-Sicht-ABP und `SKM_Manny_Simple` ebenfalls; Handtest aller Werkzeug-/Waffengriffe |
| **C** GASP auf Manny | 0 | **1 970 Seq + 143 Montagen umrechnen, 169 Datenbanken + 33 Schemata neu bauen**, 5 Chooser prüfen | Root-Motion-Op auf `root`, `_MH1`-Falle, Stunden Indexbau; entfällt laut S7even |
| **D** Puppe (UEFN-Puppe + unverändertes GASP-ABP → `RetargetPoseFromMesh` in `ABP_Human`) | **0** | **0** | zweite Laufzeit-Umrechnung (Umrechner liegt fertig in GASP), Tick-Reihenfolge, Interface mit 19 Feldern auf `ThirdPersonCharacter`, Fußschritt-Brücke, Enum-Konflikt, Plugins (inkl. Mover) |

Schäden an Griffen zählen doppelt: Schwert (15 Clips), Werkzeuge (14), Bogen (5), Schusswaffen (30) hängen alle an `hand_r`/`hand_l`-Sockeln des Trägers – bei A sofort, bei B nach jeder Umrechnung neu prüfen.

## 4 (c) Empfehlung: schonendster Weg

**Weg D (Puppe), nicht A und nicht B.** Begründung mit Belegen:
1. Null Umrechnung von UMPS- (171) und GASP-Animationen (≈ 2 100); alle 40 Montagen, 7 Blendspaces, Slots, Zustände Swimming/Prone/Ladder/Gliding/Vehicle/Ragdoll, Ich-Sicht-ABP und die MetaHuman-Kette `RTG_UE5Manny_Metahuman` bleiben byte-gleich – genau das Ziel des Besitzers.
2. Der Umrechner UEFN→Manny ist Epics eigener (`RTG_UEFN_to_UE5_Mannequin`, 5.8), der Weg ist Epics Muster für Manny/Quinn (`BP_Manny` → `ABP_GenericRetarget`) und wurde am 11.10. mit MetaHuman im Koop bestanden.
3. Der GASP-ABP bleibt unverändert als Anim-Klasse der Puppe → Chooser-Klassenbindung, Notify-Interface (`BPI_SandboxCharacter_ABP`) und `AC_TraversalLogic` funktionieren ohne Nachbau; nur `BPI_SandboxCharacter_Pawn` (19 Felder) wird auf `ThirdPersonCharacter` gebaut.
4. Bindepose Manny↔MetaHuman weicht nur 3,7° ab (bestehende Kette), UEFN↔Manny 10,4° – die „ferne“ Umrechnung übernimmt Epics IK-Umrechner statt eines Kompatibel-Eintrags.
Preis: eine zweite Umrechnung je Spieler (Puppe→Träger→MetaHuman, NPCs nicht betroffen), Tick-Reihenfolge Puppe → Träger → MetaHuman-Teile (Lehre 11.10.), Fußschritt-Brücke, Plugins inkl. Mover/MovieSceneAnimMixer. Weg B nur, wenn S7even die Puppe im Play ablehnt; dann 171 Assets und die MetaHuman-Kette einplanen, nicht „50 Montagen“.

Reihenfolge-Hinweis zu U5 u1–u3: vor dem Umzug von `MH_Ash_M` Plugin `MetaHumanCharacter` in H:\ASH aktivieren oder den Körper auf `/Game/MetaHumans/Common/.../metahuman_base_skel` umhängen; sonst greift `ABP_Retarget_Metahuman` nicht.

## 5 (d) Offene Punkte, nur im Editor prüfbar
1. Verhält sich `RetargetPoseFromMesh` in `ABP_Human` mit Puppe korrekt in Koop (Fremdspieler-Puppe tickt, Pose-History aus repliziertem Tempo)?
2. Motion-Matching-Knoten mit Chooser läuft auf der Puppe ohne `SandboxCharacter_CMC`-Klasse (nur Interface) – im 11.10. mit angepasstem ABP, jetzt unverändert prüfen.
3. Retarget-Pose `RTG_UE5Manny_Metahuman` am `MH_Ash_M`-Creator-Körper: Beckenhöhe (Soll ≈ 86 cm), Fußballen, Mittelhand-Ketten.
4. `SKM_MH_Ash_M_BodyMesh` nach Umzug: Skelett-Zuordnung (Plugin-Skelett vs Oskar-Skelett), Kompatibel-Eintrag nötig?
5. Ob `ABP_Human` den Träger bei vorhandenem MetaHuman verbirgt (Has Metahuman) – Puppe zusätzlich `HiddenInGame`, aber Tick/Pose aktiv (`VisibilityBasedAnimTickOption`).
6. Pose-Search-Datenbanken: Indexbau-Dauer in H:\ASH, Grafikspeicher mit zwei Fenstern.
7. UMPS-Drehlogik (zur Kamera vs Laufrichtung) gegen GASPs `RotationMode`; Drehrate 540°/s.
8. Leistung: zwei Umrechnungen je Spielerfigur in Bildern/s messen (11.10.: eine Umrechnung kostenneutral).
