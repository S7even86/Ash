# Prüfung Kapitel Bauen (Plan docs/superpowers/plans/2026-10-27-bauteile-house-forge.md) gegen Tools/hausteile_plan.py.
# Urteil: ASH-HAUSTEILE PASSED / FAILED (<Teil>, n Fehler).
#   klassen  (ohne Play): je Form BP_AshBuild_<Teil> mit Eltern, Modell (House Forge), Replikation, SocketName, Andockpunkte (Lage, Tags),
#            SnapSettings je Ash-Dock, Baukollision/Stützpunkte laut KOLLISION/STUETZE
#   tabelle  (ohne Play): je Teil Gegenstand, Bauzeile (Klasse, Modell, Korrektur nicht neutral, Haltbarkeit, Pickup, Aufwerten), Rezept,
#            Liste, Aufwertkosten, Fenster-Gruppe (WBP_AshHUD.GroupOf), Sperrliste
# Aufruf: ue_remote.py "G:/Game/Tools/check_hausteile.py klassen|tabelle [form,form]" --project Ash --timeout 300   (Editor offen, kein Play)
import csv
import json
import math
import io
import re
import sys

import unreal

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH-HAUSTEILE"
TEIL = sys.argv[1] if len(sys.argv) > 1 else "klassen"
NUR = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None   # optional: nur diese Formen
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
LIB = unreal.DataTableFunctionLibrary
P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
fehler = []


def nah(a, b, tol=0.6):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def bauteile(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), sdl.get_object_for_blueprint(d, bp) or o)
    return out


def klassen():
    for form, fo in FORMEN.items():
        if NUR and form not in NUR:
            continue
        pfad = klasse(form)
        if not eal.does_asset_exist(pfad):
            fehler.append(f"{pfad} fehlt"); continue
        bp = unreal.load_asset(pfad)
        gc = bp.generated_class()
        eltern = unreal.load_asset(ESRPG + ELTERN[fo["eltern"]]).generated_class()
        if gc.get_super_class() != eltern if hasattr(gc, "get_super_class") else False:
            fehler.append(f"{form}: Elternklasse falsch")
        b = bauteile(bp)
        sm = b.get("StaticMesh")
        if sm is None or not sm.static_mesh or not sm.static_mesh.get_path_name().startswith("/Game/Vendor/HouseForge_01/"):
            fehler.append(f"{form}: Modell {sm.static_mesh.get_path_name() if sm and sm.static_mesh else None}")
        elif not sm.get_editor_property("replicates"):
            fehler.append(f"{form}: StaticMesh repliziert nicht (Gast sähe das Klassen-Modell)")
        cdo = unreal.get_default_object(gc)
        if fo["dock"] and str(cdo.get_editor_property("SocketName")) != fo["dock"]:
            fehler.append(f"{form}: SocketName {cdo.get_editor_property('SocketName')} statt {fo['dock']}")
        snap = {}
        for k, v in cdo.get_editor_property("SnapSettings").items():
            t = v.export_text()
            snap[re.search(r'SocketName_[^=]*="([^"]*)"', t).group(1)] = int(re.search(r"PrimitiveAmount_[^=]*=(\d+)", t).group(1))
        for dock, punkte in ANDOCK.get(form, {}).items():
            if snap.get(dock) != len(punkte):
                fehler.append(f"{form}: SnapSettings {dock} = {snap.get(dock)} statt {len(punkte)}")
            for n, (x, y, z, gier) in enumerate(punkte, 1):
                c = b.get(f"{dock}{n}")
                if c is None:
                    fehler.append(f"{form}: Andockpunkt {dock}{n} fehlt"); continue
                loc, rot = c.get_editor_property("relative_location"), c.get_editor_property("relative_rotation")
                if not nah((loc.x, loc.y, loc.z), (x, y, z)) or abs(((rot.yaw - gier + 180) % 360) - 180) > 0.5:
                    fehler.append(f"{form}: {dock}{n} bei {loc} / {rot.yaw:.1f} statt {(x, y, z, gier)}")
                if [str(t) for t in c.get_editor_property("component_tags")] != ["BuildComponent", dock]:
                    fehler.append(f"{form}: {dock}{n} Tags {list(c.get_editor_property('component_tags'))}")
        if fo["eltern"] == "Floor" and "PickBox" not in b:
            fehler.append(f"{form}: PickBox fehlt (Hammer träfe das Strohbüschel nicht)")
        if form in KOLLISION:
            bc = b.get("BuildCollision")
            (cc, ee) = KOLLISION[form]
            if bc is None or not nah(tuple(bc.get_editor_property("relative_location").to_tuple()), cc) or not nah(tuple(bc.get_editor_property("box_extent").to_tuple()), ee):
                fehler.append(f"{form}: BuildCollision nicht laut Plan")
        if form in LAUFRAMPE:
            if str(sm.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)) != str(unreal.CollisionResponseType.ECR_IGNORE):
                fehler.append(f"{form}: Modell blockiert die Figur noch (Lauframpe wirkungslos)")
            for i, (c, e, neigung) in enumerate(LAUFRAMPE[form], 1):
                r_ = b.get(f"AshLauframpe{i}")
                if r_ is None or not nah(tuple(r_.get_editor_property("relative_location").to_tuple()), c) or abs(r_.get_editor_property("relative_rotation").pitch - neigung) > 0.1                         or str(r_.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)) != str(unreal.CollisionResponseType.ECR_BLOCK):
                    fehler.append(f"{form}: AshLauframpe{i} nicht laut Plan")
        if form in LADEN:   # 01.11.: die Schnittstelle trägt nur der Editor ein, setup_hausteile.py bekäme sie beim Neuanlegen nicht
            if not unreal.SystemLibrary.does_implement_interface(cdo, unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Interfaces/BPI_InteractionObject").generated_class()):
                fehler.append(f"{form}: Schnittstelle BPI_InteractionObject fehlt (von Hand in Class Settings, Tools/add_laden.mjs)")
            g_ = b.get("AshGriff")
            (c, e) = LADEN[form]["griff"]
            if g_ is None or not nah(tuple(g_.get_editor_property("relative_location").to_tuple()), c) or not nah(tuple(g_.get_editor_property("box_extent").to_tuple()), e) \
                    or str(g_.get_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY)) != str(unreal.CollisionResponseType.ECR_BLOCK) \
                    or str(g_.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)) != str(unreal.CollisionResponseType.ECR_IGNORE):
                fehler.append(f"{form}: AshGriff nicht laut Plan")
            la = b.get("AshLaden")
            if la is None or not la.get_editor_property("replicates") or list(la.get_editor_property("Weg")) != [float(LADEN[form]["weg"])] or "Beweg0" not in [str(t) for t in sm.get_editor_property("component_tags")]:
                fehler.append(f"{form}: AshLaden nicht laut Plan")
        if form in STUETZE:
            namen = sorted(n for n in b if n.startswith("SupportChecker"))
            for p_ in STUETZE[form]:
                if not any(nah(tuple(b[n].get_editor_property("relative_location").to_tuple()), p_) for n in namen):
                    fehler.append(f"{form}: Stützpunkt {p_} fehlt")


def tabelle_(name):
    return {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset(P + name))))}


def zeilen(s):
    return re.findall(r'RowName="([A-Za-z0-9_]*)"', s or "")


def kosten_(s):
    return sorted((k, int(n)) for k, n in re.findall(r'RowName="([A-Za-z0-9_]+)"\),Amount=(\d+)', s or ""))


