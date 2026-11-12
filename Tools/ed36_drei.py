# ed36 (12.11.): Kopie von ed29_drei.py mit neuen Faellen (zwei Codes in 0,3 s kommen bei allen an; zwei Plaetze mit gleicher UID) und angepasster A2-Pruefung (zu schneller Code wird nachgesendet statt verworfen).
# Urspruenglich ed29 (12.11.): Drei-Spieler-Pruefung Lager (Listen-Server + 2 Gaeste im Editor-Play, Karte L_AshLobby, nichts speichern; Codes nur im Speicher).
# Prueft A1 (Mitspieler-Codes gleichzeitig + Vormerkung), A2 (Server verwirft), A4 (freigegebener Platz zeigt Standard), A10 (beide Gaeste gehen),
# A15 (Datei neu schreiben + FigurAktualisieren). Ausgabe: Zeilen ED29-DREI im Log, Bilder H:/ASH/Saved/qa/hm/ed29_*.png. Aufruf: Tools/ed29_drei.sh
import json
import subprocess
import unreal

TAG = "ED36-DREI"
QA = "H:/ASH/Saved/qa/hm"
MAP = "/Game/Ash/World/Maps/L_AshLobby"
CODE_A = [0, 0, 2, 4, 1, 4, 0, 3]
CODE_B = [0, 3, 5, 1, 0, 1, 3, 6]
CODE_C = [1, 2, 3, 4, 5, 6, 7, 8]
CODE_A2 = [0, 2, 1, 3, 2, 5, 1, 4]
CODE_A3 = [0, 1, 4, 2, 3, 0, 5, 2]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
for p in ("/Game/Ash/Core/BP_LobbyPod", "/Game/Ash/Core/Components/BPC_LobbyComponent", "/Game/Ash/Characters/Player/Figur/AC_AshFigur"):
    b = unreal.load_asset(p)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    if "ERROR" in str(b.get_editor_property("status")).upper():
        raise RuntimeError(f"{TAG}: {p} kompiliert nicht")
ps = unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
ps.set_editor_property("PlayNumberOfClients", 3)
print(f"{TAG} PlayNumberOfClients = {ps.get_editor_property('PlayNumberOfClients')}")
_cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
_dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if _dirty and not (_cur == MAP and all(MAP in d for d in _dirty)):
    raise RuntimeError(f"{TAG}: Karte ungespeichert {_dirty}, kein Laden, kein Play")
if _cur != MAP:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
POD = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class()
LC = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C")
ACF = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur").generated_class()
LOBBYMENU = unreal.load_asset("/Game/Ash/UI/Lobby/W_LobbyMenu").generated_class()
st = {"t": 0.0, "i": 0, "ts": 0.0, "fehler": [], "ref": {}}


SAV = unreal.load_class(None, "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C")
SAVCDO = unreal.get_default_object(SAV)
import os
SAVEDIR = "H:/ASH/Saved/SaveGames"


def slotname():
    z = [f[:-4] for f in os.listdir(SAVEDIR) if f.lower().endswith(".sav") and "ustomization" in f]
    return z[0] if z else None


def datei_code():
    o = unreal.GameplayStatics.load_game_from_slot(slotname(), 0)
    return [int(x) for x in o.get_editor_property("AshFigurCode")] if o else None


def datei_schreiben(code, podname=None):
    """Aussehen-Datei mit diesem Code schreiben – wie die Aussehen-Seite: FigurAnwenden + FigurSpeichern am AC eines Platzes im Host-Fenster
    (Standard: Host-Hauptplatz; sonst der benannte, vorher belegte Platz). Direktes Speichern ueber Python geht nicht (Delta-Speicherung gegen den Standardwert)."""
    w = welten()[0]
    pp = [pinfo(p) for p in pods(w)]
    z = [p for p in pp if p["pod"].get_name() == podname] if podname else [p for p in pp if p["main"]]
    ac = z[0]["pod"].get_component_by_class(ACF)
    ac.call_method("FigurAnwenden", args=(code,))
    ac.call_method("FigurSpeichern")
    return datei_code() == code


