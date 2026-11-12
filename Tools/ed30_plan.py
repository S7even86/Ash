# ed30 (12.11.): Plan-Datei fuer Tools/ed19_play.py (Nachweise A9, A7, A8). Aufruf: python Tools/ed30_plan.py a9|a7|a8   danach: bash Tools/ed19_play.sh 400
# a9: Inventar offen, Komponenten der Inventar-Vorschau (BP_CharacterView) zaehlen nach 0 und nach 10 Inventar-Ereignissen
# a7: zwei Kleidungsstuecke fuer denselben Platz kurz nacheinander anlegen, Bild + Masken/Mesh lesen
# a8: Kleidung bei offenem Inventar anlegen, Vorschau ohne weiteres Ereignis
import json
import sys

Q = "H:/ASH/Saved/qa/hm"
NL = chr(10)
W = lambda s: {"op": "wait", "s": s}
SH = lambda n: [W(2.5), {"op": "shot", "name": "ed30_" + n}, W(1.5)]
GETC = "c=[x for x in pawn.get_controller().get_components_by_class(unreal.ActorComponent) if x.get_class().get_name().startswith('BPC_PlayerInventory')][0]" + NL
py = lambda code: {"op": "py", "code": GETC + code}
ZAEHLEN = NL.join([
    "import collections",
    "for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):",
    "    if 'CharacterView' not in a.get_class().get_name():",
    "        continue",
    "    k = a.get_components_by_class(unreal.ActorComponent)",
    "    cnt = collections.Counter(x.get_class().get_name() for x in k)",
    "    print('ZAEHL', LABEL, a.get_name(), 'gesamt', len(k), 'Groom', len(a.get_components_by_class(unreal.GroomComponent)))",
    "    neu = {x.get_name(): x for x in k if 'NODE' in x.get_name()}",
    "    if MARK:",
    "        unreal._ed30 = neu",
    "    else:",
    "        alt = getattr(unreal, '_ed30', {}) if LABEL.startswith('nach') else {}",
    "        print('IDENT', LABEL, {n: (n in neu and neu[n] is o) for n, o in alt.items()})",
    "    print('NAMEN', LABEL, sorted(x.get_name() for x in k if 'NODE' in x.get_name() or 'Groom' in x.get_class().get_name()))",
])
EREIGNIS = NL.join([
    "for fn in ('Call OnInventoryUpdated', 'CallOnInventoryUpdated'):",
    "    try:",
    "        c.call_method(fn)",
    "        break",
    "    except Exception as e:",
    "        print('evfail', fn, str(e)[:80])",
])
RUF = NL.join([
    "for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):",
    "    if 'CharacterView' in a.get_class().get_name():",
    "        try:",
    "            a.call_method('Load Customization')",
    "        except Exception as e:",
    "            print('rufFEHL', str(e)[:100])",
])
NUTZE = NL.join([
    "import re",
    "ids=[(i, re.search(r'ID_\w+=\"([^\"]+)\"', x.export_text())) for i, x in enumerate(c.get_editor_property('Inventory'))]",
    "i=[k for k, m in ids if m and m.group(1)==ID]",
    "print('use', ID, i, c.call_method('SERVER Use Item', args=(i[0], c)) if i else 'NICHT IM INVENTAR')",
])
ARMOR = NL.join([
    "pc=[x for x in pawn.get_components_by_class(unreal.ActorComponent) if x.get_class().get_name().startswith('BPC_PlayerComponent')][0]",
    "print('PROPS', [n for n in dir(pc) if 'armor' in n.lower()])",
    "ar = None",
    "for nm in ('PlayerArmor', 'player_armor', 'Player_Armor', 'Player Armor'):",
    "    try:",
    "        ar = pc.get_editor_property(nm); break",
    "    except Exception: pass",
    "print('ARMOR', LABEL, ar.export_text() if ar is not None else None)",
    "for x in pawn.get_components_by_class(unreal.SkinnedMeshComponent):",
    "    m = x.get_editor_property('skeletal_mesh_asset')",
    "    if m and ('Body' in x.get_name() or 'Torso' in x.get_name() or 'Cloth' in m.get_name() or 'Armor' in m.get_name()): print('MESH', LABEL, x.get_name(), m.get_name())",
])
MK = NL.join([
    "pc=[x for x in pawn.get_components_by_class(unreal.ActorComponent) if x.get_class().get_name().startswith('BPC_PlayerComponent')][0]",
    "import re",
    "ar = [pc.get_editor_property(n) for n in ('Player Armor',)][0]",
    "key = re.search(r'(ChestArmor\w*?)=', ar.export_text()).group(1)",
    "ar.set_editor_property(key, ID)",
    "for k2 in re.findall(r'(\w+Armor\w*|Backpack\w*|Mask\w*|Vest\w*)=\"\"', ar.export_text()):",
    "    ar.set_editor_property(k2, 'None')",
    "print('ARNACH', key, ar.export_text()[:400])",
    "print('apply', ID, pc.call_method('SERVER Apply Armor', args=(ar,)))",
])
TORSO = NL.join([
    "t = [x for x in pawn.get_components_by_class(unreal.SkinnedMeshComponent) if x.get_name() == 'Torso'][0]",
    "m = t.get_editor_property('skeletal_mesh_asset')",
    "print('TORSO', LABEL, m.get_name() if m else None)",
])
PROBE = NL.join([
    "t = [x for x in pawn.get_components_by_class(unreal.SkinnedMeshComponent) if x.get_name() == 'Torso'][0]",
    "b = [x for x in pawn.get_components_by_class(unreal.SkinnedMeshComponent) if x.get_name() == 'BodyMesh'][0]",
    "m = t.get_editor_property('skeletal_mesh_asset')",
    "mid = b.get_material(0)",
    "tex = None",
    "try: tex = mid.get_texture_parameter_value('AshMask_Body')",
    "except Exception as e: tex = 'ERR ' + str(e)[:40]",
    "cv = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in a.get_class().get_name()]",
    "ct = [x for x in cv[0].get_components_by_class(unreal.SkinnedMeshComponent) if x.get_name() == 'Torso'] if cv else []",
    "cm = ct[0].get_editor_property('skeletal_mesh_asset') if ct else None",
    "print('PROBE', LABEL, 'VORSCHAU-Torso=', cm.get_name() if cm else None, 'Torso=', m.get_name() if m else None, 'Maske=', tex.get_name() if hasattr(tex, 'get_name') else tex)",
])
modus = sys.argv[1]
st = [W(3), {"op": "taste", "key": "Tab"}, W(5)]
if modus == "a9":
    st += [py("MARK=True" + NL + "LABEL='nach 0 Ereignissen'" + NL + ZAEHLEN)]
    for i in range(10):
        st += [py(RUF), W(0.6)]
    st += [W(2), py("MARK=False" + NL + "LABEL='nach 10 Ereignissen'" + NL + ZAEHLEN)]
    st += SH("a9")
