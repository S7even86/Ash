# Schneiderbank aus Blender nach Ash holen (Kapitel 16, S7even 29.10. „ab nach Ash“): Tools/blender/out/SM_AshTailorBench_001.fbx
# (Tools/blender/make_schneiderbank.py) -> /Game/Ash/Items/TailorBench/. Slots: Holz = Brushify MI_Wood_LightPlain (helle Eiche ohne Bretterfugen wie
# im Konzeptblatt), Eisen = Brushify MI_RustedMetal, Stoffe = drei eigene Kinder von MI_AshTorch_Stoff mit eigener Farbe.
# Kollision eine einfache Box, vom FBX mitgebrachte Materialien werden entfernt. Wiederholbar (ersetzt).
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/import_tailorbench.py" --timeout 300
import unreal

TAG = "ASH-TAILORIMPORT"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
SRC = "G:/Game/Tools/blender/out/SM_AshTailorBench_001.fbx"
DEST = "/Game/Ash/Items/TailorBench"
HOLZ = "/Game/Vendor/Brushify/DesignPacks/MasterMaterial/Presets/Wood/MI_Wood_LightPlain"
EISEN = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/MetalPot/MI_RustedMetal"
STOFF = "/Game/Ash/Items/Torch/MI_AshTorch_Stoff"
FARBEN = {"M_Leinen": ("MI_AshTailor_Leinen", (0.42, 0.37, 0.28)), "M_Stoff_Rot": ("MI_AshTailor_Rot", (0.28, 0.035, 0.04)),
          "M_Stoff_Gruen": ("MI_AshTailor_Gruen", (0.12, 0.15, 0.08))}

t = unreal.AssetImportTask()
for k, v in (("filename", SRC), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
    t.set_editor_property(k, v)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
paths = list(t.get_editor_property("imported_object_paths"))
mesh_path = [p.split(".")[0] for p in paths if p.split(".")[-1] == "SM_AshTailorBench_001"]
if not mesh_path:
    raise RuntimeError(f"{TAG}: Modell nicht importiert ({paths})")
sm = unreal.load_asset(mesh_path[0])

eltern = unreal.load_asset(STOFF)
mis = {"M_Holz": unreal.load_asset(HOLZ), "M_Eisen": unreal.load_asset(EISEN)}
for slot, (name, farbe) in FARBEN.items():
    pfad = f"{DEST}/Materials/{name}"
    mi = unreal.load_asset(pfad) if eal.does_asset_exist(pfad) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, f"{DEST}/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, eltern)
    mel.set_material_instance_vector_parameter_value(mi, "BaseColor", unreal.LinearColor(*farbe, 1.0))
    mel.set_material_instance_scalar_parameter_value(mi, "BaseColorMapWeight", 0.5)   # halb Farbe, halb Gewebe der Fackel
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    mis[slot] = mi
for i, s in enumerate(sm.get_editor_property("static_materials")):
    sm.set_material(i, mis[str(s.material_slot_name)])
sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
sub.remove_collisions(sm)
sub.add_simple_collisions(sm, unreal.ScriptCollisionShapeType.BOX)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
for p in eal.list_assets(DEST, False, False):
    if p.split("/")[-1].split(".")[0] in FARBEN or p.split("/")[-1].split(".")[0] in ("M_Holz", "M_Eisen"):
        eal.delete_asset(p.split(".")[0])
b = sm.get_bounding_box()
print(f"{TAG} {mesh_path[0]}: {b.min.x:.0f}..{b.max.x:.0f} x {b.min.y:.0f}..{b.max.y:.0f} x {b.min.z:.0f}..{b.max.z:.0f} cm, "
      f"Slots {[(str(s.material_slot_name), s.material_interface.get_name()) for s in sm.get_editor_property('static_materials')]}, "
      f"Stoff-Karte {mel.get_material_instance_texture_parameter_value(eltern, 'BaseColorMap')}, "
      f"Gewicht {mel.get_material_instance_scalar_parameter_value(eltern, 'BaseColorMapWeight')}")