def per_timer(comp, fn="FigurAktualisieren", zeit=0.2):
    """Aufruf im Spielablauf des Fensters (Timer), damit Server-/Client-RPCs richtig versendet werden – Python-Aufrufe von aussen kommen bei Gaesten nicht an"""
    unreal.SystemLibrary.set_timer(comp, fn, zeit, False)


def welten():
    """(Host-Welt, Gast-Welt) – Host = Welt, in der der erste Spieler Autoritaet hat."""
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


def pods(w):
    return sorted(unreal.GameplayStatics.get_all_actors_of_class(w, POD), key=lambda a: a.get_name())


def info(label, w, wname):
    for pod in pods(w):
        ac = pod.get_component_by_class(ACF)
        uid = prop(pod, "Player Unique ID", "PlayerUniqueID")
        name = prop(pod, "Player Name", "PlayerName")
        occ = prop(pod, "Is Occupied", "IsOccupied")
        if occ is True or occ == "?":
            print(f"{TAG} {label} {wname} {pod.get_name()} name={name} uid={str(uid)[:12]} main={prop(pod, 'Is Main Pod', 'IsMainPod')} code={list(ac.get_editor_property('AshFigurCode')) if ac else 'kein AC'}")


def lc(w):
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return pc.get_component_by_class(LC) if pc else None


import os
import re
st = {"t": 0.0, "i": 0, "ts": 0.0, "fehler": [], "ref": {}, "wd": {}}
LOGP = "H:/ASH/Saved/Logs/Ash.log"
SAVEDIR = "H:/ASH/Saved/SaveGames"
SAV = unreal.load_class(None, "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C")


def welten():
    """Alle Play-Welten nach Fensternummer: 0 = Host (Server 0), 1/2 = Gaeste (Client 1/2)."""
    out = {}
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
        m = re.search(r"UEDPIE_(\d+)_", w.get_path_name())
        if w.get_name().startswith("L_Ash") and m:
            out[int(m.group(1))] = w
    return out


def prop(o, *namen):
    for n in namen:
        try:
            return o.get_editor_property(n)
        except Exception:  # noqa: BLE001
            pass
    return "?"


def pods(w):
    return sorted(unreal.GameplayStatics.get_all_actors_of_class(w, POD), key=lambda a: a.get_name())


def pcode(pod):
    ac = pod.get_component_by_class(ACF)
    return list(ac.get_editor_property("AshFigurCode")) if ac else None


def pinfo(pod):
    return dict(name=str(prop(pod, "Player Name", "PlayerName")), uid=str(prop(pod, "Player Unique ID", "PlayerUniqueID")),
                occ=prop(pod, "Is Occupied", "IsOccupied") is True, main=prop(pod, "Is Main Pod", "IsMainPod") is True, code=pcode(pod), pod=pod)


def lc(w):
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return pc.get_component_by_class(LC) if pc else None


def tabelle(label, ws):
    """Je Fenster alle belegten Plaetze: Name, UID-Ende, eigener?, Code."""
    for n in sorted(ws):
        for p in map(pinfo, pods(ws[n])):
            if p["occ"]:
                print(f"{TAG} {label} F{n} {p['pod'].get_name()} name={p['name']} uid={p['uid'][-8:]} main={p['main']} code={p['code']}")


def eigene(ws):
    """Spieler je Fenster: {fenster: (uid, name)} aus dem eigenen (Main-)Platz."""
    r = {}
    for n, w in ws.items():
        for p in map(pinfo, pods(w)):
            if p["main"] and p["occ"]:
                r[n] = (p["uid"], p["name"])
    return r


def try_call(o, name, args=()):
    """call_method; False, wenn die Funktion fuer Python nicht auffindbar ist (Custom-Events sind es oft nicht)"""
    try:
        o.call_method(name, args=args)
        return True
    except Exception as e:  # noqa: BLE001
        if "Failed to find function" in str(e):
            print(f"{TAG} call_method {name}: nicht auffindbar")
            return False
        raise


