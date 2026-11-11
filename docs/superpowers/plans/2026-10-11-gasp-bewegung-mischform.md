# GASP-Bewegung als Mischform – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Die Spielfigur bewegt sich mit GASP (Motion Matching), alles andere – Gegenstands-Haltungen, Angriffe, Block, Schwimmen, Tod, Ich-Sicht – läuft unverändert über ESRPG/Ash.

**Architecture:** Eine versteckte GASP-Puppe (UEFN-Modell mit GASPs `SandboxCharacter_CMC_ABP`) hängt an `BP_AshPlayerCharacter`. Ein neuer Animations-Blueprint `ABP_AshPlayer_MH` (Kopie von `ABP_Jess_MH`) rechnet die Puppen-Pose auf den MetaHuman um und setzt sie **nur** in der Haupt-Zustandsmaschine (Stehen/Gehen, Ducken, Sprung) statt der Jess-Mischräume ein; Haltungsschichten, Slots, Zielen, Tod und Ich-Sicht-Kette bleiben. Drehung „wie Souls“: frei in Laufrichtung (GASP), zur Kamera bei Anvisieren, Bogen-Zielen, Blocken und Ich-Sicht.

**Tech Stack:** UE 5.8, GASP 5.8 (PoseSearch, Chooser, …), Unreal-MCP (Blueprint-DSL über `http://127.0.0.1:8000/mcp`), Editor-Python über `Tools/ue_remote.py`, Play-Prüfungen über `Tools/run_check.sh`.

**Spec:** Entscheidungen und Messungen in `docs/archiv/vor-umps/analysis/2026-10-11-gasp-probe-bericht.md` (Probe, Handtests 1–3) und `docs/analysis/2026-10-11-animations-kapitel-stand.md` §6 (S7even: „mach alles gasp“, Drehung „wie Souls“).

## Global Constraints

- Spieler-Animationen nur über `DT_AshAnimations_Player` (MetaHuman), nie `DT_Animations_Player` (Jess).
- `ABP_Jess_MH` bleibt unverändert (Banditen/Altbestand); gebaut wird eine Kopie.
- ESRPG-Kopplungen bleiben intakt: Schrittgeräusche, Ausdauer beim Sprinten, Blick/Aim, Haltungen, Slots `Shooting`/`Blocking`/`StateSlot`/`UpperBody`/`DefaultSlot`/`RightHand`/`LeftHand`. Kein Mover-Pawn.
- Körper rechnet **nach** der Puppe (`AddTickPrerequisiteComponent`), sonst 90°-Verdreher nach Richtungswechseln (Messung 11.10.).
- Drehrate am Boden 540°/s, in der Luft 200°/s; Beschleunigung 800, Bodenreibung 5, Bremsen 500 mit Eingabe / 2000 ohne (GASP-Werte); Gangart nach ESRPG-Tempi (Gehen ≤ 300, Laufen ≤ 520, darüber Sprint).
- Neue Ash-Dateien nur in dem Ordner, den S7even freigibt (Vorschlag: `/Game/Ash/Characters/Animations/GASP/`).
- `Ash/Content/Vendor/` ist git-ignoriert: alles, was an GASP angepasst wird, muss per Skript wiederholbar sein (Quelle `G:/UnrealProjects/GASP_Umzug`).
- Vor jedem Skript, das Blueprints schreibt oder kompiliert: PIE-Prüfung (`get_pie_worlds(False)` leer). Höchstens 3 Zwei-Spieler-Läufe je Sitzung, Play-Prüfungen nur bei eingeschaltetem Bildschirm, ≤ 5 am Stück.
- Vor Ash-Editor-Zugriff dem Chat „Asset-Wechsel“ Bescheid geben und „frei“ abwarten; Lager und Ash nie gleichzeitig offen.
- Kein `git stash`; nach jedem Task commit (nur eigene Dateien), Push nur mit S7evens Ja.

## Review Focus

