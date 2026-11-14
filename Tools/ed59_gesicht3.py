"""ed59: Serie Nahbild Gesicht (Aussehen), 6 Bilder im Abstand, Reihenfolge wie ed58 (erst ganz, dann Gesicht). Nur fotografieren."""
import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L, ed57_lobby as LB, time, os
L.Q="H:/ASH/Saved/qa/ui59"; os.makedirs(L.Q, exist_ok=True)
L.take_lock("gesicht3")
m=alt=None
try:
    L.editor("import unreal\nM='/Game/Ash/World/Maps/L_AshLobby'\nif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=M: unreal.EditorLoadingAndSavingUtils.load_map(M)\n",240)
    time.sleep(3)
    m,alt=L.play_start(1280,720,6); time.sleep(4)
    for n in ("aussehen_full","aussehen_face"):
        o,nach,*_=LB.SZENEN[n]
        L.ed(o); time.sleep(2); L.ed(nach); time.sleep(3)
        for k in range(0):
            L.aufnahme(f"s_{n}_{k}", ["1920x1080"], dateiname="pruef_s"); time.sleep(2)
    import sys as _s
    if len(_s.argv)>1:
        print(L.ed("f=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_name().startswith('BP_AshEditorFigur')][0]" + chr(10) + _s.argv[1]))
        for k in range(8):
            L.aufnahme(f"s_var_{k}", ["1920x1080"], dateiname="pruef_s"); time.sleep(1.5)
    L.ed("E.zu(w)")
finally:
    L.play_stop(m,alt); L.free_lock()
