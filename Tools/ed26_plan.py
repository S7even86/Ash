# erzeugt H:/ASH/Saved/qa/hm/plan_ed19.json fuer ed26 (Fuesse + Haare in der Inventar-Vorschau). Aufruf: python Tools/ed26_plan.py basis|haar
# Danach: bash Tools/ed19_play.sh 300   (Bilder: H:/ASH/Saved/qa/hm/ed26_*.png)
import json, sys
Q = "H:/ASH/Saved/qa/hm"
NL = chr(10)
W = lambda s: {"op": "wait", "s": s}
SH = lambda n: [W(1.5), {"op": "shot", "name": "ed26_" + n}, W(1.0)]
modus = sys.argv[1]
st = [W(3), {"op": "taste", "key": "Tab"}, W(6)]
if modus == "basis":
    st += [{"op": "groom", "alle": True, "nur": "CharacterView"}, {"op": "akteur", "wort": "CharacterView"}] + SH("basis_inv")

WATCH = NL.join([
    "import time",
    "A=[x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in x.get_class().get_name()][0]",
    "sc=A.get_component_by_class(unreal.SceneCaptureComponent2D)",
    "rt=sc.get_editor_property('texture_target')",
    "S={'n':0,'prev':None,'min':10**9,'max':0,'t0':time.time(),'pg':None,'low':0}",
    "def haar():",
    "    c=0",
    "    for y in range(30,100,8):",
    "        for x in range(440,700,8):",
    "            p=unreal.RenderingLibrary.read_render_target_pixel(w, rt, x, y)",
    "            if p.r+p.g+p.b>0.02: c+=1",
    "    return c",
    "def tk(dt):",
    "    S['n']+=1",
    "    try:",
    "        g=tuple((c.get_name(), c.get_editor_property('groom_asset').get_name() if c.get_editor_property('groom_asset') else None, c.get_editor_property('binding_asset').get_name() if c.get_editor_property('binding_asset') else None) for c in A.get_components_by_class(unreal.GroomComponent))",
    "        c=haar()",
    "    except Exception as e:",
    "        print('tk FEHLER', str(e)[:80]); return",
    "    S['min']=min(S['min'],c); S['max']=max(S['max'],c)",
    "    if S['prev'] is None or abs(c-S['prev'])>8 or g!=S['pg']:",
    "        print('frame', S['n'], 't=%.2f'%(time.time()-S['t0']), 'haarpixel', c, 'groom', g if g!=S['pg'] else '=')",
    "    if c<100 and not S.get('exp'):",
    "        S['exp']=1; unreal.RenderingLibrary.export_render_target(w, rt, 'H:/ASH/Saved/qa/hm', 'ed26_dip.hdr'); print('dip exportiert', c)",
    "    if S['n']==10:",
    "        unreal.RenderingLibrary.export_render_target(w, rt, 'H:/ASH/Saved/qa/hm', 'ed26_norm.hdr')",
    "    S['prev']=c; S['pg']=g",
    "    if S['n']%50==0: print('puls', S['n'], 'min', S['min'], 'max', S['max'])",
    "S['h']=unreal.register_slate_post_tick_callback(tk)",
    "import builtins; builtins.ED26S=S",
])
STOP = "import builtins; S=builtins.ED26S; unreal.unregister_slate_post_tick_callback(S['h']); print('stop frames', S['n'], 'min', S['min'], 'max', S['max'])"
GEB = lambda i: {"op": "geben", "id": i}
if modus == "haar":
    st += [{"op": "py", "code": WATCH}, W(2), GEB("Ash_Cloth_Linen_Body"), W(3), GEB("Ash_Cloth_Linen_Legs"), W(3), GEB("Ash_Cloth_Linen_Feet"), W(3), GEB("Ash_Cloth_Wool_Head"), W(3), {"op": "py", "code": STOP}, W(1)]

def CALL(code):
    return {"op": "py", "code": "import builtins; print('>>> '+%r)" % code[:60] + NL + "A=[x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in x.get_class().get_name()][0]" + NL + "H=[c for c in A.get_components_by_class(unreal.GroomComponent)][0]" + NL + code}
if modus == "teil":
    st += [{"op": "py", "code": WATCH}, W(2),
           CALL("print(A.call_method('GroomMaterialAusFigur'))"), W(3),
           CALL("print(A.call_method('GroomLodFrei'))"), W(3),
           CALL("H.set_binding_asset(H.get_editor_property('binding_asset'))"), W(3),
           CALL("H.set_groom_asset(H.get_editor_property('groom_asset'))"), W(3),
           {"op": "py", "code": STOP}, W(1)]

