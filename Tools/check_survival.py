# Prüfung Paket 6 (Temperatur der Spielfigur), läuft im Editor über Tools/ue_remote.py auf der Testkarte L_AshTests.
# Vorher den Editor in den Vordergrund holen (Tools/editor_foreground.ps1). Startet Play, misst, beendet Play.
# Ergebnis im Log: "ASH-SURVIVALCHECK PASSED" oder "ASH-SURVIVALCHECK FAILED: ..."
# Geprüft wird (Bauteil AshTemperature an BP_AshPlayerCharacter, rechnet einmal je Sekunde auf dem Host):
#   - Jede Figur hat das Bauteil; am Herbsttag ohne Kleidung pendelt sich die Körpertemperatur bei 45,5 ein.
#   - Regennacht: die Temperatur fällt; unter 30 "kalt" (Effekt Ash_Cold, langsamer), unter 15 "frierend" (zusätzlich
#     Ash_Freezing, kostet Leben). Der Zustand kommt beim Mitspieler an. Wird es wärmer, enden die Effekte.
#   - Lagerfeuer: brennend wärmt es in der Nähe (25 Punkte direkt am Feuer, 0 ab 6 m), aus wärmt es nicht.
#   - Dach über dem Kopf zählt als geschützt.
#   - Ohne Wettermanager: keine Fehler, Basis 15 °C, Warnung "Ash: no weather manager" genau einmal.
# Der Test speichert nichts. Nicht geprüft: Kleidung (Isolation) – dafür braucht die Figur Ausrüstung aus dem Inventar.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
CHAR = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
COMP = "/Game/Ash/Systems/Survival/AC_AshTemperature"
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
FIRE = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire"
# vom Lagerfeuer gebundenes Ereignis des Brennstoff-Bauteils (setzt TurnedOn, ohne dass Brennstoff im Behälter liegt)
# (Name aus der Asset-Datei gelesen: grep -a -o "BndEvt__[A-Za-z0-9_]*" BP_Building_Campfire.uasset)
FIRE_ON = "BndEvt__FuelGeneratorComponent_K2Node_ComponentBoundEvent_2_OnTurnedOn__DelegateSignature"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
missing = [p for p in (COMP, MANAGER) if not eal.does_asset_exist(p)]
if missing:
    raise RuntimeError("ASH-SURVIVALCHECK FAILED: Assets fehlen: " + ", ".join(missing))
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-SURVIVALCHECK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-SURVIVALCHECK: ungespeicherte Karten-Änderungen ({dirty}) – erst speichern oder verwerfen")
    les.load_level(MAP)
char_cls = unreal.load_asset(CHAR).generated_class()
mgr_cls = unreal.load_asset(MANAGER).generated_class()
fire_cls = unreal.load_asset(FIRE).generated_class()
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}


def err(text):
    st["errs"].append(text)


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def tag_name(t):
    return t.export_text().split('"')[1] if '"' in t.export_text() else ""


def worlds():
    """Host-Welt zuerst (die mit GameMode), dann Mitspieler."""
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def manager():
    found = list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], mgr_cls))
    return found[0] if found else None


def chars(w):
    return list(unreal.GameplayStatics.get_all_actors_of_class(w, char_cls))


def host_char(w=None):
    """Die Figur des Hosts – in der Host-Welt die lokal gesteuerte, in der Mitspieler-Welt die nicht lokal gesteuerte."""
    w = w or worlds()[0]
    own = unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn()
    if w == worlds()[0]:
        return own
    others = [c for c in chars(w) if c != own]
    return others[0] if others else None


def part(ch, name):
    for c in ch.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == name:
            return c
    return None


def temp(ch):
    return part(ch, "AshTemperature")


def effects(ch):
    asc = part(ch, "AbilitySystemComponent")
    return sorted(str(e.get_editor_property("EffectHandle").row_name) for e in asc.get_editor_property("ActiveStatusEffects") if e)


