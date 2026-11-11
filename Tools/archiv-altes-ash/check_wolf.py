"""Prüfung Paket 7d Wolf (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md). Ein Teil je Aufruf; Play-Teile laufen je in
einer eigenen Play-Sitzung (Muster check_bandits.py, Sammellauf Tools/check_wolf_all.sh). Prüf-Uhr = Spielzeit des Servers.
  daten      ohne Play: Fraktion, Beziehungen, Leben, Kadaver-Beute                                         (Task 2)
  aussehen   Wolf-Modell, ABP, keine Jess-Teile, Leben 80, läuft                                             (Task 3)
  ziele      greift Bandit, Schwein, Spieler an, nie Rudel-Mitglieder; Bandit wehrt sich; Ziel tot -> nächstes (Task 4)
  biss       Bissschaden, Abstand der Bisse, Treffer-Richtung und -Abklingzeit                                (Task 4)
  einkreisen 3 Wölfe verteilen sich ums Ziel, beißen abwechselnd                                              (Task 5)
  flucht     verletzter Wolf flieht und beißt nicht mehr                                                      (Task 5)
  kadaver    Tod im Biss -> kein Nachschaden; Todes-Pose; genau ein Kadaver mit Wolf-Modell und Beute-Zeile     (Task 6)
  nacht      kurzer Teil von revier: Tag leer, Nacht wach, fern schlafend, zurück wieder da
  revier     Nacht, Nähe, Rudelgröße, Schlafen, Überlebende, 2-Tage-Regel, Morgen, Jagd, Morgen im Kampf       (Task 7)
  speichern  Revier-Speicherwerte wach/leer, Wölfe nicht einzeln gespeichert                       (Review)
  koop       zwei Spieler: Mitspieler wird gejagt und sieht Biss, Treffer, Tod, Kadaver                       (Task 8)
Aufruf: Tools/run_check.sh "Tools/check_wolf.py <teil>" ASH-WOLFCHECK   (L_AshTests_V2 offen, kein Play; koop: Play auf 2 Spieler)
        daten ohne Play: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/check_wolf.py daten" --project Ash --timeout 120"""
import csv
import io
import json
import math
import re
import sys
import unreal

TAG = "ASH-WOLFCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "aussehen"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
EN = "/Game/Ash/Characters/Enemies"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
st = {"t": 0.0, "i": 0, "errs": [], "watch": []}
h = None


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def v(r):
    """Rückgabe von call_method: einzelner Wert oder Tupel (letzter Ausgang)."""
    return r[-1] if isinstance(r, tuple) else r


def cls(path):
    a = unreal.load_asset(path)
    if not a:
        raise RuntimeError(f"Asset fehlt: {path}")
    return a.generated_class()


def rows_json(path):
    return {r["Name"]: r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(unreal.load_asset(path)))}


# ---------- Teil daten (ohne Play) ----------
def part_daten():
    base = unreal.get_default_object(cls("/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base"))
    fcls = type(base.get_editor_property("Faction"))
    names = [m.name for m in fcls] if hasattr(fcls, "__iter__") else []   # nicht jede Fassung lässt das Enum aufzählen
    if names and "WOLF" not in names:
        err(f"E_Faction ohne Wert Wolf ({names})")
    # Beweis ohne Aufzählung: die Zeile „Wolf“ lässt sich nur füllen, wenn der Enum-Wert existiert (setup_wolf_data.py prüft das)
    rel = rows_json(DT + "DT_Relationships")
    w = rel.get("Wolf")
    if not w:
        err("DT_Relationships: Zeile Wolf fehlt")
    else:
        if w["FriendlyFactions"] != ["Wolf"]:
            err(f"Wolf: Freunde {w['FriendlyFactions']} statt [Wolf]")
        for f in ("Player", "Human", "Bandit", "SmallAnimals", "Chickens", "Pigs"):
            if f not in w["EnemyFactions"]:
                err(f"Wolf: Feind {f} fehlt")
    for row in ("Player", "Human", "Bandit"):
        if "Wolf" not in rel[row]["EnemyFactions"]:
            err(f"{row}: Feind Wolf fehlt")
    att = rows_json(f"{EN}/DT_AshEnemyAttributes").get("Ash_Wolf")
    if not att or att["InitialAttributesMapped"]["MaxHealth"]["Value"] != 80:
        err(f"DT_AshEnemyAttributes Ash_Wolf: {att and att['InitialAttributesMapped']['MaxHealth']}")
    loot = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(unreal.load_asset(DT + "DT_LootLists"))
    line = next((l for l in loot.splitlines() if l.startswith("Ash_Wolf_Carcass,")), "")
    for item in ("Usable_RawMeat", "Ash_Fur", "Ash_Bone", "Ash_Sinew"):
        if item not in line:
            err(f"Beute Ash_Wolf_Carcass ohne {item}")
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")


# ---------- Play-Hilfen (ab Task 3) ----------
def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def actors(c, wi=0):
    return list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[wi], c))


def alive(c, wi=0):
    return [a for a in actors(c, wi) if a.get_editor_property("IsAlive")]


def host():
    return [p for p in actors(C["PC"]) if p.is_locally_controlled()][0]


def guest():
    """Server-Kopie der Figur des Mitspielers (Teil koop)."""
    return [p for p in actors(C["PC"]) if not p.is_locally_controlled()][0]


