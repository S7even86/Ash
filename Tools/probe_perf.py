# Leistungs-Sonde (nur messen): Play auf L_AshTests mit 1 Spieler, nach 8 s Einschwingen 10 s lang Bildzeit (Mittel, 95-%-Wert,
# schlechtestes Bild) aus der Spielzeit je Bild; dazu alle Actors/Bauteile mit eingeschaltetem Tick, gruppiert nach Klasse
# (Anzahl, wie viele ohne Tick-Abstand = jedes Bild). Editor vorher in den Vordergrund (run_check macht das).
# Aufruf: Tools/run_check.sh Tools/probe_perf.py ASH-PERF   (Editor offen, kein Play)
import json
import unreal

TAG = "ASH-PERF"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
import os
_cf = "G:/Game/Ash/Saved/probe_perf_cmds.txt"   # zusätzliche Konsolenbefehle für Versuche (eine Zeile, mit ; getrennt; wird gelöscht)
EXTRA = [c for c in open(_cf, encoding="utf-8").read().split(";") if c.strip()] if os.path.exists(_cf) else []
if os.path.exists(_cf):
    os.remove(_cf)
print(f"{TAG} Versuch: {EXTRA or 'Grundlage'}")
# Versuchs-Schalter (keine Konsolenbefehle): ash.players2 = 2 Spieler; ash.jessnotick = unsichtbare ESRPG-Teile der Banditen ohne Tick
PLAYERS = 2 if "ash.players2" in EXTRA else 1
JESS_NOTICK = "ash.jessnotick" in EXTRA
EXTRA = [c for c in EXTRA if not c.startswith("ash.")]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": PLAYERS})))
# jeder Lauf erst auf den Ausgangsstand (Konsolenwerte bleiben sonst über Läufe stehen), dann der Versuch
BASE = ("t.MaxFPS 0", "r.VSync 0", "t.UnsteadyFrameRate 1", "r.ScreenPercentage 100", "r.Lumen.DiffuseIndirect.Allow 1",
        "r.Lumen.Reflections.Allow 1", "r.Shadow.Virtual.Enable 1", "r.HairStrands.Enable 1", "r.Nanite 1")
st = {"t": 0.0, "dts": [], "done": False}


def world():
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    return ws[0] if ws else None


def report_ticks():
    w = world()
    actors, comps = {}, {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        try:
            if a.is_actor_tick_enabled():
                k = a.get_class().get_name()
                n, every = actors.get(k, (0, 0))
                actors[k] = (n + 1, every + (1 if a.get_actor_tick_interval() <= 0.0 else 0))
            for c in a.get_components_by_class(unreal.ActorComponent):
                if c.is_component_tick_enabled():
                    k = c.get_class().get_name()
                    n, every = comps.get(k, (0, 0))
                    comps[k] = (n + 1, every + (1 if c.get_component_tick_interval() <= 0.0 else 0))
        except Exception:
            pass
    top = lambda d: sorted(d.items(), key=lambda kv: -kv[1][1])[:25]
    print(f"{TAG} Actors mit Tick: {sum(v[0] for v in actors.values())} (jedes Bild {sum(v[1] for v in actors.values())})")
    for k, (n, e) in top(actors):
        print(f"{TAG}   Actor {k}: {n} (jedes Bild {e})")
    print(f"{TAG} Bauteile mit Tick: {sum(v[0] for v in comps.values())} (jedes Bild {sum(v[1] for v in comps.values())})")
    for k, (n, e) in top(comps):
        print(f"{TAG}   Bauteil {k}: {n} (jedes Bild {e})")


def tick(dt):
    st["t"] += dt
    w = world()
    if w and not st.get("uncapped"):
        # ohne Bildbremse messen (Editor/VSync deckeln sonst bei ~60 fps); wird nach Play nicht zurückgesetzt – Editor-Standard
        for cmd in BASE + tuple(EXTRA):
            unreal.SystemLibrary.execute_console_command(w, cmd)
        st["uncapped"] = True
    if w and JESS_NOTICK and 3.0 <= st["t"] and not st.get("jess"):
        st["jess"] = True
        n = 0
        for ww in unreal.EditorLevelLibrary.get_pie_worlds(False):
            for a in unreal.GameplayStatics.get_all_actors_of_class(ww, unreal.Character):
                if "Bandit" not in a.get_class().get_name():
                    continue
                main = a.get_editor_property("mesh")
                for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
                    if c != main and not c.component_has_tag("AshBanditMesh"):
                        c.set_component_tick_enabled(False)
                        n += 1
        print(f"{TAG} Tick aus bei {n} unsichtbaren Banditen-Teilen")
    if w and 8.0 <= st["t"] < 18.0:
        st["dts"].append(unreal.GameplayStatics.get_world_delta_seconds(w))
    if w and st["t"] >= 18.0 and not st["done"]:
        st["done"] = True
        d = sorted(st["dts"])
        if d:
            mean = sum(d) / len(d)
            print(f"{TAG} Bilder {len(d)}: Mittel {mean * 1000:.1f} ms ({1 / mean:.0f} fps), 95 % {d[int(len(d) * 0.95) - 1] * 1000:.1f} ms, "
                  f"schlechtestes {d[-1] * 1000:.1f} ms")
        report_ticks()
        les.editor_request_end_play()
    if st["done"] and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
        print(f"{TAG} PASSED (nur Messung)")


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
