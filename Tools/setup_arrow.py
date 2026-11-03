# Paket 7c Task 4: Pfeil. Legt in /Game/Ash/Items/Arrow zwei BPs an (fehlende nur), setzt Modelle und die Geschoss-Zeile.
#   BP_AshArrowProjectile – Kind von ESRPG BP_Projectile_Arrow; Aufprall (Bruch oder Stecken) aus Tools/add_arrow.mjs
#   BP_AshArrowBroken     – Bruchstück (nur Anblick), repliziert, 30 s Lebensdauer
# Steckender Pfeil = ESRPGs BP_Item wie bisher (Vorab-Test 7c: Physik aus bei statischem Treffer), Modell aus DT_Items „Drop“ –
# darum keine eigene Gegenstands-Klasse (Ruling Task 4).
# DT_Projectiles.Ammo_Bow_Arrow: Klasse = BP_AshArrowProjectile, Modell im Flug = ARROW.mesh (Sicherung, übrige Zeilen geprüft).
# Sehnen-Pfeil (NOCK): Bauteil „Arrow“ im BP_AshBow auf ARROW.mesh.
# Aufruf: ue_remote.py G:/Game/Tools/setup_arrow.py --project Ash --timeout 300   (Editor offen, kein Play)
import unreal
TAG = "ASH-ARROW"
exec(open("G:/Game/Tools/weapons_7c_werte.py", encoding="utf-8").read())
src = open("G:/Game/Tools/setup_item_bps.py", encoding="utf-8").read()
exec(src.split("ut_changes = {}")[0])            # Helfer: make_bp, comps_of, own, set_rows, STAMP, eal, sds, sdl (und Play-Prüfung)
E = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects"
D = "/Game/Ash/Items/Arrow"


def mesh_cell(path):
    return f"/Script/Engine.StaticMesh'{path}.{path.split('/')[-1]}'"


proj, _ = make_bp(f"{D}/BP_AshArrowProjectile", f"{E}/Projectiles/Presets/BP_Projectile_Arrow")
if not eal.does_asset_exist(f"{D}/BP_AshArrowBroken"):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.Actor)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshArrowBroken", D, None, f)
broken = unreal.load_asset(f"{D}/BP_AshArrowBroken")
comps = comps_of(broken)
if "AshMesh" not in comps:
    h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=sds.k2_gather_subobject_data_for_blueprint(broken)[0],
                                                                 new_class=unreal.StaticMeshComponent, blueprint_context=broken))
    sds.rename_subobject(h, unreal.Text("AshMesh"))
    comps = comps_of(broken)
m = own(broken, comps, "AshMesh")
m.set_editor_property("static_mesh", unreal.load_asset(ARROW["broken"][0]))
m.set_editor_property("relative_rotation", unreal.Rotator(**ARROW["rot"]))
m.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
cdo = unreal.get_default_object(broken.generated_class())
cdo.set_editor_property("replicates", True)
cdo.set_editor_property("initial_life_span", 30.0)
nb = unreal.load_asset(NOCK["bp"])
own(nb, comps_of(nb), NOCK["component"]).set_editor_property("static_mesh", unreal.load_asset(ARROW["mesh"]))
unreal.BlueprintEditorLibrary.compile_blueprint(nb)
print(f"{TAG} {nb.get_name()} Sehnen-Pfeil gespeichert {eal.save_loaded_asset(nb, only_if_is_dirty=False)}")
# Werte der Aufprall-Logik (Variablen legt Tools/add_arrow.mjs an; S7even 10.10.: Bruch 10 % Wand / 25 % Figur, steckt 10 min)
pc = unreal.get_default_object(proj.generated_class())
# Pfeilarten (Werkzeug-Leiter 11.10.): Schadens-Faktor je Pfeil, Feuerstein = 1 (Holz 8 / Feuerstein 12 / Eisen 18 / Stahl 24 im Verhältnis)
exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
ARROW_FACTORS = schaden_gruppe("BP_AshArrowProjectile", "Faktor_")   # Ammo_Arrow_Wood / Ammo_Arrow / Ammo_Arrow_Iron / Ammo_Arrow_Steel
for k, v in (("BreakChanceWorld", schaden("BP_AshArrowProjectile", "BreakChanceWorld")), ("BreakChanceCharacter", schaden("BP_AshArrowProjectile", "BreakChanceCharacter")), ("StuckLifetime", 600.0), ("StuckDepth", 16.0),   # Tiefe: Handtest 10.10.
             ("ArrowNames", [unreal.Name(n) for n in ARROW_FACTORS]), ("ArrowFactors", list(ARROW_FACTORS.values()))):
    try:
        pc.set_editor_property(k, v)
    except Exception:
        print(f"{TAG} {k} fehlt noch – erst Tools/add_arrow.mjs, dann dieses Skript erneut")
for bp in (proj, broken):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {bp.get_name()} gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")
q = ARROW["rot"]
set_rows("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Projectiles", {"Ammo_Bow_Arrow": {
    "ProjectileClass": f"/Script/Engine.BlueprintGeneratedClass'{D}/BP_AshArrowProjectile.BP_AshArrowProjectile_C'",
    "StaticMesh": mesh_cell(ARROW["mesh"]), "CollisionMesh": mesh_cell(ARROW["mesh"]),
    "RelativeRotation": f"(Pitch={q['pitch']:.6f},Yaw={q['yaw']:.6f},Roll={q['roll']:.6f})"}})
