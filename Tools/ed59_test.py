"""ed59: Versuch: Kameras zur Laufzeit auf Constrain Aspect Ratio = aus, Bilder in 4:3 und 21:9 (nur Prüfbild, nichts gespeichert)."""
import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L, ed57_lobby as LB, time
L.Q="H:/ASH/Saved/qa/ui59"; import os; os.makedirs(L.Q, exist_ok=True)
L.take_lock("cam")
m=alt=None
try:
    L.editor("import unreal\nM='/Game/Ash/World/Maps/L_AshLobby'\nif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=M: unreal.EditorLoadingAndSavingUtils.load_map(M)\n",240)
    time.sleep(3)
    m,alt=L.play_start(1280,720,6); time.sleep(4)
    o,nach,*_=LB.SZENEN[sys.argv[1]]
    L.ed(o); time.sleep(2)
    if nach: L.ed(nach); time.sleep(2)
    L.ed("""
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor):
    a.get_component_by_class(unreal.CameraComponent).set_editor_property('constrain_aspect_ratio', False)
""")
    L.aufnahme("t_"+sys.argv[1], ["1024x768","3440x1440"], dateiname="pruef_t")
    L.ed("E.zu(w)")
finally:
    L.play_stop(m,alt); L.free_lock()
