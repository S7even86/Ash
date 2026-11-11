# Kapitel 16 (31.10., STAND: „Suppen-Symbole sind leere Schalen“, „Honig-Symbol grau“): Bühnenmodelle fürs Symbol: das Bodenmodell des Gerichts plus eine gefüllte Oberfläche in Gerichtsfarbe.
# Dazu die Kleiderpuppe als Standmodell (Vorschau und Symbol). Liegt in /Game/Ash/UI/Icons/Buehne, nur für render_icons (Wrapper mit ASH_ICON_NUR_MODELL). Ändert keine Tabelle.
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/build_essen_symbole.py" --timeout 200
import csv

import unreal

TAG = "ASH-ESSENSYMBOLE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DEST = "/Game/Ash/UI/Icons/Buehne"
SCHALE, TOPF = (0.66, 0.72), (0.90, 0.46)    # Fläche: Anteil an der Höhe und an der Breite des Modells
GERICHTE = {  # Zeile: (Farbe, Modell, falls nicht aus ash_items_slice.csv, Fläche)
    "Ash_Food_Stew": ((0.20, 0.07, 0.02), None, SCHALE),
    "Ash_Food_VegSoup": ((0.42, 0.20, 0.02), None, SCHALE),
    "Ash_Food_FishSoup": ((0.55, 0.46, 0.26), None, SCHALE),
    "Ash_Honey": ((0.85, 0.42, 0.02), "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Jars/S_HoneyJar", TOPF),
}
drops = {r["row"]: r["drop_mesh"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_items_slice.csv", encoding="utf-8"))}
at = unreal.AssetToolsHelpers.get_asset_tools()
for zeile, (farbe, modell, (HOEHE, BREITE)) in GERICHTE.items():
    modell = modell or drops[zeile]
    mi_pfad = f"{DEST}/MI_Sym_{zeile}"
    if not eal.does_asset_exist(mi_pfad):
        f = unreal.MaterialInstanceConstantFactoryNew()
        at.create_asset(mi_pfad.split("/")[-1], DEST, unreal.MaterialInstanceConstant, f)
    mi = unreal.load_asset(mi_pfad)
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*farbe, 1.0))
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    m = unreal.load_asset(modell)
    b = m.get_bounding_box()
    d = min(b.max.x - b.min.x, b.max.y - b.min.y) * BREITE
    z = b.min.z + (b.max.z - b.min.z) * HOEHE
    a1 = eas.spawn_actor_from_object(m, unreal.Vector(0, 0, 0))
    a2 = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cylinder"), unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, z))
    a2.set_actor_scale3d(unreal.Vector(d / 100, d / 100, 0.01))
    a2.static_mesh_component.set_material(0, mi)
    ziel = f"{DEST}/SM_Sym_{zeile}"
    if eal.does_asset_exist(ziel):
        eal.delete_asset(ziel)
    mm = unreal.MeshMergingSettings()
    mm.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
    opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/Sym_{zeile}", mesh_merging_settings=mm)   # setzt selbst SM_ davor
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors([a1, a2], opt)
    print(f"{TAG} {zeile}: {modell.split('/')[-1]}, gespeichert {eal.save_asset(ziel, only_if_is_dirty=False)}")

# Kleiderpuppe als Standmodell (ohne Kleidung): Körper aus dem MetaHuman, Holzmaterial
ziel = "/Game/Ash/Items/Mannequin/SM_AshPuppe"
gs = unreal.GeometryScript_AssetUtils
dm = unreal.new_object(unreal.DynamicMesh)
gs.copy_mesh_from_skeletal_mesh(unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
if not eal.does_asset_exist(ziel):
    at.create_asset("SM_AshPuppe", "/Game/Ash/Items/Mannequin", unreal.StaticMesh, unreal.StaticMeshFactory() if hasattr(unreal, "StaticMeshFactory") else None)
sm = unreal.load_asset(ziel)
aus = unreal.GeometryScriptCopyMeshToAssetOptions()
aus.set_editor_property("replace_materials", True)
aus.set_editor_property("new_materials", [unreal.load_asset("/Game/Ash/Items/Mannequin/M_AshPuppeHolz")])
gs.copy_mesh_to_static_mesh(dm, sm, aus, unreal.GeometryScriptMeshWriteLOD(), True)
print(f"{TAG} Puppe: gespeichert {eal.save_asset(ziel, only_if_is_dirty=False)}")
print(f"{TAG} fertig")
