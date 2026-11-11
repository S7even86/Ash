# Eigene Bewegung aus dem Simple Survival Animation Pack – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Die Spielfigur (MetaHuman) bewegt sich mit den Animationen und der Steuerungs-Logik des Simple Survival Animation Pack
(Stehen, Gehen, Joggen, Rennen, Springen, Ducken – mit bloßen Händen, einhändig, zweihändig) statt mit GASP; Kamera und Tempo wie auf
der Demo-Karte des Pakets.

**Architecture:** Weg 2 (S7even 12.10.): alle Paket-Animationen, Blend Spaces und das Paket-ABP werden **einmal auf das
MetaHuman-Skelett umgerechnet** (Kopien mit Endung `_MH`, Originale bleiben unverändert in `Vendor`). Eine Kopie des umgerechneten
Paket-ABP wird zu `ABP_AshBewegung` (liest die Ash-Figur statt der Demo-Figur, plus Ducken). `ABP_AshPlayer_MH` bindet es als
**Linked Anim Graph** dort ein, wo heute die GASP-Puppe ihre Pose liefert. Puppe und Rechen-Reihenfolge fallen weg; Schwimmen,
ESRPG-Montagen (Angriff, Block, Ausweichen), Tod, Blick-Versatz und Ich-Sicht bleiben im Körper-ABP unverändert.

**Tech Stack:** UE 5.8 Editor-Python (`Tools/ue_remote.py`), Unreal MCP/Blueprint-DSL (`http://127.0.0.1:8000/mcp`, Muster
`Tools/archiv-altes-ash/gasp_bewegung.mjs`), IK Retargeter (`IKRetargetBatchOperation.duplicate_and_retarget`, Muster `Tools/archiv-altes-ash/create_retarget.py` /
`Tools/archiv-altes-ash/retarget_anims.py`), Play-Prüfungen `Tools/run_check.sh` + `Tools/archiv-altes-ash/check_gasp_bewegung.py`.

**Spec:** Kein eigenes Spec-Dokument. Grundlage sind die Entscheidungen von S7even vom 12.10. (Chat Animationen):
Paketwahl in `docs/reference/fab-bewegungspakete-2026-10-12.md`, Kurswechsel in `docs/analysis/2026-10-11-animations-kapitel-stand.md` §8,
Demo-Karte „fühlt sich gut an, Kamera gut“, Weg 2 „unabhängiger, kein zweites Skelett“. Ist-Aufbau der Figur: `docs/reference/gasp-einbau.md`.

## Global Constraints

- Originale in `/Game/Vendor/SimpleSurvivalAnimationPack` werden **nie verändert** (git-ignoriert, aus Fab wiederherstellbar).
- Neue Ash-Dateien nur unter `/Game/Ash/Characters/Animations/Bewegung/` (umgerechnete Animationen in `Bewegung/MH/`).
- Spieler-Einzelanimationen (Montagen) laufen weiter nur über `DT_AshAnimations_Player`; dieser Plan ändert die Tabelle nicht.
- Vor jedem Skript am Ash-Editor: kein Play aktiv (`PIE-Check`), Karte `L_AshTests` nie speichern.
- Umrechnen: Root-Motion-Op Ziel-Wurzel `root` (nicht `pelvis`); Behälter (Blend Spaces/ABP) nie mit `overwrite=True` neu umrechnen.
- Play-Prüfungen: bei ausgeschaltetem Monitor höchstens 5 Läufe am Stück und keine Zwei-Fenster-Läufe.
- Nichts pushen, kein Pull Request, kein `git stash`. Asset-Wechsel-Chat vor Editor-Zugriff auf Ash kurz informieren.
- Die GASP-Mischform bleibt bis zur Abnahme im Repo erreichbar über Tag `vor-eigene-bewegung` (wird in Task 1 gesetzt).

## Review Focus

1. **Gegenstand in der Hand, für den das Paket keine Haltung hat (Bogen, Schaufel, Gießkanne, Angel, Schriftrolle, Magie):** Beine
   aus dem Paket (bloße Hände), Arme wie bisher aus ESRPGs Haltungsschicht – nicht leere Hände, nicht verdrehte Arme. → Test in Task 5
   (`haltung_bew` mit Bogen).
2. **Montage während der Bewegung (Schwerthieb, Trinken, Ausweichen):** ESRPG-Haltungsschicht übernimmt wie heute, danach zurück in
   die Paket-Bewegung ohne Ruck. → `kampf_bew` in Task 5.
3. **Wasser:** Schwimmen läuft weiter über die alte Zustands-Maschine; beim Aussteigen kein „erhöhtes Stehen“. → `wasser_neu_bew` in Task 5.
4. **Mitspieler (Koop):** Die zweite Figur bewegt sich auf beiden Rechnern mit derselben Haltung (Werte kommen aus replizierter
   Bewegung und ESRPG-Haltung). → `koop_bew` in Task 5, nur mit Monitor an.
5. **Ich-Sicht und Anvisieren:** Seitwärts-Laufen in Ich-Sicht/Zielen/Anvisieren nutzt die Richtungs-Animationen (Grad ≠ 0) statt zu
   drehen. → `souls_bew` in Task 5.

---

## Dateien

