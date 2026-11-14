"""ed59: Versuch doppeltes Gesicht: je Komponente der Editor-Figur aus/an, Nahbild (nur Anzeige, nichts gespeichert)."""
import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L, ed57_lobby as LB, time, os
L.Q="H:/ASH/Saved/qa/ui59"; os.makedirs(L.Q, exist_ok=True)
L.take_lock("gesicht2")
m=alt=None
HIDE = """
f=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_name().startswith('BP_AshEditorFigur')][0]
for c in f.get_components_by_class(unreal.SkeletalMeshComponent):
    n=c.get_name()
    c.set_visibility(not (n in %r), False)
"""
try:
    L.editor("import unreal\nM='/Game/Ash/World/Maps/L_AshLobby'\nif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=M: unreal.EditorLoadingAndSavingUtils.load_map(M)\n",240)
    time.sleep(3)
    m,alt=L.play_start(1280,720,6); time.sleep(4)
    o,nach,*_=LB.SZENEN["aussehen_face"]
    L.ed(o); time.sleep(2); L.ed(nach); time.sleep(3)
    for tag,namen in (("alle",[]),("ohneManny",["CharacterMesh"]),("ohneBody",["RetargetBody"]),("ohneFace",["NODE_AddSkeletalMeshComponent-3"])):
        L.ed(HIDE % (namen,)); time.sleep(1)
        L.aufnahme("g_"+tag, ["1280x720"], dateiname="pruef_g")
    L.ed("E.zu(w)")
finally:
    L.play_stop(m,alt); L.free_lock()