1. **Mitspieler (Koop):** Auf dem zweiten Rechner/Fenster bekommt die Puppe keine Beschleunigung repliziert → Mitspieler könnten gleiten oder Start/Stopp verlieren. Erwartet: Körper-Fuß schwingt beim gehenden Mitspieler wie beim eigenen (Task 6, Teil `koop`).
2. **Gegenstand in der Hand beim Laufen:** Fackel/Schwert/Werkzeug müssen in der richtigen Oberkörper-Haltung bleiben, während die Beine GASP laufen. Erwartet: rechte Hand relativ zum Becken wie bei der alten Figur ±10 cm (Task 3, Teil `haltung`).
3. **Angriff/Block während der Bewegung:** Hiebe laufen über Slot `Shooting`, Block über `Blocking` – die Kopie muss sie weiter abspielen. Erwartet: Hand bewegt sich ≥ 15 cm beim Hieb über `Shooting` (Task 3).
4. **Übergang Wasser ↔ Land:** Schwimmen bleibt ESRPG; beim Rauskommen darf kein GASP-Stehen über dem Wasser hängen bleiben, das nicht auch die alte Figur zeigt (Beckenrand-Fehler gehört zum Wasser-Thema). Erwartet: im Modus Schwimmen spielt der Zustand `Swimming` (Task 3, Teil `wasser`).
5. **Tod, Schlafen, Am-Boden-Liegen:** Die Tod-Zustandsmaschine und Schlaf-Montagen liegen außerhalb der Haupt-Zustandsmaschine und müssen weiter greifen. Erwartet: nach `Death` liegt der Körper (Becken < 40 cm über dem Boden) (Task 6).

---

## Datei-Übersicht

| Datei | Aufgabe |
|---|---|
| `Tools/archiv-altes-ash/gasp_setup.py` (neu, aus `gasp_spike_rtg.py`/`gasp_spike_char.py` gekürzt) | Puppe + Umrechner für die echte Figur anlegen, wiederholbar |
| `Tools/archiv-altes-ash/gasp_bewegung.mjs` (neu, aus `gasp_spike.mjs`) | DSL-Schritte: `gehirn` (GASP-ABP liest die Figur), `abp` (Kopie umbauen), `drehung` (Souls-Regel), `schritte` (Fußschritt-Brücke) |
| `Tools/archiv-altes-ash/gasp_vendor_patch.py` (neu) | Wiederholbare Anpassungen an `Vendor/GASP` (Enum umbenennen) |
| `Tools/archiv-altes-ash/check_gasp_bewegung.py` (neu, aus `check_gasp_spike.py`) | Play-Prüfung mit Teilen `laufen`, `lenken`, `haltung`, `kampf`, `wasser`, `koop`, `tod` |
| `Ash/Ash.uproject`, `Ash/Config/DefaultEngine.ini` | 10 GASP-Plugins, GASP-Konsolenvariablen (Stand Zweig `spike-gasp`) |
| `docs/reference/gasp-einbau.md` (neu) | Wie `Vendor/GASP` wiederhergestellt und gepatcht wird; Aufbau der Mischform |
| `/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH` | Kopie `ABP_Jess_MH` mit GASP-Grundbewegung |
| `/Game/Ash/Characters/Animations/GASP/RTG_AshUEFN_To_MH`, `IK_AshUEFN` | Umrechner Puppe → MetaHuman (Kopie der Probe) |
| `/Game/Ash/Characters/Player/BP_AshPlayerCharacter` | Puppe, Reihenfolge, Drehung, Bewegungswerte |

Die Probe (`/Game/Ash/Dev/Spike/GASP`, Zweig `spike-gasp`) bleibt als Vorlage liegen, bis Task 6 bestanden ist.

---

### Task 1: GASP-Grundlage fest in Ash

