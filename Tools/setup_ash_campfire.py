# Lagerfeuer mit Feuerschaden für jedes Lagerfeuer (03.10.2026, S7even: „direkt im BP vom Lagerfeuer einbauen, dass es bei
# jedem so ist“). Wie beim Bett (BP_AshBed): eigenes Kind des ESRPG-Lagerfeuers, die ESRPG-Bautabelle baut das Kind.
#   /Game/Ash/Items/BP_AshCampfire   Kind von BP_Building_Campfire + Kugel „FireDamage“ (Radius 65 cm, 40 cm über dem Boden)
#   Logik (Tools/add_ash_campfire.mjs): Server, alle FireDamageInterval s: brennt das Feuer, bekommt jede Spielerfigur in der
#   Kugel FireDamagePerSecond × Intervall Feuerschaden (ESRPG-Schadenssystem, Schadensart Feuer). Nur Spieler: Banditen-KI
#   soll sich nicht selbst verbrennen (Paket 7).
# Ablauf: dieses Skript (legt an) → MSYS_NO_PATHCONV=1 node Tools/add_ash_campfire.mjs → dieses Skript (Stellwerte, Speichern)
# → Tools/ash_tables/apply_campfire.py (Bautabelle).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_ash_campfire.py --timeout 120   (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-CAMPFIREBP: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
PATH = "/Game/Ash/Items/BP_AshCampfire"
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire"
if not eal.does_asset_exist(PATH):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshCampfire", "/Game/Ash/Items", None, f)
    print("ASH-CAMPFIREBP angelegt", PATH)
bp = unreal.load_asset(PATH)

# Kugel „FireDamage“ (Überlappung, erzeugt Überlappungs-Ereignisse; blockiert nichts)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
objs = [sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h)) for h in handles]
sphere = next((o for o in objs if isinstance(o, unreal.SphereComponent) and o.get_name().startswith("FireDamage")), None)
if sphere is None:
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.SphereComponent, blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"ASH-CAMPFIREBP: Kugel nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text("FireDamage"))
    sphere = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(handle))
    print("ASH-CAMPFIREBP Kugel FireDamage angelegt")
sphere.set_editor_property("sphere_radius", 65.0)
sphere.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, 40.0))
sphere.set_editor_property("generate_overlap_events", True)
sphere.set_collision_profile_name("OverlapAllDynamic")
sphere.set_editor_property("hidden_in_game", True)

exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
VALUES = {"FireDamagePerSecond": schaden("BP_AshCampfire", "FireDamagePerSecond"), "FireDamageInterval": schaden("BP_AshCampfire", "FireDamageInterval"),
          "FireDamageOnlyPlayers": True}
cdo = unreal.get_default_object(bp.generated_class())
try:
    for k, v in VALUES.items():
        cdo.set_editor_property(k, v)
    print("ASH-CAMPFIREBP Stellwerte", VALUES)
except Exception as e:
    print("ASH-CAMPFIREBP Stellwerte fehlen noch – erst Tools/add_ash_campfire.mjs:", e)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
print("ASH-CAMPFIREBP gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
