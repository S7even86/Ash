# Prüfung Paket 6 (Temperatur der Spielfigur), läuft im Editor über Tools/ue_remote.py auf der Testkarte L_AshTests.
# Vorher den Editor in den Vordergrund holen (Tools/editor_foreground.ps1). Startet Play, misst, beendet Play.
# Ergebnis im Log: "ASH-SURVIVALCHECK PASSED" oder "ASH-SURVIVALCHECK FAILED: ..."
# Geprüft wird (Bauteil AshTemperature an BP_AshPlayerCharacter, rechnet einmal je Sekunde auf dem Host):
#   - Jede Figur hat das Bauteil; am Herbsttag ohne Kleidung pendelt sich die Körpertemperatur bei 45,5 ein.
#   - Regennacht: die Temperatur fällt; unter 30 "kalt" (Effekt Ash_Cold, langsamer), unter 15 "frierend" (zusätzlich
#     Ash_Freezing, kostet Leben). Der Zustand kommt beim Mitspieler an. Wird es wärmer, enden die Effekte.
#   - Lagerfeuer: brennend wärmt es in der Nähe (25 Punkte direkt am Feuer, 0 ab 6 m), aus wärmt es nicht.
#   - Dach über dem Kopf zählt als geschützt.
#   - Regen löscht ein brennendes Lagerfeuer im Freien, das Lagerfeuer unter dem Testdach brennt weiter.
#   - Anzeige (WBP_AshSurvivalInfo, oben rechts): in jedem Fenster genau eine, mit Tag/Uhrzeit/Wetter, Luft- und gefühlter
#     Temperatur in °C (gefühlt = 15 + (Körperwert − 50) / 1,5) und Müdigkeit der eigenen Figur. Verliert die Figur die
#     Steuerung (Tod, neue Figur), verschwindet ihre Anzeige; die neue Figur hat wieder genau eine (Befund S7even 30.09.).
#   - Wärme: auch Standfackel (und Wand-, Hand- und geworfene Fackel, Ofen) wärmen, schwächer als das Lagerfeuer.
#   - Müdigkeit (Bauteil AshFatigue): +4 je Spielstunde; über 80 Effekt Ash_Exhausted (Ausdauer-Maximum −30).
#   - Schlafen: ein Spieler allein überspringt die Nacht nicht; schlafen alle, ist es 6 Uhr am nächsten Tag, alle sind
#     wach, Bett erholt voll, Schlafrolle 30 %. Am Tag wird keine Zeit übersprungen. E an der Schlafrolle legt schlafen,
#     Bewegen weckt auf.
#   - Konsole (Tests von Hand, Fenster des Hosts): "ke * ForceFatigue 85" und "ke * ForceBodyTemperature 20" wirken auf
#     alle Figuren.
#   - Ohne Wettermanager: keine Fehler, Basis 15 °C, Warnung "Ash: no weather manager" genau einmal.
# Der Test speichert nichts. Nicht geprüft: Kleidung (Isolation) – dafür braucht die Figur Ausrüstung aus dem Inventar.
import re
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
TORCH = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Decorations/Torches/BP_Building_StandingTorch"
CHAR = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
COMP = "/Game/Ash/Systems/Survival/AC_AshTemperature"
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
FIRE = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire"
ITEMS_LIB = "/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_ItemsLibrary"
ITEMS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
HUD = "/Game/Ash/UI/WBP_AshSurvivalInfo"
missing = [p for p in (COMP, MANAGER, HUD) if not eal.does_asset_exist(p)]   # (im Play antwortet EditorAssetLibrary nicht)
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
hud_cls = unreal.load_asset(HUD).generated_class()
torch_cls = unreal.load_asset(TORCH).generated_class()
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
    # Wärme, die die Figur selbst mitbringt (Fackel in der Hand); alle Erwartungen rechnen sie mit ein
    st["m"]["own_heat"] = temp(ch).call_method("GetHeatFromSources")
    print(f"ASH-SURVIVALCHECK Welten: {len(ws)} | Start: {read(ch)} | eigene Wärme (Fackel in der Hand) {st['m']['own_heat']:.1f}")


