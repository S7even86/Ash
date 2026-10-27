# 27.10. Essen-Umzug Aufgabe 5 (docs/superpowers/plans/2026-10-27-essen-umzug.md): Wachstumsstufen der ESRPG-Feldpflanzen auf
# Ultimate Farming. Setzt in BP_Building_Plant_<Pflanze> die Standardwerte Stage1Mesh/Stage2Mesh/Stage3Mesh/CollectedMesh
# (nur diese, CanRespawn/Zeiten bleiben) und in DT_BuildingObjects die Vorschau „StaticMesh“ (reife Stufe).
# Stufe 3 und „geerntet“ hat S7even gewählt (Lager-Karte L_Sichtung_13_Essen), Stufe 1/2 sind Vorschläge für den Handtest.
# Kürbis: kein Setzling im Paket -> Stufe 1/2 = Ranke ohne Frucht (SM_Pumpkin_A_Harvested).
# Aufruf im laufenden Ash-Editor (kein Play): ue_remote.py "G:/Game/Tools/essen_pflanzen.py [--dry] [--kollision]" --project Ash
#   --kollision: nur die Kollision der Pflanzenmodelle auf „Complex as Simple“ stellen (BPs und Tabelle bleiben unberührt)
import os
import sys
import time
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH essen_pflanzen: Play läuft")
dry = "--dry" in sys.argv
BP = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Farming/BP_Building_Plant_"
UF = "/Game/Vendor/UltimateFarming/Meshes/"
PLAN = {   # Pflanze: (Stufe 1, Stufe 2, Stufe 3, geerntet oder None = bleibt wie live), Lager-Nummern im Kommentar
    "Corn": ("SM_Corn_Starter", "SM_Corn_C", "SM_Corn_B", "SM_Corn_B_Harvested"),                        # 330, 328, 326, 327
    "Beet": ("SM_Turnip_Starter", "SM_Turnip_C", "SM_Turnip_A", None),                                   # 524, 523, 521 (Rübe)
    "Pumpkin": ("SM_Pumpkin_A_Harvested", "SM_Pumpkin_A_Harvested", "SM_Pumpkin_A", "SM_Pumpkin_A_Harvested"),  # 461, 461, 460, 461
    "Pepper": ("SM_Pepper_Starter", "SM_Pepper_A_Flower", "SM_Pepper_A", "SM_Pepper_A_Harvested"),       # 446, 438, 437, 439
    "Cabbage": ("SM_Cabbage_Starter", "SM_Cabbage_C", "SM_Cabbage_A", None),                             # 297, 296, 294
}
FELDER = ("Stage1Mesh", "Stage2Mesh", "Stage3Mesh", "CollectedMesh")
# S7even 27.10.: Mais und Kürbis wachsen nach wie die Paprika (150 s), so lange bleibt das Geerntet-Modell stehen
NACHWACHSEN = {"Corn": 150.0, "Pumpkin": 150.0}
eal = unreal.EditorAssetLibrary
# 27.10. (S7even: „ich kann die reifen Pflanzen nicht ernten“): die Ultimate-Farming-Modelle haben keine einfache Kollision,
# ESRPG findet die Pflanze zum Ernten aber über sie. Die automatische Box war viel größer als die Pflanze („Kollision passt nicht“);
# S7even hat SM_Corn_B von Hand auf „Use Complex Collision As Simple“ gestellt -> das gilt jetzt für alle Pflanzenmodelle
# (Kollision = sichtbares Modell; eine vorhandene Box bleibt liegen, wird damit aber nicht benutzt).
# Liegt im git-ignorierten Vendor-Ordner: nach einem Neu-Import von Ultimate Farming „--kollision“ erneut laufen lassen.
KOMPLEX = unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
for m in sorted({m for p in PLAN.values() for m in p if m}):
    mesh = unreal.load_asset(UF + m)
    bs = mesh.get_editor_property("body_setup")
    if bs.get_editor_property("collision_trace_flag") == KOMPLEX:
        continue
    print(f"ASH essen_pflanzen Kollision {m}: {str(bs.get_editor_property('collision_trace_flag')).split('.')[-1]} -> Complex as Simple")
    if not dry:
        mesh.modify()
        bs.modify()
        bs.set_editor_property("collision_trace_flag", KOMPLEX)
        eal.save_asset(mesh.get_path_name(), only_if_is_dirty=False)
if "--kollision" in sys.argv:
    raise SystemExit(0)
dirty = {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()}
fehler = [f"{UF}{m}" for p in PLAN.values() for m in p if m and not eal.does_asset_exist(UF + m)]
fehler += [BP + n for n in PLAN if BP + n in dirty]   # fremde ungespeicherte Änderung am BP -> nicht anfassen
if fehler:
    raise RuntimeError(f"ASH essen_pflanzen: fehlt oder ungespeichert {fehler}")
for n, meshes in PLAN.items():
    bp = unreal.load_asset(BP + n)
    cdo = unreal.get_default_object(bp.generated_class())
    for feld, m in zip(FELDER, meshes):
        if m is None:
            continue
        alt = cdo.get_editor_property(feld)
        print(f"ASH essen_pflanzen {n}.{feld}: {alt.get_name() if alt else None} -> {m}")
        if not dry:
            cdo.set_editor_property(feld, unreal.load_asset(UF + m))
    if n in NACHWACHSEN:
        print(f"ASH essen_pflanzen {n}: CanRespawn {cdo.get_editor_property('CanRespawn')} -> True, "
              f"RespawnTime {cdo.get_editor_property('RespawnTime')} -> {NACHWACHSEN[n]}")
        if not dry:
            cdo.set_editor_property("CanRespawn", True)
            cdo.set_editor_property("RespawnTime", NACHWACHSEN[n])
    if not dry:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        print(f"ASH essen_pflanzen {n}: gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")
bo = Table("DT_BuildingObjects")
for n, meshes in PLAN.items():
    row = f"Building_Farming_Plant_{n}"
    neu = f"/Script/Engine.StaticMesh'{UF}{meshes[2]}.{meshes[2]}'"
    print(f"ASH essen_pflanzen {row}.StaticMesh: {bo.rows[row]['StaticMesh'].split('.')[-1]} -> {meshes[2]}")
    if bo.rows[row]["StaticMesh"] != neu:
        bo.upsert(row, {"StaticMesh": neu})
if not dry and bo.touched:
    path = os.path.join(HERE, "backup", f"DT_BuildingObjects_Pflanzen_{time.strftime('%Y%m%d_%H%M%S')}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=bo.header, lineterminator="\n")
        w.writeheader()
        w.writerows([bo.before[k] for k in sorted(bo.touched)])
    print(f"ASH Sicherung {path}")
    bo.commit()
print(f"ASH essen_pflanzen {'--dry: nichts eingespielt' if dry else 'fertig'}")
