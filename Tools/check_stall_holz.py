# Tier-Kapitel 31.10.: Holzstall aus Einzelteilen im Play: Teile und Strahl, E-Taste öffnet den Behälter, voller Behälter, Türen, Bauvorschau, Bauen, Abriss mit Inhalt.
# Aufruf: Tools/run_check.sh Tools/check_stall_holz.py ASH-STALLHOLZ   (Editor offen, kein Play, Karte L_AshTests_V2)
import unreal

TAG = "ASH-STALLHOLZ"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
GS = unreal.GameplayStatics
O = "/Game/Ash/Systems/Farming/"
DTB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
DTI = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")
CC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
BC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
KL = unreal.load_asset(O + "BP_AshStall_Holz").generated_class()
exec(next(z for z in open("G:/Game/Tools/check_campfire_damage.py", encoding="utf-8") if z.startswith("ITEMS_LIB")))
LIB = unreal.load_asset(ITEMS_LIB)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
errs, st = [], {"t": 0.0, "i": 0}


def soll(ok, text):
    print(TAG, "ok" if ok else "FEHLER", text)
    if not ok:
        errs.append(text)


def welt():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: GS.get_game_mode(w) is None)[0]


def stall():
    return next(a for a in GS.get_all_actors_of_class(welt(), KL) if a.get_actor_label() == "V2_Zucht_Schaf")


def ware(zeile, n):
    return unreal.get_default_object(LIB.generated_class()).call_method("MakeItemByHandle", kwargs=dict(item_handle=unreal.DataTableRowHandle(data_table=DTI, row_name=zeile), amount=n, charges=-1, durability=-1.0, decay=-1.0, world_context=welt()))


def teile():
    s = stall()
    ks = [k for k in s.get_components_by_class(unreal.StaticMeshComponent) if k.get_name().startswith("Teil_")]
    soll(len(ks) >= 40, f"{len(ks)} Einzelteile im Stall")
    soll(not [k for k in s.get_components_by_class(unreal.StaticMeshComponent) if k.get_name() == "StaticMesh" and k.static_mesh], "Stall auf der Karte ohne altes Gesamtmodell")
    soll(all(k.static_mesh for k in ks), "alle Teile haben ein Modell")
    pl = GS.get_player_pawn(welt(), 0)
    p = s.get_actor_location()
    t = unreal.SystemLibrary.line_trace_single(welt(), p + unreal.Vector(-900, -300, 150), p + unreal.Vector(0, -300, 150), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pl], unreal.DrawDebugTrace.NONE, True)
    t = t.to_tuple() if t else None
    soll(bool(t and t[9] and t[9].get_actor_label() == "V2_Zucht_Schaf"), f"Sichtstrahl trifft den Stall: {t[9].get_actor_label() if t and t[9] else None} / {t[10].get_name() if t and t[10] else None}")


def oeffnen():
    s = stall()
    pc = GS.get_player_controller(welt(), 0)
    st["maus"] = pc.get_editor_property("show_mouse_cursor")
    print(TAG, "Text", s.call_method("GetInteractionText_BPI", (pc,)), "Plätze", s.get_components_by_class(CC)[0].get_editor_property("Slots"))
    s.call_method("TryInteract_BPI", (True, pc))


def offen():
    pc = GS.get_player_controller(welt(), 0)
    soll(pc.get_editor_property("show_mouse_cursor") and not st["maus"], "E am Stall öffnet ein Fenster (Mauszeiger erscheint)")


def voll():
    cc = stall().get_components_by_class(CC)[0]
    n = 0
    for _ in range(80):
        if not cc.call_method("TryAddItem", (ware("Ash_Wool", 50),)):
            break
        n += 1
    print(TAG, "Wolle-Stapel je 50 hinein", n, "Liste", cc.call_method("GetItemList"))
    cc.call_method("TryAddItem", (ware("Usable_Egg", 1),))
    soll("Usable_Egg" not in str(cc.call_method("GetItemList")), "voller Behälter nimmt kein Ei mehr")


def tuer_nah():
    u = [k for k in stall().get_components_by_class(unreal.ActorComponent) if k.get_class().get_name().startswith("AC_AshStallTuer")][0]
    st["u"] = u
    print(TAG, "Tür-Stand fern", [round(v, 2) for v in u.get_editor_property("Stand")])
    GS.get_player_pawn(welt(), 0).set_actor_location(u.get_editor_property("Teile")[0].get_world_location() + unreal.Vector(0, 0, 100), False, False)


def tuer_auf():
    s_ = [round(v, 2) for v in st["u"].get_editor_property("Stand")]
    soll(any(v > 0.5 for v in s_), f"Tür geht bei Nähe auf: {s_}")
    GS.get_player_pawn(welt(), 0).set_actor_location(stall().get_actor_location() + unreal.Vector(-1500, 0, 200), False, False)


def tuer_zu():
    s_ = [round(v, 2) for v in st["u"].get_editor_property("Stand")]
    soll(all(v < 0.5 for v in s_), f"Türen schließen sich: {s_}")


