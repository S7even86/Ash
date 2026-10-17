# Prüfungen Bogen-Kapitel (Plan docs/superpowers/plans/2026-10-17-bogen-kapitel.md). Wächst mit den Tasks.
# Aufruf: Tools/run_check.sh "Tools/check_bogen.py <Teil>" ASH-BOGEN   (Editor offen, kein Play, L_AshTests geladen)
#   kern (1 Spieler, Task 2+3): Haltung (AC_AshBogen.Zustand 0/1/2), ohne Pfeile kein Spannen, Spannen -> gespannt, Schuss (BP_AshPfeil
#        fliegt, Pfeil -1, Bogen-Haltbarkeit -1), Abbruch unter 0,25 und durch Loslassen der rechten Taste (nichts verbraucht),
#        Wechsel aufs Schwert beim Spannen (Zustand 0, nichts verbraucht, Drehregel zurück)
#   pfeile (1 Spieler, Task 3, Ersatz für check_weapons pfeilarten/pfeil): nur Eisenpfeile -> AshLastAmmo Eisen, BP_AshPfeil trägt
#        AmmoItem Eisen und Schadens-Faktor 1,5 × Spann × Kraft, steckt als Eisenpfeil in der Prüfwand (Bruch 0 für den Lauf)
# Ruling Task 2/3: mehrere Plan-Teile laufen in einem Play-Lauf (Grafikspeicher, Gedächtnis „Keine Nacht-Play-Ketten“).
import json
import re
import sys
import unreal

TAG = "ASH-BOGEN"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
PART = sys.argv[1] if len(sys.argv) > 1 else "kern"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: L_AshTests nicht geladen – Karte nicht aus dem Skript wechseln (ungespeicherte Arbeit von S7even)")
NORMAL = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
GI = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class())
OLD_CLASS = GI.get_editor_property("PlayerCharacterClass")
SPOT = unreal.Vector(600.0, -1300.0, 120.0)
PFEIL = "/Game/Ash/Items/Arrow/BP_AshPfeil"
ITEM_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"
SPOT_PLAYER = unreal.Vector(5600.0, -600.0, 120.0)   # freie Fläche aus weapons_7c_werte.py
SPOT_WALL = unreal.Vector(5600.0, -1400.0, 150.0)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def pawn():
    return unreal.GameplayStatics.get_player_controller(world(), 0).get_controlled_pawn()


