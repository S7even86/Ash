# 28.10. (S7even: „wir sollten einen eigenen Ordner Farming haben“, unbenutzte Modelle löschen „ja“):
#   1. löscht die unbenutzten Kopien SM_AshCorn_001/SM_AshTurnip_001 und die Trog-Reste SM_OldWoodenTrough_LOD1–5 (Import-Rest von
#      blender_futter.py) – nur ohne Verweise (Asset-Registry; Binär-Suche über Ash/EasySurvivalRPG vorher ohne Treffer)
#   2. verschiebt Beete, Futtertröge, Dünger und Samen von /Game/Ash/Items/Food/<Ordner>/ nach /Game/Ash/Items/Farming/<Ordner>/.
#      rename_asset lädt und speichert die Verweisenden (DT_Items, DT_BuildingObjects, ESRPG-Beete und -Futterstellen) selbst.
#      Ausnahme BLEIBT: auf die zwei Beet-Materialien verweist L_AshTests (Materialien der gesetzten Beete); sie ziehen erst um, wenn die
#      Karte ohne fremde Änderungen gespeichert werden kann (Aufruf mit --materialien).
# Aufruf: ue_remote.py "G:/Game/Tools/essen_farming_umzug.py [--dry] [--materialien]" --project Ash   (kein Play)
import sys
import unreal

TAG = "ASH-FARMING"
DRY = "--dry" in sys.argv
NUR_MATERIALIEN = "--materialien" in sys.argv
ALT, NEU = "/Game/Ash/Items/Food/", "/Game/Ash/Items/Farming/"
ORDNER = ("CropPlot", "Feeder", "Fertilizer", "Seeds")
BLEIBT = {"MI_AshCropPlot_Soil", "MI_AshCropPlot_Fertilized"}
LOESCHEN = ["/Game/Ash/Items/Food/Corn/SM_AshCorn_001", "/Game/Ash/Items/Food/Turnip/SM_AshTurnip_001"] + \
           [f"/Game/Ash/Items/Food/Feeder/SM_OldWoodenTrough_LOD{i}" for i in range(1, 6)]
# Verweisende, die mitgespeichert werden dürfen (alle übrigen bleiben ungespeichert und werden gemeldet)
ERLAUBT = {"/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items", "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"} | \
          {f"/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Farming/BP_Building_{b}"
           for b in ("CropPlot_Small", "CropPlot_Medium", "CropPlot_Large", "PigFeeder", "ChickenFeeder")}

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
fremd = {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()}
ar = unreal.AssetRegistryHelpers.get_asset_registry()
eal = unreal.EditorAssetLibrary
opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                            include_searchable_names=False, include_soft_management_references=False,
                                            include_hard_management_references=False)


def verweise(paket):
    return sorted(str(r) for r in ar.get_referencers(paket, opt) if str(r) != paket)


if not NUR_MATERIALIEN:
    for p in LOESCHEN:
        if not ar.get_assets_by_package_name(p):
            print(f"{TAG} löschen {p.split('/')[-1]}: schon weg")
            continue
        v = verweise(p)
        if v:
            print(f"{TAG} löschen {p.split('/')[-1]}: NICHT gelöscht, Verweise {v}")
            continue
        print(f"{TAG} löschen {p.split('/')[-1]}: {'(Probe)' if DRY else eal.delete_asset(p)}")
plan = []
for o in ORDNER:
    for d in ar.get_assets_by_path(ALT + o, recursive=False):
        name = str(d.asset_name)
        if str(d.asset_class_path.asset_name) == "ObjectRedirector" or (name in BLEIBT) != NUR_MATERIALIEN:
            continue
        if not NUR_MATERIALIEN and str(d.package_name) in LOESCHEN:
            continue
        plan.append((str(d.package_name), f"{NEU}{o}/{name}"))
# 28.10.: fremde ungespeicherte Pakete sind nur ein Hindernis, wenn sie auf Umziehendes verweisen (rename_asset speichert Verweisende)
haken = sorted(fremd & {v for alt, _ in plan for v in verweise(alt)})
if haken and not DRY:
    raise RuntimeError(f"{TAG}: ungespeicherte Verweisende {haken} – abgebrochen")
for alt, neu in plan:
    v = verweise(alt)
    print(f"{TAG} {alt.split('/Items/')[-1]} -> {neu.split('/Items/')[-1]}  Verweise: {[x.split('/')[-1] for x in v]}")
    if not DRY:
        ok = eal.rename_asset(alt, neu)
        print(f"{TAG}   verschoben {ok}")
if not DRY:
    for p in [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]:
        if p in ERLAUBT or p.startswith(NEU):
            print(f"{TAG} gespeichert {p.split('/')[-1]}: {eal.save_asset(p, only_if_is_dirty=False)}")
        else:
            print(f"{TAG} UNGESPEICHERT (nicht erlaubt): {p}")
    print(f"{TAG} Karten ungespeichert: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}")
    for o in ORDNER:
        rest = [(str(d.asset_name), str(d.asset_class_path.asset_name)) for d in ar.get_assets_by_path(ALT + o, recursive=False)]
        print(f"{TAG} alter Ordner {o}: {rest}")
print(f"{TAG} {'Probe' if DRY else 'fertig'}: {len(plan)} Dateien")
