# 01.11. (S7even, Bild aus dem Paket: „Holz leuchtet“): Deko-Scheite im Schmiede-Hof nutzten M_Firewood_01 (Vendor-Material mit Glut).
# Tauscht auf V2 jedes Deko-Modell mit diesem Material gegen den unbeleuchteten Holzklotz und speichert die Karte.
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
klotz = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.get_actor_label() == "V2_Hof_Schmiede_klotz_2").static_mesh_component.get_editor_property("static_mesh")
n = 0
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if any(m and m.get_name() == "M_Firewood_01" for m in c.get_materials()):
            print(a.get_actor_label(), a.get_class().get_name(), c.get_name())
            if isinstance(a, unreal.StaticMeshActor):
                c.set_editor_property("override_materials", [])
                c.set_static_mesh(klotz)
                n += 1
print("getauscht:", n, "gespeichert:", unreal.EditorLoadingAndSavingUtils.save_map(w, "/Game/Ash/Dev/Maps/L_AshTests_V2"))