def day_check(_):
    v = read(host_char())
    print(f"ASH-SURVIVALCHECK Herbsttag: {v}")
    want = 45.5 + st["m"]["own_heat"]
    if abs(v["target"] - want) > 0.3 or abs(v["body"] - want) > 1.5 or v["state"] != "Ash.Temperature.Normal":
        err(f"Herbsttag ohne Kleidung: {v}, erwartet Ziel {want:.1f}, Körper ca. {want:.1f}, Normal")
    if effects(host_char()):
        err(f"Herbsttag: Effekte {effects(host_char())}, erwartet keine")
    st["m"]["speed"] = host_char().character_movement.max_walk_speed


def hud_check(_):
    for i, w in enumerate(worlds()):
        widgets = list(unreal.WidgetLibrary.get_all_widgets_of_class(w, hud_cls, True))
        if len(widgets) != 1:
            err(f"Welt {i + 1}: {len(widgets)} Anzeigen WBP_AshSurvivalInfo, erwartet genau 1")
            continue
        texts = {n: str(widgets[0].get_editor_property(n).get_text()) for n in ("ClockText", "TempText", "FatigueText")}
        own = unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn()
        body, tired = temp(own).get_editor_property("BodyTemperature"), round(part(own, "AshFatigue").get_editor_property("Fatigue"))
        felt = 15.0 + (body - 50.0) / 1.5
        nums = [int(n) for n in re.findall(r"-?\d+", texts["TempText"])]
        print(f"ASH-SURVIVALCHECK Anzeige Welt {i + 1}: {texts} (Körperwert {body:.1f} = gefühlt {felt:.1f} °C, Müdigkeit {tired})")
        if not texts["ClockText"].startswith("Tag ") or "12:" not in texts["ClockText"] or "klar" not in texts["ClockText"]:
            err(f"Welt {i + 1}: Uhr-Zeile '{texts['ClockText']}', erwartet 'Tag N, 12:MM – klar'")
        if "°C" not in texts["TempText"] or len(nums) < 2 or abs(nums[0] - 12) > 1 or abs(nums[1] - felt) > 1 or str(tired) not in texts["FatigueText"]:
            err(f"Welt {i + 1}: Anzeige {texts}, erwartet 'Luft 12 °C · gefühlt {felt:.0f} °C' und Müdigkeit {tired}")


def hud_count(w=None):
    return len(list(unreal.WidgetLibrary.get_all_widgets_of_class(w or worlds()[0], hud_cls, True)))


def hud_unpossess(_):
    """Wie beim Tod: die Figur verliert die Steuerung (ESRPG lässt den Körper liegen)."""
    pc = unreal.GameplayStatics.get_player_controller(worlds()[0], 0)
    st["m"]["pawn"] = pc.get_controlled_pawn()
    pc.un_possess()


def hud_unpossess_check(_):
    n = hud_count()
    print(f"ASH-SURVIVALCHECK Anzeige ohne gesteuerte Figur: {n}")
    if n != 0:
        err(f"Anzeige bleibt stehen, wenn die Figur die Steuerung verliert ({n} Stück) – so überlagern sich nach dem Tod zwei Anzeigen")
    unreal.GameplayStatics.get_player_controller(worlds()[0], 0).possess(st["m"]["pawn"])


def hud_repossess_check(_):
    n = hud_count()
    print(f"ASH-SURVIVALCHECK Anzeige nach neuer Steuerung: {n}")
    if n != 1:
        err(f"nach dem erneuten Übernehmen {n} Anzeigen, erwartet genau 1")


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


def light(f):
    """Lagerfeuer wie ein Spieler anzünden: Holz in den Behälter legen, dann der An-Knopf (TryTurnOn_BPI)."""
    if f.get_editor_property("TurnedOn"):
        return
    lib = unreal.get_default_object(unreal.load_asset(ITEMS_LIB).generated_class())
    wood = lib.call_method("MakeItemByHandle", kwargs=dict(
        item_handle=unreal.DataTableRowHandle(data_table=unreal.load_asset(ITEMS), row_name="Component_Wood"),
        amount=5, charges=-1, durability=-1.0, decay=-1.0, world_context=worlds()[0]))
    part(f, "ContainerComponent").call_method("TryAddItem", (wood,))
    f.call_method("TryTurnOn_BPI")