elif modus == "blip":
    g = sys.argv[2] if len(sys.argv) > 2 else "Ash_Cloth_Paladin_Body"
    st += [{"op": "geben", "id": g}, W(1.5), py("LABEL='vorher'" + NL + PROBE), py("ID='" + g + "'" + NL + NUTZE)]
    for i in range(int(sys.argv[3]) if len(sys.argv) > 3 else 40):
        st += [py("LABEL='t" + str(i) + "'" + NL + PROBE), W(0.03)]
    st += [W(2)] + SH("blip")
elif modus == "race":
    st += [py("ID='Ash_Cloth_Wool_Body'" + NL + MK), W(5), py("LABEL='B allein'" + NL + TORSO)]
    st += [py("ID='Ash_Cloth_Paladin_Body'" + NL + MK), W(0.05), py("ID='Ash_Cloth_Wool_Body'" + NL + MK), W(8), py("LABEL='nach A dann B (erwartet Wool)'" + NL + TORSO)]
elif modus == "dump":
    st += [py("LABEL='dump'" + NL + ARMOR)]
elif modus in ("a7", "a8"):
    paar = sys.argv[2:4] if len(sys.argv) >= 4 else ["Ash_Cloth_Wool_Body", "Ash_Cloth_Leather_Body"]
    for g in paar:
        st.append({"op": "geben", "id": g})
    st.append(W(1.5))
    st += [py("MARK=False" + NL + "LABEL='vor Anlegen'" + NL + ZAEHLEN)]
    if modus == "a7":
        st += [py("ID='" + paar[0] + "'" + NL + NUTZE), W(0.15), py("ID='" + paar[1] + "'" + NL + NUTZE), W(6)]
    else:
        st += [py("ID='" + paar[0] + "'" + NL + NUTZE), W(6)]
    st += SH(modus + "_inv")
    st += [py("MARK=False" + NL + "LABEL='danach'" + NL + ZAEHLEN + NL + ARMOR)]
    st += [{"op": "taste", "key": "Tab"}, W(2), {"op": "kam", "winkel": 0, "dist": 250, "dz": 0, "fov": 40, "bone": "spine_03"}, W(3)]
    st += SH(modus + "_welt")
    st += [{"op": "teile"}]
st.append({"op": "ende"})
json.dump({"schritte": st}, open(Q + "/plan_ed19.json", "w", encoding="utf-8"))
print(len(st), "Schritte")
