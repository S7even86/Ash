# ed36 Punkt 4: Spur-Ausgaben (PrintString "SPUR ...") in BPC_PlayerComponent und AC_AshFigur setzen bzw. wieder entfernen. Nur im Speicher, wird NICHT gespeichert.
# Aufruf: hm_ue.sh "G:/Game/Tools/ed36_spur.py an|aus"
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED36-SPUR"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
AB = sys.argv[1]
PC = "/Game/Ash/Core/Components/BPC_PlayerComponent"
AC = "/Game/Ash/Characters/Player/Figur/AC_AshFigur"
# (Paket, Graph, Startknoten-Suche, Text)
ZIELE = [(PC, "Apply Armor Meshes", "FunctionEntry", "SPUR ApplyArmorMeshes"),
         (PC, "EventGraph", "AddEvent|Custom|UpdateCustomization", "SPUR pc Event UpdateCustomization"),
         (PC, "EventGraph", "AddEvent|Custom|SetCustomizationData", "SPUR pc Event SetCustomizationData"),
         (PC, "EventGraph", "AddEvent|Custom|SERVERLoadPlayer", "SPUR pc Event SERVERLoadPlayer"),
         (AC, "FigurAnwenden", "FunctionEntry", "SPUR AC FigurAnwenden"),
         (AC, "FigurLaden", "FunctionEntry", "SPUR AC FigurLaden")]
for pfad, gn, such, text in ZIELE:
    b = unreal.load_asset(pfad)
    g = bt_dsl.graphs(b)[gn if gn in bt_dsl.graphs(b) else next(n for n in bt_dsl.graphs(b) if n.replace(" ", "") == gn.replace(" ", ""))]
    alle = BT.find_nodes(g, "")
    inf = list(zip(alle, BT.get_node_infos(alle)))
    if AB == "aus":
        for k, i in inf:
            if "Development|PrintString" in str(i.type_id) and any(str(p.value) == text for p in i.input_pins):
                vor = [c for p in i.input_pins if str(p.name) == "execute" for c in p.connected_pins]
                nach = [c for p in i.output_pins if str(p.name) == "then" for c in p.connected_pins]
                for v in vor:
                    for p in i.input_pins:
                        if str(p.name) == "execute":
                            BT.break_pins(v, p.pin_id)
                    for n_ in nach:
                        BT.connect_pins(v, n_)
                BT.delete_node(k)
                print(TAG, "entfernt", pfad, gn, text)
        continue
    st = [(k, i) for k, i in inf if (such in str(i.type_id) or such in k.get_name())]
    if such == "FunctionEntry":
        st = [(k, i) for k, i in inf if "FunctionEntry" in k.get_name()]
    assert len(st) == 1, (pfad, gn, such, [str(i.type_id) for k, i in st])
    k0, i0 = st[0]
    then = next(p for p in i0.output_pins if str(p.name) == "then")
    ziele = list(then.connected_pins)
    neu = BT.get_node_infos([BT.create_node(g, "Development|PrintString", unreal.IntPoint(-400, -400))])[0]
    BT.set_pin_value(next(p for p in neu.input_pins if str(p.name) == "InString").pin_id, text)
    BT.set_pin_value(next(p for p in neu.input_pins if str(p.name) == "bPrintToScreen").pin_id, "false")
    exe = next(p for p in neu.input_pins if str(p.name) == "execute")
    nthen = next(p for p in neu.output_pins if str(p.name) == "then")
    for z in ziele:
        BT.break_pins(then.pin_id, z)
        BT.connect_pins(nthen.pin_id, z)
    BT.connect_pins(then.pin_id, exe.pin_id)
    print(TAG, "gesetzt", pfad.split("/")[-1], gn, text, "Ziele", len(ziele))
for pfad in (PC, AC):
    b = unreal.load_asset(pfad)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    BT.compile_blueprint(b)
    print(TAG, "Fehler", pfad.split("/")[-1], bt_dsl.compile_errors(b.get_name(), n0)[0], b.get_editor_property("status"))
