# Wilde Tiere fern aller Spieler verschwinden ganz (S7even 02.11.): ein Wert an einer Stelle, BFL_AshWorld.AshFernAbstand (80 m). Herden und Wolfsreviere übernehmen ihn beim Start, erscheinen unter dem 0,5625-fachen (45 m).
# Reviere bleiben bei kleinerem eigenem Wert (Prüfraum Wolfsrevier_Raum 25 m). Banditenlager behalten ihre eigenen Werte (150/250 m), siehe STAND.
# Wiederholbar; speichert nur BFL_AshWorld, BP_AshAnimalHerd, BP_AshWolfDen. Aufruf: ue_remote.py "G:/Game/Tools/setup_fern_abstand.py" --project Ash --timeout 180   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-FERN"
FERN = 8000.0
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
BFL, HERDE, REVIER = "/Game/Ash/Core/BFL_AshWorld", "/Game/Ash/Systems/Combat/BP_AshAnimalHerd", "/Game/Ash/Systems/Combat/BP_AshWolfDen"
ABSTAND = f'''(fn AshFernAbstand ()
  (return {FERN}))'''
HERD_START = '''(event EventBeginPlay
  (Variables|Default|SetRemaining (Variables|Default|GetCount))
  (Variables|Default|SetEmptySinceDay -1)
  (if (Networking|HasAuthority)
    (bind f (Class|BFLAshWorld|AshFernAbstand))
    (Variables|Default|SetDeactivateRadius f)
    (Variables|Default|SetActivateRadius (* f 0.5625))
    (Utilities|Time|SetTimerbyFunctionName self "HerdTick" 2.0 true)))'''
DEN_START = '''(fn StartDen ()
  (if (Networking|HasAuthority)
    (bind f (Class|BFLAshWorld|AshFernAbstand))
    (Variables|Ash|Wolf|SetDeactivateRadius (Math|Float|Min(Float) (Variables|Ash|Wolf|GetDeactivateRadius) f))
    (Variables|Ash|Wolf|SetActivateRadius (Math|Float|Min(Float) (Variables|Ash|Wolf|GetActivateRadius) (* f 0.5625)))
    (Utilities|Time|SetTimerbyFunctionName self "DenTick" (Variables|Ash|Wolf|GetCheckInterval) true)))'''


def schreiben(g, code, ereignis=False):
    for n in BT.find_nodes(g, ""):
        if ereignis or not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)
    BT.write_graph_dsl(g, code)


with tool_raising_exceptions():
    b = unreal.load_asset(BFL)
    if "AshFernAbstand" not in [g.get_name() for g in BT.list_graphs(b)]:
        BT.add_function_graph(b, "AshFernAbstand")
        BT.add_function_param(BT.get_graph(b, "AshFernAbstand"), "Abstand", "float", False)
    schreiben(BT.get_graph(b, "AshFernAbstand"), ABSTAND)
    BT.compile_blueprint(b, True)
    h = unreal.load_asset(HERDE)
    schreiben(BT.get_graph(h, "EventGraph"), HERD_START, True)
    BT.compile_blueprint(h, True)
    d = unreal.load_asset(REVIER)
    schreiben(BT.get_graph(d, "StartDen"), DEN_START)
    BT.compile_blueprint(d, True)
    print(TAG, BT.read_graph_dsl(BT.get_graph(h, "EventGraph"))[:500])
    print(TAG, BT.read_graph_dsl(BT.get_graph(d, "StartDen"))[:500])
for p in (BFL, HERDE, REVIER):
    print(TAG, p.split("/")[-1], "gespeichert", unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
