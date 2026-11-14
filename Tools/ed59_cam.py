"""ed59: Probe Kamera in L_AshLobby: Ansichtsziel und Constrain-Schalter je Szene (nur lesen)."""
import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L, ed57_lobby as LB, time
L.take_lock("cam")
m=alt=None
try:
    L.editor("import unreal\nM='/Game/Ash/World/Maps/L_AshLobby'\nif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=M: unreal.EditorLoadingAndSavingUtils.load_map(M)\n",240)
    time.sleep(3)
    m,alt=L.play_start(1280,720,6); time.sleep(4)
    for n in ("lager",):
        o,nach,*_=LB.SZENEN[n]
        L.ed(o); time.sleep(2)
        if nach: L.ed(nach); time.sleep(2)
        print(n, L.ed("""
pc=unreal.GameplayStatics.get_player_controller(w,0)
vt=pc.get_view_target()
print('VT', vt.get_name(), vt.get_class().get_name())
for c in vt.get_components_by_class(unreal.CameraComponent): print('CAM', c.get_name(), c.get_editor_property('constrain_aspect_ratio'), c.get_editor_property('aspect_ratio'))
cm=pc.player_camera_manager
print('PCM', cm.get_class().get_name())
for p in ('default_aspect_ratio','default_constrain_aspect_ratio','constrain_aspect_ratio'):
    try: print(p, cm.get_editor_property(p))
    except Exception as e: print(p,'-')
pov=cm.get_camera_cache_view() if hasattr(cm,'get_camera_cache_view') else None
print('POV', pov)
lp=pc.player.get_editor_property('aspect_ratio_axis_constraint') if hasattr(pc.player,'get_editor_property') else None
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor): print('ALL', a.get_name(), a.get_component_by_class(unreal.CameraComponent).get_editor_property('constrain_aspect_ratio'))
"""))
        L.ed("E.zu(w)")
finally:
    L.play_stop(m,alt); L.free_lock()
