# Prüfung Kapitel Bauen (Plan docs/superpowers/plans/2026-10-27-bauteile-house-forge.md) gegen Tools/hausteile_plan.py.
# Urteil: ASH-HAUSTEILE PASSED / FAILED (<Teil>, n Fehler).
#   klassen  (ohne Play): je Form BP_AshBuild_<Teil> mit Eltern, Modell (House Forge), Replikation, SocketName, Andockpunkte (Lage, Tags),
#            SnapSettings je Ash-Dock, Baukollision/Stützpunkte laut KOLLISION/STUETZE
#   tabelle  (ohne Play): je Teil Gegenstand, Bauzeile (Klasse, Modell, Korrektur nicht neutral, Haltbarkeit, Pickup, Aufwerten), Rezept,
#            Liste, Aufwertkosten, Fenster-Gruppe (WBP_AshHUD.GroupOf), Sperrliste
# Aufruf: ue_remote.py "G:/Game/Tools/check_hausteile.py klassen|tabelle [form,form]" --project Ash --timeout 300   (Editor offen, kein Play)
import csv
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


{"klassen": klassen, "tabelle": tabelle}[TEIL]()
for e in fehler[:60]:
    print(f"{TAG} FEHLER {e}")
print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({TEIL}, {len(fehler)} Fehler)")