def ground(x, y, ignore=()):
    hit = unreal.SystemLibrary.line_trace_single(worlds()[0], unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, list(ignore), unreal.DrawDebugTrace.NONE, True)
    if not hit:                     # neben dem Boden (Rand des Felds): Höhe des Wolfsfelds
        print(f"{TAG} Hinweis: kein Boden bei ({x:.0f}, {y:.0f})")
        return 0.0
    return hit.to_tuple()[4].z


def put(a, p):
    a.set_actor_location(unreal.Vector(p.x, p.y, ground(p.x, p.y) + 100), False, True)


def lib(path, name, *args):
    o = unreal.get_default_object(cls(path))
    try:
        return o.call_method(name, args + (worlds()[0],))
    except TypeError:
        return o.call_method(name, (worlds()[0],) + args)


def spawn(which, p):
    """0 Wolf, 1 Banditen-Nahkämpfer, 2 ESRPG-Schwein – über den Prüf-Helfer BP_AshDebugSpawner (Ordner Wolfsrevier), mit KI-Controller."""
    sp = actors(cls("/Game/Ash/Dev/BP_AshDebugSpawner"))[0]
    return v(sp.call_method("DebugSpawn", (which, unreal.Vector(p.x, p.y, ground(p.x, p.y) + 100))))


def hit(victim, causer, dmg=10.0):
    dl = "/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary"
    data = v(lib(dl, "MakeCommonDamageData", dmg, cls("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee"), False))
    lib(dl, "ApplyAdvancedPointDamage", victim, data, causer.get_actor_location(), unreal.HitResult(), causer.get_controller(), causer)


def hp(a):
    return a.get_editor_property("Health")


def maxhp(a):
    return a.get_editor_property("MaxHealth")


def heal(a):
    a.call_method("ChangeHealth", (100000.0, False, None))


def kill(a):
    a.call_method("ChangeHealth", (-100000.0, False, None))


def target(a):
    return a.get_editor_property("TargetActor")


def quiet():
    """Banditen der Kampfecke (22 m südlich des Wolfsfelds) aus der Play-Kopie entfernen: Wölfe jagen sie sonst über 30 m Angriffs-
    abstand und sterben dort (ziele 10.10.). Die Karte selbst bleibt unverändert."""
    for a in actors(unreal.Character):
        if a.get_actor_label().startswith("Kampfecke_Bandit"):
            a.destroy_actor()


def hour(hh):
    actors(C["MANAGER"])[0].call_method("SetTimeOfDay", (float(hh),))


def spot():
    """Prüfplatz im Wolfsfeld (TargetPoint Wolfsfeld_Start, Tools/place_wolfsrevier.py) – außer Reichweite des Reviers."""
    return [a for a in actors(unreal.TargetPoint) if a.get_actor_label() == "Wolfsfeld_Start"][0].get_actor_location()


def off(p, dx, dy):
    return unreal.Vector(p.x + dx, p.y + dy, p.z)


C = {}
PARTS = {}   # Teil -> Liste (Spielzeit s, Funktion|None); None = Play beenden


