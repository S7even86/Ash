# ed16 (12.11.): BPC_PlayerComponent "Load Customization Data" – ein gespeichertes Aussehen mit GenderType ungleich Metahuman (alte Dateien, z. B. Prüf-Spielstand vom 05.11.,
# SAV_Customization-Vorgabe Male) darf die Spielfigur nicht auf die UE5-Paketfigur stellen: dann gilt wie ohne Datei die Komponenten-Vorgabe (K1, Metahuman), Valid false.
# Pin-Chirurgie (Ganzgraph-Schreiben bindet hier falsch): Cast.then -> Branch(GenderType == Metahuman) -> then: alte Rückgabe (Datei), else: Rückgabe der Vorgabe.
# Aufruf: Tools/hm_ue.sh "G:/Game/Tools/ed16_gender_rueckfall.py bauen|speichern" – bauen kompiliert nur, speichern speichert nur BPC_PlayerComponent.
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ED16-GENDER"
MODUS = sys.argv[1] if len(sys.argv) > 1 else "bauen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerComponent")
g = BT.get_graph(bp, "Load Customization Data")


def knoten():
    return {k.get_name(): (k, BT.get_node_infos([k])[0]) for k in BT.find_nodes(g, "")}


def pin(info, name, aus=False):
    return next(p for p in (info.output_pins if aus else info.input_pins) if str(p.name) == name)


ORIG = {"K2Node_FunctionEntry_0", "K2Node_CallFunction_0", "K2Node_CallFunction_1", "K2Node_CallFunction_2", "K2Node_CallFunction_3", "K2Node_IfThenElse_0",
        "K2Node_DynamicCast_0", "K2Node_VariableGet_1", "K2Node_VariableGet_5", "K2Node_FunctionResult_0", "K2Node_FunctionResult_1"}
if MODUS == "reset":   # nach Abbruch: nur die neu angelegten Knoten löschen
    for k in BT.find_nodes(g, ""):
        if k.get_name() not in ORIG:
            print(TAG, "lösche", k.get_name()); BT.delete_node(k)
if MODUS == "bauen":
    n = knoten()
    if set(n) - ORIG:
        raise RuntimeError(f"{TAG}: fremde Knoten {set(n) - ORIG} – erst reset")
    cast, ci = n["K2Node_DynamicCast_0"]
    ret1, r1 = n["K2Node_FunctionResult_1"]      # Rückgabe Datei, Valid true
    ret0, r0 = n["K2Node_FunctionResult_0"]      # Rückgabe Vorgabe, Valid false
    get1, g1 = n["K2Node_VariableGet_1"]         # SAV.CustomizationData
    assert str(pin(r1, "Valid").value).lower() == "true" and str(pin(r0, "Valid").value).lower() == "false"
    def neu(tid, x, y):
        k = BT.create_node(g, tid, unreal.IntPoint(x, y))
        return k, (lambda: BT.get_node_infos([k])[0])
    kb, brk = neu("Utilities|Struct|BreakSPlayerCustomization", 900, 700)
    ke, eq = neu("Utilities|Operators|Equal(==)", 1200, 700)
    kr, br = neu("Utilities|FlowControl|Branch", 1500, 600)
    BT.connect_pins(pin(g1, "Customization Data", True).pin_id, pin(brk(), "S_PlayerCustomization").pin_id)
    gen = next(p for p in brk().output_pins if str(p.name).startswith("GenderType"))
    BT.connect_pins(gen.pin_id, list(eq().input_pins)[0].pin_id)
    ins = list(eq().input_pins)
    print(TAG, "Equal-Pins", [(str(p.name), str(p.value)) for p in ins])
    BT.set_pin_value(ins[1].pin_id, "NewEnumerator3")
    BT.connect_pins(next(iter(eq().output_pins)).pin_id, pin(br(), "Condition").pin_id)
    br = br()
    # Ausführung: Cast.then -> Branch; Branch.then -> Rückgabe Datei; Branch.else -> Rückgabe Vorgabe
    BT.break_pins(pin(ci, "then", True).pin_id, pin(r1, "execute").pin_id)
    BT.connect_pins(pin(ci, "then", True).pin_id, pin(br, "execute").pin_id)
    BT.connect_pins(pin(br, "then", True).pin_id, pin(r1, "execute").pin_id)
    BT.connect_pins(pin(br, "else", True).pin_id, pin(r0, "execute").pin_id)
    _, n0 = bt_dsl.compile_errors(bp.get_name())
    BT.compile_blueprint(bp)
    fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
    d = str(BT.read_graph_dsl(g))
    print(TAG, "Fehler", fehler)
    print(d)
    if fehler or "NewEnumerator3" not in d:
        raise RuntimeError(f"{TAG}: Fehler/NewEnumerator3 fehlt – NICHT speichern")
    print(TAG, "gebaut, nicht gespeichert")
if MODUS == "speichern":
    unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "gespeichert; schmutzig:", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
if MODUS == "tausch":   # Vergleich ist Gender == 0 (Male): then -> Rückgabe Vorgabe (Valid false), else -> Rückgabe Datei (Valid true); Gender-Byte 0 = Male (NewEnumerator0)
    n = knoten()
    op = [i for k, i in n.values() if "Equal" in str(i.type_id) and "Byte" in str(i.type_id)]
    print(TAG, "op", len(op), [(str(p.name), repr(BT.get_pin_value(p.pin_id))) for p in op[0].input_pins] if op else [str(i.type_id) for k, i in n.values()])
    assert len(op) == 1 and BT.get_pin_value(list(op[0].input_pins)[1].pin_id) in ("", "0", "NewEnumerator0"), "Vergleichswert"
    br = [i for k, i in n.values() if str(i.type_id).endswith("Branch") and k.get_name() != "K2Node_IfThenElse_0"][0]
    r1, r0 = n["K2Node_FunctionResult_1"][1], n["K2Node_FunctionResult_0"][1]
    BT.break_pins(pin(br, "then", True).pin_id, pin(r1, "execute").pin_id)
    BT.connect_pins(pin(br, "then", True).pin_id, pin(r0, "execute").pin_id)
    BT.break_pins(pin(br, "else", True).pin_id, pin(r0, "execute").pin_id)
    BT.connect_pins(pin(br, "else", True).pin_id, pin(r1, "execute").pin_id)
    _, n0 = bt_dsl.compile_errors(bp.get_name())
    BT.compile_blueprint(bp)
    print(TAG, "Fehler", bt_dsl.compile_errors(bp.get_name(), n0)[0])
    print(str(BT.read_graph_dsl(g)))
