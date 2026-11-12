# ed32 (12.11.): Plan-Dateien Haar auf Entfernung. Aufruf: python Tools/ed32_plan.py spiel|lager <vor|nach>
#   spiel -> danach: bash Tools/ed19_play.sh 400   (Bilder H:/ASH/Saved/qa/hm/ed32_<p>_d300.png ... _d2000.png, Frame-Zeit im Log)
#   lager -> danach: bash Tools/hm_play.sh 400     (Bilder ed32_<p>_lager.png, ed32_<p>_lager4.png)
import json, sys
Q = "H:/ASH/Saved/qa/hm"
W = lambda s: {"op": "wait", "s": s}
modus, p = sys.argv[1], sys.argv[2]
ARG3 = sys.argv[3] if len(sys.argv) > 3 else None
BIAS = float(ARG3) if ARG3 not in (None, "wait", "desc", "bind") else None
ZEIT = ("import time\n"
        "d=[]\n"
        "def f(dt): d.append(dt)\n"
        "unreal._e32=(unreal.register_slate_post_tick_callback(f), d, f)\n")
ZEITENDE = ("h,d,f=unreal._e32\n"
            "unreal.unregister_slate_post_tick_callback(h)\n"
            "d=d[3:]\n"
            "print('FRAME ms avg=%.2f max=%.2f n=%d' % (1000*sum(d)/max(1,len(d)), 1000*max(d or [0]), len(d)))\n")
NL = chr(10)
ENTH = NL.join(["for c in pawn.get_components_by_class(unreal.SceneComponent):",
                "    if 'NODE_Add' in c.get_name(): (c.set_editor_property('owner_no_see', False), c.set_editor_property('render_in_main_pass', True))"])   # nur im Play-Abbild: Ansicht eines Mitspielers (Gesicht ist fuer den Besitzer ausgeblendet)
SPEICHER = NL.join(["for c in pawn.get_components_by_class(unreal.GroomComponent):",
                    "    g = list(c.get_editor_property('groom_groups_desc'))",
                    "    for i in range(len(g)):",
                    "        d = g[i]; d.set_editor_property('lod_bias', -7.0); g[i] = d",
                    "    c.set_editor_property('groom_groups_desc', g)",
                    "    c.set_binding_asset(c.get_editor_property('binding_asset'))"])   # Vorlage der Behebung nur im Speicher
if modus in ("spiel", "mem"):
    st = [W(3), {"op": "py", "code": "unreal.SystemLibrary.execute_console_command(w, 'stat unit')"}, {"op": "py", "code": ENTH}]
    if modus == "mem":
        st += [{"op": "py", "code": SPEICHER}, W(2)]
    for d in (300, 600, 1000, 2000):
        st += [{"op": "kam", "winkel": 0, "dist": d, "dz": 0, "fov": 90, "bone": "head"}, W(2.5), {"op": "shot", "name": f"ed32_{p}_d{d}"}, W(1.5)]
        if d == 300:
            st += [{"op": "py", "code": ZEIT}, W(3), {"op": "py", "code": ZEITENDE}]
    st += [{"op": "ende"}]
    json.dump({"schritte": st}, open(Q + "/plan_ed19.json", "w", encoding="utf-8"))
else:
    CH = "/Game/Ash/UI/Menus/WBP_AshCoop"
    BPS = ["/Game/Ash/UI/Menus/WBP_AshMainMenu", "/Game/Ash/UI/Menus/WBP_AshCoop", "/Game/Ash/UI/Menus/WBP_AshLager"]
    ST = {"op": "py", "code": "[unreal.SystemLibrary.execute_console_command(w, c_) for c_ in ('t.MaxFPS 0', 'r.VSync 0', 'stat none', 'stat unit')]"}
    MEM = NL.join(["pc_ = unreal.load_asset('/Game/Ash/Core/BP_LobbyPod').generated_class()",
                   "for a in unreal.GameplayStatics.get_all_actors_of_class(w, pc_):",
                   "    for c in a.get_components_by_class(unreal.GroomComponent):",
                   "        ga = c.get_editor_property('groom_asset')",
                   "        if ga is None: continue",
                   "        g = list(c.get_editor_property('groom_groups_desc'))",
                   "        for i in range(len(g)):",
                   "            d = g[i]; d.set_editor_property('lod_bias', %s); g[i] = d" % BIAS,
                   "        c.set_editor_property('groom_groups_desc', g)",
                   "        c.set_binding_asset(c.get_editor_property('binding_asset'))",
                   "        print('mem', a.get_name(), c.get_name(), ga.get_path_name())"])
    SHOT = lambda n: [W(1.5), {"op": "shot", "name": f"ed32_{p}_{n}"}, W(1)]
    GPU = lambda n: [{"op": "py", "code": "[unreal.SystemLibrary.execute_console_command(w, c_) for c_ in ('stat none', 'stat gpu')]"}, W(3), {"op": "shot", "name": f"ed32_{p}_gpu_{n}"}, W(1), {"op": "py", "code": "[unreal.SystemLibrary.execute_console_command(w, c_) for c_ in ('stat none', 'stat unit')]"}]
    MESS = lambda: [{"op": "py", "code": ZEIT}, W(3), {"op": "py", "code": ZEITENDE}]
    st = [W(3), {"op": "size", "v": "1920x1080"}, W(3), {"op": "main", "fn": "KoopAuf"}, W(3),
          {"op": "seite", "cls": CH, "fn": "HmSitzungStart", "args": ["Test World", 4, 1]}, W(8), ST] + SHOT("lager") + MESS() + GPU("lager")
    st += [{"op": "pods", "n": 4, "mh": True}, W(5)] + ([{"op": "py", "code": MEM}, W(3)] if BIAS is not None else ([W(3)] if ARG3 == "wait" else [])) + SHOT("lager4") + MESS() + GPU("lager4")
    for d in (300, 600, 1000, 2000):
        st += [{"op": "hals", "ziel": "lager", "pod": 0, "bone": "head", "dist": d, "dz": 0, "fov": 60, "winkel": 0}, W(2.5)] + SHOT(f"d{d}")
    json.dump({"bps": BPS, "karte_dirty_ok": True, "schritte": st + [{"op": "schalter", "v": False}, {"op": "ende"}]}, open(Q + "/plan.json", "w", encoding="utf-8"))
print("ok", modus, p)
