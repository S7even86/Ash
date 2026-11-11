# Platz 12, 1.11. (S7even): Tiere und Wolf bekommen die kleine Ash-Leiste WBP_AshWorldCharacterState statt der großen ESRPG-Leiste mit Zahl. Speichert nur diese Blueprints, AC_AshLockOn und BP_BuildingComponent.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_tier_balken.py" --project Ash --timeout 180   (kein Play)
import unreal

TAG = "ASH-TIERBALKEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BEL = unreal.BlueprintEditorLibrary
want = unreal.load_asset("/Game/Ash/UI/HUD/WBP_AshWorldCharacterState").generated_class()
reg = unreal.AssetRegistryHelpers.get_asset_registry()
n = 0
for d in ("/Game/Ash/Characters/Animals", "/Game/Ash/Characters/Enemies"):
    for a in reg.get_assets_by_path(d, True):
        name = str(a.asset_name)
        if not (name.startswith("BP_AshAnimal") or name == "BP_AshEnemy_Wolf"):
            continue
        bp = unreal.load_asset(str(a.package_name))
        if not isinstance(bp, unreal.Blueprint):
            continue
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), bp)
            if isinstance(o, unreal.WidgetComponent) and o.get_outer() == bp.generated_class() and o.get_editor_property("widget_class") != want:
                o.modify()
                o.set_editor_property("widget_class", want)
                BEL.compile_blueprint(bp)
                n += eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(TAG, "Leiste getauscht", n)
# Das Kompilieren der Eltern markiert schon gespeicherte Kinder erneut, darum am Ende noch einmal nur die Tiere
for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
    if p.get_name().startswith("/Game/Ash/Characters/Animals/BP_AshAnimal") or p.get_name() == "/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf":
        eal.save_asset(p.get_name(), only_if_is_dirty=False)
for p in ("/Game/Ash/Systems/Combat/AC_AshLockOn", "/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent"):
    print(TAG, p.split("/")[-1], "gespeichert", eal.save_loaded_asset(unreal.load_asset(p), only_if_is_dirty=False))
print(TAG, "offen", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