| Datei | Zweck |
|---|---|
| Lager `/Game/Vendor/SimpleSurvivalAnimationPack` → Ash `Content/Vendor/SimpleSurvivalAnimationPack` | Original (Task 1) |
| Create `Tools/bewegung_setup.py` | Teile `vendor_pruefen`, `umrechner`, `probe`, `alles`, `ducken`, `schritte`, `tempo` (Python, Ash) |
| Create `Tools/archiv-altes-ash/bewegung_abp.mjs` | Teile `bewegung` (EventGraph `ABP_AshBewegung`), `ducken_weiche`, `einbau` (Körper-ABP), `puppe_raus` (DSL) |
| Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` | Teile `*_bew` (ohne Puppe), neuer Teil `ducken_bew` |
| Create `docs/reference/bewegung-einbau.md` | Aufbau, Wiederherstellung, Grenzen (ersetzt `gasp-einbau.md` als Ist-Stand) |
| Ash `/Game/Ash/Characters/Animations/Bewegung/` | `IK_AshManny`, `RTG_AshManny_To_MH`, `ABP_AshBewegung`, `BS_AshDucken_BH/1H/2H` |
| Ash `/Game/Ash/Characters/Animations/Bewegung/MH/` | 681 Sequenzen + 15 Blend Spaces + `ABP_SimpleSurvivalAnim_MH` (umgerechnet) |
| Modify `ABP_AshPlayer_MH`, `BP_AshPlayerCharacter` | Einbau, Puppe raus (Task 5), Tempo/Kamera (Task 7) |

---

### Task 1: Paket nach Ash bringen

**Files:** Lager-Editor (Python), Dateikopie, Create `Tools/bewegung_setup.py` (Teil `vendor_pruefen`)

**Interfaces:** Produces: Ash-Pfad `/Game/Vendor/SimpleSurvivalAnimationPack/...` (Skelett
`.../Demo/Characters/Mannequins/Meshes/SK_Mannequin`, Mesh `SKM_Manny_Simple`, IK-Rig `.../Rigs/IK_Mannequin`, ABP
`.../Blueprints/ABP_SimpleSurvivalAnim`).

- [ ] **Step 1: Rückweg-Tag setzen**

```bash
git tag vor-eigene-bewegung && git tag --list vor-eigene-bewegung
```
Expected: `vor-eigene-bewegung`

- [ ] **Step 2: Im Lager in den Vendor-Ordner verschieben (ein `rename_assets`-Aufruf, Muster `gasp_move_vendor.py`)**

Lager-Editor offen, keine ungespeicherte Karte. Skript (scratchpad `ssap_vendor.py`):
```python
import unreal
eal = unreal.EditorAssetLibrary
SRC, DST = "/Game/SimpleSurvivalAnimationPack", "/Game/Vendor/SimpleSurvivalAnimationPack"
# Lager-Verknüpfung zu SK_AS_Player vorher lösen (in Ash gibt es /Game/0_Alpha nicht)
sk = unreal.load_asset(SRC + "/Demo/Characters/Mannequins/Meshes/SK_Mannequin")
asp = unreal.load_asset("/Game/0_Alpha/Blueprints/AS_Player/SK_AS_Player")
sk.set_editor_property("compatible_skeletons", [])
eal.save_loaded_asset(sk, only_if_is_dirty=False)
data = []
for p in sorted({x.split(".")[0] for x in eal.list_assets(SRC, recursive=True, include_folder=False)}):
    new = DST + p[len(SRC):]
    data.append(unreal.AssetRenameData(eal.load_asset(p), new.rsplit("/", 1)[0], new.rsplit("/", 1)[1]))
print("ASH-SSAP verschiebe", len(data), unreal.AssetToolsHelpers.get_asset_tools().rename_assets(data))
eal.save_directory(DST, only_if_is_dirty=False, recursive=True)
eal.save_directory("/Game/Sichtung", only_if_is_dirty=False, recursive=True)   # BS_Test_Survival zeigt jetzt auf den neuen Pfad
print("ASH-SSAP nachher", len(eal.list_assets(DST, recursive=True, include_folder=False)))
```
Danach Redirectors im alten Ordner aufräumen (Content Browser „Fix Up Redirectors“ per Python:
`unreal.AssetToolsHelpers.get_asset_tools().fix_up_referencers(...)` auf alle `ObjectRedirector` unter `SRC`) und leeren Ordner löschen.
Expected: `verschiebe 839 True`, `nachher 839`. Die Verknüpfung `SK_AS_Player → SK_Mannequin` bleibt im Lager (zeigt per Pfad auf den neuen Ort).

- [ ] **Step 3: Ordner nach Ash kopieren (Ash-Editor zu)**

```bash
robocopy "G:/AshLager/AshLager/Content/Vendor/SimpleSurvivalAnimationPack" "G:/Game/Ash/Content/Vendor/SimpleSurvivalAnimationPack" /E /NFL /NDL /NJH
```
Expected: 839 Dateien kopiert (`.uasset` + `.umap`), Exit-Code < 8. `git status --short Ash/Content/Vendor` bleibt leer (git-ignoriert).

- [ ] **Step 4: Prüf-Teil `vendor_pruefen` schreiben und im Ash-Editor laufen lassen**

`Tools/bewegung_setup.py` (Kopf + erster Teil):
```python
"""Eigene Bewegung (Plan docs/superpowers/plans/2026-10-12-eigene-bewegung-survival-pack.md), Python-Schritte im Ash-Editor.
Aufruf: ue_remote.py "G:/Game/Tools/bewegung_setup.py <teil>" --project Ash   (kein Play)"""
import sys
import unreal
sys.stdout.reconfigure(encoding="utf-8")
TAG = "ASH-BEW"
PART = sys.argv[1] if len(sys.argv) > 1 else ""
V = "/Game/Vendor/SimpleSurvivalAnimationPack"
B = "/Game/Ash/Characters/Animations/Bewegung"
MH = B + "/MH"
eal = unreal.EditorAssetLibrary
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError(f"{TAG}: Play läuft")


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


if PART == "vendor_pruefen":
    n = len(eal.list_assets(V, recursive=True, include_folder=False))
    a = unreal.load_asset(V + "/Animation/Sequence/BH/Walk/AS_BH_Walk_F_Seq")
    sk = a.get_editor_property("skeleton") if a else None
    print(TAG, "Dateien", n, "Skelett", sk.get_path_name() if sk else None, "kompatibel", list(sk.get_editor_property("compatible_skeletons")) if sk else None)
    if n != 839 or not sk or not sk.get_path_name().startswith(V + "/Demo/Characters/Mannequins/Meshes/SK_Mannequin"):
        fail("Paket unvollständig oder Skelett falsch")
    print(TAG, "vendor_pruefen OK")
