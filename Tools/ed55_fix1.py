# Reparatur: Load->Save-Paare, bei denen das Umstellen die Verbindung (Exec und Spiel) verloren hat. Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
PAARE = [("/Game/Ash/Core/Components/AC_AshCharakterClient", "SicherungZurueckholen", "K2Node_CallFunction_33", "K2Node_CallFunction_34"),
         ("/Game/Ash/Core/Components/AC_AshCharakterClient", "SicherungZurueckholen", "K2Node_CallFunction_35", "K2Node_CallFunction_36"),
         ("/Game/Ash/Core/Components/AC_AshCharakterClient", "ParkRueck", "K2Node_CallFunction_17", "K2Node_CallFunction_18"),
         ("/Game/Ash/Core/Components/AC_AshCharakterClient", "CharRueck", "K2Node_CallFunction_24", "K2Node_CallFunction_25"),
         ("/Game/Ash/Core/Components/BPC_AshCharakterServer", "SicherungAnlegen", "K2Node_CallFunction_45", "K2Node_CallFunction_46"),
         ("/Game/Ash/UI/Menus/WBP_AshCharacters", "HmLoeschen", "K2Node_CallFunction_10", "K2Node_CallFunction_11")]
for P, gn, a, b_ in PAARE:
    bp = unreal.load_asset(P); g = bt_dsl.graphs(bp)[gn]
    ns = {n.get_name(): n for n in BT.find_nodes(g, "")}
    ai = BT.get_node_infos([ns[a]])[0]; bi = BT.get_node_infos([ns[b_]])[0]
    ao = {str(p.name): p for p in ai.output_pins}; bn = {str(p.name): p for p in bi.input_pins}
    if len(list(bn["execute"].connected_pins)) or len(list(bn["Spiel"].connected_pins)):
        print("ED55-FIX schon verbunden", P.split("/")[-1], gn, a, b_); continue
    assert str(ai.type_id).endswith("|SicherLaden") and str(bi.type_id).endswith("|SicherSpeichern"), (ai.type_id, bi.type_id)
    BT.connect_pins(ao["then"].pin_id, bn["execute"].pin_id); BT.connect_pins(ao["Ergebnis"].pin_id, bn["Spiel"].pin_id)
    print("ED55-FIX verbunden", P.split("/")[-1], gn, a, "->", b_)
for P in sorted({p[0] for p in PAARE}):
    BT.compile_blueprint(unreal.load_asset(P), True)
print("ED55-FIX fertig, nicht gespeichert")
