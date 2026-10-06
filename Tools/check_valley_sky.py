# Prüfung Paket 6 im Tal (L_AshValley): die Spieluhr des Wettermanagers steuert den Himmel (seit 02.10. DVS, BP_AshDVS) und
# weiter die MGE-Tageszeit (nur noch für die Tag-/Nacht-Geräusche des Tals; ihr Licht ist ausgeblendet).
# Aufruf: Tools/run_check.sh "Tools/check_valley_sky.py [Karte]" ASH-VALLEYCHECK   (Editor offen; lädt das Tal, startet Play)
# Karte: Standard das neue Tal; die MGE-Tageszeit wird nur geprüft, wenn die Karte eine hat (alte Karte L_AshValley_MGE).
# Geprüft wird in jeder Welt (Host und Mitspieler):
#   - Wettermanager, Himmels-Treiber BP_AshSkyDriver_DVS, DVS-Himmel und MGE BP_TimeOfDay sind da.
#   - DVS-Uhr und MGE-Uhr folgen der Spieluhr (mittags 12, nachts 0) und laufen nicht selbst.
#   - DVS: Sonne mittags über dem Horizont, um Mitternacht darunter; Mondlicht nachts.
#   - Nebel-Wetter erhöht die Nebeldichte (des Nebels, den DVS benutzt) gegenüber klarem Wetter zur selben Uhrzeit.
# Der Test speichert nichts.
import sys
import unreal

MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/World/Maps/L_AshValley"
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_DVS"
DVS = "/Game/Vendor/DynamicVolumetricSky/Blueprints/BP_DynamicVolumetricSky"
TOD = "/Game/Vendor/MedievalGameEnvironment/Blueprints/BP_TimeOfDay"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-VALLEYCHECK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-VALLEYCHECK: ungespeicherte Karten-Änderungen ({dirty}) – erst speichern oder verwerfen")
    les.load_level(MAP)
mgr_cls = unreal.load_asset(MANAGER).generated_class()
drv_cls = unreal.load_asset(DRIVER).generated_class()
tod_cls = unreal.load_asset(TOD).generated_class()
dvs_cls = unreal.load_asset(DVS).generated_class()
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}


def err(text):
    st["errs"].append(text)


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def one(w, cls):
    found = list(unreal.GameplayStatics.get_all_actors_of_class(w, cls))
    return found[0] if found else None


def host():
    return one(worlds()[0], mgr_cls)


def read(w):
    tod = one(w, tod_cls)
    d = one(w, dvs_cls)
    fog = d.get_editor_property("CustomHeightFog")
    lights = {c.get_name(): c.intensity for c in d.get_components_by_class(unreal.DirectionalLightComponent)}
    return {"mge": tod.get_editor_property("Time") if tod else None, "dvs": d.get_editor_property("CurrentTime"),
            "sun_h": round(d.get_editor_property("SunHeight"), 3), "moon": round(lights.get("Moon", 0.0), 2),
            "fog": round(fog.component.fog_density, 4)}


def start(_):
    for i, w in enumerate(worlds()):
        missing = [n for n, c in (("Wettermanager", mgr_cls), ("BP_AshSkyDriver_DVS", drv_cls), ("DVS-Himmel", dvs_cls)) if not one(w, c)]
        print(f"ASH-VALLEYCHECK Welt {i + 1}: MGE-Tageszeit {'da' if one(w, tod_cls) else 'nicht in der Karte (wird nicht geprüft)'}")
        if missing:
            err(f"Welt {i + 1}: es fehlt {missing}")
    if st["errs"]:
        raise RuntimeError("Grundaufbau fehlt")
    host().call_method("SetWeather", (tag("Ash.Weather.Clear"),))
    host().call_method("SetTimeOfDay", (12.0,))


def snap(name):
    def f(_):
        st["m"][name] = [read(w) for w in worlds()]
        print(f"ASH-VALLEYCHECK {name}: {st['m'][name]}")
    return f


def midnight(_):
    host().call_method("SetTimeOfDay", (0.0,))


def fog_noon(_):
    host().call_method("SetTimeOfDay", (12.0,))
    host().call_method("SetWeather", (tag("Ash.Weather.Fog"),))


def verdict_data(_):
    noon, late, night, foggy = (st["m"][k] for k in ("Mittag", "Mittag +6 s", "Mitternacht", "Mittag im Nebel"))
    for i in range(len(noon)):
        if noon[i]["mge"] is None:
            pass
        elif abs(noon[i]["mge"] - 12.0) > 0.1 or abs(night[i]["mge"] - 0.0) > 0.1:
            err(f"Welt {i + 1}: MGE-Uhr mittags {noon[i]['mge']:.2f}, nachts {night[i]['mge']:.2f}; erwartet 12 und 0")
        # 6 s Spieluhr = +0,06 h (40-Minuten-Tag); liefe MGE zusätzlich selbst (0,0167 h/s), wären es +0,16 h
        if noon[i]["mge"] is not None and abs((late[i]["mge"] - noon[i]["mge"]) - 0.06) > 0.02:
            err(f"Welt {i + 1}: MGE-Uhr lief in 6 s von {noon[i]['mge']:.3f} auf {late[i]['mge']:.3f} – erwartet +0,06 h (nur die Spieluhr)")
        if abs(noon[i]["dvs"] - 12.0) > 0.1 or abs(night[i]["dvs"] - 0.0) > 0.1:
            err(f"Welt {i + 1}: DVS-Uhr mittags {noon[i]['dvs']:.2f}, nachts {night[i]['dvs']:.2f}; erwartet 12 und 0")
        if not noon[i]["sun_h"] > 0.5 or night[i]["sun_h"] > 0.0:
            err(f"Welt {i + 1}: Sonnenhöhe mittags {noon[i]['sun_h']}, nachts {night[i]['sun_h']}; erwartet über 0,5 und 0")
        if not night[i]["moon"] > 0.0:
            err(f"Welt {i + 1}: kein Mondlicht um Mitternacht ({night[i]['moon']})")
        if not foggy[i]["fog"] > noon[i]["fog"] + 0.02:
            err(f"Welt {i + 1}: Nebeldichte im Nebel {foggy[i]['fog']}, klar {noon[i]['fog']}; erwartet mindestens +0.02")
    host().call_method("SetWeather", (tag("Ash.Weather.Clear"),))


STEPS = [(25, start), (28, snap("Mittag")), (34, snap("Mittag +6 s")), (34.5, midnight), (38, snap("Mitternacht")),
         (38.5, fog_noon), (48, snap("Mittag im Nebel")), (48.2, verdict_data), (48.5, None)]


def verdict():
    print("ASH-VALLEYCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


def tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    try:
        t, fn = STEPS[st["step"]]
        if st["t"] < t:
            return
        st["step"] += 1
        if fn:
            fn(None)
        else:
            verdict()
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme in Schritt {st['step']}: {e}")
        verdict()
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-VALLEYCHECK gestartet")