```
Ash-Editor starten, dann:
```bash
python Tools/ue_remote.py "G:/Game/Tools/bewegung_setup.py vendor_pruefen" --project Ash --timeout 180
```
Expected: `ASH-BEW Dateien 839 Skelett /Game/Vendor/SimpleSurvivalAnimationPack/... kompatibel []` und `vendor_pruefen OK`.

- [ ] **Step 5: Commit**

```bash
git add Tools/bewegung_setup.py && git commit -m "Eigene Bewegung Task 1: Survival-Paket nach Vendor, Prüfteil"
```

---

### Task 2: Umrechner Mannequin → MetaHuman und Probe an einer Animation

**Files:** Modify `Tools/bewegung_setup.py` (Teile `umrechner`, `probe`)

**Interfaces:** Consumes: Task-1-Pfade. Produces: `/Game/Ash/Characters/Animations/Bewegung/IK_AshManny`,
`.../Bewegung/RTG_AshManny_To_MH`; Funktion `measure(seq)` → `(becken_z, ballen_z)` in cm.

- [ ] **Step 1: Prüfung zuerst – Teil `probe` (misst Becken/Fußballen der umgerechneten Ruhe-Animation gegen Jess)**

Komponenten-Höhe über die Knochen-Kette bis `root` (`AnimationLibrary.find_bone_path_to_root`):
```python
def component_z(seq, bone, t):
    xf = unreal.Transform()
    for n in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, bone))):
        xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, n, t, False), xf)
    return xf.translation.z


def measure(seq):
    L = seq.get_play_length()
    ts = [L * i / 8.0 for i in range(9)]
    pel = sum(component_z(seq, "pelvis", t) for t in ts) / len(ts)
    ball = min(min(component_z(seq, "ball_l", t), component_z(seq, "ball_r", t)) for t in ts)
    return pel, ball


if PART == "probe":
    jess = unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/A_Jess_Idle_MH")
    neu = unreal.load_asset(MH + "/AS_BH_Idle_Seq_MH")
    if not neu:
        fail("AS_BH_Idle_Seq_MH fehlt (erst umrechner + probe_umrechnen)")
    (pj, bj), (pn, bn) = measure(jess), measure(neu)
    print(TAG, f"Becken Jess {pj:.1f} / neu {pn:.1f} cm, tiefster Fußballen Jess {bj:.1f} / neu {bn:.1f} cm")
    if abs(pn - pj) > 6.0 or bn < -2.0 or bn > 6.0:
        fail("Umrechnung: Becken oder Fuß falsch (Gewand/Zehenspitzen-Fehler wie 29.09.)")
    print(TAG, "probe OK")
