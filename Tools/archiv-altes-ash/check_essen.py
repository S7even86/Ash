# 28.10. Essen-Umzug D11 (docs/superpowers/plans/2026-10-27-essen-umzug.md): Prüfung ohne Play. Je Essens-/Anbauzeile eigenes Bodenmodell
# (ash_meshes.csv, Hinweis „Essen-Umzug“) und eigenes Symbol, Rezept gekochtes Ei, Beute (wilde Feldfrüchte, Test-Kiste), Verderben
# (docs/reference/essen-werte.md), Kollision der Pflanzenmodelle „Complex as Simple“, Beete und Futterstellen (Tabelle + BP).
# Sperrliste und wilde Sammelpflanzen prüfen eigene Werkzeuge: node Tools/check_disabled.mjs, pflanzen_setup.py pruefen.
# Aufruf: ue_remote.py "G:/Game/Tools/check_essen.py" --project Ash   (kein Play)  -> ASH-ESSENCHECK PASSED/FAILED
import csv
import io
import re
import unreal

TAG = "ASH-ESSENCHECK"
DTP = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
FARM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Farming/BP_Building_"
eal = unreal.EditorAssetLibrary
fehler = []


def err(t):
    fehler.append(t)
    print(f"{TAG} FEHLER {t}")


def tabelle(name):
    dt = unreal.load_asset(DTP + name)
    return {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}


