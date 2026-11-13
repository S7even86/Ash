# ED49: Zwei Spieler im Editor-Play ab L_AshLobby: welche Karte hat jeder nach dem Reise-Aufruf des Gastgebers (Set out)? Nichts speichern.
# Plan: ed49_reise.json = {"weg": "hostgame|console", "level": "L_AshWorld", "seamless": false}
import json
import subprocess
import unreal

TAG = "ED49-REISE"
QA = "H:/ASH/Saved/qa/hm"
PL = json.load(open(f"{QA}/ed49_reise.json", encoding="utf-8"))
MAP = "/Game/Ash/World/Maps/L_AshLobby"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
ps = unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
_cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
_dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if not _dirty and _cur != MAP and PL.get("laden"):
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)   # sonst Startkarte bleiben (fremde ungespeicherte Karte nie verwerfen)
ps.set_editor_property("PlayNumberOfClients", 2)
SEAM = PL.get("seamless", False)
if SEAM:
    unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "net.AllowPIESeamlessTravel 1")
LC = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C")
st = {"t": 0.0, "ts": 0.0, "phase": 0, "last": ""}


def welten():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
    return ws


def zeile():
    out = []
    for w in welten():
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        rolle = "-" if pc is None else ("HOST" if pc.has_authority() else "GAST")
        npc = len(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerController))
        out.append(f"{rolle}:{w.get_name()}/{unreal.GameplayStatics.get_current_level_name(w, True)} PCs={npc} nm={w.get_net_mode() if hasattr(w,'get_net_mode') else '?'}")
    return " | ".join(out)


def tick(dt):
    try:
        innen(dt)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: {e.__class__.__name__}: {e}")
        ps.set_editor_property("PlayNumberOfClients", 1)
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def innen(dt):
    st["t"] += dt
    z = zeile()
    if z != st["last"]:
        print(f"{TAG} t={st['t']:.1f} {z}")
        st["last"] = z
    if st["phase"] == 3:
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            ps.set_editor_property("PlayNumberOfClients", 1)
            print(f"{TAG} PlayNumberOfClients zurueck auf 1")
            unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "net.AllowPIESeamlessTravel 0")
        return
    if st["phase"] == 0:
        host = gast = None
        for w in welten():
            pc = unreal.GameplayStatics.get_player_controller(w, 0)
            if pc is None or False:
                continue
            if pc.has_authority():
                host = w
            else:
                gast = w
        if host is None or gast is None:
            if st["t"] > 90:
                raise RuntimeError("keine zwei Fenster nach 90 s")
            return
        st["phase"], st["ts"] = 1, st["t"]
        print(f"{TAG} beide Fenster in Lobby nach {st['t']:.1f} s")
        return
    if st["phase"] == 1 and st["t"] - st["ts"] > (PL.get("start", 6) if not st.get("n") else PL.get("zwischen", 30)):
        host = [w for w in welten() if (lambda p: p is not None and p.has_authority())(unreal.GameplayStatics.get_player_controller(w, 0))][0]
        pc = unreal.GameplayStatics.get_player_controller(host, 0)
        sch = PL["schritte"][st.get("n", 0)]
        if sch["weg"] == "hostgame":
            lc = pc.get_component_by_class(LC)
            lc.call_method("HostGame", (sch["level"], 0.5))
            print(f"{TAG} HostGame({sch['level']}) aufgerufen")
        else:
            unreal.SystemLibrary.execute_console_command(host, f"servertravel {sch['level']}?listen", pc)
            print(f"{TAG} servertravel {sch['level']} per Konsole")
        st["n"] = st.get("n", 0) + 1
        st["phase"], st["ts"] = (2 if st["n"] >= len(PL["schritte"]) else 1), st["t"]
        return
    if st["phase"] == 2 and st["t"] - st["ts"] > PL.get("warte", 45):
        print(f"{TAG} ENDSTAND {zeile()}")
        print(f"{TAG} PASSED")
        st["phase"] = 3
        les.editor_request_end_play()


subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
                  "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point(5, 5)"],
                 creationflags=0x08000000)
h = unreal.register_slate_post_tick_callback(tick)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 0}}))
print(f"{TAG} StartPIE floating: {str(r.error) or 'ok'}")
print(f"{TAG} gestartet")
