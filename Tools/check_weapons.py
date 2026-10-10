# Prüfung Paket 7c Waffen und Pfeil (Plan docs/superpowers/plans/2026-10-10-paket-7c-waffen-pfeil.md). Wächst mit den Tasks.
# Aufruf: Tools/run_check.sh "Tools/check_weapons.py <Teil>" ASH-WEAPONCHECK   (Editor offen, L_AshTests geladen, kein Play)
#   tabelle  (ohne Play): Kampfaxt-Werte in allen drei Stufen (Schaden 24/28,8/33,6, Holzschaden wie das Eisenbeil – S7even 10.10.
#            „Holzschaden ja“ –, Erzschaden 0), Speer ohne Wurf-Fähigkeit,
#            Rezepte und Freischalt-Stufen der fünf Waffen-Rezepte
#   nahkampf (1 Spieler): Schwert und Kampfaxt treffen die Puppe, Kampfaxt mehr; je Treffer sinkt die Haltbarkeit; Kampfaxt und
#            Eisenbeil beschädigen den Baum; Bandit hält BP_AshSword ohne ESRPG-Modell
#   pfeil    (1 Spieler, Task 4) · werkbank (1 Spieler, Task 5) · beute (1 Spieler, Task 6) · koop (2 Spieler, Task 7)
import csv, io, json, re, sys, unreal
TAG = "ASH-WEAPONCHECK"
PART = (sys.argv[1:] or ["tabelle"])[0]
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: L_AshTests nicht geladen – Karte nicht aus dem Skript wechseln (ungespeicherte Arbeit von S7even)")
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/weapons_7c_werte.py", encoding="utf-8").read())
st = {"t": 0.0, "i": 0, "errs": [], "m": {}}
PARTS = {}          # Teilname -> [(Sekunde nach Play-Start, Funktion | None = Ende)], jeder Task trägt seinen Teil ein


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def table(name):
    dt = unreal.load_asset(DT + name)
    return {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}


def attrs(cell):
    return {t: float(v) for t, v in re.findall(r'TagName="EasyRPG\.Attributes\.Base\.(\w+)"\),Value=([-\d.]+)', cell)}


# ---------------------------------------------------------------- Teil tabelle (ohne Play)
def tabelle():
    it = table("DT_Items")
    hatchet = attrs(it["Tool_MetalHatchet"]["EquipmentAttributes"])
    print(f"{TAG} Tool_MetalHatchet: {hatchet}")
    for row, dmg in (("Weapon_Metal_Axe", 24.0), ("Weapon_Metal_Axe_Gut", 28.8), ("Weapon_Metal_Axe_Meister", 33.6)):
        a = attrs(it[row]["EquipmentAttributes"])
        print(f"{TAG} {row}: {a}")
        if abs(a.get("Damage", 0) - dmg) > 0.05:
            err(f"{row}: Schaden {a.get('Damage')} statt {dmg}")
        mult = dmg / 24.0   # Qualitätsstufe vervielfacht alle Werte gleich
        if abs(a.get("WoodcuttingDamage", 0) - hatchet.get("WoodcuttingDamage", 0) * mult) > 0.05 or a.get("MiningDamage", 0) > 0.001:
            err(f"{row}: Holz-/Erzschaden {a.get('WoodcuttingDamage')}/{a.get('MiningDamage')} statt "
                f"{hatchet.get('WoodcuttingDamage', 0) * mult:.1f}/0 (Holz wie das Eisenbeil, kein Erz)")
    for row in ("Weapon_WoodenSpear", "Weapon_WoodenSpear_Gut", "Weapon_WoodenSpear_Meister"):
        if '("Ability"' in it[row]["Handles"]:
            err(f"{row}: hat eine Fähigkeit (Werfen) – Speer soll nur stechen")
    info = {r["Row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_recipe_info.csv", encoding="utf-8"))}
    want = {"Workbench_Sword": ("Beruf", "Schmieden", "3"), "Weapon_Metal_Axe": ("Beruf", "Schmieden", "4"),
            "Weapon_Bow": ("Beruf", "Holz", "2"), "Character_WoodenSpear": ("Start", "Holz", "1"), "Ammo_Arrow": ("Start", "Holz", "1")}
    bp = table("DT_Blueprints")
    for rec, (u, p, lvl) in want.items():
        r = info.get(rec)
        if not r or (r["Unlock"], r["Profession"], r["ProfessionLevel"]) != (u, p, lvl):
            err(f"Rezept {rec}: Freischaltung {r and (r['Unlock'], r['Profession'], r['ProfessionLevel'])} statt {(u, p, lvl)}")
        if rec not in bp:
            err(f"Rezept {rec} fehlt in DT_Blueprints")
    print(f"{TAG} Teil tabelle geprüft")