**Files:**
- Modify: `Ash/Ash.uproject`, `Ash/Config/DefaultEngine.ini`
- Create: `Tools/archiv-altes-ash/gasp_vendor_patch.py`, `Tools/archiv-altes-ash/gasp_bewegung.mjs` (Schritt `gehirn`), `docs/reference/gasp-einbau.md`
- Test: `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `grundlage`)

**Interfaces:**
- Produces: GASP-Enum heißt `E_GASPStance` (Pfad `/Game/Vendor/GASP/Blueprints/Data/E_GASPStance` – genauer Pfad aus Schritt 2 übernehmen); `gasp_bewegung.mjs gehirn` setzt `Update_PropertiesFromCharacter` in `SandboxCharacter_CMC_ABP`; Konsolenvariablen wie Zweig `spike-gasp`.

- [ ] **Schritt 1: Plugins und Konsolenvariablen übernehmen.** `git show spike-gasp:Ash/Config/DefaultEngine.ini > Ash/Config/DefaultEngine.ini`; in `Ash/Ash.uproject` die 10 Plugins aus `git show spike-gasp:Ash/Ash.uproject` ergänzen, S7evens `ElectronicNodes` behalten (Merge-Skript wie am 11.10.: Plugin-Liste der Zweig-Fassung + fehlende Einträge der Arbeitskopie). Prüfen: `git diff Ash/Ash.uproject` zeigt nur die 10 neuen Einträge.
- [ ] **Schritt 2: Enum-Namensgleichheit lösen.** `Tools/archiv-altes-ash/gasp_vendor_patch.py` (Editor offen, kein Play):

```python
"""Wiederholbare Anpassungen an Vendor/GASP (git-ignoriert). Aufruf: ue_remote.py "G:/Game/Tools/archiv-altes-ash/gasp_vendor_patch.py" --project Ash"""
import unreal

TAG = "ASH-GASPPATCH"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("PIE läuft")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
flt = unreal.ARFilter(package_paths=["/Game/Vendor/GASP"], recursive_paths=True,
                      class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "UserDefinedEnum")])
hits = [a for a in ar.get_assets(flt) if str(a.asset_name) in ("E_Stance", "E_GASPStance")]
if not hits:
    raise RuntimeError(f"{TAG}: GASP-Enum E_Stance nicht gefunden")
a = hits[0]
if str(a.asset_name) == "E_Stance":
    old = str(a.package_name)
    new = old.rsplit("/", 1)[0] + "/E_GASPStance"
    # ESRPG hat ebenfalls ein E_Stance -> DSL-Kennung war mehrdeutig (Probe 11.10.); Umbenennen schreibt alle Verweise um
    if not unreal.EditorAssetLibrary.rename_asset(old, new):
        raise RuntimeError(f"{TAG}: Umbenennen fehlgeschlagen")
    print(f"{TAG} {old} -> {new}")
else:
    print(f"{TAG} schon umbenannt: {a.package_name}")
```

Ausführen, dann Redirectors unter `/Game/Vendor/GASP` per Content Browser „Fix Up Redirectors“-Äquivalent beseitigen: `unreal.AssetToolsHelpers.get_asset_tools().fixup_referencers([...])` auf alle `ObjectRedirector` im Ordner. Erwartet: Log `ASH-GASPPATCH … -> …/E_GASPStance`.

- [ ] **Schritt 3: Gehirn-Schritt übernehmen.** `Tools/archiv-altes-ash/gasp_bewegung.mjs` aus `git show spike-gasp:Tools/gasp_spike.mjs` anlegen (Kopf mit `rpc`/`call`/`info`/`pin`/`idx`/`link` unverändert), nur Schritt `gehirn` behalten und darin
  - Stance direkt setzen statt fest `"NewEnumerator0"`: `(Utilities|Enum|BytetoEnumE_GASPStance (select (Pawn|Components|CharacterMovement|IsCrouching :self cmc) 1 0))`
  - RotationMode aus der Figur lesen: `(Utilities|Enum|BytetoEnumE_RotationMode (Variables|Default|GetAshGASPRotationMode ...))` – die Variable `AshGASPRotationMode` (Byte, 0 Laufrichtung / 1 Strafe / 2 Zielen) legt Task 4 an der Figur an; bis dahin `0` lassen und den Schritt in Task 4 erneut ausführen.
  Danach den Hand-Select-Knoten aus `ducken()` der Probe **nicht** übernehmen (durch die Umbenennung überflüssig).
- [ ] **Schritt 4: Mover/AnimMixer prüfen.** In `Ash.uproject` `Mover` und `MovieSceneAnimMixer` probeweise `"Enabled": false`, Editor neu starten, `compile_blueprint` auf `SandboxCharacter_CMC_ABP` (warnings_as_errors false). Kompiliert er ohne Fehler → aus lassen; sonst wieder an und in `gasp-einbau.md` vermerken, welche Knoten sie brauchen.
- [ ] **Schritt 5: Prüfung.** `Tools/archiv-altes-ash/check_gasp_bewegung.py` aus `Tools/check_gasp_spike.py` (Stand Zweig `spike-gasp`, Commit `ebe253b02`) anlegen; `TAG = "ASH-GASPBEW"`; Teil `grundlage` = Teil `laufen` der Probe mit `BP_AshSpike_GASPChar`. Lauf: `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py grundlage" ASH-GASPBEW`. Erwartet: `PASSED`, Ducken Becken ≥ 15 cm tiefer (jetzt über GASPs echte Stance).
- [ ] **Schritt 6: Doku + Commit.** `docs/reference/gasp-einbau.md`: Herkunft (Fab GASP 5.8, Kopie `G:/UnrealProjects/GASP_Umzug`), Umzug (`gasp_move_vendor.py` headless in der Kopie, dann Ordner nach `Ash/Content/Vendor/GASP`), Patches in Reihenfolge (`gasp_vendor_patch.py`, `gasp_bewegung.mjs gehirn`), Plugins, Konsolenvariablen. Commit: `git add Ash/Ash.uproject Ash/Config/DefaultEngine.ini Tools/archiv-altes-ash/gasp_vendor_patch.py Tools/archiv-altes-ash/gasp_bewegung.mjs Tools/archiv-altes-ash/check_gasp_bewegung.py docs/reference/gasp-einbau.md` – ohne S7evens ElectronicNodes-Zeile nur, wenn er sie nicht mit committen will (vorher fragen).

