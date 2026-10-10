"""Prüfung Paket 7d Wolf (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md). Ein Teil je Aufruf; Play-Teile laufen je in
einer eigenen Play-Sitzung (Muster check_bandits.py, Sammellauf Tools/check_wolf_all.sh). Prüf-Uhr = Spielzeit des Servers.
  daten      ohne Play: Fraktion, Beziehungen, Leben, Kadaver-Beute                                         (Task 2)
  aussehen   Wolf-Modell, ABP, keine Jess-Teile, Leben 80, läuft                                             (Task 3)
  ziele      greift Bandit, Schwein, Spieler an, nie Rudel-Mitglieder; Bandit wehrt sich; Ziel tot -> nächstes (Task 4)
  biss       Bissschaden, Abstand der Bisse, Treffer-Richtung und -Abklingzeit                                (Task 4)
  einkreisen 3 Wölfe verteilen sich ums Ziel, beißen abwechselnd                                              (Task 5)
  flucht     verletzter Wolf flieht und beißt nicht mehr                                                      (Task 5)
  kadaver    Tod im Biss -> kein Nachschaden; Todes-Pose; genau ein Kadaver mit Wolf-Modell und Beute-Zeile     (Task 6)
  revier     Nacht, Nähe, Rudelgröße, Schlafen, Überlebende, 2-Tage-Regel, Morgen, Jagd, Morgen im Kampf       (Task 7)
  koop       zwei Spieler: Mitspieler wird gejagt und sieht Biss, Treffer, Tod, Kadaver                       (Task 8)
Aufruf: Tools/run_check.sh "Tools/check_wolf.py <teil>" ASH-WOLFCHECK   (L_AshTests offen, kein Play; koop: Play auf 2 Spieler)
        daten ohne Play: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/check_wolf.py daten" --project Ash --timeout 120"""
import csv
import io
import json
import math
import sys
import unreal

TAG = "ASH-WOLFCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "aussehen"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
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


def hour(hh):
    actors(C["MANAGER"])[0].call_method("SetTimeOfDay", (float(hh),))


def spot():
    """Prüfplatz im Wolfsfeld (TargetPoint Wolfsfeld_Start, Tools/place_wolfsrevier.py) – außer Reichweite des Reviers."""
    return [a for a in actors(unreal.TargetPoint) if a.get_actor_label() == "Wolfsfeld_Start"][0].get_actor_location()


def off(p, dx, dy):
    return unreal.Vector(p.x + dx, p.y + dy, p.z)


C = {}
PARTS = {}   # Teil -> Liste (Spielzeit s, Funktion|None); None = Play beenden


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play (05.10.)
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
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
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet ({PART})")