def fires(w=None):
    """(Lagerfeuer im Freien, Lagerfeuer unter dem Testdach) – das überdachte ist das nächste am Dach."""
    w = w or worlds()[0]
    roof = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.actor_has_tag("AshTestRoof")][0]
    found = sorted(unreal.GameplayStatics.get_all_actors_of_class(w, fire_cls),
                   key=lambda f: (f.get_actor_location() - roof.get_actor_location()).length())
    return found[-1], found[0]


def fire(w=None):
    return fires(w)[0]


def rain_on_fires(_):
    open_fire, roofed = fires()
    if len({open_fire, roofed}) < 2:
        err("für den Regen-Test braucht die Testkarte zwei Lagerfeuer (eins unter dem Testdach)")
        return
    for f in (open_fire, roofed):
        light(f)
    manager().call_method("SetWeather", (tag("Ash.Weather.Clear"),))
    manager().call_method("ExtinguishFiresInRain")
    dry = (open_fire.get_editor_property("TurnedOn"), roofed.get_editor_property("TurnedOn"))
    manager().call_method("SetWeather", (tag("Ash.Weather.Rain"),))
    manager().call_method("ExtinguishFiresInRain")
    wet = (open_fire.get_editor_property("TurnedOn"), roofed.get_editor_property("TurnedOn"))
    print(f"ASH-SURVIVALCHECK Regen aufs Feuer (im Freien, unter Dach): klar {dry}, Regen {wet}")
    if dry != (True, True) or wet != (False, True):
        err(f"Lagerfeuer (im Freien, unter Dach) brennt: bei klarem Wetter {dry}, bei Regen {wet}; erwartet (True, True) / (False, True)")
    manager().call_method("SetWeather", (tag("Ash.Weather.Clear"),))


def to_fire(_):
    f, ch = fire(), host_char()
    loc = f.get_actor_location()
    ch.set_actor_location(unreal.Vector(loc.x - 200.0, loc.y, 100.0), False, True)   # 2 m neben dem Feuer
    st["m"]["heat_off"] = temp(ch).call_method("GetHeatFromSources")
    light(f)
    temp(ch).call_method("ForceBodyTemperature", (60.0,))


def fire_check(_):
    ch = host_char()
    heat, v = temp(ch).call_method("GetHeatFromSources"), read(ch)
    dist = (fire().get_actor_location() - ch.get_actor_location()).length()
    want = 25.0 * (1.0 - dist / 600.0)
    print(f"ASH-SURVIVALCHECK Lagerfeuer: aus {st['m']['heat_off']}, an {heat:.1f} (Abstand {dist:.0f} cm, erwartet {want:.1f}), {v}")
    if abs(st["m"]["heat_off"] - st["m"]["own_heat"]) > 0.3:
        err(f"Lagerfeuer aus wärmt mit {st['m']['heat_off'] - st['m']['own_heat']:.1f}, erwartet 0")
    if not fire().get_editor_property("TurnedOn"):
        err("Lagerfeuer ließ sich im Test nicht anzünden")
    elif abs(heat - st["m"]["own_heat"] - want) > 1.5 or abs(v["target"] - (45.5 + heat)) > 0.3 or v["body"] < 60.2:
        err(f"Lagerfeuer an: Wärme {heat:.1f} (erwartet {want:.1f}), {v} – erwartet Ziel {45.5 + want:.1f} und steigende Temperatur")


def torch_heat(_):
    torches = list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], torch_cls))
    if not torches:
        err("keine Standfackel auf der Testkarte (Tools/setup_paket6.py)")
        return
    t, ch = torches[0], host_char()
    loc = t.get_actor_location()
    ch.set_actor_location(unreal.Vector(loc.x - 100.0, loc.y, 100.0), False, True)
    st["m"]["torch_off"] = temp(ch).call_method("GetHeatFromSources")
    if not t.call_method("IsTurnedOn_BPI"):
        t.call_method("TryTurnOn_BPI")