```

- [ ] **Step 2: Laufen lassen, Fehlschlag sehen**

```bash
python Tools/ue_remote.py "G:/Game/Tools/bewegung_setup.py probe" --project Ash --timeout 120
```
Expected: `FEHLER AS_BH_Idle_Seq_MH fehlt`

- [ ] **Step 3: Teil `umrechner` (Muster `create_retarget.py`, Quelle = Paket-IK-Rig) und `probe_umrechnen`**

```python
if PART == "umrechner":
    at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    manny = unreal.load_asset(V + "/Demo/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    ik_mh = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
    # eigene Kopie des Paket-IK-Rigs (Original bleibt unverändert)
    if not eal.does_asset_exist(B + "/IK_AshManny"):
        eal.duplicate_asset(V + "/Demo/Characters/Mannequins/Rigs/IK_Mannequin", B + "/IK_AshManny")
    ik = unreal.load_asset(B + "/IK_AshManny")
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_MH") or at.create_asset("RTG_AshManny_To_MH", B, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, ik); rc.set_ik_rig(TGT, ik_mh)
    rc.set_preview_mesh(SRC, manny); rc.set_preview_mesh(TGT, mh_mesh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, ik); rc.assign_ik_rig_to_all_ops(TGT, ik_mh)
    root_op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
    root_op.set_source_root_bone("root"); root_op.set_target_root_bone("root"); root_op.set_target_pelvis_bone("pelvis")
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    tc = unreal.IKRigController.get_controller(ik_mh)
    for c in tc.get_retarget_chains():
        if str(c.get_editor_property("chain_name")) == "Root":
            rc.set_source_chain("None", "Root")
    print(TAG, "Zuordnung", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}" for c in tc.get_retarget_chains()])
    rtg.modify(); ik.modify()
    eal.save_loaded_asset(ik, only_if_is_dirty=False); eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(TAG, "umrechner OK")


def retarget(paths, refs):
    manny = unreal.load_asset(V + "/Demo/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_MH")
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    data = [reg.get_assets_by_package_name(p)[0] for p in paths]
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, manny, mh_mesh, rtg, "", "", "", "_MH", MH, refs, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    return res


if PART == "probe_umrechnen":
    r = retarget([V + "/Animation/Sequence/BH/Idle/AS_BH_Idle_Seq"], False)
    print(TAG, "probe_umrechnen", [str(x.package_name) for x in r])
```
Run:
```bash
python Tools/ue_remote.py "G:/Game/Tools/bewegung_setup.py umrechner" --project Ash --timeout 180
python Tools/ue_remote.py "G:/Game/Tools/bewegung_setup.py probe_umrechnen" --project Ash --timeout 180
```
Expected: Zuordnung mit Ketten `Spine`, `Neck`, `Head`, `LeftArm`, `RightArm`, `LeftLeg`, `RightLeg`, Finger, `Root<-None`;
`probe_umrechnen ['/Game/Ash/Characters/Animations/Bewegung/MH/AS_BH_Idle_Seq_MH']`.

- [ ] **Step 4: Probe erneut**

```bash
python Tools/ue_remote.py "G:/Game/Tools/bewegung_setup.py probe" --project Ash --timeout 120
```
Expected: `Becken Jess ~86 / neu ±6 cm davon`, Fußballen 0…6 cm, `probe OK`. Schlägt es fehl: Ausrichtung prüfen
(`rc.auto_align_all_bones(TGT)` nur für Arme wie in `create_retarget.py`), Ruling ins Ledger.

- [ ] **Step 5: Commit**

```bash
git add Tools/bewegung_setup.py Ash/Content/Ash/Characters/Animations/Bewegung && git commit -m "Eigene Bewegung Task 2: Umrechner Mannequin->MetaHuman, Probe Ruhehaltung"
```

---

### Task 3: Alles umrechnen (681 Sequenzen, 15 Blend Spaces, Paket-ABP)

**Files:** Modify `Tools/bewegung_setup.py` (Teile `alles`, `alles_pruefen`)

**Interfaces:** Produces: `MH/<Name>_MH` für jede Paket-Sequenz und jeden Blend Space, `MH/ABP_SimpleSurvivalAnim_MH`.

- [ ] **Step 1: Prüfung zuerst – `alles_pruefen`**

```python
if PART == "alles_pruefen":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    def cls_count(path):
        c = {}
        for a in reg.get_assets_by_path(path, recursive=True):
            k = str(a.asset_class_path.asset_name); c[k] = c.get(k, 0) + 1
        return c
    src, dst = cls_count(V + "/Animation"), cls_count(MH)
    print(TAG, "Original", src, "umgerechnet", dst)
    names = [str(a.asset_name) for a in reg.get_assets_by_path(MH, recursive=True)]
    if any(n.endswith("_MH1") for n in names):
        fail("_MH1-Kopien (Überschreib-Fehler 29.09.)")
    if dst.get("AnimSequence", 0) < src.get("AnimSequence", 0) or dst.get("BlendSpace", 0) < src.get("BlendSpace", 0) or not eal.does_asset_exist(MH + "/ABP_SimpleSurvivalAnim_MH"):
        fail("nicht alles umgerechnet")
    bad = []
    for a in reg.get_assets_by_path(MH, recursive=True):
        if str(a.asset_class_path.asset_name) == "BlendSpace":
            for s in a.get_asset().get_editor_property("sample_data"):
                if not s.get_editor_property("animation").get_path_name().startswith(MH):
                    bad.append(str(a.asset_name))
    if bad:
        fail(f"Blend Spaces zeigen auf Originale: {sorted(set(bad))}")
    for n in ["AS_BH_Jog_F_Seq_MH", "AS_1H_Walk_F_Seq_MH", "AS_2H_Run_F_Seq_MH", "AS_BH_Crouch_F_Seq_MH", "AS_BH_Wood-Chopping_Loop_Seq_MH"]:
        pel, ball = measure(unreal.load_asset(MH + "/" + n))
        print(TAG, f"{n}: Becken {pel:.1f}, Fußballen min {ball:.1f}")
        if ball < -3.0:
            fail(f"{n}: Fuß im Boden")
    print(TAG, "alles_pruefen OK")
```
Run → Expected: `FEHLER nicht alles umgerechnet`.

- [ ] **Step 2: Teil `alles` – eine Stapel-Umrechnung mit Behältern**

```python
if PART == "alles":
    if eal.does_asset_exist(MH + "/ABP_SimpleSurvivalAnim_MH"):
        fail("schon umgerechnet – Behälter nie erneut umrechnen (nur Sequenzen, include_referenced=False)")
    eal.delete_asset(MH + "/AS_BH_Idle_Seq_MH")   # Probe aus Task 2, wird im Stapel neu erzeugt (vermeidet _MH1)
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    paths = [str(a.package_name) for a in reg.get_assets_by_path(V + "/Animation", recursive=True)
             if str(a.asset_class_path.asset_name) in ("AnimSequence", "BlendSpace", "BlendSpace1D")]
    paths.append(V + "/Blueprints/ABP_SimpleSurvivalAnim")
    res = retarget(paths, True)
    print(TAG, "alles umgerechnet", len(res))
```
Run (Ash-Editor, kann Minuten dauern, im Hintergrund):
```bash
python Tools/ue_remote.py "G:/Game/Tools/bewegung_setup.py alles" --project Ash --timeout 1800
```
Expected: `alles umgerechnet ~700` (Sequenzen + Blend Spaces + ABP + mitgezogene Abhängigkeiten wie `ABP_Manny_PostProcess`).
Mitgezogene Nicht-Animations-Dateien (Meshes/Materialien) als Ruling ins Ledger, wenn welche dabei sind.

- [ ] **Step 3: Prüfung erneut**

```bash
python Tools/ue_remote.py "G:/Game/Tools/bewegung_setup.py alles_pruefen" --project Ash --timeout 300
```
Expected: `alles_pruefen OK`.

- [ ] **Step 4: Commit** (umgerechnete Dateien sind Ash-eigene Dateien → ins Repo, LFS)

```bash
git add Tools/bewegung_setup.py Ash/Content/Ash/Characters/Animations/Bewegung && git commit -m "Eigene Bewegung Task 3: Survival-Paket komplett auf MetaHuman umgerechnet"
```

---

### Task 4: `ABP_AshBewegung` – Paket-Logik liest die Ash-Figur, plus Ducken

**Files:** Modify `Tools/bewegung_setup.py` (Teile `ducken`, `abp_pruefen`), Create `Tools/archiv-altes-ash/bewegung_abp.mjs` (Teile `bewegung`, `ducken_weiche`)

**Interfaces:**
- Consumes: `MH/ABP_SimpleSurvivalAnim_MH`, `MH/AS_*_Crouch*_MH`.
- Produces: `/Game/Ash/Characters/Animations/Bewegung/ABP_AshBewegung` (Skelett MetaHuman) mit Variablen des Pakets
  (Namen in Step 1 gelesen, u. a. `Ground Speed`, `Direction`, `Is In Air`/`Is Falling`, `Is Run`, `Is One Handed`, `Is Two Handed`,
  `Current Weapon`) und neuer Variable `AshIsCrouching` (bool); Funktion `AshUpdate()`; Haltung kommt aus dem Körper-ABP-Variable
  `AshHaltung` (int: 0 bloße Hände, 1 einhändig, 2 zweihändig, 3 ESRPG-Arme) – wird in Task 5 angelegt, hier über
  `GetOwningComponent → GetAnimInstance → Cast ABP_AshPlayer_MH` gelesen.

- [ ] **Step 1: Kopie anlegen und Ist-Stand lesen**

```bash
python Tools/ue_remote.py "C:/.../scratchpad/abp_copy.py" --project Ash
```
mit
```python
import unreal
eal = unreal.EditorAssetLibrary
D = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshBewegung"
if not eal.does_asset_exist(D):
    eal.duplicate_asset("/Game/Ash/Characters/Animations/Bewegung/MH/ABP_SimpleSurvivalAnim_MH", D)
print("ASH-BEW Kopie", eal.does_asset_exist(D))
```
Dann per MCP lesen und ins Ledger schreiben: `list_variables` (exakte Namen), `read_graph_dsl` des EventGraph, Knoten im AnimGraph
(`find_nodes`), Zustände der Maschine `Main States`. Expected: EventGraph castet auf `BP_ThirdPersonCharacter` (Demo-Figur).

- [ ] **Step 2: Prüfung zuerst – Teil `abp_pruefen`**

```python
if PART == "abp_pruefen":
    abp = unreal.load_asset(B + "/ABP_AshBewegung")
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    deps = [str(d) for d in unreal.AssetRegistryHelpers.get_asset_registry().get_dependencies(B + "/ABP_AshBewegung",
            unreal.AssetRegistryDependencyOptions(include_hard_package_references=True)) or []]
    demo = [d for d in deps if "/Blueprints/BP_ThirdPersonCharacter" in d or (d.startswith(V) and "/Animation/" in d)]
    print(TAG, "Abhängigkeiten Demo/Original", demo)
    if demo:
        fail("ABP_AshBewegung hängt noch an der Demo-Figur oder an Original-Animationen")
    for n in ("BS_AshDucken_BH", "BS_AshDucken_1H", "BS_AshDucken_2H"):
        if not eal.does_asset_exist(B + "/" + n):
            fail(f"{n} fehlt")
    print(TAG, "abp_pruefen OK")
```
Run → Expected: FAIL (`hängt noch an der Demo-Figur`).

- [ ] **Step 3: Ducken-Blend-Spaces (Python, Teil `ducken`)**

Achsen wie die Paket-Blend-Spaces (Grad −180…180, Tempo 0…800). Tempo-Stellen aus der Ash-Figur: `Crouch` bei
`max_walk_speed_crouched`, `Crouch_Slow` bei einem Drittel davon.
```python
if PART == "ducken":
    cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class())
    cs = cdo.get_editor_property("character_movement").get_editor_property("max_walk_speed_crouched")
    DIRS = [("F", 0), ("B", 180), ("B", -180), ("L", -90), ("R", 90), ("BL", -135), ("BR", 135)]
    for h in ("BH", "1H", "2H"):
        dst = f"{B}/BS_AshDucken_{h}"
        if eal.does_asset_exist(dst):
            eal.delete_asset(dst)
        bs = eal.duplicate_asset(f"{MH}/BS_{h}_Jog_Forward_MH" if h != "BH" else f"{MH}/BS_BH_Jog_Forward_MH", dst)
        samples = []
        def add(name, deg, spd):
            s = unreal.BlendSample()
            s.set_editor_property("animation", unreal.load_asset(f"{MH}/{name}"))
            s.set_editor_property("sample_value", unreal.Vector(deg, spd, 0.0))
            s.set_editor_property("rate_scale", 1.0)
            samples.append(s)
        for deg in (-180, -90, 0, 90, 180):
            add(f"AS_{h}_Crouch_Idle_Seq_MH", deg, 0)
        for d, deg in DIRS:
            add(f"AS_{h}_Crouch_Slow_{d}_Seq_MH", deg, cs / 3.0)
            add(f"AS_{h}_Crouch_{d}_Seq_MH", deg, cs)
        if any(s.get_editor_property("animation") is None for s in samples):
            fail(f"{h}: Ducken-Animation fehlt")
        bs.set_editor_property("sample_data", samples)
        bs.modify(); eal.save_loaded_asset(bs, only_if_is_dirty=False)
        print(TAG, dst, len(samples), "Proben, Ducken-Tempo", cs)
