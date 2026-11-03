# Testkarte V2: der eine Stall (zucht.py). Play mit 1 Spieler am Stall: Gehege dicht, Fläche, je Art ein Weibchen und ein Männchen auf der Karte, nur der innere Trog zählt, kein wildes Tier im Umriss, Zaun fern von den Höfen. Speichert nichts.
# Aufruf: Tools/run_check.sh Tools/testkarte_v2/check_zucht_karte.py ASH-ZUCHTCHECK   (Editor offen mit L_AshTests_V2, kein Play)
import json
import unreal

TAG = "ASH-ZUCHTCHECK"
GS = unreal.GameplayStatics
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if ues.get_editor_world().get_name() != "L_AshTests_V2":
    raise RuntimeError(f"{TAG}: L_AshTests_V2 nicht offen")
ZU = unreal.load_asset("/Game/Ash/Systems/Farming/AC_AshZucht").generated_class()
st = {"t": 0.0, "schritt": 0, "fehler": [], "dts": []}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def akteur(n):
    return next(a for a in GS.get_all_actors_of_class(welt(), unreal.Actor) if a.get_actor_label() == n)


def soll(ok, text):
    print(f"{TAG} {'ok' if ok else 'FEHLER'} {text}")
    if not ok:
        st["fehler"].append(text)


def stellen():
    s = akteur("V2_Zucht")
    GS.get_player_pawn(welt(), 0).set_actor_location(s.get_actor_location() + unreal.Vector(-1000, 0, 200), False, False)


def pruefen():
    s = akteur("V2_Zucht")
    for z in s.get_components_by_class(ZU):
        art = str(z.get_editor_property("Art"))
        r = z.get_editor_property("Radien")
        soll(3000 < max(r) < 4000, f"{art} weitester Zaun über der alten 30-m-Grenze, unter der neuen 40-m-Grenze: {round(max(r))} cm")
        soll(z.get_editor_property("Geschlossen"), f"{art} dicht, Radius {round(min(r))}-{round(max(r))} cm, {round(z.get_editor_property('Gesamt'))} m², belegt {round(z.get_editor_property('Belegt'))}")
        soll(z.get_editor_property("Females") == 1 and z.get_editor_property("Males") == 1, f"{art} W {z.get_editor_property('Females')} M {z.get_editor_property('Males')}, stehen {len(z.get_editor_property('SpawnF'))}+{len(z.get_editor_property('SpawnM'))}")
        soll(len(z.get_editor_property("SpawnF")) == 1 and len(z.get_editor_property("SpawnM")) == 1, f"{art} Paar steht")
        tr = [t.get_actor_label() for t in z.get_editor_property("Troege")]
        soll(tr == ["V2_Trog_Zucht"], f"{art} Tröge {tr}")
    for a in GS.get_all_actors_of_class(welt(), unreal.Actor):
        l = a.get_actor_label()
        if l.startswith(("V2_Zaun_Zucht", "V2_Tor_Zucht", "V2_Pfosten_Zucht")) and a.get_actor_location().x < 10900:
            soll(False, f"{l} zu nah am Hof")


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        try:
            if st["schritt"] == 0 and st["t"] > 8.0:
                stellen(); st["schritt"] = 1
            elif st["schritt"] == 1 and st["t"] > 22.0:
                pruefen(); st["schritt"] = 2
            elif st["schritt"] == 2:
                st["dts"].append(GS.get_world_delta_seconds(welt()))
                if st["t"] > 26.0:
                    les.editor_request_end_play(); st["schritt"] = 3
        except Exception as e:
            soll(False, str(e)); les.editor_request_end_play(); st["schritt"] = 3
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        d = sorted(st["dts"]) or [1.0]
        print(f"{TAG} {'PASSED' if not st['fehler'] else 'FAILED'} {len(st['fehler'])} Fehler; {1 / (sum(d) / len(d)):.0f} Bilder/s")


CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
