# Eigene Blender-Modelle nach Ash holen (S7even 08.10.: „hochladen und direkt einbauen“):
#   Fackel      Tools/blender/out/SM_AshTorch_001.fbx  -> /Game/Ash/Items/Torch/  (+ SM_AshTorch_Burning_001 = gleiches Mesh, Kopf verkohlt + Glut)
#   Siegelkette Tools/blender/out/siegel/SM_AshSiegelkette_001.fbx -> /Game/Ash/Items/Siegelkette/
# Materialien als Instanzen von /InterchangeAssets/Materials/PBRSurfaceMaterial_MR (Textur + <Map>Weight = 1, Glut/Glimmen über
# EmissiveColorMap mit kleinerem Gewicht). Holz/Seil-Normal- und Rauheitskarten kommen aus /Game/Vendor/Sketchfab/primal_hunter
# (CC-BY minghau). Wiederholbar (ersetzt). Danach Tabellen: ash_meshes.csv (Weapon_Torch), ash_items_slice.csv (Ash_Siegelkette).
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/import_own_assets.py" --timeout 600
import os
import unreal

TAG = "ASH-OWNIMPORT"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MASTER = unreal.load_asset("/InterchangeAssets/Materials/PBRSurfaceMaterial_MR")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
B = "G:/Game/Tools/blender/out/"


def imp(files, dest):
    tasks = []
    for f in files:
        t = unreal.AssetImportTask()
        for k, v in (("filename", f), ("destination_path", dest), ("automated", True), ("save", True), ("replace_existing", True)):
            t.set_editor_property(k, v)
        tasks.append(t)
    tools.import_asset_tasks(tasks)
    return [p for t in tasks for p in t.get_editor_property("imported_object_paths")]


def tex(path, kind="color"):
    t = unreal.load_asset(path)
    if kind == "normal":
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property("srgb", False)
    elif kind == "mask":
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        t.set_editor_property("srgb", False)
    eal.save_loaded_asset(t)
    return t


def find(folder, name):
    hit = [p for p in eal.list_assets(folder, True, False) if p.split(".")[-1] == name]
    if not hit:
        raise RuntimeError(f"{TAG}: {name} fehlt in {folder}")
    return hit[0]


def mi(path, maps, emissive_weight=None):
    folder, name = path.rsplit("/", 1)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(name, folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(m, MASTER)
    for slot, t in maps.items():
        mel.set_material_instance_texture_parameter_value(m, slot, t)
        mel.set_material_instance_scalar_parameter_value(m, slot + "Weight", emissive_weight if slot == "EmissiveColorMap" and emissive_weight is not None else 1.0)
    mel.update_material_instance(m)
    eal.save_loaded_asset(m, only_if_is_dirty=False)
    return m


def mesh_setup(path, mats):
    sm = unreal.load_asset(path)
    for i, m in enumerate(mats):
        sm.set_material(i, m)
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    sub.remove_collisions(sm)
    sub.add_simple_collisions(sm, unreal.ScriptCollisionShapeType.NDOP10_Z)
    eal.save_loaded_asset(sm, only_if_is_dirty=False)
    b = sm.get_bounding_box()
    return sm, [round(getattr(b.max, c) - getattr(b.min, c), 1) for c in "xyz"]


PH = "/Game/Vendor/Sketchfab/primal_hunter"
wood_n, wood_r = tex(find(PH, "WoodStick_N"), "normal"), tex(find(PH, "WoodStick_R"), "mask")
rope_n, rope_r = tex(find(PH, "Rope_N"), "normal"), tex(find(PH, "Rope_R"), "mask")

# ---------------- Fackel
T = "/Game/Ash/Items/Torch"
imp([B + "SM_AshTorch_001.fbx"], T)
imp([B + "tex/" + f for f in ("T_AshTorch_Wood_D.png", "T_AshTorch_Cloth_D.png", "T_AshTorch_ClothBurnt_D.png", "T_AshTorch_ClothBurnt_E.png")], T + "/Textures")
td = lambda n: tex(find(T, n))
m_holz = mi(T + "/MI_AshTorch_Holz", {"BaseColorMap": td("T_AshTorch_Wood_D"), "NormalMap": wood_n, "RoughnessMap": wood_r})
m_stoff = mi(T + "/MI_AshTorch_Stoff", {"BaseColorMap": td("T_AshTorch_Cloth_D"), "NormalMap": rope_n, "RoughnessMap": rope_r})
m_brand = mi(T + "/MI_AshTorch_StoffBrand", {"BaseColorMap": td("T_AshTorch_ClothBurnt_D"), "NormalMap": rope_n, "RoughnessMap": rope_r,
                                              "EmissiveColorMap": td("T_AshTorch_ClothBurnt_E")}, emissive_weight=0.6)
torch_path = find(T, "SM_AshTorch_001").split(".")[0]
_, size_t = mesh_setup(torch_path, [m_holz, m_stoff, m_stoff])
burn_path = T + "/SM_AshTorch_Burning_001"
if eal.does_asset_exist(burn_path):
    eal.delete_asset(burn_path)
eal.duplicate_asset(torch_path, burn_path)
mesh_setup(burn_path, [m_holz, m_brand, m_stoff])

# ---------------- Siegelkette
S = "/Game/Ash/Items/Siegelkette"
SB = B + "siegel/"
imp([SB + "SM_AshSiegelkette_001.fbx"], S)
imp([SB + f for f in ("T_Siegelkette_D.png", "T_Siegelkette_N.png", "T_Siegelkette_R.png", "T_Siegelkette_M.png", "T_Siegelkette_E.png", "T_Siegelkette_Leder_D.png")], S + "/Textures")
sd = lambda n, k="color": tex(find(S, n), k)
m_metall = mi(S + "/MI_Siegelkette_Metall", {"BaseColorMap": sd("T_Siegelkette_D"), "NormalMap": sd("T_Siegelkette_N", "normal"),
                                              "RoughnessMap": sd("T_Siegelkette_R", "mask"), "MetallicMap": sd("T_Siegelkette_M", "mask"),
                                              "EmissiveColorMap": sd("T_Siegelkette_E")}, emissive_weight=0.35)
m_leder = mi(S + "/MI_Siegelkette_Leder", {"BaseColorMap": sd("T_Siegelkette_Leder_D"), "NormalMap": rope_n, "RoughnessMap": rope_r})
_, size_s = mesh_setup(find(S, "SM_AshSiegelkette_001").split(".")[0], [m_metall, m_leder])

# vom FBX-Import mitgebrachte Legacy-Materialien entfernen (nicht mehr benutzt)
for folder in (T, S):
    for p in eal.list_assets(folder, True, False):
        a = unreal.load_asset(p)
        if isinstance(a, unreal.MaterialInstanceConstant) and a.get_editor_property("parent") and "FBXLegacy" in a.get_editor_property("parent").get_name():
            eal.delete_asset(p)
print(f"{TAG} Fackel {size_t} cm (+ brennend), Siegelkette {size_s} cm, fertig")
