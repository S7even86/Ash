# ed73 Befund 22 (Charakter loeschen): Hauptknopf gold = Abbrechen, Loeschen schlicht; Enter in der Rueckfrage bricht ab (wie bei der Welt-Rueckfrage).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshCharacters"; ST = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
bp = unreal.load_asset(P)
nein, ja = w_(P, "FrageNein"), w_(P, "FrageJa"); tn, tj = w_(P, "FrageNeinText"), w_(P, "FrageJaText")
sn, sj = nein.get_editor_property("widget_style"), ja.get_editor_property("widget_style")
nein.set_editor_property("widget_style", sj); ja.set_editor_property("widget_style", sn)
for pr in ("color_and_opacity", "font"):
    a, b = tn.get_editor_property(pr), tj.get_editor_property(pr)
    tn.set_editor_property(pr, b); tj.set_editor_property(pr, a)
tn.set_editor_property("text", unreal.TextLibrary.text_from_string_table(ST, "hm.cancel"))
tj.set_editor_property("text", unreal.TextLibrary.text_from_string_table(ST, "hm.ch.delete"))
g = bt_dsl.graphs(bp)["OnKeyDown"]
ersetze_aufruf(g, "HmJa", "CallFunction|HmZurueck")
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
print(str(BT.read_graph_dsl(g))[:700])
