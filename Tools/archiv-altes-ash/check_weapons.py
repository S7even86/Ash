# Prüfung Paket 7c Waffen und Pfeil (Plan docs/superpowers/plans/2026-10-10-paket-7c-waffen-pfeil.md). Wächst mit den Tasks.
# Aufruf: Tools/run_check.sh "Tools/check_weapons.py <Teil>" ASH-WEAPONCHECK   (Editor offen, L_AshTests_V2 geladen, kein Play)
#   tabelle  (ohne Play): Kampfaxt-Werte in allen drei Stufen (Schaden 24/28,8/33,6, Holzschaden wie das Eisenbeil – S7even 10.10.
#            „Holzschaden ja“ –, Erzschaden 0), Speer ohne Wurf-Fähigkeit,
#            Rezepte und Freischalt-Stufen der fünf Waffen-Rezepte
#   nahkampf (1 Spieler): Schwert und Kampfaxt treffen die Puppe, Kampfaxt mehr; je Treffer sinkt die Haltbarkeit; Kampfaxt und
#            Eisenbeil beschädigen den Baum; Bandit hält BP_AshSword ohne ESRPG-Modell
#   schaerfen (1 Spieler): Schleifstein gibt +10 % für 50 Treffer, zweimal = ein Effekt, Keule nicht
#   pfeilarten (1 Spieler): Eisenpfeil wird gemerkt, fliegt mit Faktor 1,5, steckt als Eisenpfeil
#   pfeil    (1 Spieler, Task 4) · werkbank (1 Spieler, Task 5) · beute (1 Spieler, Task 6) · koop (2 Spieler, Task 7)
import csv, io, json, re, sys, unreal
TAG = "ASH-WEAPONCHECK"
PART = (sys.argv[1:] or ["tabelle"])[0]
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: L_AshTests_V2 nicht geladen – Karte nicht aus dem Skript wechseln (ungespeicherte Arbeit von S7even)")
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
    # Weapon_Bow Start/Holz/1: Bogen-Leiter 19.10. abends (Holzbogen von Anfang an)
    want = {"Workbench_Sword": ("Beruf", "Schmieden", "3"), "Weapon_Metal_Axe": ("Beruf", "Schmieden", "4"),
            "Weapon_Bow": ("Start", "Holz", "1"), "Character_WoodenSpear": ("Start", "Holz", "1"), "Ammo_Arrow": ("Start", "Holz", "1")}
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

# ---------------------------------------------------------------- Teil pfeil (1 Spieler, Task 4)
# Übungsplatz, Prüfwand 8 m vor dem Spieler. Bruch wird nicht dem Zufall überlassen: Bruch-Wahrscheinlichkeit am Geschoss-Standard
# für die Dauer des Laufs erst 0 (4 Schussversuche -> nur steckende Pfeile), dann 1 (2 Versuche -> nur Bruchstücke), danach zurück
# (nie gespeichert). Der Testweg (ItemMainInteraction) verschluckt gelegentlich das Spannen – gezählt wird, was wirklich abging.
# Steckender Pfeil = ESRPG BP_Item „Ammo_Arrow“ (Vorab-Test 7c): Physik aus, bewegt sich nicht, neues Modell, verschwindet nach
# StuckLifetime (Lebensdauer gesetzt); 5 Pfeile verbraucht, Bogen −5 Haltbarkeit; Aufheben gibt +1 und entfernt ihn.
PROJ = "/Game/Ash/Items/Arrow/BP_AshArrowProjectile"
ARROW_BROKEN = "/Game/Ash/Items/Arrow/BP_AshArrowBroken"
ITEM_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"


def actors(world, path):
    return list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.load_asset(path).generated_class()))


def stuck_arrows(world):
    out = []
    for a in actors(world, ITEM_C):
        try:
            row = re.search(r'RowName="([^"]*)"', a.get_editor_property("ItemData").export_text()).group(1)
        except Exception:
            continue
        # Pfeil-Mitte liegt bis eine Pfeil-Länge vor der Wandmitte (Spitze steckt in der Wand)
        if row == "Ammo_Arrow" and abs(a.get_actor_location().y - SPOT_WALL.y) < ARROW["length"] + 80 and abs(a.get_actor_location().x - SPOT_WALL.x) < 300:
            out.append(a)
    return out


# Testwerte auf Klassen-Standardwerten ohne Benachrichtigung: sonst markiert schon das Setzen das Paket als ungespeichert (Weitergabe an abgeleitete Klassen läuft trotzdem)
NIE = unreal.PropertyAccessChangeNotifyMode.NEVER
def proj_cdo():
    return unreal.get_default_object(unreal.load_asset(PROJ).generated_class())


def set_break(v):
    def f():
        st["m"].setdefault("break0", proj_cdo().get_editor_property("BreakChanceWorld"))
        proj_cdo().set_editor_property("BreakChanceWorld", v, NIE)
    return f


def wall():
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    a = eas.spawn_actor_from_object(cube, SPOT_WALL, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector(4.0, 0.5, 3.0))
    a.set_actor_label("AshPruefWand_7c")
    return [a]


def pf_start():
    pc, pawn = host_pc(), host_pawn()
    give(pawn, "Weapon_Bow", 1)
    give(pawn, "Ammo_Arrow", 10)
    st["m"]["bow_slot"] = equip(pc, "Weapon_Bow")
    pawn.set_actor_location(SPOT_PLAYER, False, True)
    face(pawn, SPOT_WALL)
    st["m"]["a0"] = count(pawn, "Ammo_Arrow")
    st["m"]["d0"] = durability(hotbar(pc), st["m"]["bow_slot"])


def pf_aim():
    face(host_pawn(), SPOT_WALL)
    aim(host_pawn(), st["m"]["bow_slot"], True)


