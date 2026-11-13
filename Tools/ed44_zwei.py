# ed37 (12.11.): Kopie von ed36_zwei.py fuer den Gast-Code zum Server (SERVERFigurCode): Host und Gast setzen verschiedene Codes in ihrem Fenster, Host muss den Gast-Code sehen. Urspruenglich ed35: Zwei-Spieler-Pruefung Aussehen in L_AshTests (Listen-Server-Fenster + Client-Fenster im Editor-Play, nichts speichern).
# Host-Spielfigur bekommt Code A, Gast-Spielfigur Code B (je lokal per FigurAnwenden, wie nach FigurLaden), beide Figuren werden einander gegenuebergestellt;
# Ausgabe: Zeilen "ED35-ZWEI ..." im Log, Bilder H:/ASH/Saved/qa/hm/ed35_<phase>_*.png. Phase steht in ed35_phase.txt. Aufruf: Tools/ed35_zwei.sh
import json
import subprocess
import unreal

TAG = "ED44-ZWEI"
QA = "H:/ASH/Saved/qa/hm"
import glob, os
LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
MAP = "/Game/Ash/World/Maps/L_AshTests"
PH = "zwei"
VIER = PH == "vier"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
unreal.BlueprintEditorLibrary.compile_blueprint(b)
if "ERROR" in str(b.get_editor_property("status")).upper():
    raise RuntimeError(f"{TAG}: AC_AshFigur kompiliert nicht")
ps = unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
ps.set_editor_property("PlayNumberOfClients", 5 if VIER else 2)
_cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
_dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if _dirty and not (_cur == MAP and all(MAP in d for d in _dirty)):
    ps.set_editor_property("PlayNumberOfClients", 1)
    raise RuntimeError(f"{TAG}: Karte ungespeichert {_dirty}, kein Laden, kein Play")
if _cur != MAP:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
TPC = unreal.load_class(None, "/Game/Ash/Core/ThirdPersonCharacter.ThirdPersonCharacter_C")
ACF = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur").generated_class()
LC = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C")
st = {"t": 0.0, "i": 0, "ts": 0.0, "fehler": []}


def welten():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False) if x.get_name().startswith("L_Ash")]
    host = gast = None
    for w in ws:
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        if pc is None:
            continue
        if pc.has_authority():
            host = w
        else:
            gast = w
    return host, gast


def prop(o, *namen):
    for n in namen:
        try:
            return o.get_editor_property(n)
        except Exception:  # noqa: BLE001
            pass
    return "?"


def pawns(w):
    return sorted(unreal.GameplayStatics.get_all_actors_of_class(w, TPC), key=lambda a: a.get_name())


def lokal(w):
    for p in pawns(w):
        if p.is_locally_controlled():
            return p
    return None


def nm(o):
    try:
        return o.get_name() if o is not None else "None"
    except Exception:  # noqa: BLE001
        return "?"


def look(ac):
    out = []
    for feld in ("Hair", "Beard", "Brows", "Lashes"):
        comp = prop(ac, feld)
        if comp == "?" or comp is None:
            out.append(f"{feld}=-"); continue
        try:
            gd = [round(float(d.get_editor_property("lod_bias")), 1) for d in comp.get_editor_property("groom_groups_desc")]
        except Exception:  # noqa: BLE001
            gd = "?"
        out.append(f"{feld}={nm(prop(comp,'groom_asset'))}/{nm(prop(comp,'binding_asset'))}/bias{gd}")
    out.append(f"Face={nm(prop(prop(ac,'Face'),'skeletal_mesh_asset'))}")
    return " ".join(out)


# Zaehler: jede Aenderung (Groom, Bindung) je Bauteil, erster Tick mit Groom, Ticks ohne Groom danach
TRACK = {}


