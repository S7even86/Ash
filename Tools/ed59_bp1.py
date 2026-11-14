"""ed59: Constrain Aspect Ratio aller CameraActor zur Laufzeit aus (L_AshLobby wird nicht angefasst).
WBP_AshLager.KameraSuchen (Lager) und WBP_AshCharacterPick.FensterGesicht (Aussehen, einziger Kamerawechsel). Speichert nur diese zwei Widgets."""
import glob, os, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")
FREI = '(Class|CameraComponent|SetConstrainAspectRatio false (Actor|GetComponentByClass {v} "/Script/Engine.CameraComponent"))'

lager = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
if "KamerasFrei" in bt_dsl.graphs(lager):   # Probe-Rest aus ed59_bp0
    BT.remove_function_graph(lager, "KamerasFrei")
KS = f"""(fn KameraSuchen ()
  (bind _outactors (Actor|GetAllActorsOfClass "/Script/Engine.CameraActor"))
  (for _array_element _outactors
    {FREI.format(v="_array_element")}
    (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName _array_element) "CameraActor_1")
      (Variables|Default|SetLagerKamera _array_element)))
  (Variables|Default|SetLagerM 0.0)
  (Utilities|Time|SetTimerbyFunctionName self "KameraAnpassen" 0.02 true))"""
print(bt_dsl.write_fn(lager, "KameraSuchen", [], KS, muss=("ConstrainAspectRatio", "KameraAnpassen", "SetLagerKamera")))

pick = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
FG = f"""(fn FensterGesicht (An)
  (bind _kameras (Actor|GetAllActorsOfClass "/Script/Engine.CameraActor"))
  (for _kamera _kameras
    {FREI.format(v="_kamera")})
  (Variables|Default|SetGesichtAn An)
  (Widget|SetText(Text) (Variables|WBP_AshCharacterPick|GetKnopfGesichtText) (select An (Utilities|Text|MakeTextfromStringTable(Advanced) "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI" "fig.full") (Utilities|Text|MakeTextfromStringTable(Advanced) "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI" "fig.face")))
  (if (not (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|GetAlteSicht)) "None"))
    (Variables|Default|SetAlteSicht (Pawn|GetViewTarget (Game|GetPlayerController 0))))
  (if An
    (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|GetKameraGesicht)) "None")
      (Game|Player|SetViewTargetWithBlend (Game|GetPlayerController 0) (Variables|Default|GetKameraGesicht) 0.6 "VTBlend_Cubic" 2.0))
    (elif (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|GetKameraGanz)) "None")
      (Game|Player|SetViewTargetWithBlend (Game|GetPlayerController 0) (Variables|Default|GetKameraGanz) 0.6 "VTBlend_Cubic" 2.0))))"""
ORIG = str(BT.read_graph_dsl(bt_dsl.graphs(pick)["FensterGesicht"]))
try:
    print(bt_dsl.write_fn(pick, "FensterGesicht", [("An", "bool")], FG, muss=("ConstrainAspectRatio", "SetViewTargetWithBlend", "GetKameraGanz")))
except Exception:
    bt_dsl.write_fn(pick, "FensterGesicht", [("An", "bool")], ORIG, muss=("SetViewTargetWithBlend",))
    raise
for bp in (lager, pick):
    print(bp.get_name(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
