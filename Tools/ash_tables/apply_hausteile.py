# Kapitel Bauen (Plan docs/superpowers/plans/2026-10-27-bauteile-house-forge.md, Aufgabe 6 Schritt 4): schreibt aus Tools/hausteile_plan.py
#   DT_BuildingObjects: je House-Forge-Teil die Bauzeile (neu als Kopie von Building_Modular_Wall, vorhandene werden überschrieben) mit
#     Handle, Name, Klasse BP_AshBuild_<Teil>, Symbol, Modell, Korrektur (nie neutral), Haltbarkeit, Setzen kostenlos, Aufwerten, Pickup
#   DT_Blueprints: Aufwertkosten (Modular_Stone_* der alten Teile, neu Ash_Upgrade_<Stufe>_<Teil>), Name/Symbol vom Ziel-Gegenstand
# Alle Spalten werden ausdrücklich gesetzt (die Vorlagenkopie brächte sonst Upgrade-Spalten der Wand mit). Sicherung beider Tabellen.
# Vorher: apply_items.py (Gegenstände), setup_hausteile.py (Klassen). Danach: apply_recipes.py, apply_build_items.py.
# Aufruf (Editor offen, kein Play, keine ungespeicherten Tabellen): ue_remote.py "G:/Game/Tools/ash_tables/apply_hausteile.py [--dry]" --project Ash --timeout 300
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
exec(open("G:/Game/Tools/archiv-altes-ash/building_meshes_plan.py", encoding="utf-8").read())   # mesh_ref, class_ref, transform_text
exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH apply_hausteile"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
schmutzig = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if "/DataTables/DT_" in p.get_name()]
if schmutzig:   # Table.revert lädt bei Fehlern neu – ungespeicherte fremde Tabellenänderungen gingen verloren (CLAUDE.md)
    raise RuntimeError(f"{TAG}: ungespeicherte Tabellen {schmutzig} – erst klären, nichts geändert")
dry = "--dry" in sys.argv
LEER_BP = handle(BPS_REF, "")
LEER_BO = handle(BUILD_REF, "")

bo, bps = Table("DT_BuildingObjects"), Table("DT_Blueprints")
vorlage_bo, vorlage_up = bo.before["Building_Modular_Wall"], bps.before["Modular_Stone_Wall"]
fehlt = [klasse(f) for f in FORMEN if not unreal.EditorAssetLibrary.does_asset_exist(klasse(f))]
gegenstaende = {str(n) for n in LIB.get_data_table_row_names(unreal.load_asset(P + "DT_Items"))}
fehlt += [gegenstand(f, s) for f, s in teile() if gegenstand(f, s) not in gegenstaende]
if fehlt:
    raise RuntimeError(f"{TAG}: fehlt {fehlt[:8]} … ({len(fehlt)}) – erst setup_hausteile.py bzw. apply_items.py")
neu_bo, neu_up, geaendert = [], [], set()
for f, s in teile():
    r, i, z, up = bauzeile(f, s), gegenstand(f, s), naechste(f, s), aufwertzeile(f, s)
    alt = bo.before.get(r)
    row = dict(alt or vorlage_bo)
    row.update({"Handle": handle(BUILD_REF, r), "Name": text(f"{r}.Name", name(f, s)), "Description": text(f"{r}.Desc", name(f, s)),
                "Class": class_ref(klasse(f)), "Icon": icon(f"/Game/Ash/UI/Icons/T_AshIcon_{i}"), "StaticMesh": mesh_ref(modell(f, s)),
                "DestructibleClass": "None", "MaxDurability": f"{haltbarkeit(f, s):.6f}", "CanBeDamaged": "True", "UseMeshSockets": "False",
                "CorrectMeshTransform": transform_text(*korrektur(f, s), unreal), "BuildingBlueprint": LEER_BP,
                "UpgradeObject": handle(BUILD_REF, bauzeile(*z)) if z else LEER_BO, "UpgradeBlueprint": handle(BPS_REF, up) if up else LEER_BP,
                "RepairBlueprint": LEER_BP, "RotateByNormal": "False", "Handles": f'(("Pickup", {handle(ITEMS_REF, i)}))'})
    if alt is None or any(row[k] != alt.get(k) for k in row):
        if alt is None:
            neu_bo.append(r)
        else:
            geaendert.add(r)
        if not dry:
            bo.upsert(r, row)
    if up:
        ziel = gegenstand(*z)
        u_alt = bps.before.get(up)
        u = dict(u_alt or vorlage_up)
        req = "(" + ",".join(stack(k, n) for k, n in aufwertkosten(f, s).items()) + ")"
        u.update({"ID": up, "RequiredItems": req})
        if u_alt is None:   # neue Aufwertzeile: Name/Text/Symbol vom Ziel-Gegenstand, kein Ergebnis
            u.update({"Name": text(f"{up}.Name", name(*z)), "Description": text(f"{up}.Desc", f"Aufwerten zu {name(*z)}"),
                      "Icon": icon(f"/Game/Ash/UI/Icons/T_AshIcon_{ziel}"), "ResultItems": "", "RequiredTime": "0.000000", "Experience": "0.000000"})
        if u_alt is None or any(u[k] != u_alt.get(k) for k in u):
            if u_alt is None:
                neu_up.append(up)
            else:
                geaendert.add(up)
            if not dry:
                bps.upsert(up, u)
print(f"{TAG}: Bauzeilen neu {len(neu_bo)}, Aufwertzeilen neu {len(neu_up)}, geändert {len(geaendert)}{' (nur Anzeige)' if dry else ''}")
if dry or not (neu_bo or neu_up or geaendert):
    raise SystemExit(0)
os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
stempel = time.strftime("%Y%m%d_%H%M%S")
for t in (bo, bps):
    pfad = os.path.join(HERE, "backup", f"{t.name}_Hausteile_{stempel}.csv")
    with open(pfad, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=t.header, lineterminator="\n")
        w.writeheader()
        w.writerows(t.before.values())
    print(f"{TAG}: Sicherung {pfad}")
for t in (bo, bps):
    if t.touched:
        t.commit()
        pkg = t.dt.get_outermost().get_name()
        if pkg in [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]:   # Lehre 27.10.: „gespeichert“ gemeldet, Datei alt
            if not unreal.EditorAssetLibrary.save_asset(pkg, only_if_is_dirty=False):
                raise RuntimeError(f"{TAG}: {t.name} ließ sich nicht speichern")
print(f"{TAG} fertig")