def verfolgen(w, wname):
    for p in pawns(w):
        ac = p.get_component_by_class(ACF)
        if ac is None:
            continue
        for feld in ("Hair", "Beard", "Brows"):
            comp = prop(ac, feld)
            if comp == "?" or comp is None:
                continue
            key = (wname, p.get_name(), feld)
            cur = (nm(prop(comp, "groom_asset")), nm(prop(comp, "binding_asset")))
            t = TRACK.setdefault(key, {"last": None, "aend": 0, "erst": None, "ohne": 0, "log": []})
            if cur != t["last"]:
                t["aend"] += 1
                print(f"{TAG} HAARWECHSEL {key} -> {cur} bei {st['t']:.2f} s")
                t["log"].append((round(st["t"], 2), cur))
                t["last"] = cur
            if cur[0] != "None" and t["erst"] is None:
                t["erst"] = st["t"]
            if cur[0] == "None" and t["erst"] is not None:
                t["ohne"] += 1


def ms_ausgeben():
    d = st.get("ms", [])[5:]
    if d:
        print(f"{TAG} FRAME ms avg={1000*sum(d)/len(d):.2f} max={1000*max(d):.2f} n={len(d)} (beide Fenster, Editor-Tick) bei {st.get('mname')}")
    st["ms"] = []


def zaehler_ausgeben():
    for key, t in sorted(TRACK.items()):
        print(f"{TAG} ZAEHLER {key} aenderungen={t['aend']} ohne_groom_nach_erstem={t['ohne']} verlauf={t['log']}")


def _pos(p):
    l = p.get_actor_location()
    r = p.get_actor_rotation()
    cm = unreal.GameplayStatics.get_player_camera_manager(p.get_world(), 0)
    c = cm.get_camera_location()
    cr = cm.get_camera_rotation()
    return f"({l.x:.0f},{l.y:.0f},{l.z:.0f}) yaw={r.yaw:.0f} kam=({c.x:.0f},{c.y:.0f},{c.z:.0f}) kyaw={cr.yaw:.0f} kpitch={cr.pitch:.0f}"


def info(label, w, wname):
    for p in pawns(w):
        ac = p.get_component_by_class(ACF)
        print(f"{TAG} {label} {wname} {p.get_name()} lokal={p.is_locally_controlled()} pos={_pos(p)} auth={p.has_authority()} geladen={prop(ac,'FigurGeladen') if ac else '-'} tick={ac.is_component_tick_enabled() if ac else '-'} code={list(ac.get_editor_property('AshFigurCode')) if ac else 'kein AC'} {look(ac) if ac else ''}")


def warn():
    try:
        with open(LOG, encoding="utf-8", errors="ignore") as h:
            return sum(1 for z in h if "index -1 from array" in z)
    except OSError:
        return -1


