# Anlocken über den weiten Weg (Herden seit 02.11. fern vom Stall): Der Weg Schaf-Wiese bis Gehege ist begehbar, das Schaf folgt, überlebt das Einschlafen seiner Herde und zählt im Gehege zum Stall. In Stücken, die Figur wird dem Tier vorausgesetzt.
# Aufruf: Tools/run_check.sh Tools/check_anlocken.py ASH-ANLOCKEN   (Editor offen, kein Play, Karte L_AshTests_V2)
import json
import unreal

TAG = "ASH-ANLOCKEN"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
GS = unreal.GameplayStatics
HERD = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshAnimalHerd").generated_class()
ZU = unreal.load_asset("/Game/Ash/Systems/Farming/AC_AshZucht").generated_class()
PMC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent").generated_class()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
fehler, st = [], {"t": 0.0, "i": 0, "takt": 0.0, "lauf": False, "pfad": []}


def soll(ok, text):
    print(TAG, "ok" if ok else "FEHLER", text)
    if not ok:
        fehler.append(text)


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def figur():
    return GS.get_player_pawn(welt(), 0)


def boden(x, y, ohne=()):
    t = unreal.SystemLibrary.line_trace_single(welt(), unreal.Vector(x, y, 8000), unreal.Vector(x, y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, list(ohne), unreal.DrawDebugTrace.NONE, True)
    return t.to_tuple()[4].z if t else 0.0


def stelle(a, p, oben=100):
    a.set_actor_location(unreal.Vector(p.x, p.y, boden(p.x, p.y, [figur(), st.get("tier")] if st.get("tier") else [figur()]) + oben), False, False)


def herde():
    return next(h for h in GS.get_all_actors_of_class(welt(), HERD) if h.get_actor_label() == "V2_Herde_Schaf")


def wolf(t):
    return [c for c in t.get_components_by_class(unreal.ActorComponent) if "AC_AshWolf" in c.get_class().get_name()][0]


def zucht():
    s = next(a for a in GS.get_all_actors_of_class(welt(), unreal.Actor) if a.get_actor_label() == "V2_Zucht")
    return next(z for z in s.get_components_by_class(ZU) if str(z.get_editor_property("Art")) == "Schaf")


def hin():
    stelle(figur(), herde().get_actor_location() + unreal.Vector(-500, 0, 0))


def pfad():
    t = [a for a in herde().get_editor_property("Spawned") if a]
    soll(bool(t), f"Schafe wach: {len(t)}")
    st["tier"] = t[0]
    z = zucht()
    st["W"] = z.get_editor_property("Females") + z.get_editor_property("Males") + z.get_editor_property("Young")
    z.call_method("TestHand")
    st["platz"] = 0
    print(TAG, "Schnellleiste", figur().get_editor_property("HotbarContainer").call_method("GetItemList"))
    s = next(a for a in GS.get_all_actors_of_class(welt(), unreal.Actor) if a.get_actor_label() == "V2_Zucht").get_actor_location()
    st["ziel"] = unreal.Vector(s.x, s.y - 3500, 0)
    st["ziel"].z = boden(st["ziel"].x, st["ziel"].y, [figur(), t[0]])
    # Python liefert hier kein Netz zurück (Pfad leer, Projektion None): zählt wird, was das Tier wirklich läuft. Gerade Linie von der Wiese bis vor das Gehege
    a0 = t[0].get_actor_location()
    st["pfad"] = [a0 + (st["ziel"] - a0) * (i / 40.0) for i in range(41)]
    print(TAG, "Luftlinie bis vor das Gehege", round((st["ziel"] - a0).length() / 100), "m, Netze in der Welt", [a.get_actor_label() for a in GS.get_all_actors_of_class(welt(), unreal.load_class(None, "/Script/NavigationSystem.RecastNavMesh"))])
    st["lauf"] = "warte"


def hand():   # Stroh in die Hand: TestHand legt es nur in die Schnellleiste. Platz für Platz wählen, bis das Schaf reagiert
    if st.get("gefunden"):
        return
    if wolf(st["tier"]).get_editor_property("Luring"):
        st["gefunden"] = True
        print(TAG, "Stroh in Platz", st["platz"] - 1, st["tier"].get_actor_location().z)
        st["lauf"] = True
        return
    if st["platz"] > 8:
        soll(False, "kein Platz der Schnellleiste lockt")
        st["gefunden"] = True
        return
    stelle(st["tier"], figur().get_actor_location() + unreal.Vector(400, 0, 0))
    GS.get_player_controller(welt(), 0).get_components_by_class(PMC)[0].call_method("TryToSelectHotbarSlot_Server", (st["platz"],))
    st["platz"] += 1


def da(t):
    try:
        return not t.is_actor_being_destroyed()
    except Exception:
        return False


def voraus():   # Figur 6 m vor das Tier auf den Weg, wie ein lockender Spieler
    t = st["tier"]
    o = t.get_actor_location()
    p = st["pfad"]
    i = min(range(len(p)), key=lambda k: (p[k] - o).length())
    q = p[min(i + 1, len(p) - 1)]
    d = q - o
    d.z = 0
    n = d.length()
    z = o + d * (600.0 / n) if n > 1 else o
    stelle(figur(), z)
    c = wolf(t)
    st.setdefault("spur", []).append((round(st["t"]), round((t.get_actor_location() - figur().get_actor_location()).length() / 100, 1), c.get_editor_property("Luring")))


def bericht(name):
    t = st["tier"]
    if not da(t):
        soll(False, f"{name}: Schaf ist verschwunden")
        return False
    print(TAG, name, "Ort", [round(c / 100) for c in t.get_actor_location().to_tuple()], "folgt", wolf(t).get_editor_property("Luring"), "Verwaist", wolf(t).get_editor_property("Verwaist"), "Herde wach", herde().get_editor_property("Active"))
    return True


def a_stand():
    if bericht("Stück 1"):
        s = st["start"] if "start" in st else None
        soll(wolf(st["tier"]).get_editor_property("Luring"), "Schaf folgt von der Wiese weg")
        st["strecke1"] = (st["tier"].get_actor_location() - herde().get_actor_location()).length() / 100
        print(TAG, "Strecke Stück 1", round(st["strecke1"]), "m ab Herde; Spur", st["spur"][-8:])
    # mitten auf den Weg, über 100 m von der Herde: sie schläft ein, das folgende Schaf muss bleiben
    p = st["pfad"]
    m = next((x for x in p if (x - herde().get_actor_location()).length() > 13000), p[-1])
    stelle(st["tier"], m)
    stelle(figur(), m + unreal.Vector(0, 600, 0))


def b_stand():
    if bericht("Stück 2, Herde fern"):
        soll(not herde().get_editor_property("Active"), "Herde schläft")
        soll(wolf(st["tier"]).get_editor_property("Luring"), "Schaf folgt weiter, Herde schläft")
        print(TAG, "Spur", st["spur"][-6:])
        print(TAG, "Schaf-Tempo Stück 2 m/s", round(st["tier"].get_velocity().length() / 100, 2))
    p = st["pfad"]
    m = next((x for x in p if (x - st["ziel"]).length() < 3000), p[-1])
    stelle(st["tier"], m)
    stelle(figur(), m + unreal.Vector(0, 600, 0))


def c_stand():
    if bericht("Stück 3, vor dem Gehege"):
        soll(wolf(st["tier"]).get_editor_property("Luring"), "Schaf folgt bis vor das Gehege")
    st["lauf"] = False
    z = zucht()
    print(TAG, "Gehege dicht", z.get_editor_property("Geschlossen"))
    s = zucht().get_owner().get_actor_location()
    stelle(figur(), unreal.Vector(s.x - 1100, s.y, 0))
    stelle(st["tier"], unreal.Vector(s.x + 200, s.y + 1500, 0))


def d_stand():
    z = zucht()
    n = z.get_editor_property("Females") + z.get_editor_property("Males") + z.get_editor_property("Young")
    print(TAG, "im Gehege: Schafe", st["W"], "->", n, "Tier noch da", da(st["tier"]))
    soll(n == st["W"] + 1, "Schaf zählt im Gehege zum Stall")
    les.editor_request_end_play()


STEPS = [(6, hin), (9, pfad)] + [(9.5 + i * 0.6, hand) for i in range(10)] + [(24, a_stand), (31, b_stand), (34, c_stand), (39.5, d_stand)]
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"]))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))


def takt(dt):
    try:
        st["t"] += dt
        st["takt"] += dt
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                cfg.call_method("SetSectionProperties", (*SEC, VORHER))
                print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler) {fehler}")
            return
        if st["lauf"] is True and st["takt"] >= 1.0 and da(st["tier"]):
            st["takt"] = 0.0
            voraus()
        t_, fn = STEPS[st["i"]]
        if st["t"] >= t_:
            st["i"] += 1
            fn()
    except Exception as e:
        soll(False, f"Ausnahme: {e}")
        st["lauf"] = False
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} gestartet")
