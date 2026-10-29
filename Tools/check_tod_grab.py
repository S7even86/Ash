# Prüfung Paket 7e (Plan docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md). Teile:
#   grab        (1 Spieler) Tod -> BP_AshGrave am Todesort mit Inventar + Schnellleiste, Ausrüstung bleibt, zweiter Tod = zweites
#               Grab, Marke = neuestes; leeres Inventar -> kein Grab
#   aufwachen   (1 Spieler) Aufwachen an Schlafrolle / Bett / Startpunkt, verschwundener Aufwachpunkt -> Startpunkt
#   boden       (2 Spieler) am Boden, Aufheben durch E-Halten, Loslassen, Ablauf -> Tod, niemand hilft -> sofort Tod
#   eigenbeschuss (2 Spieler) kein Schaden zwischen Mitspielern, Banditen-Schaden bleibt
#   anzeige     (1 Spieler) Am-Boden-Anzeige, Todesbildschirm-Texte, Grab-Marke auf Kompass und Karte
#   netz        (2 Spieler) Gast stirbt 300 m vom Host: Marke beim Gast, Text, „Alles nehmen“ -> Marke weg
# Aufruf: Tools/run_check.sh "Tools/check_tod_grab.py <Teil>" ASH-TODGRAB   (Editor offen, kein Play, L_AshTests_V2 geladen)
import json, re, sys, unreal

TAG = "ASH-TODGRAB"
PART = sys.argv[1] if len(sys.argv) > 1 else "grab"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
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
    # Handtest S7even 10.10.: Schnellleiste blieb nach dem Tod gefüllt -> Sachen doppelt (Leiste + Grab)
    ok("Ash_Bandage" not in rows(hot), "Schnellleiste ohne die Grab-Sachen", str([r for r in rows(hot) if r]))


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


FATIGUE_NAME = "AshFatigue"


def label(name):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(srv(), unreal.Actor) if a.get_actor_label() == name][0]


def sleep_at(name):
    def f():
        p, bed = host(), label(name)
        p.set_actor_location(bed.get_actor_location() + unreal.Vector(0, 150, 100), False, True)
        fat = comp(p, FATIGUE_NAME)
        fat.call_method("ToggleSleep", (bed, 1.0))     # hinlegen (Server)
        st["m"]["spot"] = bed
    return f


def wake_up():
    comp(host(), FATIGUE_NAME).call_method("ToggleSleep", (st["m"]["spot"], 1.0))   # aufstehen


def kill_far():
    p = host()
    p.set_actor_location(TOD_ROOM, False, True)
    kill(p)


def woke_near(what, max_cm):
    def f():
        p = host()
        if what == "start":
            starts = list(unreal.GameplayStatics.get_all_actors_of_class(srv(), unreal.PlayerStart))
            d = min((p.get_actor_location() - s.get_actor_location()).length() for s in starts)
        else:
            d = (p.get_actor_location() - st["m"]["spot"].get_actor_location()).length()
        kind = player_state(p).get_editor_property("AshWakeKind")
        ok(d <= max_cm, f"aufgewacht bei {what}", f"({d:.0f} cm, AshWakeKind {kind})")
    return f


def kind_is(k):
    def f():
        ok(player_state(host()).get_editor_property("AshWakeKind") == k, f"AshWakeKind = {k}",
           str(player_state(host()).get_editor_property("AshWakeKind")))
    return f


def screen_start():
    # Review 7e: am Startpunkt nennt der Knopf nur „Startpunkt“ (kein veralteter Ortsname des alten Schlafplatzes)
    cls_ = SCREEN_C
    ws = [x for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_world() == srv() and x.get_class() == cls_ and x.is_visible()]
    btn = str(ws[0].get_editor_property("WakeText").get_text()) if ws else ""
    ok(btn.strip() == "Aufwachen · Startpunkt", "Todesbildschirm am Startpunkt ohne alten Ort", btn)


def remove_spot():
    # Review Focus 1: Schlafrolle nach dem Schlafen weg (aufgenommen) -> Startpunkt
    st["m"]["spot"].call_method("K2_DestroyActor")


def downed(p):
    return comp(p, "AshDowned")


def b_setup():
    host().set_actor_location(TOD_ROOM, False, True)
    mate().set_actor_location(TOD_ROOM + unreal.Vector(150, 0, 0), False, True)


def b_fall(who):
    def f():
        p = host() if who == "host" else mate()
        st["m"]["down"] = p
        p.call_method("ChangeHealth", (-100000.0, False, None))
    return f


def b_is_down(expect, label_):
    def f():
        p = st["m"]["down"]
        d = downed(p)
        ok(d.get_editor_property("bDowned") == expect, label_, f"(bDowned {d.get_editor_property('bDowned')})")
    return f


