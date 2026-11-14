exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
MODE=None
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
def zeile(n, g):
    return '''(Development|PrintString (Utilities|String|Append "[ed68] %s asset=" (Utilities|String|Append (Utilities|GetObjectName (Components|SkeletalMesh|GetSkeletalMeshAsset (Variables|Default|Get%s))) (Utilities|String|Append " sichtbar=" (Utilities|String|ToString(Boolean) (Rendering|IsVisible (Variables|Default|Get%s)))))))''' % (n, g, g)
CODE = "(fn DbgView ()\n" + "\n".join("  " + zeile(n, n) for n in ("Bottom", "Feet", "Torso", "BodyMesh", "Mesh")) + ")"
schreibe(bp, "DbgView", CODE, params=())
BT.compile_blueprint(bp)
g = bt_dsl.graphs(bp)["Load Customization"]
alle = BT.find_nodes(g, "")
infos = BT.get_node_infos(alle)
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
ziel = [(k, i) for k, i in zip(alle, infos) if "ShowOnlyActorComponents" in str(i.type_id)]
assert len(ziel) == 1
n = ziel[0][1]
then = pin(n, "then", True); nxt = list(then.connected_pins); assert len(nxt) == 1
pos = n.position
call = BT.get_node_infos([BT.create_node(g, "CallFunction|DbgView", unreal.IntPoint(int(pos.x) + 100, int(pos.y) + 300))])[0]
BT.break_pins(then.pin_id, nxt[0])
BT.connect_pins(then.pin_id, pin(call, "execute", False).pin_id)
BT.connect_pins(pin(call, "then", True).pin_id, nxt[0])
BT.compile_blueprint(bp)
print("ok")
