# Tier-Kapitel 31.10.: Prüfung Bauteile im Play. Teile: snap (Einrasten geradeaus, links, rechts, Pfosten) | bauen (Vorschau, Setzbarkeit, FinishBuild) | sperre (Geländer, Tor, Stall blockieren; offene Tür lässt durch) | tuer <Art> [Nr] (Stand der Türen, mit Nr: Teil schalten wie E, seit 01.11. die Türen erst so öffnen, dann durch)
# Aufruf: ue_remote.py "G:/Game/Tools/check_gehege_bau.py <Teil> [Art]" --project Ash --timeout 40
import sys
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
pl = GS.get_player_pawn(w, 0)
alle = {a.get_actor_label(): a for a in GS.get_all_actors_of_class(w, unreal.Actor)}
O = "/Game/Ash/Systems/Farming/"
teil = sys.argv[1]


def trace(a, b):
    t = unreal.SystemLibrary.line_trace_single(w, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pl], unreal.DrawDebugTrace.NONE, True)
    return t.to_tuple()[9].get_actor_label() if t and t.to_tuple()[9] else None


if teil == "snap":
    z = alle["V2_Zaun_Huhn_N3"]
    zl, zr = z.get_actor_location(), z.get_actor_rotation().yaw
    k = unreal.load_asset(O + "BP_AshZaun").generated_class()
    neu = GS.get_actor_of_class(w, k)
    ende = zl + z.get_actor_forward_vector() * 140
    print("ASH-GB Ziel", [round(v) for v in (zl.x, zl.y, zl.z)], "Gier", round(zr))
    for name, gier in (("gerade", zr), ("links", zr + 90), ("rechts", zr - 90), ("zurueck", zr + 180), ("schief links", zr + 70)):
        print("ASH-GB CheckSnap", neu.call_method("CheckSnap", (z,)), name, str(neu.call_method("GetSnapTransform", (z, float(gier), ende, False, False)))[:170])
    q = alle["V2_Pfosten_Huhn_2"]
    print("ASH-GB Pfosten-Snap", q.call_method("CheckSnap", (z,)), str(q.call_method("GetSnapTransform", (z, 0.0, ende, False, False)))[:170], "am Stall", q.call_method("CheckSnap", (alle["V2_Zucht_Huhn"],)))
    print("ASH-GB Zaun an Pfosten", neu.call_method("CheckSnap", (q,)), str(neu.call_method("GetSnapTransform", (q, float(zr + 90), q.get_actor_location(), False, False)))[:170])