def pf_state(label):
    def f():
        p = host_pawn()
        am = p.mesh.get_anim_instance()
        mont = am.get_current_active_montage() if am else None
        v = {}
        for k in ("ShouldAiming", "IsAiming", "ShouldCharging", "IsCharging", "IsCharged", "Stance"):
            try:
                v[k] = p.get_editor_property(k)
            except Exception:
                pass
        hb = slot_rows(hotbar(host_pc()), 12)
        v["Bildzeit"] = round(unreal.GameplayStatics.get_world_delta_seconds(worlds()[0]), 3)
        print(f"{TAG}   Zustand {label}: {v}, Montage {mont.get_name() if mont else None}, Schnellleiste {hb[:4]}, Bogen-Fach {st['m'].get('bow_slot')}")
    return f


def pf_charge():
    charge(host_pawn(), st["m"]["bow_slot"])


def pf_recharge():
    # ESRPG verschluckt das Drücken manchmal (Schuss-/Zielen-Übergang läuft noch) – dann loslassen und erneut drücken, wie ein Spieler
    p = host_pawn()
    if not p.get_editor_property("ShouldCharging"):
        main(p, True, st["m"]["bow_slot"])
        charge(p, st["m"]["bow_slot"])
        print(f"{TAG}   Spannen nachgedrückt")


def pf_release():
    release(host_pawn(), st["m"]["bow_slot"])


def pf_snap(key):
    def f():
        st["m"][key] = {a.get_name(): a.get_actor_location() for a in stuck_arrows(worlds()[0])}
    return f


def pf_shot_done():
    # nach einem Schussversuch: verbraucht? (der Testweg über ItemMainInteraction verschluckt manchmal das Spannen – dann zählt er nicht)
    used = st["m"]["a0"] - count(host_pawn(), "Ammo_Arrow")
    st["m"]["used"] = used
    print(f"{TAG}   Schussversuch: bisher {used} Pfeile verbraucht")


def pf_check_shots():
    w, pc, pawn = worlds()[0], host_pc(), host_pawn()
    items, broken = stuck_arrows(w), actors(w, ARROW_BROKEN)
    used = st["m"].get("used", 0)
    d1 = durability(hotbar(pc), st["m"]["bow_slot"])
    print(f"{TAG} Schüsse: {used} Pfeile verbraucht, {len(items)} stecken, {len(broken)} gebrochen, Bogen {st['m']['d0']} → {d1}")
    if used < 1:
        err("kein Schuss ging ab (Testweg) – Pfeil-Teil nicht prüfbar")
        return
    if len(items) + len(broken) != used:
        allp = []
        for a in actors(w, ITEM_C):
            try:
                if 'RowName="Ammo_Arrow"' in a.get_editor_property("ItemData").export_text():
                    allp.append([round(x) for x in a.get_actor_location().to_tuple()])
            except Exception:
                pass
        err(f"{used} Schüsse, aber {len(items)} steckende + {len(broken)} gebrochene Pfeile (alle Pfeil-Gegenstände: {allp[:8]}, Wand {SPOT_WALL})")
    if broken:
        err(f"Bruch 0 %: {len(broken)} Bruchstücke")
    if st["m"]["d0"] is None or d1 is None or abs((st["m"]["d0"] - d1) - DUR_PER_SHOT * used) > 0.01:
        err(f"Bogen-Haltbarkeit {st['m']['d0']} → {d1}, erwartet −{DUR_PER_SHOT * used}")
    first = st["m"].get("snap1", {})
    for a in items:
        ms = [c.static_mesh.get_path_name().split(".")[0] for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible()]
        moved = max(((a.get_actor_location() - p).length() for n, p in first.items() if n == a.get_name()), default=0.0)
        life = a.get_life_span()
        print(f"{TAG}   {a.get_name()}: Modell {[m.split('/')[-1] for m in ms]}, bewegt {moved:.1f} cm, Lebensdauer {life:.0f} s")
        if ARROW["mesh"] not in ms:
            err(f"{a.get_name()}: Modell {ms} statt {ARROW['mesh'].split('/')[-1]}")
        if moved > 2.0:
            err(f"{a.get_name()}: steckender Pfeil bewegt sich ({moved:.1f} cm)")
        if not 0.0 < life <= 600.0:
            err(f"{a.get_name()}: Lebensdauer {life:.0f} s, erwartet ≤ 600 (StuckLifetime)")
        # Handtest S7even 10.10.: „sie könnten ein wenig tiefer stecken“ – Spitze mindestens 12 cm in der Fläche
        lo, fw = a.get_actor_location(), a.get_actor_forward_vector()
        hit = unreal.SystemLibrary.line_trace_single(w, lo - fw * 150.0, lo + fw * 150.0, unreal.TraceTypeQuery.ECC_VISIBILITY, True,
                                                     list(stuck_arrows(w)), unreal.DrawDebugTrace.NONE, True)
        if hit:
            depth = (lo + fw * ARROW_HALF - hit.to_tuple()[4]).dot(fw)
            print(f"{TAG}   {a.get_name()}: Spitze {depth:.0f} cm in {hit.to_tuple()[9].get_actor_label() if hit.to_tuple()[9] else '?'}")
            if depth < 12.0:
                err(f"{a.get_name()}: steckt nur {depth:.0f} cm tief (erwartet ≥ 12)")
    if items:
        st["m"]["pick"] = (items[0].get_name(), count(pawn, "Ammo_Arrow"))
        pickup(pawn, items[0])


ARROW_HALF = 43.5   # SM_AshArrow 87 cm, Mitte am Ursprung, Spitze nach +X (make_arrow_meshes.py)


