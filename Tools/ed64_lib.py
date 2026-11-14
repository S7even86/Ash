# ed64 Hilfen: UMG-Werkzeug (Widget anlegen, Variable setzen), Text-Stil kopieren, DSL-Schreiber mit Aufrufzaehlung.
import json, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT


def reg(tool, **args):
    r = unreal.ToolsetRegistry.execute_tool("UMGToolSet.UMGToolSet", tool, json.dumps(args))
    if str(r.error):
        raise RuntimeError(f"{tool}: {r.error}")
    v = json.loads(str(r.get_value_as_json_string()))
    return json.loads(v) if isinstance(v, str) else v


def ref(p): return {"refPath": p}
def bpp(p): return f"{p}.{p.rsplit('/', 1)[1]}"
def w_(p, n): return unreal.find_object(None, f"{bpp(p)}:WidgetTree.{n}")


def text_neu(p, name, parent, vorlage, index=-1, sichtbar="Collapsed"):
    """TextBlock `name` unter `parent` anlegen (falls neu), Schrift/Farbe von `vorlage`, als Variable."""
    w = w_(p, name)
    if not w:
        a = dict(widgetBlueprint=ref(bpp(p)), widgetClass=ref("/Script/UMG.TextBlock"), widgetDisplayName=name, childIndex=index,
                 parentWidget=ref(f"{bpp(p)}:WidgetTree.{parent}"))
        reg("AddWidget", **a)
        w = w_(p, name)
        v = w_(p, vorlage)
        for pr in ("font", "color_and_opacity", "justification", "auto_wrap_text", "shadow_offset", "shadow_color_and_opacity"):
            try:
                w.set_editor_property(pr, v.get_editor_property(pr))
            except Exception:
                pass
        w.set_editor_property("auto_wrap_text", True)
    w.set_editor_property("visibility", getattr(unreal.SlateVisibility, sichtbar.upper().replace("COLLAPSED", "COLLAPSED")))
    ist_var = {x.get("widgetName"): bool(x.get("bIsVariable")) for x in _widgets(p)}
    if not ist_var.get(name):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bpp(p)), widget=ref(f"{bpp(p)}:WidgetTree.{name}"), bIsVariable=True)
    return w


def _widgets(p):
    r = reg("GetWidgets", widgetBlueprint=ref(bpp(p)))
    return r.get("widgets") or r.get("returnValue", {}).get("widgets") or []


def kein_play():
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("Play laeuft")


def zaehle(bp):
    return {n: len(BT.find_nodes(g, "")) for n, g in bt_dsl.graphs(bp).items()}


def schreibe(bp, name, code, params=(), muss=()):
    """bt_dsl.write_fn; gibt die gelesene DSL zurueck (gekuerzt) und meldet die Aufrufzahl."""
    import re
    code = re.sub(r"\(\|BPI_GameInstance_(\w+)", lambda m: "(Class|BPIGameInstance|BPIGameInstance" + m.group(1) + "(Message)", code)
    g = bt_dsl.graphs(bp).get(name)
    vor = len(BT.find_nodes(g, "")) if g else 0
    dsl = bt_dsl.write_fn(bp, name, params, code, muss=muss)
    g = bt_dsl.graphs(bp)[name]
    print("DSL %s: Knoten %d -> %d" % (name, vor, len(BT.find_nodes(g, ""))))
    return dsl


def ersetze_aufruf(g, such, neuer_typ, ohne_args=True):
    """Aufruf-Knoten (type_id enthaelt `such`, genau einer) durch neuen Aufruf gleicher Verdrahtung ersetzen (execute, then, self)."""
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    kn = [(k, i) for k, i in zip(alle, infos) if such in str(getattr(i, "type_id", ""))]
    if len(kn) != 1:
        raise RuntimeError(f"ersetze_aufruf: {such} nicht eindeutig ({len(kn)})")
    alt, ai = kn[0]
    pos = ai.position
    neu = BT.get_node_infos([BT.create_node(g, neuer_typ, unreal.IntPoint(int(pos.x) + 40, int(pos.y) + 40))])[0]
    def pin(info, name, out=False):
        return next((p for p in (info.output_pins if out else info.input_pins) if str(p.name) == name), None)
    for name, out in (("execute", False), ("self", False), ("then", True)):
        a, n = pin(ai, name, out), pin(neu, name, out)
        if a is None or n is None:
            continue
        for c in list(a.connected_pins):
            BT.break_pins(a.pin_id, c)
            if out:
                BT.connect_pins(n.pin_id, c)
            else:
                BT.connect_pins(c, n.pin_id)
    BT.delete_node(alt)
    return neu