def tabelle():
    it, bo, bp, cl = (tabelle_(n) for n in ("DT_Items", "DT_BuildingObjects", "DT_Blueprints", "DT_CraftingLists"))
    listen = {k: set(zeilen(cl[k]["Blueprints"])) for k in ("Character", "Workbench")}
    neutral = "Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000)"
    for f, s in teile():
        i, r, rec = gegenstand(f, s), bauzeile(f, s), rezept(f, s)
        if i not in it or r not in bo or rec not in bp:
            fehler.append(f"{i}/{r}/{rec} fehlt"); continue
        if zeilen(it[i]["Handles"]) != [r] or "EasyRPG.Items.Building" not in it[i]["ItemTags"]:
            fehler.append(f"{i}: Handle/Tag")
        if abs(float(it[i]["Weight"]) - gewicht(f, s)) > 0.05 or int(it[i]["MaxStack"]) != MAX_STACK:
            fehler.append(f"{i}: Gewicht {it[i]['Weight']} / Stapel {it[i]['MaxStack']}")
        if f"T_AshIcon_{i}" not in it[i]["Icon"]:
            fehler.append(f"{i}: Symbol {it[i]['Icon'][-60:]}")
        if name(f, s) not in it[i]["Name"]:
            fehler.append(f"{i}: Name {it[i]['Name'][-40:]}")
        z = bo[r]
        if zeilen(z["Handle"]) != [r]:
            fehler.append(f"{r}: Handle zeigt auf {zeilen(z['Handle'])}")
        if klasse(f).split("/")[-1] + "_C" not in z["Class"]:
            fehler.append(f"{r}: Klasse {z['Class'][-50:]}")
        if MESH[f][s] not in z["StaticMesh"]:
            fehler.append(f"{r}: Modell {z['StaticMesh'][-50:]}")
        if neutral in z["CorrectMeshTransform"] and "W=1.000000" in z["CorrectMeshTransform"]:
            fehler.append(f"{r}: Korrektur neutral (bliebe nach dem Aufwerten stehen)")
        if abs(float(z["MaxDurability"]) - haltbarkeit(f, s)) > 0.5:
            fehler.append(f"{r}: Haltbarkeit {z['MaxDurability']} statt {haltbarkeit(f, s)}")
        if zeilen(z["BuildingBlueprint"]) != [""] or zeilen(z["Handles"]) != [i]:
            fehler.append(f"{r}: Setzen kostet oder Pickup falsch")
        ziel, up = naechste(f, s), aufwertzeile(f, s)
        if (zeilen(z["UpgradeObject"]) or [""]) != [bauzeile(*ziel) if ziel else ""]:
            fehler.append(f"{r}: UpgradeObject {zeilen(z['UpgradeObject'])}")
        if up and (up not in bp or kosten_(bp[up]["RequiredItems"]) != sorted(aufwertkosten(f, s).items())):
            fehler.append(f"{up}: Aufwertkosten {kosten_(bp[up]['RequiredItems']) if up in bp else '-'} statt {aufwertkosten(f, s)}")
        if up and up in bp and bp[up]["ID"] != up:
            fehler.append(f"{up}: ID {bp[up]['ID']}")
        if zeilen(bp[rec]["ResultItems"])[:1] != [i] or kosten_(bp[rec]["RequiredItems"]) != sorted(kosten(f, s).items()):
            fehler.append(f"{rec}: Ergebnis/Kosten")
        soll = {"Prim": {"Character"}, "Holz": {"Workbench"}, "Stein": set()}[s]
        if {k for k, v in listen.items() if rec in v} != soll:
            fehler.append(f"{rec}: Listen {[k for k, v in listen.items() if rec in v]} statt {sorted(soll)}")
    gesperrt = {r["RowName"] for r in csv.DictReader(open("G:/Game/Tools/disabled_items.csv", encoding="utf-8"))}
    fehler.extend(f"{g} nicht auf der Sperrliste" for g in GESPERRT if g not in gesperrt)


# ---------- Play-Teile (Aufgabe 8): aufwerten (1 Spieler), koop (2 Spieler, Listen-Server), setzen (1 Spieler) ----------
# Aufruf: bash Tools/run_check.sh "Tools/check_hausteile.py aufwerten|koop" ASH-HAUSTEILE   (L_AshTests_V2 offen, kein Play)
# Prüf-Teile werden vor dem Play in die Editor-Welt gesetzt (Tag AshPruefHaus), danach entfernt; die Karte wird nicht gespeichert.
DTB = unreal.load_asset(P + "DT_BuildingObjects")
BC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
ILIB = "/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_ItemsLibrary"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
st = {"t": 0.0, "i": 0, "orte": {}}


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def pc(w):
    return unreal.GameplayStatics.get_player_controller(w, 0)


def bau(w):
    return pc(w).get_components_by_class(BC)[0]


def mesh(a):
    m = a.get_component_by_class(unreal.StaticMeshComponent).static_mesh
    return m.get_name() if m else None


def zeile_von(a):
    return str(a.get_editor_property("BuildingObjectHandle").row_name)


def am_ort(w, ort, form):   # Actor-Tags kommen beim Gast nicht an: über Klasse und Ort suchen
    cls = unreal.load_asset(klasse(form)).generated_class()
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if (a.get_actor_location() - ort).length() < 2.0]


def geben(w, kosten_):
    lib = unreal.get_default_object(unreal.load_asset(ILIB).generated_class())
    inv = pc(w).call_method("GetInventoryContainer_BPI")
    for k, n in kosten_.items():
        it = lib.call_method("MakeItemByHandle", kwargs=dict(item_handle=unreal.DataTableRowHandle(data_table=unreal.load_asset(P + "DT_Items"), row_name=k),
                                                               amount=n, charges=-1, durability=-1.0, decay=-1.0, world_context=w))
        inv.call_method("TryAddItem", (it,))


def setze(name_, form, stufe, ort):
    with unreal.ScopedEditorTransaction("AshPruefung"):   # ein Schritt je Teil: aufraeumen nimmt sie per Rückgängig samt Markierung „ungespeichert“ der Karte zurück
        a = eas.spawn_actor_from_class(unreal.load_asset(klasse(form)).generated_class(), ort, unreal.Rotator(roll=0, pitch=0, yaw=0))
        a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, stufe)))
        a.set_editor_property("Built", True)
        a.tags = [unreal.Name("AshPruefHaus")]
    st["orte"][name_] = (ort, form)


def finde(w, name_):
    ort, form = st["orte"][name_]
    r = am_ort(w, ort, form)
    if not r:
        raise RuntimeError(f"{name_} in {w.get_name()} nicht gefunden")
    return r[0]


def soll(bed, text):
    print(f"{TAG} {'ok ' if bed else 'FEHLER'} {text}")
    if not bed:
        fehler.append(text)


def aufwerten_schritt(w, name_):
    ok = bau(w).call_method("TryUpgrade", (finde(w, name_),))
    soll(bool(ok), f"{name_}: TryUpgrade -> {ok}")


def pruefe_stufe(w, name_, form, stufe, wo="Server"):
    a = finde(w, name_)
    if wo == "Server":
        soll(zeile_von(a) == bauzeile(form, stufe), f"{name_} ({wo}): Zeile {zeile_von(a)} = {bauzeile(form, stufe)}")
    soll(mesh(a) == MESH[form][stufe], f"{name_} ({wo}): Modell {mesh(a)} = {MESH[form][stufe]}")