def pf_pick_check():
    w, pawn = worlds()[0], host_pawn()
    if "pick" not in st["m"]:
        return
    name, c0 = st["m"]["pick"]
    if any(a.get_name() == name for a in stuck_arrows(w)):
        err("aufgehobener Pfeil liegt noch da")
    if count(pawn, "Ammo_Arrow") != c0 + 1:
        err(f"Aufheben: Pfeile {c0} → {count(pawn, 'Ammo_Arrow')}, erwartet +1")


FATE_AT = None


def pf_fate(chance, key):
    # Aufprall ohne Bogen: Pfeil-Gegenstand ohne Physik (wie ESRPG ihn an der Wand ablegt) und ein ruhendes Geschoss an dieselbe Stelle,
    # dann DestroyProjectile – genau der Haken, an dem die Ash-Logik hängt
    def f():
        w = worlds()[0]
        loc = SPOT_WALL + unreal.Vector(0.0, 60.0 + (40.0 if key == "bruch" else 0.0), 0.0) + unreal.Vector(-150.0 if key == "bruch" else 150.0, 0.0, 0.0)
        tr = unreal.Transform(location=loc)
        it = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.load_asset(ITEM_C).generated_class(), tr)
        it.set_editor_property("ItemHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset(DT + "DT_Items"), row_name="Ammo_Arrow"))
        it.set_editor_property("Amount", 1)
        it.set_editor_property("SimulatePhysics", False)
        unreal.GameplayStatics.finish_spawning_actor(it, tr)
        proj_cdo().set_editor_property("BreakChanceWorld", chance, NIE)
        pr = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.load_asset(PROJ).generated_class(), tr)
        unreal.GameplayStatics.finish_spawning_actor(pr, tr)
        st["m"][key] = (it, loc, len(actors(w, ARROW_BROKEN)))
        pr.call_method("DestroyProjectile")
    return f


def pf_fate_check(key):
    def f():
        w = worlds()[0]
        it, loc, nb0 = st["m"][key]
        nb = len(actors(w, ARROW_BROKEN))
        alive = unreal.SystemLibrary.is_valid(it)
        life = it.get_life_span() if alive else None
        print(f"{TAG} Aufprall {key}: Pfeil {'liegt' if alive else 'weg'} (Lebensdauer {life}), Bruchstücke {nb0} → {nb}")
        if key == "bruch" and (alive or nb != nb0 + 1):
            err(f"Bruch 100 %: Pfeil {'liegt noch' if alive else 'weg'}, Bruchstücke {nb0} → {nb} (erwartet weg und +1)")
        if key == "stecken" and (not alive or nb != nb0 or not 0.0 < (life or 0) <= 600.0):
            err(f"Bruch 0 %: Pfeil {'liegt' if alive else 'weg'}, Lebensdauer {life}, Bruchstücke {nb0} → {nb} (erwartet liegt, ≤ 600 s, +0)")
    return f


def pf_mark_break():
    w = worlds()[0]
    # Pfeile im Inventar jetzt (nach dem Aufheben) als Bezug
    st["m"]["before_break"] = (count(host_pawn(), "Ammo_Arrow"), len(stuck_arrows(w)), len(actors(w, ARROW_BROKEN)))


def pf_check_break():
    w = worlds()[0]
    c0, s0, b0 = st["m"]["before_break"]
    shots, s1, b1 = c0 - count(host_pawn(), "Ammo_Arrow"), len(stuck_arrows(w)), len(actors(w, ARROW_BROKEN))
    print(f"{TAG} Bruch 100 %: {shots} Schüsse, Bruchstücke {b0} → {b1}, steckende Pfeile {s0} → {s1}")
    if shots < 1:
        err("Bruch 100 %: kein Schuss ging ab (Testweg)")
    elif b1 - b0 != shots or s1 > s0:
        err(f"Bruch 100 %: {shots} Schüsse, aber {b1 - b0} Bruchstücke und {s1 - s0} neue steckende Pfeile")
    for b in actors(w, ARROW_BROKEN):
        if not 0.0 < b.get_life_span() <= 30.0:
            err(f"Bruchstück-Lebensdauer {b.get_life_span():.0f} s, erwartet ≤ 30")
        # Review 7c: Bruchstück liegt am Boden, schwebt nicht am Trefferpunkt (Wand in 1,5 m Höhe, Figur)
        p = b.get_actor_location()
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(p.x, p.y, p.z + 30), unreal.Vector(p.x, p.y, p.z - 5000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [b], unreal.DrawDebugTrace.NONE, True)
        above = p.z - hit.to_tuple()[4].z if hit else 9999.0
        print(f"{TAG}   Bruchstück {b.get_name()}: {above:.0f} cm über dem Boden")
        if above > 20.0:
            err(f"Bruchstück {b.get_name()} schwebt {above:.0f} cm über dem Boden")


def pf_restore():
    if "break0" in st["m"]:
        proj_cdo().set_editor_property("BreakChanceWorld", st["m"]["break0"], NIE)


PREPARE["pfeil"] = wall
PFEIL = [(8.0, pf_start), (8.5, set_break(0.0)), (10.3, pf_aim)]     # Zielen schaltet um – nur einmal
t = 11.5                                   # bis zu 4 Schussversuche: zielen, 1,2 s später spannen, 3 s später loslassen
for k in range(4):
    PFEIL += [(t, pf_charge), (t + 2.9, pf_state(f"Versuch {k + 1}, vor Loslassen")), (t + 3.0, pf_release), (t + 5.5, pf_shot_done)]
    if k == 0:
        PFEIL += [(t + 5.0, pf_snap("snap1"))]
    t += 7.0
PFEIL += [(t, pf_check_shots), (t + 1.5, pf_pick_check), (t + 2.0, pf_mark_break), (t + 2.1, set_break(1.0))]
t += 3.5
for k in range(2):
    PFEIL += [(t, pf_charge), (t + 3.0, pf_release), (t + 5.5, pf_shot_done)]
    t += 7.0