def restore():
    if "before" in C:
        unreal.get_default_object(unreal.ConfigSettingsToolset).call_method(
            "SetSectionProperties", ("Editor", "LevelEditor", "PlayIn", json.dumps(C.pop("before"))))


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play (05.10.)
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        restore()
        print(f"{TAG} FAILED Ausnahme {e!r}")
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def _tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: Editor im Hintergrund läuft mit 3–15 Bildern/s); vor dem Play Slate-Zeit
    pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if pw:
        gt = unreal.GameplayStatics.get_time_seconds(pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or gt < st.get("_gt_prev", gt):
            st["_gt0"] = gt - (st["t"] - dt)
        st["t"] = gt - st["_gt0"]
        st["_gt_last"] = st["t"]
        st["_gt_prev"] = gt
        for f in st["watch"]:
            f()
    steps = PARTS[PART]
    if st["i"] >= len(steps):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            restore()
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = steps[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    fn() if fn else les.editor_request_end_play()


# ---------- Teile (Task 3–8 tragen hier ihre Schritte ein) ----------
# Teil aussehen (Task 3): Wolf-Modell statt Jess, ABP, Leben 80, Laufen bewegt die Beine (WalkAlpha/RunAlpha im ABP)
def a_spawn():
    hour(12)
    quiet()
    put(host(), off(spot(), 0, -1800))          # 18 m daneben, außer Sicht (ESRPG 10 m)
    st["w"] = spawn(0, spot())
    st["alpha"] = 0.0


def a_check():
    w = st["w"]
    m = w.get_editor_property("mesh")
    if not m.skeletal_mesh_asset or m.skeletal_mesh_asset.get_name() != "SK_Wolf":
        err(f"Hauptmodell {m.skeletal_mesh_asset and m.skeletal_mesh_asset.get_name()} statt SK_Wolf")
    extra = [c.get_name() for c in w.get_components_by_class(unreal.SkeletalMeshComponent)
             if c != m and c.skeletal_mesh_asset and c.is_visible()]
    if extra:
        err(f"sichtbare Zusatz-Modelle (Jess?) {extra}")
    ai = m.get_anim_instance()
    if not ai or not ai.get_class().get_name().startswith("ABP_AshWolf"):
        err(f"Animations-Blueprint {ai and ai.get_class().get_name()} statt ABP_AshWolf")
    if str(w.get_editor_property("CharacterName")) != "Wolf":      # Handtest S7even 10.10.: Wolf hatte keinen Namen
        err(f"Name „{w.get_editor_property('CharacterName')}“ statt „Wolf“")
    if abs(maxhp(w) - 80.0) > 0.5 or abs(hp(w) - 80.0) > 0.5:
        err(f"Leben {hp(w)}/{maxhp(w)} statt 80/80")
    w.get_controller().move_to_location(off(spot(), 0, 1500), 50.0)

    def watch():
        a = m.get_anim_instance()
        if a:
            st["alpha"] = max(st["alpha"], a.get_editor_property("WalkAlpha") + a.get_editor_property("RunAlpha"))
    st["watch"].append(watch)


def a_walk():
    # statt Kontrollbild: Kopf zeigt in Laufrichtung (vor der Figurenmitte), Pfoten auf dem Boden (tiefster Knochen ≈ Boden)
    w, m = st["w"], st["w"].get_editor_property("mesh")
    loc, fwd = w.get_actor_location(), w.get_actor_forward_vector()
    head = m.get_socket_location("Wolf_-Head")
    ahead = (head - loc).dot(fwd)
    feet = min(m.get_socket_location(m.get_bone_name(i)).z for i in range(m.get_num_bones())) - ground(loc.x, loc.y, [w])   # tiefster Knochen
    print(f"{TAG} aussehen: Kopf {ahead:.0f} cm vor der Mitte, tiefster Knochen {feet:.0f} cm über dem Boden")
    if ahead < 30.0:
        err(f"Kopf zeigt nicht nach vorn ({ahead:.0f} cm vor der Mitte)")
    if abs(feet) > 15.0:
        err(f"Wolf schwebt/versinkt: tiefster Knochen {feet:.0f} cm über dem Boden")
    if st["alpha"] < 0.3:
        err(f"Wolf läuft nicht sichtbar (WalkAlpha+RunAlpha höchstens {st['alpha']:.2f})")
    print(f"{TAG} aussehen: Laufen-Anteil bis {st['alpha']:.2f}, Kapsel {st['w'].capsule_component.get_scaled_capsule_half_height():.0f} cm")


PARTS["aussehen"] = [(6.0, a_spawn), (7.0, a_check), (11.0, a_walk), (11.5, None)]



# Teil ziele (Task 4): Wolf greift Bandit an, Bandit wehrt sich; Bandit tot -> Wolf lässt ab; Schwein wird angegriffen;
# zwei Wölfe nehmen sich nie gegenseitig; Spieler in 5 m wird Ziel
def z_start():
    hour(12)
    quiet()
    put(host(), off(spot(), 0, -1800))
    st["A"] = spawn(0, spot())
    st["B"] = spawn(1, off(spot(), 600, 0))


def z_bandit():
    A, B = st["A"], st["B"]
    if target(A) != B:
        err(f"Wolf greift den Banditen nicht an (Ziel {target(A) and target(A).get_name()})")
    if target(B) != A:
        err(f"Bandit wehrt sich nicht (Ziel {target(B) and target(B).get_name()})")


def z_bandit_hurt():
    A, B = st["A"], st["B"]
    if hp(B) >= maxhp(B):
        err(f"Bandit nicht gebissen ({hp(B)}/{maxhp(B)})")
    print(f"{TAG} ziele: Bandit {hp(B):.0f}/{maxhp(B):.0f}, Wolf {hp(A):.0f}/{maxhp(A):.0f}")
    heal(A)
    kill(B)


def z_next():
    A = st["A"]
    if not A.get_editor_property("IsAlive"):
        err("Wolf ist im Kampf gegen den Banditen gestorben – Prüfung ungültig")
    if target(A) == st["B"]:
        err("Wolf hält am toten Banditen fest")
    st["P"] = spawn(2, off(spot(), 600, 0))
    st["C"] = spawn(0, off(spot(), -300, 0))


def z_pig():
    A, C, P = st["A"], st["C"], st["P"]
    if st["P"] not in (target(A), target(C)) and P.get_editor_property("IsAlive"):
        err("kein Wolf greift das Schwein an")
    if P.get_editor_property("IsAlive") and hp(P) >= maxhp(P):
        err("Schwein nicht gebissen")
    if target(A) == C or target(C) == A:
        err("Wölfe greifen sich gegenseitig an")
    if P.get_editor_property("IsAlive"):
        kill(P)
    # Wolf A zurück auf den Prüfplatz, Blick +X, Spieler 5 m davor (Sichtkegel) – A kann nach dem Schwein am Feldrand stehen
    put(st["A"], spot())
    st["A"].set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), True)
    put(host(), off(spot(), 500, 0))


def z_player():
    A, C = st["A"], st["C"]
    if host() not in (target(A), target(C)):
        err("Spieler in 5 m ist kein Ziel")
    if target(A) == C or target(C) == A:
        err("Wölfe greifen sich gegenseitig an")


PARTS["ziele"] = [(6.0, z_start), (14.0, z_bandit), (22.0, z_bandit_hurt), (28.0, z_next), (38.0, z_pig), (46.0, z_player), (46.5, None)]