def bogen():
    return next((c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshBogen"), None)


def zustand():
    b = bogen()
    return (b.get_editor_property("Zustand"), round(b.get_editor_property("SpannAnteil"), 2)) if b else (None, None)


def pcm():
    pc = pawn().get_controller()
    return pc, [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()][0]


def slots(c, n):
    # [(Zeile, Menge, Haltbarkeit)] je Platz
    out = []
    for k in range(n):
        try:
            t = c.call_method("GetItem", (k,)).export_text()
        except Exception:
            break
        row = re.search(r'RowName="([^"]*)"', t)
        amt = re.search(r'Amount_[^=]*=(\d+)', t)
        dur = re.search(r'Durability_[^=]*=([-\d.]+)', t)
        out.append((row.group(1) if row and row.group(1) != "None" else "", int(amt.group(1)) if amt else 0, float(dur.group(1)) if dur else None))
    return out


def behaelter():
    pc, man = pcm()
    return pc.call_method("GetInventoryContainer_BPI"), man.get_editor_property("PlayerHotbar")


def menge(row):
    inv, hb = behaelter()
    return sum(a for r, a, _ in slots(inv, 40) + slots(hb, 12) if r == row)


def geben(item, n):
    def fn():
        next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", (item, n))
    return fn


def equip(item):
    def fn():
        geben(item, 1)()
        pc, man = pcm()
        inv, hb = behaelter()
        hr = [r for r, _, _ in slots(hb, 12)]
        ir = [r for r, _, _ in slots(inv, 40)]
        if item not in hr and item in ir:
            hb.call_method("TryAddItemFromContainer", (inv, ir.index(item), True))
        hr = [r for r, _, _ in slots(hb, 12)]
        if item not in hr:
            err(f"{item} nicht in der Schnellleiste ({hr})")
            return
        st["slot"] = hr.index(item)
        man.call_method("TryToSelectHotbarSlot_Server", (st["slot"],))
    return fn


def rechts(release):
    # wie die rechte Maustaste: Manager-Server-Weg (ESRPG SetAimingMode)
    def fn():
        pc, man = pcm()
        man.call_method("TryHotbarSlotSubInteraction_Server", (release, st["slot"]))
    return fn


def links(release):
    # wie die linke Maustaste: ItemMainInteraction(Release, Schnellleiste, Platz) auf dem Server (1 Spieler = Wirt)
    def fn():
        inv, hb = behaelter()
        pawn().call_method("ItemMainInteraction", (release, hb, st["slot"]))
    return fn


def pfeile_im_flug():
    cls = unreal.load_asset(PFEIL)
    return len(unreal.GameplayStatics.get_all_actors_of_class(world(), cls.generated_class())) if cls else -1


def haltbarkeit():
    inv, hb = behaelter()
    return slots(hb, 12)[st["slot"]][2]


def diag(label):
    def fn():
        p, b = pawn(), bogen()
        werte = {k: p.get_editor_property(k) for k in ("ShouldCharging", "IsCharged", "ShouldAiming")}
        try:
            werte["ArtMenge_Holz"] = b.call_method("BgArtMenge", ("Ammo_Arrow_Wood",))
        except Exception as e:
            werte["ArtMenge_Holz"] = f"? {e}"
        werte["PfeilArt"] = str(b.get_editor_property("PfeilArt"))
        werte["Zustand"] = zustand()
        werte["Hand"] = p.get_editor_property("UsableItemActor").get_name() if p.get_editor_property("UsableItemActor") else None
        print(f"{TAG} Diagnose {label}: {werte}")
    return fn


def roh_bogen():
    inv, hb = behaelter()
    print(f"{TAG} Rohtext Bogen-Platz: {hb.call_method('GetItem', (st['slot'],)).export_text()[:700]}")


def merken(key):
    def fn():
        st[key] = {"holz": menge("Ammo_Arrow_Wood"), "flug": pfeile_im_flug(), "halt": haltbarkeit()}
        print(f"{TAG} Stand {key}: {st[key]} Zustand {zustand()}")
    return fn


def zustand_ist(label, want, spann_min=None):
    def fn():
        z, s = zustand()
        print(f"{TAG} Zustand {label}: {z} Spann {s}")
        if z != want:
            err(f"{label}: Zustand {z}, erwartet {want}")
        if spann_min is not None and (s is None or s < spann_min):
            err(f"{label}: SpannAnteil {s} < {spann_min}")
    return fn


def verbraucht(label, von, holz, flug, halt):
    # Unterschiede zum Stand `von`: Holzpfeile (-1 = einer weg), neue Pfeile im Flug, Bogen-Haltbarkeit
    def fn():
        a = st[von]
        b = {"holz": menge("Ammo_Arrow_Wood"), "flug": pfeile_im_flug(), "halt": haltbarkeit()}
        d = {"holz": b["holz"] - a["holz"], "flug": b["flug"] - a["flug"],
             "halt": None if a["halt"] is None or b["halt"] is None else round(b["halt"] - a["halt"], 2)}
        print(f"{TAG} Verbrauch {label}: {d}")
        if d["holz"] != holz:
            err(f"{label}: Holzpfeile {d['holz']:+d}, erwartet {holz:+d}")
        if d["flug"] < flug or (flug == 0 and d["flug"] != 0):
            err(f"{label}: Pfeile im Flug {d['flug']:+d}, erwartet {flug:+d}")
        if halt is not None and (d["halt"] is None or (halt < 0) != (d["halt"] < 0)):
            err(f"{label}: Bogen-Haltbarkeit {d['halt']}, erwartet {'weniger' if halt < 0 else 'gleich'}")
        if halt == 0 and d["halt"] not in (0, 0.0, None):
            err(f"{label}: Bogen-Haltbarkeit {d['halt']}, erwartet gleich")
    return fn


def drehregel_zurueck(label):
    def fn():
        cm = pawn().get_editor_property("character_movement")
        o, w = cm.get_editor_property("orient_rotation_to_movement"), cm.get_editor_property("use_controller_desired_rotation")
        print(f"{TAG} Drehregel {label}: OrientToMovement {o}, ControllerDesired {w}, AshBogenDreht {pawn().get_editor_property('AshBogenDreht')}")
        if pawn().get_editor_property("AshBogenDreht"):
            err(f"{label}: Bogen-Drehregel noch aktiv")
    return fn


def setup():
    GI.set_editor_property("PlayerCharacterClass", OLD_CLASS)
    p = pawn()
    p.set_actor_location(SPOT, False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    p.call_method("ChangeEnergy", (1000.0, False))
    if not bogen():
        err("Bauteil AshBogen fehlt an der Figur")
    st["holz_start"] = menge("Ammo_Arrow_Wood")
    print(f"{TAG} Figur {p.get_class().get_name()}, Holzpfeile beim Start {st['holz_start']}, Pfeile im Inventar "
          f"{[(r, menge(r)) for r in ('Ammo_Arrow', 'Ammo_Arrow_Wood', 'Ammo_Arrow_Iron', 'Ammo_Arrow_Steel')]}")


def ohne_pfeile():
    if any(menge(r) for r in ("Ammo_Arrow", "Ammo_Arrow_Wood", "Ammo_Arrow_Iron", "Ammo_Arrow_Steel")):
        print(f"{TAG} ohne Pfeile: übersprungen (Startinventar hat Pfeile)")
        st["ohne_skip"] = True


def ohne_pfeile_ist():
    if st.get("ohne_skip"):
        return
    zustand_ist("ohne Pfeile gedrückt", 2)()
    if pawn().get_editor_property("ShouldCharging"):
        err("ohne Pfeile: ShouldCharging bleibt an")


if PART == "kern":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, zustand_ist("Bogen in der Hand", 1)),
             (8.1, rechts(False)), (8.6, zustand_ist("zielen", 2)),
             (8.65, roh_bogen), (8.7, ohne_pfeile), (8.8, links(False)), (9.2, ohne_pfeile_ist), (9.25, links(True)),
             (9.3, geben("Ammo_Arrow_Wood", 10)),
             # Schuss
             (9.6, merken("s0")), (9.7, links(False)), (9.9, diag("nach Drücken")), (10.0, zustand_ist("spannen", 3)), (11.4, zustand_ist("gespannt", 4, 0.99)),
             (11.5, links(True)), (11.55, verbraucht("Schuss", "s0", -1, 1, -1)), (11.6, zustand_ist("nach dem Schuss", 2)),
             # Abbruch unter 0,25
             (12.6, merken("a0")), (12.7, links(False)), (12.8, links(True)), (12.9, verbraucht("Abbruch kurz", "a0", 0, 0, 0)),
             (13.0, zustand_ist("nach Abbruch kurz", 2)),
             # Abbruch durch rechte Taste
             (13.5, links(False)), (14.3, rechts(True)), (14.6, zustand_ist("rechte Taste los", 1)), (14.7, links(True)),
             (14.8, verbraucht("Abbruch rechts", "a0", 0, 0, 0)),
             # Wechsel aufs Schwert beim Spannen
             (15.0, rechts(False)), (15.4, merken("w0")), (15.5, links(False)), (16.0, equip("Weapon_Sword")), (16.5, diag("nach Schwert")),
             (17.5, zustand_ist("Schwert", 0)), (17.6, verbraucht("Wechsel", "w0", 0, 0, None)), (17.7, drehregel_zurueck("Schwert")), (17.75, lambda: pawn().get_editor_property("ShouldCharging") and err("Schwert: ShouldCharging bleibt an")),
             (18.0, None)]

def direkt(label, fn_name, args=()):
    def fn():
        p = pawn()
        ziel = bogen() if fn_name == "BgEingabe" else p
        if fn_name == "BgEingabe":
            inv, hb = behaelter()
            args2 = (False, hb, st["slot"])
        else:
            args2 = args
        try:
            r = ziel.call_method(fn_name, args2)
        except Exception as e:
            r = f"? {e}"
        print(f"{TAG} Direkt {label}: {fn_name} -> {r}, Zustand {zustand()}, ShouldCharging {p.get_editor_property('ShouldCharging')}, PfeilArt {bogen().get_editor_property('PfeilArt')}")
    return fn


if PART == "diag":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 10)), (8.0, rechts(False)), (8.5, zustand_ist("zielen", 2)),
             (8.6, direkt("Haken", "AshBogenSpannen")), (8.8, rechts(True)), (9.2, rechts(False)), (9.5, direkt("TryCharge", "TryChargeInteraction")),
             (9.8, rechts(True)), (10.2, rechts(False)), (10.5, direkt("Eingabe", "BgEingabe")), (11.0, None)]

