# 28.10. Essen-Umzug Fortsetzung A2: Saatsäckchen als Bodenmodelle der Samen (Building_Farming_Seeds_*). Vorlage ist der Maisschrot-Sack
# (SM_AshShreddedCorn_001, Viking FoodBagSeed), verkleinert auf 15 cm (Vorschlag), je Sorte eigenes Korn-Material (Texturen aus
# Tools/blender_samen.py; Mais nutzt das gelbe Maisschrot-Korn). Wiederholbar. Danach ash_meshes.csv + apply_meshes, render_icons, apply_icons.
# Aufruf: ue_remote.py "G:/Game/Tools/essen_samen.py" --project Ash   (kein Play)
import unreal

TAG = "ASH-SAMEN"
Q = "G:/AshLager/Quellen/Fisch_Mais"
F = "/Game/Ash/Items/Food/"
Z = "/Game/Ash/Items/Farming/Seeds"   # 28.10. S7even: eigener Ordner Farming (vorher Food/Seeds)
SACK, SACK_MI = F + "ShreddedCorn/SM_AshShreddedCorn_001", F + "ShreddedCorn/MI_AshShreddedCorn"
SORTEN = {"Corn": F + "ShreddedCorn/T_AshShreddedCorn_BaseColor", "Beet": None, "Pumpkin": None, "Pepper": None, "Cabbage": None}
ZIEL = 15.0
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
tasks = []
for s, tex in SORTEN.items():
    if tex is None:
        t = unreal.AssetImportTask()
        t.filename, t.destination_path, t.automated, t.save, t.replace_existing = f"{Q}/T_AshSeeds_{s}_BaseColor.png", Z, True, True, True
        tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for s, tex in SORTEN.items():
    tex = unreal.load_asset(tex or f"{Z}/T_AshSeeds_{s}_BaseColor")
    mi_p, sm_p = f"{Z}/MI_AshSeeds_{s}", f"{Z}/SM_AshSeeds_{s}_001"
    if not eal.does_asset_exist(mi_p):
        eal.duplicate_asset(SACK_MI, mi_p)
    mi = unreal.load_asset(mi_p)
    mel.set_material_instance_texture_parameter_value(mi, "Base Layer Albedo Map", tex)
    eal.save_asset(mi_p, only_if_is_dirty=False)
    if not eal.does_asset_exist(sm_p):
        eal.duplicate_asset(SACK, sm_p)
    m = unreal.load_asset(sm_p)
    b = m.get_bounding_box()
    f = ZIEL / max(b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)
    if abs(f - 1.0) > 0.02:
        d = m.get_static_mesh_description(0)
        for i in range(d.get_vertex_count()):
            v = unreal.VertexID(i)
            d.set_vertex_position(v, d.get_vertex_position(v) * f)
        m.build_from_static_mesh_descriptions([d], False)
        sme.remove_collisions(m)
        sme.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX)
    for i, slot in enumerate(m.static_materials):
        if str(slot.material_slot_name) == "FoodSeed":
            m.set_material(i, mi)
    eal.save_asset(sm_p, only_if_is_dirty=False)
    b = m.get_bounding_box()
    print(f"{TAG} {s}: {sm_p.split('/')[-1]} {b.max.x - b.min.x:.0f} x {b.max.y - b.min.y:.0f} x {b.max.z - b.min.z:.0f} cm, Korn {tex.get_name()}")
