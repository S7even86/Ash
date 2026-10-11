"""Bestandsaufnahme: welche Animationen benutzt Ash wirklich (11.10., Animations-Kapitel).
Headless: UnrealEditor-Cmd Ash.uproject -run=pythonscript -script="G:/Game/Tools/anim_inventory.py" -unattended -nullrhi
Schreibt nach Ash/Saved/anim_inventory/: Tabellen als CSV (Spieler-/Banditen-Animationen, Gegenstände) und
benutzt.csv = jede Animation/Montage/Blendspace, die von einer Figur, einem ABP oder einer Tabelle aus erreicht wird."""
import csv
import os
import unreal

OUT = unreal.Paths.project_saved_dir() + "anim_inventory/"
os.makedirs(OUT, exist_ok=True)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.search_all_assets(True)
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                             include_searchable_names=False, include_soft_management_references=False,
                                             include_hard_management_references=False)
TABLES = ["/Game/Ash/Characters/Animations/DT_AshAnimations_Player", "/Game/Ash/Characters/Enemies/DT_AshAnimations_Bandit",
          "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems", "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_PlayerStancePresets",
          "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_PlayerStanceInteractions", "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items_Abilities"]
for t in TABLES:
    dt = unreal.load_asset(t)
    if dt:
        open(OUT + t.split("/")[-1] + ".csv", "w", encoding="utf-8").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))

# Wurzeln: Spielfigur(en), Gegner, ihre ABPs, die Tabellen
ROOTS = ["/Game/Ash/Characters/Player/BP_AshPlayerCharacter", "/Game/Ash/Characters/Player/BP_AshPlayerCharacter_F",
         "/Game/Ash/Characters/Animations/Retargeted/ABP_Jess_MH"] + TABLES[:2]
for d in ("/Game/Ash/Characters/Enemies", "/Game/Ash/Items", "/Game/Ash/Systems"):
    ROOTS += sorted({p.split(".")[0] for p in unreal.EditorAssetLibrary.list_assets(d, recursive=True, include_folder=False)
                     if p.split("/")[-1].startswith(("BP_", "ABP_", "AC_", "DT_"))})
ANIM_CLASSES = {"AnimSequence", "AnimMontage", "BlendSpace", "BlendSpace1D", "AimOffsetBlendSpace", "AimOffsetBlendSpace1D", "PoseAsset"}
found = {}   # Paket -> (Klasse, erste Wurzel)
for root in ROOTS:
    seen, todo = set(), [root]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        for ad in ar.get_assets_by_package_name(p):
            cls = str(ad.asset_class_path.asset_name)
            if cls in ANIM_CLASSES:
                found.setdefault(p, (cls, root.split("/")[-1]))
        for d in ar.get_dependencies(p, opts) or []:
            d = str(d)
            # nicht in fremde Figuren-Welten laufen (ESRPG-Demo, Vendor-Karten): nur Anim-Assets und Ash/ESRPG-Blueprints folgen
            if d.startswith("/Game/") and not d.startswith(("/Game/Vendor/GASP", "/Game/Ash/Dev")):
                todo.append(d)
with open(OUT + "benutzt.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Paket", "Klasse", "erreicht_von"])
    for p in sorted(found):
        w.writerow([p, *found[p]])
unreal.log_warning(f"ASH-ANIMINV benutzt={len(found)} Tabellen={len(TABLES)} -> {OUT}")

# Einzelheiten je Animation: Länge, Skelett und wer direkt darauf zeigt (Tabelle, ABP, Blendspace, Montage, Blueprint)
with open(OUT + "details.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Paket", "Klasse", "Laenge_s", "Skelett", "direkt_benutzt_von"])
    for p in sorted(found):
        cls = found[p][0]
        a = unreal.load_asset(p)
        length = ""
        try:
            length = f"{a.get_play_length():.2f}" if hasattr(a, "get_play_length") else ""
        except Exception:
            pass
        skel = ""
        try:
            s = a.get_editor_property("skeleton")
            skel = s.get_name() if s else ""
        except Exception:
            pass
        refs = sorted({str(r).split("/")[-1] for r in (ar.get_referencers(p, opts) or []) if str(r).startswith("/Game/")})
        w.writerow([p, cls, length, skel, ";".join(refs)])
unreal.log_warning(f"ASH-ANIMINV details geschrieben")