PFEIL += [(t, pf_check_break), (t + 0.5, pf_restore), (t + 0.8, None)]
PFEIL.sort(key=lambda x: x[0])            # der Ablauf geht die Liste der Reihe nach durch
PARTS["pfeil"] = PFEIL

# ---------------------------------------------------------------- Teil pfeilarten (1 Spieler, Werkzeug-Leiter 11.10.)
# Nur Eisenpfeile im Inventar: Spieler merkt sich Ammo_Arrow_Iron (AshLastAmmo), das Geschoss trägt AmmoItem = Ammo_Arrow_Iron und
# Schadens-Faktor 1,5 (MinDamageMultiplier/MaxDamageMultiplier ×1,5 gegenüber dem Geschoss-Standard), der steckende Pfeil ist ein
# Eisenpfeil (BP_Item ItemData Ammo_Arrow_Iron). Bruch 0 für den Lauf.
def pa_start():
    pc, pawn = host_pc(), host_pawn()
    give(pawn, "Weapon_Bow", 1)
    give(pawn, "Ammo_Arrow_Iron", 6)
    st["m"]["bow_slot"] = equip(pc, "Weapon_Bow")
    pawn.set_actor_location(SPOT_PLAYER, False, True)
    face(pawn, SPOT_WALL)


def pa_watch():
    # kurz nach dem Loslassen: fliegende Geschosse ablesen
    for a in actors(worlds()[0], PROJ):
        st["m"]["proj"] = (str(a.get_editor_property("AmmoItem")), a.get_editor_property("MinDamageMultiplier"), a.get_editor_property("MaxDamageMultiplier"))


def pa_check():
    cdo = proj_cdo()
    base = (cdo.get_editor_property("MinDamageMultiplier"), cdo.get_editor_property("MaxDamageMultiplier"))
    last = str(host_pawn().get_editor_property("AshLastAmmo"))
    print(f"{TAG} Pfeilarten: AshLastAmmo {last}, Geschoss {st['m'].get('proj')}, Standard {base}")
    if last != "Ammo_Arrow_Iron":
        err(f"AshLastAmmo {last} statt Ammo_Arrow_Iron")
    pr = st["m"].get("proj")
    if not pr:
        err("kein Geschoss im Flug gesehen (Testweg)")
    else:
        if pr[0] != "Ammo_Arrow_Iron":
            err(f"Geschoss AmmoItem {pr[0]} statt Ammo_Arrow_Iron")
        if abs(pr[2] - base[1] * 1.5) > 0.01:
            err(f"Geschoss MaxDamageMultiplier {pr[2]} statt {base[1] * 1.5}")
    rows = []
    for a in actors(worlds()[0], ITEM_C):
        m = re.search(r'RowName="([^"]*)"', a.get_editor_property("ItemData").export_text())
        if m and m.group(1).startswith("Ammo_Arrow") and abs(a.get_actor_location().x - SPOT_WALL.x) < 300:
            rows.append(m.group(1))
            lc = a.get_actor_location()
            print(f"{TAG} Pfeilarten: {m.group(1)} liegt bei y {lc.y:.0f}, z {lc.z:.0f} (Figur y {SPOT_PLAYER.y:.0f}, Wand y {SPOT_WALL.y:.0f})")
    print(f"{TAG} Pfeilarten: abgelegte Pfeile {rows}")
    if not rows or any(r != "Ammo_Arrow_Iron" for r in rows):
        err(f"abgelegte Pfeile {rows}, erwartet nur Ammo_Arrow_Iron")


PREPARE["pfeilarten"] = wall
PFEILARTEN = [(8.0, pa_start), (8.5, set_break(0.0)), (10.3, pf_aim)]
t = 11.5
for k in range(2):
    # Flug lückenlos ablesen (12.10.: mit der GASP-Mischform erreichte der Pfeil die Wand vor dem alten Messpunkt 0,15 s)
    PFEILARTEN += [(t, pf_charge), (t + 3.0, pf_release)] + [(t + 3.0 + 0.02 * i, pa_watch) for i in range(1, 26)]
    t += 7.0
PFEILARTEN += [(t, pa_check), (t + 0.5, pf_restore), (t + 0.8, None)]
PARTS["pfeilarten"] = PFEILARTEN

# ---------------------------------------------------------------- Teil schaerfen (1 Spieler, Werkzeug-Leiter 11.10.)
# Schleifstein vor dem Spieler (Editor, nach dem Play entfernt): E-Weg AshGrindInteract mit Schwert -> AshSharpen aktiv,
# Effekt Effect_AshSharpened; zweites Schärfen -> weiter genau ein Effekt; 50 Treffer (ESRPG TryToChangeItemDurability, wie jeder
# Nahkampf-Treffer) -> stumpf; Keule lässt sich nicht schärfen.
SPOT_GRIND = unreal.Vector(SPOT_PLAYER.x + 150.0, SPOT_PLAYER.y, SPOT_PLAYER.z)


def grindstone():
    a = eas.spawn_actor_from_class(unreal.load_asset("/Game/Ash/Items/Grindstone/BP_AshGrindstone").generated_class(), SPOT_GRIND)
    a.set_actor_label("AshPruefSchleifstein")
    return [a]


def sh_comp():
    return part(host_pawn(), "AshSharpen")


def sh_effects():
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor) if "StatusEffect" in a.get_class().get_name()
            and a.get_owner() == host_pawn()]


def sh_grind():
    g = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor) if "AshGrindstone" in a.get_class().get_name()]
    if not g:
        err("Schleifstein fehlt in der Play-Welt")
        return
    g[0].call_method("AshGrindInteract", (host_pc(),))


