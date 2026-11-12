# ed26 (12.11.): BP_CharacterView - Haar der Inventar-Vorschau verschwindet kurz bei jedem OnInventoryUpdated.
# Ursache: Add Dynamic Component ruft bei jedem Neuaufbau SetGroomAsset/SetBindingAsset auf dem unveraenderten Groom (Haarressourcen werden neu gebaut, 1 Bild ohne Haar),
# GroomLodFrei setzt danach SetBindingAsset erneut. Behebung: Hilfsfunktion GroomUebernehmen(Ziel, Quelle) tauscht Asset/Bindung nur bei Unterschied und merkt sich das in GroomLodOk;
# GroomLodFrei laeuft nur, wenn GroomLodOk falsch ist.   Aufruf: hm_ue.sh "G:/Game/Tools/ed26_haar.py bauen|speichern"   (Play darf nicht laufen)
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ED26-HAAR"
MODUS = sys.argv[1] if len(sys.argv) > 1 else "bauen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
PFAD = "/Game/Ash/Core/Others/BP_CharacterView"
bp = unreal.load_asset(PFAD)
GC = unreal.GroomComponent.static_class()
NL = chr(10)

if MODUS == "bauen":
    bt_dsl.ensure_vars(bp, [("GroomLodOk", "bool")])
    code = NL.join([
        "(fn GroomUebernehmen (Ziel Quelle)",
        "  (bind _a (Class|GroomComponent|GetGroomAsset Quelle))",
        "  (bind _b (Class|GroomComponent|GetBindingAsset Quelle))",
        "  (if (not (and (== (Class|GroomComponent|GetGroomAsset Ziel) _a) (== (Class|GroomComponent|GetBindingAsset Ziel) _b)))",
        "    (Groom|SetGroomAsset Ziel _a)",
        "    (Groom|SetBindingAsset Ziel _b)",
        "    (Variables|Default|SetGroomLodOk false)))"])
    print(TAG, bt_dsl.write_fn(bp, "GroomUebernehmen", (("Ziel", GC, "in"), ("Quelle", GC, "in")), code, muss=("SetGroomAsset", "SetBindingAsset", "SetGroomLodOk")))
    MK = "(Utilities|Struct|MakeHairGroupDesc 0.100000 1.000000 1.000000 1.000000 1.000000 false -7.0)"
    code = NL.join([
        "(fn GroomLodEins (Komp)",
        "  (bind _g (Utilities|Casting|CastToGroomComponent Komp)",
        "    (:then",
        "      (Utilities|Array|SetArrayElem (Class|GroomComponent|GetGroomGroupsDesc _g) 0 " + MK + " true)",
        "      (Groom|SetBindingAsset _g (Class|GroomComponent|GetBindingAsset _g)))",
        "    (:CastFailed)))"])
    print(TAG, bt_dsl.write_fn(bp, "GroomLodEins", (("Komp", unreal.ActorComponent.static_class(), "in"),), code, muss=("SetArrayElem", "SetBindingAsset")))
    code = NL.join([
        "(fn GroomLodFrei ()",
        "  (bind _h (Variables|Default|GetHairComponent))",
        "  (bind _b (Variables|Default|GetBeardComponent))",
        "  (bind _e (Variables|Default|GetEyebrowsComponent))",
        "  (if (not (Variables|Default|GetGroomLodOk))",
        "    (CallFunction|GroomLodEins :Komp _h)",
        "    (CallFunction|GroomLodEins :Komp _b)",
        "    (CallFunction|GroomLodEins :Komp _e)",
        "    (Variables|Default|SetGroomLodOk true)))"])
    print(TAG, bt_dsl.write_fn(bp, "GroomLodFrei", (), code, muss=("GroomLodEins", "SetGroomLodOk")))
    # Add Dynamic Component: SetGroomAsset + SetBindingAsset durch den neuen Aufruf ersetzen
    g = BT.get_graph(bp, "Add Dynamic Component")
    if "GroomUebernehmen" not in str(BT.read_graph_dsl(g)):
        alle = BT.find_nodes(g, "")
        inf = dict(zip([k.get_name() for k in alle], BT.get_node_infos(alle)))
        cf2, cf1 = inf["K2Node_CallFunction_2"], inf["K2Node_CallFunction_1"]
        assert "SetGroomAsset" in str(cf2.type_id) and "SetBindingAsset" in str(cf1.type_id)
        P = lambda i, n: next(p for p in list(i.input_pins) + list(i.output_pins) if str(p.name) == n)
        exe = P(cf2, "execute")
        preds = list(exe.connected_pins)
        ziel = list(P(cf2, "self").connected_pins)
        quelle = list(P(inf["K2Node_VariableGet_5"], "self").connected_pins)
        assert len(preds) == 2 and len(ziel) == 1 and len(quelle) == 1, (len(preds), len(ziel), len(quelle))
        neu = BT.get_node_infos([BT.create_node(g, "CallFunction|GroomUebernehmen", unreal.IntPoint(1800, 900))])[0]
        for p in preds:
            BT.break_pins(p, exe.pin_id)
            BT.connect_pins(p, P(neu, "execute").pin_id)
        BT.connect_pins(ziel[0], P(neu, "Ziel").pin_id)
        BT.connect_pins(quelle[0], P(neu, "Quelle").pin_id)
        for nm in ("K2Node_CallFunction_2", "K2Node_CallFunction_1", "K2Node_VariableGet_4", "K2Node_VariableGet_5"):
            BT.delete_node(next(k for k in alle if k.get_name() == nm))
    print(TAG, str(BT.read_graph_dsl(g)))
    BT.compile_blueprint(bp)
    print(TAG, "Fehler", bt_dsl.compile_errors("BP_CharacterView")[0][-4:])
if MODUS == "speichern":
    print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_asset(PFAD, only_if_is_dirty=False))