# Teil biss (Task 4): Bisse 12–28 Schaden, mindestens 2,7 s Abstand; Treffer von links/rechts -> AshHitDir 1/2, Abklingzeit 1,5 s
def b_start():
    hour(12)
    quiet()
    p = host()
    put(p, spot())
    heal(p)
    st["w"] = spawn(0, off(spot(), -400, 0))      # Wolf schaut nach +X (Drehung 0) -> Spieler 4 m vor ihm im Sichtkegel
    st["hp"], st["bites"] = hp(p), []

    def watch():
        now, cur = st["t"], hp(host())
        if cur < st["hp"] - 0.5:
            st["bites"].append((now, st["hp"] - cur))
        st["hp"] = cur
        if cur < 40:
            heal(host())
            st["hp"] = hp(host())
    st["watch"].append(watch)


def b_check():
    st["watch"].clear()
    b = st["bites"]
    print(f"{TAG} biss: {[(round(t, 1), round(d, 1)) for t, d in b]}")
    if len(b) < 3:
        err(f"nur {len(b)} Bisse in 14 s (erwartet ≥ 3)")
    for t, d in b:
        if not 12.0 <= d <= 28.0:
            err(f"Biss {d:.1f} Schaden (erwartet 12–28)")
    gaps = [b[i + 1][0] - b[i][0] for i in range(len(b) - 1)]
    if gaps and min(gaps) < 2.7:
        err(f"Bisse zu dicht ({min(gaps):.2f} s, erwartet ≥ 2,7)")
    if st["w"].get_editor_property("AshBiteStart") <= 0.0:
        err("AshBiteStart nie gesetzt (Mitspieler sähe keinen Biss)")


def side(sign):
    """Spieler 2 m links (sign −1) bzw. rechts (+1) neben den Wolf stellen, dann treffen."""
    def f():
        w = st["w"]
        r = w.get_actor_right_vector()
        loc = w.get_actor_location()
        put(host(), unreal.Vector(loc.x + r.x * 200 * sign, loc.y + r.y * 200 * sign, loc.z))
        hit(w, host(), 10.0)
    return f


def hit_check(want_dir, changed):
    def f():
        w = st["w"]
        hs, hd = w.get_editor_property("AshHitStart"), w.get_editor_property("AshHitDir")
        if changed and hs <= st.get("hs", 0.0):
            err(f"Treffer-Reaktion fehlt (AshHitStart {hs})")
        if not changed and hs != st.get("hs", 0.0):
            err("zweite Treffer-Reaktion innerhalb der Abklingzeit")
        if changed and hd != want_dir:
            err(f"Treffer-Richtung {hd} statt {want_dir}")
        st["hs"] = hs
    return f


PARTS["biss"] = [(6.0, b_start), (20.0, b_check), (20.5, side(-1)), (21.0, hit_check(1, True)), (21.2, side(-1)),
                 (21.6, hit_check(1, False)), (23.0, side(1)), (23.5, hit_check(2, True)), (24.0, None)]


# Teil einkreisen (Task 5): drei Wölfe um den stehenden Spieler – Nachbarn ≥ 50° auseinander, mindestens 2 verschiedene beißen,
# zwei Bisse des Rudels nie dichter als 0,7 s
def e_start():
    hour(12)
    quiet()
    p = host()
    put(p, spot())
    st["ws"] = [spawn(0, off(spot(), -500, 0)), spawn(0, off(spot(), -250, 430)), spawn(0, off(spot(), -250, -430))]   # alle westlich, Blick +X zum Spieler
    st["last"] = {w.get_name(): 0.0 for w in st["ws"]}
    st["bites"] = []
    st["next_heal"] = 0.0

    def watch():
        for w in st["ws"]:
            b = w.get_editor_property("AshBiteStart")
            if b > st["last"][w.get_name()]:
                st["last"][w.get_name()] = b
                st["bites"].append((b, w.get_name()))
        if st["t"] >= st["next_heal"]:
            heal(host())
            st["next_heal"] = st["t"] + 1.0
    st["watch"].append(watch)


def e_check():
    st["watch"].clear()
    p = host().get_actor_location()
    near = [w for w in st["ws"] if w.get_editor_property("IsAlive") and w.get_distance_to(host()) < 400]
    ang = sorted(math.degrees(math.atan2(w.get_actor_location().y - p.y, w.get_actor_location().x - p.x)) % 360 for w in near)
    gaps = [(ang[(i + 1) % len(ang)] - ang[i]) % 360 for i in range(len(ang))] if len(ang) > 1 else []
    bites = sorted(st["bites"])
    pack_gaps = [bites[i + 1][0] - bites[i][0] for i in range(len(bites) - 1)]
    print(f"{TAG} einkreisen: Winkel {[round(a) for a in ang]}, Abstände {[round(g) for g in gaps]}, Bisse {[(round(t, 1), n[-4:]) for t, n in bites]}")
    if len(near) < 3:
        err(f"nur {len(near)} Wölfe näher als 4 m am Spieler")
    if gaps and min(gaps) < 50:
        err(f"Wölfe stehen zu dicht nebeneinander ({min(gaps):.0f}°, erwartet ≥ 50°)")
    if len({n for _, n in bites}) < 2:
        err("weniger als zwei Wölfe haben gebissen")
    if pack_gaps and min(pack_gaps) < 0.7:
        err(f"zwei Rudel-Bisse in {min(pack_gaps):.2f} s (erwartet ≥ 0,7)")
    if any(target(a) == b for a in st["ws"] for b in st["ws"]):
        err("Wölfe greifen sich gegenseitig an")