def chk(label, ok, extra=""):
    print(f"{TAG} CHECK {'ok  ' if ok else 'FEHLT'} {label} {extra}")
    if not ok:
        st["fehler"].append(label)


def lognr():
    with open(LOGP, encoding="utf-8", errors="ignore") as h:
        return len(h.readlines())


def log_neu(such, ab):
    with open(LOGP, encoding="utf-8", errors="ignore") as h:
        z = h.readlines()[ab:]
    return [x.strip()[:200] for x in z if such in x]


def schuss(name, titel):
    ziel = f"{QA}/{name}.png"
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", ziel, titel],
                     stdout=open(f"{QA}/{name}.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000)
    print(f"{TAG} Bild {name} ({titel}) -> {ziel}")


def kamera_pod(w, wname, podname, dist=150, fov=38, dz=6):
    import math
    zs = [p for p in pods(w) if p.get_name() == podname]
    if not zs:
        st["fehler"].append(f"{wname}: kein Platz {podname}")
        return
    z = zs[0]
    cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
    st["ref"].setdefault(wname, cm.get_camera_location())
    ref = st["ref"][wname]
    hals = None
    for c in z.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_editor_property("skeletal_mesh_asset") is not None and c.get_bone_index("neck_01") >= 0:
            hals = c.get_socket_location("neck_01")
            break
    if hals is None:
        st["fehler"].append(f"{wname}: neck_01 fehlt an {z.get_name()}")
        return
    hals = unreal.Vector(hals.x, hals.y, hals.z + dz)
    dx, dy = ref.x - hals.x, ref.y - hals.y
    n = math.hypot(dx, dy) or 1.0
    pos = unreal.Vector(hals.x + dx / n * dist, hals.y + dy / n * dist, hals.z + 3)
    rot = unreal.MathLibrary.find_look_at_rotation(pos, hals)
    kams = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)
    k = ([x for x in kams if "Gesicht" in x.get_actor_label()] or kams)[0]
    k.set_actor_location_and_rotation(pos, rot, False, True)
    k.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", float(fov))
    unreal.GameplayStatics.get_player_controller(w, 0).set_view_target_with_blend(k, 0.0)
    print(f"{TAG} Kamera {wname} auf {podname}")


# ---------------------------------------------------------------- Schritte
def s_bereit(ws):
    """alle drei Fenster: Komponente da und drei belegte Plaetze sichtbar"""
    if len(ws) < 3 or any(lc(w) is None for w in ws.values()):
        return False
    return all(sum(1 for p in map(pinfo, pods(w)) if p["occ"]) >= 3 for w in ws.values())


def pid_von(pc):
    ps_ = pc.get_editor_property("player_state")
    for a in ("player_id", "PlayerId"):
        try:
            return int(ps_.get_editor_property(a))
        except Exception:  # noqa: BLE001
            pass
    return -1


def server_komp(ws, n):
    """Server-seitige Lobby-Komponente des Spielers von Fenster n (Fenster 0: die eigene). Python-Aufrufe von Server-RPCs in Gast-Fenstern laufen am Gast selbst
    statt am Server; darum die Gast-Codes serverseitig ausloesen (FigurVerteilen = Inhalt von SERVERFigurCode). Zuordnung ueber die PlayerId."""
    if n == 0:
        return lc(ws[0])
    pid = pid_von(unreal.GameplayStatics.get_player_controller(ws[n], 0))
    for pc in unreal.GameplayStatics.get_all_actors_of_class(ws[0], unreal.PlayerController):
        if pid_von(pc) == pid:
            return pc.get_component_by_class(LC)
    return None


def s_codes_setzen(ws):
    """A1: alle drei Spieler schicken im selben Moment einen Code (FigurAktualisieren per Timer in jedem Fenster); jedes Fenster bekommt zwei Codes gleichzeitig"""
    st["spieler"] = eigene(ws)
    st["codes"] = {0: CODE_A, 1: CODE_A, 2: CODE_A}
    chk("Datei mit Code A geschrieben", datei_schreiben(CODE_A), f"datei={datei_code()}")
    for n in (0, 1, 2):
        per_timer(lc(ws[n]))
    print(f"{TAG} Timer in allen drei Fenstern gesetzt, Spieler {st['spieler']}")
    return True