def read(ch):
    c = temp(ch)
    return {"body": c.get_editor_property("BodyTemperature"), "state": tag_name(c.get_editor_property("TemperatureState")),
            "target": c.get_editor_property("TargetTemperature")}


def start(_):
    ws = worlds()
    for i, w in enumerate(ws):
        cs = chars(w)
        if len(cs) != len(ws):
            err(f"Welt {i + 1}: {len(cs)} Figuren, erwartet {len(ws)}")
        for c in cs:
            if not temp(c):
                err(f"Welt {i + 1}: {c.get_name()} hat kein Bauteil AshTemperature")
    if st["errs"]:
        raise RuntimeError("Grundaufbau fehlt")
    ch = host_char()
    ch.set_actor_location(unreal.Vector(300.0, -900.0, 100.0), False, True)   # freie Fläche, weit weg vom Lagerfeuer
    manager().call_method("SetTimeOfDay", (12.0,))
    manager().call_method("SetWeather", (tag("Ash.Weather.Clear"),))
    print(f"ASH-SURVIVALCHECK Welten: {len(ws)} | Start: {read(ch)}")


def day_check(_):
    v = read(host_char())
    print(f"ASH-SURVIVALCHECK Herbsttag: {v}")
    if abs(v["target"] - 45.5) > 0.1 or abs(v["body"] - 45.5) > 1.5 or v["state"] != "Ash.Temperature.Normal":
        err(f"Herbsttag ohne Kleidung: {v}, erwartet Ziel 45.5, Körper ca. 45.5, Normal")
    if effects(host_char()):
        err(f"Herbsttag: Effekte {effects(host_char())}, erwartet keine")
    st["m"]["speed"] = host_char().character_movement.max_walk_speed


def night_rain(body):
    def f(_):
        manager().call_method("SetTimeOfDay", (23.0,))
        manager().call_method("SetWeather", (tag("Ash.Weather.Rain"),))
        temp(host_char()).call_method("ForceBodyTemperature", (body,))
        st["m"]["health"] = host_char().get_editor_property("Health")
    return f


def state_check(name, state, want_effects, slower=None, hurt=None):
    def f(_):
        ch = host_char()
        v, eff, speed, health = read(ch), effects(ch), ch.character_movement.max_walk_speed, ch.get_editor_property("Health")
        print(f"ASH-SURVIVALCHECK {name}: {v} Effekte {eff} Tempo {speed:.0f} Leben {health:.1f}")
        if v["state"] != state or eff != sorted(want_effects):
            err(f"{name}: Zustand {v['state']}, Effekte {eff}; erwartet {state}, {sorted(want_effects)}")
        if slower is True and not speed < st["m"]["speed"] - 50:
            err(f"{name}: Tempo {speed:.0f}, erwartet deutlich unter {st['m']['speed']:.0f}")
        if slower is False and abs(speed - st["m"]["speed"]) > 5:
            err(f"{name}: Tempo {speed:.0f}, erwartet wieder {st['m']['speed']:.0f}")
        if hurt is True and not health < st["m"]["health"] - 1.5:
            err(f"{name}: Leben {health:.1f}, vorher {st['m']['health']:.1f} – erwartet Schaden durch Frieren")
        for i, w in enumerate(worlds()[1:]):
            remote = read(host_char(w))
            print(f"ASH-SURVIVALCHECK {name} beim Mitspieler: {remote}")
            if remote["state"] != state or abs(remote["body"] - v["body"]) > 2.5:
                err(f"{name}: beim Mitspieler {remote}, auf dem Host {v}")
    return f


def warm(_):
    manager().call_method("SetTimeOfDay", (12.0,))
    manager().call_method("SetWeather", (tag("Ash.Weather.Clear"),))
    temp(host_char()).call_method("ForceBodyTemperature", (29.0,))


def fire(w=None):
    return list(unreal.GameplayStatics.get_all_actors_of_class(w or worlds()[0], fire_cls))[0]


