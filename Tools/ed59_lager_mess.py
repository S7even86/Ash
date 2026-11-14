"""ed59: Messung Lager: Bildposition der eigenen Figur (Anteil der Bildbreite) je Groesse, ohne und mit 100 cm Kameraversatz. Nur Anzeige."""
import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L, ed57_lobby as LB, time
L.take_lock("lagermess")
m=alt=None
CODE = """
pc=unreal.GameplayStatics.get_player_controller(w,0)
cam=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if a.get_name()=='CameraActor_1'][0]
own=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_name()=='BP_LobbyPod2_1'][0]
vp=unreal.WidgetLayoutLibrary.get_viewport_size(w)
def proj():
    r=pc.project_world_location_to_screen(own.get_actor_location()+unreal.Vector(0,0,90), False)
    p=r[1] if isinstance(r,tuple) else r
    return round(p.x/vp.x,4)
print('X0', proj(), 'camY', cam.get_actor_location())
"""
CODE2 = """
cam.add_actor_local_offset(unreal.Vector(0,100,0), False, False)
"""
try:
    L.editor("import unreal\nM='/Game/Ash/World/Maps/L_AshLobby'\nif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=M: unreal.EditorLoadingAndSavingUtils.load_map(M)\n",240)
    time.sleep(3)
    m,alt=L.play_start(1280,720,6); time.sleep(4)
    o,nach,*_=LB.SZENEN["lager"]
    L.ed(o); time.sleep(5)
    for s in ["1024x768","1280x800","1920x1080","2560x1080","3440x1440"]:
        L.setze_groesse(s); time.sleep(1.5)
        print("==", s); print(L.ed(CODE))
        L.ed(CODE.split("print('X0'")[0].replace("def proj","def proj")+"cam.add_actor_local_offset(unreal.Vector(0,100,0), False, False)"); time.sleep(0.8)
        print("mit100", L.ed(CODE))
        L.ed(CODE.split("print('X0'")[0]+"cam.add_actor_local_offset(unreal.Vector(0,-100,0), False, False)"); time.sleep(0.5)
    L.ed("E.zu(w)")
finally:
    L.play_stop(m,alt); L.free_lock()
