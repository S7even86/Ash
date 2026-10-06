# Prüfung Lagerfeuer im Banditenlager (02.10.2026, Tools/place_camp_fire.py + Tools/add_camp_fire.mjs): Play auf L_AshValley.
# Aufruf: Tools/run_check.sh Tools/check_camp_fire.py ASH-CAMPFIRECHECK   (Editor offen, kein Play, 2 Fenster)
# Geprüft:
#   - Im Ordner Banditenlager steht genau ein ESRPG-Lagerfeuer mit Tag AshDauerfeuer; das alte Modell + Flammen-Effekt
#     (Lager_Feuerstelle / Lager_Feuer) sind weg. Es ist ein BP_AshCampfire (Feuerschaden eingebaut, seit 03.10. jedes Lagerfeuer).
#   - Nach dem Start brennt es (Host; Mitspieler, sobald er im Lager steht) und man kann daran craften/kochen.
#   - Es verbraucht kein Holz: nach 30 s gleiches Gewicht im Feuer-Behälter (normal: 1 Stück Holz je 20 s).
#   - Regen löscht es nicht (ExtinguishFiresInRain bei Regen) – ein normales Lagerfeuer im Freien schon (check_survival.py).
#   - Es wärmt: 2 m daneben GetHeatFromSources > 0 mehr als weit weg.
#   - 1,3 m daneben (Kochen/Wärmen) kein Schaden; wer hineinläuft (bis an die Steine), verbrennt sich.
# Speichert nichts; am Ende Wetter klar.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
TAG = "ASH-CAMPFIRECHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)
E = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/"
fire_cls = unreal.load_asset(E + "BuildingObjects/Placeable/BP_Building_Campfire").generated_class()
ash_fire_cls = unreal.load_asset("/Game/Ash/Items/BP_AshCampfire").generated_class()
mgr_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def camp_fires(w):
    return [f for f in unreal.GameplayStatics.get_all_actors_of_class(w, fire_cls) if f.actor_has_tag("AshDauerfeuer")]


def part(a, name):
    for c in a.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == name:
            return c
    return None


def wood(f):
    # Gewicht im Feuer-Behälter (nur Holz drin): sinkt, wenn ein Stück verbrannt wird
    return round(part(f, "ContainerComponent").get_editor_property("Weight"), 3)


def editor_side():
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    camp = [a for a in acts if str(a.get_folder_path()) == "Banditenlager"]
    labels = [a.get_actor_label() for a in camp]
    fires = [a for a in camp if a.get_class() in (fire_cls, ash_fire_cls) and a.actor_has_tag("AshDauerfeuer")]
    print(f"{TAG} Editor: {len(camp)} Actors im Lager, Dauerfeuer {len(fires)}, Klasse {[f.get_class().get_name() for f in fires]}")
    if len(fires) != 1:
        err(f"Banditenlager: {len(fires)} Lagerfeuer mit Tag AshDauerfeuer, erwartet 1")
    if fires and fires[0].get_class() != ash_fire_cls:
        err(f"Dauerfeuer ist {fires[0].get_class().get_name()}, erwartet BP_AshCampfire (Feuerschaden)")
    for old in ("Lager_Feuerstelle", "Lager_Feuer"):
        if old in labels:
            err(f"altes {old} steht noch im Lager")


def start():
    ws = worlds()
    fs = camp_fires(ws[0])
    on = [f.get_editor_property("TurnedOn") for f in fs]
    print(f"{TAG} Host: Dauerfeuer {len(fs)} brennt {on}")
    if on != [True]:
        err(f"Host: Dauerfeuer brennt nicht nach dem Start ({on})")
    # Mitspieler ins Lager stellen (das Tal lädt beim Mitspieler nur die Umgebung seiner Figur)
    own = unreal.GameplayStatics.get_player_controller(ws[0], 0).get_controlled_pawn()
    other = [p for p in unreal.GameplayStatics.get_all_actors_of_class(ws[0], unreal.Character) if p != own and p.get_controller()
             and isinstance(p.get_controller(), unreal.PlayerController)]
    loc = fs[0].get_actor_location()
    for p in other:
        p.set_actor_location(unreal.Vector(loc.x + 400.0, loc.y, loc.z + 150.0), False, True)
    f = camp_fires(ws[0])[0]
    enabled = part(f, "CraftingComponent").get_editor_property("CraftingEnabled")
    print(f"{TAG} Craften am Feuer: {enabled}")
    if enabled is not True:
        err(f"am Dauerfeuer kann man nicht craften (CraftingEnabled {enabled})")
    st["m"]["wood"] = wood(f)
    print(f"{TAG} Holz-Gewicht im Feuer beim Start: {st['m']['wood']}")