# ---------------------------------------------------------------- Play-Helfer
def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host_pc():
    return unreal.GameplayStatics.get_player_controller(worlds()[0], 0)


def host_pawn():
    return host_pc().get_controlled_pawn()


def part(a, name):
    return next((c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def give(pawn, item, n):
    part(pawn, "AshWater").call_method("DebugGiveItem", (item, n))


def count(pawn, item):
    return part(pawn, "AshWater").call_method("DebugCountItem", (item,))


def manager(pc):
    return [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()][0]


def hotbar(pc):
    return manager(pc).get_editor_property("PlayerHotbar")


def slot_rows(c, n=40):
    out = []
    for k in range(n):
        try:
            m = re.search(r'RowName="([^"]*)"', c.call_method("GetItem", (k,)).export_text())
        except Exception:
            break
        out.append(m.group(1) if m and m.group(1) != "None" else "")
    return out


def equip(pc, item):
    """Gegenstand aus dem Inventar in die Schnellleiste legen und den Platz wählen (Muster check_item_bps.py); gibt den Platz zurück"""
    inv, hb = pc.call_method("GetInventoryContainer_BPI"), hotbar(pc)
    rows = slot_rows(inv)
    if item not in slot_rows(hb, 12) and item in rows:
        hb.call_method("TryAddItemFromContainer", (inv, rows.index(item), True))
    hrows = slot_rows(hb, 12)
    if item not in hrows:
        raise RuntimeError(f"{item} nicht in der Schnellleiste ({hrows})")
    manager(pc).call_method("TryToSelectHotbarSlot_Server", (hrows.index(item),))
    return hrows.index(item)


def durability(container, slot):
    m = re.search(r'Durability[^=,]*=([-\d.]+)', container.call_method("GetItem", (slot,)).export_text())
    return float(m.group(1)) if m else None


def labeled(world, label):
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor) if a.get_actor_label() == label), None)


# ---------------------------------------------------------------- Teil nahkampf (1 Spieler)
def nk_give():
    pawn = host_pawn()
    for it in ("Weapon_Sword", "Weapon_Metal_Axe", "Tool_MetalHatchet"):
        give(pawn, it, 1)


TREE_LABEL = "AshPruefBaum_7c"


