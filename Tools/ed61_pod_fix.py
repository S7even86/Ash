# ed61 Aufgabe 1: Lager-Figur ohne Unterhose. Ursache: ApplyArmor leert den Platz, sobald ein Kleidungsstueck ausgeruestet ist (DT_ItemData hat nirgends "Armor Mesh"),
# dann bleibt Bottom leer und der Koerper hat am Oberschenkel das eingebackene Loch (MI_Body_Baked AshMask_Legs = Knee). Fix: neue Funktion UnterhoseSichern,
# haengt hinter ApplyArmor im Ereignis LoadPlayerData: ist Bottom leer, kommt die Standard-Unterhose.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
def zaehle():
    return {n: len(BT.find_nodes(g, "")) for n, g in bt_dsl.graphs(bp).items()}
vor = zaehle(); print("VOR", vor)
CODE = '''(fn UnterhoseSichern ()
  (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset (Variables|Default|GetBottom))) "None")
    (Components|SkinnedMesh|SetSkinnedAssetAndUpdate (Variables|Default|GetBottom) "/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH.SK_AshBruche_Knie_MH")))'''
if True:
    print(bt_dsl.write_fn(bp, "UnterhoseSichern", (), CODE, muss=("SK_AshBruche_Knie_MH", "SetSkinnedAssetAndUpdate")))
g = bt_dsl.graphs(bp)["EventGraph"]
if "UnterhoseSichern" not in str(BT.read_graph_dsl(g)):
    neu, dsl = bt_dsl.hook_after(g, "ApplyArmor", "CallFunction|UnterhoseSichern", (1800, 600))
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
print("FEHLER", f)
nach = zaehle(); print("NACH", nach)
d = str(BT.read_graph_dsl(bt_dsl.graphs(bp)["EventGraph"])); i = d.find("UnterhoseSichern"); print(d[max(0,i-300):i+120])
if not f: print("save", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