PARTS["einkreisen"] = [(6.0, e_start), (22.0, e_check), (22.5, None)]


# Teil flucht (Task 5): Wolf unter 25 % Leben flieht (≥ 8 m mehr Abstand in 6 s) und beißt nicht mehr
def f_start():
    hour(12)
    quiet()
    p = host()
    put(p, spot())
    heal(p)
    st["w"] = spawn(0, off(spot(), -400, 0))      # Wolf schaut nach +X (Drehung 0) -> Spieler 4 m vor ihm im Sichtkegel


def f_wound():
    w = st["w"]
    if target(w) != host():
        err("Wolf hat den Spieler vor der Verwundung nicht als Ziel")
    w.call_method("ChangeHealth", (-65.0, False, None))      # 80 -> 15 (< 25 %)
    st["d0"], st["b0"] = w.get_distance_to(host()), w.get_editor_property("AshBiteStart")


def f_check():
    w = st["w"]
    d = w.get_distance_to(host())
    print(f"{TAG} flucht: Abstand {st['d0'] / 100:.1f} -> {d / 100:.1f} m, flieht {w.get_editor_property('AshWolf').get_editor_property('Fleeing')}")
    if not w.get_editor_property("AshWolf").get_editor_property("Fleeing"):
        err("Wolf flieht nicht")
    if d - st["d0"] < 800:
        err(f"Abstand nur um {(d - st['d0']) / 100:.1f} m gewachsen (erwartet ≥ 8 m)")
    if w.get_editor_property("AshBiteStart") > st["b0"] + 0.5:
        err("Wolf beißt nach Fluchtbeginn")


PARTS["flucht"] = [(6.0, f_start), (10.0, f_wound), (16.0, f_check), (16.5, None)]


# Teil kadaver (Task 6): Wolf stirbt mitten im Biss -> kein Schaden danach; Todes-Pose (AshDeathStart, ABP Dead); danach genau
# ein Kadaver mit Wolf-Modell, ohne sichtbaren Sack, Beute-Zeile Ash_Wolf_Carcass; der Wolf ist weg
def kd_start():
    hour(12)
    quiet()
    p = host()
    put(p, spot())
    heal(p)
    st["w"] = spawn(0, off(spot(), -400, 0))      # Wolf schaut nach +X (Drehung 0) -> Spieler 4 m vor ihm im Sichtkegel
    st["b0"], st["killed"] = 0.0, None

    def watch():
        w = st["w"]
        if st["killed"] is None and w.get_editor_property("AshBiteStart") > st["b0"]:
            st["killed"] = (st["t"], w.get_actor_location(), hp(host()))
            kill(w)                                   # im Ausholen (vor BiteHitDelay 0,35 s)
        elif st["killed"] and "dead_pose" not in st and st["t"] > st["killed"][0] + 0.3:
            st["dead_pose"] = (w.get_editor_property("AshDeathStart") > 0.0,
                               bool(w.get_editor_property("mesh").get_anim_instance().get_editor_property("Dead")))
    st["watch"].append(watch)


def kd_check1():
    if not st["killed"]:
        err("Wolf hat in 8 s nicht gebissen – Prüfung ungültig")
        return
    if hp(host()) < st["killed"][2] - 0.5:
        err(f"Biss-Schaden nach dem Tod ({st['killed'][2]:.0f} -> {hp(host()):.0f})")
    if st.get("dead_pose") != (True, True):
        err(f"keine Todes-Pose (AshDeathStart gesetzt, ABP Dead) = {st.get('dead_pose')}")


def kd_check2():
    st["watch"].clear()
    carc = cls("/Game/Ash/Items/BP_AshCarcass_Wolf")
    if any(True for _ in actors(C["WOLF"])):
        err("toter Wolf ist noch da")
    loc = st["killed"][1]
    cs = [c for c in actors(carc) if (c.get_actor_location() - loc).length() < 300]
    if len(cs) != 1:
        err(f"{len(cs)} Kadaver statt 1 am Todesort")
        return
    c = cs[0]
    body = [m for m in c.get_components_by_class(unreal.SkeletalMeshComponent) if m.get_name().startswith("AshWolfBody")]
    if not body or not body[0].skeletal_mesh_asset or body[0].skeletal_mesh_asset.get_name() != "SK_Wolf" or not body[0].is_visible():
        err("Kadaver zeigt keinen Wolf")
    else:   # statt Kontrollbild: tiefster Knochen der Todes-Pose am Boden, höchster nicht über Wolfshöhe (liegt, steht nicht)
        m, l = body[0], c.get_actor_location()
        zs = [m.get_socket_location(m.get_bone_name(i)).z for i in range(m.get_num_bones())]
        g = ground(l.x, l.y, [c])
        print(f"{TAG} kadaver: Knochen {min(zs) - g:.0f}–{max(zs) - g:.0f} cm über dem Boden")
        if abs(min(zs) - g) > 15.0 or max(zs) - g > 70.0:
            err(f"Kadaver liegt nicht am Boden (Knochen {min(zs) - g:.0f}–{max(zs) - g:.0f} cm)")
    sack = [m.get_name() for m in c.get_components_by_class(unreal.StaticMeshComponent) if m.static_mesh and m.is_visible() and not m.get_editor_property("hidden_in_game")]
    if sack:
        err(f"ESRPG-Modell am Kadaver sichtbar: {sack}")
    if str(c.get_editor_property("InitialLootHandle").row_name) != "Ash_Wolf_Carcass":
        err(f"Beute-Zeile {c.get_editor_property('InitialLootHandle').row_name}")


