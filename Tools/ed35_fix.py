# ed35 (12.11.): AC_AshFigur - Gegenpruefung ed34. Speichert NICHT. Aufruf: hm_ue.sh "G:/Game/Tools/ed35_fix.py"   (Play darf nicht laufen)
#  1 FigurLaden: Else-Zweig FigurStandard fuer fremde Figuren ohne Code; FigurHaarLod direkt nach FigurVerbinden.
#    OnRep_AshFigurCode ueberspringt die eigene (lokal gesteuerte) Figur: der Server-Standardcode [0] darf den lokalen Spielstand-Code nicht ueberschreiben.
#  2 FigurAnwenden: SetGroomAsset/SetBindingAsset nur noch bei Unterschied (Hilfsfunktionen GroomAssetSetzen/GroomBindungSetzen ersetzen die 14 Knoten).
#  3 FigurHaarLod: alle Gruppen (Hair_L_Straight und Hair_S_PulledBack haben 2).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED35-FIX"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
GC = unreal.GroomComponent.static_class()
NL = chr(10)
P = lambda i, n: next(p for p in list(i.input_pins) + list(i.output_pins) if str(p.name) == n)

# --- Hilfsfunktionen (Muster GroomUebernehmen in BP_CharacterView)
c1 = NL.join(["(fn GroomAssetSetzen (Komp Asset)",
              "  (bind _a (Class|GroomComponent|GetGroomAsset Komp))",
              "  (if (not (== _a Asset))",
              "    (Groom|SetGroomAsset Komp Asset)))"])
print(TAG, bt_dsl.write_fn(b, "GroomAssetSetzen", (("Komp", GC, "in"), ("Asset", unreal.GroomAsset.static_class(), "in")), c1, muss=("SetGroomAsset",)))
c2 = NL.join(["(fn GroomBindungSetzen (Komp Bindung)",
              "  (bind _a (Class|GroomComponent|GetBindingAsset Komp))",
              "  (if (not (== _a Bindung))",
              "    (Groom|SetBindingAsset Komp Bindung)))"])
print(TAG, bt_dsl.write_fn(b, "GroomBindungSetzen", (("Komp", GC, "in"), ("Bindung", unreal.GroomBindingAsset.static_class(), "in")), c2, muss=("SetBindingAsset",)))

# --- FigurHaarLod: alle Gruppen
MK = "(Utilities|Struct|MakeHairGroupDesc 0.1 1.0 1.0 1.0 1.0 false -6.0)"
def block(v):
    return f"""  (bind _k{v} (Variables|Default|Get{v}))
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName _k{v}) "None")
    (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Class|GroomComponent|GetGroomAsset _k{v})) "None")
      (bind _n{v} (Utilities|Array|Length (Class|GroomComponent|GetGroomGroupsDesc _k{v})))
      (if (> _n{v} 0)
        (bind (_w{v} _wr{v} _wt{v} _sd{v} _rt{v} _ur{v} _bias{v} _sr{v} _sc{v} _len{v}) (Utilities|Struct|BreakHairGroupDesc (Utilities|Array|Get(acopy) (Class|GroomComponent|GetGroomGroupsDesc _k{v}) (- _n{v} 1))))
        (if (!= _bias{v} -6.0)
          (for _i{v} (range _n{v})
            (Utilities|Array|SetArrayElem (Class|GroomComponent|GetGroomGroupsDesc _k{v}) _i{v} {MK} true))
          (Groom|SetBindingAsset _k{v} (Class|GroomComponent|GetBindingAsset _k{v}))))))"""
frei = "(fn FigurHaarLod ()" + NL + NL.join(block(v) for v in ("Hair", "Beard", "Brows", "Lashes")) + ")"
print(TAG, "HaarLod", bt_dsl.write_fn(b, "FigurHaarLod", (), frei, muss=("SetArrayElem", "SetBindingAsset", "BreakHairGroupDesc", "range")))

