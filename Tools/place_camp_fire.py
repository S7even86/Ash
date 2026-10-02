# Echtes Lagerfeuer im Banditenlager (02.10.2026, S7even: „Lagerfeuer hat keine Funktion … soll dauerhaft brennen, wärmen,
# craften/kochen, Schaden beim Hineinlaufen“). Ersetzt im Ordner Banditenlager von L_AshValley das Modell
# Lager_Feuerstelle (SM_Campfire_001) und den Effekt Lager_Feuer (NS_Fire) durch:
#   Lager_Lagerfeuer      ESRPG BP_Building_Campfire (gleiches Modell, eigene Flammen), gebaut + an, Tag AshDauerfeuer,
#                         Brenndauer je Holzstück (FuelGeneratorComponent.WoodCycleTime) 1 Jahr → verbraucht praktisch nichts,
#                         Rest-Erzeugung (WasteGenerationTime) ebenso 1 Jahr → keine endlose Holzkohle;
#                         beim Start legt ESRPG 4 Holz hinein (Campfire_BuiltDefaultLoot), eins brennt.
#                         Wärme: wie jedes brennende ESRPG-Lagerfeuer (Paket 6). Craften/Kochen: ESRPG, solange es brennt.
#                         Regen löscht es nicht (Tag, Tools/add_camp_fire.mjs).
#   Lager_Feuer_Schaden   BP_AshFireDamageZone (/Game/Ash/Systems/Survival, Kind von ESRPG BP_DamageZone_Sphere – dessen
#                         Werte sind am platzierten Actor nicht änderbar) am Feuer: 10 Leben/s Feuerschaden, nur Spieler
#                         (Banditen-KI soll sich nicht selbst verbrennen – Paket 7), Radius 65 cm (Variable SphereRadius).
# Ablauf: MSYS_NO_PATHCONV=1 node Tools/add_camp_fire.mjs (Regen-Ausnahme), dann
#         Tools/ue_remote.py G:/Game/Tools/place_camp_fire.py --timeout 300   (Editor offen, kein Play)
import unreal

MAP = "/Game/Ash/World/Maps/L_AshValley"
FOLDER = "Banditenlager"
E = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-CAMPFIRE: Play läuft – erst beenden")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-CAMPFIRE: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)

fire_cls = unreal.load_asset(E + "BuildingObjects/Placeable/BP_Building_Campfire").generated_class()
base_zone_cls = unreal.load_asset(E + "Zones/DamageZones/BP_DamageZone_Sphere").generated_class()
fire_dmg = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Fire").generated_class()
ZONE = "/Game/Ash/Systems/Survival/BP_AshFireDamageZone"
if not unreal.EditorAssetLibrary.does_asset_exist(ZONE):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", base_zone_cls)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshFireDamageZone", "/Game/Ash/Systems/Survival", None, f)
    print("ASH-CAMPFIRE angelegt", ZONE)
zone_bp = unreal.load_asset(ZONE)
zone_cls = zone_bp.generated_class()
zcdo = unreal.get_default_object(zone_cls)
for k, v in {"InitiallyActivated": True, "UpdateStatesByTick": True, "TickDamagePerSecond": 10.0, "TickDamageType": fire_dmg,
             "OnlyPlayerCharacters": True, "TickInterruptAnimation": False,
             # Radius über die Variable des ESRPG-Kugel-Blueprints (sein Konstruktions-Skript setzt die Kugel daraus; ein
             # direkt gesetzter Kugel-Radius wird beim nächsten Laden überschrieben – so war er 03.10. 3 m statt 70 cm).
             # 65 cm: wer an den Steinen steht (Feuer blockiert, ca. 85 cm von der Mitte), verbrennt sich; ab ca. 1 m nicht.
             "SphereRadius": 65.0}.items():
    zcdo.set_editor_property(k, v)
unreal.BlueprintEditorLibrary.compile_blueprint(zone_bp)
unreal.EditorAssetLibrary.save_loaded_asset(zone_bp, only_if_is_dirty=False)
table = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
camp = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER]
by_label = {a.get_actor_label(): a for a in camp}

fire = next((a for a in camp if a.get_class() == fire_cls and a.actor_has_tag("AshDauerfeuer")), None)
old = by_label.get("Lager_Feuerstelle")
if fire is None:
    if old is None:
        raise RuntimeError("ASH-CAMPFIRE: weder Lager_Feuerstelle noch ein Dauerfeuer im Banditenlager")
    loc, rot = old.get_actor_location(), old.get_actor_rotation()
    fire = eas.spawn_actor_from_class(fire_cls, loc, rot)
    fire.set_actor_label("Lager_Lagerfeuer")
    fire.set_folder_path(FOLDER)
    print("ASH-CAMPFIRE Lagerfeuer gesetzt bei", loc)
fire.modify()
fire.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=table, row_name="Building_Campfire"))
fire.set_editor_property("Built", True)
fire.set_editor_property("TurnedOn", True)
fire.set_editor_property("tags", ["AshDauerfeuer"])
fuel = [c for c in fire.get_components_by_class(unreal.ActorComponent) if c.get_name() == "FuelGeneratorComponent"][0]
fuel.modify()
fuel.set_editor_property("WoodCycleTime", 31536000.0)   # 1 Jahr je Holzstück
fuel.set_editor_property("WasteGenerationTime", 31536000.0)   # keine Asche/Holzkohle ohne Ende (sonst freie Rohstoffe)
for label in ("Lager_Feuerstelle", "Lager_Feuer"):
    if label in by_label:
        eas.destroy_actor(by_label[label])
        print("ASH-CAMPFIRE entfernt", label)

for a in camp:   # ESRPG-Zone aus einem früheren Lauf (Werte dort nicht einstellbar)
    if a.get_class() == base_zone_cls:
        eas.destroy_actor(a)
camp = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER]
zone = next((a for a in camp if a.get_class() == zone_cls), None)
if zone is None:
    zone = eas.spawn_actor_from_class(zone_cls, fire.get_actor_location(), unreal.Rotator(0, 0, 0))
    zone.set_actor_label("Lager_Feuer_Schaden")
    zone.set_folder_path(FOLDER)
zone.modify()
zone.set_actor_location(fire.get_actor_location() + unreal.Vector(0, 0, 40), False, False)
sphere = zone.get_components_by_class(unreal.SphereComponent)
print("ASH-CAMPFIRE Schadenszone", zone.get_actor_label(), "Radius", [c.get_unscaled_sphere_radius() for c in sphere])

dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
print(f"ASH-CAMPFIRE gespeichert ({len(dirty)} Karten-Pakete): {ok}")
mgr = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager")
mgr.modify()
print("ASH-CAMPFIRE Wettermanager gespeichert:", unreal.EditorAssetLibrary.save_loaded_asset(mgr, only_if_is_dirty=False))