def s_pruefe_matrix(ws):
    """jedes Fenster sieht jeden Spieler mit dessen Code"""
    for n, w in ws.items():
        for m, (uid, name) in st["spieler"].items():
            if m == n:
                continue
            pp = [p for p in map(pinfo, pods(w)) if p["occ"] and p["uid"] == uid]
            ist = pp[0]["code"] if pp else None
            chk(f"A1 Fenster {n} zeigt Spieler {m} ({name}) mit Code {st['codes'][m]}", ist == st["codes"][m], f"ist={ist}")
    tabelle("matrix", ws)
    for n, w in ws.items():
        wd = lc(w).get_editor_property("FigurWartend")
        chk(f"A1 Fenster {n}: Vormerkung leer", len(wd) == 0, f"laenge={len(wd)}")
    return True


def s_pending(ws):
    """A1: Code fuer einen Spieler ohne Platz wird vorgemerkt und aendert keinen Platz; Anwenden findet nichts und laesst die Vormerkung stehen"""
    w = ws[1]
    vorher = {p["pod"].get_name(): p["code"] for p in map(pinfo, pods(w))}
    lc(w).call_method("FigurPodAnwenden", args=("ZZ-NOCH-NICHT-DA", CODE_A2))   # wie CLIENTFigurCode ohne Netz
    wd = lc(w).get_editor_property("FigurWartend")
    chk("A1 Code ohne Platz wird vorgemerkt", len(wd) == 1 and "ZZ-NOCH-NICHT-DA" in dict(wd), f"vormerkung={dict(wd)}")
    lc(w).call_method("FigurWartendAnwenden")
    chk("A1 Vormerkung bleibt, solange kein Platz da ist", len(lc(w).get_editor_property("FigurWartend")) == 1)
    nachher = {p["pod"].get_name(): p["code"] for p in map(pinfo, pods(w))}
    chk("A1 kein Platz hat sich geaendert", vorher == nachher)
    return True


def s_a2(ws):
    """A2: ungueltige und zu schnelle Aufrufe werden in FigurVerteilen (Server-Seite) verworfen; Aufruf im Host-Fenster"""
    if st.setdefault("a2", 0) == 0:
        st["log_a2"] = lognr()
        lc(ws[0]).call_method("FigurVerteilen", args=(list(range(19)),))   # die Pruefung liegt in FigurVerteilen (SERVERFigurCode ruft sie am Server)
        st["a2"], st["a2t"] = 1, st["t"]
    elif st["a2"] == 1 and st["t"] - st["a2t"] > 0.8:
        lc(ws[0]).call_method("FigurVerteilen", args=([5, -1, 3],))
        st["a2"], st["a2t"] = 2, st["t"]
    elif st["a2"] == 2 and st["t"] - st["a2t"] > 0.8:
        lc(ws[0]).call_method("FigurVerteilen", args=(CODE_A,))
        lc(ws[0]).call_method("FigurVerteilen", args=(CODE_A,))
        st["a2"], st["a2t"] = 3, st["t"]
    elif st["a2"] == 3 and st["t"] - st["a2t"] > 2:
        z = [x for x in log_neu("FIGURCODE", st["log_a2"]) if "verworfen" in x or "zu schnell" in x]
        for x in z:
            print(f"{TAG} LOG {x}")
        chk("A2 zu lang verworfen", any("zu lang" in x for x in z))
        chk("A2 Wert unter 0 verworfen", any("unter 0" in x and "Wert" in x for x in z))
        chk("A2 zweiter Aufruf unter 0,5 s: nicht angenommen, wird nachgesendet", any("zu schnell" in x and "nachgesendet" in x for x in z))
        chk("A2 genau drei Verstoesse", len(z) == 3, f"n={len(z)}")
        return True
    return False


