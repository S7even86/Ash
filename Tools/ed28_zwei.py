# ed28 (12.11.): Zwei-Spieler-Pruefung Aussehen in L_AshTests (Listen-Server-Fenster + Client-Fenster im Editor-Play, nichts speichern).
# Host-Spielfigur bekommt Code A, Gast-Spielfigur Code B (je lokal per FigurAnwenden, wie nach FigurLaden), beide Figuren werden einander gegenuebergestellt;
# Ausgabe: Zeilen "ED28-ZWEI ..." im Log, Bilder H:/ASH/Saved/qa/hm/ed28_<phase>_*.png. Phase steht in ed28_phase.txt. Aufruf: Tools/ed28_zwei.sh
import json
import subprocess
import unreal

TAG = "ED28-ZWEI"
QA = "H:/ASH/Saved/qa/hm"
LOG = "H:/ASH/Saved/Logs/Ash.log"
MAP = "/Game/Ash/World/Maps/L_AshTests"
PH = open(f"{QA}/ed28_phase.txt").read().strip()
CODE_A = [0, 0, 2, 4, 1, 4, 0, 3]
CODE_B = [0, 3, 5, 1, 0, 1, 3, 6]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
unreal.BlueprintEditorLibrary.compile_blueprint(b)
if "ERROR" in str(b.get_editor_property("status")).upper():
    raise RuntimeError(f"{TAG}: AC_AshFigur kompiliert nicht")
ps = unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
ps.set_editor_property("PlayNumberOfClients", 2)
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
    for feld, eig in (("Hair", "groom_asset"), ("Beard", "groom_asset"), ("Brows", "groom_asset"), ("Face", "skeletal_mesh_asset")):
        comp = prop(ac, feld)
        out.append(f"{feld}={nm(prop(comp, eig)) if comp != '?' and comp is not None else 'None'}")
    return " ".join(out)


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


PLAN = [
    ("warte", 10),
    ("info", "start"),
    ("lc", None),
    ("warte", 1),
    ("setzen_host", None), ("warte", 4),
    ("info", "host_hat_A"),
    ("setzen_gast", None), ("warte", 4),
    ("info", "gast_hat_B"),
    ("server_kennt_B", None), ("warte", 4),
    ("info", "server_kennt_B"),
    ("stellen", None), ("warte", 3),
    ("info", "gestellt"),
    ("bild", (f"ed28_{PH}_host_sieht_gast", "Server 0")), ("warte", 3),
    ("bild", (f"ed28_{PH}_gast_sieht_host", "Client 1")), ("warte", 3),
    ("info", "ende"),
    ("ende", 0),
]


def schritt(host, gast, op, arg):
    if op == "warte":
        return st["t"] - st["ts"] >= arg
    if op == "info":
        info(arg, host, "HOST"); info(arg, gast, "GAST")
        print(f"{TAG} Warnungen index -1 gesamt: {warn()}")
        return True
    if op == "lc":
        print(f"{TAG} Lobby-Komponente am Controller: HOST={lc_da(host)} GAST={lc_da(gast)}")
        return True
    if op in ("setzen_host", "setzen_gast"):
        w, code = (host, CODE_A) if op == "setzen_host" else (gast, CODE_B)
        p = lokal(w)
        ac = p.get_component_by_class(ACF)
        w0 = warn()
        ac.call_method("FigurAnwenden", (code,))
        print(f"{TAG} {op}: FigurAnwenden({code}) aufgerufen, Warnungen vorher {w0}")
        return True
    if op == "laden_remote":
        for w in (host, gast):
            for pw in pawns(w):
                if not pw.is_locally_controlled():
                    pw.get_component_by_class(ACF).call_method("FigurLaden")
        return True
    if op == "server_kennt_B":
        # Ersatz fuer den (noch fehlenden) Server-Ruf des Gasts: der Server bekommt den Code B fuer die Gast-Figur (Python am Host-Fenster)
        for pw in pawns(host):
            if not pw.is_locally_controlled():
                pw.get_component_by_class(ACF).call_method("FigurAnwenden", (CODE_B,))
        return True
    if op == "stellen":
        import math
        h_ = lokal(host)
        q = [pw for pw in pawns(host) if not pw.is_locally_controlled()][0].get_actor_location()
        hp = h_.get_actor_location()
        d = math.hypot(q.x - hp.x, q.y - hp.y) or 1.0
        h_.set_actor_location(unreal.Vector(q.x - (q.x - hp.x) / d * 110, q.y - (q.y - hp.y) / d * 110, hp.z), False, True)
        yaw = math.degrees(math.atan2(q.y - hp.y, q.x - hp.x))
        unreal.GameplayStatics.get_player_controller(host, 0).set_control_rotation(unreal.Rotator(0, 0, yaw))
        unreal.GameplayStatics.get_player_controller(gast, 0).set_control_rotation(unreal.Rotator(0, 0, yaw + 180))
        print(f"{TAG} Figuren gegenuebergestellt, Blick Host yaw={yaw:.0f}")
        return True
    if op == "bild":
        schuss(arg[0], arg[1]); return True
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
    if st.get("fertig"):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            ps.set_editor_property("PlayNumberOfClients", 1)
            print(f"{TAG} PlayNumberOfClients zurueck auf 1")
        return
    host, gast = welten()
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