items, bauten, rezepte, beute = tabelle("DT_Items"), tabelle("DT_BuildingObjects"), tabelle("DT_Blueprints"), tabelle("DT_LootLists")
# 1. Bodenmodell + Symbol
zeilen = {r["row"]: r["drop"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_meshes.csv", encoding="utf-8"))
          if "Essen-Umzug" in r["note"] or "Tränke 28.10." in r["note"]}
# 28.10. Tränke Stufe 2/3: neue Zeilen mit eigenem Bodenmodell (ash_items_slice.csv, Spalte use_ability)
zeilen.update({r["row"]: r["drop_mesh"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_items_slice.csv", encoding="utf-8")) if r.get("use_ability")})
zeilen["Ash_Egg_Cooked"] = "/Game/Ash/Items/Food/Egg/SM_AshEggCooked_001"
for z, mesh in zeilen.items():
    r = items.get(z)
    if r is None:
        err(f"{z}: fehlt in DT_Items")
        continue
    if not eal.does_asset_exist(mesh) or f"'{mesh}." not in r["StaticMeshes"]:
        err(f"{z}: Bodenmodell {r['StaticMeshes'][-60:]} statt {mesh.split('/')[-1]}")
    if f"T_AshIcon_{z}." not in r["Icon"] or not eal.does_asset_exist(f"/Game/Ash/UI/Icons/T_AshIcon_{z}"):
        err(f"{z}: Symbol {r['Icon'][-50:]}")
    # 28.10.: ein Rest Bau-Skalierung (0,42) ließ den Mais im Spiel schrumpfen, seine Kollisionskiste schwebte darüber (nicht aufhebbar)
    m = unreal.load_asset(mesh)
    if m is None:
        continue
    s = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_lod_build_settings(m, 0).get_editor_property("build_scale3d")
    if max(abs(s.x - 1), abs(s.y - 1), abs(s.z - 1)) > 1e-3:
        err(f"{z}: Bau-Skalierung {s.x:.2f} statt 1")
    b = m.get_bounding_box()
    for k in m.get_editor_property("body_setup").get_editor_property("agg_geom").get_editor_property("box_elems"):
        c = [float(v) for v in re.search(r"Center=\(X=([-\d.]+),Y=([-\d.]+),Z=([-\d.]+)\)", k.export_text()).groups()]
        mitte = (b.min + b.max) * 0.5
        if max(abs(c[0] - mitte.x), abs(c[1] - mitte.y), abs(c[2] - mitte.z)) > 0.1 * max(b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z):
            err(f"{z}: Kollisionskiste liegt neben dem Modell (Mitte z {c[2]:.1f} statt {mitte.z:.1f})")
    if r.get("UseAbilityClass") is not None and z.startswith("Ash_") and "Potion" in z and f"BP_Ability_ChangeState_{z}." not in r["UseAbilityClass"]:
        err(f"{z}: Wirkung {r['UseAbilityClass'][-60:]} statt BP_Ability_ChangeState_{z}")
# 2. Rezept und Beute
if "Ash_Recipe_CookedEgg" not in rezepte or "Ash_Egg_Cooked" not in rezepte["Ash_Recipe_CookedEgg"]["ResultItems"]:
    err("Rezept Ash_Recipe_CookedEgg fehlt oder ergibt kein gekochtes Ei")
for b in ("Ash_Wild_Corn", "Ash_Wild_Turnip", "Ash_Wild_Pumpkin", "Ash_Wild_Pepper", "Ash_Wild_Cabbage", "Ash_Debug_Essen"):
    if b not in beute:
        err(f"Beute {b} fehlt")
# 3. Verderben (Vorschlag 28.10.)
for z, sek in {"Usable_RawMeat": 1200, "Usable_Fish_1": 1200, "Usable_Fish_2": 1200, "Usable_CookedMeat": 2400, "Usable_CookedFish_1": 2400,
               "Usable_CookedFish_2": 2400, "Usable_BurnedMeat": 2400}.items():
    r = items[z]
    if r["CanDecay"] != "True" or abs(float(r["DecayTime"]) - sek) > 1 or 'RowName="Usable_SpoiledMeat"' not in r["DecayItem"]:
        err(f"{z}: verdirbt {r['CanDecay']} {r['DecayTime']} -> {r['DecayItem'][-30:]} statt {sek} s -> verdorbenes Fleisch")
# 4. Kollision der Pflanzenmodelle (essen_pflanzen.py PLAN)
src = open("G:/Game/Tools/essen_pflanzen.py", encoding="utf-8").read()
ns = {}
exec(re.search(r"^PLAN = \{.*?^\}", src, re.S | re.M).group(0), ns)
for m in sorted({m for p in ns["PLAN"].values() for m in p if m}):
    bs = unreal.load_asset("/Game/Vendor/UltimateFarming/Meshes/" + m).get_editor_property("body_setup")
    if bs.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        err(f"{m}: Kollision nicht Complex as Simple (essen_pflanzen.py --kollision)")
# 5. Beete und Futterstellen
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary


def vorlage(bp, name):
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None and o.get_name().replace("_GEN_VARIABLE", "") == name:
            o = sdl.get_object_for_blueprint(d, bp)
            return o.static_mesh.get_name() if o.static_mesh else None


def name(o):
    return o.get_name() if o else None


for g in ("Small", "Medium", "Large"):
    want = f"SM_AshCropPlot_{g}"
    if f"{want}'" not in bauten[f"Building_Farming_CropPlot_{g}"]["StaticMesh"]:
        err(f"Beet {g}: Tabellenmodell {bauten[f'Building_Farming_CropPlot_{g}']['StaticMesh'][-40:]}")
    bp = unreal.load_asset(FARM + f"CropPlot_{g}")
    cdo = unreal.get_default_object(bp.generated_class())
    ist = (vorlage(bp, "StaticMesh"), vorlage(bp, "FertilizedMesh"), name(cdo.get_editor_property("MainSourceMaterial")),
           name(cdo.get_editor_property("FertilizedSourceMaterial")))
    soll = (want, want + "_Fertilized", "MI_AshCropPlot_Soil", "MI_AshCropPlot_Fertilized")
    if ist != soll:
        err(f"Beet {g}: BP {ist} statt {soll}")
for g in ("PigFeeder", "ChickenFeeder"):
    if f"SM_Ash{g}_Empty'" not in bauten[f"Building_Farming_{g}"]["StaticMesh"]:
        err(f"{g}: Tabellenmodell {bauten[f'Building_Farming_{g}']['StaticMesh'][-40:]}")
    bp = unreal.load_asset(FARM + g)
    cdo = unreal.get_default_object(bp.generated_class())
    ist = (vorlage(bp, "StaticMesh"), name(cdo.get_editor_property("EmptyMesh")), name(cdo.get_editor_property("FoodMesh")))
    if ist != (f"SM_Ash{g}_Empty", f"SM_Ash{g}_Empty", f"SM_Ash{g}_Full"):
        err(f"{g}: BP {ist}")
print(f"{TAG} {len(zeilen)} Zeilen, {'PASSED' if not fehler else f'FAILED ({len(fehler)})'}")