def s_schnell(ws):
    """ed36 Punkt 2: zwei Codes des Hosts in 0,3 s (FigurVerteilen am Server, wie SERVERFigurCode). Der zweite muss nach der Sperre bei beiden Gaesten ankommen."""
    z = st.setdefault("sn", {"p": 0})
    if z["p"] == 0:
        z["log"] = lognr()
        lc(ws[0]).call_method("FigurVerteilen", args=(CODE_A2,))
        z["p"], z["t"] = 1, st["t"]
    elif z["p"] == 1 and st["t"] - z["t"] >= 0.3:
        lc(ws[0]).call_method("FigurVerteilen", args=(CODE_A3,))
        print(f"{TAG} zweiter Code {st['t'] - z['t']:.2f} s nach dem ersten")
        z["p"], z["t"] = 2, st["t"]
    elif z["p"] == 2 and st["t"] - z["t"] >= 0.2:
        for n in (1, 2):
            pp = [p for p in map(pinfo, pods(ws[n])) if p["occ"] and p["uid"] == st["spieler"][0][0]]
            print(f"{TAG} {st['t'] - z['t']:.2f} s nach dem zweiten: Fenster {n} zeigt Host mit {pp[0]['code'] if pp else None}")
        z["p"], z["t"] = 3, st["t"]
    elif z["p"] == 3 and st["t"] - z["t"] >= 2.5:
        for x in log_neu("FIGURCODE", z["log"]):
            print(f"{TAG} LOG {x}")
        for n in (1, 2):
            pp = [p for p in map(pinfo, pods(ws[n])) if p["occ"] and p["uid"] == st["spieler"][0][0]]
            chk(f"Punkt 2: Fenster {n} zeigt den zweiten (neuesten) Code des Hosts", bool(pp) and pp[0]["code"] == CODE_A3, f"ist={pp[0]['code'] if pp else None}")
        chk("Punkt 2: FigurMerk am Ende leer", len(lc(ws[0]).get_editor_property("FigurMerk")) == 0)
        return True
    return False


# s_gleiche_uid entfernt: Platz-Eigenschaften (UID, belegt) sind auf Instanzen nicht per Python setzbar, Custom Events (LoadPod) nicht auffindbar -> Punkt 3 nur ueber Code/DSL-Lesung und die Ein-Platz-Faelle geprueft.


def s_a15(ws):
    """A15: Spieler 1 aendert sein Aussehen im Lager (Datei neu geschrieben wie von der Aussehen-Seite), der Abschluss ruft FigurAktualisieren in seiner Komponente"""
    if not st.get("a15"):
        st["a15"] = True
        chk("A15 Datei mit neuem Code geschrieben", datei_schreiben(CODE_A3), f"datei={datei_code()}")
        st["a15_t"] = st["t"]
        per_timer(lc(ws[1]))
        return False
    if st["t"] - st["a15_t"] < 3:
        return False
    uid1 = st["spieler"][1][0]
    for n, w in ws.items():
        pp = [p for p in map(pinfo, pods(w)) if p["occ"] and p["uid"] == uid1]
        chk(f"A15 Fenster {n} zeigt Spieler 1 mit neuem Code (eigener Platz sofort)", bool(pp) and pp[0]["code"] == CODE_A3, f"ist={pp[0]['code'] if pp else None}")
    return True


def pie_welt(n):
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
        if f"UEDPIE_{n}_" in w.get_path_name():
            return w
    return None


def s_austritt(ws):
    """A4/A10: beide Gaeste verlassen das Lager gleichzeitig; ihre Plaetze beim Host werden frei und zeigen Standard"""
    if not st.get("aus"):
        st["aus"] = True
        st["aus_pods"] = [p["pod"].get_name() for p in map(pinfo, pods(ws[0])) if p["occ"] and not p["main"]]
        print(f"{TAG} Gastplaetze im Host-Fenster: {st['aus_pods']}")
        for n in (1, 2):
            unreal.SystemLibrary.execute_console_command(ws[n], "disconnect", unreal.GameplayStatics.get_player_controller(ws[n], 0))
        st["aus_t"] = st["t"]
        return False
    if st["t"] - st["aus_t"] < 6:
        return False
    w = welten()[0]
    pp = {p["pod"].get_name(): p for p in map(pinfo, pods(w))}
    for nm_ in st["aus_pods"]:
        p = pp[nm_]
        chk(f"A10 Platz {nm_} beim Host freigegeben", not p["occ"], f"occ={p['occ']} name={p['name']}")
        chk(f"A4 Platz {nm_} zeigt Standard statt altem Aussehen", p["code"] == [0], f"code={p['code']}")
    tabelle("nach_austritt", {0: w})
    return True