```
Run → Expected: drei Zeilen mit je 19 Proben.

- [ ] **Step 4: EventGraph umschreiben (DSL, Teil `bewegung` in `Tools/archiv-altes-ash/bewegung_abp.mjs`)**

Kopf von `bewegung_abp.mjs` = Kopf von `gasp_bewegung.mjs` (Zeilen 1–23: `rpc`, `call`, `info`, `pin`, `idx`, `link`).
```js
const ABP = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshBewegung.ABP_AshBewegung";
const BODY = "/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH.ABP_AshPlayer_MH";
// Werte wie das Demo-ABP, Quelle Ash-Figur; Haltung aus dem Körper-ABP (eine Quelle, Task 5 legt AshHaltung an).
// Variablen-Setter-Kennungen: vorher mit find_node_types("Set Ground Speed") usw. bestätigen und unten eintragen.
async function bewegung() {
  const blueprint = { refPath: ABP };
  if (!(await call("list_variables", { blueprint })).includes("AshIsCrouching"))
    await call("add_variable", { blueprint, name: "AshIsCrouching", type_name: "bool" });
  await call("add_function", { blueprint, name: "AshUpdate" }).catch(() => {});
  const graph = { refPath: `${ABP}:AshUpdate` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn AshUpdate ()
  (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)
    (:then
      (bind ch (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)))
      (bind cmc (Class|Character|GetCharacterMovement :self ch))
      (bind vel (Transformation|GetVelocity :self ch))
      (bind speed (Math|Vector|VectorLengthXY vel))
      (bind haltung (Class|ABPAshPlayerMH|GetAshHaltung :self (Utilities|Casting|CastToABP_AshPlayer_MH :Object (Components|SkeletalMesh|GetAnimInstance :self (Animation|GetOwningComponent)))))
      (Variables|Default|SetGroundSpeed speed)
      (Variables|Default|SetDirection (Animation|CalculateDirection :Velocity vel :BaseRotation (Transformation|GetActorRotation :self ch)))
      (Variables|Default|SetIsInAir (AI|Components|NavMovement|IsFalling :self cmc))
      (Variables|Default|SetIsRun (> speed 550.0))
      (Variables|Default|SetIsOneHanded (== haltung 1))
      (Variables|Default|SetIsTwoHanded (== haltung 2))
      (Variables|Default|SetCurrentWeapon (select (== haltung 3) 0 haltung))
      (Variables|Default|SetAshIsCrouching (AI|Components|NavMovement|IsCrouching :self cmc)))))` });
  // EventGraph: alle Knoten der Demo-Logik löschen, BlueprintUpdateAnimation -> AshUpdate
  const eg = { refPath: `${ABP}:EventGraph` };
  for (const n of await call("find_nodes", { graph: eg, title: "" })) await call("delete_node", { node: n });
  const ev = await call("create_node", { graph: eg, type_id: "Animation|EventBlueprintUpdateAnimation", pos: { x: 0, y: 0 } });
  const fnc = await call("create_node", { graph: eg, type_id: "Function|AshUpdate", pos: { x: 300, y: 0 } });
  const [evi, fni] = await Promise.all([ev, fnc].map(info));
  await link(ev, evi, evi.output_pins[0].name, fnc, fni, fni.input_pins[0].name);
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW bewegung: EventGraph liest die Ash-Figur, kompiliert");
  console.log(await call("read_graph_dsl", { graph }));
}
```
Ruling-Regel: Variablen, die das Demo-ABP nur für Angriff/Rolle nutzt (`Is Attack`, `Is Roll`, `Is Still Attack`), bleiben `false`
(Angriff und Ausweichen kommen als ESRPG-Montagen über das Körper-ABP). Weichen Namen/Kennungen in Step 1 ab: anpassen + Ruling.
Die `IsRun`-Grenze 550 liegt zwischen Joggen 500 und Rennen 800 (Task 7).