def vorschau_gast():
    b = bau(welten()[1])
    b.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile("wall", "Stein")),))
    v = b.get_editor_property("BuildingObject")
    soll(v is not None and mesh(v) == MESH["wall"]["Stein"], f"Gast-Vorschau Stein-Wand: Modell {mesh(v) if v else None}")
    b.call_method("CancelBuild")


BASIS = unreal.Vector(2600.0, 2000.0, 400.0)   # Raum Bauen, über dem Boden (Aufwerten braucht keine Stütze)
if TEIL in ("klassen", "tabelle"):
    {"klassen": klassen, "tabelle": tabelle}[TEIL]()
    for e in fehler[:60]:
        print(f"{TAG} FEHLER {e}")
    print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({TEIL}, {len(fehler)} Fehler)")
else:
    if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshTests_V2"):
        raise RuntimeError(f"{TAG}: bitte L_AshTests_V2 laden (load_testgelaende.py)")
    for a in [a for a in eas.get_all_level_actors() if "AshPruefHaus" in [str(x) for x in a.tags]]:
        eas.destroy_actor(a)
    if TEIL == "aufwerten":
        setze("prim_wand", "wall", "Prim", BASIS)
        setze("prim_wand2", "wallv2", "Prim", BASIS + unreal.Vector(500, 0, 0))
        bedarf = {}
        for k, n in list(aufwertkosten("wall", "Prim").items()) + list(aufwertkosten("wall", "Holz").items()) + list(aufwertkosten("wallv2", "Prim").items()):
            bedarf[k] = bedarf.get(k, 0) + n
        STEPS = [(4.0, lambda: geben(welten()[0], bedarf)),
                 (4.5, lambda: aufwerten_schritt(welten()[0], "prim_wand")),
                 (5.5, lambda: pruefe_stufe(welten()[0], "prim_wand", "wall", "Holz")),
                 (6.0, lambda: aufwerten_schritt(welten()[0], "prim_wand")),
                 (7.0, lambda: pruefe_stufe(welten()[0], "prim_wand", "wall", "Stein")),
                 (7.5, lambda: aufwerten_schritt(welten()[0], "prim_wand2")),
                 (8.5, lambda: pruefe_stufe(welten()[0], "prim_wand2", "wall", "Holz")),
                 (9.0, None)]
    elif TEIL == "koop":
        setze("prim_wand", "wall", "Prim", BASIS)
        setze("stein_pfeiler", "pillar01", "Stein", BASIS + unreal.Vector(500, 0, 0))
        STEPS = [(5.0, lambda: pruefe_stufe(welten()[1], "prim_wand", "wall", "Prim", "Gast")),
                 (5.2, lambda: pruefe_stufe(welten()[1], "stein_pfeiler", "pillar01", "Stein", "Gast")),
                 (5.5, lambda: geben(welten()[0], aufwertkosten("wall", "Prim"))),
                 (6.0, lambda: aufwerten_schritt(welten()[0], "prim_wand")),
                 (7.0, lambda: pruefe_stufe(welten()[0], "prim_wand", "wall", "Holz")),
                 (9.0, lambda: pruefe_stufe(welten()[1], "prim_wand", "wall", "Holz", "Gast")),
                 (9.5, vorschau_gast),
                 (11.0, None)]
    elif TEIL in ("setzen", "decke", "zielen", "einrasten"):   # Review Focus 3 (gemischte Stufen) und 5 (Abriss-Kette mit Ash-Andockpunkten); Bauen über FinishBuild wie das Spiel
        def grund():   # Fundament auf freier, ebener Stelle nahe dem Prüfpunkt im Hof Bauen: die Karte ändert sich, ein fester Ort wäre bald bebaut
            w = welten()[0]

            def oben(x, y):   # oberster Treffer senkrecht von oben
                hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000), unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
                return next((v for v in hit.to_tuple() if isinstance(v, unreal.Vector)), None) if hit else None

            def eben(x, y, z):   # ±8 m frei im 1-m-Raster (schmalere Teile rutschen durch): Treppe außen samt Anlauf reicht 5,6 m, Balkon 7,5 m
                return all((q := oben(x + a, y + b)) and abs(q.z - z) < 30.0 for a in range(-800, 801, 100) for b in range(-800, 801, 100))

            mitte = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint) if a.get_actor_label() == "V2_bauen_P1"), pc(w).get_controlled_pawn()).get_actor_location()
            for dx, dy in sorted(((i * 1000.0, j * 1000.0) for i in range(-4, 5) for j in range(-4, 5)), key=lambda p: p[0] ** 2 + p[1] ** 2):
                x, y = mitte.x + dx, mitte.y + dy
                loc = oben(x, y)
                if loc and eben(x, y, loc.z) and vorschau("foundation", "Holz", unreal.Transform(location=loc)):
                    st["fund_ort"] = loc
                    print(f"{TAG} freie Stelle {round(x)}, {round(y)}, {round(loc.z)}")
                    bauen("foundation", "Holz", unreal.Transform(location=loc), None)
                    return
            soll(False, "keine freie Stelle für das Fundament")

        def bauen(form, stufe, tf, ziel):
            ok = bau(welten()[0]).call_method("FinishBuild", (unreal.load_asset(klasse(form)).generated_class(),
                                                               unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, stufe)), tf, ziel))
            soll(bool(ok), f"FinishBuild {bauzeile(form, stufe)} -> {ok}")

        def naechstes(form, ort, max_=60.0):
            cls = unreal.load_asset(klasse(form)).generated_class()
            r = sorted(unreal.GameplayStatics.get_all_actors_of_class(welten()[0], cls), key=lambda a: (a.get_actor_location() - ort).length())
            return r[0] if r and (r[0].get_actor_location() - ort).length() < max_ else None

        def punkte(a, dock):   # Welt-Lagen der Andockpunkte aus SocketTransforms (Blueprint-Struct, nur als Text lesbar)
            for k, v in a.get_editor_property("SocketTransforms").items():
                if str(k) == dock:
                    t_ = v.export_text()
                    out = []
                    # neutrale Drehung lässt Unreal beim Textexport weg -> Rotation optional
                    for m in re.finditer(r"(?:Rotation=\(X=([-\d.e]+),Y=([-\d.e]+),Z=([-\d.e]+),W=([-\d.e]+)\),)?Translation=\(X=([-\d.e]+),Y=([-\d.e]+),Z=([-\d.e]+)\)", t_):
                        q = unreal.Quat(*(float(m.group(i)) for i in range(1, 5))) if m.group(1) else unreal.Quat(0.0, 0.0, 0.0, 1.0)
                        out.append(unreal.Transform(location=unreal.Vector(*(float(m.group(i)) for i in range(5, 8))), rotation=q.rotator()))
                    return out
            return []

        def s_punkte():
            f = naechstes("foundation", st["fund_ort"])
            soll(f is not None, "Holz-Fundament steht nach FinishBuild")
            if not f:
                return
            st["fund"] = f
            for dock, n in (("AshPillarSocket", 4), ("AshBorderSocket", 4), ("WallSocket", 4)):
                soll(len(punkte(f, dock)) == n, f"Fundament {dock}: {len(punkte(f, dock))} Punkte (erwartet {n})")
            st["pfeiler_tf"], st["wand_tf"] = punkte(f, "AshPillarSocket")[0], punkte(f, "WallSocket")[0]
            bauen("pillar01", "Holz", st["pfeiler_tf"], f)
            bauen("wall", "Prim", st["wand_tf"], f)   # gemischte Stufen: Stroh-Wand auf Holz-Fundament

        def s_stehen():
            st["pfeiler"] = naechstes("pillar01", st["pfeiler_tf"].translation, 5.0)
            st["wand"] = naechstes("wall", st["wand_tf"].translation, 5.0)
            soll(st["pfeiler"] is not None, "Pfeiler steht am Ash-Andockpunkt (gestützt, nicht entfernt)")
            soll(st["wand"] is not None and mesh(st["wand"]) == MESH["wall"]["Prim"], "Stroh-Wand steht auf dem Holz-Fundament")

        def s_ecke():   # 28.10. Handtest: Wand über Eck/auf Wand gesperrt (dicke House-Forge-Wände trafen das ESRPG-Prüffeld)
            quer = next(t for t in punkte(st["fund"], "WallSocket")
                        if abs(((t.rotation.rotator().yaw - st["wand_tf"].rotation.rotator().yaw) % 180) - 90) < 1)
            b = bau(welten()[0])
            # Treppe außen (Handtest 28.10.): je Andockart Punkt [1] = Feld vor dem Fundament, oben bündig
            # (die Seite ohne Stroh-Wand, damit die Figur oben aufs Fundament laufen kann)
            st["treppe_tf"] = max(punkte(st["fund"], "AshStairsSocket")[1:], key=lambda t: (t.translation - st["wand_tf"].translation).length())
            for name_, form, stufe, tf, frei in (("Stroh-Wand über Eck", "wall", "Prim", quer, True),
                                                 ("Stroh-Wand auf der Wand", "wall", "Prim", punkte(st["wand"], "WallSocket")[0], True),
                                                 ("Stroh-Wand doppelt", "wall", "Prim", st["wand_tf"], False),
                                                 ("Treppe im Haus neben Stroh-Wand", "stairs", "Holz", punkte(st["fund"], "AshStairsSocket")[0], True),
                                                 ("Treppe außen", "stairs", "Holz", st["treppe_tf"], True),
                                                 ("halbe Treppe außen", "stairshalf", "Holz", punkte(st["fund"], "AshStairsHalfSocket")[1], True)):
                # echte Bau-Vorschau an den Andockpunkt, dann wie im Spiel CheckBuildStatus (Stütze + Prüffeld gegen Nachbarteile)
                b.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, stufe)),))
                v = b.get_editor_property("BuildingObject")
                v.set_actor_location_and_rotation(tf.translation, tf.rotation.rotator(), False, True)
                if name_ == "Stroh-Wand über Eck":   # 28.10. Handtest: Setz-Hinweis zeigte den Zeilennamen statt des Namens
                    h_ = pc(welten()[0]).get_hud().get_editor_property("HUD").get_editor_property("PlaceHint")   # WBP_AshHUD.PlaceHint
                    h_.call_method("Refresh")
                    t_ = str(h_.get_editor_property("NameText").get_text())
                    soll(t_ in (name("wall", "Prim").upper(), name("wall", "Prim", "en").upper()), f"Setz-Hinweis zeigt {t_}")
                ok = v.call_method("CheckBuildStatus", (None,))
                soll(bool(ok) == frei, f"{name_}: setzbar {ok} (erwartet {frei})")
                b.call_method("CancelBuild")
            bauen("stairs", "Holz", st["treppe_tf"], st["fund"])
            # halbe Treppe an einer dritten Seite (weder Wand noch ganze Treppe) zum Hinauflaufen
            waag_ = lambda a, c: ((a.x - c.x) ** 2 + (a.y - c.y) ** 2) ** 0.5
            st["halb_tf"] = next(t for t in punkte(st["fund"], "AshStairsHalfSocket")[1:]
                                 if min(waag_(t.translation, st["wand_tf"].translation), waag_(t.translation, st["treppe_tf"].translation)) > 250.0)
            bauen("stairshalf", "Holz", st["halb_tf"], st["fund"])

        def s_treppe():
            t_ = naechstes("stairs", st["treppe_tf"].translation, 5.0)
            soll(t_ is not None, "Treppe außen steht nach FinishBuild (gestützt am Fundament)")
            if t_:
                oben = t_.get_actor_location().z + 145.0   # Holz-Treppe: Oberkante 145 über der Mitte (Modellmaße)
                soll(abs(oben - (st["fund"].get_actor_location().z + 89.0)) < 15.0, f"Treppe außen oben bündig: {oben - st['fund'].get_actor_location().z:.0f} (Fundament 89)")
                # Steigrichtung: oberes Ende der House-Forge-Treppe bei −x (Modell-Ecken gemessen) muss zum Fundament zeigen
                kopf = t_.get_actor_transform().transform_location(unreal.Vector(-141.0, 0.0, 0.0)) - st["fund"].get_actor_location()
                soll((kopf.x ** 2 + kopf.y ** 2) ** 0.5 < 200.0, f"Treppe außen steigt zum Fundament: oberes Ende {(kopf.x ** 2 + kopf.y ** 2) ** 0.5:.0f} cm von der Mitte")

        def s_lauf_start(form, tf_):   # 28.10. Handtest: „kann nicht ins Haus laufen“ – Figur unten vor die Treppe stellen, zum Fundament laufen lassen
            w = welten()[0]
            pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
            t_ = naechstes(form, tf_.translation, 5.0).get_actor_transform()
            for x in range(-250, 176, 25):   # Höhenprofil (Sichtstrahl von oben, trifft Modell-Kollision, nicht die Lauf-Kiste)
                p_ = t_.transform_location(unreal.Vector(float(x), 0.0, 0.0))
                hit = unreal.SystemLibrary.line_trace_single(w, p_ + unreal.Vector(0, 0, 600), p_ - unreal.Vector(0, 0, 600), unreal.TraceTypeQuery.ECC_VISIBILITY,
                                                             False, [pawn], unreal.DrawDebugTrace.NONE, True)
                tup = hit.to_tuple() if hit else ()
                vs, a_ = [q for q in tup if isinstance(q, unreal.Vector)], next((q for q in tup if isinstance(q, unreal.Actor)), None)
                if vs:
                    print(f"{TAG} Profil {form} x {x}: {vs[0].z - st['fund'].get_actor_location().z - 89.0:.0f} über Oberkante, "
                          f"{math.degrees(math.acos(max(-1.0, min(1.0, vs[3].z)))):.0f}°, {a_.get_class().get_name() if a_ else ''}")
            fuss = t_.transform_location(unreal.Vector(260.0, 0.0, 0.0))   # vor dem unteren Ende
            hit = unreal.SystemLibrary.line_trace_single(w, fuss + unreal.Vector(0, 0, 600), fuss - unreal.Vector(0, 0, 900), unreal.TraceTypeQuery.ECC_VISIBILITY,
                                                         False, [pawn], unreal.DrawDebugTrace.NONE, True)
            boden_ = next((q for q in hit.to_tuple() if isinstance(q, unreal.Vector)), fuss)
            ziel = st["fund"].get_actor_location()
            st["lauf_dir"] = unreal.Vector(ziel.x - boden_.x, ziel.y - boden_.y, 0.0).normal()
            pawn.set_actor_location_and_rotation(boden_ + unreal.Vector(0, 0, 100), st["lauf_dir"].rotator(), False, True)
            # jeden Takt Eingabe wie ein gedrückter Vorwärts-Knopf (STEPS laufen höchstens einen Schritt je Takt); merkt sich,
            # ob die Figur oben auf dem Fundament war (sonst läuft sie an der freien Gegenseite einfach weiter hinunter)
            st["oben"] = None

            def schub(dt):
                pawn.add_movement_input(st["lauf_dir"], 1.0, True)
                p_, f_ = pawn.get_actor_location(), st["fund"].get_actor_location()
                if ((p_.x - f_.x) ** 2 + (p_.y - f_.y) ** 2) ** 0.5 < 150.0 and p_.z > f_.z + 89.0 + 40.0:
                    st["oben"] = p_.z - f_.z - 89.0
            st["schub"] = unreal.register_slate_post_tick_callback(schub)

        def s_lauf_ziel(was):
            unreal.unregister_slate_post_tick_callback(st.pop("schub"))
            soll(st["oben"] is not None, f"Figur läuft die {was} hinauf aufs Fundament (Mitte der Figur {st['oben'] or 0:.0f} über der Oberkante)")

        def s_abriss():
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (st["fund"],))), "TryDestruct Fundament")

        def s_weg():
            soll(naechstes("foundation", st["fund_ort"]) is None, "Fundament weg")
            soll(naechstes("pillar01", st["pfeiler_tf"].translation, 5.0) is None, "Pfeiler fällt mit dem Fundament (Ash-Andockpunkt)")
            soll(naechstes("wall", st["wand_tf"].translation, 5.0) is None, "Wand fällt mit dem Fundament")
            soll(naechstes("stairs", st["treppe_tf"].translation, 5.0) is None, "Treppe außen fällt mit dem Fundament")
            soll(naechstes("stairshalf", st["halb_tf"].translation, 5.0) is None, "halbe Treppe außen fällt mit dem Fundament")

        def s_dreieck():   # 28.10. Handtest: „die treppe snappt nicht an den dreiecksfundamenten“ – Dreieck dort, wo das Fundament stand
            bauen("foundationtri", "Holz", unreal.Transform(location=st["fund_ort"]), None)

        def s_dreieck_treppe():
            f = naechstes("foundationtri", st["fund_ort"])
            soll(f is not None, "Holz-Dreieck-Fundament steht")
            if not f:
                return
            b = bau(welten()[0])
            for dock, form in (("AshStairsSocket", "stairs"), ("AshStairsHalfSocket", "stairshalf")):
                pk = punkte(f, dock)
                soll(len(pk) == 3, f"Dreieck {dock}: {len(pk)} Punkte (erwartet 3)")
                for i, tf in enumerate(pk):
                    b.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, "Holz")),))
                    v = b.get_editor_property("BuildingObject")
                    v.set_actor_location_and_rotation(tf.translation, tf.rotation.rotator(), False, True)
                    ok = v.call_method("CheckBuildStatus", (None,))
                    b.call_method("CancelBuild")
                    kopf = tf.transform_location(unreal.Vector(-150.0, 0.0, 0.0)) - f.get_actor_location()   # oberes Ende der Treppe
                    k_ = (kopf.x ** 2 + kopf.y ** 2) ** 0.5
                    soll(bool(ok) and abs(k_ - 86.6) < 5.0, f"{form} am Dreieck Seite {i + 1}: setzbar {ok}, oberes Ende {k_:.0f} cm von der Mitte (Kante 87)")

        STEPS = [(4.0, grund), (5.0, s_punkte), (6.5, s_stehen), (7.0, s_ecke), (7.8, s_treppe),
                 (8.0, lambda: s_lauf_start("stairs", st["treppe_tf"])), (12.0, lambda: s_lauf_ziel("Treppe")),
                 (12.2, lambda: s_lauf_start("stairshalf", st["halb_tf"])), (16.2, lambda: s_lauf_ziel("halbe Treppe")),
                 (16.4, s_abriss), (17.9, s_weg), (18.1, s_dreieck), (19.0, s_dreieck_treppe), (19.5, None)]

        # Teil „decke“ (Handtest 28.10., S7even): Balkon im Stützbereich der Ash-Decke („geradeaus 2 Felder, schräg 1“), Abriss-Kette,
        # Pfeiler und Treppe als Halter (setup_decke_stuetze.py, CeilingSocket an Pfeiler/Treppe)
        def vorschau(form, stufe, tf):   # echte Bau-Vorschau an den Punkt, CheckBuildStatus wie im Spiel
            b_ = bau(welten()[0])
            b_.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, stufe)),))
            v = b_.get_editor_property("BuildingObject")
            v.set_actor_location_and_rotation(tf.translation, tf.rotation.rotator(), False, True)
            ok = bool(v.call_method("CheckBuildStatus", (None,)))
            b_.call_method("CancelBuild")
            return ok

        def nach(a, dock, dx, dy):   # Andockpunkt von a, der am nächsten an a + (dx, dy) liegt (Fundament steht mit Gier 0)
            c = a.get_actor_location()
            return min(punkte(a, dock), key=lambda t: (t.translation.x - c.x - dx) ** 2 + (t.translation.y - c.y - dy) ** 2)

        def d_wand():
            st["fund"] = naechstes("foundation", st["fund_ort"])
            st["wand_tf"] = nach(st["fund"], "WallSocket", 150, 0)
            bauen("wall", "Holz", st["wand_tf"], st["fund"])

        def d_decke0():
            st["wand"] = naechstes("wall", st["wand_tf"].translation, 5.0)
            st["d0_tf"] = nach(st["wand"], "CeilingSocket", -150, 0)   # über dem Fundament, von der Wand gehalten
            bauen("ceiling", "Holz", st["d0_tf"], st["wand"])

        def d_balkon1():
            st["d0"] = naechstes("ceiling", st["d0_tf"].translation, 5.0)
            soll(st["d0"] is not None, "Decke auf der Wand steht")
            st["d1_tf"] = nach(st["d0"], "CeilingSocket", -300, 0)
            soll(vorschau("ceiling", "Holz", st["d1_tf"]), "Balkon 1 Feld geradeaus setzbar")
            bauen("ceiling", "Holz", st["d1_tf"], st["d0"])

        def d_balkon2():
            st["d1"] = naechstes("ceiling", st["d1_tf"].translation, 5.0)
            soll(st["d1"] is not None, "Balkon 1 Feld steht nach FinishBuild")
            st["d2_tf"] = nach(st["d1"], "CeilingSocket", -300, 0)
            soll(vorschau("ceiling", "Holz", st["d2_tf"]), "Balkon 2 Felder geradeaus setzbar")
            soll(vorschau("ceiling", "Holz", nach(st["d1"], "CeilingSocket", 0, 300)), "Balkon schräg (1 und 1) setzbar")
            bauen("ceiling", "Holz", st["d2_tf"], st["d1"])

        def d_balkon3():
            st["d2"] = naechstes("ceiling", st["d2_tf"].translation, 5.0)
            soll(st["d2"] is not None, "Balkon 2 Felder steht nach FinishBuild")
            soll(not vorschau("ceiling", "Holz", nach(st["d2"], "CeilingSocket", -300, 0)), "3 Felder geradeaus gesperrt")
            soll(not vorschau("ceiling", "Holz", nach(st["d2"], "CeilingSocket", 0, 300)), "2 geradeaus und 1 seitlich gesperrt")

        def inventar():
            items = pc(welten()[0]).call_method("GetInventoryContainer_BPI").call_method("GetItemList") or {}
            out = {}
            for k, v in items.items():
                out[str(k)] = out.get(str(k), 0) + int(v)
            return out

        def zuwachs(vorher, erwartet, was):   # erwartet: {Gegenstand: Menge} (Rückgabe wie Zerstören = Rezept-Zutaten)
            jetzt = inventar()
            ist = {g: jetzt.get(g, 0) - vorher.get(g, 0) for g in erwartet}
            soll(ist == erwartet, f"{was}: Inventar {ist} (erwartet {erwartet})")

        def summe(*teile_):
            out = {}
            for k_ in teile_:
                for g, n in k_.items():
                    out[g] = out.get(g, 0) + n
            return out

        def d_abriss():
            st["inv"] = inventar()
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (st["wand"],))), "TryDestruct Wand unter der Decke")

        def d_weg():
            for k, was in (("d0_tf", "Decke auf der Wand"), ("d1_tf", "Balkon 1"), ("d2_tf", "Balkon 2")):
                soll(naechstes("ceiling", st[k].translation, 5.0) is None, f"{was} fällt ohne Wand")
            # 28.10. S7even „wie Zerstören“: Wand (TryDestruct) und die drei eingestürzten Decken geben ihre Zutaten zurück
            zuwachs(st["inv"], summe(kosten("wall", "Holz"), *[kosten("ceiling", "Holz")] * 3), "Zerstören mit Einsturz (Wand + 3 Decken)")

        def d_pfeiler():
            st["pf_tf"] = nach(st["fund"], "AshPillarSocket", 150, 150)
            bauen("pillar01", "Holz", st["pf_tf"], st["fund"])

        def d_pfeiler_decke():
            pf = naechstes("pillar01", st["pf_tf"].translation, 5.0)
            soll(pf is not None, "Pfeiler an der Fundament-Ecke steht")
            if pf:
                st["pfd_tf"] = nach(pf, "CeilingSocket", 150, 150)
                soll(vorschau("ceiling", "Holz", st["pfd_tf"]), "Decke auf dem Pfeiler (außerhalb des Fundaments) setzbar")
                bauen("ceiling", "Holz", st["pfd_tf"], pf)

        def d_pf_weg():   # Pfeiler abreißen ohne Zerstören (TryRemove): Decke darauf stürzt ein und gibt ihre Zutaten zurück
            soll(naechstes("ceiling", st["pfd_tf"].translation, 5.0) is not None, "Decke auf dem Pfeiler steht")
            st["inv"] = inventar()
            soll(bool(bau(welten()[0]).call_method("TryRemove", (naechstes("pillar01", st["pf_tf"].translation, 5.0),))), "TryRemove Pfeiler")

        def d_pf_pruef():
            soll(naechstes("ceiling", st["pfd_tf"].translation, 5.0) is None, "Decke fällt mit dem Pfeiler")
            zuwachs(st["inv"], kosten("ceiling", "Holz"), "Abreißen mit Einsturz (Decke auf dem Pfeiler)")

        def d_treppe():
            st["tr_tf"] = punkte(st["fund"], "AshStairsSocket")[0]
            bauen("stairs", "Holz", st["tr_tf"], st["fund"])

        def d_treppe_decke():
            tr = naechstes("stairs", st["tr_tf"].translation, 5.0)
            soll(tr is not None, "Treppe im Fundament steht")
            if tr:
                kopf = tr.get_actor_transform().transform_location(unreal.Vector(-300.0, 0.0, 140.0))   # Feld hinter dem oberen Ende
                tf = min(punkte(tr, "CeilingSocket"), key=lambda t: (t.translation - kopf).length())
                soll(vorschau("ceiling", "Holz", tf), "Decke am oberen Ende der Treppe setzbar")

        # Teil „zielen“ (Handtest 28.10., S7even: „die treppe soll auch so snappen können“ + Bild): echte Vorschau-Führung über die Kamera –
        # Figur steht neben dem Fundament und zielt; ESRPG rastet am Punkt ein, der dem Trefferpunkt am nächsten liegt
        def z_start():
            w = welten()[0]
            st["fund"] = naechstes("foundation", st["fund_ort"])
            f_ = st["fund"].get_actor_location()
            p_ = unreal.Vector(f_.x + 450.0, f_.y, f_.z)   # nah genug: der Baustrahl ist begrenzt (TraceDistance), die Schulterkamera sitzt dahinter
            hit = unreal.SystemLibrary.line_trace_single(w, p_ + unreal.Vector(0, 0, 600), p_ - unreal.Vector(0, 0, 900), unreal.TraceTypeQuery.ECC_VISIBILITY,
                                                         False, [], unreal.DrawDebugTrace.NONE, True)
            boden_ = next((q for q in hit.to_tuple() if isinstance(q, unreal.Vector)), p_)
            unreal.GameplayStatics.get_player_pawn(w, 0).set_actor_location_and_rotation(boden_ + unreal.Vector(0, 0, 100), unreal.Rotator(roll=0, pitch=0, yaw=180), False, True)
            bau(w).call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(st["z_form"], "Holz")),))

        def z_ziel(dx, dz):   # Kamera auf Fundament-Mitte + (dx, 0, dz) richten
            def f():
                pc_ = pc(welten()[0])
                cam = pc_.player_camera_manager.get_camera_location()
                ziel = st["fund"].get_actor_location() + unreal.Vector(dx, 0.0, dz)
                pc_.set_control_rotation((ziel - cam).rotator())
            return f

        def z_pruef(was, dock, dx):
            def f():
                w = welten()[0]
                cm = pc(w).player_camera_manager
                c0 = cm.get_camera_location()
                c1 = c0 + cm.get_camera_rotation().get_forward_vector() * 3000.0
                hit = unreal.SystemLibrary.line_trace_single(w, c0, c1, unreal.TraceTypeQuery.ECC_VISIBILITY, False,
                                                             [unreal.GameplayStatics.get_player_pawn(w, 0), bau(w).get_editor_property("BuildingObject")],
                                                             unreal.DrawDebugTrace.NONE, True)
                tup = hit.to_tuple() if hit else ()
                hv = next((q for q in tup if isinstance(q, unreal.Vector)), None)
                ha = next((q for q in tup if isinstance(q, unreal.Actor)), None)
                f0 = st["fund"].get_actor_location()
                print(f"{TAG} Strahl {was} (Reichweite {bau(w).get_editor_property('TraceDistance')}): Kamera {[round(c - o) for c, o in zip(c0.to_tuple(), f0.to_tuple())]}, trifft "
                      f"{ha.get_class().get_name() if ha else None} bei {[round(c - o) for c, o in zip(hv.to_tuple(), f0.to_tuple())] if hv else None}")
                v = bau(w).get_editor_property("BuildingObject")
                soll_ = nach(st["fund"], dock, dx, 0).translation
                ist = v.get_actor_location() if v else None
                soll(ist is not None and (ist - soll_).length() < 5.0,
                     f"{was}: Vorschau bei {[round(c - o) for c, o in zip(ist.to_tuple(), st['fund'].get_actor_location().to_tuple())] if ist else None} "
                     f"(erwartet {[round(c - o) for c, o in zip(soll_.to_tuple(), st['fund'].get_actor_location().to_tuple())]}, relativ zur Fundament-Mitte)")
            return f

        def z_wechsel():
            bau(welten()[0]).call_method("CancelBuild")
            st["z_form"] = "stairs"
            bau(welten()[0]).call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile("stairs", "Holz")),))

        if TEIL == "zielen":
            st["z_form"] = "stairshalf"
            # Schulterkamera schwenkt nach dem Ausrichten nach: mehrmals neu zielen, dann prüfen
            zielen_ = lambda t0, dx, dz: [(t0 + i * 0.2, z_ziel(dx, dz)) for i in range(6)]
            STEPS = ([(4.0, grund), (5.0, z_start)] + zielen_(5.5, 150.0, 60.0) + [(7.0, z_pruef("halbe Treppe, Ziel Seitenfläche", "AshStairsHalfSocket", 300))]
                     + zielen_(7.2, 0.0, 89.0) + [(8.7, z_pruef("halbe Treppe, Ziel Oberseite Mitte", "AshStairsHalfSocket", 0)), (8.9, z_wechsel)]
                     + zielen_(9.1, 150.0, 60.0) + [(10.6, z_pruef("Treppe, Ziel Seitenfläche", "AshStairsSocket", 300)),
                                                    (10.8, lambda: bau(welten()[0]).call_method("CancelBuild")), (11.0, None)])

        # Teil „einrasten“ (Handtest 01.11., S7even): Pfeiler neben Geländern auf den Fundament-Ecken, Dach die Schräge hinauf und hinunter,
        # Dachende auch am oberen Dach
        def e_gelaender():
            st["fund"] = naechstes("foundation", st["fund_ort"])
            soll(vorschau("pillar02", "Holz", punkte(st["fund"], "AshPillarSocket")[0]), "Kontrolle: pillar02 auf der Ecke ohne Geländer setzbar")
            bauen("railings", "Holz", nach(st["fund"], "WallSocket", 0, 150), st["fund"])
            bauen("railings", "Holz", nach(st["fund"], "WallSocket", 0, -150), st["fund"])
            st["wand_tf"] = nach(st["fund"], "WallSocket", 150, 0)
            bauen("wall", "Holz", st["wand_tf"], st["fund"])

        def e_pfeiler():
            for form in ("pillar01", "pillar02"):
                for i, tf in enumerate(punkte(st["fund"], "AshPillarSocket")):
                    soll(vorschau(form, "Holz", tf), f"{form} auf Fundament-Ecke {i + 1} neben Geländer setzbar")
            st["pf_tf"] = nach(st["fund"], "AshPillarSocket", -150, -150)   # weit weg von Wand und Dach
            bauen("pillar02", "Holz", st["pf_tf"], st["fund"])

        def e_dach():
            st["wand"] = naechstes("wall", st["wand_tf"].translation, 5.0)
            soll(naechstes("pillar02", st["pf_tf"].translation, 5.0) is not None, "Pfeiler steht neben dem Geländer")
            soll(not vorschau("pillar02", "Holz", st["pf_tf"]), "zweiter Pfeiler auf derselben Ecke gesperrt")
            soll(vorschau("railings", "Holz", nach(st["fund"], "WallSocket", -150, 0)), "Geländer neben dem stehenden Pfeiler setzbar")
            st["dach_tf"] = punkte(st["wand"], "RoofSocket")[0]
            bauen("roof", "Holz", st["dach_tf"], st["wand"])

        def e_schraege():
            d = st["dach"] = naechstes("roof", st["dach_tf"].translation, 5.0)
            soll(d is not None, "Dach auf der Wand steht")
            for form in ("pillar01", "pillar02"):   # 01.11. Durchsicht: Prüffeld der Säule endet unter der Traufe des Holz-Dachs
                for dy in (150, -150):
                    soll(vorschau(form, "Holz", nach(st["fund"], "AshPillarSocket", 150, dy)), f"{form} nachträglich unter der Traufe (Ecke {dy}) setzbar")
            z = d.get_actor_location().z
            ob = [t for t in punkte(d, "RoofSocket") if t.translation.z > z + 200]
            un = [t for t in punkte(d, "RoofSocket") if t.translation.z < z - 200]
            soll(len(ob) == 1 and len(un) == 1, f"Dach hat je einen Andockpunkt die Schräge hinauf/hinunter ({len(ob)}/{len(un)})")
            if ob:
                soll(vorschau("roof", "Holz", ob[0]), "Dach die Schräge hinauf setzbar")
                st["dach2_tf"] = ob[0]
                bauen("roof", "Holz", ob[0], d)
            if un:
                soll(vorschau("roof", "Holz", un[0]), "Dach die Schräge hinunter setzbar (Überstand über die Wand)")
                st["dach3_tf"] = un[0]
                bauen("roof", "Holz", un[0], d)
            bauen("roofendl", "Holz", punkte(d, "AshRoofEndLSocket")[0], d)

        def e_ende_oben():
            bau(welten()[0]).call_method("CancelBuild")
            if "dach2_tf" not in st or "dach3_tf" not in st:
                return
            d2 = naechstes("roof", st["dach2_tf"].translation, 5.0)
            soll(d2 is not None, "oberes Dach steht (Stütze am unteren Dach)")
            soll(naechstes("roof", st["dach3_tf"].translation, 5.0) is not None, "Überstand steht (Stütze am Dach darüber)")
            if d2:
                soll(vorschau("roofendl", "Holz", punkte(d2, "AshRoofEndLSocket")[0]), "Dachende links am oberen Dach setzbar, unteres steht schon")
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (st["wand"],))), "TryDestruct Wand unter dem Dach")

        def e_weg():
            for k, was in (("dach_tf", "Dach auf der Wand"), ("dach2_tf", "oberes Dach"), ("dach3_tf", "Überstand")):
                if k in st:
                    soll(naechstes("roof", st[k].translation, 5.0) is None, f"{was} fällt ohne Wand")

        # 01.11. Durchsicht: Dachende nur am freien Rand, nicht auf der Naht zweier Dächer nebeneinander (jedes Dach auf eigener Wand, sonst fällt es)
        def n_wand():
            st["f2_ort"] = st["fund_ort"] + unreal.Vector(0, -300, 0)
            bauen("foundation", "Holz", unreal.Transform(location=st["f2_ort"]), None)
            bauen("wall", "Holz", st["wand_tf"], st["fund"])

        def n_dach():
            st["wand"] = naechstes("wall", st["wand_tf"].translation, 5.0)
            f2 = naechstes("foundation", st["f2_ort"])
            st["wand2_tf"] = nach(f2, "WallSocket", 150, 0)
            bauen("wall", "Holz", st["wand2_tf"], f2)
            st["dach_tf"] = punkte(st["wand"], "RoofSocket")[0]
            bauen("roof", "Holz", st["dach_tf"], st["wand"])

        def n_nachbar():
            w2 = naechstes("wall", st["wand2_tf"].translation, 5.0)
            st["nachbar_tf"] = min(punkte(w2, "RoofSocket"), key=lambda t: (t.translation - st["dach_tf"].translation - unreal.Vector(0, -300, 0)).length())
            bauen("roof", "Holz", st["nachbar_tf"], w2)

        def n_pruef():
            d, d2 = naechstes("roof", st["dach_tf"].translation, 5.0), naechstes("roof", st["nachbar_tf"].translation, 5.0)
            soll(d is not None and d2 is not None, "zwei Dächer nebeneinander stehen")
            if d and d2:
                naht, rand = sorted((("roofendl", "AshRoofEndLSocket"), ("roofendr", "AshRoofEndRSocket")), key=lambda s: (punkte(d, s[1])[0].translation - d2.get_actor_location()).length())
                soll(not vorschau(naht[0], "Holz", punkte(d, naht[1])[0]), f"{naht[0]} auf der Naht zum Nachbardach gesperrt")
                soll(vorschau(rand[0], "Holz", punkte(d, rand[1])[0]), f"{rand[0]} am freien Rand setzbar")

        def e_blick():   # Kontrollbild: Figur vor den Giebel, Blick auf die Dachkette
            w = welten()[0]
            ort = st["fund_ort"] + unreal.Vector(-100, 650, 150)
            pc(w).get_controlled_pawn().set_actor_location(ort, False, True)
            pc(w).set_control_rotation(unreal.Rotator(roll=0, pitch=-12, yaw=-90))
            bau(w).call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile("wall", "Holz")),))

        def e_bild():   # 01.11. S7even: Vorschau zeigt das echte Modell, Grün/Rot nur als Schicht darüber (setup_bauvorschau.py)
            w = welten()[0]
            v_ = bau(w).get_editor_property("BuildingObject")
            k = v_.get_component_by_class(unreal.StaticMeshComponent)
            print(f"{TAG} Vorschau bei {v_.get_actor_location() - st['fund_ort']}, sichtbar {k.is_visible()}")
            soll(k.get_overlay_material() is not None, f"Vorschau-Schicht {k.get_overlay_material()}")
            soll("Build" not in k.get_material(0).get_name(), f"Vorschau behält das Modell-Material {k.get_material(0).get_name()}")
            unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")

        if TEIL == "einrasten":
            STEPS = [(4.0, grund), (5.0, e_gelaender), (6.0, e_pfeiler), (7.0, e_dach), (8.0, e_schraege), (8.5, e_blick), (10.0, e_bild), (10.5, e_ende_oben), (13.5, e_weg),
                     (13.7, n_wand), (14.7, n_dach), (15.7, n_nachbar), (16.7, n_pruef), (17.2, None)]

        if TEIL == "decke":
            STEPS = [(4.0, grund), (5.0, d_wand), (6.0, d_decke0), (7.0, d_balkon1), (8.0, d_balkon2), (9.0, d_balkon3), (9.5, d_abriss),
                     (12.0, d_weg), (12.5, d_pfeiler), (13.5, d_pfeiler_decke), (14.5, d_pf_weg), (16.0, d_pf_pruef),
                     (16.2, d_treppe), (17.2, d_treppe_decke), (17.7, None)]
    elif TEIL == "leiste":   # 01.11. S7even: unter der Schnellleiste nur der Name des aktiven Platzes (Tools/fix_hotbar_namen.mjs)
        def l_fuellen():
            w = welten()[0]
            lib = unreal.get_default_object(unreal.load_asset(ILIB).generated_class())
            it = lib.call_method("MakeItemByHandle", kwargs=dict(item_handle=unreal.DataTableRowHandle(data_table=unreal.load_asset(P + "DT_Items"), row_name=gegenstand("wallwindowarc", "Holz")),
                                                                 amount=1, charges=-1, durability=-1.0, decay=-1.0, world_context=w))
            pc(w).get_controlled_pawn().get_editor_property("HotbarContainer").call_method("TryAddItem", (it,))

        def l_hud():
            return pc(welten()[0]).get_hud().get_editor_property("HUD")

        def l_waehle(versatz):   # echter Weg wie die Taste 1-9. 02.11.: Die Prüfung rief AshAktiverName vorher selbst auf und übersah, dass der Takt alle Namen wieder hinschrieb
            def f():
                slots = l_hud().get_editor_property("HotBar").get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots")
                st["voll"] = next(i for i, s in enumerate(slots) if s.get_editor_property("ItemData").export_text().find(gegenstand("wallwindowarc", "Holz")) >= 0)
                man = next(c for c in pc(welten()[0]).get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("BP_PlayerManagerComponent"))
                man.call_method("TryToSelectHotbarSlot_Server", ((st["voll"] + versatz) % 9,))
            return f

        def l_lies(versatz, soll_text):   # nach mehr als einem Takt von SlowTick (0,5 s)
            def f():
                aktiv = (st["voll"] + versatz) % 9
                texte = [str(n.get_text()) for n in l_hud().get_editor_property("WBP_AshHotbarLabels").get_editor_property("Names")]
                print(f"{TAG} aktiv {aktiv}: {texte}")
                soll(all(t == "" for i, t in enumerate(texte) if i != aktiv), f"aktiv {aktiv}: alle anderen Namen leer")
                soll(bool(texte[aktiv]) == soll_text, f"aktiv {aktiv}: Name {'da' if soll_text else 'leer (leerer Platz)'}")
            return f

        STEPS = [(4.0, l_fuellen), (5.0, l_waehle(0)), (6.5, l_lies(0, True)), (6.7, lambda: unreal.SystemLibrary.execute_console_command(welten()[0], "Shot showui")), (7.0, l_waehle(1)), (8.5, l_lies(1, False)), (9.0, None)]
    elif TEIL == "kisten":   # 28.10. S7even: je Stufe eine Kiste mit allen Teilen, höhere Stückzahlen (place_bau_kisten.py)
        def s_kisten():
            w = welten()[0]
            for kenn, stufe in (("Bau_Stroh", "Prim"), ("Bau_Holz", "Holz"), ("Bau_Stein", "Stein")):
                k = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "Ash_Test_Kiste_" + kenn), None)
                if not k:
                    soll(False, f"Kiste {kenn} fehlt im Play"); continue
                cc = next(c for c in k.get_components_by_class(unreal.ActorComponent) if c.get_name() == "ContainerComponent")
                drin = {}
                for it in cc.get_editor_property("Items"):
                    t_ = it.export_text()
                    m = re.search(r'RowName="([^"]+)"', t_)
                    n = re.search(r"Amount_[^=]*=(\d+)", t_)
                    if m and n and int(n.group(1)) > 0:
                        drin[m.group(1)] = drin.get(m.group(1), 0) + int(n.group(1))
                soll_ = {gegenstand(f, s): (20 if FORMEN[f]["gruppe"] in ("boden", "waende", "dach") else 10) for f, s in teile() if s == stufe}
                fehlt = sorted(g for g in soll_ if drin.get(g) != soll_[g])
                soll(not fehlt, f"Kiste {kenn}: {len(drin)} Teile, {sum(drin.values())} Stück (erwartet {len(soll_)} / {sum(soll_.values())})"
                     + (f", falsch: {fehlt[:5]}" if fehlt else ""))
        def s_oeffnen():   # ESRPG füllt die Kiste erst beim ersten Öffnen (gemessen: nach 10 s Play noch leer)
            w = welten()[0]
            for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                if a.get_actor_label() in ("Ash_Test_Kiste_Bau_Stroh", "Ash_Test_Kiste_Bau_Holz", "Ash_Test_Kiste_Bau_Stein"):
                    a.call_method("TryInteract_BPI", (True, pc(w)))
        STEPS = [(4.0, s_oeffnen), (5.0, s_kisten), (5.5, None)]
    else:
        raise RuntimeError(f"{TAG}: unbekannter Teil {TEIL}")
    VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"]))
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2 if TEIL == "koop" else 1, "PlayNetMode": "PIE_ListenServer"})))

    def aufraeumen():
        if "schub" in st:
            unreal.unregister_slate_post_tick_callback(st.pop("schub"))
        cfg.call_method("SetSectionProperties", (*SEC, VORHER))
        for a in [a for a in eas.get_all_level_actors() if "AshPruefHaus" in [str(x) for x in a.tags]]:
            unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")

    def takt(dt):
        try:
            st["t"] += dt
            if st["i"] >= len(STEPS):
                if not les.is_in_play_in_editor():
                    unreal.unregister_slate_post_tick_callback(h)
                    aufraeumen()
                    print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({TEIL}, {len(fehler)} Fehler)")
                return
            t_, fn = STEPS[st["i"]]
            if st["t"] < t_:
                return
            st["i"] += 1
            fn() if fn else les.editor_request_end_play()
        except Exception as e:
            fehler.append(f"Ausnahme: {e}")
            print(f"{TAG} FEHLER Ausnahme: {e}")
            st["i"] = len(STEPS)
            les.editor_request_end_play()

    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(takt)
    print(f"{TAG} gestartet ({TEIL})")