def client_view():
    ws = worlds()
    if len(ws) < 2:
        err("kein Mitspieler-Fenster")
        return
    on = [f.get_editor_property("TurnedOn") for f in camp_fires(ws[1])]
    print(f"{TAG} Mitspieler (im Lager): Dauerfeuer {len(on)} brennt {on}")
    if on != [True]:
        err(f"Mitspieler sieht das Dauerfeuer nicht brennen ({on})")


def after_30s():
    f = camp_fires(worlds()[0])[0]
    n = wood(f)
    print(f"{TAG} Holz-Gewicht nach 30 s: {n} (Start {st['m']['wood']}), brennt {f.get_editor_property('TurnedOn')}")
    if abs(n - st["m"]["wood"]) > 0.001 or not f.get_editor_property("TurnedOn"):   # weder Holz verbraucht noch Asche erzeugt
        err(f"Dauerfeuer verbraucht Holz, erzeugt Asche oder ist aus: {st['m']['wood']} → {n}")


def rain():
    w = worlds()[0]
    m = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
    unreal.SystemLibrary.execute_console_command(w, "ke * SetWeatherIndex 2")
    m.call_method("ExtinguishFiresInRain")
    on = camp_fires(w)[0].get_editor_property("TurnedOn")
    print(f"{TAG} Regen: Dauerfeuer brennt {on}")
    if not on:
        err("Regen hat das Dauerfeuer gelöscht")
    unreal.SystemLibrary.execute_console_command(w, "ke * SetWeatherIndex 0")


def host():
    return unreal.GameplayStatics.get_player_controller(worlds()[0], 0).get_controlled_pawn()


def heat():
    ch, f = host(), camp_fires(worlds()[0])[0]
    loc = f.get_actor_location()
    t = part(ch, "AshTemperature")
    ch.set_actor_location(unreal.Vector(loc.x + 3000.0, loc.y, loc.z + 300.0), False, True)
    st["m"]["far"] = t.call_method("GetHeatFromSources")
    ch.set_actor_location(unreal.Vector(loc.x - 200.0, loc.y, loc.z + 100.0), False, True)
    near = t.call_method("GetHeatFromSources")
    print(f"{TAG} Wärme: weit weg {st['m']['far']:.1f}, 2 m daneben {near:.1f}")
    if near < st["m"]["far"] + 5.0:
        err(f"Dauerfeuer wärmt nicht: weit {st['m']['far']:.1f}, nah {near:.1f}")


def near_fire():
    # Kochen/Wärmen: 1,3 m vom Feuer (E reicht dorthin) – hier darf es nicht wehtun (Befund S7even 03.10.)
    ch, f = host(), camp_fires(worlds()[0])[0]
    loc = f.get_actor_location()
    st["m"]["hp_near"] = ch.get_editor_property("Health")
    ch.set_actor_location(unreal.Vector(loc.x - 130.0, loc.y, loc.z + 100.0), False, True)


def near_check():
    ch, f = host(), camp_fires(worlds()[0])[0]
    hp = ch.get_editor_property("Health")
    d = (ch.get_actor_location() - f.get_actor_location())
    print(f"{TAG} 1,3 m daneben (waagerecht {(d.x ** 2 + d.y ** 2) ** 0.5:.0f} cm): Leben {st['m']['hp_near']:.1f} → {hp:.1f}")
    if hp < st["m"]["hp_near"] - 0.5:
        err(f"1,3 m neben dem Feuer Schaden: Leben {st['m']['hp_near']:.1f} → {hp:.1f}, erwartet keiner")


def into_fire():
    ch, f = host(), camp_fires(worlds()[0])[0]
    loc = f.get_actor_location()
    st["m"]["hp"] = ch.get_editor_property("Health")
    ch.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + 100.0), False, True)


def hurt():
    ch, f = host(), camp_fires(worlds()[0])[0]
    hp = ch.get_editor_property("Health")
    v = ch.get_actor_location() - f.get_actor_location()
    d = (v.x ** 2 + v.y ** 2) ** 0.5
    print(f"{TAG} Im Feuer (waagerecht {d:.0f} cm): Leben {st['m']['hp']:.1f} → {hp:.1f}")
    if not hp < st["m"]["hp"] - 1.0:
        err(f"Hineinlaufen macht keinen Schaden: Leben {st['m']['hp']:.1f} → {hp:.1f}")
    # das Feuer blockiert (Steine) – wer hineinläuft, steht am Rand (ca. 85 cm) und verbrennt sich dort
    loc = f.get_actor_location()
    ch.set_actor_location(unreal.Vector(loc.x - 300.0, loc.y, loc.z + 100.0), False, True)


STEPS = [(12.0, start), (20.0, client_view), (42.0, after_30s), (43.0, rain), (45.0, heat), (46.0, near_fire), (50.0, near_check),
         (51.0, into_fire), (55.0, hurt), (57.0, None)]


def finish():
    unreal.unregister_slate_post_tick_callback(h)
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")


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
            finish()
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


editor_side()
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
