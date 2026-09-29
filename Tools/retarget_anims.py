# Paket 2 Schritt 5: alle Jess-Animationen (aus ABP_Jess und DT_Animations_Player) auf den MetaHuman umrechnen.
# Ergebnis: /Game/Ash/Characters/Animations/Retargeted/<Name>_MH (ESRPG-Ordner bleiben unberührt), ABP_Jess_MH,
# und DT_AshAnimations_Player (Kopie von DT_Animations_Player mit den _MH-Animationen).
# DRY = True zählt nur. Beide MetaHumans teilen das Skelett metahuman_base_skel, ein Durchlauf reicht für M und F.
import csv
import io
import unreal

DRY = False
OUT = "/Game/Ash/Characters/Animations/Retargeted"
ANIM_CLASSES = {"AnimSequence", "AnimMontage", "BlendSpace", "BlendSpace1D", "AimOffsetBlendSpace",
                "AimOffsetBlendSpace1D", "AnimComposite", "PoseAsset", "AnimBlueprint"}
reg = unreal.AssetRegistryHelpers.get_asset_registry()
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)
ROOTS = ["/Game/EasySurvivalRPG/Blueprints/Characters/AnimBlueprints/ABP_Jess",
         "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Animations_Player"]


def asset_data(pkg):
    found = reg.get_assets_by_package_name(pkg)
    return found[0] if found else None


# Alle Animations-Assets einsammeln (auch indirekt, z. B. Montage → Sequenz, Blendspace → Sequenz)
seen, todo, anims = set(), list(ROOTS), []
while todo:
    pkg = todo.pop()
    if pkg in seen:
        continue
    seen.add(pkg)
    for dep in reg.get_dependencies(pkg, opts) or []:
        dep = str(dep)
        if not dep.startswith("/Game/EasySurvivalRPG/") or dep in seen:
            continue
        ad = asset_data(dep)
        if ad and str(ad.asset_class_path.asset_name) in ANIM_CLASSES:
            anims.append(ad)
            todo.append(dep)
abp = asset_data(ROOTS[0])
kinds = {}
for a in anims:
    k = str(a.asset_class_path.asset_name)
    kinds[k] = kinds.get(k, 0) + 1
print("ASH-RETA Quellen:", len(anims), kinds)

# Neuberechnung (Ausgaben existieren schon): nur Einzel-Animationen überschreiben. Montagen/Blendspaces/Aim-Offsets/ABP
# nicht erneut umrechnen – beim Überschreiben legt der Umrechner Kopien <Name>_MH1 an, auf die die neuen Montagen und
# Blendspaces dann zeigen (fehlende Pakete, Figur fiel in sich zusammen, 29.09.). Die vorhandenen Behälter zeigen per
# Pfad auf <Name>_MH und nehmen die neuen Daten automatisch. Danach Editor OHNE Speichern neu starten: das Überschreiben
# leert die Verweise in geladenen Behältern nur im Speicher.
RERUN = bool(unreal.load_asset(f"{OUT}/ABP_Jess_MH"))
if not DRY and RERUN:
    src_mesh = unreal.load_asset("/Game/EasySurvivalRPG/Characters/Jess/Meshes/SK_Jess")
    tgt_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    rtg = unreal.load_asset("/Game/Ash/Characters/Animations/RTG_Jess_To_MH")
    seqs = [a for a in anims if str(a.asset_class_path.asset_name) == "AnimSequence"]
    result = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
        seqs, src_mesh, tgt_mesh, rtg, "", "", "", "_MH", OUT, False, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in result], True)
    # Verweise der neuen Animationen auf Jess (z. B. Basis-Pose additiver Animationen) auf die _MH-Fassung umbiegen
    repointed = []
    for r in result:
        seq = unreal.load_asset(str(r.package_name))
        try:
            ref = seq.get_editor_property("ref_pose_seq")
        except Exception:
            ref = None
        if ref and "/Characters/Jess/" in ref.get_path_name():
            mh = unreal.load_asset(f"{OUT}/{ref.get_name()}_MH")
            if mh:
                seq.modify()
                seq.set_editor_property("ref_pose_seq", mh)
                unreal.EditorAssetLibrary.save_loaded_asset(seq, only_if_is_dirty=False)
                repointed.append(seq.get_name())
    stray = [str(r.asset_name) for r in result if not str(r.asset_name).endswith("_MH")]
    print("ASH-RETA Neuberechnung: Animationen", len(result), "von", len(seqs), "| Basis-Pose umgebogen:", len(repointed),
          "| unerwartete Namen:", stray, "| danach: Editor ohne Speichern neu starten, fix_mh_anim_refs.py ausführen")

if not DRY and not RERUN:
    src_mesh = unreal.load_asset("/Game/EasySurvivalRPG/Characters/Jess/Meshes/SK_Jess")
    tgt_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    rtg = unreal.load_asset("/Game/Ash/Characters/Animations/RTG_Jess_To_MH")
    todo_assets = [abp] + [a for a in anims if str(a.package_name) != ROOTS[0]]
    result = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
        todo_assets, src_mesh, tgt_mesh, rtg, "", "", "", "_MH", OUT, False, True, True)
    print("ASH-RETA erzeugt:", len(result))
    mapping = {}
    for r in result:
        name = str(r.asset_name)
        mapping[name[:-3] if name.endswith("_MH") else name] = str(r.package_name) + "." + name
    unreal.EditorLoadingAndSavingUtils.save_packages(
        [unreal.load_package(str(r.package_name)) for r in result], True)

    # Montagen, die noch Jess-Sequenzen abspielen (passiert, wenn Montage und Sequenz beide in der Eingabeliste stehen),
    # NICHT einzeln neu umrechnen (erzeugt Verweise auf <Name>_MH1) – Tools/fix_montage_refs.py setzt die Verweise.
    def jess_deps(pkg):
        return [str(d) for d in (reg.get_dependencies(pkg, opts) or []) if "/Characters/Jess/" in str(d)]
    still = [str(ad.asset_name) for ad in reg.get_assets_by_path(OUT, recursive=True) if jess_deps(ad.package_name)]
    print("ASH-RETA mit Jess-Abhängigkeit (→ fix_montage_refs.py):", len(still), still[:10])

    # DT_AshAnimations_Player: Kopie mit umgebogenen Verweisen
    src_dt = unreal.load_asset(ROOTS[1])
    dst_path = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player"
    dst = unreal.load_asset(dst_path) or unreal.EditorAssetLibrary.duplicate_asset(ROOTS[1], dst_path)
    text = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(src_dt)
    replaced = 0
    for old_name, new_ref in mapping.items():
        for old_ref in {a.package_name for a in anims if str(a.asset_name) == old_name}:
            old_full = f"{old_ref}.{old_name}"
            if old_full in text:
                replaced += text.count(old_full)
                text = text.replace(old_full, new_ref)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dst, text)
    unreal.EditorAssetLibrary.save_loaded_asset(dst, only_if_is_dirty=False)
    left = [l for l in io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dst)).read().split("/Game/")
            if l.startswith("EasySurvivalRPG/Characters/Jess/Animations")]
    print("ASH-RETA DT_AshAnimations_Player: Verweise ersetzt", replaced, "| noch auf Jess-Animationen:", len(left))