### Task 2: Puppe und Umrechner im Ash-Ordner

**Files:**
- Create: `Tools/archiv-altes-ash/gasp_setup.py`
- Create (Editor): `/Game/Ash/Characters/Animations/GASP/RTG_AshUEFN_To_MH`, `/Game/Ash/Characters/Animations/GASP/IK_AshUEFN`
- Test: `check_gasp_bewegung.py` Teil `grundlage` (Stand-Messung)

**Interfaces:**
- Consumes: Probe-Dateien `/Game/Ash/Dev/Spike/GASP/RTG_AshSpike_UEFN_To_MH`, `IK_AshSpike_UEFN`
- Produces: `GASP_DIR = "/Game/Ash/Characters/Animations/GASP"`, `RTG = f"{GASP_DIR}/RTG_AshUEFN_To_MH"`; Puppen-Modell `/Game/Vendor/GASP/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin`, Puppen-ABP `/Game/Vendor/GASP/Blueprints/SandboxCharacter_CMC_ABP`.

- [ ] **Schritt 1:** `Tools/archiv-altes-ash/gasp_setup.py` Abschnitt `umrechner`:

```python
"""Echte GASP-Mischform: Umrechner + Puppe an BP_AshPlayerCharacter. Aufruf: ue_remote.py "G:/Game/Tools/archiv-altes-ash/gasp_setup.py umrechner|puppe" --project Ash"""
import sys
import unreal

TAG = "ASH-GASPSETUP"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("PIE läuft")
eal = unreal.EditorAssetLibrary
SPIKE = "/Game/Ash/Dev/Spike/GASP"
GASP_DIR = "/Game/Ash/Characters/Animations/GASP"
step = sys.argv[1]
if step == "umrechner":
    # IK-Rig zuerst, dann der Umrechner; danach zeigt der Umrechner noch auf das Probe-Rig -> umhängen
    for src, dst in ((f"{SPIKE}/IK_AshSpike_UEFN", f"{GASP_DIR}/IK_AshUEFN"), (f"{SPIKE}/RTG_AshSpike_UEFN_To_MH", f"{GASP_DIR}/RTG_AshUEFN_To_MH")):
        if not eal.does_asset_exist(dst) and not eal.duplicate_asset(src, dst):
            raise RuntimeError(f"{TAG}: {src} nicht kopiert")
    rtg = eal.load_asset(f"{GASP_DIR}/RTG_AshUEFN_To_MH")
    ctrl = unreal.IKRetargeterController.get_controller(rtg)
    ctrl.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, eal.load_asset(f"{GASP_DIR}/IK_AshUEFN"))
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(f"{TAG} Umrechner {rtg.get_path_name()} Quelle-Rig {ctrl.get_ik_rig(unreal.RetargetSourceOrTarget.SOURCE).get_name()}")
```