PARTS["kadaver"] = [(6.0, kd_start), (14.0, kd_check1), (17.0, kd_check2), (17.5, None)]


# Teil revier (Task 7, Wolfsrevier_Feld): Tag -> kein Rudel; Nacht + Spieler nah -> 2–3 Wölfe; Spieler fern -> weg (Überlebende
# gemerkt); zurück -> dieselben; alle tot -> Leerstand-Tag; +1 Tag -> leer; +2 Tage -> neues Rudel; Morgen ohne Kampf -> weg;
# Nacht + Spieler in HuntRadius -> Jagd; Morgen MITTEN im Kampf -> bleiben; Spieler fern -> weg. Nie mehr als PackMax am Revier.
def den():
    return [d for d in actors(cls("/Game/Ash/Systems/Combat/BP_AshWolfDen")) if d.get_actor_label() == "Wolfsrevier_Feld"][0]


def at_den(dy):
    return off(den().get_actor_location(), 0, dy)


def pack():
    d = den()
    return [w for w in alive(C["WOLF"]) if w.get_distance_to(d) < 6000]


def rudel_karte():   # ohne den fest gesetzten Prüfwolf des Materialraums
    return [w for w in alive(C["WOLF"]) if w.get_actor_label() != "Ash_Mat_Ziel_Wolf"]


def r_state(name):
    d, m = den(), actors(C["MANAGER"])[0]
    print(f"{TAG} {name}: Wölfe {len(pack())} (Karte {len(alive(C['WOLF']))}), aktiv {d.get_editor_property('Active')}, "
          f"ruhend {d.get_editor_property('DormantAlive')}, leer seit {d.get_editor_property('EmptySinceDay')}, Tag {m.get_editor_property('DayCount')}")


def r_start():
    st["home"] = at_den(13000)                                   # 130 m: fern (über 100 m, AshFernAbstand; unter 200 m)
    hour(12)
    r_state("Start, Spieler fern, Tag")
    if rudel_karte() or den().get_editor_property("Active"):
        err("Wölfe/Revier wach, obwohl Tag und kein Spieler nah")
    put(host(), at_den(-3300))                                   # 33 m: nah (< 80), außer Jagd (> 25)
    st["max"] = 0

    def watch():
        st["max"] = max(st["max"], len(pack()))
        if hp(host()) < 50:
            heal(host())
    st["watch"].append(watch)


def r_day_near():
    r_state("Tag, Spieler nah")
    if pack():
        err("Rudel am Tag")
    hour(22)


def r_night():
    r_state("Nacht, Spieler nah")
    n = len(pack())
    st["n"] = n
    if not 2 <= n <= 3:
        err(f"{n} Wölfe statt 2–3")
    if not den().get_editor_property("Active"):
        err("Revier nicht aktiv")
    put(host(), st["home"])


def r_far():
    r_state("Spieler fern")
    if rudel_karte():
        err(f"{len(rudel_karte())} Wölfe noch auf der Karte")
    if den().get_editor_property("DormantAlive") != st["n"]:
        err(f"Revier merkt {den().get_editor_property('DormantAlive')} statt {st['n']} Überlebende")
    put(host(), at_den(-3300))


def r_back():
    r_state("Spieler zurück")
    if len(pack()) != st["n"]:
        err(f"{len(pack())} statt {st['n']} Wölfe zurück")
    for w in pack():
        kill(w)


def r_empty():
    r_state("alle tot")
    if den().get_editor_property("EmptySinceDay") != actors(C["MANAGER"])[0].get_editor_property("DayCount"):
        err("Revier hat den Tag des Leerwerdens nicht gemerkt")


def skip_night(days):
    def f():
        m = actors(C["MANAGER"])[0]
        for _ in range(days):      # SkipToMorning zählt den Tag nur weiter, wenn es schon nach dem Morgen ist (Muster check_bandit_camp)
            m.call_method("SetTimeOfDay", (12.0,))
            m.call_method("SkipToMorning")
        hour(22)
    return f


def r_one_day():
    r_state("1 Tag später, Nacht")
    if pack():
        err("Rudel vor Ablauf von RespawnDays neu")


def r_two_days():
    r_state("2 Tage später, Nacht")
    n = len(pack())
    st["n2"] = n
    if not 2 <= n <= 3:
        err(f"{n} Wölfe statt 2–3 nach 2 Tagen")
    hour(7)


def r_morning():
    r_state("Morgen, kein Kampf")
    if pack():
        err("Wölfe bleiben am Morgen, obwohl sie nicht kämpfen")
    if den().get_editor_property("DormantAlive") != st["n2"]:
        err(f"Revier merkt {den().get_editor_property('DormantAlive')} statt {st['n2']}")
    hour(22)
    put(host(), at_den(-1500))                                   # 15 m: Jagd