# --- FigurAnwenden: 14 Knoten ersetzen
g = BT.get_graph(b, "FigurAnwenden")
alle = BT.find_nodes(g, "")
inf = {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}
ZIEL = [("K2Node_CallFunction_%d" % n) for n in (48, 51, 80, 83, 112, 115, 138)]   # SetGroomAsset
ZIEL_B = [("K2Node_CallFunction_%d" % n) for n in (50, 82, 114, 139, 393, 394, 395)]   # SetBindingAsset
for namen, typ, fn, pin_in, pin_neu in ((ZIEL, "SetGroomAsset", "GroomAssetSetzen", "Asset", "Asset"), (ZIEL_B, "SetBindingAsset", "GroomBindungSetzen", "InBinding", "Bindung")):
    for nm in namen:
        k, i = inf[nm]
        assert typ in str(i.type_id), (nm, i.type_id)
        exe, then, selbst, wert = P(i, "execute"), P(i, "then"), P(i, "self"), P(i, pin_in)
        preds, nach = list(exe.connected_pins), list(then.connected_pins)
        src_self, src_wert = list(selbst.connected_pins), list(wert.connected_pins)
        assert len(preds) >= 1 and len(nach) == 1 and len(src_self) == 1 and len(src_wert) <= 1, (nm, len(preds), len(nach), len(src_self), len(src_wert))
        neu = BT.get_node_infos([BT.create_node(g, "CallFunction|" + fn, unreal.IntPoint(9000 + 400 * (len(nm) % 3), 9000 + 200 * int(nm.split("_")[-1]) % 6000))])[0]
        for p in preds:
            BT.break_pins(p, exe.pin_id)
            BT.connect_pins(p, P(neu, "execute").pin_id)
        BT.break_pins(then.pin_id, nach[0])
        BT.connect_pins(P(neu, "then").pin_id, nach[0])
        BT.connect_pins(src_self[0], P(neu, "Komp").pin_id)
        if src_wert:
            BT.connect_pins(src_wert[0], P(neu, pin_neu).pin_id)
        BT.delete_node(k)
print(TAG, "FigurAnwenden: 14 Knoten ersetzt")

# --- FigurLaden: Else -> FigurStandard, HaarLod nach Verbinden
g2 = BT.get_graph(b, "FigurLaden")
alle = BT.find_nodes(g2, "")
inf2 = {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}
k0, i0 = inf2["K2Node_IfThenElse_0"]
els = P(i0, "else")
assert len(list(els.connected_pins)) == 0
st = BT.get_node_infos([BT.create_node(g2, "CallFunction|FigurStandard", unreal.IntPoint(2400, 1400))])[0]
BT.connect_pins(els.pin_id, P(st, "execute").pin_id)
neu, _ = bt_dsl.hook_after(g2, "FigurVerbinden", "CallFunction|FigurHaarLod", pos=(1400, 400))

# --- OnRep: eigene Figur ueberspringen
k1 = None
g3 = BT.get_graph(b, "OnRep_AshFigurCode")
print(TAG, "OnRep vorher", str(BT.read_graph_dsl(g3)).replace(NL, " | "))
rep = NL.join(["(fn OnRep_AshFigurCode ()",
               "  (bind _p (Utilities|Casting|CastToThirdPersonCharacter (Components|GetOwner)))",
               "  (if (and (not (Variables|Ash|Figur|Intern|GetInonRep)) (not (Pawn|IsLocallyControlled _p)))",
               "    (Variables|Ash|Figur|Intern|SetInonRep true)",
               "    (CallFunction|FigurAnwenden (Variables|Ash|Figur|GetAshFigurCode))",
               "    (Variables|Ash|Figur|Intern|SetInonRep false)))"])
print(TAG, "OnRep", bt_dsl.write_fn(b, "OnRep_AshFigurCode", (), rep, muss=("IsLocallyControlled", "FigurAnwenden", "GetAshFigurCode")).replace(NL, " | "))

_, n0 = bt_dsl.compile_errors(b.get_name())
BT.compile_blueprint(b)
print(TAG, "Kompilierfehler", bt_dsl.compile_errors(b.get_name(), 0)[0][-4:])
for gn in ("FigurLaden", "FigurHaarLod", "GroomAssetSetzen", "GroomBindungSetzen"):
    open(f"H:/ASH/Saved/qa/hm/ed35_{gn}.txt", "w", encoding="utf-8").write(str(BT.read_graph_dsl(BT.get_graph(b, gn))))
print(TAG, "FigurLaden", str(BT.read_graph_dsl(BT.get_graph(b, "FigurLaden"))))
print(TAG, "fertig, ungespeichert")