def tree():
    # Prüfbaum vor dem Play in die Editor-Welt (Foliage-Bäume haben kein Label), nach dem Play entfernt; nie gespeichert
    a = eas.spawn_actor_from_class(unreal.load_asset(TREE_BP).generated_class(), SPOT_TREE, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(TREE_LABEL)
    return [a]


PREPARE = {"nahkampf": tree}


def life(label):
    a = labeled(worlds()[0], label)
    return tree_health(a) if label == TREE_LABEL else health(a)


def nk_equip(item):
    def f():
        equip(host_pc(), item)
    return f


def nk_hit(item, label, key, n=1):
    # echter Weg (Vorab-Test 7c): Figur 1,2 m vor das Ziel, zum Ziel drehen, Maustaste drücken; nk_release lässt 0,15 s später los
    def f():
        pc, pawn = host_pc(), host_pawn()
        target = labeled(worlds()[0], label)
        slot = slot_rows(hotbar(pc), 12).index(item)
        tl = target.get_actor_location()
        pawn.set_actor_location(unreal.Vector(tl.x - 120.0, tl.y, pawn.get_actor_location().z), False, True)
        face(pawn, tl)
        st["m"][key] = (life(label), durability(hotbar(pc), slot), slot)
        swing(pawn, slot)
    return f


def nk_release(key):
    def f():
        swing_release(host_pawn(), st["m"][key][2])
    return f


def nk_read(item, label, key, n=1):
    def f():
        pc = host_pc()
        h0, d0, slot = st["m"][key]
        h1, d1 = life(label), durability(hotbar(pc), slot)
        st["m"][key + "_dmg"] = h0 - h1
        print(f"{TAG} {item} → {label}: Leben {h0:.1f} → {h1:.1f}, Haltbarkeit {d0} → {d1}")
        if label == DUMMY_LABEL:
            if h1 >= h0:
                err(f"{item}: kein Schaden an der Puppe")
            if d0 is None or d1 is None or abs((d0 - d1) - DUR_PER_HIT * n) > 0.01:
                err(f"{item}: Haltbarkeit {d0} → {d1}, erwartet −{DUR_PER_HIT * n}")
        elif item == "Weapon_Metal_Axe" and h1 >= h0:
            err(f"Kampfaxt hat den Baum nicht beschädigt ({h0} → {h1}) – soll Holzschaden machen (S7even 10.10.)")
        elif item == "Tool_MetalHatchet" and h1 >= h0:
            err("Eisenbeil hat den Baum nicht getroffen – Prüfstelle oder Hieb falsch (Gegenprobe)")
    return f


def nk_compare():
    # Kampf_Puppe_A ist gepanzert (jeder Treffer 5, gemessen 10.10.) – Vergleich daher an den Tabellenwerten (Grundschaden der Hand,
    # GetBaseDamage folgt ihnen: Schwert ~25, Kampfaxt ~24 inkl. Zufall); im Play zählt nur: Treffer sitzt, Haltbarkeit sinkt
    it = table("DT_Items")
    s, a = attrs(it["Weapon_Sword"]["EquipmentAttributes"]).get("Damage", 0), attrs(it["Weapon_Metal_Axe"]["EquipmentAttributes"]).get("Damage", 0)
    print(f"{TAG} Grundschaden laut Tabelle: Schwert {s:.1f}, Kampfaxt {a:.1f}; an der Puppe {st['m'].get('sw_dmg', 0):.1f} / {st['m'].get('ax_dmg', 0):.1f}")
    if a <= s:
        err(f"Kampfaxt ({a:.1f}) hat nicht mehr Grundschaden als das Schwert ({s:.1f})")


def nk_bandit_sword():
    cls = unreal.load_asset("/Game/Ash/Items/Sword/BP_AshSword").generated_class()
    b = labeled(worlds()[0], "Kampf_Bandit_A")
    held = [x for x in b.get_attached_actors() if x.get_class() == cls]
    if not held:
        err(f"Kampf_Bandit_A hält kein BP_AshSword (angehängt: {[x.get_class().get_name() for x in b.get_attached_actors()]})")
        return
    ms = [c.static_mesh.get_path_name() for c in held[0].get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible()]
    if not ms or any("/EasySurvivalRPG/" in m for m in ms):
        err(f"Bandit-Schwert zeigt {ms}")


NAHKAMPF = [(8.0, nk_give), (8.5, nk_bandit_sword),
            (9.0, nk_equip("Weapon_Sword")), (10.5, nk_hit("Weapon_Sword", DUMMY_LABEL, "sw")), (10.65, nk_release("sw")),
            (12.8, nk_read("Weapon_Sword", DUMMY_LABEL, "sw")),
            (13.0, nk_equip("Weapon_Metal_Axe")), (14.5, nk_hit("Weapon_Metal_Axe", DUMMY_LABEL, "ax")), (14.65, nk_release("ax")),
            (16.8, nk_read("Weapon_Metal_Axe", DUMMY_LABEL, "ax")), (17.0, nk_compare),
            (17.5, nk_hit("Weapon_Metal_Axe", TREE_LABEL, "axt")), (17.65, nk_release("axt")), (19.8, nk_read("Weapon_Metal_Axe", TREE_LABEL, "axt")),
            (20.0, nk_equip("Tool_MetalHatchet")), (21.5, nk_hit("Tool_MetalHatchet", TREE_LABEL, "beil")), (21.65, nk_release("beil")),
            (23.8, nk_read("Tool_MetalHatchet", TREE_LABEL, "beil")),
            (24.5, None)]
PARTS["nahkampf"] = NAHKAMPF
# ---------------------------------------------------------------- Ablauf
TWO = {"koop"}      # Teile mit zwei Spielern (nur zum Paket-Abschluss)
if PART == "tabelle":
    tabelle()
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil tabelle ({len(st['errs'])} Fehler)")
else:
    STEPS = PARTS[PART]
    cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2 if PART in TWO else 1})))
    SPAWNED = list(PREPARE.get(PART, lambda: [])())     # Prüf-Hilfsobjekte in der Editor-Welt (Prüfwand), nach dem Play entfernt

    def tick(dt):
        st["t"] += dt
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                for a in SPAWNED:
                    eas.destroy_actor(a)
                cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
                print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil {PART} ({len(st['errs'])} Fehler)")
            return
        when, fn = STEPS[st["i"]]
        if st["t"] < when:
            return
        st["i"] += 1
        try:
            fn() if fn else les.editor_request_end_play()
        except Exception as e:
            err(f"Ausnahme {e}")
            st["i"] = len(STEPS)
            les.editor_request_end_play()

    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} Play gestartet Teil {PART} ({'2 Spieler' if PART in TWO else '1 Spieler'})")
