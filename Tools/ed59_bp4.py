"""ed59: WBP_AshLager.KameraAnpassen: eigene Figur bei ca. 0,37 der Bildbreite (rechts vom Menue-Band) in jedem Seitenverhaeltnis.
Messung ed59_lager_mess.py: Breite der Ansicht am Platz = 613 cm * Seitenverhaeltnis (Y-FOV fest), Figurmitte = Versatz - 427,5 cm vom Bildmittelpunkt.
Versatz = 427,5 - 79,7 * Seitenverhaeltnis (0,37 statt 0,5 => -0,13*613). Speichert nur WBP_AshLager."""
import glob, os, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
CODE = """(fn KameraAnpassen ()
  (bind cam (Variables|Default|GetLagerKamera))
  (Utilities|IsValid cam
    (:"Is Valid"
      (bind (vx vy) (Math|Vector2D|BreakVector2D (Viewport|GetViewportSize)))
      (bind soll (- 427.5 (* 79.7 (/ vx vy))))
      (Transformation|AddActorLocalOffset cam (Math|Vector|MakeVector 0.0 (- (Variables|Default|GetLagerM) soll) 0.0))
      (Variables|Default|SetLagerM soll)
      (Camera|SetFieldOfView (Actor|GetComponentByClass cam "/Script/Engine.CameraComponent") 57.0))))"""
ORIG = str(BT.read_graph_dsl(bt_dsl.graphs(bp)["KameraAnpassen"]))
open("H:/ASH/Saved/qa/ui59/kameraanpassen_vorher.dsl", "w", encoding="utf-8").write(ORIG)
print(bt_dsl.write_fn(bp, "KameraAnpassen", [], CODE, muss=("AddActorLocalOffset", "SetFieldOfView", "427.5", "79.7", "GetViewportSize")))
print("gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