def pfeil_cdo():
    return unreal.get_default_object(unreal.load_asset(PFEIL).generated_class())


def bruch(v):
    def fn():
        st.setdefault("bruch0", pfeil_cdo().get_editor_property("BreakChanceWorld"))
        pfeil_cdo().set_editor_property("BreakChanceWorld", v)
    return fn


def an_wand():
    p = pawn()
    p.set_actor_location(SPOT_PLAYER, False, True)
    yaw = unreal.MathLibrary.find_look_at_rotation(p.get_actor_location(), SPOT_WALL).yaw
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)


def flug_lesen():
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(PFEIL).generated_class()):
        st["flug"] = (str(a.get_editor_property("AmmoItem")), a.get_editor_property("MinDamageMultiplier"), a.get_editor_property("MaxDamageMultiplier"))


def pfeile_pruefen():
    cdo = pfeil_cdo()
    base = cdo.get_editor_property("MaxDamageMultiplier")
    last = str(pawn().get_editor_property("AshLastAmmo"))
    print(f"{TAG} Pfeile: AshLastAmmo {last}, Geschoss {st.get('flug')}, Standard Max {base}")
    if last != "Ammo_Arrow_Iron":
        err(f"AshLastAmmo {last} statt Ammo_Arrow_Iron")
    fl = st.get("flug")
    if not fl:
        err("kein BP_AshPfeil im Flug gesehen")
    else:
        if fl[0] != "Ammo_Arrow_Iron":
            err(f"Geschoss AmmoItem {fl[0]} statt Ammo_Arrow_Iron")
        if abs(fl[2] - base * 1.5) > 0.02:
            err(f"Geschoss MaxDamageMultiplier {fl[2]:.3f} statt {base * 1.5:.3f} (Eisen 1,5 × voll gespannt × Kraft 1)")
    rows = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(ITEM_C).generated_class()):
        m = re.search(r'RowName="([^"]*)"', a.get_editor_property("ItemData").export_text())
        if m and m.group(1).startswith("Ammo_Arrow") and (a.get_actor_location() - SPOT_WALL).length() < 400:
            rows.append(m.group(1))
    print(f"{TAG} Pfeile: an der Wand {rows}")
    if not rows or any(r != "Ammo_Arrow_Iron" for r in rows):
        err(f"Pfeile an der Wand {rows}, erwartet nur Ammo_Arrow_Iron")