def r_hunt():
    r_state("Nacht, Spieler in Jagdweite")
    if len(pack()) != st["n2"]:
        err(f"{len(pack())} statt {st['n2']} Wölfe in der Nacht danach")
    if not any(target(w) == host() for w in pack()):
        err("Rudel jagt den Spieler nicht")
    hour(7)


def r_dawn_fight():
    r_state("Morgen mitten im Kampf")
    if not pack():
        err("Wölfe verschwinden mitten im Kampf")
    put(host(), st["home"])


def r_end():
    r_state("Spieler fern, Morgen")
    if rudel_karte():
        err("Wölfe bleiben, obwohl alle Spieler fern sind")
    if st["max"] > 3:
        err(f"bis zu {st['max']} Wölfe gleichzeitig am Revier (PackMax 3)")


PARTS["revier"] = [(6.0, r_start), (12.0, r_day_near), (17.0, r_night), (24.0, r_far), (30.0, r_back), (36.0, r_empty),
                   (36.5, skip_night(1)), (42.0, r_one_day), (42.5, skip_night(1)), (48.0, r_two_days), (54.0, r_morning),
                   (62.0, r_hunt), (67.0, r_dawn_fight), (100.0, r_end), (100.5, None)]   # r_end: Wölfe laufen erst heim (S7even 10.10.)


# Teil koop (Task 8, Play auf 2 Spieler): Mitspieler wird nachts gejagt und gebissen; in SEINER Welt kommen Biss, Treffer, Tod
# und Kadaver an (replizierte Zeitwerte gleich, sein ABP hat sie verarbeitet, Kadaver zeigt den Wolf)
def k_start():
    if len(worlds()) < 2:
        err("Play läuft nicht mit 2 Spielern")
        return
    quiet()
    den_loc = [d for d in actors(cls("/Game/Ash/Systems/Combat/BP_AshWolfDen")) if d.get_actor_label() == "Wolfsrevier_Feld"][0].get_actor_location()
    hour(22)
    put(host(), off(den_loc, 0, -3300))        # Host nah, außer Jagdweite
    put(guest(), off(den_loc, 0, -1500))       # Mitspieler in Jagdweite -> nächster Spieler
    st["gbites"] = 0
    st["gb"] = {}

    def watch():
        for w in alive(C["WOLF"]):
            b = w.get_editor_property("AshBiteStart")
            if b > st["gb"].get(w.get_name(), 0.0) and target(w) == guest():
                st["gbites"] += 1
            st["gb"][w.get_name()] = b
        for p in (host(), guest()):
            if hp(p) < 50:
                heal(p)
    st["watch"].append(watch)


def client_wolves():
    return list(actors(C["WOLF"], 1))


def k_hunt():
    if not any(target(w) == guest() for w in alive(C["WOLF"])):
        err("Rudel jagt den Mitspieler nicht")


def k_bite():
    if st["gbites"] < 1:
        err("Mitspieler nicht gebissen")
    sw = {w.get_name(): w for w in alive(C["WOLF"])}
    cw = client_wolves()
    if len(cw) != len(sw):
        err(f"Mitspieler sieht {len(cw)} Wölfe, Server hat {len(sw)}")
    seen = 0
    for w in cw:
        m = w.get_editor_property("mesh")
        if not m.skeletal_mesh_asset or m.skeletal_mesh_asset.get_name() != "SK_Wolf":
            err("Wolf beim Mitspieler ohne Wolf-Modell")
        b = w.get_editor_property("AshBiteStart")
        if b > 0 and abs(m.get_anim_instance().get_editor_property("LastBiteSeen") - b) < 0.01:
            seen += 1
    if seen < 1:
        err("kein Biss im ABP des Mitspielers angekommen")
    st["victim"] = alive(C["WOLF"])[0]
    put(host(), off(st["victim"].get_actor_location(), -200, 0))
    hit(st["victim"], host(), 10.0)


def k_hit():
    v_ = st["victim"]
    hs = v_.get_editor_property("AshHitStart")
    # Client-Kopie = nächster Wolf in der Client-Welt (Abstand über beide Welten, nur Zahlen; Laufen + Netz-Verzug < 2 m)
    cw = sorted(client_wolves(), key=lambda w: w.get_distance_to(v_))
    if not cw or cw[0].get_distance_to(v_) > 200:
        err("getroffener Wolf beim Mitspieler nicht gefunden")
        return
    c = cw[0]
    if abs(c.get_editor_property("AshHitStart") - hs) > 0.01 or hs <= 0:
        err(f"Treffer-Zeit beim Mitspieler {c.get_editor_property('AshHitStart')} statt {hs}")
    if abs(c.get_editor_property("mesh").get_anim_instance().get_editor_property("LastHitSeen") - hs) > 0.01:
        err("Treffer im ABP des Mitspielers nicht verarbeitet")
    st["vloc"] = v_.get_actor_location()
    kill(v_)


def k_dead():
    st["watch"].clear()
    carc = cls("/Game/Ash/Items/BP_AshCarcass_Wolf")
    cs = [c for c in actors(carc, 1) if (c.get_actor_location() - st["vloc"]).length() < 300]
    if len(cs) != 1:
        err(f"Mitspieler sieht {len(cs)} Kadaver statt 1")
        return
    body = [m for m in cs[0].get_components_by_class(unreal.SkeletalMeshComponent) if m.get_name().startswith("AshWolfBody")]
    if not body or not body[0].skeletal_mesh_asset or not body[0].is_visible():
        err("Kadaver beim Mitspieler ohne Wolf-Modell")
    if len(client_wolves()) != len(alive(C["WOLF"])):
        err(f"Mitspieler sieht {len(client_wolves())} Wölfe, Server hat {len(alive(C['WOLF']))} lebende (toter Wolf noch da?)")


