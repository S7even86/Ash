exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshNewWorld")
g = bt_dsl.graphs(bp)["HmStdNameN"]
tests = {
"b1": '''(fn HmStdNameN (N)
  (CallFunction|HmPruefen))''',
"b2": '''(fn HmStdNameN (N)
  (if (< N 99)
    (CallFunction|HmPruefen)))''',
"b3": '''(fn HmStdNameN (N)
  (if (Utilities|String|EqualExactly(String) (Variables|Default|GetFehler) "D")
    (CallFunction|HmPruefen)))''',
"b4": '''(fn HmStdNameN (N)
  (CallFunction|HmStdNameN (+ N 1)))''',
"b5": '''(fn HmStdNameN (N)
  (CallFunction|HmStdNameN 2))''',
}
o = ""
for k, c in tests.items():
    for kn in BT.find_nodes(g, ""):
        if "FunctionEntry" not in kn.get_name() and "FunctionResult" not in kn.get_name():
            BT.delete_node(kn)
    try:
        r = BT.write_graph_dsl(g, c)
    except Exception as e:
        r = "EXC %s" % e
    o += "== %s ret=%s\n%s\n" % (k, str(r)[:600], str(BT.read_graph_dsl(g))[:700])
open(OUT, "w", encoding="utf-8").write(o)