def wand():
    a = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"), SPOT_WALL, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector(4.0, 0.5, 3.0))
    a.set_actor_label("AshPruefWand_Bogen")
    return [a]


PREPARE = {}
if PART == "pfeile":
    PREPARE["pfeile"] = wand
    STEPS = [(6.0, setup), (6.2, an_wand), (6.3, bruch(0.0)), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Iron", 6)),
             (8.0, an_wand), (8.2, rechts(False)), (8.8, links(False)), (10.2, zustand_ist("gespannt", 4, 0.99)), (10.3, links(True))] +             [(10.3 + 0.02 * i, flug_lesen) for i in range(1, 30)] + [(12.5, pfeile_pruefen), (12.8, None)]


def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0 and st["t"] == 0.0:
        return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            restore()
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} {PART} ({len(st['errs'])} Fehler)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
st["before"] = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
# Grafik leicht (Muster check_gasp_bewegung.py, Abstürze E_OUTOFMEMORY 16.10.)
LEICHT = {"r.ScreenPercentage": 50, "r.TSR.History.ScreenPercentage": 100, "r.Shadow.Virtual.Enable": 0,
          "r.DynamicGlobalIlluminationMethod": 0, "r.ReflectionMethod": 0}
st["cvars"] = {n: unreal.SystemLibrary.get_console_variable_float_value(n) for n in LEICHT}


def cvars_setzen(werte):
    for n, v in werte.items():
        unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), f"{n} {v:g}")


def restore():
    GI.set_editor_property("PlayerCharacterClass", OLD_CLASS)
    if "bruch0" in st:
        pfeil_cdo().set_editor_property("BreakChanceWorld", st.pop("bruch0"))
    for a in st.pop("vorbereitet", []):
        eas.destroy_actor(a)
    if "before" in st:
        cfg.call_method("SetSectionProperties", (*SEC, json.dumps(st.pop("before"))))
    if "cvars" in st:
        cvars_setzen(st.pop("cvars"))


GI.set_editor_property("PlayerCharacterClass", NORMAL)
st["vorbereitet"] = PREPARE[PART]() if PART in PREPARE else []
cvars_setzen(LEICHT)
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet {PART}")