def torch_check(_):
    t, ch = list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], torch_cls))[0], host_char()
    on, heat = t.call_method("IsTurnedOn_BPI"), temp(ch).call_method("GetHeatFromSources")
    dist = (t.get_actor_location() - ch.get_actor_location()).length()
    want = 8.0 * (1.0 - dist / 250.0)
    print(f"ASH-SURVIVALCHECK Standfackel: an {on}, Wärme aus {st['m']['torch_off']:.1f} / an {heat:.1f} (Abstand {dist:.0f} cm, erwartet {want:.1f})")
    if not on:
        err("Standfackel ließ sich im Test nicht anzünden")
    elif abs(heat - st["m"]["torch_off"] - want) > 1.0:
        err(f"Standfackel wärmt mit {heat - st['m']['torch_off']:.1f}, erwartet {want:.1f} (8 am Feuer, 0 ab 2,5 m)")
    t.call_method("TryTurnOff_BPI")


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


def console(_):
    w = worlds()[0]
    unreal.SystemLibrary.execute_console_command(w, "ke * ForceFatigue 85")
    unreal.SystemLibrary.execute_console_command(w, "ke * ForceBodyTemperature 20")


def console_check(_):
    tired = [fat(c).get_editor_property("Fatigue") for c in all_chars()]
    body = [temp(c).get_editor_property("BodyTemperature") for c in all_chars()]
    print(f"ASH-SURVIVALCHECK Konsole: Müdigkeit {tired}, Körper {body}")
    if any(abs(v - 85.0) > 0.01 for v in tired) or any(abs(v - 20.0) > 1.5 for v in body):
        err(f"Konsole: Müdigkeit {tired}, Körper {body}; erwartet überall 85 und ca. 20 (die Temperatur läuft sofort weiter)")
    for c in all_chars():
        fat(c).call_method("ForceFatigue", (10.0,))


def no_manager(_):
    manager().destroy_actor()
    temp(host_char()).call_method("ForceBodyTemperature", (50.0,))


def no_manager_check(_):
    c = temp(host_char())
    v, warned = read(host_char()), c.get_editor_property("bWarnedNoManager")
    print(f"ASH-SURVIVALCHECK ohne Wettermanager: {v}, gewarnt {warned}, Wärme {c.call_method('GetHeatFromSources'):.2f} "
          f"(Start {st['m']['own_heat']:.2f}) bei {host_char().get_actor_location()}")
    # Wärme hier messen statt den Startwert zu nehmen: die Figur steht nach den Teleports nicht immer am selben Fleck und
    # kann in den Radius der vorher angezündeten Standfackel geraten (+0,6; Befund 03.10., zweimal „52,97 statt 52,4“)
    want = 50.0 + c.call_method("GetHeatFromSources")
    if manager() is not None or abs(v["target"] - want) > 0.3 or abs(v["body"] - want) > 3.0 or not warned:
        err(f"ohne Wettermanager: {v}, gewarnt {warned}; erwartet Ziel {want:.1f}, Körper ca. {want:.1f}, gewarnt True")


# ---------- Müdigkeit und Schlafen (Bauteil AshFatigue) ----------
def fat(ch):
    return part(ch, "AshFatigue")


def all_chars():
    return chars(worlds()[0])


def fatigue_start(_):
    lacking = [c.get_name() for c in all_chars() if not fat(c)]
    if lacking:
        raise RuntimeError(f"Bauteil AshFatigue fehlt an {lacking}")
    host_char().set_actor_location(unreal.Vector(300.0, -900.0, 100.0), False, True)
    manager().call_method("SetWeather", (tag("Ash.Weather.Clear"),))
    manager().call_method("SetTimeOfDay", (9.5,))


def fatigue_hour(_):
    for c in all_chars():
        fat(c).call_method("ForceFatigue", (10.0,))
    manager().call_method("SetTimeOfDay", (9.995,))   # in ca. 0,5 s ist es 10 Uhr