- [ ] **Schritt 2:** Ausführen. Erwartet: `ASH-GASPSETUP Umrechner … Quelle-Rig IK_AshUEFN`.
- [ ] **Schritt 3:** Probe-Körper-ABP vorübergehend auf den neuen Umrechner zeigen lassen (`gasp_spike_abp.py`-Muster: `IKRetargeterAsset` im RetargetPoseFromMesh-Knoten ersetzen) und `check_gasp_bewegung.py grundlage` laufen lassen. Erwartet: Becken im Stand 91 ± 2 cm, Fußballen ≥ −2 cm (wie Probe: 91,4 / +0,4). Danach zurückstellen.
- [ ] **Schritt 4: Commit** `Tools/archiv-altes-ash/gasp_setup.py` (Assets unter `/Game/Ash/Characters/...` mit `git add Ash/Content/Ash/Characters/Animations/GASP`).

### Task 3: `ABP_AshPlayer_MH` – Kopie mit GASP-Grundbewegung

**Files:**
- Create (Editor): `/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH`
- Modify: `Tools/archiv-altes-ash/gasp_bewegung.mjs` (Schritt `abp`)
- Test: `check_gasp_bewegung.py` Teile `haltung`, `kampf`, `wasser`

**Interfaces:**
- Consumes: `RTG_AshUEFN_To_MH` (Task 2); Puppen-Bauteil mit Tag `GASPPuppet` an der Figur.
- Produces: ABP-Variable `Puppet` (SkeletalMeshComponent), gespeicherte Pose `GASPPose`; Zustände `Idle/Move`, `Crouching`, `Jump_Cycle`, `Jump_End` der `MainStateMachine` geben `GASPPose` aus, `Swimming` bleibt.

Bekannter Aufbau von `ABP_Jess_MH` (gelesen 11.10.): AnimGraph → `MainStateMachine` (`AnimGraphNode_StateMachine_1`, Zustände `Idle/Move` [Mischraum je Haltung über BlendListByEnum], `Crouching` [ein Mischraum], `Jump_Cycle`/`Jump_End` [Sequenzen je Haltung], `Swimming` [Mischraum]) → `Slot_3` → `SaveCachedPose_0`; darüber `StanceStateMachine` (Gegenstands-Oberkörper je Haltung), `AimOffsetStateMachine`, `DeathStateMachine`, LayeredBoneBlends, Slots, am Ende `TwoBoneIK`/`ModifyBone` der Ich-Sicht-Kette.

- [ ] **Schritt 1: Kopie.** `unreal.EditorAssetLibrary.duplicate_asset("/Game/Ash/Characters/Animations/Retargeted/ABP_Jess_MH", "/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH")`, kompilieren. Erwartet: kompiliert ohne Fehler (gleiche Hinweise wie das Original).
- [ ] **Schritt 2: Prüf-Teil `haltung` schreiben (soll zuerst scheitern).** In `check_gasp_bewegung.py`: Figur `BP_AshSpike_GASPChar` mit Körper-ABP `ABP_AshPlayer_MH` (Klasse nur für den Lauf am Bauteil setzen: `body.set_anim_instance_class(...)` in `setup()`); Fackel aus der Schnellleiste ausrüsten (`TryToSelectHotbarSlot`-Weg wie `check_combat_anims.py`), 3 s gehen; messen: rechte Hand relativ zum Becken im Mittel, Körper-Fuß schwingt ≥ 5 cm, Körper-Fuß ≤ 25 cm neben Puppen-Fuß. Vergleichswert: derselbe Ablauf mit `BP_AshPlayerCharacter` (Teil `haltung_normal`). Fehler, wenn Hand-Abstand > 10 cm vom Vergleichswert oder Fuß schwingt nicht. Lauf mit unverändertem ABP → erwartet FAILED (Fuß schwingt mit den Jess-Mischräumen nicht wie die Puppe / Abstand > 25 cm).
- [ ] **Schritt 3: Umbau (DSL).** Schritt `abp` in `gasp_bewegung.mjs`, Muster `abp()` der Probe:
  - EventGraph `BlueprintUpdateAnimation`: bestehende Knoten **behalten**, davor Puppe suchen wie in der Probe (`GetComponentsbyTag … "GASPPuppet"` → `SetPuppet`), nur wenn `Puppet` ungültig.
  - AnimGraph: `RetargetPoseFromMesh` (Quelle = Variable `Puppet`, `RetargetFrom=CustomSkeletalMeshComponent`, Umrechner `RTG_AshUEFN_To_MH`; Einstellungen per Python wie `gasp_spike_abp.py`) → `SaveCachedPose` mit Namen `GASPPose`.
  - In den Zustandsgraphen `Idle/Move`, `Crouching`, `Jump_Cycle`, `Jump_End`: alle Knoten außer `StateResult` löschen, `UseCachedPose 'GASPPose'` an `Result`. `Swimming` nicht anfassen.
  - Kompilieren (`warnings_as_errors: false`), Ausgabe `ASH-GASPBEW ABP umgebaut`.
