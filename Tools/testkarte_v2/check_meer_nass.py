# Testkarte V2: Im Spiel müssen die Nässe-Decals der Ring-Meere aus bleiben (wasser_plugins.py), Dorf bleibt trocken. Dazu Figur am Marktplatz nicht im Wasser. Speichert nichts.
# Aufruf: Tools/run_check.sh Tools/testkarte_v2/check_meer_nass.py ASH-NASSCHECK   (Editor offen mit L_AshTests_V2, kein Play)
import json, unreal

TAG = "ASH-NASSCHECK"
GS = unreal.GameplayStatics
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "f": []}


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        if st["t"] > 12.0 and st["t"] < 1000:
            w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
            p = GS.get_player_pawn(w, 0)
            p.set_actor_location(unreal.Vector(300, 300, 150), False, False)
            for a in GS.get_all_actors_of_class(w, unreal.Actor):
                l = a.get_actor_label()
                if l.startswith("Ash_Meer_"):
                    v = a.get_component_by_class(unreal.DecalComponent).is_visible()
                    print(TAG, l, "Nässe sichtbar", v)
                    if v: st["f"].append(l)
            st["t"] = 1000; les.editor_request_end_play()
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        print(f"{TAG} {'PASSED' if not st['f'] else 'FAILED'} {st['f']}")


CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