def fatigue_hour_check(_):
    values = [fat(c).get_editor_property("Fatigue") for c in all_chars()]
    print(f"ASH-SURVIVALCHECK Müdigkeit nach einer vollen Stunde: {values}")
    if any(abs(v - 14.0) > 0.01 for v in values):
        err(f"Müdigkeit nach einer Stunde {values}, erwartet überall 14 (10 + 4)")
    st["m"]["energy"] = host_char().get_editor_property("MaxEnergy")
    fat(host_char()).call_method("ForceFatigue", (81.0,))


def exhausted_check(_):
    ch = host_char()
    eff, energy = effects(ch), ch.get_editor_property("MaxEnergy")
    print(f"ASH-SURVIVALCHECK erschöpft: Effekte {eff}, Ausdauer-Maximum {st['m']['energy']} -> {energy}")
    if "Ash_Exhausted" not in eff or abs(energy - (st["m"]["energy"] - 30.0)) > 0.5:
        err(f"Müdigkeit 81: Effekte {eff}, Ausdauer-Maximum {energy}; erwartet Ash_Exhausted und {st['m']['energy'] - 30.0}")
    fat(ch).call_method("ForceFatigue", (50.0,))


def rested_check(_):
    ch = host_char()
    eff, energy = effects(ch), ch.get_editor_property("MaxEnergy")
    if "Ash_Exhausted" in eff or abs(energy - st["m"]["energy"]) > 0.5:
        err(f"Müdigkeit 50: Effekte {eff}, Ausdauer-Maximum {energy}; erwartet kein Ash_Exhausted und {st['m']['energy']}")


def sleep_state(ch):
    f = fat(ch)
    return {"sleeping": f.get_editor_property("bSleeping"), "anim": ch.get_editor_property("IsSleep"),
            "fatigue": round(f.get_editor_property("Fatigue"), 1), "mode": str(ch.character_movement.movement_mode).split(".")[-1].split(":")[0]}


def others():
    return [c for c in all_chars() if c != host_char()]


def night_one_sleeps(_):
    manager().call_method("SetTimeOfDay", (22.0,))
    for c in all_chars():
        fat(c).call_method("ForceFatigue", (100.0,))
    st["m"]["day"] = manager().get_editor_property("DayCount")
    fat(host_char()).call_method("ToggleSleep", (None, 1.0))


def one_sleeps_check(_):
    v, now = sleep_state(host_char()), manager().get_editor_property("TimeOfDay")
    print(f"ASH-SURVIVALCHECK einer schläft: {v}, Uhr {now:.2f}")
    if not v["sleeping"] or not v["anim"] or v["mode"] != "MOVE_NONE":
        err(f"Host schläft nicht richtig: {v} (erwartet sleeping/anim True, Bewegung aus)")
    for w in worlds()[1:]:
        remote = fat(host_char(w)).get_editor_property("bSleeping")
        if not remote:
            err("Mitspieler sieht den Host nicht schlafen")
    if others():
        if not 21.9 < now < 23.0:
            err(f"Uhr {now:.2f}: Zeit wurde übersprungen, obwohl ein Spieler wach ist")
        st["m"]["asleep_at"] = manager().get_editor_property("TimeOfDay")
        for c in others():
            fat(c).call_method("ToggleSleep", (None, 0.3))   # Schlafrolle


def all_sleep_check(_):
    now, day = manager().get_editor_property("TimeOfDay"), manager().get_editor_property("DayCount")
    states = [sleep_state(c) for c in [host_char()] + others()]
    print(f"ASH-SURVIVALCHECK alle schlafen: Uhr {now:.2f}, Tag {st['m']['day']} -> {day}, {states}")
    if not 6.0 <= now < 6.2 or day != st["m"]["day"] + 1:
        err(f"alle schlafen: Uhr {now:.2f}, Tag {day}; erwartet 6 Uhr am Tag {st['m']['day'] + 1}")
    if any(s["sleeping"] or s["anim"] or s["mode"] == "MOVE_NONE" for s in states):
        err(f"nach dem Überspringen nicht alle wach/beweglich: {states}")
    # knapp 8 Stunden: Bett (1,0) erholt 30 je Stunde -> 0; Schlafrolle (0,3) 9 je Stunde -> 100 − 72 = ca. 28
    hours = (6.0 - st["m"].get("asleep_at", 22.0)) % 24.0
    want = [0.0] + [100.0 - 9.0 * hours] * len(others())
    if any(abs(s["fatigue"] - w) > 0.5 for s, w in zip(states, want)):
        err(f"Müdigkeit nach der Nacht {[s['fatigue'] for s in states]}, erwartet {want}")


