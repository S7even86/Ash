# ED51 Auftrag 1: Spielzeit geht nur mit, wenn die Welt-Datei geschrieben wird: ZuletztSetzen schreibt zusaetzlich alle 60 Aufrufe (Sekunden) in den Slot.
import glob, os, sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED51-B"
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
P = "/Game/Ash/Core/Components/BPC_AshWeltDaten"
dirty = [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
print(TAG, "ungespeichert vorher:", dirty)
if "BPC_AshWeltDaten" in dirty:
    raise RuntimeError(f"{TAG}: BPC_AshWeltDaten ist schon ungespeichert (fremd) - Abbruch")
bwd = unreal.load_asset(P)
bt_dsl.ensure_vars(bwd, [("ZuletztGesichert", "bool", {}), ("SaveZaehl", "int", {})])
HEAD = """(fn ZuletztSetzen ()
  ; zuletzt gespielt: Zeit (Unix-Sekunden, UTC) in den Spielstand der Welt; beim ersten Aufruf je Sitzung sofort in die Datei schreiben, die Welt speichert sonst nur bei Bau- und Spieler-Ereignissen
  (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
    (:then
      (bind sv (Class|SurvivalGamemode|BPIServerSaveSystemGetServerSave :self gm))
      (Utilities|IsValid sv
        (:"Is Valid"
          (Class|SAVServerData|SetAshZuletzt :self sv :AshZuletzt (Utilities|String|ToString(Integer64) (Math|DateTime|ToUnixTimestamp (Math|DateTime|UTCNow))))
"""
TAIL = """)))
    (:CastFailed)))"""
IFS = [
  """          (bind nm (Class|BPIGameInstance|BPIGameInstanceGetServerSaveName(Message) (Game|GetGameInstance)))
          (if (Variables|Default|GetZuletztGesichert)
            (Variables|Default|SetSaveZaehl (+ (Variables|Default|GetSaveZaehl) 1))
            (if (>= (Variables|Default|GetSaveZaehl) 60)
              (Variables|Default|SetSaveZaehl 0)
              (SaveGame|SaveGameToSlot sv nm))
            (else
              (Variables|Default|SetZuletztGesichert true)
              (SaveGame|SaveGameToSlot sv nm)))""",
]
g = bt_dsl.graphs(bwd)["ZuletztSetzen"]
BT.compile_blueprint(bwd)
dsl = ""
for ifs in IFS:
    for k in BT.find_nodes(g, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
            BT.delete_node(k)
    BT.write_graph_dsl(g, HEAD + ifs + TAIL)
    dsl = str(BT.read_graph_dsl(g))
    if "SaveGameToSlot" in dsl and "SaveZaehl" in dsl:
        break
BT.compile_blueprint(bwd)
fehler, _ = bt_dsl.compile_errors(bwd.get_name(), 0)
if "SaveGameToSlot" not in dsl or "SetSaveZaehl" not in dsl or fehler:
    raise RuntimeError(f"{TAG}: DSL fehlt/Kompilierfehler {fehler} {dsl}")
print(TAG, dsl)
ok = unreal.EditorAssetLibrary.save_loaded_asset(bwd, False)
print(TAG, "gespeichert", ok, "ungespeichert nachher:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
