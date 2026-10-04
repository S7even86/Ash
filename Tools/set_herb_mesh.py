"""Mesh einer Sammelpflanze im Tal tauschen und alle gesetzten Pflanzen an gleicher Stelle in neuer Größe neu setzen (04.10.,
Ressourcen-Optik). Findet die Instanzen über die Sammel-Klasse (BP_AshInstanced_<Art>), nicht über das Mesh - Deko mit gleichem Mesh
bleibt unberührt. Setzt Mesh der Foliage-Typen, DefaultMesh des Sammel-BPs (Teststationen, Sammel-Actor) und speichert.
Aufruf: ue_remote.py "G:/Game/Tools/set_herb_mesh.py <Art> <Mesh-Pfad> <Skala von> <Skala bis>" --project Ash --timeout 900
  Art: Yarrow | Moss | Nettle      (L_AshValley offen, kein Play)"""
import random
import sys
import unreal

TAG = "ASH-KRAUT"
R = "/Game/Ash/Items/Resources/"
eal = unreal.EditorAssetLibrary
ART = {"Yarrow": ("BP_AshInstanced_Yarrow", "BP_AshCollectable_Herb_Yarrow", ["FT_AshCollectable_Yarrow"]),
       "Moss": ("BP_AshInstanced_Moss", "BP_AshCollectable_Herb_Moss", ["FT_AshCollectable_Moss", "FT_AshCollectable_MossValley"]),
       "Nettle": ("BP_AshInstanced_Nettle", "BP_AshCollectable_Herb_Nettle", ["FT_AshCollectable_Nettle"])}
art, mesh_path, s0, s1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
ic_name, bp_name, ft_names = ART[art]
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()
                 if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))])
mesh = unreal.load_asset(mesh_path)
if not mesh:
    raise RuntimeError(f"{TAG}: Mesh fehlt {mesh_path}")
ic = unreal.load_asset(R + ic_name).generated_class()
main_ft = unreal.load_asset(R + ft_names[0])
ts = []
for ifa in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.InstancedFoliageActor):
    for c in ifa.get_components_by_class(ic):
        ts += [c.get_instance_transform(i, True) for i in range(c.get_instance_count())]
if not ts:
    raise RuntimeError(f"{TAG}: keine Instanzen von {ic_name} gefunden - nichts verändert")
unreal.InstancedFoliageActor.remove_all_instances(world, main_ft)   # nur der Haupttyp hat im neuen Tal Instanzen
for n in ft_names:
    ft = unreal.load_asset(R + n)
    ft.set_editor_property("mesh", mesh)
    ft.set_editor_property("affect_distance_field_lighting", True)
    eal.save_loaded_asset(ft, False)
bp = unreal.load_asset(R + bp_name)
unreal.get_default_object(bp.generated_class()).set_editor_property("DefaultMesh", mesh)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
eal.save_loaded_asset(bp, False)
rnd = random.Random(4102051)
unreal.InstancedFoliageActor.add_instances(world, main_ft, [unreal.Transform(t.translation, unreal.Rotator(roll=0, pitch=0, yaw=rnd.uniform(0, 360)),
                                                                             unreal.Vector(1, 1, 1) * rnd.uniform(s0, s1)) for t in ts])
e = mesh.get_bounds().box_extent
print(f"{TAG} {art}: {len(ts)} Pflanzen neu mit {mesh.get_name()} ({e.x * 2 / 100:.2f} x {e.z * 2 / 100:.2f} m) x{s0}-{s1}; "
      f"gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
