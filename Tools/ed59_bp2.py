"""ed59: ed59 Nachtrag: Gesicht der Editor-Figur auf LOD 0 festsetzen (doppeltes Gesicht durch LOD-Ueberblendung). Speichert nur WBP_AshCharacterPick.
WBP_AshCharacterPick.FensterGesicht (Aussehen, einziger Kamerawechsel). Speichert nur diese zwei Widgets."""
import glob, os, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")
FREI = '(Class|CameraComponent|SetConstrainAspectRatio false (Actor|GetComponentByClass {v} "/Script/Engine.CameraComponent"))'

FREI = '(Class|CameraComponent|SetConstrainAspectRatio false (Actor|GetComponentByClass {v} "/Script/Engine.CameraComponent"))'
pick = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
FG = f"""(fn FensterGesicht (An)
  (bind _kameras (Actor|GetAllActorsOfClass "/Script/Engine.CameraActor"))
  (for _kamera _kameras
    {FREI.format(v="_kamera")})
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|GetPod)) "None")
    (Components|SkinnedMesh|SetForcedLOD (Class|BPLobbyPod|GetFaceComponent (Variables|Default|GetPod)) 1))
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
    print(bt_dsl.write_fn(pick, "FensterGesicht", [("An", "bool")], FG, muss=("ConstrainAspectRatio", "SetViewTargetWithBlend", "GetKameraGanz", "SetForcedLOD", "GetFaceComponent")))
except Exception:
    bt_dsl.write_fn(pick, "FensterGesicht", [("An", "bool")], ORIG, muss=("SetViewTargetWithBlend",))
    raise
for bp in (pick,):
    print(bp.get_name(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
