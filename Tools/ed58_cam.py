import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L, time
L.take_lock("cam")
m=alt=None
try:
    L.editor("import unreal\nM='/Game/Ash/World/Maps/L_AshLobby'\nif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=M: unreal.EditorLoadingAndSavingUtils.load_map(M)\n",240)
    time.sleep(3)
    m,alt=L.play_start(1280,720,6); time.sleep(4)
    print(L.ed("""
pc=unreal.GameplayStatics.get_player_controller(w,0)
vt=pc.get_view_target()
print('VT', vt.get_path_name())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.CameraComponent):
        print('CAM', a.get_path_name(), c.get_name(), c.get_editor_property('constrain_aspect_ratio'), c.get_editor_property('aspect_ratio'))
"""))
finally:
    L.play_stop(m,alt); L.free_lock()
