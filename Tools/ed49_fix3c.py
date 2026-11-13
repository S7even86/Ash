import glob, os, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED49-FIX3C"
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
ORIG = str(BT.read_graph_dsl(bt_dsl.graphs(bp)["KameraAnpassen"]))
ANPASSEN = """(fn KameraAnpassen ()
  ; Kamera seitlich schieben, bis die linke Figur rechts vom Menü-Band steht: Soll-Anteil = 640 Oberflächen-Einheiten / Breite in Einheiten; 900 cm je Bildanteil und Verschiebung (gemessen)
  (bind cam (Variables|Default|GetLagerKamera))
  (Utilities|IsValid cam
    (:"Is Valid"
      (bind (vx vy) (Math|Vector2D|BreakVector2D (Viewport|GetViewportSize)))
      (bind soll (Math|Float|Max(Float) 0.0 (* (- (/ (* 640.0 (Viewport|GetViewportScale)) vx) 0.1405) 900.0)))
      (Transformation|AddActorLocalOffset cam (Math|Vector|MakeVector 0.0 (- (Variables|Default|GetLagerM) soll) 0.0))
      (Variables|Default|SetLagerM soll)
      (Camera|SetFieldOfView (Actor|GetComponentByClass cam "/Script/Engine.CameraComponent") 57.0))))"""
try:
    bt_dsl.write_fn(bp, "KameraAnpassen", [], ANPASSEN, muss=("AddActorLocalOffset", "GetViewportScale", "SetFieldOfView", "900.0"))
except Exception as e:
    print(TAG, "FEHLER", str(e)[:200])
    bt_dsl.write_fn(bp, "KameraAnpassen", [], ORIG, muss=("AddActorLocalOffset",))
    raise
print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
