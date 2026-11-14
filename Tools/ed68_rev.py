# ed68: Rueckbau der Versuchs-Aenderungen an BP_CharacterView (Fuelllicht, Lichtkanal, DbgView) - Befund: Ursache nicht das Licht.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["Load Customization"]
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
for _ in range(5):
    alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
    ziel = [(k, i) for k, i in zip(alle, infos) if "DbgView" in str(i.type_id)]
    if not ziel: break
    k, i = ziel[0]
    quellen = list(pin(i, "execute", False).connected_pins); nach = list(pin(i, "then", True).connected_pins)
    assert len(quellen) == 1 and len(nach) == 1
    BT.break_pins(quellen[0], pin(i, "execute", False).pin_id)
    BT.break_pins(pin(i, "then", True).pin_id, nach[0])
    BT.connect_pins(quellen[0], nach[0])
    BT.delete_node(k)
    print("Aufruf entfernt")
print("DbgView-Reste:", sum("DbgView" in str(i.type_id) for i in BT.get_node_infos(BT.find_nodes(g, ""))))
print("Funktion weg:", unreal.BlueprintEditorLibrary.remove_function_graph(bp, "DbgView"))
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary
hs = list(sub.k2_gather_subobject_data_for_blueprint(bp))
by = {}
for h in hs:
    c = L.get_object(sub.k2_find_subobject_data_from_handle(h), True)
    if c is not None: by.setdefault(c.get_name(), (h, c))
chb = unreal.LightingChannels(); chb.set_editor_property("channel0", True); chb.set_editor_property("channel1", False)
by["Bottom_GEN_VARIABLE"][1].set_editor_property("lighting_channels", chb)
if "HoseFuelllicht_GEN_VARIABLE" in by:
    print("Licht weg:", sub.delete_subobject(hs[0], by["HoseFuelllicht_GEN_VARIABLE"][0], bp))
BT.compile_blueprint(bp)
