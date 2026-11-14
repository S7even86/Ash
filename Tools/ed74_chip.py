# ed74 4: Lager-Chip "Code ASH-..." nur bei Welt mit Wer-darf-beitreten = Code (3); sonst "Own world". Quelle wie BP_LobbyController: AC_AshCharakterClient.SitzungDaten.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshLager"
bp = unreal.load_asset(P)
PRM = (("Name", "string", "out"),)
CODE = '''(fn ChipCodeText ()
  (bind _ac (Utilities|Casting|CastToAC_AshCharakterClient (Actor|GetComponentByClass (Game|GetPlayerController 0) "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C")))
  (bind (_wer _welt _stufe) (Class|ACAshCharakterClient|SitzungDaten _ac))
  (bind _local_save (|BPI_GameInstance_GetLocalSaveObject (Game|GetGameInstance)))
  (bind (_code _gef) (Utilities|Map|Find (Class|SAVOptions|GetAshTexte _local_save) "coop_code"))
  (return (select (and (== _wer 3) _gef) (Utilities|String|Append "Code " _code) "Own world")))'''
print(schreibe(bp, "ChipCodeText", CODE, params=PRM, muss=("coop_code", "SitzungDaten")))
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
if any("ChipCodeText" in str(i.type_id) for i in infos): raise RuntimeError("schon eingehaengt")
def pin(i, name, out=False): return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
# das ToText(String)-Knoten, dessen Eingabe vom Select kommt
kand = [(k, i, i.input_pins[0]) for k, i in zip(alle, infos) if k.get_name() == "K2Node_CallFunction_12" and str(i.type_id) == "Utilities|Text|ToText(String)" and i.position.y == 200 and "Select" in list(i.input_pins[0].connected_pins)[0].node.get_name()]
assert len(kand) == 1, len(kand)
k, i, p = kand[0]
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|ChipCodeText", unreal.IntPoint(int(i.position.x) - 400, int(i.position.y) + 300))])[0]
for c in list(p.connected_pins): BT.break_pins(c, p.pin_id)
BT.connect_pins(pin(neu, "Name", True).pin_id, p.pin_id)
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
d = str(BT.read_graph_dsl(g)); print([l[:300] for l in d.split("\n") if "ChipCodeText" in l or "ChipText" in l])
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
