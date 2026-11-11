# Bilderreihe Himmel und Licht (Kapitel 12 Aufgabe 2, 27.10.2026) auf der offenen Karte: Play mit 1 Spieler, klar, Herbst;
# je Uhrzeit (Herbst: Aufgang, 12, Untergang, 20, 0) Blick nach Osten und nach Westen, leicht nach oben, je ein HighResShot. Die Bilder kopiert
# das Skript nach G:/Game/Ash/Saved/UdsShots/<Name>_<Uhr>_<Richtung>.png. Name per Datei Ash/Saved/shots_uds_name.txt
# (Standard "uds"). Aufruf: Tools/run_check.sh Tools/shots_uds.py ASH-UDSSHOTS
import glob
import json
import os
import shutil
import unreal

TAG = "ASH-UDSSHOTS"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
_nf = "G:/Game/Ash/Saved/shots_uds_name.txt"
NAME = open(_nf, encoding="utf-8").read().strip() if os.path.exists(_nf) else "uds"
if os.path.exists(_nf):
    os.remove(_nf)
OUT = "G:/Game/Ash/Saved/UdsShots"
SHOTS = "G:/Game/Ash/Saved/Screenshots/WindowsEditor"
os.makedirs(OUT, exist_ok=True)
mgr_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
HOURS = (7.7, 12.0, 18.5, 20.0, 0.0)  # Herbst: Sonnenaufgang 7:41, Untergang 18:30 (echte Sonne)
DIRS = (("ost", 90.0), ("west", 270.0))
# Bestimmter Tag (Datei Ash/Saved/shots_uds_day.txt: Tageszahl, optional "@Uhrzeit", z. B. "17" = Polarlicht-Nacht 22 Uhr,
# "17@8" = Morgennebel, "1@12@Rain" = Regen des Wettermanagers, "1@12@Rain@5370,-700" = dazu Spieler an diese Stelle,
# "1@12@Rain@-@3" = Jahreszeit 3 = Winter):
# eine Uhrzeit, vier Blickrichtungen
_df = "G:/Game/Ash/Saved/shots_uds_day.txt"
_dv = open(_df, encoding="utf-8").read().strip().split("@") if os.path.exists(_df) else ["0"]
DAY = int(_dv[0])
WEATHER = _dv[2] if len(_dv) > 2 else "Clear"
AT = [float(v) for v in _dv[3].split(",")] if len(_dv) > 3 and _dv[3] != "-" else None
SEASON = int(_dv[4]) if len(_dv) > 4 else 2  # "1@12@Rain@-@3" = Winter (Niederschlag als Schnee)
if os.path.exists(_df):
    os.remove(_df)
if DAY:
    HOURS = (float(_dv[1]) if len(_dv) > 1 else 22.0,)
    DIRS = (("ost", 90.0), ("sued", 180.0), ("west", 270.0), ("nord", 0.0))  # Sonne geht im Osten auf (Yaw 90 = +Y in UDS-Standard; Bildbeschriftung prüfen)
st = {"t": 0.0, "plan": [], "i": 0, "pending": None}


def world():
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    return ws[0] if ws else None


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def newest():
    files = glob.glob(f"{SHOTS}/*.png")
    return max(files, key=os.path.getmtime) if files else None


# Ablauf: ab 4 s je Bild 3 s Abstand (Uhrzeit setzen, Blick drehen, 2,5 s später Aufnahme, danach kopieren).
# Polarlicht-Nacht: erst nach 25 s (Wolken des Wetters vorher ziehen ab) und steiler nach oben
t0 = 25.0 if DAY else 4.0
PITCH = 25.0 if DAY and HOURS[0] >= 20.0 else 12.0
for h in HOURS:
    for d, yaw in DIRS:
        st["plan"].append((t0, h, d, yaw))
        t0 += 3.5


def tick(dt):
    try:
        st["t"] += dt
        if st.get("done") and not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h_cb)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} PASSED (nur Bilder)")
            return
        w = world()
        if not w:
            return
        m = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
        if st["t"] > 2.0 and not st.get("set"):
            st["set"] = True
            m.call_method("SetSeasonIndex", (SEASON if DAY else 2,))
            m.call_method("SetWeather", (tag(f"Ash.Weather.{WEATHER if DAY else 'Clear'}"),))
            if AT:
                pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
                pawn.set_actor_location(unreal.Vector(AT[0], AT[1], pawn.get_actor_location().z), False, True)
            for _ in range(60):  # Tage über "Schlafen bis zum Morgen" vorspulen (DayCount ist nicht direkt setzbar)
                if m.get_editor_property("DayCount") >= DAY:
                    break
                m.call_method("SetTimeOfDay", (23.0,))
                m.call_method("SkipToMorning")
        if st["pending"] and st["t"] >= st["pending"][0]:
            _, label, mark = st["pending"]
            f = newest()
            if f and f != mark:
                shutil.copy(f, f"{OUT}/{label}.png")
                print(f"{TAG} Bild {label}")
                st["pending"] = None
            elif st["t"] > st["pending"][0] + 5:
                print(f"{TAG} Bild {label} fehlt")
                st["pending"] = None
        if st["pending"]:
            return
        if st["i"] < len(st["plan"]):
            t, h, d, yaw = st["plan"][st["i"]]
            if st["t"] >= t:
                m.call_method("SetTimeOfDay", (h,))
                pc = unreal.GameplayStatics.get_player_controller(w, 0)
                pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=PITCH, yaw=yaw))
                st["i"] += 1
                st["shoot"] = (st["t"] + 2.5, f"{NAME}_{int(h):02d}{int(round(h % 1 * 60)):02d}_{d}", h)
        if st.get("shoot") and st["t"] >= st["shoot"][0]:
            _, label, hour = st.pop("shoot")
            mark = newest()
            m.call_method("SetTimeOfDay", (hour,))  # Uhr läuft weiter – vor der Aufnahme neu setzen
            unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
            st["pending"] = (st["t"] + 1.0, label, mark)
        elif st["i"] >= len(st["plan"]) and not st.get("shoot") and not st.get("done"):
            st["done"] = True
            m.call_method("SetTimeOfDay", (12.0,))
            les.editor_request_end_play()
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h_cb)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()
        cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
        print(f"{TAG} FAILED {e}")


les.editor_request_begin_play()
h_cb = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