def schuss(name, titel):
    ziel = f"{QA}/{name}.png"
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", ziel, titel],
                     stdout=open(f"{QA}/{name}.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000)
    print(f"{TAG} Bild {name} ({titel}) -> {ziel}")


def lc_da(w):
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return pc.get_component_by_class(LC) is not None


CODE_A = [0, 0, 2, 4, 1, 4, 0, 3]
CODE_B = [0, 3, 5, 1, 0, 1, 3, 6]
CODE_C = [0, 2, 1, 3, 2, 5, 1, 4]
PLAN_ZWEI = [
    ("stat_aus", None),
    ("warte", 10),
    ("setzen", ("host", CODE_A)), ("warte", 3),
    ("setzen", ("gast", CODE_B)), ("warte", 4),
    ("flags", None),
    ("vorn", 200), ("warte", 4),
    ("bild", ("ed44_host_sieht_gast_2m_vorn", "Server 0")), ("warte", 3),
    ("bild", ("ed44_gast_sieht_host_2m_vorn", "Client 1")), ("warte", 3),
    ("vorn", 1000), ("warte", 4),
    ("bild", ("ed44_host_sieht_gast_10m_vorn", "Server 0")), ("warte", 3),
    ("bild", ("ed44_gast_sieht_host_10m_vorn", "Client 1")), ("warte", 3),
    ("ende", 0),
]
PLAN_VIER = [
    ("stat_aus", None),
    ("warte", 12),
    ("info", "start"),
    ("info_kein_code", None),
    ("gpu", (3000, "30m_vier")), ("warte", 5), ("bild", ("ed35_gpu_30m_vier", "Server 0")), ("warte", 2), ("messen_aus", None),
    ("gpu", (3000, "30m_weg")), ("wegsehen", None), ("warte", 5), ("bild", ("ed35_gpu_30m_weg", "Server 0")), ("warte", 2), ("messen_aus", None),
    ("gpu", (6000, "60m_vier")), ("warte", 5), ("bild", ("ed35_gpu_60m_vier", "Server 0")), ("warte", 2), ("messen_aus", None),
    ("gpu", (6000, "60m_weg")), ("wegsehen", None), ("warte", 5), ("bild", ("ed35_gpu_60m_weg", "Server 0")), ("warte", 2), ("messen_aus", None),
    ("stat_aus", None),
    ("info", "ende"),
    ("ende", 0),
]
PLAN = PLAN_VIER if VIER else PLAN_ZWEI


def fremde(host):
    return [pw for pw in pawns(host) if not pw.is_locally_controlled() and pw.get_controller() is not None]


def _dist_stellen(host, gast, d):
    import math
    h_ = lokal(host)
    fs = [pw.get_actor_location() for pw in fremde(host)]
    q = unreal.Vector(sum(v.x for v in fs) / len(fs), sum(v.y for v in fs) / len(fs), fs[0].z)
    hp = h_.get_actor_location()
    dd = math.hypot(q.x - hp.x, q.y - hp.y) or 1.0
    ux, uy = (q.x - hp.x) / dd, (q.y - hp.y) / dd
    h_.set_actor_location(unreal.Vector(q.x - ux * d, q.y - uy * d, hp.z), False, True)
    yaw = math.degrees(math.atan2(uy, ux))
    unreal.GameplayStatics.get_player_controller(host, 0).set_control_rotation(unreal.Rotator(0, 0, yaw))
    if gast is not None and not VIER:
        unreal.GameplayStatics.get_player_controller(gast, 0).set_control_rotation(unreal.Rotator(0, 0, yaw + 180))
    print(f"{TAG} Host {d:.0f} cm von {len(fs)} fremden Figuren (Schwerpunkt), Blick yaw={yaw:.0f}")


def schritt(host, gast, op, arg):
    if op == "warte":
        return st["t"] - st["ts"] >= arg
    if op == "info":
        info(arg, host, "HOST"); info(arg, gast, "GAST")
        print(f"{TAG} Warnungen index -1 gesamt: {warn()}")
        return True
    if op == "setzen":
        wer, code = arg
        w = host if wer == "host" else gast
        ac = lokal(w).get_component_by_class(ACF)
        ac.call_method("FigurAnwenden", args=(code,))
        unreal.SystemLibrary.set_timer(ac, "FigurSpeichern", 0.3, False)
        print(f"{TAG} {wer.upper()}-Fenster: eigene Figur FigurAnwenden {code}, FigurSpeichern im Spielablauf des Fensters (Timer)")
        return True
    if op == "laden_test":
        ac = lokal(gast).get_component_by_class(ACF)
        ac.call_method("FigurAnwenden", args=(CODE_C,))
        unreal.SystemLibrary.set_timer(ac, "FigurLaden", 0.3, False)
        print(f"{TAG} GAST-Fenster: lokal erst {CODE_C} (nur Speicher), dann FigurLaden im Spielablauf (liest die Spielstand-Datei, sendet an den Server)")
        return True
    if op == "pruefe_fremd":
        wsicht, label, erw = arg
        w = host if wsicht == "HOST" else gast
        fs = [pw for pw in pawns(w) if not pw.is_locally_controlled()]
        codes = [[int(x) for x in pw.get_component_by_class(ACF).get_editor_property("AshFigurCode")] for pw in fs]
        ok = bool(codes) and all(c == erw for c in codes)
        print(f"{TAG} PRUEFUNG {label}: {wsicht} sieht fremde Figur(en) mit Code {codes}, erwartet {erw} -> {'OK' if ok else 'FALSCH'}")
        if not ok:
            st["fehler"].append(f"{label}: {codes} statt {erw}")
        return True
    if op == "vorn":
        import math
        gp = fremde(host)[0]
        h_ = lokal(host)
        f = gp.get_actor_forward_vector()
        loc = gp.get_actor_location()
        h_.set_actor_location(unreal.Vector(loc.x + f.x * arg, loc.y + f.y * arg, h_.get_actor_location().z), False, True)
        yaw = math.degrees(math.atan2(f.y, f.x)) + 180
        unreal.GameplayStatics.get_player_controller(host, 0).set_control_rotation(unreal.Rotator(0, 0, yaw))
        print(f"{TAG} Host steht {arg} cm VOR dem Gast (Gast-Blickrichtung {f.x:.2f},{f.y:.2f}), Host blickt zurueck yaw={yaw:.0f}")
        return True
    if op == "flags":
        for wn, w in (("HOST", host), ("GAST", gast)):
            for pw in pawns(w):
                ac = pw.get_component_by_class(ACF)
                if ac is None:
                    continue
                art = "EIGEN" if pw.is_locally_controlled() else "FREMD"
                out = []
                for f_ in ("Face", "Hair", "Beard", "Brows", "Lashes"):
                    c = prop(ac, f_)
                    if c == "?" or c is None:
                        out.append(f"{f_}=-"); continue
                    out.append(f"{f_}[main={prop(c,'render_in_main_pass')} onosee={prop(c,'owner_no_see')} oonly={prop(c,'only_owner_see')} vis={prop(c,'visible')} hig={prop(c,'hidden_in_game')}]")
                fv = prop(pw, "FirstPersonView", "first_person_view")
                fc = prop(pw, "FaceComponent", "face_component")
                fcf = f"TPC.FaceComponent same_as_AC.Face={fc == prop(ac,'Face')} main={prop(fc,'render_in_main_pass') if fc not in ('?', None) else '-'} onosee={prop(fc,'owner_no_see') if fc not in ('?', None) else '-'}"
                print(f"{TAG} FPV fenster={wn} {art} {pw.get_name()} FirstPersonView={fv} {fcf}")
                print(f"{TAG} FLAGS fenster={wn} {art} {pw.get_name()} " + " ".join(out))
        return True
    if op == "lc":
        print(f"{TAG} Lobby-Komponente am Controller: HOST={lc_da(host)} GAST={lc_da(gast)}")
        return True
    if op == "info_kein_code":
        for pw in pawns(host):
            if not pw.is_locally_controlled() and pw.get_controller() is not None:
                ac = pw.get_component_by_class(ACF)
                print(f"{TAG} Host sieht Gast-Figur: Code-Laenge={len(list(ac.get_editor_property('AshFigurCode')))} (0 = Server kennt keinen Code)")
        return True
    if op == "stellen":
        _dist_stellen(host, gast, arg); return True
    if op == "bild":
        schuss(arg[0], arg[1]); return True
    if op == "langhaar":
        ac = lokal(host).get_component_by_class(ACF)
        ac.call_method("FigurAnwenden", ([0, 0, arg, 0, 0, 0, 0, 0],))
        print(f"{TAG} Host-eigene Figur: FigurAnwenden Haar-Index {arg} (nur eigene Figur, kein Gast-Code)")
        return True
    if op == "langhaar_lesen":
        ac = lokal(host).get_component_by_class(ACF)
        comp = prop(ac, "Hair")
        gd = list(comp.get_editor_property("groom_groups_desc"))
        std = unreal.HairGroupDesc()
        abw = []
        for k_, d_ in enumerate(gd):
            for f_ in ("hair_width", "hair_root_scale", "hair_tip_scale", "hair_length_scale", "hair_shadow_density", "hair_raytracing_radius_scale", "hair_width_override", "hair_root_scale_override", "hair_tip_scale_override", "hair_length_scale_override", "hair_shadow_density_override", "hair_raytracing_radius_scale_override", "use_hair_raytracing_geometry_override", "use_stable_rasterization_override", "scatter_scene_lighting_override"):
                if d_.get_editor_property(f_) != std.get_editor_property(f_):
                    abw.append(f"g{k_}.{f_}={d_.get_editor_property(f_)}")
        print(f"{TAG} {arg} Haar: {nm(prop(comp,'groom_asset'))} Gruppen={len(gd)} bias={[round(float(d_.get_editor_property('lod_bias')),1) for d_ in gd]} Abweichung_vom_Standardwert={abw or 'keine'} binding={nm(prop(comp,'binding_asset'))}")
        return True
    if op == "zaehler":
        ms_ausgeben(); zaehler_ausgeben(); return True
    if op == "extras":
        vor = {x.get_name() for x in pawns(host)}
        pc = unreal.GameplayStatics.get_player_controller(host, 0)
        for n in range(arg + 1):
            unreal.SystemLibrary.execute_console_command(host, "summon ThirdPersonCharacter_C", pc)
        neu = [x for x in pawns(host) if x.get_name() not in vor]
        gp = fremde(host)[0].get_actor_location()
        for n, a in enumerate(neu):
            a.set_actor_location(unreal.Vector(gp.x + 120 * (n + 1), gp.y + 90 * (n % 2), gp.z), False, True)
        st["extras"] = neu
        print(f"{TAG} {len(neu)} Zusatzfiguren (ThirdPersonCharacter ohne Controller, per summon) neben dem Gast: {[x.get_name() for x in neu]}")
        return True
    if op == "gpu":
        d, name = arg
        ms_ausgeben()
        _dist_stellen(host, gast, d)
        w = host
        for c_ in ("t.MaxFPS 0", "r.VSync 0", "stat none", "stat unit"):
            unreal.SystemLibrary.execute_console_command(w, c_)
        st["ms"] = []
        st["messen"] = True
        st["mname"] = name
        print(f"{TAG} GPU {name}: stat unit an (stat gpu liefert im Mehrfenster-Play nur Nullen)")
        return True
    if op == "wegsehen":
        pc = unreal.GameplayStatics.get_player_controller(host, 0)
        r = pc.get_control_rotation()
        pc.set_control_rotation(unreal.Rotator(0, 0, r.yaw + 180))
        print(f"{TAG} Host sieht weg (keine Figur im Bild)")
        return True
    if op == "stat_aus":
        unreal.SystemLibrary.execute_console_command(host, "stat none", unreal.GameplayStatics.get_player_controller(host, 0))
        return True
    if op == "messen_aus":
        ms_ausgeben(); st["messen"] = False
        return True
    if op == "ende":
        st["ende"] = True; return True
    raise RuntimeError(op)


def tick(dt):
    try:
        innen(dt)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: Fehler im Pruef-Tick: {e.__class__.__name__}: {e}")
        ps.set_editor_property("PlayNumberOfClients", 1)
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def innen(dt):
    st["t"] += dt
    if st.get("messen"):
        st.setdefault("ms", []).append(dt)
    if st.get("fertig"):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            ps.set_editor_property("PlayNumberOfClients", 1)
            print(f"{TAG} PlayNumberOfClients zurueck auf 1")
        return
    host, gast = welten()
    if host is not None and gast is not None:
        verfolgen(host, "HOST"); verfolgen(gast, "GAST")
    if not st.get("bereit"):
        if host is None or gast is None or lokal(host) is None or lokal(gast) is None:
            if st["t"] > 120:
                raise RuntimeError("keine zwei Spielfiguren nach 120 s")
            return
        st["bereit"], st["ts"] = True, st["t"]
        print(f"{TAG} beide Fenster bereit nach {st['t']:.1f} s")
    if st.get("ende"):
        print(f"{TAG} " + ("PASSED" if not st["fehler"] else "FAILED: " + " | ".join(st["fehler"])))
        st["fertig"] = True
        les.editor_request_end_play()
        return
    op, arg = PLAN[st["i"]]
    if schritt(host, gast, op, arg):
        st["i"] += 1
        st["ts"] = st["t"]


subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
                  "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point(5, 5)"],
                 creationflags=0x08000000)
h = unreal.register_slate_post_tick_callback(tick)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 0}}))
print(f"{TAG} StartPIE floating: {str(r.error) or 'ok'}")
print(f"{TAG} gestartet")
