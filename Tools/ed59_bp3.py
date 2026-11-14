"""ed59: FensterPod raeumt vor dem Spawn vorhandene BP_AshEditorFigur weg (Doppelkopf: zwei Editor-Figuren am selben Ort); FensterGesicht ohne LOD-Zeile. Speichert nur WBP_AshCharacterPick."""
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
src = open("G:/Game/Tools/hm_editor2.py", encoding="utf-8").read().splitlines()
ende = next(i for i, z in enumerate(src) if z.startswith("ED_POD = f") ) 
ende = next(i for i in range(ende + 1, len(src)) if src[i].rstrip().endswith('"""'))
ns = {"unreal": unreal, "ST_ID": "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"}
exec(chr(10).join(src[:ende + 1]), ns)
POD0 = ns["ED_POD"]
ANKER = "    (bind ort (Transformation|GetActorLocation"
assert POD0.count(ANKER) == 1
NEU = ('    (bind alteeditor (Actor|GetAllActorsOfClass "/Game/Ash/Characters/Player/Figur/BP_AshEditorFigur.BP_AshEditorFigur_C"))' + chr(10)
       + "    (for alteeditorfigur alteeditor" + chr(10) + "      (Actor|DestroyActor alteeditorfigur))" + chr(10)) + ANKER
POD1 = POD0.replace(ANKER, NEU)
print(bt_dsl.write_fn(pick, "FensterPod", [], POD1, muss=("DestroyActor", "SpawnActor", "HmNeuStart", "ApplyCustomization", "LoadPlayerData", "OccupiePod", "GetAshCharakterDateiAn", "GetPlayerData")))
for bp in (pick,):
    print(bp.get_name(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
