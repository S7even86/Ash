# AshLager, nach Tools/lager_import_files.py: FBX-Importe kommen mit FBXLegacyPhong/Lambert-Materialien und nur teilweise
# verdrahteten Texturen. Dieses Skript holt fehlende Bilder aus G:/AshLager/Import/<Datum>/<Name>/ als Texturen nach
# (/Game/Sketchfab/<Name>/Textures), hängt jede Legacy-Instanz auf /InterchangeAssets/Materials/PBRSurfaceMaterial_MR um
# (wie Tools/setup_bedroll_mesh.py) und verbindet Grundfarbe/Normal/Rauheit/Metall über den Namen (Materialname im
# Texturnamen, sonst der einzige Textursatz im Ordner). Normal-/Rauheit-/Metall-Texturen ohne sRGB.
# Aufruf am besten im OFFENEN Lager (ue_remote.py --project AshLager), sonst Texturen danach dort neu bauen; headless: UnrealEditor-Cmd.exe <AshLager.uproject> -run=pythonscript
#   -script="G:/Game/Tools/lager_fix_materials.py 2026-10-07" -unattended -nullrhi
import os
import re
import sys
import unreal

ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
DATE = ARGS[0] if ARGS else "2026-10-07"
ONLY = ARGS[1].split(",") if len(ARGS) > 1 else None   # nur diese Ordner
SRC = f"G:/AshLager/Import/{DATE}"
IMG_EXT = (".png", ".jpg", ".jpeg", ".tga")
SLOTS = {"BaseColorMap": r"(basecolor|albedo|diffuse|color|_d$)", "NormalMap": r"(normal|_norm$|_n$)",
         "RoughnessMap": r"(roughness|_rough$|_r$)", "MetallicMap": r"(metallic|metalness|_metal$|_m$)"}
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
master = unreal.load_asset("/InterchangeAssets/Materials/PBRSurfaceMaterial_MR")
tools = unreal.AssetToolsHelpers.get_asset_tools()
log = []
for name in sorted(os.listdir(SRC)):
    dest = f"/Game/Sketchfab/{name}"
    if not eal.does_directory_exist(dest) or (ONLY and name not in ONLY):
        continue
    assets = [unreal.load_asset(p) for p in eal.list_assets(dest, True, False)]
    texs = {a.get_name(): a for a in assets if a.get_class().get_name() == "Texture2D"}
    missing = [os.path.join(SRC, name, f) for f in sorted(os.listdir(os.path.join(SRC, name)))
               if f.lower().endswith(IMG_EXT) and os.path.splitext(f)[0].replace(" ", "_") not in texs]
    tasks = []
    for f in missing:
        t = unreal.AssetImportTask()
        for k, v in (("filename", f), ("destination_path", dest + "/Textures"), ("automated", True), ("save", True), ("replace_existing", False)):
            t.set_editor_property(k, v)
        tasks.append(t)
    tools.import_asset_tasks(tasks)
    texs = {a.get_name(): a for a in (unreal.load_asset(p) for p in eal.list_assets(dest, True, False)) if a.get_class().get_name() == "Texture2D"}
    for t in texs.values():   # lod_bias hin und zurück: Importe aus -nullrhi-Läufen haben keine gebauten Texturdaten (07.10.: Grundfarben blieben Schachbrett) – nur im offenen Lager-Editor wirksam
        lb = t.get_editor_property("lod_bias")
        t.set_editor_property("lod_bias", lb + 1)
        t.set_editor_property("lod_bias", lb)
        n = t.get_name().lower()
        if re.search(SLOTS["NormalMap"], n):
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property("srgb", False)
        elif re.search(SLOTS["RoughnessMap"] + "|" + SLOTS["MetallicMap"] + "|ao|opac", n):
            t.set_editor_property("srgb", False)
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        eal.save_loaded_asset(t)
    stems = sorted({re.sub(r"_?(basecolor|albedo|diffuse|color|normal_map|normalgl|normaldx|normal|roughness|metallic|metalness|ao|opacity|opac|rm|bcolor|norm|rough|metal|height|metallicsmoothness|albedotransparency|mixed_ao|[dnrm])$", "", k, flags=re.I) for k in texs})
    for a in assets:
        if a.get_class().get_name() != "MaterialInstanceConstant":
            continue
        par = a.get_editor_property("parent")
        if not par or "FBXLegacy" not in par.get_name():
            continue
        mname = a.get_name().lower().replace("mi_", "")
        own = [k for k in texs if mname and mname in k.lower()] or [k for k in texs if any(s.lower() in mname for s in stems if len(s) > 2)]
        if not own and len(stems) == 1:
            own = list(texs)
        if not own:
            log.append(f"{name}/{a.get_name()}: keine passende Textur (bleibt grau)")
            continue
        mel.set_material_instance_parent(a, master)
        hooked = []
        for slot, pat in SLOTS.items():
            hit = [k for k in own if re.search(pat, k.lower())]
            if slot == "NormalMap":
                hit = sorted(hit, key=lambda k: "dx" in k.lower())   # GL vor DX
            if hit:
                mel.set_material_instance_texture_parameter_value(a, slot, texs[hit[0]])
                mel.set_material_instance_scalar_parameter_value(a, slot + "Weight", 1.0)   # ohne Gewicht bleibt die Textur aus (grau/schwarz)
                hooked.append(f"{slot}={hit[0]}")
        mel.update_material_instance(a)
        eal.save_loaded_asset(a, only_if_is_dirty=False)
        log.append(f"{name}/{a.get_name()}: {', '.join(hooked)}")
for line in log:
    unreal.log_warning("ASH-LAGERMAT " + line)
unreal.log_warning(f"ASH-LAGERMAT fertig ({len(log)} Materialien)")
