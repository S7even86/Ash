# pt8 Aufgabe 2 (Teil c): Craft Item, wenn kein freier Platz: AshCraftNote (Meldung) + AddOrDropItem (Aufheben/Ablegen-Funktion, legt Rest vor der Figur ab) statt Master-AddItemorDrop
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent"
bp = unreal.load_asset(P)
g = bt_dsl.graphs(bp)["Craft Item"]
ks = BT.find_nodes(g, ""); infos = BT.get_node_infos(ks); nd = {k.get_name(): (k, i) for k, i in zip(ks, infos)}
alt = [n for n, (k, i) in nd.items() if "AshCraftFull" in str(i.type_id)]
assert len(alt) == 1, alt
ai = nd[alt[0]][1]
def pin(i, name, out=False):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
src_exec = list(pin(ai, "execute").connected_pins)[0]
dst_then = list(pin(ai, "then", True).connected_pins)[0]
src_cid = list(pin(ai, "CID").connected_pins)[0]
src_amt = list(pin(ai, "CAmt").connected_pins)[0]
src_dur = next(p for p in nd["K2Node_VariableGet_9"][1].output_pins if "Durability" in str(p.name))
BT.delete_node(nd[alt[0]][0])
print("AshCraftFull weg:", BT.remove_function_graph(bp, "AshCraftFull"))
PRM = (("CID", "name"), ("CAmt", "int"))
CODE = '''(fn AshCraftNote (CID CAmt)
  (bind _self self)
  (bind _room (InventoryMechanics|FindFreeSpaceforItem _self CID 20 (Variables|Default|GetAshNoEx)))
  (if (< _room CAmt)
    (Class|BPCPlayerExperienceComponent|CLIENTAddNotification (Class|BFLShortcuts|GetLevelingComponent (Components|GetOwner)) (Utilities|Struct|MakeSNotification "Backpack full" "Dropped on the ground."))))'''
print(schreibe(bp, "AshCraftNote", CODE, params=PRM, muss=("Backpack full", "FindFreeSpaceforItem")))
g = bt_dsl.graphs(bp)["Craft Item"]
note = BT.get_node_infos([BT.create_node(g, "CallFunction|AshCraftNote", unreal.IntPoint(2208, 1120))])[0]
aod = BT.get_node_infos([BT.create_node(g, "CallFunction|AddOrDropItem", unreal.IntPoint(2500, 1120))])[0]
print("AddOrDrop-Pins:", [str(p.name) for p in aod.input_pins])
BT.connect_pins(src_exec, pin(note, "execute").pin_id)
BT.connect_pins(pin(note, "then", True).pin_id, pin(aod, "execute").pin_id)
BT.connect_pins(pin(aod, "then", True).pin_id, dst_then)
BT.connect_pins(src_cid, pin(note, "CID").pin_id); BT.connect_pins(src_amt, pin(note, "CAmt").pin_id)
BT.connect_pins(src_cid, pin(aod, "Item ID").pin_id); BT.connect_pins(src_amt, pin(aod, "Item Amount").pin_id)
BT.connect_pins(src_dur.pin_id, pin(aod, "Item Durability").pin_id)
n0 = bt_dsl.compile_errors(bp.get_name())[1]
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
print("Fehler", fehler[-3:])
dsl = str(BT.read_graph_dsl(g)); i = dsl.find("(bind _array_index (InventoryMechanics|FindFreeSpace"); print(dsl[i:i+1200])