def bauen():
    w, pl = welt(), GS.get_player_pawn(welt(), 0)
    bc = GS.get_player_controller(w, 0).get_components_by_class(BC)[0]
    z = next(a for a in GS.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "V2_Zucht_Ziege").get_actor_location()
    p0 = z + unreal.Vector(-6500, 2500, 0)
    h_ = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(p0.x, p0.y, 8000), unreal.Vector(p0.x, p0.y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pl], unreal.DrawDebugTrace.NONE, True)
    p0.z = h_.to_tuple()[4].z if h_ else p0.z
    pl.set_actor_location(p0 + unreal.Vector(0, -2000, 200), False, False)
    hnd = unreal.DataTableRowHandle(data_table=DTB, row_name="Ash_Stall_Holz")
    tf = unreal.Transform(p0, unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1))
    bc.call_method("StartBuildObject", (hnd,))
    v = bc.get_editor_property("BuildingObject")
    sichtbar = [k for k in v.get_components_by_class(unreal.StaticMeshComponent) if k.static_mesh and k.is_visible()]
    print(TAG, "Vorschau", v.get_class().get_name(), "Modelle sichtbar", len(sichtbar), [k.static_mesh.get_name() for k in sichtbar][:4])
    soll(len(sichtbar) > 0, "Bauvorschau zeigt ein Modell")
    v.set_actor_location_and_rotation(tf.translation, tf.rotation.rotator(), False, True)
    soll(bool(v.call_method("CheckBuildStatus", (None,))), "Holzstall lässt sich auf der Wiese setzen")
    bc.call_method("CancelBuild")
    bc.call_method("FinishBuild", (KL, hnd, tf, None))
    st["p0"] = p0


def abriss():
    w = welt()
    a = next((x for x in GS.get_all_actors_of_class(w, KL) if (x.get_actor_location() - st["p0"]).length() < 5), None)
    soll(a is not None, "gebauter Stall steht")
    print(TAG, "gebaut: Teile", len([k for k in a.get_components_by_class(unreal.StaticMeshComponent) if k.get_name().startswith("Teil_")]))
    soll(not [k for k in a.get_components_by_class(unreal.StaticMeshComponent) if k.get_name() == "StaticMesh" and k.static_mesh], "gebauter Stall ohne altes Gesamtmodell")
    cc = a.get_components_by_class(CC)[0]
    cc.call_method("TryAddItem", (ware("Ash_Wool", 5),))
    pc = GS.get_player_controller(w, 0)
    inv = pc.call_method("GetInventoryContainer_BPI").call_method("GetItemList")
    st["inv"] = {str(k): int(v) for k, v in (inv or {}).items()}
    st["da"] = {x.get_name() for x in GS.get_all_actors_of_class(w, unreal.Actor)}
    print(TAG, "im Behälter", cc.call_method("GetItemList"), "TryDestruct", pc.get_components_by_class(BC)[0].call_method("TryDestruct", (a,)))


def abriss_danach():
    w = welt()
    soll(not [x for x in GS.get_all_actors_of_class(w, KL) if (x.get_actor_location() - st["p0"]).length() < 5], "Stall ist abgerissen")
    inv = GS.get_player_controller(w, 0).call_method("GetInventoryContainer_BPI").call_method("GetItemList")
    jetzt = {str(k): int(v) for k, v in (inv or {}).items()}
    neu_inv = {k: jetzt[k] - st["inv"].get(k, 0) for k in jetzt if jetzt[k] != st["inv"].get(k, 0)}
    print(TAG, "Inventar neu", neu_inv)
    soll(neu_inv.get("Component_Wood", 0) > 0 or neu_inv.get("Ash_Stick", 0) > 0, "Zerstören gibt Rohstoffe zurück")
    neu = [x for x in GS.get_all_actors_of_class(w, unreal.Actor) if x.get_name() not in st["da"] and (x.get_actor_location() - st["p0"]).length() < 2500]
    print(TAG, "neu am Ort", [(x.get_class().get_name(), x.get_components_by_class(CC)[0].call_method("GetItemList") if x.get_components_by_class(CC) else None) for x in neu])


def truhe():
    # Vergleich: was macht eine gewöhnliche Truhe beim Zerstören mit dem Inhalt?
    w = welt()
    pc = GS.get_player_controller(w, 0)
    t = GS.get_all_actors_of_class(w, unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Chest").generated_class())
    print(TAG, "Truhen auf der Karte", len(t))
    if t:
        st["p0"] = t[0].get_actor_location()
        t[0].get_components_by_class(CC)[0].call_method("TryAddItem", (ware("Ash_Wool", 5),))
        st["inv"] = {str(k): int(v) for k, v in (pc.call_method("GetInventoryContainer_BPI").call_method("GetItemList") or {}).items()}
        st["da"] = {x.get_name() for x in GS.get_all_actors_of_class(w, unreal.Actor)}
        print(TAG, "Truhe", t[0].get_class().get_name(), "TryDestruct", pc.get_components_by_class(BC)[0].call_method("TryDestruct", (t[0],)))


STEPS = [(5, teile), (6, oeffnen), (8, offen), (9, voll), (10, tuer_nah), (14, tuer_auf), (19, tuer_zu), (20, bauen), (23, abriss), (25, abriss_danach), (26, truhe), (28, abriss_danach), (29, None)]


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
        soll(False, f"Ausnahme in {fn.__name__}: {e}")
        if fn.__name__ in ("bauen", "abriss"):
            st["i"] = len(STEPS) - 1


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