if modus == "desc":
    st += [CALL("A.get_components_by_class(unreal.GroomComponent)"),
           {"op": "py", "code": NL.join([
        "A=[x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in x.get_class().get_name()][0]",
        "for c in A.get_components_by_class(unreal.GroomComponent):",
        "    d=c.get_editor_property('groom_groups_desc')",
        "    print('desc', c.get_name(), len(d), [x.export_text()[:600] for x in d])",
        "for c in unreal.GameplayStatics.get_player_pawn(w,0).get_components_by_class(unreal.GroomComponent):",
        "    d=c.get_editor_property('groom_groups_desc')",
        "    print('fig', c.get_name(), len(d), [x.export_text()[:300] for x in d])",
    ])}, W(1)]

# Fuesse: python Tools/ed26_plan.py fuss <keine|Ash_Cloth_Linen_Feet|Ash_Cloth_Leather_Feet|...> [Name]
NUTZE = NL.join([
    "import re",
    "ids=[(i, re.search(r'ID_\w+=\"([^\"]+)\"', x.export_text())) for i, x in enumerate(c.get_editor_property('Inventory'))]",
    "i=[k for k, m in ids if m and m.group(1)==ID]",
    "print('use', ID, i, c.call_method('SERVER Use Item', args=(i[0], c)) if i else 'NICHT IM INVENTAR')",
])
GETC = "c=[x for x in pawn.get_controller().get_components_by_class(unreal.ActorComponent) if x.get_class().get_name().startswith('BPC_PlayerInventory')][0]" + NL
ABLEGEN = NL.join([
    "pc=[x for x in pawn.get_components_by_class(unreal.ActorComponent) if x.get_class().get_name().startswith('BPC_PlayerComponent')][0]",
    "a=unreal.get_default_object(unreal.load_class(None, '/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C')).get_editor_property('PlayerData').get_editor_property('armor')",
    "print('ab', pc.call_method('SERVER Apply Armor', args=(a,)))",
    "for fn in ('Call OnInventoryUpdated', 'CallOnInventoryUpdated'):",
    "    try:",
    "        print('ev', fn, c.call_method(fn)); break",
    "    except Exception as e:",
    "        print('evfail', fn, str(e)[:80])",
])
if modus == "fuss":
    gid = sys.argv[2]
    nm = sys.argv[3] if len(sys.argv) > 3 else gid.replace("Ash_Cloth_", "")
    KAM = lambda w_, b="foot_r", d=230, dz=5, f=30: {"op": "kam", "winkel": w_, "dist": d, "dz": dz, "fov": f, "bone": b}
    CON = {"op": "py", "code": NL.join(["for k in ('grass.Enable 0', 'foliage.DensityScale 0', 'grass.DensityScale 0', 'r.MotionBlurQuality 0', 'r.DepthOfFieldQuality 0'):", "    unreal.SystemLibrary.execute_console_command(w, k)", "print('pos', pawn.get_actor_location())"])}
    st = [W(3), CON, W(1)]
    if gid != "keine":
        st += [{"op": "geben", "id": gid}, W(1.5), {"op": "py", "code": GETC + "ID='%s'" % gid + NL + NUTZE}, W(3)]
    st += [KAM(90), W(2)] + SH(nm + "_a_stand_seite") + [KAM(0), W(1.5)] + SH(nm + "_b_stand_vorn") + [KAM(270, "foot_l"), W(1.5)] + SH(nm + "_c_stand_links")
    st += [KAM(90), {"op": "bewegung", "vor": 0.45}, W(2.5)] + SH(nm + "_d_gehen1") + SH(nm + "_d_gehen2")
    st += [{"op": "bewegung", "vor": 1.0}, W(2.5)] + SH(nm + "_e_laufen1") + SH(nm + "_e_laufen2") + [{"op": "stopp"}, W(1.5)]
    st += [KAM(0), {"op": "kamweg"}, W(1)]
    if gid != "keine":
        st += [{"op": "py", "code": GETC + ABLEGEN}, W(3), KAM(90), W(2)] + SH(nm + "_f_ausgezogen_seite") + [KAM(0), W(1.5)] + SH(nm + "_g_ausgezogen_vorn") + [{"op": "kamweg"}]
    st += [W(1), {"op": "taste", "key": "Tab"}, W(5)] + SH(nm + "_h_inventar") + [{"op": "taste", "key": "Tab"}, W(2)]