def b_hold(seconds):
    # Helfer = der jeweils andere; DebugHoldRevive wirkt im Fenster des Helfers wie gehaltenes E (Blueprint-Timer -> Netzweg)
    def f():
        p = st["m"]["down"]
        helper_srv = mate() if p == host() else host()
        if helper_srv.is_locally_controlled():
            downed(helper_srv).call_method("DebugHoldRevive", (seconds,))
        else:
            cp = unreal.GameplayStatics.get_player_controller(cli(), 0).get_controlled_pawn()
            downed(cp).call_method("DebugHoldRevive", (seconds,))
    return f


def b_helper_sees():
    # Handtest S7even 10.10.: der Helfer (hier der Mitspieler, eigenes Fenster) sieht „Aufhelfen …“ mit Balken
    cw = cli()
    dw = unreal.load_asset("/Game/Ash/UI/Windows/WBP_AshDowned").generated_class()
    ws = [x for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_world() == cw and x.get_class() == dw and x.is_visible()]
    txt = str(ws[0].get_editor_property("TimeText").get_text()) if ws else ""
    ok(bool(ws) and txt.startswith("Aufhelfen"), "Helfer sieht „Aufhelfen …“", txt)


def b_give_up():
    # Handtest 10.10.: liegend Leertaste halten -> aufgeben (Prüf-Halten im Fenster des Liegenden; Netzweg über den Blueprint-Takt)
    cp = unreal.GameplayStatics.get_player_controller(cli(), 0).get_controlled_pawn()
    downed(cp).call_method("DebugGiveUp", (2.5,))


def b_giving_up_bar():
    # Handtest S7even 11.10.: beim Aufgeben ein Balken wie beim Aufhelfen (Fenster des Liegenden)
    dw = unreal.load_asset("/Game/Ash/UI/Windows/WBP_AshDowned").generated_class()
    ws = [x for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_world() == cli() and x.get_class() == dw and x.is_visible()]
    txt = str(ws[0].get_editor_property("TimeText").get_text()) if ws else ""
    pct = ws[0].get_editor_property("HelpBar").get_editor_property("percent") if ws else 0.0
    ok(txt.startswith("Aufgeben") and 0.0 < pct < 1.0, "Aufgeben zeigt Balken", f"{txt} {pct:.2f}")


def b_gave_up():
    p = st["m"]["down"]
    ok(not p.get_editor_property("IsAlive") and not downed(p).get_editor_property("bDowned"), "Aufgeben: sofort tot (lange vor 30 s)")


def b_revived():
    p = st["m"]["down"]
    hp, mx = p.get_editor_property("Health"), p.get_editor_property("MaxHealth")
    ok(not downed(p).get_editor_property("bDowned") and p.get_editor_property("IsAlive"), "aufgehoben: steht wieder")
    ok(abs(hp - 0.25 * mx) < 1.0, "aufgehoben mit 25 % Leben", f"({hp:.0f}/{mx:.0f})")


def b_progress_zero():
    ok(downed(st["m"]["down"]).get_editor_property("ReviveProgress") == 0.0, "losgelassen: Fortschritt 0",
       str(downed(st["m"]["down"]).get_editor_property("ReviveProgress")))


def b_dead():
    p = st["m"]["down"]
    ok(not p.get_editor_property("IsAlive") and not downed(p).get_editor_property("bDowned"), "Zeit abgelaufen: tot")
    ok(len(graves()) >= 1, "Tod nach Ablauf: Grab angelegt")


def b_swim_or_alone():
    # Review Focus 4: der andere liegt selbst am Boden -> wer jetzt fällt, stirbt sofort
    p = mate() if st["m"]["down"] == host() else host()
    p.call_method("ChangeHealth", (-100000.0, False, None))
    ok(not downed(p).get_editor_property("bDowned") and not p.get_editor_property("IsAlive"), "niemand kann helfen: sofort Tod")


def e_hit_mate():
    h, m = host(), mate()
    m.set_actor_location(h.get_actor_location() + unreal.Vector(120, 0, 0), False, True)
    st["m"]["hp"] = m.get_editor_property("Health")
    m.call_method("ChangeHealth", (-20.0, False, h.get_controller()))       # Weg aller Treffer (DamageTaken -> ChangeHealth)


def e_check_mate():
    m = mate()
    ok(m.get_editor_property("Health") == st["m"]["hp"], "Mitspieler-Treffer: kein Schaden",
       f"({st['m']['hp']} -> {m.get_editor_property('Health')})")


def e_hit_self_world():
    # Gegenprobe: Schaden ohne Spieler-Verursacher (Sturz, Bandit) wirkt weiter
    m = mate()
    st["m"]["hp"] = m.get_editor_property("Health")
    m.call_method("ChangeHealth", (-20.0, False, None))


