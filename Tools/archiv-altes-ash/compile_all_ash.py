# Kompiliert alle Blueprints unter /Game/Ash (zieht die ESRPG-Eltern mit) und meldet Fehler/Warnungen. Speichert nichts.
# Aufruf: ue_remote.py G:/Game/Tools/compile_all_ash.py --timeout 900   (Editor offen, kein Play)
import unreal

TAG = "ASH-COMPILE"
eal = unreal.EditorAssetLibrary
bad, n = [], 0
for path in eal.list_assets("/Game/Ash", recursive=True, include_folder=False):
    data = eal.find_asset_data(path)
    if str(data.asset_class_path.asset_name) not in ("Blueprint", "WidgetBlueprint", "AnimBlueprint"):
        continue
    bp = eal.load_asset(path)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    n += 1
    st = bp.get_editor_property("status")
    if st not in (unreal.BlueprintStatus.BS_UP_TO_DATE, unreal.BlueprintStatus.BS_UP_TO_DATE_WITH_WARNINGS):
        bad.append(f"{path.split('.')[0]} {st}")
for b in bad:
    print(f"{TAG} FEHLER {b}")
print(f"{TAG} {n} Blueprints kompiliert, {len(bad)} mit Fehler")