# Hang/Treppe: python Tools/ed26_plan.py hang <rampe|treppe> <keine|ID>
if modus == "hang":
    art, gid = sys.argv[2], sys.argv[3]
    nm = art + "_" + gid.replace("Ash_Cloth_", "")
    SPAWN = NL.join([
        "import math",
        "f=pawn.get_actor_forward_vector(); yaw=pawn.get_actor_rotation().yaw; p0=pawn.get_actor_location(); gz=p0.z-92",
        "xs=sorted(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor), key=lambda a: a.get_name())",
        "def cube(i, x, y, z, sx, sy, sz, pitch=0.0):",
        "    a=xs[i]; a.get_editor_property('static_mesh_component').set_mobility(unreal.ComponentMobility.MOVABLE)",
        "    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))",
        "    a.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(0, pitch, yaw), False, True)",
    ])
    if art == "rampe":
        SPAWN += NL + NL.join([
            "ang=math.radians(18); L=900",
            "d=120+L/2*math.cos(ang)",
            "cube(0, p0.x+f.x*d, p0.y+f.y*d, gz+L/2*math.sin(ang)-10, L/100.0, 4.0, 0.2, 18.0)",
            "for i in (1, 2, 3): cube(i, 0, 0, -5000, 1, 1, 1)",
            "print('rampe gebaut', yaw)",
        ])
    else:
        SPAWN += NL + NL.join([
            "for i in range(4):",
            "    d=150+45*i+22",
            "    h=15*(i+1)",
            "    cube(i, p0.x+f.x*d, p0.y+f.y*d, gz+h/2, 0.45, 4.0, h/100.0, 0.0)",
            "print('treppe gebaut', yaw)",
        ])
    CON0 = {"op": "py", "code": NL.join(["for k in ('grass.Enable 0', 'foliage.DensityScale 0', 'grass.DensityScale 0', 'r.MotionBlurQuality 0', 'r.DepthOfFieldQuality 0'):", "    unreal.SystemLibrary.execute_console_command(w, k)"])}
    KAM2 = lambda w_, b="foot_r", d=260, dz=20, f=40: {"op": "kam", "winkel": w_, "dist": d, "dz": dz, "fov": f, "bone": b}
    st = [W(3), CON0, W(1)]
    if gid != "keine":
        st += [{"op": "geben", "id": gid}, W(1.5), {"op": "py", "code": GETC + "ID='%s'" % gid + NL + NUTZE}, W(3)]
    st += [{"op": "py", "code": SPAWN}, W(1), KAM2(90), {"op": "bewegung", "vor": 0.45}]
    for i in range(1, 7):
        st += [W(0.55), {"op": "shot", "name": "ed26_" + nm + "_gehen%d" % i}]
    st += [{"op": "stopp"}, W(1.5), {"op": "shot", "name": "ed26_" + nm + "_steht_oben"}, W(1.5)]

if modus == "sma":
    st += [{"op": "py", "code": NL.join([
        "xs=unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)",
        "print('n', len(xs))",
        "for a in xs[:40]:",
        "    c=a.get_editor_property('static_mesh_component'); m=c.get_editor_property('static_mesh')",
        "    print('sma', a.get_name(), m.get_name() if m else None, a.get_actor_location(), a.get_actor_scale3d(), c.get_editor_property('mobility'))",
    ])}, W(1)]

if modus == "inv":
    def NZ(g):
        return {"op": "py", "code": GETC + "ID='%s'" % g + NL + NUTZE}
    st += [{"op": "geben", "id": "Ash_Cloth_Linen_Feet"}, {"op": "geben", "id": "Ash_Cloth_Leather_Feet"}, {"op": "geben", "id": "Ash_Cloth_Linen_Legs"}, W(2),
           NZ("Ash_Cloth_Linen_Legs"), W(2.5), NZ("Ash_Cloth_Linen_Feet"), W(3)] + SH("inv_a_linen")
    st += [NZ("Ash_Cloth_Leather_Feet"), W(3)] + SH("inv_b_leder_wechsel")
    st += [{"op": "py", "code": GETC + ABLEGEN}, W(3)] + SH("inv_c_ausgezogen")
    st += [NZ("Ash_Cloth_Leather_Feet"), W(3)] + SH("inv_d_leder_neu")

if modus == "inv2":
    def NZ(g):
        return {"op": "py", "code": GETC + "ID='%s'" % g + NL + NUTZE}
    ABL1 = NL.join(ABLEGEN.split(NL)[:3])
    EVT = GETC + NL.join(ABLEGEN.split(NL)[3:])
    st += [{"op": "geben", "id": "Ash_Cloth_Linen_Feet"}, W(2), NZ("Ash_Cloth_Linen_Feet"), W(3)] + SH("inv2_a_linen")
    st += [{"op": "py", "code": GETC + ABL1}, W(3)] + SH("inv2_b_nach_ausziehen_ohne_ereignis")
    st += [{"op": "py", "code": EVT}, W(3)] + SH("inv2_c_nach_ereignis")
if modus == "rt":
    st += [{"op": "py", "code": NL.join([
        "a=[x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in x.get_class().get_name()][0]",
        "sc=a.get_component_by_class(unreal.SceneCaptureComponent2D)",
        "rt=sc.get_editor_property('texture_target')",
        "print('rt', rt.get_name(), rt.size_x, rt.size_y)",
        "unreal.RenderingLibrary.export_render_target(w, rt, 'H:/ASH/Saved/qa/hm', 'ed26_rt.hdr')",
    ])}, W(2)]
st.append({"op": "ende"})
json.dump({"schritte": st}, open(Q + "/plan_ed19.json", "w", encoding="utf-8"))
print(len(st), "Schritte")
