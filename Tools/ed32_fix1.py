# ed32 (12.11.): AC_AshFigur - Haar, Bart, Brauen, Wimpern aller Figuren auf Straehnen-LOD zwingen (Grooms haben ab LOD2 nur Cards, die es nicht gibt).
# Neue Funktion FigurHaarLod() (Name anders als BP_CharacterView.GroomLodFrei, sonst bindet der Schreiber an dessen Funktion); Aufruf am Ende von FigurAnwenden. Aufruf: hm_ue.sh "G:/Game/Tools/ed32_fix1.py <bias>" (Standard -6). Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
BIAS = sys.argv[1] if len(sys.argv) > 1 else "-6.0"
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
def block(v):   # je Groom-Bauteil (Variable v): nur wenn Groom da und LOD-Bias noch nicht gesetzt, Bias setzen und Bindung neu aufbauen (CallFunction mit Parameter schreibt der Schreiber nicht, 12.11.)
    return f"""  (bind _k{v} (Variables|Default|Get{v}))
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName _k{v}) "None")
    (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Class|GroomComponent|GetGroomAsset _k{v})) "None")
      (if (> (Utilities|Array|Length (Class|GroomComponent|GetGroomGroupsDesc _k{v})) 0)
        (bind (_w{v} _wr{v} _wt{v} _sd{v} _rt{v} _ur{v} _bias{v} _sr{v} _sc{v} _len{v}) (Utilities|Struct|BreakHairGroupDesc (Utilities|Array|Get(acopy) (Class|GroomComponent|GetGroomGroupsDesc _k{v}) 0)))
        (if (!= _bias{v} {BIAS})
          (Utilities|Array|SetArrayElem (Class|GroomComponent|GetGroomGroupsDesc _k{v}) 0 (Utilities|Struct|MakeHairGroupDesc 0.1 1.0 1.0 1.0 1.0 false {BIAS}) true)
          (Groom|SetBindingAsset _k{v} (Class|GroomComponent|GetBindingAsset _k{v}))))))"""
frei = "(fn FigurHaarLod ()" + chr(10) + chr(10).join(block(v) for v in ("Hair", "Beard", "Brows", "Lashes")) + ")"
bt_dsl.write_fn(b, "FigurHaarLod", (), frei, muss=("SetArrayElem", "SetBindingAsset", "BreakHairGroupDesc"))
if "GroomLodEins" in bt_dsl.graphs(b):
    BT.remove_function_graph(b, "GroomLodEins")
print("ED32 frei", str(BT.read_graph_dsl(BT.get_graph(b, "FigurHaarLod"))))
g = BT.get_graph(b, "FigurAnwenden")
if "FigurHaarLod" not in str(BT.read_graph_dsl(g)):
    alle = BT.find_nodes(g, "")
    kand = []
    for k, i in zip(alle, BT.get_node_infos(alle)):
        if "SetScalarParameterValueOnMaterials" in str(getattr(i, "type_id", "")) + k.get_name():
            then = [p for p in i.output_pins if str(p.name) == "then"]
            if then and len(list(then[0].connected_pins)) == 0:
                vals = [str(BT.get_pin_value(p.pin_id)) for p in i.input_pins if str(p.name) in ("ParameterName",)]
                if any("Micro Skin Normal Strength" in v for v in vals):
                    kand.append((k, i))
    assert len(kand) == 1, len(kand)
    k, i = kand[0]
    then = next(p for p in i.output_pins if str(p.name) == "then")
    neu = BT.get_node_infos([BT.create_node(g, "CallFunction|FigurHaarLod", unreal.IntPoint(9000, 9000))])[0]
    BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")).pin_id)
_, n0 = bt_dsl.compile_errors(b.get_name())
BT.compile_blueprint(b)
print("ED32 Kompilierfehler", bt_dsl.compile_errors(b.get_name(), n0)[0])
d = str(BT.read_graph_dsl(g))
i = d.index("FigurHaarLod")
print("ED32 FigurAnwenden", d[i - 250:i + 120].replace(chr(10), " | "))
open("H:/ASH/Saved/qa/hm/ed32_figur_neu.txt", "w", encoding="utf-8").write(d)