- [ ] **Schritt 4:** `haltung` erneut. Erwartet: PASSED.
- [ ] **Schritt 5: Teil `kampf`.** Schwert ausrüsten, Angriff über das Spiel auslösen (`TryAttack` wie `check_combat_anims.py`), Hand ≥ 15 cm Bewegung; Block (`SetBlockingMode(true)` 1 s): Montage im Slot `Blocking` aktiv. Erwartet: PASSED mit `ABP_AshPlayer_MH`.
- [ ] **Schritt 6: Teil `wasser`.** Wie Probe-Teil `wasser`; zusätzlich im Wasser prüfen, dass die Haupt-Zustandsmaschine im Zustand `Swimming` ist (`anim_instance.get_current_state_name(machine_index)` bzw. Becken-Neigung > 45°, je nachdem, was Python liefert – im Schritt ausprobieren und das Brauchbare festschreiben). Erwartet: PASSED.
- [ ] **Schritt 7: Unnötige ESRPG-Zustände aus der Kopie** (S7even 11.10.: weniger ESRPG-Ballast; Schusswaffen fallen ganz weg). In der `StanceStateMachine` der Kopie die Zustände `Bombs` (mit `BombStateMachine`/`RemoteStateMachine`) und `RangeWeapon` samt Übergängen löschen. **Bleiben:** `Magic` (Zauber sind eingeplant), `ThrowingKnife…` (Vorlage für Speerwurf), `BowAiming`, `Aiming`, alle übrigen. Vorher prüfen, dass keine Zeile in `DT_AshAnimations_Player`/`DT_PlayerStancePresets` eine Haltung nutzt, die nur in den gelöschten Zuständen vorkommt (Liste in `gasp-einbau.md`). Kompilieren, `haltung` + `kampf` erneut → PASSED.
- [ ] **Schritt 8: Commit** ABP + Tools.

### Task 4: Spielfigur umstellen – Puppe, Reihenfolge, Drehung „wie Souls“

**Files:**
- Modify (Editor): `/Game/Ash/Characters/Player/BP_AshPlayerCharacter`
- Modify: `Tools/archiv-altes-ash/gasp_setup.py` (Abschnitt `puppe`), `Tools/archiv-altes-ash/gasp_bewegung.mjs` (Schritte `drehung`, `gehirn` erneut)
- Test: `check_gasp_bewegung.py` Teile `laufen`, `lenken`, `souls`

**Interfaces:**
- Consumes: `ABP_AshPlayer_MH` (Task 3), `AC_AshCameraMode.bFirstPerson`, `AC_AshCameraMode.IsLockedOn()`, ESRPG `ShouldAiming`, `ShouldBlocking`, Ereignis `UpdateCharacterRotation`.
- Produces: Variable `AshGASPRotationMode` (Byte) an `BP_AshPlayerCharacter`; Funktion `AshGASPMove()`.

- [ ] **Schritt 1: Bestand lesen.** `list_graphs` auf `BP_AshPlayerCharacter`: gibt es schon ein `UpdateCharacterRotation`? `read_graph_dsl` der ESRPG-Fassung in `BP_Character_Player` lesen und in `gasp-einbau.md` festhalten, was sie setzt (Erwartung: Figur folgt der Kamera, `IsBlockRotation`, `IsSleep`).
- [ ] **Schritt 2: Puppe anhängen.** `gasp_setup.py puppe` = `gasp_spike_char.py` der Probe, aber Ziel `BP_AshPlayerCharacter`, Körper-ABP `ABP_AshPlayer_MH`. Erwartet: `ASH-GASPSETUP Körper-ABP=ABP_AshPlayer_MH_C Puppe=SandboxCharacter_CMC_ABP_C`.
- [ ] **Schritt 3: Prüf-Teil `souls` schreiben (soll scheitern).** Vier Fälle, je 2 s W + Kamera dreht 90°/s: (a) frei → sichtbare Figur folgt der Laufrichtung (Schiefe < 40°); (b) Anvisieren an einem Banditen (`AC_AshLockOn` wie `check_lockon`) → Figur schaut zum Ziel/zur Kamera (Kapsel-Gier = Kamera-Gier ±10°); (c) Bogen zielen (`SetAimingMode(true)`) → zur Kamera; (d) Ich-Sicht (`AC_AshCameraMode.SetFirstPerson(true,false)`) → zur Kamera. Vorher-Lauf: (a) scheitert (Figur schaut zur Kamera, ESRPG-Art).
- [ ] **Schritt 4: Drehung bauen.** Schritt `drehung` (Probe-Muster, jetzt mit Regel):