def e_check_world():
    m = mate()
    ok(m.get_editor_property("Health") == st["m"]["hp"] - 20.0, "Schaden ohne Spieler-Verursacher wirkt",
       f"({st['m']['hp']} -> {m.get_editor_property('Health')})")


SCREEN_PATH = "/Game/Ash/UI/Windows/WBP_AshDeathScreen"
DOWNED_W = "/Game/Ash/UI/Windows/WBP_AshDowned"
SCREEN_C = unreal.load_asset(SCREEN_PATH).generated_class()
DOWNED_WC = unreal.load_asset(DOWNED_W).generated_class()


def widgets(cls):
    w = srv()
    return [x for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_world() == w and x.get_class() == cls]


def a_down_widget():
    # Am-Boden-Anzeige liest selbst: Zustand von Hand setzen geht nicht (Play-Actor), darum über den Server-Weg mit Prüf-Hilfe:
    # ein Spieler allein kann nicht „am Boden“ -> EnterDowned direkt am Bauteil (Server-Funktion) aufrufen
    d = comp(host(), "AshDowned")
    d.call_method("EnterDowned", (None,))


def a_down_check():
    ws = [x for x in widgets(DOWNED_WC) if x.is_visible()]
    txt = str(ws[0].get_editor_property("TimeText").get_text()) if ws else ""
    ok(bool(ws), "Am-Boden-Anzeige sichtbar ohne ShowDowned-Aufruf")
    ok(any(ch.isdigit() for ch in txt) and ("29" in txt or "28" in txt or "27" in txt), "Restzeit aus Serverzeit", txt)


def a_down_end():
    comp(host(), "AshDowned").call_method("Revive")


def a_down_gone():
    ok(not [x for x in widgets(DOWNED_WC) if x.is_visible()], "nach dem Aufstehen keine Am-Boden-Anzeige")


def a_marker_check(expect):
    def f():
        bfl = unreal.load_class(None, "/Game/Ash/Core/BFL_AshUI.BFL_AshUI_C")
        pc = unreal.GameplayStatics.get_player_controller(srv(), 0)
        o = unreal.get_default_object(bfl)
        try:
            loc, found = o.call_method("GetMyGrave", (pc, srv()))
        except TypeError:
            loc, found = o.call_method("GetMyGrave", (srv(), pc))
        ok(bool(found) == expect, f"GetMyGrave bFound = {expect}", f"({found}, {loc})")
    return f


def a_screen_texts():
    ws = [x for x in widgets(SCREEN_C) if x.is_visible()]
    if not ws:
        err("kein Todesbildschirm")
        return
    wake, btn = str(ws[0].get_editor_property("WakeLine").get_text()), str(ws[0].get_editor_property("WakeText").get_text())
    ok("Bettrolle" in wake or "Schlafrolle" in wake or "Bettrolle" in btn, "Todesbildschirm nennt die Schlafrolle", f"{wake} | {btn}")


def my_grave(pc, w):
    o = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BFL_AshUI.BFL_AshUI_C"))
    try:
        return o.call_method("GetMyGrave", (pc, w))
    except TypeError:
        return o.call_method("GetMyGrave", (w, pc))


def n_far():
    # Gast weit weg vom Host: Wolfsfeld 167 m östlich (bei 300 m gibt es auf L_AshTests_V2 keinen Boden; Netz-Sichtweite 150 m)
    h, m = host(), mate()
    h.set_actor_location(unreal.Vector(0, 0, 120), False, True)
    m.set_actor_location(unreal.Vector(16500, 2700, 150), False, True)


def n_land_and_die():
    m = mate()
    give(m, "Ash_Wood_Oak", 2)
    st["m"]["pos"] = m.get_actor_location()
    st["m"]["dead"] = m
    # Gast fällt (Host steht -> erst am Boden); der Tod kommt nach DownedSeconds (30 s) aus dem Blueprint-Zeitgeber ServerTick ->
    # Expire. NICHT Expire aus Python rufen: Netz-Nachrichten (Death(Client)) aus einem Python-Aufruf kommen beim Gast nie an (10.10.)
    m.call_method("ChangeHealth", (-100000.0, False, None))


def n_guest_marker():
    cw = cli()
    pc = unreal.GameplayStatics.get_player_controller(cw, 0)
    bfl = unreal.load_class(None, "/Game/Ash/Core/BFL_AshUI.BFL_AshUI_C")
    loc, found = my_grave(pc, cw)
    ok(found and (loc - st["m"]["pos"]).length() < 300.0, "Gast: Grab-Marke 167 m vom Host", f"({found}, {loc})")
    ws = [x for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_world() == cw and x.get_class() == SCREEN_C and x.is_visible()]
    ok(bool(ws), "Gast: Todesbildschirm sichtbar")


