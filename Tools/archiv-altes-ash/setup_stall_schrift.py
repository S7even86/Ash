# Schrift über dem Stall im Koop: AC_AshZucht.Anzeige setzte den Text nur auf dem Server, der Gast sah sie nie. Jetzt trägt die replizierte Variable SchriftText den Text, OnRep_SchriftText schreibt ihn auf jeder Seite in die Schrift.
# Wiederholbar; speichert nur AC_AshZucht. Aufruf: ue_remote.py "G:/Game/Tools/setup_stall_schrift.py" --project Ash --timeout 120   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-STALLSCHRIFT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
PFAD = "/Game/Ash/Systems/Farming/AC_AshZucht"
bp = unreal.load_asset(PFAD)
ANZEIGE = '''(fn Anzeige ()
  (if (== (Variables|Default|GetArt) (Utilities|Name|MakeLiteralName "Huhn"))
    (CallFunction|PlatzFrei)
    (Variables|Default|SetSchriftText (select (not (Variables|Default|GetGeschlossen)) "Gehege offen" (select (<= (Utilities|Array|Length (Variables|Default|GetTroege)) 0) "Kein Trog im Gehege" (Utilities|String|Append "Platz belegt: " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Variables|Default|GetBelegt))) (Utilities|String|Append " von " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Variables|Default|GetGesamt))) " m²")))))))
    (CallFunction|InfoBauen)))'''
ONREP = '''(fn OnRep_SchriftText ()
  (bind _astext_render_component (Utilities|Casting|CastToTextRenderComponent (Actor|GetComponentByClass (Components|GetOwner) "/Script/Engine.TextRenderComponent")))
  (Rendering|Components|TextRender|SetText _astext_render_component (Utilities|Text|ToText(String) (Variables|Default|GetSchriftText))))'''


def schreiben(g, code):
    for n in BT.find_nodes(g, ""):
        if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)
    BT.write_graph_dsl(g, code)


with tool_raising_exceptions():
    try:
        BT.add_variable(bp, "SchriftText", "string", None)
    except RuntimeError as e:
        print(TAG, "Variable schon da:", str(e)[-80:])
    BT.set_variable_replication(bp, "SchriftText", unreal.BlueprintVariableReplication.REP_NOTIFY)
    print(TAG, "Graphen", [g.get_name() for g in BT.list_graphs(bp) if "OnRep" in g.get_name()])
    if "OnRep_SchriftText" not in [g.get_name() for g in BT.list_graphs(bp)]:
        BT.add_function_graph(bp, "OnRep_SchriftText")
    schreiben(BT.get_graph(bp, "OnRep_SchriftText"), ONREP)
    schreiben(BT.get_graph(bp, "Anzeige"), ANZEIGE)
    BT.compile_blueprint(bp, True)
    print(TAG, BT.read_graph_dsl(BT.get_graph(bp, "Anzeige"))[:300])
print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_asset(PFAD, only_if_is_dirty=False))
