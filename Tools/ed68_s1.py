# ed68 Punkt 1: Sicherungs-Index in den Haupt-Slot schreiben (Befund: Haupt-Slot kennt N1 nicht, nur der N1-Slot selbst).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_AshCharakterServer")
CODE = '''(fn SicherungIndex (Slot)
  (bind _h (Class|BFLAshSicher|SicherLaden self Slot "SAV_"))
  (bind _sd (Utilities|Casting|CastToSAV_ServerData _h)
    (:then
      (bind _live (Class|BPIServerSaveSystem|BPIServerSaveSystemGetServerSave(Message) (Utilities|Casting|CastToSurvivalGamemode (Game|GetGameMode))))
      (Class|SAVServerData|SetAshSicherungen (Class|SAVServerData|GetAshSicherungen _live) _sd)
      (Class|SAVServerData|SetAshSicherungNZ (Class|SAVServerData|GetAshSicherungNZ _live) _sd)
      (Class|SAVServerData|SetAshSicherungNext (Class|SAVServerData|GetAshSicherungNext _live) _sd)
      (Class|BFLAshSicher|SicherSpeichern self _sd Slot))
    (:CastFailed
      (Development|PrintString "[AshSave] Index: Haupt-Slot nicht lesbar"))))'''
schreibe(bp, "SicherungIndex", CODE, params=(("Slot", "string", "in"),), muss=("SicherSpeichern", "SetAshSicherungen"))
BT.compile_blueprint(bp)
print(str(BT.read_graph_dsl(bt_dsl.graphs(bp)["SicherungIndex"]))[:2500])
g = bt_dsl.graphs(bp)["SicherungAnlegen"]
alle = BT.find_nodes(g, "")
infos = BT.get_node_infos(alle)
def pin(i, name, out):
    return next((p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name), None)
for k, i in zip(alle, infos):
    if "SicherSpeichern" in str(i.type_id) or "SicherungIndex" in str(i.type_id):
        ex = pin(i, "execute", False)
        print(k.get_name(), i.type_id, [str(c) for c in ex.connected_pins][:2], i.position)