def sh_start():
    pc, pawn = host_pc(), host_pawn()
    give(pawn, "Weapon_Sword", 1)
    give(pawn, "Weapon_Club_001", 1)
    st["m"]["slot"] = equip(pc, "Weapon_Sword")


def sh_check(active, label):
    def f():
        c = sh_comp()
        a, item = c.get_editor_property("Active"), str(c.get_editor_property("SharpItem"))
        n = len(sh_effects())
        print(f"{TAG} Schärfen {label}: aktiv {a}, Waffe {item}, Effekte {n}, Haltbarkeit {durability(hotbar(host_pc()), st['m']['slot'])}")
        if a != active:
            err(f"{label}: aktiv {a}, erwartet {active}")
        if n != (1 if active else 0):
            err(f"{label}: {n} Effekt-Actors, erwartet {1 if active else 0}")
    return f


def sh_hits(n):
    def f():
        pc, pawn = host_pc(), host_pawn()
        for _ in range(n):
            pawn.call_method("TryToChangeItemDurability", (hotbar(pc), st["m"]["slot"]))
    return f


def sh_club():
    st["m"]["slot"] = equip(host_pc(), "Weapon_Club_001")


SCHAERFEN = [(8.0, sh_start), (9.0, sh_grind), (10.0, sh_check(True, "nach Schärfen")), (10.2, sh_grind), (11.0, sh_check(True, "zweimal geschärft")),
             (11.2, sh_hits(30)), (12.5, sh_check(True, "nach 30 Treffern")), (12.7, sh_hits(25)), (14.0, sh_check(False, "nach 55 Treffern")),
             (14.2, sh_club), (14.8, sh_grind), (15.6, sh_check(False, "Keule")), (16.0, None)]
PREPARE["schaerfen"] = grindstone
PARTS["schaerfen"] = SCHAERFEN


# ---------------------------------------------------------------- Teil werkbank (1 Spieler, Task 5)
# Herstellen an der Werkbank (gelernt): Schwert, Kampfaxt mit voller Haltbarkeit (MaxDurability aus DT_Items). Reparatur: halb
# kaputte Waffe + Material in der Werkbank -> volle Haltbarkeit, verbraucht je Zutat aufgerundet Menge × 0,5 (RepairShare) × fehlender
# Anteil (Crafting-Regel 05.10.); Erwartung aus den Rezepten gerechnet, nicht fest eingetragen. Pfeile (keine Haltbarkeit) -> nichts.
import math
WORKBENCH = "/Game/Ash/Items/BP_AshWorkbench"
REPAIR = [("Weapon_Sword", "Workbench_Sword"), ("Weapon_Metal_Axe", "Weapon_Metal_Axe"), ("Weapon_Bow", "Weapon_Bow")]


def bench():
    found = list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.load_asset(WORKBENCH).generated_class()))
    return found[0] if found else None


def crafting(actor):
    return next(c for c in actor.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("BP_CraftingComponent"))


def prof():
    return part(host_pawn(), "AshProfessions")


def scount(item):
    n, d = prof().call_method("DebugStationCount", (crafting(bench()), item))
    return n, d


def recipe_cost(rec):
    r = table("DT_Blueprints")[rec]
    return {m[0]: int(m[1]) for m in re.findall(r'RowName="([^"]+)"\),Amount=(\d+)', r["RequiredItems"])}


def max_dur(item):
    return float(table("DT_Items")[item]["MaxDurability"] or 0)


def wb_craft():
    p, cc = prof(), crafting(bench())
    host_pawn().set_actor_location(bench().get_actor_location() + unreal.Vector(-150.0, 0.0, 50.0), False, True)
    need = {}
    for rec in ("Workbench_Sword", "Weapon_Metal_Axe"):
        p.call_method("LearnRecipe", (rec,))
        for it, n in recipe_cost(rec).items():
            need[it] = need.get(it, 0) + n
    for it, n in need.items():
        p.call_method("DebugGiveToStation", (cc, it, n, -1.0))
    p.call_method("DebugSetStation", (cc,))
    p.call_method("DebugStationCraft", ("Workbench_Sword", 1))
    p.call_method("DebugStationCraft", ("Weapon_Metal_Axe", 1))
    print(f"{TAG} Herstellen gestartet, Material {need}")


def wb_craft_check():
    for it in ("Weapon_Sword", "Weapon_Metal_Axe"):
        n, d = scount(it)
        print(f"{TAG} hergestellt {it}: {n} Stück, Haltbarkeit {d} (voll {max_dur(it)})")
        if n < 1 or abs(d - max_dur(it)) > 0.5:
            err(f"{it}: {n} Stück mit Haltbarkeit {d}, erwartet ≥ 1 mit {max_dur(it)}")


def wb_rep(item, rec):
    def a():
        p, cc = prof(), crafting(bench())
        full = max_dur(item)
        cost = recipe_cost(rec) if rec else {"Component_Wood": 2}
        p.call_method("DebugGiveToStation", (cc, item, 1 if rec else 10, full * 0.5 if rec else -1.0))
        for it, n in cost.items():
            p.call_method("DebugGiveToStation", (cc, it, n, -1.0))
        st["m"]["rep_" + item] = {it: scount(it)[0] for it in cost}
        p.call_method("RepairAtStation")

    def b():
        before = st["m"]["rep_" + item]
        after = {it: scount(it)[0] for it in before}
        used = {it: before[it] - after[it] for it in before}
        want = {it: math.ceil(n * 0.5 * 0.5) for it, n in recipe_cost(rec).items()} if rec else {"Component_Wood": 0}
        n, d = scount(item)
        print(f"{TAG} Reparatur {item}: verbraucht {used} (erwartet {want}), gemeldet '{prof().get_editor_property('LastRepairCost')}'")
        if used != want:
            err(f"{item}: Reparatur verbrauchte {used}, erwartet {want}")
        if rec:
            # das reparierte Stück: alle Stücke dieses Typs in der Werkbank sind jetzt voll (DebugStationCount meldet das erste)
            if abs(d - max_dur(item)) > 0.5:
                err(f"{item}: nach der Reparatur Haltbarkeit {d}, erwartet {max_dur(item)}")
    return a, b


