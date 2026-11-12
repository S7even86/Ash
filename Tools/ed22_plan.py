# erzeugt H:/ASH/Saved/qa/hm/plan_ed19.json für ed22 (Kleidung in der Inventar-Vorschau). Aufruf: python Tools/ed22_plan.py b|d
# Danach: bash Tools/ed19_play.sh   (Bilder: H:/ASH/Saved/qa/hm/ed22_*.png)
#   b = Hemd, Hose, Schuhe nacheinander anlegen (Inventar-Plätze 10..12, wie SERVER Use Item beim Klick), Bild nach jedem
#   d = wie b, danach leere Rüstung anwenden (Ablegen), Bild
import json
import sys

Q = "H:/ASH/Saved/qa/hm"
NL = chr(10)
W = lambda s: {"op": "wait", "s": s}
SH = lambda n: [W(2.5), {"op": "shot", "name": "ed22_" + n}, W(1.5)]
GETC = "c=[x for x in pawn.get_controller().get_components_by_class(unreal.ActorComponent) if x.get_class().get_name().startswith('BPC_PlayerInventory')][0]" + NL


def py(code):
    return {"op": "py", "code": GETC + code}


def nutze(i):
    return py(f"print('use', {i}, c.call_method('SERVER Use Item', args=({i}, c)))")


# Request Remove Armor nimmt eine Blueprint-Enum, die Python nicht erzeugen kann -> leere Rüstung anwenden, danach Vorschau-Ereignis
ABLEGEN = NL.join([
    "pc=[x for x in pawn.get_components_by_class(unreal.ActorComponent) if x.get_class().get_name().startswith('BPC_PlayerComponent')][0]",
    "a=unreal.get_default_object(unreal.load_class(None, '/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C')).get_editor_property('PlayerData').get_editor_property('armor')",
    "print('ab', pc.call_method('SERVER Apply Armor', args=(a,)))",
    "for fn in ('Call OnInventoryUpdated', 'CallOnInventoryUpdated'):",
    "    try:",
    "        print('ev', fn, c.call_method(fn))",
    "        break",
    "    except Exception as e:",
    "        print('evfail', fn, str(e)[:80])",
])

modus = sys.argv[1]
st = [W(3), {"op": "taste", "key": "Tab"}, W(6)]
if modus in ("b", "d"):
    for g in ("Ash_Cloth_Linen_Body", "Ash_Cloth_Linen_Legs", "Ash_Cloth_Linen_Feet"):
        st.append({"op": "geben", "id": g})
    st += [W(2), {"op": "inventar"}]
    for i, n in ((10, "10_hemd"), (11, "11_hose"), (12, "12_schuhe")):
        st += [nutze(i), W(3)] + SH(n)
if modus == "d":
    st += [py(ABLEGEN), W(4)] + SH("13_ohne_alles")
st.append({"op": "ende"})
json.dump({"schritte": st}, open(Q + "/plan_ed19.json", "w", encoding="utf-8"))
