# ED49 Fehler 3: Lager-Kamera (CameraActor_1 der Lobby-Karte) wird beim Oeffnen des Lagers nach rechts aus dem Menue-Band geschoben (Band ist in Bildschirm-Einheiten fest, Kamera nicht):
# Abstand der linken Figur = 640 Einheiten des Oberflaechen-Massstabs, FOV 57; beim Schliessen zurueck. Karte wird nicht veraendert.
import glob, os, sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED49-FIX3"
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
try:
    BT.remove_function_graph(bp, "KProbe")
except Exception as e:  # noqa: BLE001
    print(TAG, "KProbe weg?", str(e)[:80])
bt_dsl.ensure_vars(bp, [("LagerKamera", unreal.Actor.static_class(), {}), ("LagerM", "float", {})])
SUCHEN = """(fn KameraSuchen ()
  ; Lager offen: Lobby-Kamera suchen, Verschiebung 0, Zeitgeber für die Anpassung an die Fenstergröße
  (bind cams (Actor|GetAllActorsOfClass "/Script/Engine.CameraActor"))
  (for c cams
    (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName c) "CameraActor_1")
      (Variables|Default|SetLagerKamera c)))
  (Variables|Default|SetLagerM 0.0)
  (Utilities|Time|SetTimerbyFunctionName self "KameraAnpassen" 0.02 true))"""
ANPASSEN = """(fn KameraAnpassen ()
  ; Kamera seitlich schieben, bis die linke Figur rechts vom Menü-Band steht: Soll-Anteil = 640 Oberflächen-Einheiten / Breite in Einheiten; 1183 cm je Bildanteil und Verschiebung (gemessen)
  (bind cam (Variables|Default|GetLagerKamera))
  (Utilities|IsValid cam
    (:"Is Valid"
      (bind (vx vy) (Math|Vector2D|BreakVector2D (Viewport|GetViewportSize)))
      (bind soll (Math|Float|Max(Float) 0.0 (* (- (/ (* 640.0 (Viewport|GetViewportScale)) vx) 0.1405) 1183.0)))
      (Transformation|AddActorLocalOffset cam (Math|Vector|MakeVector 0.0 (- (Variables|Default|GetLagerM) soll) 0.0))
      (Variables|Default|SetLagerM soll)
      (Camera|SetFieldOfView (Actor|GetComponentByClass cam "/Script/Engine.CameraComponent") 57.0))))"""
ZURUECK = """(fn KameraZurueck ()
  ; Lager zu: Kamera an den Ursprungsplatz, FOV 45, Zeitgeber aus
  (Utilities|Time|ClearTimerbyFunctionName self "KameraAnpassen")
  (bind cam (Variables|Default|GetLagerKamera))
  (Utilities|IsValid cam
    (:"Is Valid"
      (Transformation|AddActorLocalOffset cam (Math|Vector|MakeVector 0.0 (Variables|Default|GetLagerM) 0.0))
      (Variables|Default|SetLagerM 0.0)
      (Camera|SetFieldOfView (Actor|GetComponentByClass cam "/Script/Engine.CameraComponent") 45.0))))"""
ORIG = str(BT.read_graph_dsl(bt_dsl.graphs(bp)["MenueZeigen"]))
NEU = """(fn MenueZeigen (An)
  (bind lobby (Variables|Default|GetLobby))
  (Utilities|IsValid lobby
    (:"Is Valid"
      (if An
        (Widget|SetVisibility (Class|WLobbyMenu|GetAshMain :self lobby) "SelfHitTestInvisible")
        (Widget|SetVisibility (Class|WLobbyMenu|GetAshSzene :self lobby) "SelfHitTestInvisible")
        (else
          (Widget|SetVisibility (Class|WLobbyMenu|GetAshMain :self lobby) "Collapsed")
          (Widget|SetVisibility (Class|WLobbyMenu|GetAshSzene :self lobby) "Collapsed")))))
  (if An
    (CallFunction|KameraZurueck)
    (else
      (CallFunction|KameraSuchen))))"""
try:
    bt_dsl.write_fn(bp, "MenueZeigen", [("An", "bool")], NEU, muss=("KameraZurueck", "KameraSuchen", "GetAshSzene"))
except Exception as e:  # noqa: BLE001
    print(TAG, "MenueZeigen fehlgeschlagen, Original zurueck:", str(e)[:300])
    bt_dsl.write_fn(bp, "MenueZeigen", [("An", "bool")], ORIG, muss=("GetAshSzene",))
    raise
print(TAG, str(BT.read_graph_dsl(bt_dsl.graphs(bp)["MenueZeigen"])))
print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