Vorher (gleicher Teil, erste Zeilen): `add_variable AshHaltung int` auf `ABP_AshPlayer_MH` (Logik dazu in Task 5 Step 3),
sonst kompiliert `AshUpdate` nicht.

- [ ] **Step 5: Ducken-Weiche im AnimGraph (DSL-Knoten, Teil `ducken_weiche`)**

Am Ausgang des AnimGraph von `ABP_AshBewegung`: `BlendPosesByBool(AshIsCrouching)` – wahr: `BlendListByInt(CurrentWeapon)` mit drei
`BlendSpacePlayer` (`BS_AshDucken_BH/1H/2H`, Eingänge `Direction`/`Ground Speed`), falsch: bisherige Kette (Zustands-Maschine →
Control Rig → Slot). Blend-Zeit 0,2 s. Knoten wie `abp4` in `gasp_bewegung.mjs` mit `create_node`/`link`; Blend-Space-Asset und
Blend-Zeiten per Python `export_text`/`import_text` (Muster `gasp_abp_props.py`). Danach `compile_blueprint`.

- [ ] **Step 6: Prüfung erneut**

```bash
node Tools/archiv-altes-ash/bewegung_abp.mjs bewegung && node Tools/archiv-altes-ash/bewegung_abp.mjs ducken_weiche
python Tools/ue_remote.py "G:/Game/Tools/bewegung_setup.py abp_pruefen" --project Ash --timeout 120
```
Expected: `abp_pruefen OK`, Kompilier-Protokoll ohne Fehler.

- [ ] **Step 7: Commit**

```bash
git add Tools/bewegung_setup.py Tools/archiv-altes-ash/bewegung_abp.mjs Ash/Content/Ash/Characters/Animations/Bewegung && git commit -m "Eigene Bewegung Task 4: ABP_AshBewegung liest die Ash-Figur, Ducken"
```

---

### Task 5: Einbau in den Körper, GASP-Puppe raus

**Files:** Modify `Tools/archiv-altes-ash/bewegung_abp.mjs` (Teile `haltung`, `einbau`, `puppe_raus`), `Tools/archiv-altes-ash/check_gasp_bewegung.py`,
Ash `ABP_AshPlayer_MH`, `BP_AshPlayerCharacter`

**Interfaces:**
- Consumes: `ABP_AshBewegung` (Task 4).
- Produces: `ABP_AshPlayer_MH.AshHaltung` (int, jedes Bild in `AshFindPuppet` gesetzt), `AshHasItem` = (`AshHaltung` == 3);
  Zwischenspeicher `GASPPose` wird von einem `Linked Anim Graph` (`ABP_AshBewegung`) gespeist (Name bleibt, steht in der Doku).

- [ ] **Step 1: Prüf-Teile `*_bew` in `check_gasp_bewegung.py` (zuerst, sollen scheitern)**

```python
# Zeile 27 ersetzen:
BEW = PART.endswith("_bew")
GASP_FIG = WANT == SPIKE or PART.endswith("_figur")
# WANT: "_bew"-Teile nutzen die echte Figur
WANT = NORMAL if PART in (...bisherige Liste...) or PART.endswith("_figur") or BEW else SPIKE
```
In `setup()` nach der Puppen-Prüfung:
```python
    if BEW:
        if pp:
            err("GASP-Puppe noch an der Figur")
        bai = p.get_editor_property("mesh").get_anim_instance()
        linked = bai.get_linked_anim_graph_instance_by_tag("AshBewegung") if hasattr(bai, "get_linked_anim_graph_instance_by_tag") else None
        print(f"{TAG} Bewegung: Haltung {bai.get_editor_property('AshHaltung')}, verknüpftes ABP {linked.get_class().get_name() if linked else None}")
        if not linked or "ABP_AshBewegung" not in linked.get_class().get_name():
            err("ABP_AshBewegung nicht verknüpft")
```
`walk_off`: Drehung in Laufrichtung auch für `BEW` prüfen (`if (GASP_FIG or BEW) and abs(yaw - 90.0) > 20.0`).
Neue Schritt-Listen (am Ende bei den anderen):
```python
if PART == "ducken_bew":
    STEPS = [(6.0, setup), (7.0, pose), (7.2, duck), (8.5, duck_end), (9.0, None)]
if PART == "haltung_bew":   # Bogen: ESRPG-Arme, Beine Paket (Review Focus 1)
    STEPS = [(6.0, setup), (6.5, equip("Ash_U_Weapon_Bow")), (8.0, hand_on), (8.5, walk_on), (11.5, walk_off), (11.6, hand_off("Bogen gehen")), (12.0, None)]
```
Die übrigen Teile (`kampf`, `wasser_neu`, `souls`, `schritte`, `tod`, `koop`, `laufen`) bekommen `_bew` dazu: in den bestehenden
`if PART in (...)`/`==`-Zeilen jeweils `"<teil>_bew"` ergänzen.
Run: `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py ducken_bew" ASH-GASPBEW` → Expected: FAILED (`GASP-Puppe noch an der Figur`).

