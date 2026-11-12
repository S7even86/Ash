# erzeugt H:/ASH/Saved/qa/hm/plan_ed19.json für ed24 (Sätze Wolle, Leder, Kette, Paladin, Schurke, Bürger anlegen, Bild je Satz: Inventar-Vorschau + Spielfigur von vorn).
# Aufruf: python Tools/ed24_plan.py wolle|leder|kette|paladin|schurke|buerger   (ein Satz je Play, Ablegen per Python klappt nicht, belegte Plätze werden nicht getauscht)   danach: bash Tools/ed19_play.sh 400   (Bilder: H:/ASH/Saved/qa/hm/ed24_*.png)
import json
import sys

Q = "H:/ASH/Saved/qa/hm"
NL = chr(10)
W = lambda s: {"op": "wait", "s": s}
SH = lambda n: [W(2.5), {"op": "shot", "name": "ed24_" + n}, W(1.5)]
GETC = "c=[x for x in pawn.get_controller().get_components_by_class(unreal.ActorComponent) if x.get_class().get_name().startswith('BPC_PlayerInventory')][0]" + NL
py = lambda code: {"op": "py", "code": GETC + code}
NUTZE = NL.join([
    "import re",
    "ids=[(i, re.search(r'ID_\w+=\"([^\"]+)\"', x.export_text())) for i, x in enumerate(c.get_editor_property('Inventory'))]",
    "i=[k for k, m in ids if m and m.group(1)==ID]",
    "print('use', ID, i, c.call_method('SERVER Use Item', args=(i[0], c)) if i else 'NICHT IM INVENTAR')",
])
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
SAETZE = {
    "wolle": ["Ash_Cloth_Wool_Head", "Ash_Cloth_Wool_Body", "Ash_Cloth_Wool_Legs", "Ash_Cloth_Wool_Feet"],
    "leder": ["Ash_Cloth_Leather_Head", "Ash_Cloth_Leather_Body", "Ash_Cloth_Leather_Hands", "Ash_Cloth_Leather_Legs", "Ash_Cloth_Leather_Feet"],
    "kette": ["Ash_Cloth_Chain_Head", "Ash_Cloth_Chain_Body", "Ash_Cloth_Chain_Hands", "Ash_Cloth_Chain_Legs", "Ash_Cloth_Chain_Feet"],
    "paladin": ["Ash_Cloth_Paladin_Head", "Ash_Cloth_Paladin_Body", "Ash_Cloth_Paladin_Hands", "Ash_Cloth_Paladin_Legs", "Ash_Cloth_Paladin_Feet"],
    "schurke": ["Ash_Cloth_Rogue_Head", "Ash_Cloth_Rogue_Body", "Ash_Cloth_Rogue_Hands", "Ash_Cloth_Rogue_Legs", "Ash_Cloth_Rogue_Feet"],
    "buerger": ["Ash_Cloth_Civil_Head", "Ash_Cloth_Civil_Body", "Ash_Cloth_Civil_Legs", "Ash_Cloth_Leather_Shoes"],
}
st = [W(3), {"op": "taste", "key": "Tab"}, W(6)]
for name, ids in [(sys.argv[1], SAETZE[sys.argv[1]])]:
    for g in ids:
        st.append({"op": "geben", "id": g})
    st.append(W(1.5))
    for g in ids:
        st += [py(f"ID='{g}'" + NL + NUTZE), W(2.5)]
    st += SH(name + "_inv")
    st += [{"op": "taste", "key": "Tab"}, W(2), W(2), {"op": "kam", "winkel": 90, "dist": 500, "dz": 0, "fov": 45, "bone": "pelvis"}, W(3)]
    st += SH(name + "_welt")
    st += [{"op": "kamweg"}, {"op": "taste", "key": "Tab"}, W(3)]
st.append({"op": "ende"})
json.dump({"schritte": st}, open(Q + "/plan_ed19.json", "w", encoding="utf-8"))
print(len(st), "Schritte")
