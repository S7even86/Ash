# ed37 (12.11.): Gast-Aussehen zum Server. AC_AshFigur: Funktionen FigurServerSetzen (Pruefung + FigurAnwenden am Server) und FigurAnServer (nur lokal gesteuert, ruft SERVERFigurCode),
# Ereignis SERVERFigurCode -> FigurServerSetzen, FigurAnServer am Ende von FigurLaden (alle losen Enden) und FigurSpeichern. Speichert NICHT.
import glob, os, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED37-BAU"
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
print(TAG, "Log", bt_dsl.LOG, "dirty vorher", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g_ev = BT.get_graph(b, "EventGraph")
for k, i in zip(BT.find_nodes(g_ev, ""), BT.get_node_infos(BT.find_nodes(g_ev, ""))):
    pass
ev = [k for k, i in zip(BT.find_nodes(g_ev, ""), BT.get_node_infos(BT.find_nodes(g_ev, ""))) if "Custom|SERVERFigurCode" in str(i.type_id)]
assert len(ev) == 1, len(ev)

SETZEN = """(fn FigurServerSetzen (Code)
  (bind len (Utilities|Array|Length Code))
  (bind kleinst (Math|Integer|MinOfIntArray Code))
  (if (> len 18)
    (Development|PrintString (Utilities|String|Append "FIGURCODE verworfen (Gast), zu lang: Laenge " (Utilities|String|ToString(Integer) len)) false)
    (elif (< kleinst 0)
      (Development|PrintString (Utilities|String|Append "FIGURCODE verworfen (Gast), Wert unter 0: " (Utilities|String|ToString(Integer) kleinst)) false)
      (else
        (Development|PrintString (Utilities|String|Append "FIGURCODE Server uebernimmt Gast-Code, Laenge " (Utilities|String|ToString(Integer) len)) false)
        (CallFunction|FigurAnwenden :Code Code)))))"""
ANSERVER = """(fn FigurAnServer ()
  (bind ch (Utilities|Casting|CastToThirdPersonCharacter (Components|GetOwner)))
  (if (Pawn|IsLocallyControlled ch)
    (Development|PrintString (Utilities|String|Append "FIGURCODE sendet eigenen Code an den Server, Laenge " (Utilities|String|ToString(Integer) (Utilities|Array|Length (Variables|Ash|Figur|GetAshFigurCode)))) false)
    (CallFunction|SERVERFigurCode :Code (Variables|Ash|Figur|GetAshFigurCode))))"""
_, n0 = bt_dsl.compile_errors(b.get_name())
bt_dsl.ensure_fn(b, "FigurServerSetzen", [("Code", "int", "in", "ARRAY")])
bt_dsl.ensure_fn(b, "FigurAnServer", [])
print(TAG, bt_dsl.write_fn(b, "FigurServerSetzen", [("Code", "int", "in", "ARRAY")], SETZEN, muss=("FigurAnwenden", "MinOfIntArray", "PrintString")).replace("\n", " | "))
print(TAG, bt_dsl.write_fn(b, "FigurAnServer", [], ANSERVER, muss=("SERVERFigurCode", "IsLocallyControlled")).replace("\n", " | "))


def pins(k):
    i = BT.get_node_infos([k])[0]
    return {str(p.name): p for p in list(i.input_pins) + list(i.output_pins)}


# 1) Ereignis -> FigurServerSetzen
n = BT.create_node(g_ev, "CallFunction|FigurServerSetzen", unreal.IntPoint(800, 192))
pe, pn = pins(ev[0]), pins(n)
print(TAG, "Pins Ereignis", list(pe), "Pins Aufruf", list(pn))
BT.connect_pins(pe["then"].pin_id, pn["execute"].pin_id)
BT.connect_pins(pe["Code"].pin_id, pn["Code"].pin_id)


# 2) FigurAnServer an alle losen Enden von FigurLaden und ans Ende von FigurSpeichern
def lose_enden(g):
    out = []
    for k in BT.find_nodes(g, ""):
        i = BT.get_node_infos([k])[0]
        if "FunctionResult" in k.get_name():
            continue
        for p in i.output_pins:
            if p.type_id == "Exec" and len(list(p.connected_pins)) == 0:
                out.append((k, p))
    return out


for gn, lage in (("FigurLaden", (4000, 600)), ("FigurSpeichern", (3000, 600))):
    g = BT.get_graph(b, gn)
    enden = lose_enden(g)
    print(TAG, gn, "lose Enden", [(k.get_name(), str(p.name)) for k, p in enden])
    assert enden, gn
    neu = BT.create_node(g, "CallFunction|FigurAnServer", unreal.IntPoint(*lage))
    ex = pins(neu)["execute"]
    for k, p in enden:
        BT.connect_pins(p.pin_id, ex.pin_id)

BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
print(TAG, "Kompilierfehler", fehler, "status", b.get_editor_property("status"))
for gn in ("EventGraph", "FigurLaden", "FigurSpeichern"):
    print(TAG, "DSL", gn, str(BT.read_graph_dsl(BT.get_graph(b, gn))).replace("\n", " | ")[:3000])
print(TAG, "ungespeichert")
