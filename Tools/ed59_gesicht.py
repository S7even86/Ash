"""ed59: Play-Probe doppeltes Gesicht: alle Akteure mit Skelett-Komponenten nahe der Aussehen-Kamera (nur lesen)."""
import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L, ed57_lobby as LB, time
L.take_lock("gesicht")
m=alt=None
CODE = """
pc=unreal.GameplayStatics.get_player_controller(w,0)
vt=pc.get_view_target(); print('VT', vt.get_name(), vt.get_actor_location())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    cs=a.get_components_by_class(unreal.SkeletalMeshComponent)
    if not cs: continue
    d=(a.get_actor_location()-vt.get_actor_location()).length()
    if d>1500: continue
    print('ACT', a.get_name(), a.get_class().get_name(), 'owner', a.get_owner().get_name() if a.get_owner() else None, a.get_actor_location(), 'hidden', a.is_hidden_ed if False else a.get_editor_property('hidden'))
    for c in cs:
        mesh=c.get_editor_property('skeletal_mesh_asset')
        print('   C', c.get_name(), mesh.get_name() if mesh else None, 'vis', c.is_visible(), 'leader', c.get_editor_property('leader_pose_component').get_name() if c.get_editor_property('leader_pose_component') else None, c.get_world_location())
"""
try:
    L.editor("import unreal\nM='/Game/Ash/World/Maps/L_AshLobby'\nif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=M: unreal.EditorLoadingAndSavingUtils.load_map(M)\n".replace("\\n","\n"),240)
    time.sleep(3)
    m,alt=L.play_start(1280,720,6); time.sleep(4)
    for n in sys.argv[1:]:
        o,nach,*_=LB.SZENEN[n]
        L.ed(o); time.sleep(2)
        if nach: L.ed(nach); time.sleep(3)
        print("=====", n); print(L.ed(CODE))
        L.ed("E.zu(w)")
finally:
    L.play_stop(m,alt); L.free_lock()
