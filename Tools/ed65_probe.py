exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettingRow")
V = {}
V["a"] = '''(fn AufloesungWerte (K W)
  (bind (_res _ok) (Rendering|GetSupportedFullscreenResolutions))
  (return (Utilities|String|ToString(Boolean) _ok)))'''
V["b"] = '''(fn AufloesungWerte (K W)
  (bind _gus (Settings|GetGameUserSettings))
  (bind _desk (Settings|GetDesktopResolution _gus))
  (bind (_dx _dy) (Utilities|Struct|BreakIntPoint _desk))
  (return (Utilities|String|ToString(Integer) _dx)))'''
V["c"] = '''(fn AufloesungWerte (K W)
  (Utilities|Array|Clear (Variables|Default|GetWerte))
  (Utilities|Array|AddUnique (Variables|Default|GetWerte) "x")
  (return (Utilities|String|JoinStringArray (Variables|Default|GetWerte) "|")))'''
V["d"] = '''(fn AufloesungWerte (K W)
  (bind (_res _ok) (Rendering|GetSupportedFullscreenResolutions))
  (for _r _res
    (bind (_x _y) (Utilities|Struct|BreakIntPoint _r))
    (if (>= _x 1280)
      (Utilities|Array|AddUnique (Variables|Default|GetWerte) (Utilities|String|ToString(Integer) _x))))
  (return W))'''
o = ""
for k, code in V.items():
    g = bt_dsl.graphs(bp)["AufloesungWerte"]
    for kn in BT.find_nodes(g, ""):
        if "FunctionEntry" not in kn.get_name() and "FunctionResult" not in kn.get_name(): BT.delete_node(kn)
    try: BT.write_graph_dsl(g, code)
    except Exception as e: o += "EXC %s\n" % e
    o += "%s: %s\n" % (k, str(BT.read_graph_dsl(g)).replace("\n"," ")[:300])
open(OUT,"w",encoding="utf-8").write(o)
