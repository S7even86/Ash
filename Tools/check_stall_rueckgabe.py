# Tier-Kapitel 31.10.: Scheunenstall im Play (Sichtstrahl, E-Taste, voller Behälter, Türen, Vorschau) und Rückgabe beim Zerstören für alle Gehege-Teile: bauen, TryDestruct, Inventar vergleichen.
# Aufruf: Tools/run_check.sh Tools/check_stall_rueckgabe.py ASH-STALLRUECK   (Editor offen, kein Play, Karte L_AshTests_V2)
import unreal

TAG = "ASH-STALLRUECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
GS = unreal.GameplayStatics
O = "/Game/Ash/Systems/Farming/"
DTB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
DTI = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")
CC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
BC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
LIB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_ItemsLibrary")
H, F, S = "Component_Wood", "Component_Fiber", "Component_Stone"
# Bauzeile, Klasse, Kosten laut ash_recipes_slice.csv
TEILE = [("Ash_Stall", "BP_AshStall", {H: 30, F: 10}), ("Ash_Zaun", "BP_AshZaun", {H: 4, F: 2}), ("Ash_ZaunTor", "BP_AshZaunTor", {H: 6, F: 3}), ("Ash_ZaunPfosten", "BP_AshZaunPfosten", {H: 1}), ("Ash_Trog", "BP_AshTrog", {H: 8}),
         ("Ash_Zaun_Stein", "BP_AshZaunStein", {S: 6, H: 1}), ("Ash_ZaunTor_Stein", "BP_AshZaunTorStein", {S: 4, H: 4}), ("Ash_ZaunPfosten_Stein", "BP_AshZaunPfostenStein", {S: 2})]
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
errs, st = [], {"t": 0.0, "i": 0}


def soll(ok, text):
    print(TAG, "ok" if ok else "FEHLER", text)
    if not ok:
        errs.append(text)


def welt():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: GS.get_game_mode(w) is None)[0]


def akteur(n):
    return next(a for a in GS.get_all_actors_of_class(welt(), unreal.Actor) if a.get_actor_label() == n)


def stall():
    return akteur("V2_Zucht_Huhn")


def spieler():
    return GS.get_player_pawn(welt(), 0)


def pc():
    return GS.get_player_controller(welt(), 0)


def bau():
    return pc().get_components_by_class(BC)[0]


def inventar():
    return {str(k): int(v) for k, v in (pc().call_method("GetInventoryContainer_BPI").call_method("GetItemList") or {}).items() if str(k) != "None"}


def ware(zeile, n):
    return unreal.get_default_object(LIB.generated_class()).call_method("MakeItemByHandle", kwargs=dict(item_handle=unreal.DataTableRowHandle(data_table=DTI, row_name=zeile), amount=n, charges=-1, durability=-1.0, decay=-1.0, world_context=welt()))


def scheune():
    s = stall()
    print(TAG, "Klasse", s.get_class().get_name(), "Modell", [k.static_mesh.get_name() for k in s.get_components_by_class(unreal.StaticMeshComponent) if k.get_name() == "StaticMesh" and k.static_mesh])
    p = s.get_actor_location()
    t = unreal.SystemLibrary.line_trace_single(welt(), p + unreal.Vector(-900, -300, 150), p + unreal.Vector(0, -300, 150), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [spieler()], unreal.DrawDebugTrace.NONE, True)
    t = t.to_tuple() if t else None
    soll(bool(t and t[9] and t[9].get_actor_label() == "V2_Zucht_Huhn"), f"Sichtstrahl trifft den Scheunenstall: {t[9].get_actor_label() if t and t[9] else None}")
    st["maus"] = pc().get_editor_property("show_mouse_cursor")
    print(TAG, "Text", s.call_method("GetInteractionText_BPI", (pc(),)), "Plätze", s.get_components_by_class(CC)[0].get_editor_property("Slots"))
    s.call_method("TryInteract_BPI", (True, pc()))


def fenster():
    soll(pc().get_editor_property("show_mouse_cursor") and not st["maus"], "E am Scheunenstall öffnet ein Fenster (Mauszeiger erscheint)")
    cc = stall().get_components_by_class(CC)[0]
    for _ in range(12):
        cc.call_method("TryAddItem", (ware("Ash_Wool", 50),))
    print(TAG, "voll", cc.call_method("GetItemList"))
    cc.call_method("TryAddItem", (ware("Usable_Egg", 1),))
    soll("Usable_Egg" not in str(cc.call_method("GetItemList")), "voller Behälter nimmt kein Ei mehr")
    u = [k for k in stall().get_components_by_class(unreal.ActorComponent) if k.get_class().get_name().startswith("AC_AshStallTuer")][0]
    st["u"] = u
    spieler().set_actor_location(u.get_editor_property("Teile")[0].get_world_location() + unreal.Vector(0, 0, 100), False, False)