WERKBANK = [(8.0, wb_craft), (30.0, wb_craft_check)]
t = 31.0
for item, rec in REPAIR + [("Ammo_Arrow", None)]:
    a, b = wb_rep(item, rec)
    WERKBANK += [(t, a), (t + 1.5, b)]
    t += 2.0
WERKBANK += [(t, None)]
PARTS["werkbank"] = WERKBANK


# ---------------------------------------------------------------- Teil beute (1 Spieler)
# Je Rolle einen Test-Banditen töten (Schaden über den ESRPG-Schadensweg) → Beutebehälter am Todesort; Inhalt nur aus der Beute-Liste
# der Rolle, Münzen immer dabei, Waffen beschädigt (Haltbarkeit im Bereich der Liste); Behälter zeigt kein ESRPG-Modell.
LOOT = {"Kampf_Bandit_A": ("Ash_Bandit_Melee", {"Resource_Coins", "Weapon_Sword", "Usable_CookedMeat", "Ash_Linen"}, {"Weapon_Sword": (23, 69)}),
        "Kampf_Bandit_Bogen": ("Ash_Bandit_Archer", {"Resource_Coins", "Ammo_Arrow", "Weapon_Bow", "Usable_CookedMeat"}, {"Weapon_Bow": (30, 90)}),
        "Kampf_Bandit_Chef": ("Ash_Bandit_Leader", {"Resource_Coins", "Weapon_Metal_Axe", "Weapon_Sword"}, {"Weapon_Metal_Axe": (36, 108), "Weapon_Sword": (23, 69)})}
DMG_LIB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary").generated_class()
MELEE_TYPE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()
LOOT_CLS = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer"


def bpl(name, *args):
    lib, w = unreal.get_default_object(DMG_LIB), worlds()[0]
    try:
        return lib.call_method(name, args + (w,))
    except TypeError:
        return lib.call_method(name, (w,) + args)


def kill(victim, causer):
    data = bpl("MakeCommonDamageData", 100000.0, MELEE_TYPE, False)
    data = data[-1] if isinstance(data, tuple) else data
    bpl("ApplyAdvancedPointDamage", victim, data, causer.get_actor_location(), unreal.HitResult(), causer.get_controller(), causer)


ITEM_CLS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item").generated_class()


def bt_kill():
    # vorhandene Gegenstände merken (Waffenregal vor dem Kampfraum): nur beim Tod neu entstandene zählen als „lose fallen gelassen“
    st["m"]["items_before"] = {i.get_name() for i in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], ITEM_CLS)}
    st["m"]["where"] = {}
    for label in LOOT:
        b = labeled(worlds()[0], label)
        st["m"]["where"][label] = b.get_actor_location()
        kill(b, host_pawn())


def container_items(c):
    comp = next(x for x in c.get_components_by_class(unreal.ActorComponent) if "Container" in x.get_class().get_name())
    out = []
    for k in range(40):
        try:
            t = comp.call_method("GetItem", (k,)).export_text()
        except Exception:
            break
        m = re.search(r'RowName="([^"]*)"', t)
        if m and m.group(1) not in ("None", ""):           # leere Fächer auslassen
            d = re.search(r'Durability[^=,]*=([-\d.]+)', t)
            out.append((m.group(1), float(d.group(1)) if d else None))
    return out


def loot_rows_durability():
    """Beute-Liste selbst (unabhängig vom Würfeln im Play): je Rolle trägt jede Waffe den beschädigten Haltbarkeits-Bereich (Review 7c)."""
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
    rows = {r["Name"]: r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))}

    def entries(o):
        if isinstance(o, dict):
            if "MinDurability" in o:
                yield o
            for x in o.values():
                yield from entries(x)
        elif isinstance(o, list):
            for x in o:
                yield from entries(x)
    for label, (row, _, dur) in LOOT.items():
        got = {}
        for e in entries(rows.get(row, {})):
            m = re.search(r"Weapon_\w+|Ammo_\w+|Resource_\w+|Usable_\w+|Ash_\w+", json.dumps(e.get("ItemHandle")))
            if m:
                got[m.group(0)] = (float(e["MinDurability"]), float(e["MaxDurability"]))
        for r, (lo, hi) in dur.items():
            if got.get(r) != (float(lo), float(hi)):
                err(f"{row}: {r} Haltbarkeit in der Liste {got.get(r)}, erwartet {lo}–{hi}")
    print(f"{TAG} Beute-Liste: Haltbarkeits-Bereiche der Waffen geprüft")


