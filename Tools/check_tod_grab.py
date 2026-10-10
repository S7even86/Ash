# Prüfung Paket 7e (Plan docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md). Teile:
#   grab        (1 Spieler) Tod -> BP_AshGrave am Todesort mit Inventar + Schnellleiste, Ausrüstung bleibt, zweiter Tod = zweites
#               Grab, Marke = neuestes; leeres Inventar -> kein Grab
#   aufwachen   (1 Spieler) Aufwachen an Schlafrolle / Bett / Startpunkt, verschwundener Aufwachpunkt -> Startpunkt
#   boden       (2 Spieler) am Boden, Aufheben durch E-Halten, Loslassen, Ablauf -> Tod, niemand hilft -> sofort Tod
#   eigenbeschuss (2 Spieler) kein Schaden zwischen Mitspielern, Banditen-Schaden bleibt
#   anzeige     (1 Spieler) Am-Boden-Anzeige, Todesbildschirm-Texte, Grab-Marke auf Kompass und Karte
#   netz        (2 Spieler) Gast stirbt 300 m vom Host: Marke beim Gast, Text, „Alles nehmen“ -> Marke weg
# Aufruf: Tools/run_check.sh "Tools/check_tod_grab.py <Teil>" ASH-TODGRAB   (Editor offen, kein Play, L_AshTests geladen)
import json, re, sys, unreal

TAG = "ASH-TODGRAB"
PART = sys.argv[1] if len(sys.argv) > 1 else "grab"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
TWO = PART in ("boden", "eigenbeschuss", "netz")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: bitte erst {MAP} laden (die Prüfung lädt keine Karte)")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
# Spielerzahl und Netzmodus nur für den Lauf (S7even stellt für Koop auf Standalone; Muster check_wolf 7d)
BEFORE = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"} if TWO
                                                         else {"PlayNumberOfClients": 1})))
# Klassen VOR dem Play laden (EditorAssetLibrary antwortet im Play nicht)
PLAYER = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
GRAVE = unreal.load_asset("/Game/Ash/Items/BP_AshGrave").generated_class() if unreal.EditorAssetLibrary.does_asset_exist("/Game/Ash/Items/BP_AshGrave") else None
LOOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer").generated_class()
TOD_ROOM = unreal.Vector(3800, -2600, 120)
st = {"t": 0.0, "i": 0, "errs": [], "m": {}}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def ok(cond, label, detail=""):
    print(f"{TAG} {'ok ' if cond else 'NEIN'} {label} {detail}")
    if not cond:
        err(f"{label} {detail}")


def srv():
    return [w for w in unreal.EditorLevelLibrary.get_pie_worlds(False) if unreal.GameplayStatics.get_game_mode(w)][0]


def cli():
    return [w for w in unreal.EditorLevelLibrary.get_pie_worlds(False) if not unreal.GameplayStatics.get_game_mode(w)][0]


def host(w=None):
    return unreal.GameplayStatics.get_player_controller(w or srv(), 0).get_controlled_pawn()


def mate():
    # Figur des Mitspielers in der Server-Welt
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(srv(), PLAYER) if not p.is_locally_controlled()
            and p.get_editor_property("IsAlive")][0]


def comp(actor, name):
    return [c for c in actor.get_components_by_class(unreal.ActorComponent) if c.get_name() == name][0]


def rows(container, n=40):
    out = []
    for k in range(n):
        try:
            m = re.search(r'RowName="([^"]*)"', container.call_method("GetItem", (k,)).export_text())
        except Exception:
            break
        if m and m.group(1) != "None":
            out.append(m.group(1))
    return out


def containers(pawn):
    # Reihenfolge laut Vorabtest (i): Inventar, Ausrüstung, Schnellleiste
    inv, equip, hot = pawn.call_method("GetPlayerContainers_BPI")
    return inv, equip, hot


def give(pawn, item, n=1):
    comp(pawn, "AshWater").call_method("DebugGiveItem", (item, n))


def graves(w=None):
    return list(unreal.GameplayStatics.get_all_actors_of_class(w or srv(), GRAVE)) if GRAVE else []


def kill(pawn):
    st["m"]["dead"] = pawn
    pawn.call_method("ChangeHealth", (-100000.0, False, None))


def player_state(pawn):
    return pawn.get_editor_property("player_state")


# ---------- Teil grab ----------
def g_prepare():
    p = host()
    p.set_actor_location(TOD_ROOM, False, True)
    inv, equip, hot = containers(p)
    give(p, "Ash_Wood_Oak", 3)
    give(p, "Ash_Cloth_Linen_Body", 1)
    give(p, "Ash_Bandage", 1)
    r = rows(inv)
    equip.call_method("TryAddItemFromContainer", (inv, r.index("Ash_Cloth_Linen_Body"), True))
    hot.call_method("TryAddItemFromContainer", (inv, rows(inv).index("Ash_Bandage"), True))
    st["m"]["equip"] = rows(equip)
    print(f"{TAG} vorher Inventar {rows(inv)} Ausrüstung {rows(equip)} Schnellleiste {rows(hot)}")
    ok("Ash_Cloth_Linen_Body" in st["m"]["equip"], "Vorbereitung: Leinenhemd angelegt")