def s_rejoin(ws):
    """A1 im echten Ablauf: Gast 1 tritt mit Code B wieder ein, danach Gast 2 mit Code C; die Codes treffen ein, waehrend die Plaetze noch laden"""
    ph = st.setdefault("rj", 0)
    if ph == 0:
        chk("Datei fuer Gast 1 (B)", datei_schreiben(CODE_B, st["aus_pods"][0]), f"datei={datei_code()}")
        wj = pie_welt(1)
        unreal.SystemLibrary.execute_console_command(wj, "open 127.0.0.1:17777", unreal.GameplayStatics.get_player_controller(wj, 0))
        st["rj"], st["rj_t"] = 1, st["t"]
    elif ph == 1:
        w1 = welten().get(1)
        if w1 is not None and lc(w1) is not None and sum(1 for p in map(pinfo, pods(w1)) if p["occ"]) >= 2:
            print(f"{TAG} Gast 1 wieder im Lager nach {st['t'] - st['rj_t']:.1f} s")
            chk("Datei fuer Gast 2 (C)", datei_schreiben(CODE_C, st["aus_pods"][1]), f"datei={datei_code()}")
            wj = pie_welt(2)
            unreal.SystemLibrary.execute_console_command(wj, "open 127.0.0.1:17777", unreal.GameplayStatics.get_player_controller(wj, 0))
            st["rj"], st["rj_t"] = 2, st["t"]
        elif st["t"] - st["rj_t"] > 40:
            chk("Gast 1 kommt wieder ins Lager", False)
            return True
    elif ph == 2:
        w2 = welten().get(2)
        if w2 is not None and lc(w2) is not None and sum(1 for p in map(pinfo, pods(w2)) if p["occ"]) >= 3:
            print(f"{TAG} Gast 2 wieder im Lager nach {st['t'] - st['rj_t']:.1f} s")
            st["rj"], st["rj_t"] = 3, st["t"]
        elif st["t"] - st["rj_t"] > 40:
            chk("Gast 2 kommt wieder ins Lager", False)
            return True
    elif ph == 3 and st["t"] - st["rj_t"] > 5:
        ws = welten()
        tabelle("nach_rejoin", ws)
        uid = {}
        for n in (0, 1, 2):
            for p in map(pinfo, pods(ws[n])):
                if p["main"] and p["occ"]:
                    uid[n] = p["uid"]
        exp = {0: CODE_A3, 1: CODE_B, 2: CODE_C}   # ed36: Host-Code ist seit s_schnell CODE_A3
        for n in (0, 1, 2):
            for m in (0, 1, 2):
                if m == n:
                    continue
                pp = [p for p in map(pinfo, pods(ws[n])) if p["occ"] and p["uid"] == uid[m]]
                chk(f"A1 nach Wiedereintritt: Fenster {n} zeigt Spieler {m} mit seinem Code", bool(pp) and pp[0]["code"] == exp[m], f"ist={pp[0]['code'] if pp else None}")
        st["spieler"] = {k: (v, "") for k, v in uid.items()}
        return True
    return False