PARTS["koop"] = [(6.0, k_start), (16.0, k_hunt), (26.0, k_bite), (27.0, k_hit), (31.0, k_dead), (31.5, None)]


# Teil speichern (Review 7d): Wölfe werden nicht einzeln gespeichert; ein waches Revier speichert die Lebenden als ruhend
# (sonst nach dem Laden nie wieder ein Rudel); leer gespeichert -> 0 und Leerstand-Tag
def saved_vars():
    txt = " ".join(str(x) for x in v(den().call_method("GetFormattedVariables_BPI")))
    out = {}
    for k in ("EmptySinceDay", "DormantAlive"):
        m = re.search(k + r"\D*?(-?\d+)", txt)
        out[k] = int(m.group(1)) if m else None
    return out, txt


def s_start():
    hour(22)
    quiet()
    put(host(), at_den(-3300))


def s_check():
    ws = pack()
    st["n"] = len(ws)
    if not ws:
        err("kein Rudel in der Nacht – Prüfung ungültig")
        return
    if not all(v(w.call_method("DoesIgnoreSaveLoad_BPI")) for w in ws):
        err("Wolf wird einzeln gespeichert (DoesIgnoreSaveLoad_BPI nicht wahr)")
    sv, txt = saved_vars()
    print(f"{TAG} speichern: wach mit {len(ws)} Wölfen -> {sv}")
    if sv["DormantAlive"] != len(ws):
        err(f"wach gespeichert: DormantAlive {sv['DormantAlive']} statt {len(ws)} ({txt[:120]})")
    for w in ws:
        kill(w)


def s_check_empty():
    sv, txt = saved_vars()
    day = actors(C["MANAGER"])[0].get_editor_property("DayCount")
    print(f"{TAG} speichern: leer -> {sv}")
    if sv["DormantAlive"] != 0 or sv["EmptySinceDay"] != day:
        err(f"leer gespeichert: {sv} statt DormantAlive 0, EmptySinceDay {day}")


PARTS["speichern"] = [(6.0, s_start), (12.0, s_check), (17.0, s_check_empty), (17.5, None)]


# Teil heimweg (S7even 10.10.: „er soll zurück gehen“): Spieler läuft mitten in der Jagd weit weg (über DeactivateRadius) -> die
# Wölfe verschwinden NICHT sofort, sie laufen zum Revier zurück; erst wenn alle daheim sind und keiner mehr jagt, schläft das Revier
def h_start():
    st["home"] = at_den(13000)
    print(f"{TAG} heimweg: Start {den().get_distance_to(host()) / 100:.0f} m vom Revier")
    hour(22)
    quiet()
    put(host(), at_den(-2400))                                   # 24 m: Jagd, Wölfe kommen weit aus dem Revier (DenRadius 12 m)


def h_hunted():
    st["n"] = len(pack())
    if not st["n"] or not any(target(w) == host() for w in pack()):
        err(f"kein jagendes Rudel ({st['n']} Wölfe)")
    put(host(), st["home"])                                      # weit weg (> DeactivateRadius 100 m, < 200 m)


def h_still():
    r_state("Spieler weg, kurz danach")
    print(f"{TAG} heimweg: Abstände zum Revier {[round(w.get_distance_to(den()) / 100) for w in pack()]} m")
    if not pack():
        err("Wölfe verschwinden sofort, statt zum Revier zurückzulaufen")


def h_home():
    r_state("Spieler weg, später")
    if rudel_karte():
        err(f"{len(rudel_karte())} Wölfe noch wach, obwohl sie zurück sein müssten")
    if den().get_editor_property("DormantAlive") != st["n"]:
        err(f"Revier merkt {den().get_editor_property('DormantAlive')} statt {st['n']} Überlebende")


PARTS["heimweg"] = [(6.0, h_start), (16.0, h_hunted), (19.0, h_still), (39.0, h_home), (39.5, None)]
PARTS["nacht"] = [(6.0, r_start), (12.0, r_day_near), (17.0, r_night), (24.0, r_far), (30.0, r_back), (30.5, None)]   # kurz: nachts wach, fern schlafend, zurück wieder da


if PART == "daten":
    part_daten()
else:
    if not ues.get_editor_world().get_path_name().startswith(MAP):
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen")
        les.load_level(MAP)
    C.update(WOLF=cls(f"{EN}/BP_AshEnemy_Wolf"), PC=cls("/Game/Ash/Characters/Player/BP_AshPlayerCharacter"),
             MANAGER=cls("/Game/Ash/Systems/Weather/BP_AshWeatherManager"))
    if PART not in PARTS:
        raise RuntimeError(f"{TAG}: Teil {PART} unbekannt ({sorted(PARTS)})")
    # Spielerzahl und (bei koop) Netzmodus nur für den Lauf (Muster check_weapons 7c; S7even stellt für Koop auf Standalone)
    cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    C["before"] = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"}
                                                             if PART == "koop" else {"PlayNumberOfClients": 1})))
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet ({PART})")