- [ ] **Step 2: Haltungs-Werte lesen**

Python: Werte des ESRPG-Enums `E_Stance` (Pfad per Asset-Registry nach Name suchen) mit Index ausgeben → ins Ledger.
Zuordnung (S7even kann sie später ändern, eine Stelle):
| Haltung | ESRPG-Haltungen |
|---|---|
| 0 bloße Hände | `COMMON` (nichts in der Hand) |
| 1 einhändig | `Sword`, `Tool`, `Stone`, `Torch` |
| 2 zweihändig | `Polearm`, `Spear`, `TwoHanded` |
| 3 ESRPG-Arme (Beine wie 0) | alle anderen (Bogen, Schaufel, Gießkanne, Angel, Schriftrolle, Magie, Bomben, Schusswaffen) |

- [ ] **Step 3: `AshHaltung` im Körper-ABP (Teil `haltung`)**

`add_variable AshHaltung int` auf `ABP_AshPlayer_MH`; `AshFindPuppet` neu schreiben (ohne Puppensuche):
```js
await call("write_graph_dsl", { graph: fg, code: `(fn AshFindPuppet ()
  (Variables|Default|SetAshUseStanceLayer (Variables|Default|GetIsMontagePlaying))
  (bind s (Variables|Default|GetStance))
  (bind h (select (Utilities|Enum|EqualEqual(Enum) s (Utilities|Enum|BytetoEnumE_Stance ${COMMON})) 0
            (select (or (or (eqs ${SWORD}) (eqs ${TOOL})) (or (eqs ${STONE}) (eqs ${TORCH}))) 1
              (select (or (or (eqs ${POLEARM}) (eqs ${SPEAR})) (eqs ${TWOHANDED})) 2 3))))
  (Variables|Default|SetAshHaltung h)
  (Variables|Default|SetAshHasItem (== h 3)))` });
```
`eqs N` steht für `(Utilities|Enum|EqualEqual(Enum) s (Utilities|Enum|BytetoEnumE_Stance N))` – beim Schreiben ausschreiben
(DSL-`or` nimmt genau 2 Argumente, deshalb geschachtelt). Indizes aus Step 2.

- [ ] **Step 4: Linked Anim Graph statt Puppe (Teil `einbau`)**

Im AnimGraph von `ABP_AshPlayer_MH`: Knoten `RetargetPoseFromMesh` löschen; neuen Knoten **Linked Anim Graph** anlegen
(Kennung per `find_node_types("Linked Anim Graph")`), mit dem Eingang des Zwischenspeichers `GASPPose` verbinden. Klasse
`ABP_AshBewegung_C` und Tag `AshBewegung` per Python setzen (`export_text`/`import_text` des Knotens, Felder `InstanceClass`, `Tag`).
`compile_blueprint`. Expected: kompiliert ohne Fehler; `read_graph_dsl`-Ausgabe im Ledger.

- [ ] **Step 5: Puppe raus (Teil `puppe_raus`)**

`BP_AshPlayerCharacter`: Bauteil `GASPPuppet` entfernen (`remove_component` bzw. Python `SubobjectDataSubsystem.k2_remove_subobject`),
in `AshGASPMove` die Zeile mit `AddTickPrerequisiteComponent` löschen (Souls-Drehung bleibt). Variable `Puppet` im Körper-ABP bleibt
ungenutzt stehen (Ruling: Löschen erst beim GASP-Abbau). Kompilieren beider BPs.

- [ ] **Step 6: Prüfungen** (≤5 am Stück bei Monitor aus)

```bash
Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py ducken_bew" ASH-GASPBEW
Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py laufen_bew" ASH-GASPBEW
Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py haltung_bew" ASH-GASPBEW
Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py kampf_bew" ASH-GASPBEW
Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py wasser_neu_bew" ASH-GASPBEW
```
dann
```bash
Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py souls_bew" ASH-GASPBEW
Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py tod_bew" ASH-GASPBEW
```
Expected: alle PASSED; `ducken_bew` Becken ≥15 cm tiefer; `laufen_bew` Fußhöhe schwingt ≥5 cm, Gier ~90°. `koop_bew` nur mit
Monitor an (2 Fenster).

- [ ] **Step 7: Commit**

```bash
git add Tools/archiv-altes-ash/bewegung_abp.mjs Tools/archiv-altes-ash/check_gasp_bewegung.py Ash/Content/Ash/Characters && git commit -m "Eigene Bewegung Task 5: Körper nutzt ABP_AshBewegung, GASP-Puppe entfernt"
```

---

### Task 6: Fußschritte

**Files:** Modify `Tools/bewegung_setup.py` (Teil `schritte`)

**Interfaces:** Consumes: `MH/AS_*_{Walk,Jog,Run,Crouch,Crouch_Slow}_*_Seq_MH`; ESRPG-Marke
`/Game/EasySurvivalRPG/Blueprints/AnimNotifyes/BP_Notify_Footstep` (Felder `FootSocket`, `FootstepType`, `PlaySounds`, `SpawnEffects`).