def g_kill():
    st["m"]["pos"] = host().get_actor_location()
    kill(host())


def g_grave1():
    gs = graves()
    ok(len(gs) == 1, "erster Tod: genau ein BP_AshGrave", f"({len(gs)}, ESRPG-Säcke {len(unreal.GameplayStatics.get_all_actors_of_class(srv(), LOOT)) - len(gs)})")
    if not gs:
        return
    g = gs[0]
    st["m"]["g1"] = g
    d = (g.get_actor_location() - st["m"]["pos"]).length()
    ok(d < 150.0, "Grab am Todesort", f"({d:.0f} cm)")
    c = g.get_components_by_class(unreal.ActorComponent)
    inside = [r for cc in c if "Container" in cc.get_class().get_name() for r in rows(cc)]
    ok("Ash_Wood_Oak" in inside and "Ash_Bandage" in inside, "Grab enthält Inventar + Schnellleiste", str(inside))
    ok("Ash_Cloth_Linen_Body" not in inside, "Ausrüstung nicht im Grab", str(inside))
    ps = player_state(st["m"]["dead"])
    ok(ps.get_editor_property("bAshHasGrave"), "PlayerState: bAshHasGrave")
    gl = ps.get_editor_property("AshGraveLocation")
    ok((gl - g.get_actor_location()).length() < 1.0, "PlayerState: AshGraveLocation = Grab")


def g_after1():
    p = host()
    ok(p != st["m"]["dead"], "wieder aufgewacht (neue Figur)")
    inv, equip, hot = containers(p)
    ok("Ash_Cloth_Linen_Body" in rows(equip), "Ausrüstung nach dem Tod noch angelegt", str(rows(equip)))
    ok("Ash_Wood_Oak" not in rows(inv), "Inventar ohne die Grab-Sachen", str(rows(inv)))


def g_kill_empty():
    # Review Focus 2: Tod mit leerem Inventar/leerer Schnellleiste -> kein neues Grab, Marke bleibt beim ersten Grab
    p = host()
    inv, equip, hot = containers(p)
    for c in (inv, hot):
        c.call_method("ClearItems")
    st["m"]["pos"] = p.get_actor_location()
    kill(p)


def g_after_empty():
    ok(len(graves()) == 1, "Tod ohne Inventar: kein zweites Grab", f"({len(graves())})")
    ps = player_state(host())
    ok(ps.get_editor_property("bAshHasGrave"), "Marke bleibt beim ersten Grab")


def g_kill2():
    p = host()
    p.set_actor_location(TOD_ROOM + unreal.Vector(400, 0, 0), False, True)
    give(p, "Ash_Stick", 2)
    st["m"]["pos"] = p.get_actor_location()
    kill(p)


def g_grave2():
    gs = graves()
    ok(len(gs) == 2, "zweiter Tod: altes Grab bleibt, neues dazu", f"({len(gs)})")
    ps = player_state(st["m"]["dead"])
    newest = [g for g in gs if g != st["m"].get("g1")]
    if newest:
        ok((ps.get_editor_property("AshGraveLocation") - newest[0].get_actor_location()).length() < 1.0, "Marke zeigt das neueste Grab")
        # neuestes leeren -> Marke springt auf das alte Grab
        cont = [c for c in newest[0].get_components_by_class(unreal.ActorComponent) if "Container" in c.get_class().get_name()][0]
        cont.call_method("ClearItems")      # löst über den Dispatcher AshCheckEmpty aus (Grab verschwindet)
        try:
            newest[0].call_method("AshCheckEmpty")   # falls ClearItems den Dispatcher nicht auslöst
        except Exception:
            pass


def g_after_take():
    ps = player_state(host())
    ok(ps.get_editor_property("bAshHasGrave") and st["m"].get("g1") is not None and
       (ps.get_editor_property("AshGraveLocation") - st["m"]["g1"].get_actor_location()).length() < 1.0,
       "neuestes Grab geleert -> Marke zeigt das ältere")


PARTS = {
    # Wiedereinstieg macht der Todesbildschirm nach 13 s selbst (kein Respawn von Hand: das Menü bliebe offen und weckte später
    # ein zweites Mal); darum je Tod mindestens 14 s warten
    "grab": [(8.0, g_prepare), (9.0, g_kill), (11.0, g_grave1), (24.0, g_after1),
             (25.0, g_kill_empty), (27.0, g_after_empty), (40.0, g_kill2), (42.0, g_grave2),
             (43.0, g_after_take), (44.0, None)],
}
STEPS = PARTS[PART]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
            print(f"{TAG} {PART}: {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'}")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme in {getattr(fn, '__name__', fn)}: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if PART in ("grab",) and GRAVE is None:
    err("BP_AshGrave fehlt")
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
    print(f"{TAG} FAILED")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} {PART} gestartet")