elif teil == "bauen":
    # wie das Spiel: Bau-Vorschau an den Punkt und CheckBuildStatus, dann FinishBuild; neues Gehege-Stück nördlich der Tierwiese
    DTB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
    BC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
    b_ = GS.get_player_controller(w, 0).get_components_by_class(BC)[0]
    p0 = alle["V2_Zucht_Ziege"].get_actor_location() + unreal.Vector(-4000, 0, 0)
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(p0.x, p0.y, 8000), unreal.Vector(p0.x, p0.y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pl], unreal.DrawDebugTrace.NONE, True)
    p0.z = h.to_tuple()[4].z if h else p0.z
    pl.set_actor_location(p0 + unreal.Vector(0, -600, 200), False, False)

    def setze(zeile, klasse, tf):
        hnd = unreal.DataTableRowHandle(data_table=DTB, row_name=zeile)
        b_.call_method("StartBuildObject", (hnd,))
        v = b_.get_editor_property("BuildingObject")
        v.set_actor_location_and_rotation(tf.translation, tf.rotation.rotator(), False, True)
        ok = bool(v.call_method("CheckBuildStatus", (None,)))
        b_.call_method("CancelBuild")
        fin = b_.call_method("FinishBuild", (unreal.load_asset(O + klasse).generated_class(), hnd, tf, None)) if ok else None
        print("ASH-GB setzen", zeile, "erlaubt", ok, "gebaut", fin)
        return [t for t in GS.get_all_actors_of_class(w, unreal.load_asset(O + klasse).generated_class()) if (t.get_actor_location() - tf.translation).length() < 5]
    t0 = unreal.Transform(p0, unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1))
    z1 = setze("Ash_Zaun", "BP_AshZaun", t0)
    if z1:
        z1 = z1[0]
        for name, gier in (("gerade", 0.0), ("links", 90.0), ("rechts", -90.0)):
            tf = z1.call_method("GetSnapTransform", (z1, gier, z1.get_actor_location() + z1.get_actor_forward_vector() * 140, False, False))
            print("ASH-GB", name, [round(v) for v in (tf.translation.x, tf.translation.y)], round(tf.rotation.rotator().yaw))
            if name != "rechts":
                setze("Ash_Zaun", "BP_AshZaun", tf)
        tf = z1.call_method("GetSnapTransform", (z1, 0.0, z1.get_actor_location() - z1.get_actor_forward_vector() * 140, False, False))
        setze("Ash_ZaunTor", "BP_AshZaunTor", tf)
        q = alle["V2_Pfosten_Huhn_0"]
        tp = q.call_method("GetSnapTransform", (z1, 0.0, z1.get_actor_location() + z1.get_actor_forward_vector() * 140, False, False))
        setze("Ash_ZaunPfosten", "BP_AshZaunPfosten", tp)
        for zeile, kl, dy in (("Ash_Zaun_Stein", "BP_AshZaunStein", 800), ("Ash_ZaunPfosten_Stein", "BP_AshZaunPfostenStein", 1000), ("Ash_ZaunTor_Stein", "BP_AshZaunTorStein", 1200), ("Ash_Trog", "BP_AshTrog", 1400)):
            setze(zeile, kl, unreal.Transform(p0 + unreal.Vector(0, dy, 0), unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1)))
    setze("Ash_Stall", "BP_AshStall", unreal.Transform(p0 + unreal.Vector(-2500, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1)))
    setze("Ash_Stall_Holz", "BP_AshStall_Holz", unreal.Transform(p0 + unreal.Vector(-2500, 2500, 0), unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1)))
elif teil == "sperre":
    for art in ("Huhn", "Schaf"):
        z = alle[f"V2_Zaun_{art}_N3"].get_actor_location()
        print("ASH-GB Geländer", art, trace(z + unreal.Vector(0, -100, 60), z + unreal.Vector(0, 100, 60)), "unten", trace(z + unreal.Vector(0, -100, 20), z + unreal.Vector(0, 100, 20)))
        t = alle[f"V2_Tor_{art}"].get_actor_location()
        print("ASH-GB Tor", art, trace(t + unreal.Vector(-100, 0, 60), t + unreal.Vector(100, 0, 60)))
        s = alle[f"V2_Zucht_{art}"].get_actor_location()
        print("ASH-GB Stall-Wand", art, trace(s + unreal.Vector(-1500, -300, 150), s + unreal.Vector(0, -300, 150)))
elif teil == "durch":
    # durch <Art> <x> <y1> <y2>: Blick durch die offene Tür, Spieler steht davor
    s_ = alle[f"V2_Zucht_{sys.argv[2]}"].get_actor_location()
    x, y1, y2 = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    pl.set_actor_location(s_ + unreal.Vector(x, y1, 150), False, False)
    print("ASH-GB durch", sys.argv[2], trace(s_ + unreal.Vector(x, y1, 110), s_ + unreal.Vector(x, y2, 110)))
else:
    art = sys.argv[2]
    s = alle[f"V2_Zucht_{art}"]
    u = [k for k in s.get_components_by_class(unreal.ActorComponent) if k.get_class().get_name().startswith("AC_AshStallTuer")][0]
    if len(sys.argv) > 3:
        n = int(sys.argv[3])
        u.call_method("Schalten", (n, (n + 1 if n % 2 == 0 else n - 1) if n >= 6 else -1))
    print("ASH-GB", art, "Weg", [round(v) for v in u.get_editor_property("Weg")], "Offen", list(u.get_editor_property("Offen")), "Stand", [round(v, 2) for v in u.get_editor_property("Stand")], "Gier", [round(k.relative_rotation.yaw) for k in u.get_editor_property("Teile")])