```lisp
(fn AshGASPMove ()
  (Components|Tick|AddTickPrerequisiteComponent :self (Variables|Character|GetMesh) :PrerequisiteComponent (Variables|Default|GetGASPPuppet))
  (bind cmc (Variables|Character|GetCharacterMovement))
  (bind cam (Variables|Default|GetAC_AshCameraMode))
  (bind strafe (or (Class|AC_AshCameraMode|GetbFirstPerson cam) (CallFunction|IsLockedOn cam) (Variables|Default|GetShouldBlocking) (Variables|Default|GetShouldAiming)))
  (Variables|Default|SetAshGASPRotationMode (select (Variables|Default|GetShouldAiming) 2 (select strafe 1 0)))
  (Class|CharacterMovementComponent|SetUseControllerDesiredRotation strafe cmc)
  (Class|CharacterMovementComponent|SetOrientRotationtoMovement (not strafe) cmc)
  (Class|CharacterMovementComponent|SetRotationRate (select (AI|Components|NavMovement|IsFalling cmc) "0,200,0" "0,540,0") cmc)
  (Class|CharacterMovementComponent|SetMaxAcceleration 800.0 cmc)
  (Class|CharacterMovementComponent|SetGroundFriction 5.0 cmc)
  (Class|CharacterMovementComponent|SetBrakingDecelerationWalking (select (> (Math|Vector|VectorLength (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self cmc)) 0.0) 500.0 2000.0) cmc))
```

  Die genauen Knoten-Kennungen (Komponenten-Getter, `IsLockedOn`) vorher mit `find_node_types` ermitteln und hier einsetzen; `IsLockedOn` als eigene `bind`-Zeile (DSL-Lehre: verschachtelte Aufrufe mit Rückgabe werden sonst weggekürzt). Überschreibung `UpdateCharacterRotation` → `AshGASPMove`; wenn ESRPG dort mehr tut als Drehen (Schritt 1), die Eltern-Version **nur bei `strafe`** zusätzlich aufrufen. Danach `gasp_bewegung.mjs gehirn` erneut (liest jetzt `AshGASPRotationMode`).
- [ ] **Schritt 5:** `souls`, `lenken`, `laufen` mit `BP_AshPlayerCharacter`. Erwartet: alle PASSED; `lenken`: A/D max Fuß-Abstand ≤ 10 cm, 0 Bilder rückwärts.
- [ ] **Schritt 6: Commit.**

### Task 5: Fußschritte über GASP-Marken

**Files:**
- Modify (Editor): GASP-Eltern-Marke `BP_AnimNotify_FoleyEvent` (Vendor, per Skript), ggf. `BP_AshPlayerCharacter`
- Modify: `Tools/archiv-altes-ash/gasp_bewegung.mjs` (Schritt `schritte`), `docs/reference/gasp-einbau.md`
- Test: `check_gasp_bewegung.py` Teil `schritte`

**Interfaces:**
- Consumes: ESRPG `BP_FootstepComponent` an der Figur, Marke `BP_Notify_Footstep` (Parameter `FootstepType`, `PlaySound`, `IsLeftFoot`, `FootIndex`).