PLAN = [
    ("warte", 8),
    ("menue_aus", 0), ("warte", 1),
    ("info", "start"),
    ("codes", 0), ("warte", 4),
    ("matrix", 0),
    ("cam", (0, 1)), ("warte", 2), ("bild", ("ed29_a1_host_sieht_gast1", "Server 0")), ("warte", 2),
    ("cam", (2, 1)), ("warte", 2), ("bild", ("ed29_a1_gast2_sieht_gast1", "Client 2")), ("warte", 2),
    ("pending", 0), ("warte", 1),
    ("a2", 0), ("warte", 2),
    ("schnell", 0), ("warte", 1),
    ("a15", 0),
    ("cam", (2, 1)), ("warte", 2), ("bild", ("ed29_a15_gast2_sieht_gast1_neu", "Client 2")), ("warte", 2),
    ("austritt", 0),
    ("rejoin", 0), ("menue_aus", 0), ("warte", 1),
    ("cam", (0, 1)), ("warte", 2), ("bild", ("ed29_a1_nach_rejoin_host_sieht_gast1", "Server 0")), ("warte", 2),
    ("cam", (2, 1)), ("warte", 2), ("bild", ("ed29_a1_nach_rejoin_gast2_sieht_gast1", "Client 2")), ("warte", 2),
    ("ende", 0),
]


def schritt(ws, op, arg):
    if op == "warte":
        return st["t"] - st["ts"] >= arg
    if op == "info":
        tabelle(arg, ws); return True
    if op == "menue_aus":
        for n, w in ws.items():
            for m in unreal.WidgetLibrary.get_all_widgets_of_class(w, LOBBYMENU, False):
                m.set_visibility(unreal.SlateVisibility.HIDDEN)
        return True
    if op == "cam":
        n, ziel = arg   # Fenster n schaut auf den Platz von Spieler `ziel`
        uid_ziel = st["spieler"][ziel][0]
        podn = [p["pod"].get_name() for p in map(pinfo, pods(ws[n])) if p["occ"] and p["uid"] == uid_ziel][0]
        kamera_pod(ws[n], f"F{n}", podn)
        return True
    if op == "bild":
        schuss(arg[0], arg[1]); return True
    if op == "codes":
        return s_codes_setzen(ws)
    if op == "matrix":
        return s_pruefe_matrix(ws)
    if op == "pending":
        return s_pending(ws)
    if op == "a2":
        return s_a2(ws)
    if op == "schnell":
        return s_schnell(ws)
    if op == "a15":
        return s_a15(ws)
    if op == "austritt":
        return s_austritt(ws)
    if op == "rejoin":
        return s_rejoin(ws)
    if op == "ende":
        st["ende"] = True; return True
    raise RuntimeError(op)


def aufraeumen():
    SAVCDO.set_editor_property("AshFigurCode", [])
    ps.set_editor_property("PlayNumberOfClients", 1)
    print(f"{TAG} PlayNumberOfClients zurueck auf 1")


def tick(dt):
    try:
        innen(dt)
    except Exception as e:  # noqa: BLE001
        import traceback
        print(f"{TAG} FAILED: Fehler im Pruef-Tick: {e.__class__.__name__}: {e} {traceback.format_exc()[-600:]}")
        unreal.unregister_slate_post_tick_callback(h)
        aufraeumen()
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def innen(dt):
    st["t"] += dt
    if st.get("fertig"):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            aufraeumen()
        return
    ws = welten()
    if not st.get("bereit"):
        if not s_bereit(ws):
            if st["t"] > 120:
                raise RuntimeError(f"nicht bereit nach 120 s, Fenster {sorted(ws)}")
            return
        st["bereit"], st["ts"] = True, st["t"]
        print(f"{TAG} drei Fenster bereit nach {st['t']:.1f} s")
    if st.get("ende"):
        print(f"{TAG} " + ("PASSED" if not st["fehler"] else "FAILED: " + " | ".join(st["fehler"])))
        st["fertig"] = True
        les.editor_request_end_play()
        return
    op, arg = PLAN[st["i"]]
    if schritt(ws, op, arg):
        st["i"] += 1
        st["ts"] = st["t"]


subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
                  "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point(5, 5)"],
                 creationflags=0x08000000)
h = unreal.register_slate_post_tick_callback(tick)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 0}}))
print(f"{TAG} StartPIE floating: {str(r.error) or 'ok'}")
print(f"{TAG} gestartet")
