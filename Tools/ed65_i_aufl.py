# ed65 Befund 10: Aufloesungsliste aus GetSupportedFullscreenResolutions (nichts groesser als der Monitor, doppelte raus, aktuelle immer dabei).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
S = "/Game/Ash/UI/Menus/WBP_AshSettingRow"
bp = unreal.load_asset(S)
BT.compile_blueprint(bp)
CODE = '''(fn AufloesungWerte (K W)
  (if (not (Utilities|String|EqualExactly(String) K "aufloesung"))
    (return W)
    (else
      (bind (_res _ok) (Rendering|GetSupportedFullscreenResolutions))
      (bind _gus (Settings|GetGameUserSettings))
      (bind _desk (Settings|GetDesktopResolution _gus))
      (bind (_dx _dy) (Utilities|Struct|BreakIntPoint _desk))
      (bind _cur (Settings|GetScreenResolution _gus))
      (bind (_cx _cy) (Utilities|Struct|BreakIntPoint _cur))
      (Utilities|Array|Clear (Variables|Default|GetWerte))
      (for _r _res
        (bind (_x _y) (Utilities|Struct|BreakIntPoint _r))
        (if (and (and (<= _x _dx) (<= _y _dy)) (and (>= _x 1280) (>= _y 720)))
          (Utilities|Array|AddUnique (Variables|Default|GetWerte) (Utilities|String|Append (Utilities|String|ToString(Integer) _x) (Utilities|String|Append "x" (Utilities|String|ToString(Integer) _y))))))
      (Utilities|Array|AddUnique (Variables|Default|GetWerte) (Utilities|String|Append (Utilities|String|ToString(Integer) _cx) (Utilities|String|Append "x" (Utilities|String|ToString(Integer) _cy))))
      (Utilities|Array|AddUnique (Variables|Default|GetWerte) (Utilities|String|Append (Utilities|String|ToString(Integer) _dx) (Utilities|String|Append "x" (Utilities|String|ToString(Integer) _dy))))
      (return (Utilities|String|JoinStringArray (Variables|Default|GetWerte) "|")))))'''
schreibe(bp, "AufloesungWerte", CODE, params=(("K", "string", "in"), ("W", "string", "in"), ("Liste", "string", "out")), muss=("GetSupportedFullscreenResolutions", "GetDesktopResolution", "AddUnique"))
BT.compile_blueprint(bp)
g = bt_dsl.graphs(bp)["Setzen"]
alle = BT.find_nodes(g, "")
inf = {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
entry = next(i for k, i in inf.values() if "FunctionEntry" in k.get_name())
then = pin(entry, "then", True); ziele = list(then.connected_pins); assert len(ziele) == 1
pos = entry.position
call = BT.get_node_infos([BT.create_node(g, "CallFunction|AufloesungWerte", unreal.IntPoint(int(pos.x) + 250, int(pos.y)))])[0]
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, pin(call, "execute", False).pin_id)
BT.connect_pins(pin(call, "then", True).pin_id, ziele[0])
BT.connect_pins(pin(entry, "NeuKey", True).pin_id, pin(call, "K", False).pin_id)
neuw = pin(entry, "NeuWerte", True)
for c in list(neuw.connected_pins):
    BT.break_pins(neuw.pin_id, c)
    BT.connect_pins(pin(call, "Liste", True).pin_id, c)
BT.connect_pins(neuw.pin_id, pin(call, "W", False).pin_id)
BT.compile_blueprint(bp)
print(str(BT.read_graph_dsl(g))[:1500])