def auf():
    s_ = [round(v, 2) for v in st["u"].get_editor_property("Stand")]
    soll(any(v > 0.5 for v in s_), f"Tür geht bei Nähe auf: {s_}")
    spieler().set_actor_location(stall().get_actor_location() + unreal.Vector(-1500, 0, 200), False, False)


def zu():
    s_ = [round(v, 2) for v in st["u"].get_editor_property("Stand")]
    soll(all(v < 0.5 for v in s_), f"Türen schließen sich: {s_}")
    z = akteur("V2_Zucht_Ziege").get_actor_location()
    p0 = z + unreal.Vector(-6500, 2500, 0)
    h_ = unreal.SystemLibrary.line_trace_single(welt(), unreal.Vector(p0.x, p0.y, 8000), unreal.Vector(p0.x, p0.y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [spieler()], unreal.DrawDebugTrace.NONE, True)
    p0.z = h_.to_tuple()[4].z if h_ else p0.z
    st["p0"] = p0
    spieler().set_actor_location(p0 + unreal.Vector(0, -2500, 200), False, False)


def vorschau():
    hnd = unreal.DataTableRowHandle(data_table=DTB, row_name="Ash_Stall")
    bau().call_method("StartBuildObject", (hnd,))
    v = bau().get_editor_property("BuildingObject")
    soll(any(k.static_mesh and k.is_visible() for k in v.get_components_by_class(unreal.StaticMeshComponent)), "Bauvorschau Scheunenstall zeigt ein Modell")
    v.set_actor_location_and_rotation(st["p0"], unreal.Rotator(0, 0, 0), False, True)
    soll(bool(v.call_method("CheckBuildStatus", (None,))), "Scheunenstall lässt sich auf der Wiese setzen")
    bau().call_method("CancelBuild")


def setzen(i):
    zeile, klasse, _k = TEILE[i]
    p = st["p0"] + unreal.Vector(0, 1500.0, 0)   # Jedes Teil wird vor dem nächsten abgerissen, die Stelle bleibt frei
    h_ = unreal.SystemLibrary.line_trace_single(welt(), unreal.Vector(p.x, p.y, 8000), unreal.Vector(p.x, p.y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [spieler()], unreal.DrawDebugTrace.NONE, True)
    p.z = h_.to_tuple()[4].z if h_ else p.z
    spieler().set_actor_location(p + unreal.Vector(-600, 0, 200), False, False)
    st["ort"] = p
    st["kl"] = unreal.load_asset(O + klasse).generated_class()
    hnd = unreal.DataTableRowHandle(data_table=DTB, row_name=zeile)
    bau().call_method("StartBuildObject", (hnd,))
    v = bau().get_editor_property("BuildingObject")
    v.set_actor_location_and_rotation(p, unreal.Rotator(0, 0, 0), False, True)
    st["fin"] = ("erlaubt", bool(v.call_method("CheckBuildStatus", (None,))))
    bau().call_method("CancelBuild")
    st["fin"] += ("gebaut", bau().call_method("FinishBuild", (st["kl"], hnd, unreal.Transform(p, unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1)), None)))


def nah():
    return [a for a in GS.get_all_actors_of_class(welt(), st["kl"]) if (a.get_actor_location() - st["ort"]).length() < 5]


def zerstoeren(i):
    a = nah()
    alle_kl = GS.get_all_actors_of_class(welt(), st["kl"])
    print(TAG, TEILE[i][0], "gebaut-Antwort", st.get("fin"), "Stück der Klasse", len(alle_kl), "nächster cm", round(min([(x.get_actor_location() - st["ort"]).length() for x in alle_kl] or [-1])))
    soll(bool(a), f"{TEILE[i][0]} steht")
    st["vor"] = inventar()
    if a:
        bau().call_method("TryDestruct", (a[0],))


def vergleichen(i):
    zeile, _kl, kosten = TEILE[i]
    soll(not nah(), f"{zeile} ist weg")
    j = inventar()
    d = {k: j.get(k, 0) - st["vor"].get(k, 0) for k in set(j) | set(st["vor"]) if j.get(k, 0) != st["vor"].get(k, 0)}
    soll(d == kosten, f"{zeile} gibt zurück {d}, erwartet {kosten}")


STEPS = [(5, scheune), (7, fenster), (11, auf), (16, zu), (18, vorschau)]
for i in range(len(TEILE)):
    STEPS += [(20 + 3 * i, lambda i=i: setzen(i)), (21 + 3 * i, lambda i=i: zerstoeren(i)), (22 + 3 * i, lambda i=i: vergleichen(i))]
STEPS.append((21 + 3 * len(TEILE), None))


def tick(dt_):
    st["t"] += dt_
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler) {errs}")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        soll(False, f"Ausnahme bei Schritt {st['i']}: {e}")


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