def to_fire(_):
    f, ch = fire(), host_char()
    loc = f.get_actor_location()
    ch.set_actor_location(unreal.Vector(loc.x - 200.0, loc.y, 100.0), False, True)   # 2 m neben dem Feuer
    st["m"]["heat_off"] = temp(ch).call_method("GetHeatFromSources")
    f.call_method(FIRE_ON)
    temp(ch).call_method("ForceBodyTemperature", (60.0,))


def fire_check(_):
    ch = host_char()
    heat, v = temp(ch).call_method("GetHeatFromSources"), read(ch)
    dist = (fire().get_actor_location() - ch.get_actor_location()).length()
    want = 25.0 * (1.0 - dist / 600.0)
    print(f"ASH-SURVIVALCHECK Lagerfeuer: aus {st['m']['heat_off']}, an {heat:.1f} (Abstand {dist:.0f} cm, erwartet {want:.1f}), {v}")
    if abs(st["m"]["heat_off"]) > 0.01:
        err(f"Lagerfeuer aus wärmt mit {st['m']['heat_off']}, erwartet 0")
    if not fire().get_editor_property("TurnedOn"):
        err("Lagerfeuer ließ sich im Test nicht anzünden")
    elif abs(heat - want) > 1.5 or abs(v["target"] - (45.5 + heat)) > 0.2 or v["body"] < 60.2:
        err(f"Lagerfeuer an: Wärme {heat:.1f} (erwartet {want:.1f}), {v} – erwartet Ziel {45.5 + want:.1f} und steigende Temperatur")


def shelter_check(_):
    ch = host_char()
    ch.set_actor_location(unreal.Vector(300.0, -900.0, 100.0), False, True)
    open_air = temp(ch).call_method("IsSheltered")
    roofs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.StaticMeshActor) if a.actor_has_tag("AshTestRoof")]
    if not roofs:
        err("Testdach (Tag AshTestRoof) fehlt auf der Karte")
        return
    loc = roofs[0].get_actor_location()
    ch.set_actor_location(unreal.Vector(loc.x, loc.y, 100.0), False, True)
    under = temp(ch).call_method("IsSheltered")
    print(f"ASH-SURVIVALCHECK Dach: im Freien {open_air}, unter dem Testdach {under}")
    if open_air or not under:
        err(f"IsSheltered im Freien {open_air}, unter dem Dach {under}; erwartet False/True")
    ch.set_actor_location(unreal.Vector(300.0, -900.0, 100.0), False, True)


def no_manager(_):
    manager().destroy_actor()
    temp(host_char()).call_method("ForceBodyTemperature", (50.0,))


def no_manager_check(_):
    c = temp(host_char())
    v, warned = read(host_char()), c.get_editor_property("bWarnedNoManager")
    print(f"ASH-SURVIVALCHECK ohne Wettermanager: {v}, gewarnt {warned}")
    if manager() is not None or abs(v["target"] - 50.0) > 0.1 or abs(v["body"] - 50.0) > 0.1 or not warned:
        err(f"ohne Wettermanager: {v}, gewarnt {warned}; erwartet Ziel 50, Körper 50, gewarnt True")


STEPS = [(12, start), (19, day_check),
         (19.5, night_rain(31.0)), (23.5, state_check("kalt", "Ash.Temperature.Cold", ["Ash_Cold"], slower=True)),
         (24, night_rain(16.0)), (30, state_check("frierend", "Ash.Temperature.Freezing", ["Ash_Cold", "Ash_Freezing"], slower=True, hurt=True)),
         (30.5, warm), (35, state_check("wieder warm", "Ash.Temperature.Normal", [], slower=False)),
         (35.5, to_fire), (40, fire_check),
         (40.5, shelter_check),
         (41, no_manager), (45, no_manager_check),
         (45.5, None)]


def verdict():
    print("ASH-SURVIVALCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


def tick(dt):
    st["t"] += dt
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
print("ASH-SURVIVALCHECK gestartet")
