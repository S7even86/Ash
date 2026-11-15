# pt8 Aufgabe 4: Reparatur ohne Material: Meldung statt stillem Abbruch (BPC_PlayerInventoryComponent: neue Funktion AshRepairMsg, in Repair Item hinter dem Zweig "Zutat fehlt")
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent"
bp = unreal.load_asset(P)
CODE = '''(fn AshRepairMsg ()
  (Class|BPCPlayerExperienceComponent|CLIENTAddNotification (Class|BFLShortcuts|GetLevelingComponent (Components|GetOwner)) (Utilities|Struct|MakeSNotification "Repair not possible" "The repair material is missing.")))'''
print(schreibe(bp, "AshRepairMsg", CODE, muss=("Repair not possible",)))
g = bt_dsl.graphs(bp)["Repair Item"]
ks = BT.find_nodes(g, ""); infos = BT.get_node_infos(ks); nd = {k.get_name(): (k, i) for k, i in zip(ks, infos)}
if any("AshRepairMsg" in str(i.type_id) for k, i in nd.values()):
    raise RuntimeError("schon eingehaengt")
gets = [n for n, (k, i) in nd.items() if str(i.type_id).endswith("GetLDoesNotHaveOneItem")]
assert len(gets) == 1, gets
cond = next(p for p in nd[gets[0]][1].output_pins)
br = [c.node.get_name() for c in cond.connected_pins]
assert len(br) == 1 and "IfThenElse" in br[0], br
then = next(p for p in nd[br[0]][1].output_pins if str(p.name) == "then")
ziele = list(then.connected_pins)
assert len(ziele) == 1 and "FunctionResult" in ziele[0].node.get_name(), [z.node.get_name() for z in ziele]
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|AshRepairMsg", unreal.IntPoint(1800, 200))])[0]
exe = next(p for p in neu.input_pins if str(p.name) == "execute"); nt = next(p for p in neu.output_pins if str(p.name) == "then")
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, exe.pin_id)
BT.connect_pins(nt.pin_id, ziele[0])
n0 = bt_dsl.compile_errors(bp.get_name())[1]
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
print("Fehler", fehler[-3:])
dsl = str(BT.read_graph_dsl(g)); i = dsl.find("GetLDoesNotHaveOneItem)\n"); print(dsl[dsl.find("(if (Variables|Default|GetLDoesNotHaveOneItem)"):][:400])
