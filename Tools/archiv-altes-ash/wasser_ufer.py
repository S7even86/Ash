# Brandung am Ufer (30.10.): Oceanology erkennt flaches Ufer erst über eine Höhenaufnahme der Landschaft (Runtime Virtual
# Texture). Setzt auf L_AshTests_V2 einen Oceanology-Manager (Label Ash_OceanManager, Ordner Ash/Wasser) mit der Landschaft als
# Grenze und trägt bei der Landschaft die Oceanology-Höhentextur ein (SetupLandscapeOrGroundMesh – sonst bleibt die Landschaft
# unverändert). Beim Spielstart nimmt der Manager die Höhen auf und gibt sie Meer und See (bAutoConfigureWater): Schaum und
# ruhige Wellen im Flachen; dazu Ufer-Schaum über Distanzfelder am Meer. Ersetzt beim erneuten Lauf nur den eigenen Manager.
# Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/wasser_ufer.py   → Log ASH-UFER
import unreal
TAG = "ASH-UFER"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()
if ues.get_game_world() or not w:
    unreal.log(f"{TAG} FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2":
    unreal.log(f"{TAG} FAILED offen ist {w.get_name()}")
else:
    acts = eas.get_all_level_actors()
    for a in acts:
        if a.get_actor_label() == "Ash_OceanManager":
            eas.destroy_actor(a)
    land = next(a for a in acts if isinstance(a, unreal.Landscape))
    m = eas.spawn_actor_from_class(unreal.OceanologyManager, unreal.Vector(0, 0, 0), unreal.Rotator())
    m.set_actor_label("Ash_OceanManager")
    m.set_folder_path("Ash/Wasser")
    m.set_editor_property("bounds_align_actor", land)          # löst SetBoundsAlignActor aus (PostEditChangeProperty)
    # Grenze = Landschaft: der Manager ist ein Würfel von 0 bis 1 in seinem Raum, Lage = untere Ecke, Maßstab = Größe
    o, e = land.get_actor_bounds(False)
    m.set_actor_location(o - e, False, False)
    m.set_actor_scale3d(e * 2.0)
    hm = m.get_editor_property("heightmap_component")
    hm.call_method("SetupLandscapeOrGroundMesh")
    vt = m.get_editor_property("heightmap_virtual_texture_component")
    # Ufer-Schaum über Distanzfelder (Oceanology Foam.DistanceFields, Tiefe RVT.DepthForDFFoam)
    meer = next(a for a in acts if a.get_actor_label() == "Ash_Meer")
    foam = meer.get_editor_property("foam")
    foam.set_editor_property("distance_fields", True)
    meer.set_editor_property("foam", foam)
    tex = vt.get_editor_property("virtual_texture")
    rvts = [t.get_name() for t in land.get_editor_property("runtime_virtual_textures")]
    ok = les.save_current_level()
    unreal.log(f"{TAG} {'PASSED' if 'RVT_Heightmap' in rvts else 'FAILED'} Manager bei {m.get_actor_location()} Maßstab {m.get_actor_scale3d()}, "
               f"Textur {tex.get_name() if tex else None}, Landschaft-Texturen {rvts}, gespeichert={ok}")