- [ ] **Schritt 1: Lesen.** `read_graph_dsl` von `BP_Notify_Footstep.Received_Notify` und der GASP-Eltern-Marke (Klasse über `find_node_types`/Asset-Registry unter `/Game/Vendor/GASP/Blueprints/AnimNotifies`); festhalten, welche Funktion der Fußschritt-Komponente ESRPG aufruft und woran GASP links/rechts erkennt.
- [ ] **Schritt 2: Prüf-Teil `schritte` (soll scheitern).** 3 s gehen mit `BP_AshPlayerCharacter`; Zähler: die in Schritt 1 gefundene ESRPG-Schrittfunktion feuert ein Ereignis/setzt einen Wert, den die Prüfung liest (z. B. Anzahl gespawnter Fußabdruck-Decals oder Sound-Komponenten am Ort der Figur – das in Schritt 1 Gefundene nehmen). Erwartet vor dem Bau: 0 Schritte.
- [ ] **Schritt 3: Brücke.** In GASPs Eltern-Marke am Ende von `Received_Notify`: Besitzer von `MeshComp` → `GetComponentByClass(BP_FootstepComponent)` → dieselbe Funktion wie ESRPG mit `IsLeftFoot` aus der GASP-Marke, `FootIndex 0`, `PlaySound true`. Patch in `gasp_vendor_patch.py`/`gasp_bewegung.mjs schritte` (wiederholbar, Vendor ist git-ignoriert).
- [ ] **Schritt 4:** `schritte` → erwartet ≥ 4 Schritte in 3 s, links und rechts abwechselnd. Commit.

### Task 6: Gesamtprüfung, Koop, Handtest, Aufräumen

**Files:**
- Modify: `check_gasp_bewegung.py` (Teile `koop`, `tod`), `docs/analysis/2026-10-11-animations-kapitel-stand.md`, Memory `animation-chapter.md`, `gasp.md`
- Create: Handtest-Seite (Artifact mit `db`, Sammlung `checks`, Muster „Ash Testlauf“)

- [ ] **Schritt 1: Teil `koop`** (2 Spieler, Listen-Server, ein Lauf): Wirt geht 3 s; im Client-Fenster dessen Figur messen: Körper-Fuß schwingt ≥ 5 cm, Körper-Fuß ≤ 25 cm neben Puppen-Fuß, kein Sprung > 50 cm zwischen zwei Bildern. Erwartet: PASSED. Wenn nicht: Ursache messen (Beschleunigung beim Mitspieler 0?) und GASP-Gehirn für Mitspieler auf Geschwindigkeitsänderung je Bild statt `GetCurrentAcceleration` umstellen.
- [ ] **Schritt 2: Teil `tod`**: `Death` auslösen wie `check_tod`; Becken < 40 cm über dem Boden nach 2 s.
- [ ] **Schritt 3: Alte Prüfungen** (≤ 5 am Stück): `check_combat_anims.py`, `check_first_person.py`, `check_fp_holdpose.py`, `check_dodge_release.py`, `check_water.py becken`. Erwartet: alle PASSED; Bildrate beim Gehen ≥ 90 % der alten Figur.
- [ ] **Schritt 4: Handtest-Seite** für S7even: Stehen/Variationen, Gehen/Joggen/Sprinten mit Start/Stopp, Drehen, Ducken, Springen/Landen, Rolle, Fackel tragen, Schwert hauen/blocken, Anvisieren, Bogen zielen, Ich-Sicht, Koop, Schwimmen rein/raus, Schritte hören. Ergebnisse per ArtifactData lesen.
- [ ] **Schritt 5: ESRPG-Landkarte** (S7even 11.10.: unabhängiger von ESRPG werden). In `docs/reference/gasp-einbau.md` Abschnitt „Was noch an ESRPG hängt“: jede Variable/Funktion/Schnittstelle, die `ABP_AshPlayer_MH` und `AshGASPMove` von ESRPG lesen (aus `UpdateVariables`, `UpdateStateVariables`, `UpdateMovementVariables`, `UpdateAimOffset` per `read_graph_dsl`), mit Ersatz-Idee für das Kapitel „Eigene Figuren“. Dazu Liste der Jess-Bewegungsanimationen, die der Spieler nicht mehr erreicht (Referenz-Suche wie `anim_inventory.py`), als Kandidaten für den ESRPG-Abbau – nichts löschen.
- [ ] **Schritt 6: Aufräumen** erst nach bestandenem Handtest und S7evens Ja: Probe-Ordner `/Game/Ash/Dev/Spike/GASP` löschen, Zweig `spike-gasp` behalten oder löschen (fragen). Doku/Memory nachziehen, Commit.