def bt_check():
    loot_rows_durability()
    w = worlds()[0]
    st["m"]["dur_checked"] = 0
    boxes = list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_asset(LOOT_CLS).generated_class()))
    for label, (row, allowed, dur) in LOOT.items():
        # nächster Beutesack (Bogenschütze und Anführer stehen nur 3 m auseinander)
        near = sorted([c for c in boxes if (c.get_actor_location() - st["m"]["where"][label]).length() < 300],
                      key=lambda c: (c.get_actor_location() - st["m"]["where"][label]).length())
        if not near:
            far = sorted(round((c.get_actor_location() - st["m"]["where"][label]).length()) for c in boxes)
            err(f"{label}: kein Beutebehälter am Todesort ({row}); Säcke in {far} cm, Todesort z {st['m']['where'][label].z:.0f}"); continue
        items = container_items(near[0])
        print(f"{TAG} Beute {label}: {items}")
        rows = {r for r, _ in items}
        if "Resource_Coins" not in rows:
            err(f"{label}: keine Münzen")
        if rows - allowed:
            err(f"{label}: fremde Beute {rows - allowed} (Liste {row})")
        for r, d in items:
            st["m"]["dur_checked"] += r in dur
            if r in dur and not (dur[r][0] - 0.5 <= (d or 0) <= dur[r][1] + 0.5):
                err(f"{label}: {r} mit Haltbarkeit {d}, erwartet {dur[r][0]}–{dur[r][1]} (beschädigt)")
        # Handtest S7even 10.10.: Sack viel zu groß; Schwert lag zusätzlich lose daneben (aus der Hand gefallen)
        sack = [m for m in near[0].get_components_by_class(unreal.StaticMeshComponent) if m.static_mesh and m.is_visible()]
        if sack:
            # Größe des Modells selbst × Skalierung (das Weltkästchen eines umgekippten Sacks ist größer als der Sack)
            mb, sc = sack[0].static_mesh.get_bounds().box_extent, sack[0].get_world_scale()
            se = unreal.Vector(mb.x * sc.x, mb.y * sc.y, mb.z * sc.z)
            print(f"{TAG}   Sack-Modell {se.x * 2:.0f} × {se.y * 2:.0f} × {se.z * 2:.0f} cm")
            if max(se.x, se.y, se.z) * 2 > 60.0:
                err(f"{label}: Beutesack {se.x * 2:.0f} × {se.y * 2:.0f} × {se.z * 2:.0f} cm (zu groß, erwartet ≤ 60 cm)")
        loose = [str(i.get_editor_property("ItemHandle").row_name) for i in unreal.GameplayStatics.get_all_actors_of_class(w, ITEM_CLS)
                 if i.get_name() not in st["m"]["items_before"] and (i.get_actor_location() - st["m"]["where"][label]).length() < 400
                 and str(i.get_editor_property("ItemHandle").row_name).startswith("Weapon_")]
        if loose:
            err(f"{label}: Waffe liegt zusätzlich lose am Boden {loose}")
        ms = [m.static_mesh.get_path_name() for m in near[0].get_components_by_class(unreal.StaticMeshComponent) if m.static_mesh and m.is_visible()]
        if any("/EasySurvivalRPG/" in m for m in ms):
            err(f"{label}: Beutebehälter zeigt ESRPG-Modell {ms}")
    print(f"{TAG} Beute: {st['m']['dur_checked']} gefallene Waffe(n) im Play auf Haltbarkeit geprüft (Würfelglück; Liste oben immer)")


PARTS["beute"] = [(8.0, bt_kill), (12.0, bt_check), (12.5, None)]


# ---------------------------------------------------------------- Teil koop (2 Spieler, nur zum Paket-Abschluss, Task 7)
# Host und Mitspieler schießen je 2 Pfeile (Mitspieler: was beim Server ankommt, siehe weapons_7c_werte); steckende
# Pfeile gibt es in beiden Welten an derselben Stelle (≤ 5 cm); der Mitspieler hebt einen Pfeil auf (+1, beim Server weg); er sieht
# das Bandit-Schwert als BP_AshSword ohne ESRPG-Modell und nimmt die Beute eines getöteten Banditen (Münzen dazu).
def mate_pc():
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.PlayerController) if p != host_pc()][0]


def mate_client_pc():
    # Server-Kopie des Mitspieler-Controllers (siehe weapons_7c_werte: Mitspieler-Wege); die Anzeige prüft worlds()[1]
    return mate_pc()


def co_start():
    pf_start()
    mpc = mate_pc()
    mp = mpc.get_controlled_pawn()
    give(mp, "Weapon_Bow", 1)
    give(mp, "Ammo_Arrow", 5)
    st["m"]["mate_slot"] = equip(mpc, "Weapon_Bow")
    mp.set_actor_location(SPOT_PLAYER + unreal.Vector(150.0, 0.0, 0.0), False, True)
    face(mp, SPOT_WALL + unreal.Vector(150.0, 0.0, 0.0))
    # die Blickrichtung des Mitspielers bestimmt sein eigenes Fenster (Client) – dort ebenfalls setzen
    cpc = unreal.GameplayStatics.get_player_controller(worlds()[1], 0)
    cpc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(SPOT_PLAYER + unreal.Vector(150.0, 0.0, 0.0), SPOT_WALL + unreal.Vector(150.0, 0.0, 0.0)))
    st["m"]["mate_a0"] = count(mp, "Ammo_Arrow")


def co_aim():
    pf_aim()
    aim_client(mate_client_pc(), st["m"]["mate_slot"])


def co_charge():
    cpc = unreal.GameplayStatics.get_player_controller(worlds()[1], 0)
    cpc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(SPOT_PLAYER + unreal.Vector(150.0, 0.0, 0.0), SPOT_WALL + unreal.Vector(150.0, 0.0, 0.0)))
    charge_client(mate_client_pc(), st["m"]["mate_slot"])


def co_release():
    release_client(mate_client_pc(), st["m"]["mate_slot"])


