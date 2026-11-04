# Prüfung Kapitel Bauen (Plan docs/superpowers/plans/2026-10-27-bauteile-house-forge.md) gegen Tools/hausteile_plan.py.
# Urteil: ASH-HAUSTEILE PASSED / FAILED (<Teil>, n Fehler).
#   klassen  (ohne Play): je Form BP_AshBuild_<Teil> mit Eltern, Modell (House Forge), Replikation, SocketName, Andockpunkte (Lage, Tags),
#            SnapSettings je Ash-Dock, Baukollision/Stützpunkte laut KOLLISION/STUETZE
#   tabelle  (ohne Play): je Teil Gegenstand, Bauzeile (Klasse, Modell, Korrektur nicht neutral, Haltbarkeit, Pickup, Aufwerten), Rezept,
#            Liste, Aufwertkosten, Sperrliste, Berufe-Bauteil. Die Fenster-Gruppen (WBP_AshHUD.GroupOf) prüft nur Handtest Punkt 17: GroupOf braucht das Rezept als Struktur aus dem Spiel
# Aufruf: ue_remote.py "G:/Game/Tools/check_hausteile.py klassen|tabelle [form,form]" --project Ash --timeout 300   (Editor offen, kein Play)
# Play-Teile, je ein kurzer Lauf: bash Tools/run_check.sh "Tools/check_hausteile.py <Teil> [Stufe]" ASH-HAUSTEILE
#   aufwerten, rueckgabe (Aufheben und Zerstören aufgewerteter Teile), koop, koopbau (Wirt baut, Gast zeigt Modell und Korrektur), setzen, decke, zielen, einrasten, leiste, kisten,
#   kette Prim|Holz|Stein (Fundament, Wand, Decke, Dach, je Andockart ein Kleinteil, Abriss und Rückgabe), treppe Prim|Holz|Stein (Decke und Treppe nach unten, Zielen, Abriss), treppe2 Prim|Holz|Stein (keine Stütz-Kreise), tuer Prim|Holz|Stein [bogen] [koop] (Tür öffnet nach innen, Mausrad, Hammer), steinbank [leer] (Stein-Weideteile ab Holz 2, Kontrollbild des Fensters), formen Prim|Holz|Stein 1/2 (jede Form an ihrem Punkt, der Halter findet sie als Nachbarn), laden (Speichern und Laden mitten im Spiel), leistung Holz|Stein (Haus 3 × 3, zwei Geschosse)
import collections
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
            for n, (x, y, z, gier, *neig) in enumerate(punkte, 1):
                c = b.get(f"{dock}{n}")
                if c is None:
                    fehler.append(f"{form}: Andockpunkt {dock}{n} fehlt"); continue
                loc, rot = c.get_editor_property("relative_location"), c.get_editor_property("relative_rotation")
                if not nah((loc.x, loc.y, loc.z), (x, y, z)) or (abs(((rot.yaw - gier + 180) % 360) - 180) > 0.5 and not neig) or (neig and abs(rot.pitch - neig[0]) > 0.5):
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
            for i, (c, e, neigung, *_gier) in enumerate(LAUFRAMPE[form], 1):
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
                    or str(g_.get_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA)) != str(unreal.CollisionResponseType.ECR_BLOCK) \
                    or str(g_.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)) != str(unreal.CollisionResponseType.ECR_IGNORE):
                fehler.append(f"{form}: AshGriff nicht laut Plan")
            la = b.get("AshLaden")
            if la is None or not la.get_editor_property("replicates") or list(la.get_editor_property("Weg")) != [float(LADEN[form]["weg"])] or "Beweg0" not in [str(t) for t in sm.get_editor_property("component_tags")]:
                fehler.append(f"{form}: AshLaden nicht laut Plan")
        if form in NACHBARBOX:
            n_ = b.get("AshNachbarBox")
            (c, e) = NACHBARBOX[form]
            if n_ is None or not nah(tuple(n_.get_editor_property("relative_location").to_tuple()), c) or not nah(tuple(n_.get_editor_property("box_extent").to_tuple()), e) \
                    or str(n_.get_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY)) != str(unreal.CollisionResponseType.ECR_IGNORE):
                fehler.append(f"{form}: AshNachbarBox nicht laut Plan")
        for kn, (x, y, z, gier) in VERSCHIEBEN.get(form, {}).items():   # geerbte Bauteile: Tür-Angel, Fenster-Sockel, FloorSocket
            c = b.get(kn)
            if c is None or not nah(tuple(c.get_editor_property("relative_location").to_tuple()), (x, y, z)) or (gier is not None and abs(((c.get_editor_property("relative_rotation").yaw - gier + 180) % 360) - 180) > 0.5):
                fehler.append(f"{form}: {kn} nicht laut VERSCHIEBEN")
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
    # 02.11. Gegenlese: Stein-Rezepte kommen über den Beruf (Liste MasonBench), nicht über DT_CraftingLists; gestrichene Rezepte dürfen dort nicht stehen bleiben (setup_crafting.py)
    cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshProfessions").generated_class())
    beruf = dict(zip((str(n) for n in cdo.get_editor_property("RecipeNames")), (str(n) for n in cdo.get_editor_property("RecipeList1"))))
    fehler.extend(f"{n}: steht im Berufe-Bauteil, fehlt in DT_Blueprints" for n in beruf if n not in bp and "_Build_" in n)
    print(f"{TAG} Berufe-Bauteil: {len(beruf)} Rezepte, außerhalb der Bauteile ohne Tabellenzeile: {sorted(n for n in beruf if n not in bp and '_Build_' not in n)}")
    stufen = dict(zip((str(n) for n in cdo.get_editor_property("RecipeNames")), zip(cdo.get_editor_property("RecipeLevel"), (str(n) for n in cdo.get_editor_property("RecipeUnlock")))))
    fehler.extend(f"{n}: Berufe-Bauteil {stufen.get(n)} statt Holz 2, Beruf (Handtest 02.11. Punkt 3)" for n in ("Ash_Recipe_Zaun_Stein", "Ash_Recipe_ZaunTor_Stein", "Ash_Recipe_ZaunPfosten_Stein") if stufen.get(n) != (2, "Beruf"))
    fehler.extend(f"{rezept(f, s)}: Beruf-Liste {beruf.get(rezept(f, s))} statt MasonBench" for f, s in teile() if s == "Stein" and beruf.get(rezept(f, s)) != "MasonBench")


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
        soll(abs(float(a.get_editor_property("Durability")) - haltbarkeit(form, stufe)) < 0.5, f"{name_} ({wo}): Haltbarkeit {a.get_editor_property('Durability')} = {haltbarkeit(form, stufe)}")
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

        def kosten_weg():   # Plan Aufgabe 8: Inventar danach leer
            jetzt = inventar()
            rest = {k: jetzt.get(k, 0) - st["inv0"].get(k, 0) for k in bedarf}
            soll(not any(rest.values()), f"Aufwerten verbraucht genau die Kosten: übrig {rest}")
        STEPS = [(3.8, lambda: st.update(inv0=inventar())),
                 (4.0, lambda: geben(welten()[0], bedarf)),
                 (4.5, lambda: aufwerten_schritt(welten()[0], "prim_wand")),
                 (5.5, lambda: pruefe_stufe(welten()[0], "prim_wand", "wall", "Holz")),
                 (6.0, lambda: aufwerten_schritt(welten()[0], "prim_wand")),
                 (7.0, lambda: pruefe_stufe(welten()[0], "prim_wand", "wall", "Stein")),
                 (7.5, lambda: aufwerten_schritt(welten()[0], "prim_wand2")),
                 (8.5, lambda: pruefe_stufe(welten()[0], "prim_wand2", "wall", "Holz")),
                 (8.7, kosten_weg),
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
    elif TEIL in ("setzen", "decke", "zielen", "einrasten", "kette", "formen", "koopbau", "rueckgabe", "laden", "leistung", "treppe", "treppe2", "tuer", "andock", "kartenladen", "erkunden", "nachtest", "pfosten", "durchgang", "schneider"):   # Review Focus 3 (gemischte Stufen) und 5 (Abriss-Kette mit Ash-Andockpunkten); Bauen über FinishBuild wie das Spiel
        def grund(stufe="Holz"):   # Fundament auf freier, ebener Stelle nahe dem Prüfpunkt im Hof Bauen: die Karte ändert sich, ein fester Ort wäre bald bebaut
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
                if loc and eben(x, y, loc.z) and vorschau("foundation", stufe, unreal.Transform(location=loc)):
                    st["fund_ort"] = loc
                    print(f"{TAG} freie Stelle {round(x)}, {round(y)}, {round(loc.z)}")
                    bauen("foundation", stufe, unreal.Transform(location=loc), None)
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
        def vorschau(form, stufe, tf, ziel=None):   # echte Bau-Vorschau an den Punkt, CheckBuildStatus wie im Spiel (Tür und Fenster fragen das Ziel: Rahmen, noch frei?)
            b_ = bau(welten()[0])
            b_.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, stufe)),))
            v = b_.get_editor_property("BuildingObject")
            v.set_actor_location_and_rotation(tf.translation, tf.rotation.rotator(), False, True)
            ok = bool(v.call_method("CheckBuildStatus", (ziel,)))
            if not ok:   # warum gesperrt: Stütze fehlt oder etwas liegt im Prüffeld
                im_feld = sorted({a.get_name() for c in v.get_components_by_class(unreal.PrimitiveComponent) if "BuildCollision" in c.get_name() or "BuildCollision" in [str(t) for t in c.component_tags] for a in c.get_overlapping_actors() if a != v})
                print(f"{TAG} {form} {stufe} gesperrt: Stütze {v.call_method('CheckSupport')}, im Prüffeld {im_feld}")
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
                st["trd_tf"] = tf
                bauen("ceiling", "Holz", tf, tr)

        def d_fund_weg():   # 02.11. Gegenlese: Die Treppe liegt nicht im Hängepunkt ihrer Decke, sonst hielten sich beide nach dem Abriss gegenseitig
            soll(naechstes("ceiling", st["trd_tf"].translation, 5.0) is not None, "Decke auf der stehenden Treppe steht")
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (naechstes("foundation", st["fund_ort"]),))), "TryDestruct Fundament unter der Treppe")

        def d_fund_weg2():
            soll(naechstes("stairs", st["tr_tf"].translation, 5.0) is None, "stehende Treppe fällt mit dem Fundament")
            soll(naechstes("ceiling", st["trd_tf"].translation, 5.0) is None, "Decke fällt mit der Treppe")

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
            soll(vorschau("pillar01", "Holz", punkte(st["fund"], "AshPillarSocket")[0]), "Kontrolle: pillar01 auf der Ecke ohne Geländer setzbar")
            bauen("railings", "Holz", nach(st["fund"], "WallSocket", 0, 150), st["fund"])
            bauen("railings", "Holz", nach(st["fund"], "WallSocket", 0, -150), st["fund"])
            st["wand_tf"] = nach(st["fund"], "WallSocket", 150, 0)
            bauen("wall", "Holz", st["wand_tf"], st["fund"])

        def e_pfeiler():
            for form in ("pillar01",):
                for i, tf in enumerate(punkte(st["fund"], "AshPillarSocket")):
                    soll(vorschau(form, "Holz", tf), f"{form} auf Fundament-Ecke {i + 1} neben Geländer setzbar")
            st["pf_tf"] = nach(st["fund"], "AshPillarSocket", -150, -150)   # weit weg von Wand und Dach
            bauen("pillar01", "Holz", st["pf_tf"], st["fund"])

        def e_dach():
            st["wand"] = naechstes("wall", st["wand_tf"].translation, 5.0)
            soll(naechstes("pillar01", st["pf_tf"].translation, 5.0) is not None, "Pfeiler steht neben dem Geländer")
            soll(not vorschau("pillar01", "Holz", st["pf_tf"]), "zweiter Pfeiler auf derselben Ecke gesperrt")
            soll(vorschau("railings", "Holz", nach(st["fund"], "WallSocket", -150, 0)), "Geländer neben dem stehenden Pfeiler setzbar")
            st["dach_tf"] = punkte(st["wand"], "RoofSocket")[0]
            bauen("roof", "Holz", st["dach_tf"], st["wand"])

        def e_schraege():
            d = st["dach"] = naechstes("roof", st["dach_tf"].translation, 5.0)
            soll(d is not None, "Dach auf der Wand steht")
            for form in ("pillar01",):   # 01.11. Durchsicht: Prüffeld der Säule endet unter der Traufe des Holz-Dachs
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
            soll(k.get_overlay_material().get_base_material().get_editor_property("translucency_pass") == unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF, "Schicht liegt vor den Haaren (Before DOF, S7even 02.11.)")
            unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")

        if TEIL == "einrasten":
            STEPS = [(4.0, grund), (5.0, e_gelaender), (6.0, e_pfeiler), (7.0, e_dach), (8.0, e_schraege), (8.5, e_blick), (10.0, e_bild), (10.5, e_ende_oben), (13.5, e_weg),
                     (13.7, n_wand), (14.7, n_dach), (15.7, n_nachbar), (16.7, n_pruef), (17.2, None)]

        if TEIL == "decke":
            STEPS = [(4.0, grund), (5.0, d_wand), (6.0, d_decke0), (7.0, d_balkon1), (8.0, d_balkon2), (9.0, d_balkon3), (9.5, d_abriss),
                     (12.0, d_weg), (12.5, d_pfeiler), (13.5, d_pfeiler_decke), (14.5, d_pf_weg), (16.0, d_pf_pruef),
                     (16.2, d_treppe), (17.2, d_treppe_decke), (18.0, d_fund_weg), (20.5, d_fund_weg2), (21.0, None)]

        # 02.11. Gegenlese: setzen, decke und einrasten bauen fast nur Holz. Teil „kette <Stufe>“ (Plan Aufgabe 8 Schritt 1): Fundament, Wand, Decke, Dach und je Andockart ein Kleinteil dieser Stufe,
        # zuerst echte Vorschau (CheckBuildStatus), dann FinishBuild; am Ende Abriss am Fundament: alles weg, alle Zutaten zurück
        S = sys.argv[2] if len(sys.argv) > 2 else "Holz"

        def dockpunkt(a, dock):   # SocketTransforms oder Bauteil dieses Namens (WindowSocket, DoorSocket)
            return (punkte(a, dock) or [next(c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == dock or dock in [str(t) for t in c.component_tags]).get_world_transform()])[0]

        def k_setze(name_, form, tf, ziel, stufe=None):
            stufe = stufe or S
            soll(vorschau(form, stufe, tf, ziel), f"{name_} ({form} {stufe}): Vorschau setzbar")
            bauen(form, stufe, tf, ziel)
            st.setdefault("k", {})[name_] = (form, stufe, tf)

        def k_steht(name_):
            form, stufe, tf = st["k"][name_]
            a = naechstes(form, tf.translation, 5.0)
            soll(a is not None and mesh(a) == MESH[form][stufe], f"{name_} ({form} {stufe}) steht, Modell {mesh(a) if a else None}")
            return a

        def k_klein(dock, halter, name_):   # je Andockart die erste Form dieser Stufe, falls es eine gibt
            form = next((f for f, fo in FORMEN.items() if fo["dock"] == dock and S in MESH[f]), None)
            if form:
                k_setze(name_, form, dockpunkt(halter, dock), halter)
            else:
                print(f"{TAG} {name_}: keine Form in Stufe {S}")

        def k1():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            soll(f is not None and mesh(f) == MESH["foundation"][S], f"Fundament {S} steht")
            k_setze("Wand", "wall", nach(f, "WallSocket", 150, 0), f)

        def k2():
            w_ = st["wand"] = k_steht("Wand")
            k_setze("Decke", "ceiling", nach(w_, "CeilingSocket", -150, 0), w_)
            k_setze("Dach", "roof", punkte(w_, "RoofSocket")[0], w_)

        def k3():
            f, w_ = st["fund"], st["wand"]
            d = st["dach"] = k_steht("Dach")
            k_steht("Decke")
            k_setze("Pfeiler", "pillar01", nach(f, "AshPillarSocket", -150, -150), f)
            k_setze("Treppe", "stairs", nach(f, "AshStairsSocket", 0, -300), f)   # die freie Seite
            k_setze("Türrahmen", "doorway", nach(f, "WallSocket", -150, 0), f)
            k_setze("Fensterwand", "wallwindow", nach(f, "WallSocket", 0, 150), f)
            k_klein("AshBorderSocket", f, "Randleiste")
            ecken = punkte(d, "AshRoofCornerSocket")   # vor den Dachenden: die liegen am selben Rand
            soll(vorschau("roofcornerout", S, ecken[1], d), "Dachecke außen: Vorschau setzbar")
            k_setze("Dachecke innen", "roofcornerin", ecken[0], d)
            k_klein("AshRoofEndRSocket", d, "Dachende rechts")
            ueber = [t for t in punkte(w_, "AshRoofOverhangSocket") if vorschau("roofoverhang", S, t, w_)]   # Handtest-Reihenfolge: nach dem Dachende, Decke steht schon
            soll(bool(ueber), f"Überstand: {len(ueber)} von 2 Seiten der Wand setzbar")
            if ueber:
                k_setze("Überstand", "roofoverhang", ueber[0], w_)
            if S == "Holz":   # Plan: gemischte Stufen
                k_setze("Stein-Decke auf Holz-Wand", "ceiling", nach(w_, "CeilingSocket", 150, 0), w_, "Stein")

        def k4():
            pf, tr, tu, fe = k_steht("Pfeiler"), k_steht("Treppe"), k_steht("Türrahmen"), k_steht("Fensterwand")
            k_klein("AshStairsRailingSocket", tr, "Treppengeländer")
            k_setze("Tür", "door", dockpunkt(tu, "DoorSocket"), tu)
            if S == "Holz":
                k_setze("Laden", "windowl", dockpunkt(fe, "AshShutterLSocket"), fe)
            else:
                k_setze("Fenster", "window", dockpunkt(fe, "WindowSocket"), fe)

        def k5():
            for n in st["k"]:
                k_steht(n)
            st["inv"] = inventar()
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (st["fund"],))), f"TryDestruct Fundament {S}")

        def k6():
            soll(naechstes("foundation", st["fund_ort"]) is None, "Fundament weg")
            for n, (form, stufe, tf) in st["k"].items():
                a = naechstes(form, tf.translation, 5.0)
                soll(a is None, f"{n} fällt mit dem Fundament")
                if a:
                    print(f"{TAG} {n} steht noch: Stütze {a.call_method('CheckSupport')}, Überlappung {[x.get_name() for x in a.get_overlapping_actors()]}, Halter {a.get_attach_parent_actor().get_name() if a.get_attach_parent_actor() else None}")
            zuwachs(st["inv"], summe(kosten("foundation", S), *[kosten(form, stufe) for form, stufe, _ in st["k"].values()]), f"Abriss der ganzen Kette {S}")

        if TEIL == "kette":
            if S not in STUFEN:
                raise RuntimeError(f"{TAG}: Stufe {S}?")
            STEPS = [(4.0, lambda: grund(S)), (5.0, k1), (6.0, k2), (7.0, k3), (8.0, k4), (9.0, k5), (12.5, k6), (13.0, None)]

        # Teil „formen <Stufe> <n/m>“ (Gegenlese 02.11.): jede Form dieser Stufe einmal an ihrem Andockpunkt: Vorschau setzbar, FinishBuild, Modell. Der Halter muss sie als Nachbarn finden (GetSnappedObjects),
        # sonst prüft ESRPG sie beim Abriss nicht neu und sie bleibt schwebend stehen (gefunden am Stroh-Überstand)
        F_HALTER = {"stairsrailings": "stairs", "stairsrailingshalf": "stairshalf", "stairsrailingshalfv2": "stairshalf", "stairsrailingsdouble": "stairsdouble", "stairsrailingsdoublev2": "stairsdouble", "stairsrailingslong": "stairslong",
                    "door": "doorway", "doorarc": "doorwayarc", "window": "wallwindow", "windowl": "wallwindow", "windowr": "wallwindowlarge", "windowlarc": "wallwindowarc", "windowrarc": "wallwindowarc"}

        def f_grund():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            st["f2_ort"] = st["fund_ort"] + unreal.Vector(0, 600, 0)
            bauen("foundation", S, unreal.Transform(location=st["f2_ort"]), None)
            bauen("wall", S, nach(f, "WallSocket", 150, 0), f)
            bauen("pillar01", S, nach(f, "AshPillarSocket", -150, -150), f)

        def f_grund2():
            f = st["fund"]
            st["f2"] = naechstes("foundation", st["f2_ort"])
            st["wand"] = naechstes("wall", nach(f, "WallSocket", 150, 0).translation, 5.0)
            st["pf"] = naechstes("pillar01", nach(f, "AshPillarSocket", -150, -150).translation, 5.0)
            bauen("roof", S, punkte(st["wand"], "RoofSocket")[0], st["wand"])
            bauen("wall", S, nach(st["f2"], "WallSocket", -150, 0), st["f2"])

        def f_grund3():
            st["dach"] = naechstes("roof", punkte(st["wand"], "RoofSocket")[0].translation, 5.0)
            st["wand2"] = naechstes("wall", nach(st["f2"], "WallSocket", -150, 0).translation, 5.0)

        def f_platz(form):   # (Lage, Halter). Wände, Treppen, Rampen auf dem zweiten Fundament, das nach jeder Form wieder frei ist
            dock, f2 = FORMEN[form]["dock"], st["f2"]
            if dock == "WallSocket":
                return nach(f2, dock, 150, 0), f2
            if dock in ("AshStairsSocket", "AshStairsHalfSocket"):
                return nach(f2, dock, 0, -300), f2
            if dock == "AshPillarSocket":
                return nach(f2, dock, 150, 150), f2
            if dock.startswith("AshBalken"):   # 03.11.: Balken waagrecht am Pfeilerkopf
                return dockpunkt(st["pf"], dock), st["pf"]
            if dock in ("RampSocket", "AshRampHalfSocket"):   # die Seite ohne Wand
                return max(punkte(f2, dock), key=lambda t: t.translation.x), f2
            if dock in ("StairsSocket", "AshBorderSocket", "TriangleFoundationSocket"):
                return dockpunkt(f2, dock), f2
            if dock in ("AshRoofEndLSocket", "AshRoofEndRSocket", "AshRoofCornerSocket"):
                return dockpunkt(st["dach"], dock), st["dach"]
            if dock == "AshRoofOverhangSocket":
                return dockpunkt(st["wand"], dock), st["wand"]
            if dock in ("RoofSocket", "CeilingSocket", "TriangleCeilingSocket"):
                return dockpunkt(st["wand2"], dock), st["wand2"]
            raise RuntimeError(f"{form}: Andockart {dock}?")

        def f_halter(form):   # Kleinteil an einem eigenen Halter: den zuerst setzen
            def f():
                h_ = F_HALTER.get(form)
                if h_:
                    st["j_h"] = (h_,) + f_platz(h_)
                    bauen(h_, S, st["j_h"][1], st["j_h"][2])
            return f

        def f_setzen(form):
            def f():
                h_ = F_HALTER.get(form)
                if h_:
                    z = naechstes(h_, st["j_h"][1].translation, 5.0)
                    tf = dockpunkt(z, FORMEN[form]["dock"])
                else:
                    tf, z = f_platz(form)
                soll(vorschau(form, S, tf, z), f"{form} {S}: Vorschau setzbar")
                bauen(form, S, tf, z)
                st["j"] = (tf, z)
            return f

        def f_pruef(form):
            def f():
                tf, z = st["j"]
                a = naechstes(form, tf.translation, 5.0)
                soll(a is not None and mesh(a) == MESH[form][S], f"{form} {S}: steht, Modell {mesh(a) if a else None}")
                if a and z and FORMEN[form]["eltern"] != "Floor":
                    gefunden = [x.get_name() for x in z.call_method("GetSnappedObjects")]
                    soll(a.get_name() in gefunden, f"{form} {S}: Halter findet es als Nachbarn")
                if a:   # weg damit: das nächste Teil braucht denselben Platz; am eigenen Halter fällt es mit
                    h_ = F_HALTER.get(form)
                    bau(welten()[0]).call_method("TryDestruct", (z if h_ else a,))
            return f

        # Teil „andock <Stufe>“ (Handtest 03.11., Punkte 2, 4, 7, 15, 16): die neuen Andockpunkte. Dreiecksdach dreht am Dach mit dem Mausrad,
        # Treppe auf Treppe (fällt mit der unteren), Überstand an beiden Traufen der Dachecke, Wand unter einer Wand gehalten, Rampe oben auf Wand, Rampe und Decke
        def a_halt(form, tf):   # nur die Stütze: an Wand-Unterkante und Decke liegt der Prüfbereich an Nachbarteilen, das prüft der Handtest
            b_ = bau(welten()[0])
            b_.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, S)),))
            v = b_.get_editor_property("BuildingObject")
            v.set_actor_location_and_rotation(tf.translation, tf.rotation.rotator(), False, True)
            ok = bool(v.call_method("CheckSupport"))
            b_.call_method("CancelBuild")
            return ok

        def a_aussen(pts, mitte):   # der Punkt, der waagrecht am weitesten von mitte weg liegt
            return max(pts, key=lambda t: (t.translation.x - mitte.x) ** 2 + (t.translation.y - mitte.y) ** 2)

        def a_start(form):   # Vorschau einen Schritt vor dem Lesen starten: Stroh- und Stein-Modelle lädt ESRPG erst nach
            def f():
                b_ = bau(welten()[0])
                b_.call_method("CancelBuild")
                if (form, S) not in teile():
                    return
                b_.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, S)),))
            return f

        def a1b():
            b_ = bau(welten()[0])
            v = b_.get_editor_property("BuildingObject")
            soll(v is not None, f"Vorschau {bauzeile('rooftri', S)}")
            if v:
                hit = dockpunkt(st["dach"], "RoofSocket").translation
                gier = {round(v.call_method("GetSnapTransform", (st["dach"], rad, hit, False, True)).rotation.rotator().yaw / 90.0) % 4 for rad in (0.0, 10.0, 20.0, 30.0)}
                soll(len(gier) == 4, f"Dreiecksdach am Dach: Mausrad gibt {len(gier)} von 4 Richtungen")
            b_.call_method("CancelBuild")
            st["a_tr"] = nach(st["f2"], "AshStairsSocket", 0, -300)
            bauen("stairs", S, st["a_tr"], st["f2"])
            bauen("roofcornerout", S, dockpunkt(st["dach"], "AshRoofCornerSocket"), st["dach"])
            st["a_d"] = a_aussen(punkte(st["wand2"], "CeilingSocket"), st["f2"].get_actor_location())   # außen: über dem Fundament steht die Treppe
            bauen("ceiling", S, st["a_d"], st["wand2"])
            st["a_wo"] = max(punkte(st["wand2"], "WallSocket"), key=lambda t: t.translation.z)
            bauen("wall", S, st["a_wo"], st["wand2"])

        def a2():
            s1 = st["a_s1"] = naechstes("stairs", st["a_tr"].translation, 5.0)
            soll(s1 is not None, "Treppe steht")
            if s1:
                st["a_oben"] = max(punkte(s1, "AshStairsSocket"), key=lambda t: t.translation.z)
                soll(vorschau("stairs", S, st["a_oben"], s1), "Treppe auf Treppe: Vorschau setzbar")
                bauen("stairs", S, st["a_oben"], s1)
            ecke = naechstes("roofcornerout", dockpunkt(st["dach"], "AshRoofCornerSocket").translation, 5.0)
            soll(ecke is not None, "Dachecke steht")
            if ecke:
                for q in punkte(ecke, "AshRoofOverhangSocket"):
                    soll(vorschau("roofoverhang", S, q, ecke), f"Überstand an der Dachecke, Gier {q.rotation.rotator().yaw:.0f}: Vorschau setzbar")
            wo = st["a_w"] = naechstes("wall", st["a_wo"].translation, 5.0)
            soll(wo is not None, "Wand auf Wand steht")
            if wo:
                soll(a_halt("wall", min(punkte(wo, "WallSocket"), key=lambda t: t.translation.z)), "Wand unter der Wand: gehalten")
                st["a_r"] = a_aussen(punkte(wo, "RampSocket"), st["f2"].get_actor_location())
                soll(vorschau("ramp", S, st["a_r"], wo), "Rampe oben an der Wand: Vorschau setzbar")
                bauen("ramp", S, st["a_r"], wo)

        def a3():
            s2 = naechstes("stairs", st["a_oben"].translation, 5.0) if st.get("a_oben") else None
            soll(s2 is not None and s2.get_name() in [x.get_name() for x in st["a_s1"].call_method("GetSnappedObjects")], "Treppe auf Treppe: steht, untere findet sie als Nachbarn")
            if st.get("a_s1"):
                bau(welten()[0]).call_method("TryDestruct", (st["a_s1"],))
            r1 = naechstes("ramp", st["a_r"].translation, 5.0) if st.get("a_r") else None
            soll(r1 is not None, "Rampe an der Wand steht")
            if r1:
                soll(vorschau("ramp", S, punkte(r1, "RampSocket")[0], r1), "Rampe auf Rampe: Vorschau setzbar")
            d_ = naechstes("ceiling", st["a_d"].translation, 5.0)
            soll(d_ is not None, "Decke steht")
            if d_:
                soll(a_halt("ramp", a_aussen(punkte(d_, "RampSocket"), st["wand2"].get_actor_location())), "Rampe an der Decke: gehalten")

        def a4():
            soll(naechstes("stairs", st["a_oben"].translation, 5.0) is None if st.get("a_oben") else True, "obere Treppe fällt mit der unteren")

        # Teil „erkunden“ (03.11. Nachtest, nur Ausgabe, kein Urteil): Andockpunkte in Teil-Koordinaten und Gründe gesperrter Vorschauen
        def e_lokal(a, dock):
            return [[round(x) for x in a.get_actor_transform().inverse_transform_location(t.translation).to_tuple()] + [round((t.rotation.rotator().yaw - a.get_actor_rotation().yaw + 540) % 360 - 180)] for t in punkte(a, dock)]

        def e1():
            f, w = st["fund"], st["wand"]
            for name_, a, docks in (("Fundament", f, ("WallSocket", "RampSocket", "AshStairsSocket", "FloorSocket")), ("Wand", w, ("WallSocket", "RoofSocket", "CeilingSocket", "RampSocket"))):
                for d in docks:
                    print(f"{TAG} PUNKTE {name_} {d} {e_lokal(a, d)}")
            st["e_d"] = a_aussen(punkte(st["wand2"], "CeilingSocket"), st["f2"].get_actor_location())
            bauen("ceiling", S, st["e_d"], st["wand2"])

        def e2():
            d_ = naechstes("ceiling", st["e_d"].translation, 5.0)
            for dk in ("RoofSocket", "TopRoofSocket", "RampSocket", "WallSocket", "FloorSocket"):
                print(f"{TAG} PUNKTE Decke {dk} {e_lokal(d_, dk)}")
            unten = min(punkte(st["wand"], "WallSocket"), key=lambda t: t.translation.z)
            print(f"{TAG} PROBE Wand unter Wand", vorschau("wall", S, unten, st["wand"]))
            for form in ("ramp", "ramphalf"):
                print(f"{TAG} PROBE {form} am Fundament", vorschau(form, S, a_aussen(punkte(st["fund"], "RampSocket"), st["fund"].get_actor_location()), st["fund"]))
                print(f"{TAG} PROBE {form} an der Decke", vorschau(form, S, a_aussen(punkte(d_, "RampSocket"), st["wand2"].get_actor_location()), d_))
                print(f"{TAG} PROBE {form} an der Wand", vorschau(form, S, a_aussen(punkte(st["wand2"], "RampSocket"), st["f2"].get_actor_location()), st["wand2"]))

        def e3():   # dreht ESRPG die Rampe mit dem Mausrad?
            b_ = bau(welten()[0])
            b_.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile("ramp", S)),))

        def e4():
            v = bau(welten()[0]).get_editor_property("BuildingObject")
            f = st["fund"]
            hit = punkte(f, "RampSocket")[0].translation
            print(f"{TAG} PROBE Rampe Mausrad am Fundament", [round(v.call_method("GetSnapTransform", (f, rad, hit, False, True)).rotation.rotator().yaw) for rad in (0.0, 10.0, 20.0, 30.0)])
            bau(welten()[0]).call_method("CancelBuild")

        # Teil „nachtest <Stufe>“ (03.11. Nachtest S7even, Punkte 4, 7, 15, 16): jedes Teil wirklich setzen (Vorschau mit Platz und Halt, FinishBuild, steht)
        def n_setzen(name_, form, tf, ziel):
            if (form, S) not in teile():
                return None
            soll(vorschau(form, S, tf, ziel), f"{name_} ({form} {S}): Vorschau grün")
            bauen(form, S, tf, ziel)
            st.setdefault("n", {})[name_] = (form, tf)

        def n_steht(name_):
            if name_ not in st.get("n", {}):
                return None
            form, tf = st["n"][name_]
            a = naechstes(form, tf.translation, 5.0)
            soll(a is not None, f"{name_} ({form}) steht")
            return a

        def n_rad(name_, form, ziel, hit):   # Mausrad dreht in 90-Grad-Schritten (GetSnapTransform mit dem Radwert, wie u_rad)
            if (form, S) not in teile():
                return
            b_ = bau(welten()[0])
            v = b_.get_editor_property("BuildingObject")
            gier = {round(v.call_method("GetSnapTransform", (ziel, rad, hit, False, True)).rotation.rotator().yaw / 90.0) % 4 for rad in (0.0, 10.0, 20.0, 30.0)} if v else set()
            soll(len(gier) == 4, f"{name_}: Mausrad gibt {len(gier)} von 4 Richtungen")
            b_.call_method("CancelBuild")

        def n1():
            w2 = st["wand2"]
            seite = max((t for t in punkte(st["wand"], "WallSocket") if abs(t.translation.z - st["wand"].get_actor_location().z) < 10.0),
                        key=lambda t: (t.translation - st["dach"].get_actor_location()).length())   # Punkt 15: Wand an Wand seitlich
            n_setzen("Wand seitlich", "wall", seite, st["wand"])
            unten = min(punkte(st["wand"], "WallSocket"), key=lambda t: t.translation.z)
            soll(not vorschau("wall", S, unten, st["wand"]), "Wand unter einer Wand auf dem Fundament bleibt gesperrt (nicht ins Fundament)")
            n_setzen("Dachecke an der Wand", "roofcornerout", punkte(w2, "AshRoofCornerSocket")[0], w2)   # Punkt 4
            st["f3_ort"] = st["fund_ort"] + unreal.Vector(0, -900, 0)   # Punkt 16: Rampen an einem freien Fundament
            bauen("foundation", S, unreal.Transform(location=st["f3_ort"]), None)
            st["n_p2"] = nach(st["fund"], "AshPillarSocket", -150, 150)   # Punkt 7: zweiter Pfeiler für die Balken
            bauen("pillar01", S, st["n_p2"], st["fund"])

        def n_punkt(a, dock, richtung=None, oben=None):   # Andockpunkt von a: waagrecht in Weltrichtung (x, y) bzw. am oberen (True) oder unteren (False) Ende
            c = a.get_actor_location()
            pts = punkte(a, dock)
            if richtung:
                return max(pts, key=lambda t: (t.translation.x - c.x) * richtung[0] + (t.translation.y - c.y) * richtung[1] - abs(t.rotation.rotator().pitch + 90) * 10)
            return (max if oben else min)(pts, key=lambda t: t.translation.z)

        def n_lage(name_, laenge, waagrecht):   # steht der Balken richtig: Ende = Fuß + Länge in der Richtung
            if name_ not in st.get("n", {}):
                return
            a = n_steht(name_)
            if not a:
                return
            ende = a.get_actor_transform().transform_location(unreal.Vector(0.0, 0.0, float(laenge)))
            d = ende - a.get_actor_location()
            ok = (abs(d.z) < 3.0 and abs((d.x ** 2 + d.y ** 2) ** 0.5 - laenge) < 3.0) if waagrecht else (abs(d.z - laenge) < 3.0)
            soll(ok, f"{name_}: {'waagrecht' if waagrecht else 'senkrecht'}, Ende {[round(x) for x in d.to_tuple()]} vom Fuß")

        def nb():   # Balken: waagrecht am Pfeilerkopf nach außen, senkrecht oben, unter dem Pfeiler ins Gelände
            p2 = naechstes("pillar01", st["n_p2"].translation, 5.0)
            soll(p2 is not None, "zweiter Pfeiler steht")
            if p2:
                n_setzen("Balken waagrecht am Pfeilerkopf", "beam2", n_punkt(p2, "AshBalken2Socket", (-1, 0)), p2)
                n_setzen("Balken senkrecht auf dem Pfeiler", "beam2", n_punkt(p2, "AshBalken2Socket", oben=True), p2)
                n_setzen("Balken unter dem Pfeiler", "beam1", n_punkt(p2, "AshBalken1Socket", oben=False), p2)
                n_setzen("Pfeiler waagrecht am Pfeilerkopf", "pillar01", n_punkt(p2, "AshPillarSocket", (0, 1)), p2)
            ws = n_steht("Wand seitlich")   # Punkt 15 (S7even A): Wand unter einer frei stehenden Wand, darf ins Gelände ragen
            if ws:
                n_setzen("Wand unter der Wand", "wall", min(punkte(ws, "WallSocket"), key=lambda t: t.translation.z), ws)

        def nb2():
            b1 = n_steht("Balken waagrecht am Pfeilerkopf")
            if b1:
                n_setzen("Balken am Balkenende", "beam1", punkte(b1, "AshBalken1Socket")[0], b1)
            n_lage("Balken waagrecht am Pfeilerkopf", 200, True)
            n_lage("Balken senkrecht auf dem Pfeiler", 200, False)
            n_lage("Balken unter dem Pfeiler", 100, False)
            n_lage("Pfeiler waagrecht am Pfeilerkopf", 300, True)

        def n_mitte(a, d):   # Punkt auf der Fläche: waagrecht in der Mitte, oberhalb
            c = a.get_actor_location()
            return next(t for t in punkte(a, d) if abs(t.translation.x - c.x) < 5.0 and abs(t.translation.y - c.y) < 5.0 and t.translation.z > c.z)

        def n2():
            f3 = st["f3"] = naechstes("foundation", st["f3_ort"])
            soll(f3 is not None, "drittes Fundament steht")
            if not f3:
                return
            c = f3.get_actor_location()
            kante = lambda d, y: next(t for t in punkte(f3, d) if abs(t.translation.y - c.y - y) < 5.0 and abs(t.translation.x - c.x) < 5.0)
            # auf der Fläche nur Vorschau (eine gebaute Rampe dort sperrte Kanten-Rampen und Randwand), an den Kanten wirklich setzen
            soll(vorschau("ramphalf", S, n_mitte(f3, "AshRampHalfSocket"), f3), "halbe Rampe auf dem Fundament: Vorschau grün")
            soll(vorschau("ramp", S, n_mitte(f3, "RampSocket"), f3), "Rampe auf dem Fundament: Vorschau grün")
            n_setzen("Rampe am Fundament", "ramp", kante("RampSocket", 300), f3)
            n_setzen("halbe Rampe am Fundament", "ramphalf", kante("AshRampHalfSocket", -300), f3)
            st["n_w3"] = nach(f3, "WallSocket", 150, 0)
            bauen("wall", S, st["n_w3"], f3)

        def n3():
            for n in list(st.get("n", {})):
                n_steht(n)
            w3 = naechstes("wall", st["n_w3"].translation, 5.0)
            st["n_d"] = a_aussen(punkte(w3, "CeilingSocket"), st["f3"].get_actor_location())
            bauen("ceiling", S, st["n_d"], w3)
            bau(welten()[0]).call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile("ramp", S)),))

        def n4():
            f3 = st["f3"]
            n_rad("Rampe auf dem Fundament", "ramp", f3, f3.get_actor_location() + unreal.Vector(0, 0, 90))
            d_ = naechstes("ceiling", st["n_d"].translation, 5.0)
            soll(d_ is not None, "Decke außen steht")
            if not d_:
                return
            soll(vorschau("ramp", S, n_mitte(d_, "RampSocket"), d_), "Rampe auf der Decke: Vorschau grün")
            aussen = a_aussen([t for t in punkte(d_, "AshRampHalfSocket") if t.translation.z < d_.get_actor_location().z], st["f3"].get_actor_location())
            soll(vorschau("ramphalf", S, aussen, d_), "halbe Rampe an der Deckenkante: Vorschau grün")
            ecke = dockpunkt(d_, "AshRoofCornerSocket")
            soll(vorschau("roofcornerout", S, ecke, d_), "Dachecke auf der Decke: Vorschau grün")
            bau(welten()[0]).call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile("roofcornerout", S)),))
            st["n_ecke_hit"] = (d_, ecke.translation)

        def n5():
            if "n_ecke_hit" in st:
                n_rad("Dachecke auf der Decke", "roofcornerout", *st["n_ecke_hit"])
            r = n_steht("Rampe am Fundament")   # Lauftest: vom Gelände die Rampe hinauf aufs dritte Fundament
            if not r:
                return
            w = welten()[0]
            pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
            fuss = r.get_actor_transform().transform_location(unreal.Vector(0.0, 260.0, 0.0))
            hit = unreal.SystemLibrary.line_trace_single(w, fuss + unreal.Vector(0, 0, 600), fuss - unreal.Vector(0, 0, 900), unreal.TraceTypeQuery.ECC_VISIBILITY, False, [pawn], unreal.DrawDebugTrace.NONE, True)
            boden_ = next((q for q in hit.to_tuple() if isinstance(q, unreal.Vector)), fuss)
            ziel = st["f3"].get_actor_location()
            st["lauf_dir"] = unreal.Vector(ziel.x - boden_.x, ziel.y - boden_.y, 0.0).normal()
            pawn.set_actor_location_and_rotation(boden_ + unreal.Vector(0, 0, 100), st["lauf_dir"].rotator(), False, True)
            st["oben"] = None

            def schub(dt):
                pawn.add_movement_input(st["lauf_dir"], 1.0, True)
                p_, f_ = pawn.get_actor_location(), st["f3"].get_actor_location()
                if ((p_.x - f_.x) ** 2 + (p_.y - f_.y) ** 2) ** 0.5 < 150.0 and p_.z > f_.z + 85.0 + 40.0:
                    st["oben"] = p_.z - f_.z - 85.0
            st["schub"] = unreal.register_slate_post_tick_callback(schub)

        def n6():
            if "schub" in st:
                unreal.unregister_slate_post_tick_callback(st.pop("schub"))
            soll(st.get("oben") is not None, f"Figur läuft die Rampe hinauf aufs Fundament ({st.get('oben') or 0:.0f} über der Oberkante)")

        # Teil „durchgang“ (03.11. nachts, S7even: „kann nicht mehr in die fertigen Häuser laufen“): Figur läuft mit Bewegungseingabe durch die Türöffnung,
        # je Fertighaus (Türrahmen-Modelle V2_Haus_*, Mitte und Richtung aus den Modellgrenzen) und ein selbst gebauter Türrahmen, aus beiden Richtungen
        def d_faelle():
            w = welten()[0]
            haus = sorted([a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)
                           if a.static_mesh_component.static_mesh and "Doorway" in a.static_mesh_component.static_mesh.get_name() and a.get_actor_label().startswith("V2_Haus_")],
                          key=lambda a: a.get_actor_label())
            faelle, gesehen = [], set()
            for a in haus:
                hausname = a.get_actor_label().rsplit("_", 1)[0]
                if hausname in gesehen or len(gesehen) >= 4:
                    continue
                gesehen.add(hausname)
                c, e = a.get_actor_bounds(False)
                n = unreal.Vector(1, 0, 0) if e.x < e.y else unreal.Vector(0, 1, 0)
                faelle += [(f"{hausname} ({a.get_actor_label()})", c, n * float(v)) for v in (1, -1)]
            return faelle

        def d1():
            st["d_f"] = d_faelle()
            soll(len(st["d_f"]) >= 6, f"Fertighaus-Türen: {len(st['d_f']) // 2}")
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            k_setze("Türrahmen", "doorway", nach(f, "WallSocket", 150, 0), f, "Holz")
            k_setze("Rampe vor der Tür", "ramp", nach(f, "RampSocket", 250, 0), f, "Holz")   # Fundamentkante 85 cm: ohne Rampe kommt niemand hinein

        def d2():
            r = k_steht("Türrahmen")
            if r:
                alt_ = r.get_actor_transform().transform_location(unreal.Vector(0, 0, -150))
                b_ = next(k for k in r.get_components_by_class(unreal.StaticMeshComponent) if k.get_name() == "StaticMesh")   # Öffnung = Mitte des Rahmenmodells, Boden = Unterkante
                o_, e_, _ = unreal.SystemLibrary.get_component_bounds(b_)
                c = unreal.Vector(o_.x, o_.y, o_.z - e_.z)
                n = r.get_actor_right_vector()
                print(f"{TAG} RAHMEN Modellmitte zur Actor-Lage {[round(x) for x in (c - alt_).to_tuple()]}, ±{[round(x) for x in e_.to_tuple()]}, quer {[round(x, 2) for x in n.to_tuple()]}")
                st["d_f"] += [("selbst gebauter Türrahmen", c, n * float(v)) for v in (1, -1)]

        def d_lauf(i):
            def f():
                w = welten()[0]
                pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
                if "schub" in st:
                    unreal.unregister_slate_post_tick_callback(st.pop("schub"))
                    name_, c, n = st["d_f"][i - 1]
                    p_ = pawn.get_actor_location() - c
                    weiter = p_.x * n.x + p_.y * n.y
                    soll(weiter > 60.0, f"{name_}, Richtung {[round(x) for x in n.to_tuple()]}: Figur läuft durch die Tür ({round(weiter)} cm hinter der Mitte)")
                    if weiter <= 60.0:   # was hält die Figur auf: Kapsel der Figur 120 cm weiter in Laufrichtung, Pawn-Profil
                        q = pawn.get_actor_location()
                        h = unreal.SystemLibrary.capsule_trace_single_by_profile(w, q, q + n * 120.0, 42.0, 96.0, "Pawn", False, [pawn], unreal.DrawDebugTrace.NONE, True)
                        t_ = h.to_tuple()
                        a_ = next((x for x in t_ if isinstance(x, unreal.Actor)), None)
                        k_ = next((x for x in t_ if isinstance(x, unreal.PrimitiveComponent)), None)
                        v_ = [x for x in t_ if isinstance(x, unreal.Vector)]
                        print(f"{TAG} WEG {name_}: " + " ".join(str([round(x) for x in (q - c).to_tuple()]) for q in st["weg"][::max(1, len(st["weg"]) // 12)]))
                        print(f"{TAG} SPERRT {name_}: {a_.get_class().get_name() if a_ else None} / {k_.get_name() if k_ else None}, Treffer {[round(x) for x in (v_[1] - c).to_tuple()] if len(v_) > 1 else None}, Figur {[round(x) for x in p_.to_tuple()]}")
                if i >= len(st.get("d_f", [])):
                    return
                name_, c, n = st["d_f"][i]
                vor = c - n * 230.0
                hit = unreal.SystemLibrary.line_trace_single(w, vor + unreal.Vector(0, 0, 60), vor - unreal.Vector(0, 0, 600), unreal.TraceTypeQuery.ECC_VISIBILITY, False, [pawn], unreal.DrawDebugTrace.NONE, True)
                boden_ = next((q for q in hit.to_tuple() if isinstance(q, unreal.Vector)), vor)
                pawn.set_actor_location_and_rotation(boden_ + unreal.Vector(0, 0, 100), n.rotator(), False, True)
                unreal.GameplayStatics.get_player_controller(w, 0).set_control_rotation(n.rotator())
                pawn.character_movement.stop_movement_immediately()   # Versetzen behält die Geschwindigkeit des vorigen Falls   # sonst läuft die Figur aus dem vorigen Fall einen Bogen
                if name_.startswith("selbst"):   # erster Treffer auf dem Weg zur Tür (Pawn-Profil, Figurkapsel)
                    q = boden_ + unreal.Vector(0, 0, 100)
                    for h in unreal.SystemLibrary.capsule_trace_multi_by_profile(w, q, q + n * 260.0, 42.0, 96.0, "Pawn", False, [pawn], unreal.DrawDebugTrace.NONE, True) or []:
                        t_ = h.to_tuple(); a_ = next((x for x in t_ if isinstance(x, unreal.Actor)), None); k_ = next((x for x in t_ if isinstance(x, unreal.PrimitiveComponent)), None)
                        v_ = [x for x in t_ if isinstance(x, unreal.Vector)]
                        print(f"{TAG} WEGTREFFER {name_} {[round(x) for x in n.to_tuple()]}: {a_.get_class().get_name() if a_ else None} / {k_.get_name() if k_ else None} bei {[round(x) for x in (v_[1] - c).to_tuple()] if len(v_) > 1 else None}")
                st["weg"] = []
                st["schub"] = unreal.register_slate_post_tick_callback(lambda dt: (pawn.add_movement_input(n, 1.0, True), st["weg"].append(pawn.get_actor_location())))
            return f

        def d_schneider():   # Erkundung Schneiderhaus: drei Starts (innen, oberste Stufe, Treppenfuß), Lage nach dem Laufen
            w = welten()[0]
            r = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.get_actor_label() == "V2_Haus_Schneiderhaus_002")
            c, e = r.get_actor_bounds(False)
            n = unreal.Vector(0, -1, 0)   # nach außen (Treppe liegt bei kleinerem y)
            st["d_f"] = [("innen nach außen", c + n * -230.0, n), ("oberste Stufe hinein", c + n * 70.0, n * -1.0), ("Treppenfuß hinauf", c + n * 330.0, n * -1.0)]
            st["d_c"] = c

        def d_lauf2(i):
            def f():
                w = welten()[0]
                pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
                if "schub" in st:
                    unreal.unregister_slate_post_tick_callback(st.pop("schub"))
                    name_, start, n = st["d_f"][i - 1]
                    p_ = pawn.get_actor_location() - st["d_c"]
                    print(f"{TAG} SCHNEIDER {name_}: Figur bei {[round(x) for x in p_.to_tuple()]} zur Türmitte (Start {[round(x) for x in (start - st['d_c']).to_tuple()]})")
                    vorher = pawn.get_actor_location()
                    erg = pawn.set_actor_location(vorher + n * 80.0, True, False)
                    h = erg[1] if isinstance(erg, tuple) else None
                    if h:
                        teile_ = unreal.GameplayStatics.break_hit_result(h)
                        akt_ = next((q for q in teile_ if isinstance(q, unreal.Actor)), None)
                        komp_ = next((q for q in teile_ if isinstance(q, unreal.PrimitiveComponent)), None)
                        imp_ = [q for q in teile_ if isinstance(q, unreal.Vector)]
                        print(f"{TAG} SCHNEIDER   sperrt: {akt_.get_actor_label() if akt_ else None} / {komp_.get_name() if komp_ else None}"
                              f" ({komp_.static_mesh.get_name() if komp_ and hasattr(komp_, 'static_mesh') and komp_.static_mesh else ''}), Treffer {[round(x) for x in (imp_[1] - st['d_c']).to_tuple()] if len(imp_) > 1 else None}")
                    pawn.set_actor_location(vorher, False, True)
                if i >= len(st["d_f"]):
                    return
                name_, start, n = st["d_f"][i]
                hit = unreal.SystemLibrary.line_trace_single(w, start + unreal.Vector(0, 0, 60), start - unreal.Vector(0, 0, 600), unreal.TraceTypeQuery.ECC_VISIBILITY, False, [pawn], unreal.DrawDebugTrace.NONE, True)
                boden_ = next((q for q in hit.to_tuple() if isinstance(q, unreal.Vector)), start)
                pawn.set_actor_location_and_rotation(boden_ + unreal.Vector(0, 0, 100), n.rotator(), False, True)
                st["schub"] = unreal.register_slate_post_tick_callback(lambda dt: pawn.add_movement_input(n, 1.0, True))
            return f

        if TEIL == "schneider":
            STEPS = [(4.0, d_schneider)] + [(4.5 + 3.0 * k, d_lauf2(k)) for k in range(4)] + [(4.5 + 3.0 * 4, None)]

        if TEIL == "durchgang":
            STEPS = [(4.0, lambda: grund("Holz")), (5.0, d1), (5.6, d2)] + [(6.0 + 3.0 * k, d_lauf(k)) for k in range(11)] + [(6.0 + 3.0 * 11, None)]

        # Teil „pfosten <Stufe>“ (03.11., S7even: „an jedem Ende und jeder Richtung prüfen, dass sie da sind und sich mit echtem Setzen treffen lassen“):
        # Pfeiler an der Fundament-Ecke; je Andockpunkt (oben, unten, vier Richtungen am Kopf) jedes Kind dieser Stufe als Vorschau mit Platz und Halt.
        # Dann je Balken einer waagrecht am Kopf, einer senkrecht oben, einer darunter: an deren Enden wieder jedes Kind.
        P_KINDER = [(FORMEN[f]["dock"], f) for f in ("pillar01", "beam1", "beam2") if (f, S) in teile()]
        P_LAENGE = {"pillar01": 300, "beam1": 100, "beam2": 200}

        def p_art(a, t):   # Lage eines Andockpunkts in Teil-Koordinaten: oben / unten / Kopf bzw. Fuß waagrecht nach x, y
            l = a.get_actor_transform().inverse_transform_location(t.translation)
            if abs(t.rotation.rotator().pitch) > 45.0:
                return ("Fuß " if l.z < 60 else "Kopf ") + ("+x" if l.x > 2 else "-x" if l.x < -2 else "+y" if l.y > 2 else "-y")
            return "oben" if l.z > 0 else "unten"

        def p1():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            st["p_tf"] = nach(f, "AshPillarSocket", -150, 150)
            bauen("pillar01", S, st["p_tf"], f)

        def p2():
            pf = st["p"] = naechstes("pillar01", st["p_tf"].translation, 5.0)
            soll(pf is not None, "Pfeiler steht")
            if not pf:
                return
            for d, kind in P_KINDER:
                pts = punkte(pf, d)
                arten = sorted(p_art(pf, t) for t in pts)
                soll(arten == sorted(["oben", "unten"] + [f"Kopf {r}" for r in ("+x", "-x", "+y", "-y")]), f"Pfeiler {d}: Punkte {arten}")
                for t in pts:
                    soll(vorschau(kind, S, t, pf), f"Pfeiler {p_art(pf, t)}: {kind} grün")
            st["p_bau"] = {}
            balken = [f for _, f in P_KINDER if f != "pillar01"]
            for f, richtung in zip(balken, ("Kopf -x", "Kopf +y")):
                t = next(t for t in punkte(pf, FORMEN[f]["dock"]) if p_art(pf, t) == richtung)
                bauen(f, S, t, pf)
                st["p_bau"][f"{f} {richtung}"] = (f, t, True)
            bauen("wall", S, nach(st["fund"], "WallSocket", 150, 0), st["fund"])   # Wand am Rand gegenüber dem Pfeiler
            for f, art in (("beam1", "oben"), ("beam1", "unten")):
                t = next(t for t in punkte(pf, FORMEN[f]["dock"]) if p_art(pf, t) == art)
                bauen(f, S, t, pf)
                st["p_bau"][f"{f} {art}"] = (f, t, art.startswith("Fuß"))

        def p3():
            for name_, (f, t, waag) in st.get("p_bau", {}).items():
                a = naechstes(f, t.translation, 5.0)
                soll(a is not None, f"{name_} steht")
                if not a:
                    continue
                d = a.get_actor_transform().transform_location(unreal.Vector(0.0, 0.0, float(P_LAENGE[f]))) - a.get_actor_location()
                ok = (abs(d.z) < 3.0 and abs((d.x ** 2 + d.y ** 2) ** 0.5 - P_LAENGE[f]) < 3.0) if waag else abs(abs(d.z) - P_LAENGE[f]) < 3.0
                soll(ok, f"{name_}: Lage {[round(x) for x in d.to_tuple()]}")
                for dk, kind in P_KINDER:
                    pts = punkte(a, dk)
                    soll(len(pts) == 2, f"{name_} {dk}: {len(pts)} Punkte (Ende und darunter)")
                    lz = lambda q: a.get_actor_transform().inverse_transform_location(q.translation).z
                    lxy = lambda q: a.get_actor_transform().inverse_transform_location(q.translation)
                    gerade = [q for q in pts if abs(lxy(q).x) < 1 and abs(lxy(q).y) < 1]   # Ende und darunter (Kopf und Fuß liegen 5 cm daneben)
                    ende, fuss = max(gerade, key=lz), min(gerade, key=lz)
                    # das Ende, das vom Pfeiler weg zeigt: beim Balken darunter der Fuß, sonst das obere Ende (das andere liegt im Pfeiler)
                    q, wo = (fuss, "Fuß") if name_.endswith("unten") else (ende, "Ende")
                    soll(vorschau(kind, S, q, a), f"{name_} {wo}: {kind} grün")

        def p4():   # Fundament: freie Ecke senkrecht, Kanten unten waagrecht; Wand: beide Enden oben senkrecht, Oberkante waagrecht; Kopf und Fuß des oberen Balkens
            f = st["fund"]
            c = f.get_actor_location()
            for d, kind in P_KINDER:
                pts = punkte(f, d)
                ecke = [t for t in pts if abs(t.rotation.rotator().pitch) < 45 and t.translation.x > c.x and t.translation.y < c.y]   # Ecke +x −y, frei
                kante = [t for t in pts if abs(t.rotation.rotator().pitch) > 45]
                soll(len(ecke) == 1 and len(kante) == 0, f"Fundament {d}: {len(ecke)} Ecke frei, {len(kante)} Kantenpunkte (seit Karte s7 keine)")
                for t in ecke:
                    soll(vorschau(kind, S, t, f), f"Fundament-Ecke: {kind} grün")
                for t in kante:
                    l = f.get_actor_transform().inverse_transform_location(t.translation)
                    if (l.x > 0 and l.y < 0):   # die zwei Kanten der freien Ecke; die übrigen laufen im Test auf den Balken unter dem Eckpfeiler
                        soll(vorschau(kind, S, t, f), f"Fundamentkante oben ({round(l.x)}, {round(l.y)}): {kind} grün")
            w = naechstes("wall", nach(f, "WallSocket", 150, 0).translation, 5.0)
            soll(w is not None, "Wand am Rand steht")
            for d, kind in P_KINDER if w else []:
                pts = punkte(w, d)
                soll(len(pts) == 5, f"Wand {d}: {len(pts)} Punkte (Enden oben, ein Start auf der Oberkante, Stütze an beiden Rändern unten)")
                for t in pts:
                    l = w.get_actor_transform().inverse_transform_location(t.translation)
                    wo = "waagrecht" if abs(t.rotation.rotator().pitch) > 45 else ("Stütze" if l.z < 0 else "senkrecht")
                    soll(vorschau(kind, S, t, w), f"Wand {wo} ({round(l.x)}, {round(l.y)}): {kind} grün")
            st["p_f3"] = st["fund_ort"] + unreal.Vector(0, -900, 0)   # Punkt 3 auf einem freien Fundament (wie im Bild)
            bauen("foundation", S, unreal.Transform(location=st["p_f3"]), None)

        def p5():
            f3 = naechstes("foundation", st["p_f3"])
            soll(f3 is not None, "freies Fundament steht")
            if f3:
                r_ = next(t for t in punkte(f3, "RampSocket") if t.translation.y < f3.get_actor_location().y - 250)   # Rampe an der Kante −y, die zweite steigt übers Fundament weiter
                bauen("ramp", S, r_, f3)
                st["p_rampe"] = r_

        def p7():   # 03.11. Karte s7 (S7even): waagrecht von Pfostenkopf zu Pfostenkopf (3 m), Pfeiler und Balken 2 m + 1 m
            pf = st["p"]
            st["p2_tf"] = nach(st["fund"], "AshPillarSocket", 150, 150)
            bauen("pillar01", S, st["p2_tf"], st["fund"])
            t = next(t for t in punkte(pf, "AshPillarSocket") if p_art(pf, t) == "Kopf +x")
            st["p_kopf"] = t

        def p8():
            pf, t = st["p"], st["p_kopf"]
            soll(naechstes("pillar01", st["p2_tf"].translation, 5.0) is not None, "Gegenpfosten 3 m entfernt steht")
            soll(vorschau("pillar01", S, t, pf), "Pfeiler waagrecht von Kopf zu Kopf: grün")
            t2 = next(q for q in punkte(pf, "AshBalken2Socket") if p_art(pf, q) == "Kopf +x")
            soll(vorschau("beam2", S, t2, pf), "Balken 2 m waagrecht am Kopf Richtung Gegenpfosten: grün")
            bauen("beam2", S, t2, pf)
            st["p_b2"] = t2

        def p9():
            b2 = naechstes("beam2", st["p_b2"].translation, 5.0)
            soll(b2 is not None, "Balken 2 m steht")
            if b2:
                lz = lambda q: b2.get_actor_transform().inverse_transform_location(q.translation).z
                soll(vorschau("beam1", S, max(punkte(b2, "AshBalken1Socket"), key=lz), b2), "Balken 1 m am Ende bis zum Gegenpfosten: grün")

        def p10():   # 03.11. nachts: Oberkante der Wand im Raster (2 m + 1 m), zweite Wand daneben, Decke außen an der Wand
            w = naechstes("wall", nach(st["fund"], "WallSocket", 150, 0).translation, 5.0)
            st["p_w"] = w
            start = next(t for t in punkte(w, "AshBalken2Socket") if abs(t.rotation.rotator().pitch) > 45)
            bauen("beam2", S, start, w)
            st["p_ob"] = start
            seite = max((t for t in punkte(w, "WallSocket") if abs(t.translation.z - w.get_actor_location().z) < 10.0), key=lambda t: (t.translation - st["p"].get_actor_location()).length())
            bauen("wall", S, seite, w)
            st["p_w2"] = seite

        def p11():
            b2 = naechstes("beam2", st["p_ob"].translation, 5.0)
            soll(b2 is not None, "Balken 2 m auf der Wand-Oberkante steht")
            if b2:
                lz = lambda q: b2.get_actor_transform().inverse_transform_location(q.translation).z
                ende = max(punkte(b2, "AshBalken1Socket"), key=lz)
                w = st["p_w"]
                l = w.get_actor_transform().inverse_transform_location(ende.translation)
                soll(abs(l.x - 50) < 2 or abs(l.x + 50) < 2, f"Ende des 2-m-Balkens 50 cm vor dem Wandende ({round(l.x)})")
                soll(vorschau("beam1", S, ende, b2), "Balken 1 m daran bis zum Wandende: grün")
            w, w2 = st["p_w"], naechstes("wall", st["p_w2"].translation, 5.0)
            soll(w2 is not None, "zweite Wand daneben steht")
            if w2:   # Decke außen an die zweite Wand (auf der ersten liegt der Balken)
                st["p_d"] = a_aussen(punkte(w2, "CeilingSocket"), st["fund"].get_actor_location())
                bauen("ceiling", S, st["p_d"], w2)
            if w2:   # Punkt 3: zwei Dachecken außen nebeneinander, je eine auf jeder Wand, gleiche Seite
                c = st["fund"].get_actor_location()
                aussen = lambda a: max(punkte(a, "AshRoofCornerSocket"), key=lambda t: (t.translation.x - c.x) ** 2 + (t.translation.y - c.y) ** 2)
                bauen("roofcornerout", S, aussen(w), w)
                st["p_ecke2"] = (aussen(w2), w2)

        def p12():
            d_ = naechstes("ceiling", st["p_d"].translation, 5.0) if "p_d" in st else None
            soll(d_ is not None, "Decke außen an der Wand steht")
            if d_:   # Punkt 4: Decke an Decke
                pts = punkte(d_, "CeilingSocket")
                print(f"{TAG} Decke CeilingSocket: {[[round(x) for x in d_.get_actor_transform().inverse_transform_location(t.translation).to_tuple()] for t in pts]}")
                frei = max(pts, key=lambda t: (t.translation - st["fund"].get_actor_location()).length()) if pts else None
                soll(frei is not None and vorschau("ceiling", S, frei, d_), "Decke an Decke (außen weiter): grün")
                if frei:   # rastet die Vorschau beim Zielen dort ein? (Zielpunkt auf der Decke, 60 cm vor der Kante)
                    b_ = bau(welten()[0])
                    b_.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile("ceiling", S)),))
                    v = b_.get_editor_property("BuildingObject")
                    c_ = d_.get_actor_location()
                    hit = c_ + (frei.translation - c_) * 0.3
                    t_ = v.call_method("GetSnapTransform", (d_, 0.0, hit, False, True)) if v else None
                    soll(t_ is not None and (t_.translation - frei.translation).length() < 3.0, f"Decke an Decke: Vorschau rastet am Nachbarfeld ein ({[round(x) for x in (t_.translation - c_).to_tuple()] if t_ else None})")
                    b_.call_method("CancelBuild")
            if "p_ecke2" in st:
                t, w2 = st["p_ecke2"]
                soll(vorschau("roofcornerout", S, t, w2), "zweite Dachecke außen neben der ersten: grün")
            r1 = naechstes("ramp", st["p_rampe"].translation, 5.0) if "p_rampe" in st else None   # Punkt 5: zweite Rampe ja, dritte nicht
            if r1:
                bauen("ramp", S, punkte(r1, "RampSocket")[0], r1)
                st["p_r2"] = punkte(r1, "RampSocket")[0]

        def p13():
            r2 = naechstes("ramp", st["p_r2"].translation, 5.0) if "p_r2" in st else None
            soll(r2 is not None, "zweite Rampe steht")
            if r2:
                soll(not vorschau("ramp", S, punkte(r2, "RampSocket")[0], r2), "dritte Rampe an der zweiten (frei): gesperrt")

        def p6():
            r1 = naechstes("ramp", st["p_rampe"].translation, 5.0) if "p_rampe" in st else None
            soll(r1 is not None, "Rampe an der Fundamentkante steht")
            if r1:
                soll(vorschau("ramp", S, punkte(r1, "RampSocket")[0], r1), "zweite Rampe oben an der ersten (über dem Fundament): grün")

        if TEIL == "pfosten":
            STEPS = [(4.0, lambda: grund(S)), (4.8, p1), (5.6, p2), (6.8, p3), (7.6, p4), (8.2, p5), (8.8, p6), (9.2, p7), (9.8, p8), (10.4, p9), (10.8, p10), (11.6, p11), (12.4, p12), (13.2, p13), (13.8, None)]

        if TEIL == "nachtest":
            STEPS = [(4.0, lambda: grund(S)), (4.8, f_grund), (5.6, f_grund2), (6.4, f_grund3), (7.0, n1), (7.8, n2), (8.2, nb), (8.6, nb2), (9.0, n3), (9.6, n4), (10.2, n5), (14.9, n6), (15.4, None)]

        if TEIL == "erkunden":
            STEPS = [(4.0, lambda: grund(S)), (4.8, f_grund), (5.6, f_grund2), (6.4, f_grund3), (7.0, e1), (7.8, e2), (8.2, e3), (8.8, e4), (9.2, None)]

        if TEIL == "andock":
            STEPS = [(4.0, lambda: grund(S)), (4.8, f_grund), (5.6, f_grund2), (6.4, f_grund3), (7.4, a_start("rooftri")), (8.0, a1b), (8.6, a2), (9.4, a3), (10.4, a4), (10.8, None)]

        if TEIL == "formen":
            n_, m_ = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1/1").split("/"))
            jobs = [f for f, s_ in teile() if s_ == S and f not in ("foundation", "wall", "roof", "pillar01")]
            jobs = jobs[(n_ - 1) * len(jobs) // m_:n_ * len(jobs) // m_]
            print(f"{TAG} formen {S} {n_}/{m_}: {jobs}")
            STEPS, t_ = [(4.0, lambda: grund(S)), (4.8, f_grund), (5.6, f_grund2), (6.4, f_grund3)], 6.8
            for form in jobs:
                STEPS += [(t_, f_halter(form)), (t_ + 0.25, f_setzen(form)), (t_ + 0.5, f_pruef(form))]
                t_ += 0.9
            STEPS.append((t_, None))

        # Teil „koopbau“ (Plan Nachtrag, bindend): Der Wirt baut im Play, nach 3 s zeigt der Gast Modell und Korrektur. Dazu die Teile eines Holzhauses
        def kb_gast_her():
            for w in welten():
                for p_ in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerController):
                    if p_.is_local_controller() == (w == welten()[1]):
                        p_.get_controlled_pawn().set_actor_location(st["fund_ort"] + unreal.Vector(700, 0, 150), False, True)

        def kb1():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            k_setze("Stroh-Wand", "wall", nach(f, "WallSocket", 150, 0), f, "Prim")
            k_setze("Stein-Wand", "wall", nach(f, "WallSocket", -150, 0), f, "Stein")
            k_setze("Holz-Wand", "wall", nach(f, "WallSocket", 0, 150), f, "Holz")
            k_setze("Tür-Rahmen", "doorway", nach(f, "WallSocket", 0, -150), f, "Holz")

        def kb2():
            w_ = k_steht("Holz-Wand")
            k_setze("Decke", "ceiling", nach(w_, "CeilingSocket", 0, -150), w_, "Holz")
            k_setze("Dach", "roof", punkte(w_, "RoofSocket")[0], w_, "Holz")

        def kb_pruef():
            g = welten()[1]
            for n, (form, stufe, tf) in st["k"].items():
                a = am_ort(g, tf.translation, form)
                soll(bool(a), f"Gast sieht {n}")
                if a:
                    k = a[0].get_component_by_class(unreal.StaticMeshComponent)
                    _, o_, r_ = korrektur(form, stufe)
                    loc, gier_ = k.get_editor_property("relative_location"), k.get_editor_property("relative_rotation").yaw
                    soll(mesh(a[0]) == MESH[form][stufe], f"Gast {n}: Modell {mesh(a[0])}")
                    soll(nah(loc.to_tuple(), o_) and abs(((gier_ - r_[2] + 180) % 360) - 180) < 0.5, f"Gast {n}: Korrektur {loc} / {gier_:.1f} (erwartet {o_} / {r_[2]})")

        if TEIL == "koopbau":
            STEPS = [(4.0, grund), (4.2, kb_gast_her), (5.2, kb1), (6.2, kb2), (9.5, kb_pruef), (10.0, None)]

        # Teil „rueckgabe“ (Plan Aufgabe 8 Schritt 3): aufgewertete Stein-Wand aufheben gibt das Teil zurück (Weg des Hammer-Menüs), zerstören die Stein-Zutaten. Dazu Aufheben mit einer Decke, die mitfällt
        def r_aufheben(a):
            man = next(c for c in pc(welten()[0]).get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("BP_PlayerManagerComponent"))
            man.call_method("TryPickupBuilding_Server", (a,))

        def r1():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            geben(welten()[0], summe(*[aufwertkosten("wall", s_) for s_ in ("Prim", "Holz")] * 2))
            k_setze("Wand 1", "wall", nach(f, "WallSocket", 150, 0), f, "Prim")
            k_setze("Wand 2", "wall", nach(f, "WallSocket", -150, 0), f, "Prim")
            k_setze("Wand 3", "wall", nach(f, "WallSocket", 0, 150), f, "Holz")

        def r_hoch():   # je Aufruf eine Stufe höher, beide Wände
            for n in ("Wand 1", "Wand 2"):
                form, _, tf = st["k"][n]
                soll(bool(bau(welten()[0]).call_method("TryUpgrade", (naechstes(form, tf.translation, 5.0),))), f"{n}: TryUpgrade")

        def r2():
            w_ = naechstes("wall", st["k"]["Wand 3"][2].translation, 5.0)
            k_setze("Decke", "ceiling", nach(w_, "CeilingSocket", 0, -150), w_, "Holz")

        def r_steinwand_auf():
            a = naechstes("wall", st["k"]["Wand 1"][2].translation, 5.0)
            soll(mesh(a) == MESH["wall"]["Stein"], f"Wand 1 ist Stein: {mesh(a)}")
            st["inv"] = inventar()
            r_aufheben(a)

        def r_steinwand_auf_pruef():
            soll(naechstes("wall", st["k"]["Wand 1"][2].translation, 5.0) is None, "Wand 1 ist aufgehoben")
            zuwachs(st["inv"], {gegenstand("wall", "Stein"): 1}, "Aufheben der aufgewerteten Stein-Wand")

        def r_steinwand_weg():
            st["inv"] = inventar()
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (naechstes("wall", st["k"]["Wand 2"][2].translation, 5.0),))), "TryDestruct Wand 2")

        def r_steinwand_weg_pruef():
            soll(naechstes("wall", st["k"]["Wand 2"][2].translation, 5.0) is None, "Wand 2 ist zerstört")
            zuwachs(st["inv"], kosten("wall", "Stein"), "Zerstören der aufgewerteten Stein-Wand")

        def r_decke_auf():
            soll(naechstes("ceiling", st["k"]["Decke"][2].translation, 5.0) is not None, "Decke steht auf Wand 3")
            st["inv"] = inventar()
            r_aufheben(naechstes("wall", st["k"]["Wand 3"][2].translation, 5.0))

        def r_decke_auf_pruef():
            soll(naechstes("ceiling", st["k"]["Decke"][2].translation, 5.0) is None, "Decke fällt mit der aufgehobenen Wand")
            zuwachs(st["inv"], summe({gegenstand("wall", "Holz"): 1}, kosten("ceiling", "Holz")), "Aufheben mit Einsturz (Holz-Wand, Decke fällt)")

        if TEIL == "rueckgabe":
            STEPS = [(4.0, grund), (5.0, r1), (6.0, r2), (6.5, r_hoch), (7.5, r_hoch), (8.5, r_steinwand_auf), (10.0, r_steinwand_auf_pruef), (10.2, r_steinwand_weg), (11.7, r_steinwand_weg_pruef),
                     (11.9, r_decke_auf), (14.4, r_decke_auf_pruef), (14.8, None)]

        # Teil „laden“ (Plan Aufgabe 8 Schritt 5): gebaute und aufgewertete Teile, Speichern und Laden über BP_GameInstance wie check_valley_save.py; der Stand bleibt im Speicher, nichts auf der Platte.
        # Nach dem Speichern wird die Decke abgerissen, das Laden muss sie zurückholen. Läden stehen danach zu (Entwurf, Zustand wird nicht gespeichert). Haltbarkeit nur am vollen Wert: ESRPG-Schaden geht über eine Schnittstelle mit Blueprint-Enum, die Python nicht übergibt.
        SESSION = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session").generated_class()
        FIGUR = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()

        def g_ladenteil():
            form, _, tf = st["k"]["Laden"]
            return naechstes(form, tf.translation, 5.0)

        def g_offen(a):
            return list(next(k for k in a.get_components_by_class(unreal.ActorComponent) if k.get_class().get_name().startswith("AC_AshStallTuer")).get_editor_property("Offen"))

        def g1():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            geben(welten()[0], summe(*[aufwertkosten("wall", s_) for s_ in ("Prim", "Holz")]))
            k_setze("Wand", "wall", nach(f, "WallSocket", 150, 0), f, "Prim")
            k_setze("Fensterwand", "wallwindow", nach(f, "WallSocket", -150, 0), f, "Holz")
            k_setze("Türrahmen", "doorway", nach(f, "WallSocket", 0, 150), f, "Holz")
            k_setze("Pfeiler", "pillar01", nach(f, "AshPillarSocket", 150, 150), f, "Stein")

        def g2():
            w_, fe, tu = k_steht("Wand"), k_steht("Fensterwand"), k_steht("Türrahmen")
            st["k"]["Wand"] = ("wall", "Stein", st["k"]["Wand"][2])   # nach g_hoch
            k_setze("Laden", "windowl", dockpunkt(fe, "AshShutterLSocket"), fe, "Holz")
            k_setze("Tür", "door", dockpunkt(tu, "DoorSocket"), tu, "Holz")
            k_setze("Decke", "ceiling", nach(tu, "CeilingSocket", 0, -150), tu, "Holz")

        def g_hoch():
            soll(bool(bau(welten()[0]).call_method("TryUpgrade", (naechstes("wall", st["k"]["Wand"][2].translation, 5.0),))), "Wand: TryUpgrade")

        def g_speichern():
            g_ladenteil().call_method("TryInteract_BPI", (True, pc(welten()[0])))
            st["stand"] = {}
            for n, (form, stufe, tf) in st["k"].items():
                a = k_steht(n)
                st["stand"][n] = float(a.get_editor_property("Durability")) if a else 0.0
            s = st["save"] = unreal.GameplayStatics.create_save_game_object(SESSION)
            print(f"{TAG} gespeichert", unreal.GameplayStatics.get_game_instance(welten()[0]).call_method("SaveLevelData", (s,)))

        def g_aendern():   # nach dem Speichern, das Laden muss das zurückholen
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (naechstes("ceiling", st["k"]["Decke"][2].translation, 5.0),))), "Decke abgerissen")

        def g_laden():
            s, w = st["save"], welten()[0]
            gefunden, daten = s.call_method("GetLevelData", (s.get_editor_property("CurrentLevel"),))
            soll(bool(gefunden), "Speicherstand hat Daten dieser Karte")
            unreal.GameplayStatics.get_game_instance(w).call_method("LoadLevelData", (s, daten))
            if not pc(w).get_controlled_pawn():   # die Figur wird beim Laden neu erzeugt; im Spiel lädt ESRPG vor dem Übernehmen (check_valley_save.py)
                figuren = unreal.GameplayStatics.get_all_actors_of_class(w, FIGUR)
                if figuren:
                    pc(w).possess(figuren[0])

        def g_pruef():
            for n, (form, stufe, tf) in st["k"].items():
                cls = unreal.load_asset(klasse(form)).generated_class()
                da = [a for a in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], cls) if (a.get_actor_location() - tf.translation).length() < 5.0]
                soll(len(da) == 1, f"{n}: nach dem Laden {len(da)}-mal da")
                if da:
                    soll(zeile_von(da[0]) == bauzeile(form, stufe), f"{n}: Zeile {zeile_von(da[0])}")
                    soll(mesh(da[0]) == MESH[form][stufe], f"{n}: Modell {mesh(da[0])}")
                    soll(abs(float(da[0].get_editor_property("Durability")) - st["stand"][n]) < 0.5, f"{n}: Haltbarkeit {da[0].get_editor_property('Durability')} wie vorher {st['stand'][n]}")
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            soll(f is not None and vorschau("wall", "Holz", nach(f, "WallSocket", 0, -150)), "am geladenen Fundament lässt sich weiterbauen")
            soll(g_offen(g_ladenteil()) == [False], f"Laden nach dem Laden zu: {g_offen(g_ladenteil())}")
            g_ladenteil().call_method("TryInteract_BPI", (True, pc(welten()[0])))

        def g_pruef2():
            soll(g_offen(g_ladenteil()) == [True], f"Laden geht nach dem Laden mit E auf: {g_offen(g_ladenteil())}")
            st["inv"] = inventar()
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (naechstes("foundation", st["fund_ort"]),))), "TryDestruct geladenes Fundament")

        def g_weg():
            for n, (form, stufe, tf) in st["k"].items():
                soll(naechstes(form, tf.translation, 5.0) is None, f"{n} fällt nach dem Laden mit dem Fundament")

        def g_tuer():   # 03.11. Tür drehen: Der Rahmen bleibt, die Seite liegt in der gespeicherten Lage der Tür (Angel auf der anderen Seite)
            tu, t_ = k_steht("Türrahmen"), k_steht("Tür")
            soll(bool(bau(welten()[0]).call_method("TryRotate", (t_,))), "Tür: TryRotate")
            form, stufe, _ = st["k"]["Tür"]
            st["k"]["Tür"] = (form, stufe, t_.get_actor_transform())
            st["rahmen_gier"] = tu.get_actor_rotation().yaw

        def g_tuer_pruef():
            tu, t_ = k_steht("Türrahmen"), k_steht("Tür")
            soll(abs((tu.get_actor_rotation().yaw - st["rahmen_gier"] + 180) % 360 - 180) < 1.0, f"gedrehter Rahmen nach dem Laden: Gier {tu.get_actor_rotation().yaw:.0f} wie vorher {st['rahmen_gier']:.0f}")
            soll(t_ is not None and t_.get_attach_parent_actor() == tu, "Tür hängt nach dem Laden wieder am Rahmen")

        if TEIL == "laden":
            STEPS = [(4.0, grund), (5.0, g1), (6.0, g2), (6.5, g_hoch), (7.5, g_hoch), (8.5, g_tuer), (9.0, g_speichern), (10.0, g_aendern), (11.5, g_laden), (14.0, g_pruef), (14.2, g_tuer_pruef), (15.0, g_pruef2), (18.0, g_weg), (18.5, None)]

        # Teil „kartenladen“ (03.11., BP_LevelUpdater auf der Testkarte, Tools/testkarte_v2/saveids.py): Karten-Actors haben feste Nummern und bleiben beim Laden
        # dieselben Objekte (Herden, Stationen, Sammelpflanzen, Kisten behalten so alles, was nur am Actor steht), nichts doppelt. Ein gebautes Fundament kommt genau
        # einmal zurück, eine vor dem Speichern geerntete Sammelpflanze bleibt weg.
        BPI_SPEICHER = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Interfaces/BPI_SaveData").generated_class()

        def m_karte():
            return {a.get_name(): a for a in unreal.GameplayStatics.get_all_actors_with_interface(welten()[0], BPI_SPEICHER) if a.call_method("GetSaveID_BPI")[1] < 0}

        def m1():
            k = st["m_vor"] = m_karte()
            st["m_je"] = collections.Counter(a.get_class().get_name() for a in unreal.GameplayStatics.get_all_actors_with_interface(welten()[0], BPI_SPEICHER))
            pflanze = next(a for n, a in sorted(k.items()) if "Collectable" in a.get_class().get_name())
            st["m_weg"] = (pflanze.get_name(), pflanze.get_actor_location())
            st["m_klasse"] = pflanze.get_class().get_name()
            pflanze.destroy_actor()
            print(f"{TAG} {len(k)} Karten-Actors mit fester Nummer; geerntet: {st['m_weg'][0]}")
            soll(len(k) > 1500, f"Karten-Actors mit fester Nummer im Play: {len(k)}")
            st["m_fund"] = naechstes("foundation", st["fund_ort"])
            soll(st["m_fund"] is not None, "gebautes Fundament steht")

        def m2():
            s = st["save"] = unreal.GameplayStatics.create_save_game_object(SESSION)
            unreal.GameplayStatics.get_game_instance(welten()[0]).call_method("SaveLevelData", (s,))

        def m3():
            s, w = st["save"], welten()[0]
            gefunden, daten = s.call_method("GetLevelData", (s.get_editor_property("CurrentLevel"),))
            soll(bool(gefunden), "Speicherstand hat Daten dieser Karte")
            unreal.GameplayStatics.get_game_instance(w).call_method("LoadLevelData", (s, daten))
            if not pc(w).get_controlled_pawn():
                figuren = unreal.GameplayStatics.get_all_actors_of_class(w, FIGUR)
                if figuren:
                    pc(w).possess(figuren[0])

        def m4():
            nach = m_karte()
            vor = {n: a for n, a in st["m_vor"].items() if n != st["m_weg"][0]}
            neu_erzeugt = sorted(n for n in vor if n not in nach)
            soll(not neu_erzeugt, f"Karten-Actors nach dem Laden dieselben Objekte: {len(vor) - len(neu_erzeugt)} von {len(vor)}" + (f", ersetzt z. B. {neu_erzeugt[:5]}" if neu_erzeugt else ""))
            je = collections.Counter(a.get_class().get_name() for a in unreal.GameplayStatics.get_all_actors_with_interface(welten()[0], BPI_SPEICHER))
            anders = {k: (st["m_je"].get(k, 0), je.get(k, 0)) for k in set(je) | set(st["m_je"]) if je.get(k, 0) != st["m_je"].get(k, 0)}
            erwartet = {st["m_klasse"]: (st["m_je"][st["m_klasse"]], st["m_je"][st["m_klasse"]] - 1)}   # nur die geerntete Pflanze fehlt
            anders.pop("BP_AshPlayerCharacter_C", None)   # Figur erzeugt ESRPG beim Laden neu
            soll(anders == erwartet, f"Anzahl je Klasse wie vorher, nur die geerntete Pflanze weniger: {dict(list(anders.items())[:6])}")
            soll(st["m_weg"][0] not in nach and not any((a.get_actor_location() - st["m_weg"][1]).length() < 5.0 for a in nach.values()), "geerntete Sammelpflanze bleibt nach dem Laden weg")
            fu = [a for a in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], unreal.load_asset(klasse("foundation")).generated_class()) if (a.get_actor_location() - st["fund_ort"]).length() < 60.0]
            soll(len(fu) == 1, f"gebautes Fundament nach dem Laden genau einmal da ({len(fu)})")

        if TEIL == "kartenladen":
            SESSION = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session").generated_class()
            FIGUR = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
            STEPS = [(4.0, grund), (5.0, m1), (5.6, m2), (6.4, m3), (9.0, m4), (9.5, None)]

        # Teil „treppe <Stufe>“ (Handtest 02.11., S7even: „treppe snappt nicht von der ceiling her nach unten sowie snappt es nicht von einer anderen treppe nach unten“): Decke auf einer Wand, von oben auf
        # Deckenrand und Deckenmitte zielen, von unten auf eine Treppe zielen, jede Treppenform dieser Stufe an Decke und Treppe, oben bündig. Wand weg: Decke und Treppen fallen (Treppe und Decke stützen sich nicht gegenseitig).
        T_LANG = next(f for f in ("stairsdouble", "stairslong") if S in MESH[f])

        def t_zeile(form):
            return (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, S)),)

        def t1():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            k_setze("Wand", "wall", nach(f, "WallSocket", 150, 0), f)

        def t2():
            st["wand"] = k_steht("Wand")
            k_setze("Decke", "ceiling", nach(st["wand"], "CeilingSocket", -150, 0), st["wand"])

        def t_oben():   # Figur steht auf der Decke, schaut zum freien Rand
            w = welten()[0]
            d = st["fund"] = st["decke"] = k_steht("Decke")   # z_ziel und z_pruef messen von st["fund"] aus
            unreal.GameplayStatics.get_player_pawn(w, 0).set_actor_location_and_rotation(d.get_actor_location() + unreal.Vector(40, 0, 100), unreal.Rotator(roll=0, pitch=0, yaw=180), False, True)
            bau(w).call_method("StartBuildObject", t_zeile("stairs"))

        def t_setzen():
            bau(welten()[0]).call_method("CancelBuild")
            d = st["decke"]
            k_setze("Treppe", "stairs", nach(d, "AshStairsSocket", -300, 0), d)
            k_setze("halbe Treppe", "stairshalf", nach(d, "AshStairsHalfSocket", 0, 300), d)
            k_setze("lange Treppe", T_LANG, nach(d, "StairsSocket", 0, -300), d)
            k_setze("Dreieck", "ceilingtri", nach(st["wand"], "TriangleCeilingSocket", 86.6, 0), st["wand"])

        def t_kopf(name_, oben):   # oberes Ende liegt an der Deckenkante, bündig mit der Oberseite
            a = k_steht(name_)
            if a:
                kopf = a.get_actor_transform().transform_location(unreal.Vector(-150, 0, oben)) - st["decke"].get_actor_location()
                soll(abs(max(abs(kopf.x), abs(kopf.y)) - 150.0) < 3.0 and abs(kopf.z) < 4.0, f"{name_} oben an der Deckenkante: {[round(x) for x in kopf.to_tuple()]}")
            return a

        def t_kette(halter, name_):   # alle drei Andockarten am unteren Ende, nur Vorschau
            for form, dock in (("stairs", "AshStairsSocket"), ("stairshalf", "AshStairsHalfSocket"), (T_LANG, "StairsSocket")):
                p_ = punkte(halter, dock)
                soll(len(p_) == 1 and vorschau(form, S, p_[0], halter), f"{form} {S} unten an {name_} setzbar")

        def t3():
            st["t_voll"], st["t_halb"], st["t_lang"] = t_kopf("Treppe", 140), t_kopf("halbe Treppe", -10), t_kopf("lange Treppe", 140)
            for a, n in ((st["t_voll"], "Treppe"), (st["t_halb"], "halber Treppe"), (st["t_lang"], "langer Treppe")):
                t_kette(a, n)
            tri = st["tri"] = k_steht("Dreieck")
            w_ = st["wand"].get_actor_location()
            tf = max(punkte(tri, "AshStairsSocket"), key=lambda t: (t.translation - w_).length())   # die Seite weg von der Wand
            k_setze("Treppe am Dreieck", "stairs", tf, tri)
            kopf = tf.transform_location(unreal.Vector(-150, 0, 140)) - tri.get_actor_location()
            soll(abs((kopf.x ** 2 + kopf.y ** 2) ** 0.5 - 86.6) < 3.0 and abs(kopf.z) < 4.0, f"Treppe am Dreieck oben an der Kante: {[round(x) for x in kopf.to_tuple()]}")
            k_setze("Treppe an halber", "stairs", punkte(st["t_halb"], "AshStairsSocket")[0], st["t_halb"])
            k_setze("halbe an langer", "stairshalf", punkte(st["t_lang"], "AshStairsHalfSocket")[0], st["t_lang"])

        def t_unten():   # Figur steht vor dem Fuß der Treppe am Boden, schaut hinauf
            w = welten()[0]
            a = st["fund"] = st["t_voll"]
            c_ = a.get_actor_location()
            p_ = unreal.Vector(c_.x - 550.0, c_.y, c_.z)
            hit = unreal.SystemLibrary.line_trace_single(w, p_ + unreal.Vector(0, 0, 800), p_ - unreal.Vector(0, 0, 1500), unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
            boden_ = next((q for q in hit.to_tuple() if isinstance(q, unreal.Vector)), p_)
            unreal.GameplayStatics.get_player_pawn(w, 0).set_actor_location_and_rotation(boden_ + unreal.Vector(0, 0, 100), unreal.Rotator(roll=0, pitch=0, yaw=0), False, True)
            bau(w).call_method("StartBuildObject", t_zeile("stairs"))

        def t_zwei():
            bau(welten()[0]).call_method("CancelBuild")
            k_setze("Treppe 2", "stairs", punkte(st["t_voll"], "AshStairsSocket")[0], st["t_voll"])

        def t_hammer():   # Hammer dreht die obere Treppe: Der Fuß folgt, die angehängte Treppe bleibt am neuen Fuß gestützt
            a, b_ = st["t_voll"], k_steht("Treppe 2")
            soll(bool(bau(welten()[0]).call_method("TryRotate", (a,))), "Hammer: TryRotate Treppe")
            fuss = a.get_actor_transform().transform_location(unreal.Vector(*ANDOCK["stairs"]["AshStairsSocket"][0][:3]))
            neu = a.call_method("GetSocketTransforms", (unreal.Name("AshStairsSocket"),))
            soll(len(neu) == 1 and (neu[0].translation - fuss).length() < 2.0, f"Fuß folgt der Drehung: {[n.translation for n in neu]} statt {fuss}")
            if b_:
                soll((b_.get_actor_location() - fuss).length() < 2.0 and bool(b_.call_method("CheckSupport")), "angehängte Treppe bleibt am Fuß gestützt")
                st["k"]["Treppe 2"] = (st["k"]["Treppe 2"][0], st["k"]["Treppe 2"][1], b_.get_actor_transform())

        def t_abriss():
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (st["wand"],))), "TryDestruct Wand unter der Decke")

        def t_weg():
            for n in ("Decke", "Treppe", "Treppe 2", "halbe Treppe", "lange Treppe", "Dreieck", "Treppe am Dreieck", "Treppe an halber", "halbe an langer"):
                form, _, tf = st["k"][n]
                soll(naechstes(form, tf.translation, 5.0) is None, f"{n} fällt ohne Wand")

        if TEIL == "treppe":
            zielen_ = lambda t0, dx, dz: [(t0 + i * 0.2, z_ziel(dx, dz)) for i in range(6)]
            STEPS = ([(4.0, lambda: grund(S)), (5.0, t1), (5.8, t2), (6.6, t_oben)] + zielen_(6.8, -110.0, 1.0) + [(8.2, z_pruef("Treppe, von oben auf den Deckenrand", "AshStairsSocket", -300))]
                     + zielen_(8.4, 0.0, 1.0) + [(9.8, z_pruef("Treppe, von oben auf die Deckenmitte", "AshStairsSocket", 0)), (10.0, t_setzen), (11.0, t3), (11.4, t_unten)]
                     + zielen_(11.6, 0.0, 0.0) + [(13.0, z_pruef("Treppe, von unten auf eine Treppe", "AshStairsSocket", 0)), (13.05, lambda: unreal.SystemLibrary.execute_console_command(welten()[0], "HighResShot 1280x720")), (13.2, t_zwei), (14.0, t_hammer), (14.6, t_abriss), (17.5, t_weg), (18.0, None)])

        # Teil „treppe2 <Stufe>“ (02.11., zweite Gegenlese): Stütz-Kreise. (A) Wand, Decke; Treppe O auf der Deckenmitte, Treppe U an deren Fuß (die gerade Treppe über zwei Geschosse), Treppe T hängt an der Decke, Decke S an der Seite von T.
        # Wand weg: alles fällt. (B) U steht auf dem Nachbarfundament, Decke an ihrem oberen Ende, O auf deren Mitte. Nachbarfundament weg: alles fällt.
        def v1():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            k_setze("Wand", "wall", nach(f, "WallSocket", 150, 0), f)

        def v2():
            st["wand"] = k_steht("Wand")
            k_setze("Decke", "ceiling", nach(st["wand"], "CeilingSocket", -150, 0), st["wand"])

        def v3():
            d = st["decke"] = k_steht("Decke")
            k_setze("O", "stairs", nach(d, "AshStairsSocket", 0, 0), d)
            k_setze("T", "stairs", nach(d, "AshStairsSocket", -300, 0), d)

        def v4():
            o, t_ = k_steht("O"), k_steht("T")
            k_setze("U", "stairs", punkte(o, "AshStairsSocket")[0], o)
            k_setze("S", "ceiling", nach(t_, "CeilingSocket", 0, 300), t_)

        def v5():
            k_steht("U"), k_steht("S")
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (st["wand"],))), "A: TryDestruct Wand")

        def v_weg(was, namen):
            def f():
                for n in namen:
                    form, _, tf = st["k"].pop(n)
                    soll(naechstes(form, tf.translation, 5.0) is None, f"{was}: {n} fällt")
            return f

        def v6():
            st["f2_ort"] = st["fund_ort"] + unreal.Vector(300, 0, 0)
            bauen("foundation", S, unreal.Transform(location=st["f2_ort"]), None)

        def v7():
            f2 = st["f2"] = naechstes("foundation", st["f2_ort"], 5.0)
            soll(f2 is not None, "Nachbarfundament steht")
            k_setze("U2", "stairs", nach(f2, "AshStairsSocket", 0, 0), f2)

        def v8():
            u2 = k_steht("U2")
            k_setze("Decke 2", "ceiling", nach(u2, "CeilingSocket", -300, 0), u2)

        def v9():
            d2 = k_steht("Decke 2")
            k_setze("O2", "stairs", nach(d2, "AshStairsSocket", 0, 0), d2)

        def v10():
            k_steht("O2")
            soll(bool(bau(welten()[0]).call_method("TryDestruct", (st["f2"],))), "B: TryDestruct Nachbarfundament")

        if TEIL == "treppe2":
            STEPS = [(4.0, lambda: grund(S)), (5.0, v1), (5.6, v2), (6.2, v3), (6.8, v4), (7.4, v5), (10.4, v_weg("A", ["Decke", "O", "U", "T", "S", "Wand"])),
                     (10.6, v6), (11.2, v7), (11.8, v8), (12.4, v9), (13.0, v10), (16.0, v_weg("B", ["U2", "Decke 2", "O2"])), (16.5, None)]

        # Teil „tuer <Stufe> [bogen] [koop]“ (Handtest 02.11., S7even: „tür snappt falsch herum rein. tür soll auch gedreht werden können“): Rahmen am Fundamentrand, Wand darauf. Tür öffnet nach innen, Mausrad zeigt sie
        # auf der anderen Seite. 03.11. („wenn ich sie hinten snappe dreht sich der ganze Türrahmen“): gedreht gesetzt und mit dem Hammer gedreht wechselt nur die Tür die Seite, der Rahmen bleibt.
        # Hammer auf den Rahmen dreht weiter den Rahmen, die Wand darauf bleibt stehen. Mit koop: Der Gast sieht dieselbe Lage.
        U_RAHMEN, U_TUER = ("doorwayarc", "doorarc") if "bogen" in sys.argv else ("doorway", "door")
        U_KOOP = "koop" in sys.argv   # hier merken: Während der Schritte steht in sys.argv längst etwas anderes
        U_ZIELEN = not U_KOOP and S != "Prim"   # echter Blickstrahl auf den Sturz nur bei Holz und Stein: beim Stroh-Rahmen und mit zwei Fenstern läuft er vorbei (Bogen: nur Stein), dort die Funktion direkt
        ACHSE = VERSCHIEBEN[U_RAHMEN]["DoorAxis"]

        def u_achse(r, vorz, z=None):   # Angel in Rahmen-Lage, vorz −1 = andere Seite
            return r.get_actor_transform().transform_location(unreal.Vector(ACHSE[0] * vorz, ACHSE[1] * vorz, ACHSE[2] if z is None else z))

        def u_spitze(t_):   # freie Kante des Türblatts, Blatt läuft im Tür-Actor zu +x
            return t_.get_actor_transform().transform_location(unreal.Vector(107.0, 0.0, 0.0))

        def u_innen(t_):   # um wie viel die freie Kante näher an der Fundamentmitte liegt als der Rahmen
            f_ = st["fund"].get_actor_location()
            waag = lambda a: ((a.x - f_.x) ** 2 + (a.y - f_.y) ** 2) ** 0.5
            return waag(st["rahmen"].get_actor_location()) - waag(u_spitze(t_))

        def u1():
            f = st["fund"] = naechstes("foundation", st["fund_ort"])
            k_setze("Rahmen", U_RAHMEN, nach(f, "WallSocket", 150, 0), f)

        def u2():
            r = st["rahmen"] = k_steht("Rahmen")
            k_setze("Wand oben", "wall", punkte(r, "WallSocket")[0], r)

        def u_vorschau():   # Figur steht draußen, schaut auf den Rahmen
            w = welten()[0]
            r = st["rahmen"]
            st["wand"] = k_steht("Wand oben")
            st["wand0"] = (st["wand"].get_actor_location(), st["wand"].get_actor_rotation().yaw)
            st["gier0"] = r.get_actor_rotation().yaw
            c_ = r.get_actor_location()
            hit = unreal.SystemLibrary.line_trace_single(w, c_ + unreal.Vector(350, 0, 600), c_ + unreal.Vector(350, 0, -900), unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
            boden_ = next((q for q in hit.to_tuple() if isinstance(q, unreal.Vector)), c_)
            unreal.GameplayStatics.get_player_pawn(w, 0).set_actor_location_and_rotation(boden_ + unreal.Vector(0, 0, 100), unreal.Rotator(roll=0, pitch=0, yaw=180), False, True)
            bau(w).call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(U_TUER, S)),))

        def u_ziel():   # auf den Sturz. Die Schulterkamera schaut rund 5 Grad neben das Ziel, auf einen Pfosten gezielt liefe der Strahl vorbei
            pc_ = pc(welten()[0])
            pc_.set_control_rotation((st["rahmen"].get_actor_location() + unreal.Vector(0, 0, 115) - pc_.player_camera_manager.get_camera_location()).rotator())

        def u_lage(was, vorz):   # Vorschau folgt dem echten Blickstrahl
            def f():
                v = bau(welten()[0]).get_editor_property("BuildingObject")
                soll_ = u_achse(st["rahmen"], vorz)
                if not U_ZIELEN:
                    st["tf" + str(vorz)] = v.call_method("GetSnapTransform", (st["rahmen"], 0.0, st["rahmen"].get_actor_location(), False, True))
                    return
                soll(v is not None and (v.get_actor_location() - soll_).length() < 3.0, f"{was}: Vorschau bei {v.get_actor_location() if v else None} statt {soll_}")
                st["tf" + str(vorz)] = v.get_actor_transform()
            return f

        def u_rad():   # Python kann das Mausrad nicht setzen (InputBuildingRotationZ nur im Blueprint schreibbar): die Funktion direkt, ein Rastschritt des Rads sind 10
            v = bau(welten()[0]).get_editor_property("BuildingObject")
            lib = unreal.get_default_object(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_BuildingSystemLibrary").generated_class())
            print(f"{TAG} Drehschritt {lib.call_method('GetGlobalBuildingRotationStep', (welten()[0],))}")
            r = st["rahmen"]
            for rad, vorz in ((10.0, -1), (20.0, 1), (30.0, -1)):
                t_ = v.call_method("GetSnapTransform", (r, rad, r.get_actor_location(), False, True))
                gier = (t_.rotation.rotator().yaw - r.get_actor_rotation().yaw + 180) % 360 - 180
                soll((t_.translation - u_achse(r, vorz)).length() < 3.0 and abs(abs(gier) - (180 if vorz < 0 else 0)) < 1.0, f"Mausrad {rad:.0f}: Tür auf Seite {vorz}, Gier zum Rahmen {gier:.0f}")
                if vorz < 0:
                    st["tf-1"] = t_

        def u_setzen():
            bau(welten()[0]).call_method("CancelBuild")
            k_setze("Tür", U_TUER, st["tf1"], st["rahmen"])

        def u_zu():
            r, t_ = st["rahmen"], k_steht("Tür")
            st["tuer"] = t_
            if t_:
                soll(abs((t_.get_actor_rotation().yaw - r.get_actor_rotation().yaw + 180) % 360 - 180) < 1.0, "Tür zu: Gier wie der Rahmen")
                soll((t_.get_actor_location() - u_achse(r, 1)).length() < 3.0, f"Tür zu: Angel bei {t_.get_actor_location()} statt {u_achse(r, 1)}")
                frei = r.get_actor_transform().inverse_transform_location(u_spitze(t_))
                soll(abs(frei.x - ACHSE[0] - 107.0) < 3.0 and abs(frei.y - ACHSE[1]) < 3.0, f"Tür zu: freie Kante in der Öffnung, Rahmen-Lage {[round(x) for x in frei.to_tuple()]}")
                unreal.SystemLibrary.execute_console_command(welten()[0], "HighResShot 1280x720")
                r.call_method("OpenDoor")

        def u_auf(richtung):
            def f():
                soll(u_innen(st["tuer"]) * richtung > 50.0, f"Tür offen: freie Kante {'innen' if richtung > 0 else 'außen'}, {u_innen(st['tuer']):.0f} cm zur Fundamentmitte")
                if richtung > 0:
                    unreal.SystemLibrary.execute_console_command(welten()[0], "HighResShot 1280x720")
                    gier = st["rahmen"].get_actor_rotation().yaw
                    st["tuer"].call_method("CheckAndAttachToTarget", (st["rahmen"],))   # wie beim Laden einer offenen Tür: Rahmen bleibt
                    soll(abs((st["rahmen"].get_actor_rotation().yaw - gier + 180) % 360 - 180) < 1.0, "offene Tür beim erneuten Anhängen: Rahmen bleibt")
                st["rahmen"].call_method("CloseDoor")
            return f

        def u_wand_steht(was):
            ort, gier = st["wand0"]
            a = st["wand"]
            soll((a.get_actor_location() - ort).length() < 1.0 and abs((a.get_actor_rotation().yaw - gier + 180) % 360 - 180) < 1.0, f"{was}: Wand darauf bleibt stehen")

        def u_seite(was, vorz):   # Rahmen unverändert, Tür-Angel auf Seite vorz
            r, t_ = st["rahmen"], st["tuer"]
            soll(abs((r.get_actor_rotation().yaw - st["gier0"] + 180) % 360 - 180) < 1.0, f"{was}: Rahmen-Gier {r.get_actor_rotation().yaw:.0f} wie vorher {st['gier0']:.0f}")
            soll((t_.get_actor_location() - u_achse(r, vorz)).length() < 3.0, f"{was}: Angel bei {t_.get_actor_location()} statt {u_achse(r, vorz)}")
            u_wand_steht(was)

        def u_hammer(vorz):   # Hammer auf die Tür
            def f():
                soll(bool(bau(welten()[0]).call_method("TryRotate", (st["tuer"],))), "Hammer: TryRotate Tür")
                u_seite("Hammer", vorz)
                if vorz < 0:
                    st["rahmen"].call_method("OpenDoor")
            return f

        def u_hammer_rahmen():
            r = st["rahmen"]
            soll(bool(bau(welten()[0]).call_method("TryRotate", (r,))), "Hammer: TryRotate Rahmen")
            soll(abs((r.get_actor_rotation().yaw - st["gier0"] - 180 + 180) % 360 - 180) < 1.0, f"Hammer auf den Rahmen: Gier {r.get_actor_rotation().yaw:.0f}, vorher {st['gier0']:.0f}")
            u_wand_steht("Hammer auf den Rahmen")

        def u_gast():   # Gast sieht Rahmen, Tür und Wand in derselben Lage
            w0, w1 = welten()
            for name_, a in (("Rahmen", st["rahmen"]), ("Tür", st["tuer"]), ("Wand", st["wand"])):
                g_ = sorted(unreal.GameplayStatics.get_all_actors_of_class(w1, a.get_class()), key=lambda x: (x.get_actor_location() - a.get_actor_location()).length())
                print(f"{TAG} {name_}: Wirt {[round(x) for x in a.get_actor_location().to_tuple()]} Gier {a.get_actor_rotation().yaw:.0f}, Gast {[round(x) for x in g_[0].get_actor_location().to_tuple()] if g_ else None} Gier {g_[0].get_actor_rotation().yaw if g_ else 0:.0f}")
                soll(bool(g_) and (g_[0].get_actor_location() - a.get_actor_location()).length() < 2.0 and abs((g_[0].get_actor_rotation().yaw - a.get_actor_rotation().yaw + 180) % 360 - 180) < 1.0, f"Gast: {name_} wie beim Wirt")

        def u_neu():   # Tür weg, mit gedrehter Vorschau neu setzen: nur die Tür wechselt die Seite
            soll(bool(bau(welten()[0]).call_method("TryRemove", (st["tuer"],))), "Tür aufgehoben")

        def u_neu2():
            k_setze("Tür", U_TUER, st["tf-1"], st["rahmen"])

        def u_neu3():
            r = st["rahmen"]
            st["tuer"] = k_steht("Tür")
            soll(st["tuer"] is not None and st["tuer"].get_attach_parent_actor() == r, "gedreht gesetzt: Tür hängt am Rahmen")
            if st["tuer"]:
                u_seite("gedreht gesetzt", -1)

        if TEIL == "tuer":
            zielen_ = [(6.2 + i * 0.2, u_ziel) for i in range(6)]
            STEPS = ([(4.0, lambda: grund(S)), (5.0, u1), (5.6, u2), (6.0, u_vorschau)] + zielen_ + [(7.6, u_lage("Mausrad 0", 1)), (7.8, u_rad), (8.2, u_setzen), (8.8, u_zu), (9.8, u_auf(1)),
                      (10.6, u_hammer(-1)), (11.6, u_auf(-1)), (13.6, u_gast if U_KOOP else (lambda: None)), (13.8, u_hammer(1)), (14.2, u_neu), (14.8, u_neu2), (15.4, u_neu3), (15.8, u_hammer_rahmen), (16.2, None)])

        # Teil „leistung <Stufe>“ (Plan Aufgabe 9 Schritt 1): Haus aus 3 × 3 Fundamenten mit zwei Geschossen, aus 10 m gemessen wie Tools/testkarte_v2/check_fps.py, verglichen mit derselben Stelle ohne Haus
        def h_setzen(form, tf, ziel):
            ok = bau(welten()[0]).call_method("FinishBuild", (unreal.load_asset(klasse(form)).generated_class(), unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, S)), tf, ziel))
            st["h_ok"] = st.get("h_ok", 0) + (1 if ok else 0)

        def h_rand():   # die 12 Außenseiten: Feld (i, j), Seite (dx, dy)
            return [(i, j, dx, dy) for i in (-1, 0, 1) for j in (-1, 0, 1) for dx, dy in ((150, 0), (-150, 0), (0, 150), (0, -150)) if abs(i * 300 + dx) > 300 or abs(j * 300 + dy) > 300]

        def h_feld(i, j):
            return st["fund_ort"] + unreal.Vector(300.0 * i, 300.0 * j, 0.0)

        def h_stellen():
            o = st["fund_ort"] + unreal.Vector(-1450.0, 0.0, 200.0)   # 10 m vor der Außenwand
            pc(welten()[0]).get_controlled_pawn().set_actor_location(o, False, True)
            pc(welten()[0]).set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))

        def h_mess_an():
            st["dts"] = []
            st["schub"] = unreal.register_slate_post_tick_callback(lambda dt: st["dts"].append(dt))

        def h_mess_aus(was):
            def f():
                unreal.unregister_slate_post_tick_callback(st.pop("schub"))
                d = sorted(st["dts"][2:])
                m = sum(d) / len(d)
                print(f"{TAG} Leistung {S} {was}: im Schnitt {1 / m:.0f} Bilder/s, langsamste 5 % {1 / d[int(len(d) * 0.95) - 1]:.0f} ({len(d)} Bilder)")
            return f

        def h_fund():
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if (i, j) != (0, 0):
                        h_setzen("foundation", unreal.Transform(location=h_feld(i, j)), None)

        def h_waende0():
            st["h_w"] = {}
            for n, (i, j, dx, dy) in enumerate(h_rand()):
                f = naechstes("foundation", h_feld(i, j), 5.0)
                tf = nach(f, "WallSocket", dx, dy)
                st["h_w"][(i, j, dx, dy)] = tf
                h_setzen(h_formen(n), tf, f)

        def h_formen(n):
            return ("doorway", "wallwindow", "wall")[n % 3]

        def h_decken():   # außen auf den Wänden, das Mittelfeld danach an der Nachbardecke
            st["h_d"] = {}
            for n, ((i, j, dx, dy), tf) in enumerate(st["h_w"].items()):
                if (i, j) not in st["h_d"]:
                    a = naechstes(h_formen(n), tf.translation, 5.0)
                    if a:
                        d_tf = nach(a, "CeilingSocket", -dx, -dy)
                        st["h_d"][(i, j)] = d_tf
                        h_setzen("ceiling", d_tf, a)

        def h_mitte():
            a = naechstes("ceiling", st["h_d"][(-1, 0)].translation, 5.0) if (-1, 0) in st["h_d"] else None
            if a:
                h_setzen("ceiling", nach(a, "CeilingSocket", 300, 0), a)

        def h_waende1():
            st["h_o"] = {}
            for n, (key, tf) in enumerate(st["h_w"].items()):
                a = naechstes(h_formen(n), tf.translation, 5.0)
                if a:
                    o_tf = min(punkte(a, "WallSocket"), key=lambda t: (t.translation - tf.translation - unreal.Vector(0, 0, 300)).length())
                    st["h_o"][key] = o_tf
                    h_setzen(h_formen(n), o_tf, a)

        def h_dach():   # Oberkante Ost und West, je Feld ein Dach, danach eine zweite Reihe die Schräge hinauf
            st["h_r"] = []
            for key, tf in st["h_o"].items():
                if abs(key[2]) == 150 and abs(key[0] * 300 + key[2]) > 300:
                    a = naechstes(h_formen(list(st["h_w"]).index(key)), tf.translation, 5.0)
                    if a:
                        r_tf = min(punkte(a, "RoofSocket"), key=lambda t: (t.translation - st["fund_ort"]).length())
                        st["h_r"].append(r_tf)
                        h_setzen("roof", r_tf, a)

        def h_dach2():
            for tf in st["h_r"]:
                a = naechstes("roof", tf.translation, 5.0)
                hinauf = [t for t in punkte(a, "RoofSocket") if t.translation.z > a.get_actor_location().z + 200] if a else []
                if hinauf:
                    h_setzen("roof", hinauf[0], a)

        def h_ende():
            n = sum(len([a for a in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], unreal.load_asset(klasse(f)).generated_class()) if (a.get_actor_location() - st["fund_ort"]).length() < 1200.0])
                    for f in ("foundation", "wall", "wallwindow", "doorway", "ceiling", "roof"))
            print(f"{TAG} Leistung {S}: Haus aus {n} Teilen steht ({st.get('h_ok', 0)} FinishBuild erfolgreich)")
            soll(n >= 40, f"Haus {S} ist vollständig genug zum Messen: {n} Teile")

        if TEIL == "leistung":
            if S not in ("Holz", "Stein"):
                raise RuntimeError(f"{TAG}: leistung Holz oder Stein")
            STEPS = [(4.0, lambda: grund(S)), (4.2, h_stellen), (7.0, h_mess_an), (10.0, h_mess_aus("ohne Haus")), (10.2, h_fund), (11.2, h_waende0), (12.2, h_decken), (13.2, h_mitte), (14.2, h_waende1), (15.2, h_dach), (15.7, h_dach2),
                     (16.2, h_stellen), (19.0, h_mess_an), (22.0, h_mess_aus("mit Haus")), (22.2, h_ende), (22.5, None)]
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
    elif TEIL == "steinbank":   # 02.11. Handtest Punkt 3: Stein-Weideteile erst ab Holz 2 (Stufe 1: Steinmetzbank leer), Kontrollbild des Fensters mit den Symbolen
        WEIDE = ("Ash_Recipe_Zaun_Stein", "Ash_Recipe_ZaunTor_Stein", "Ash_Recipe_ZaunPfosten_Stein", "Ash_Recipe_Build_Stone_Wall")
        B_PROF = unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshProfessions").generated_class()

        def b_kennt(erwartet):
            def f():
                p_ = pc(welten()[0]).get_controlled_pawn().get_component_by_class(B_PROF)
                for n in WEIDE:
                    soll(bool(p_.call_method("KnowsRecipe", (unreal.Name(n),))) == erwartet, f"{n}: gelernt {not erwartet and 'nein' or 'ja'} bei Holz {2 if erwartet else 1}")
            return f

        def b_stufe2():
            w = welten()[0]
            unreal.SystemLibrary.execute_console_command(w, "ke * AshTestBeruf Holz 2", pc(w))

        def b_oeffnen():
            w = welten()[0]
            bank = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "V2_Steinmetzbank")
            unreal.GameplayStatics.get_player_pawn(w, 0).set_actor_location_and_rotation(bank.get_actor_location() + bank.get_actor_right_vector() * -200.0 + unreal.Vector(0, 0, 120), unreal.Rotator(roll=0, pitch=0, yaw=bank.get_actor_rotation().yaw + 90), False, True)
            bank.call_method("TryInteract_BPI", (True, pc(w)))

        BILD = lambda: unreal.SystemLibrary.execute_console_command(welten()[0], "Shot showui")
        STEPS = ([(6.0, b_kennt(False)), (6.2, b_oeffnen), (8.0, BILD), (9.5, None)] if "leer" in sys.argv   # Stufe 1: Fenster der Steinmetzbank mit leerer Liste
                 else [(6.0, b_kennt(False)), (6.2, b_stufe2), (9.0, b_kennt(True)), (9.2, b_oeffnen), (11.0, BILD), (12.5, None)])
    elif TEIL == "kisten":   # 28.10. S7even: je Stufe eine Kiste mit allen Teilen, höhere Stückzahlen (Inhalt Tools/gen_build_items.py)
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
    elif TEIL == "kistenladen":   # 03.11. Handtest Punkt 13 (S7even: nach Speichern und Laden zeigen alle Kisten denselben Inhalt): jede Kiste behält ihre Beuteliste,
        # eine geöffnete ihren Inhalt, eine ungeöffnete füllt sich nach dem Laden aus der eigenen Liste (Tools/setup_kiste_beuteliste.py)
        SESSION = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session").generated_class()
        FIGUR = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
        KISTE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1").generated_class()
        LISTEN = {r["---"]: set(re.findall(r'RowName=""?([A-Za-z0-9_]+)', r["LootItems"])) for r in csv.DictReader(open("G:/Game/Tools/ash_tables/DT_LootLists.csv", encoding="utf-8"))}

        def l_kisten():
            return unreal.GameplayStatics.get_all_actors_of_class(welten()[0], KISTE)

        def l_zeile(k):
            return str(k.get_editor_property("LootHandle").row_name)

        def l_inhalt(k):
            cc = next(c for c in k.get_components_by_class(unreal.ActorComponent) if c.get_name() == "ContainerComponent")
            drin = {}
            for it in cc.get_editor_property("Items"):
                t_ = it.export_text()
                m, n = re.search(r'RowName="([^"]+)"', t_), re.search(r"Amount_[^=]*=(\d+)", t_)
                if m and n and int(n.group(1)) > 0 and m.group(1) != "None":
                    drin[m.group(1)] = drin.get(m.group(1), 0) + int(n.group(1))
            return drin

        def l_naechste(ort):
            r = sorted(l_kisten(), key=lambda a: (a.get_actor_location() - ort).length())
            return r[0] if r and (r[0].get_actor_location() - ort).length() < 5.0 else None

        def l1():   # Stand vor dem Speichern; eine Kiste füllen (Interaktion ohne Loslassen wie ESRPG beim ersten Drücken)
            ks = l_kisten()
            st["vor"] = [(k.get_actor_location(), l_zeile(k)) for k in ks]
            print(f"{TAG} {len(ks)} Kisten, Listen {sorted({z for _, z in st['vor']})[:8]} …")
            soll(len({z for _, z in st["vor"]}) > 1, "Kisten haben verschiedene Beutelisten")
            eigen = [k for k in ks if l_zeile(k).startswith("Ash_Debug") and not k.get_editor_property("LootWasAdded")]
            st["offen"], st["zu"] = eigen[0].get_actor_location(), eigen[1].get_actor_location()
            eigen[0].call_method("TryInteract_BPI", (False, pc(welten()[0])))   # Drücken füllt, Loslassen öffnet (wie E im Spiel)
            eigen[0].call_method("TryInteract_BPI", (True, pc(welten()[0])))

        def l2():
            k = l_naechste(st["offen"])
            st["inhalt"] = l_inhalt(k)
            soll(bool(st["inhalt"]), f"geöffnete Kiste {l_zeile(k)} gefüllt: {len(st['inhalt'])} Gegenstände")
            s = st["save"] = unreal.GameplayStatics.create_save_game_object(SESSION)
            print(f"{TAG} gespeichert", unreal.GameplayStatics.get_game_instance(welten()[0]).call_method("SaveLevelData", (s,)))

        def l3():
            s, w = st["save"], welten()[0]
            gefunden, daten = s.call_method("GetLevelData", (s.get_editor_property("CurrentLevel"),))
            soll(bool(gefunden), "Speicherstand hat Daten dieser Karte")
            unreal.GameplayStatics.get_game_instance(w).call_method("LoadLevelData", (s, daten))
            if not pc(w).get_controlled_pawn():
                figuren = unreal.GameplayStatics.get_all_actors_of_class(w, FIGUR)
                if figuren:
                    pc(w).possess(figuren[0])

        def l4():
            falsch = []
            for ort, zeile in st["vor"]:
                k = l_naechste(ort)
                if not k or l_zeile(k) != zeile:
                    falsch.append((zeile, l_zeile(k) if k else None))
            soll(not falsch, f"nach dem Laden: {len(st['vor']) - len(falsch)} von {len(st['vor'])} Kisten mit eigener Liste" + (f", falsch {falsch[:4]}" if falsch else ""))
            k = l_naechste(st["offen"])
            soll(k is not None and l_inhalt(k) == st["inhalt"], f"geöffnete Kiste: Inhalt wie vorher ({len(l_inhalt(k)) if k else 0} von {len(st['inhalt'])})")
            z = l_naechste(st["zu"])
            if z:
                z.call_method("TryInteract_BPI", (False, pc(welten()[0])))   # Drücken füllt, Loslassen öffnet (wie E im Spiel)
                z.call_method("TryInteract_BPI", (True, pc(welten()[0])))
                st["zu_k"] = z

        def l5():
            z = st.get("zu_k")
            drin = l_inhalt(z) if z else {}
            erlaubt = LISTEN.get(l_zeile(z), set()) if z else set()
            soll(bool(drin) and set(drin) <= erlaubt, f"ungeöffnete Kiste {l_zeile(z) if z else None} füllt sich nach dem Laden aus der eigenen Liste: {sorted(drin)[:4]}")

        STEPS = [(5.0, l1), (5.6, l2), (6.4, l3), (8.4, l4), (9.0, l5), (9.5, None)]
    else:
        raise RuntimeError(f"{TAG}: unbekannter Teil {TEIL}")
    VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"]))
    SPIELER = 2 if TEIL in ("koop", "koopbau") or "koop" in sys.argv[2:] else 1
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": SPIELER, "PlayNetMode": "PIE_ListenServer"})))

    def bereit():   # Karte geladen, jede Welt hat ihre Figur: zwei Spieler brauchen dafür je nach Karte verschieden lang
        ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
        return len(ws) >= SPIELER and all(pc(w) and pc(w).get_controlled_pawn() for w in ws)

    def aufraeumen():
        if "schub" in st:
            unreal.unregister_slate_post_tick_callback(st.pop("schub"))
        cfg.call_method("SetSectionProperties", (*SEC, VORHER))
        for a in [a for a in eas.get_all_level_actors() if "AshPruefHaus" in [str(x) for x in a.tags]]:
            unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")

    def takt(dt):
        try:
            st["t"] += dt
            if "bereit" not in st:   # ab hier zählt die Zeit der Schritte; nach einer Minute Warten läuft die Prüfung trotzdem los und meldet den Fehler
                if st["t"] < 60.0 and not bereit():
                    return
                st["bereit"], st["t"] = True, 0.0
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
