# Testkarte V2: gemalter Mischwald (wald_malen.py). Play mit 1 Spieler: Eiche, Buche und Fichte anfassen (SpawnTree wie ein Axthieb), einen Ast
# aufnehmen (Interact wie die Annäherung): Instanz weg, Baum-Actor da. Dazu 3 s Bildrate am Prüfpunkt mit Blick in den Wald. Speichert nichts.
# Aufruf: Tools/run_check.sh Tools/testkarte_v2/check_wald.py ASH-WALDCHECK   (Editor offen mit L_AshTests_V2, kein Play)
import json
import unreal

TAG = "ASH-WALDCHECK"
RES = "/Game/Ash/Items/Resources/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if ues.get_editor_world().get_name() != "L_AshTests_V2":
    raise RuntimeError(f"{TAG}: L_AshTests_V2 nicht offen")
FLAECHE = [(1200, 5700, 7300, 8100), (3700, 5700, 8100, 9150)]
ARTEN = [("Eiche", "FT_AshTree_Oak", "SpawnTree"), ("Buche", "FT_AshTree_Beech", "SpawnTree"), ("Fichte", "FT_AshTree_Spruce", "SpawnTree"), ("Ast", "FT_AshCollectable_Branch_A", "Interact")]
fts = [a.split(".")[0] for a in unreal.EditorAssetLibrary.list_assets(RES, recursive=False) if "/FT_Ash" in a]
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "schritt": 0, "fehler": [], "dts": []}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def instanzen(praefix):
    o = []
    klassen = {unreal.load_asset(p).get_editor_property("component_class") for p in fts if p.split("/")[-1].startswith(praefix) and "SpruceValley" not in p}
    for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), unreal.InstancedFoliageActor):
        for k in klassen:
            for c in a.get_components_by_class(k):
                for i in range(c.get_instance_count()):
                    l = c.get_instance_transform(i, True).translation
                    if any(x0 <= l.x <= x1 and y0 <= l.y <= y1 for x0, x1, y0, y1 in FLAECHE):
                        o.append((c, i))
    return o


def anfassen():
    st["vorher"] = {}
    for name, praefix, methode in ARTEN:
        ist = instanzen(praefix)
        st["vorher"][name] = len(ist)
        if not ist:
            st["fehler"].append(f"{name}: keine Instanz im Wald"); continue
        c, i = ist[0]
        r = c.call_method(methode, (i,))
        print(f"{TAG} {name}: {len(ist)} Instanzen, angefasst, ergibt {r}")
        if methode == "SpawnTree" and not (r and "AshTree" in r.get_class().get_name()):
            st["fehler"].append(f"{name}: kein Baum-Actor")


def nachsehen():
    for name, praefix, _ in ARTEN:
        n = len(instanzen(praefix))
        print(f"{TAG} {name}: danach {n} Instanzen")
        if name in st["vorher"] and st["vorher"][name] and n != st["vorher"][name] - 1:
            st["fehler"].append(f"{name}: {st['vorher'][name]} -> {n}, erwartet eine weniger")


def stellen():
    p = [a for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), PC) if a.is_locally_controlled()][0]
    p.set_actor_location(unreal.Vector(4800, 7050, 300), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-3.0, yaw=100))


SCHRITTE = [(10.0, anfassen), (13.0, nachsehen), (14.0, stellen)]


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        try:
            if st["schritt"] < len(SCHRITTE) and st["t"] > SCHRITTE[st["schritt"]][0]:
                SCHRITTE[st["schritt"]][1](); st["schritt"] += 1
            elif st["t"] > 16.0:
                st["dts"].append(unreal.GameplayStatics.get_world_delta_seconds(welt()))
            if st["t"] > 19.0:
                les.editor_request_end_play()
        except Exception as e:
            print(f"{TAG} FEHLER {e}"); st["fehler"].append(str(e)); les.editor_request_end_play()
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        d = sorted(st["dts"]) or [1.0]
        print(f"{TAG} {'PASSED' if not st['fehler'] else 'FAILED'} {st['fehler']}; im Wald {1 / (sum(d) / len(d)):.0f} Bilder/s, langsamste 5 % {1 / d[int(len(d) * 0.95) - 1]:.0f}")


CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
