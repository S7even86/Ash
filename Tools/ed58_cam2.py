import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L, ed57_lobby as LB, time
L.take_lock("cam")
m=alt=None
try:
    L.editor("import unreal\nM='/Game/Ash/World/Maps/L_AshLobby'\nif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=M: unreal.EditorLoadingAndSavingUtils.load_map(M)\n",240)
    time.sleep(3)
    m,alt=L.play_start(1280,720,6); time.sleep(4)
    for n in ("lager","aussehen_full"):
        o,nach,*_=LB.SZENEN[n]
        L.ed(o); time.sleep(2)
        if nach: L.ed(nach); time.sleep(2)
        print(n, L.ed("""
pc=unreal.GameplayStatics.get_player_controller(w,0)
vt=pc.get_view_target()
print('VT', vt.get_name())
for c in vt.get_components_by_class(unreal.CameraComponent): print(c.get_editor_property('constrain_aspect_ratio'), c.get_editor_property('field_of_view'))
cm=pc.player_camera_manager
print('PCM', cm.get_class().get_name())
"""))
        L.ed("E.zu(w)")
finally:
    L.play_stop(m,alt); L.free_lock()