- [ ] **Step 1: Prüfung zuerst**: `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py schritte_bew" ASH-GASPBEW` → Expected: FAILED
  (`keine Fußschritte`), weil die Paket-Animationen keine Marken haben.
- [ ] **Step 2: Teil `schritte`**: Werte `FootSocket` links/rechts aus einer Jess-Animation lesen
  (`Retargeted/A_Jess_Walk_Fwd_MH` o. ä., erste zwei `BP_Notify_Footstep`-Marken). Für jede Sequenz: Fußballen-Höhe `ball_l`/`ball_r`
  (Funktion `component_z`) in 1/30-s-Schritten; jeder lokale Tiefpunkt unter 3 cm = Bodenkontakt → Marke mit passendem Fuß, Typ
  WALK 1 (Walk, Crouch, Crouch_Slow), JOG 2 (Jog), RUN 3 (Run). Vorhandene `BP_Notify_Footstep`-Marken vorher entfernen (wiederholbar).
  Ausgabe: Anzahl Marken je Gruppe; jede Schleifen-Animation hat ≥2 (links + rechts).
- [ ] **Step 3**: `schritte_bew` erneut → Expected: PASSED (≥1 Schritt-Effekt in 3 s). Links/rechts hören im Handtest.
- [ ] **Step 4: Commit** `Eigene Bewegung Task 6: Fußschritt-Marken auf den umgerechneten Animationen`

---

### Task 7: Tempo und Kamera wie auf der Demo-Karte

**Files:** Modify `Tools/bewegung_setup.py` (Teil `tempo`), `BP_AshPlayerCharacter` (bzw. ESRPG-Eltern-Werte über die Ash-Figur)

Demo-Werte (gelesen 12.10.): Joggen 500, Rennen 800, Gehen 100 (eigene Taste), Beschleunigung 1500, Bremsen 2000, Reibung 8,
Drehrate 500, Sprung 700, Luftsteuerung 0,35, Schwerkraft 1,75; Kamera-Arm 300, kein Versatz, kein Nachlauf, Sichtfeld 90.

- [ ] **Step 1: Prüfung zuerst (Teil `tempo pruefen`)**: liest an der Ash-Figur alle Float-Variablen mit `Speed` im Namen sowie
  `DefaultCameraLength`/`DefaultCameraOffset`/`DefaultCameraLag` und die CMC-Werte; erwartet Joggen 500 / Rennen 800 / Arm 300 /
  Nachlauf aus. Expected vorher: FAIL mit den Ist-Werten (ESRPG 250/450/600) – Ist-Werte ins Ledger.
- [ ] **Step 2: Teil `tempo setzen`**: an `BP_AshPlayerCharacter` (Klassen-Standard) die Variable mit Ist-Wert 450 → 500, 600 → 800;
  Gehen (250) bleibt (Ruling: Gehen ist in Ash kein eigener Modus; der Blend Space mischt dort Gehen/Joggen). CMC: Beschleunigung
  1500, Bremsen 2000, Reibung 8, Sprung 700, Luftsteuerung 0,35, Schwerkraft 1,75. Kamera: `DefaultCameraLength` 300,
  `DefaultCameraOffset` (0,0,0), `DefaultCameraLag` aus. Drehrate bleibt 540 aus `AshGASPMove` (nahe an 500).
- [ ] **Step 3**: `tempo pruefen` → PASSED; `python Tools/ue_remote.py "G:/Game/Tools/check_first_person.py"` (Ich-Sicht-Wechsel nutzt
  die Standardwerte) → PASSED; `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py laufen_bew" ASH-GASPBEW` → PASSED.
- [ ] **Step 4: Commit** `Eigene Bewegung Task 7: Tempo und Kamera wie Demo-Karte`

**Risiko für den Review:** Wolf (Paket 7d) jagt mit seiner Geschwindigkeit; Rennen 800 kann ihm davonlaufen → im Handtest prüfen,
nicht hier ändern.

---

### Task 8: Doku, Handtest-Seite, Abschluss

- [ ] `docs/reference/bewegung-einbau.md`: Herkunft (Fab `bb02b540-c806-40a9-90bf-49bfd7c4f9a4`), Wiederherstellung (Fab → Lager →
  Vendor-Umzug → Kopie nach Ash, Task 1), Aufbau (Linked Anim Graph, `AshHaltung`-Tabelle, Ducken-Weiche, Fußschritt-Marken),
  Werkzeuge, Grenzen (kein Schräg-vorwärts, Rennen nur F/L/R, Anlaufen/Stoppen/Drehen-auf-der-Stelle noch nicht genutzt).
  `gasp-einbau.md` oben auf „abgelöst durch bewegung-einbau.md“ setzen.
- [ ] `docs/analysis/2026-10-11-animations-kapitel-stand.md` §9 „Eigene Bewegung gebaut“.
- [ ] `docs/anleitungen/editor-einstellungen.md`: Abschnitt „Bewegung: wo stelle ich was ein“ (Tempo, Kamera, Haltungs-Zuordnung,
  Blend Spaces).
- [ ] Handtest-Seite (Artifact mit db, Muster VW6jJMwgx7PcquhUnCCkym): Stehen, Gehen/Joggen/Rennen, Richtungen, Springen, Ducken je
  Haltung (bloß, Schwert, Speer, Bogen), Angriff, Ausweichen, Schwimmen rein/raus, Ich-Sicht, Anvisieren, Koop, Fußschritte, Kamera,
  Wolf-Jagd.
- [ ] Gesamt-Review des Zweigs (frischer Prüfer), Ledger-Rulings an S7even.
- [ ] Commit `Eigene Bewegung Task 8: Doku und Handtest`.

**Nicht in diesem Plan (später):** Anlaufen/Stoppen/Drehen auf der Stelle als eigene Zustände; Überlebens-Handlungen (Holz hacken,
Abbauen, Häuten, Essen, Schlafen) als Montagen in `DT_AshAnimations_Player`; GASP-Abbau (Vendor/GASP, Plugins, `AshGASPRotationMode`,
Variable `Puppet`); Gehen-Taste.