def co_compare():
    sw, cw = worlds()[0], worlds()[1]
    s = sorted((a.get_actor_location() for a in stuck_arrows(sw)), key=lambda v: (v.x, v.y, v.z))
    c = sorted((a.get_actor_location() for a in stuck_arrows(cw)), key=lambda v: (v.x, v.y, v.z))
    host_used = st["m"]["a0"] - count(host_pawn(), "Ammo_Arrow")
    mate_used = st["m"]["mate_a0"] - count(mate_pc().get_controlled_pawn(), "Ammo_Arrow")
    print(f"{TAG} Koop: Host {host_used}, Mitspieler {mate_used} Schüsse; steckende Pfeile Server {len(s)}, Mitspieler {len(c)}")
    if mate_used < 1:
        err("Mitspieler: kein Schuss ging ab (Client-Weg)")
    if len(s) != host_used + mate_used:
        err(f"Server: {len(s)} steckende Pfeile, erwartet {host_used + mate_used}")
    if len(s) != len(c) or any((a - b).length() > 5.0 for a, b in zip(s, c)):
        err(f"Mitspieler sieht {len(c)} steckende Pfeile statt {len(s)} oder an anderer Stelle")
    items = stuck_arrows(sw)
    if items:
        st["m"]["co_pick"] = (items[0].get_name(), count(mate_pc().get_controlled_pawn(), "Ammo_Arrow"))
        pickup_client(mate_client_pc(), items[0])


def co_pick_check():
    if "co_pick" not in st["m"]:
        return
    name, c0 = st["m"]["co_pick"]
    c1 = count(mate_pc().get_controlled_pawn(), "Ammo_Arrow")
    print(f"{TAG} Mitspieler hebt auf: Pfeile {c0} → {c1}")
    if c1 != c0 + 1:
        err(f"Mitspieler hebt auf: Pfeile {c0} → {c1}, erwartet +1")
    if any(a.get_name() == name for a in stuck_arrows(worlds()[0])):
        err("vom Mitspieler aufgehobener Pfeil liegt beim Server noch")


def co_bandit():
    cls = unreal.load_asset("/Game/Ash/Items/Sword/BP_AshSword").generated_class()
    held = list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], cls))
    if not held:
        err("Mitspieler sieht kein BP_AshSword (Bandit)")
    for x in held:
        ms = [c.static_mesh.get_path_name() for c in x.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible()]
        if not ms or any("/EasySurvivalRPG/" in m for m in ms):
            err(f"Mitspieler: Bandit-Schwert zeigt {ms}")
    b = labeled(worlds()[0], "Kampf_Bandit_A")
    st["m"]["where"] = {"Kampf_Bandit_A": b.get_actor_location()}
    kill(b, host_pawn())


def co_loot():
    mp = mate_pc().get_controlled_pawn()
    mp.set_actor_location(st["m"]["where"]["Kampf_Bandit_A"] + unreal.Vector(-150.0, 0.0, 0.0), False, True)
    if not [c for c in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], unreal.load_asset(LOOT_CLS).generated_class())
            if (c.get_actor_location() - st["m"]["where"]["Kampf_Bandit_A"]).length() < 300]:
        err("Mitspieler sieht keinen Beutebehälter")
    boxes = sorted([c for c in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.load_asset(LOOT_CLS).generated_class())
                    if (c.get_actor_location() - st["m"]["where"]["Kampf_Bandit_A"]).length() < 300],
                   key=lambda c: (c.get_actor_location() - st["m"]["where"]["Kampf_Bandit_A"]).length())
    if not boxes:
        err("Server: kein Beutebehälter")
        return
    st["m"]["box"] = boxes[0]
    st["m"]["box_items"] = container_items(boxes[0])
    take_all(mate_client_pc(), boxes[0])


def co_loot_check():
    if "box" not in st["m"]:
        return
    # Münzen sind bei ESRPG eine Ressource (nicht im Inventar zählbar) – geprüft wird: der Beutesack ist danach leer (oder weg)
    box = st["m"]["box"]
    left = container_items(box) if unreal.SystemLibrary.is_valid(box) else []
    print(f"{TAG} Mitspieler „Alles nehmen“: Sack vorher {st['m']['box_items']}, danach {left if unreal.SystemLibrary.is_valid(box) else 'weg'}")
    if left:
        err(f"Mitspieler „Alles nehmen“: im Sack bleibt {left}")


PREPARE["koop"] = wall
KOOP = [(8.0, co_start), (8.5, set_break(0.0)), (10.3, co_aim)]
t = 11.5
for k in range(2):
    KOOP += [(t, pf_charge), (t + 3.0, pf_release), (t + 0.4, co_charge), (t + 3.4, co_release)]
    t += 7.0
KOOP += [(t, co_compare), (t + 2.0, co_pick_check), (t + 2.2, pf_restore), (t + 2.5, co_bandit), (t + 6.5, co_loot),
         (t + 8.5, co_loot_check), (t + 9.0, None)]
KOOP.sort(key=lambda x: x[0])
PARTS["koop"] = KOOP

# ---------------------------------------------------------------- Ablauf
TWO = {"koop"}      # Teile mit zwei Spielern (nur zum Paket-Abschluss)
if PART == "tabelle":
    tabelle()
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil tabelle ({len(st['errs'])} Fehler)")
else:
    STEPS = PARTS[PART]
    cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    # Spielerzahl und (bei 2 Spielern) Netzmodus nur für den Lauf (S7even stellt für Koop übers Hauptmenü auf Standalone)
    before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
    want = {"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"} if PART in TWO else {"PlayNumberOfClients": 1}
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps(want)))
    with unreal.ScopedEditorTransaction("AshPruefung"):
        SPAWNED = list(PREPARE.get(PART, lambda: [])())     # Prüf-Hilfsobjekte in der Editor-Welt (Prüfwand), nach dem Play per Rückgängig samt Markierung „ungespeichert“ der Karte zurück

    def tick(dt):
        st["t"] += dt
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                if SPAWNED:
                    unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")
                if "break0" in st["m"]:          # Bruch-Wahrscheinlichkeit auch nach einem Abbruch zurück
                    pf_restore()
                cfg.call_method("SetSectionProperties", (*SEC, json.dumps(before)))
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
