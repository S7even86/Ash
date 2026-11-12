# ed25 (12.11.): Zwei-Spieler-Pruefung Lager-Aussehen (Listen-Server-Fenster + Client-Fenster im Editor-Play, Karte L_AshLobby, nichts speichern).
# Host bekommt Code A, Gast Code B (nur im Speicher: CustomizationSave der Lobby-Komponente), dann FigurEigene (= Senden an den Server).
# Echter Weg: beide starten, FigurEigene (Ende von CLIENTSetupMainPod) schickt den Code. Host-Komponente steht zuerst (Code A), Gast kommt spaeter (CDO auf B umgestellt):
# so kommt A beim Gast nur ueber den Spaetbeitritts-Weg (FigurSendenAn) an.
# Ausgabe: Zeilen "ED25-ZWEI ..." im Log, Bilder H:/ASH/Saved/qa/hm/ed25_*.png. Aufruf: Tools/ed25_zwei.sh
import json
import subprocess
import unreal

TAG = "ED25-ZWEI"
QA = "H:/ASH/Saved/qa/hm"
MAP = "/Game/Ash/World/Maps/L_AshLobby"
CODE_A = [0, 0, 2, 4, 1, 4, 0, 3]
CODE_B = [0, 3, 5, 1, 0, 1, 3, 6]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
for p in ("/Game/Ash/Core/BP_LobbyPod", "/Game/Ash/Core/Components/BPC_LobbyComponent", "/Game/Ash/Characters/Player/Figur/AC_AshFigur"):
    b = unreal.load_asset(p)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    if "ERROR" in str(b.get_editor_property("status")).upper():
        raise RuntimeError(f"{TAG}: {p} kompiliert nicht")
ps = unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
ps.set_editor_property("PlayNumberOfClients", 2)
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


SAV = unreal.load_class(None, "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C")
SAVCDO = unreal.get_default_object(SAV)


def schuss(name, titel):
    ziel = f"{QA}/{name}.png"
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", ziel, titel],
                     stdout=open(f"{QA}/{name}.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000)
    print(f"{TAG} Bild {name} ({titel}) -> {ziel}")


def kamera_pod(w, wname, spielername, dist=150, fov=38, dz=6):
    """Kamera (vorhandene CameraActor der Karte, wie hm_play 'hals') vor den Kopf des Platzes dieses Spielers."""
    import math
    zs = [p for p in pods(w) if str(prop(p, "Player Name", "PlayerName")) == spielername]
    if not zs:
        st["fehler"].append(f"{wname}: kein Platz fuer {spielername}")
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
    if not kams:
        st["fehler"].append(f"{wname}: keine CameraActor")
        return
    k = ([x for x in kams if "Gesicht" in x.get_actor_label()] or kams)[0]
    k.set_actor_location_and_rotation(pos, rot, False, True)
    k.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", float(fov))
    unreal.GameplayStatics.get_player_controller(w, 0).set_view_target_with_blend(k, 0.0)
    print(f"{TAG} Kamera {wname} auf {spielername} ({z.get_name()}) Hals=({hals.x:.0f},{hals.y:.0f},{hals.z:.0f})")


PLAN = [
    ("warte", 8),
    ("info", "host_A_gast_B_vom_start"),
    ("menue_aus", 0), ("warte", 1),
    ("cam", ("HOST", "s7eve")), ("warte", 2), ("bild", ("ed25_host_eigener", "Server 0")), ("warte", 2),
    ("cam", ("HOST", "Alpha")), ("warte", 2), ("bild", ("ed25_host_sieht_gast", "Server 0")), ("warte", 2),
    ("cam", ("GAST", "Alpha")), ("warte", 2), ("bild", ("ed25_gast_eigener", "Client 1")), ("warte", 2),
    ("cam", ("GAST", "s7eve")), ("warte", 2), ("bild", ("ed25_gast_sieht_host", "Client 1")), ("warte", 2),
    ("ende", 0),
]


def schritt(host, gast, op, arg):
    if op == "warte":
        return st["t"] - st["ts"] >= arg
    if op == "info":
        info(arg, host, "HOST"); info(arg, gast, "GAST")
        return True
    if op == "menue_aus":   # Hauptmenue des Host-Fensters (verdeckt die Szene) ausblenden; Gast steht schon im Lager
        for m in unreal.WidgetLibrary.get_all_widgets_of_class(host, LOBBYMENU, False):
            m.set_visibility(unreal.SlateVisibility.HIDDEN)
        return True
    if op == "cam":
        kamera_pod(host if arg[0] == "HOST" else gast, arg[0], arg[1]); return True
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
        SAVCDO.set_editor_property("AshFigurCode", [])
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
            SAVCDO.set_editor_property("AshFigurCode", [])
            print(f"{TAG} PlayNumberOfClients zurueck auf 1")
        return
    host, gast = welten()
    if not st.get("cdoB"):
        if host is not None and lc(host) is not None and (gast is None or lc(gast) is None):
            SAVCDO.set_editor_property("AshFigurCode", CODE_B)
            st["cdoB"] = True
            print(f"{TAG} Host-Komponente steht, Gast noch nicht: CDO = B")
        elif gast is not None and lc(gast) is not None:
            st["fehler"].append("Gast-Komponente war vor dem Umschalten auf B schon da (Zeitfenster verpasst)")
            st["cdoB"] = True
    if not st.get("bereit"):
        if host is None or gast is None:
            if st["t"] > 90:
                raise RuntimeError("keine zwei Play-Welten nach 90 s")
            return
        # bereit, sobald beide je einen belegten eigenen Platz haben
        if not all(any(prop(p, "Is Occupied", "IsOccupied") is True for p in pods(w)) for w in (host, gast)) or lc(host) is None or lc(gast) is None:
            if st["t"] > 90:
                raise RuntimeError("Plaetze nach 90 s nicht belegt")
            return
        st["bereit"], st["ts"] = True, st["t"]
        SAVCDO.set_editor_property("AshFigurCode", [])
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
SAVCDO.set_editor_property("AshFigurCode", CODE_A)   # nur Speicher: beide starten mit Code A (echter Weg: FigurEigene am Ende von CLIENTSetupMainPod)
print(f"{TAG} CDO SAV_Customization.AshFigurCode = {list(SAVCDO.get_editor_property('AshFigurCode'))}")
h = unreal.register_slate_post_tick_callback(tick)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 0}}))
print(f"{TAG} StartPIE floating: {str(r.error) or 'ok'}")
print(f"{TAG} gestartet")