def day_sleep(_):
    manager().call_method("SetTimeOfDay", (12.0,))
    for c in all_chars():
        fat(c).call_method("ToggleSleep", (None, 1.0))


def day_sleep_check(_):
    now = manager().get_editor_property("TimeOfDay")
    states = [sleep_state(c) for c in all_chars()]
    print(f"ASH-SURVIVALCHECK Schlafen am Mittag: Uhr {now:.2f}, {states}")
    if not 11.9 < now < 12.5 or not all(s["sleeping"] for s in states):
        err(f"Schlafen am Mittag: Uhr {now:.2f}, {states}; erwartet keine übersprungene Zeit und alle schlafend")
    for c in all_chars():
        fat(c).call_method("ToggleSleep", (None, 1.0))   # wieder aufstehen


def bed_interact(_):
    """Die Schlafrolle der Testkarte wie mit der E-Taste benutzen; aufstehen durch Bewegen."""
    states = [sleep_state(c) for c in all_chars()]
    if any(s["sleeping"] for s in states):
        err(f"Aufstehen per ToggleSleep ging nicht: {states}")
    w, ch = worlds()[0], host_char()
    beds = list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_asset("/Game/Ash/Items/BP_AshBedroll").generated_class()))
    if not beds:
        raise RuntimeError("keine Schlafrolle auf der Testkarte (Tools/setup_paket6.py)")
    loc = beds[0].get_actor_location()
    ch.set_actor_location(unreal.Vector(loc.x - 120.0, loc.y, 100.0), False, True)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    beds[0].call_method("TryInteract_BPI", (True, pc))


def bed_check(_):
    v = sleep_state(host_char())
    print(f"ASH-SURVIVALCHECK Schlafrolle benutzt: {v}")
    if not v["sleeping"]:
        err(f"E an der Schlafrolle: {v}, erwartet schlafend")
    st["m"]["move"] = 25   # so viele Bilder lang Bewegungs-Eingabe geben (siehe tick)


def moved_check(_):
    v = sleep_state(host_char())
    print(f"ASH-SURVIVALCHECK nach Bewegungs-Eingabe: {v}")
    if v["sleeping"] or v["anim"] or v["mode"] == "MOVE_NONE":
        err(f"Bewegen weckt nicht auf: {v}")


STEPS = [(12, start), (19, day_check), (19.2, hud_check), (19.3, hud_unpossess), (19.8, hud_unpossess_check), (20.4, hud_repossess_check),
         (19.5, night_rain(31.0)), (23.5, state_check("kalt", "Ash.Temperature.Cold", ["Ash_Cold"], slower=True)),
         (24, night_rain(16.0)), (30, state_check("frierend", "Ash.Temperature.Freezing", ["Ash_Cold", "Ash_Freezing"], slower=True, hurt=True)),
         (30.5, warm), (35, state_check("wieder warm", "Ash.Temperature.Normal", [], slower=False)),
         (35.5, to_fire), (40, fire_check),
         (40.2, torch_heat), (40.4, torch_check), (40.5, shelter_check), (40.8, rain_on_fires),
         (41, fatigue_start), (43.5, fatigue_hour), (47, fatigue_hour_check), (50, exhausted_check), (53, rested_check),
         (53.5, night_one_sleeps), (56.5, one_sleeps_check), (60, all_sleep_check),
         (60.5, day_sleep), (63.5, day_sleep_check), (65, bed_interact), (67, bed_check), (69, moved_check),
         (69.3, console), (69.45, console_check),
         (69.5, no_manager), (73.5, no_manager_check),
         (74, None)]


def verdict():
    print("ASH-SURVIVALCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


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
        if st["m"].get("move", 0) > 0:   # Bewegungs-Eingabe wie eine gedrückte Taste
            st["m"]["move"] -= 1
            host_char().add_movement_input(unreal.Vector(1.0, 0.0, 0.0), 1.0, False)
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