def n_guest_woke():
    cw = cli()
    p = unreal.GameplayStatics.get_player_controller(cw, 0).get_controlled_pawn()
    ok(p is not None and p.get_editor_property("IsAlive"), "Gast: nach 13 s ohne Klick aufgewacht")


def n_take_all():
    g = graves()[-1]
    cont = [c for c in g.get_components_by_class(unreal.ActorComponent) if "Container" in c.get_class().get_name()][0]
    cont.call_method("ClearItems")
    try:
        g.call_method("AshCheckEmpty")
    except Exception:
        pass   # schon über den Dispatcher verschwunden


def n_guest_marker_gone():
    cw = cli()
    pc = unreal.GameplayStatics.get_player_controller(cw, 0)
    bfl = unreal.load_class(None, "/Game/Ash/Core/BFL_AshUI.BFL_AshUI_C")
    loc, found = my_grave(pc, cw)
    ok(not found, "Gast: nach dem Leeren keine Grab-Marke")


PARTS = {
    # Wiedereinstieg macht der Todesbildschirm nach 13 s selbst (kein Respawn von Hand: das Menü bliebe offen und weckte später
    # ein zweites Mal); darum je Tod mindestens 14 s warten
    "grab": [(8.0, g_prepare), (9.0, g_kill), (11.0, g_grave1), (24.0, g_after1),
             (25.0, g_kill_empty), (27.0, g_after_empty), (40.0, g_kill2), (42.0, g_grave2),
             (43.0, g_after_take), (44.0, None)],
    "aufwachen": [(8.0, woke_near("start", 400)), (8.5, kind_is(0)),
                  (9.0, sleep_at("Ash_Test_P6_Schlafrolle")), (11.0, wake_up), (11.5, kind_is(2)), (12.0, kill_far),
                  (27.0, woke_near("schlafrolle", 300)),                                   # Todesbildschirm weckt nach 13 s
                  (28.0, sleep_at("Ash_Test_P6_Bett")), (30.0, wake_up), (30.5, kind_is(1)), (31.0, kill_far),
                  (46.0, woke_near("bett", 300)),
                  (47.0, sleep_at("Ash_Test_P6_Schlafrolle")), (49.0, wake_up), (49.5, remove_spot), (50.0, kill_far),
                  (51.0, kind_is(0)), (53.0, screen_start), (65.0, woke_near("start", 400)), (66.0, None)],
    "boden": [(10.0, b_setup), (11.0, lambda: give(host(), "Ash_Wood_Oak", 1)), (12.0, b_fall("host")), (12.5, b_is_down(True, "Koop: am Boden statt Tod")),
              (13.0, b_hold(4.0)), (14.5, b_helper_sees), (17.5, b_revived),                                     # Fall 1: aufheben
              (18.0, b_fall("host")), (18.5, b_hold(1.5)), (21.0, b_progress_zero),       # Fall 3: loslassen
              (21.5, b_is_down(True, "nach Loslassen weiter am Boden")),
              (52.0, b_dead),                                                            # Fall 2: 30 s abgelaufen (Start 18.0)
              (63.0, b_fall("mate")), (63.5, b_is_down(True, "Mitspieler am Boden")),     # Host wacht bei ~61 s auf (Todesbildschirm)
              (64.0, b_swim_or_alone),                                                   # Fall 4
              (65.0, b_give_up), (65.8, b_giving_up_bar), (69.0, b_gave_up), (70.0, None)],                       # Aufgeben (Handtest 10.10.)
    "eigenbeschuss": [(10.0, e_hit_mate), (11.0, e_check_mate), (12.0, e_hit_self_world), (13.0, e_check_world), (14.0, None)],
    "netz": [(10.0, n_far), (14.0, n_land_and_die), (46.0, n_guest_marker), (60.0, n_guest_woke), (61.0, n_take_all),
             (63.0, n_guest_marker_gone), (64.0, None)],
    "anzeige": [(8.0, a_marker_check(False)), (8.5, a_down_widget), (10.0, a_down_check), (10.5, a_down_end), (11.5, a_down_gone),
                (12.0, sleep_at("Ash_Test_P6_Schlafrolle")), (14.0, wake_up), (14.5, lambda: give(host(), "Ash_Wood_Oak", 1)),
                (15.0, kill_far), (19.5, a_screen_texts), (20.0, a_marker_check(True)), (21.0, None)],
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


if GRAVE is None:
    err("BP_AshGrave fehlt")
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
    print(f"{TAG} FAILED")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} {PART} gestartet")
