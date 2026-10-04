"""Megascans Aquatic für Ash vorbereiten (04.10.): Nanite an für die genutzten Meshes (Sumpfgras Var1-3, Seerosen), Texturen auf 4K
begrenzen (Import-Regel: 8K -> 4K). Aufruf: ue_remote.py "G:/Game/Tools/prep_aquatic.py" --project Ash --timeout 1200   (kein Play)"""
import unreal

TAG = "ASH-AQUATIC"
eal = unreal.EditorAssetLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
P = "/Game/Vendor/MS_Aquatic/3D_Plants/"
MESHES = [P + "Swamp_Grass_00/tefocd1r_Var1_LOD0_1", P + "Swamp_Grass_00/tefocd1r_Var2_LOD0_2", P + "Swamp_Grass_00/tefocd1r_Var3_LOD0_3",
          P + "Hardy_Water_Lily_00/uc2kajgia_Var2_LOD0_2", P + "Hardy_Water_Lily_00/uc2kajgia_Var5_LOD0_5", P + "Hardy_Water_Lily_00/uc2kajgia_Var6_LOD0_6"]
for p in MESHES:
    m = unreal.load_asset(p)
    ns = m.get_editor_property("nanite_settings")
    if not ns.enabled:
        ns.enabled = True
        smes.set_nanite_settings(m, ns, apply_changes=True)
    eal.save_loaded_asset(m, False)
n = 0
for folder in ("Swamp_Grass_00", "Hardy_Water_Lily_00"):
    for p in eal.list_assets(P + folder, False, False):
        if str(eal.find_asset_data(p).asset_class_path.asset_name) != "Texture2D":
            continue
        t = unreal.load_asset(p)
        if t.get_editor_property("max_texture_size") != 4096:
            t.set_editor_property("max_texture_size", 4096)
            eal.save_loaded_asset(t, False)
            n += 1
print(f"{TAG} Nanite an: {len(MESHES)} Meshes, Texturen auf 4K begrenzt: {n}")
