# ed73 Befund 30: Backups-Seite nennt die Welt im Titel; bei leerer Liste steht rechts ein Satz, was Sicherungen sind und wie man sie anlegt.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshBackups"; ST = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
bp = unreal.load_asset(P)
if "HmNachZeigen" in bt_dsl.graphs(bp): raise RuntimeError("schon da")
# Scratch aus dem ersten Versuch entfernen
if "HmDetailNeu" in bt_dsl.graphs(bp):
    BT.remove_function_graph(bp, "HmDetailNeu")
t = text_neu(P, "LeerInfo", "DetailInhalt", "DZeile", index=0, sichtbar="Collapsed")
t.set_editor_property("text", unreal.TextLibrary.text_from_string_table(ST, "hm.b.empty_info"))
CODE = '''(fn HmNachZeigen ()
  (bind _t (Class|BFLAshMenuDaten|Fmt "hm.b.title" (Variables|Default|GetWeltName)))
  (Class|WBPAshWindowFrame|TitelSetzen (Variables|WBP_AshBackups|GetListeRahmen) _t)
  (if (== (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (Widget|SetVisibility (Variables|WBP_AshBackups|GetLeerInfo) "HitTestInvisible")
    (Widget|SetVisibility (Variables|WBP_AshBackups|GetDetailDaten) "Collapsed")
    (else
      (Widget|SetVisibility (Variables|WBP_AshBackups|GetLeerInfo) "Collapsed"))))'''
print(schreibe(bp, "HmNachZeigen", CODE, params=(), muss=("TitelSetzen", "hm.b.title", "GetLeerInfo")))
# am Ende von HmZeigen aufrufen (hinter HmDetail)
g = bt_dsl.graphs(bp)["HmZeigen"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
kn = [(k, i) for k, i in zip(alle, infos) if "HmDetail" in str(i.type_id)]
assert len(kn) == 1, len(kn)
k, i = kn[0]
then = next(p for p in i.output_pins if str(p.name) == "then"); assert len(list(then.connected_pins)) == 0
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|HmNachZeigen", unreal.IntPoint(int(i.position.x) + 400, int(i.position.y)))])[0]
BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")).pin_id)
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
print(str(BT.read_graph_dsl(g))[-400:])
