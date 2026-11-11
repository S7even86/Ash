# 27.10. Essen-Umzug Aufgabe 1 (docs/superpowers/plans/2026-10-27-essen-umzug.md): Eigenbauten im Lager von /Game/Eigenbau/Essen
# auf die Ash-Zielpfade /Game/Ash/Items/Food/<Gegenstand>/ verschieben und nach Ash-Schema umbenennen (SM_Ash<Name>_001, MI_Ash<Name>,
# T_Ash<Name>_BaseColor). Danach gleiche Pfade in Lager und Ash -> Kopie per Datei möglich. Darf erneut laufen (schon verschobene überspringt es).
# Aufruf (Lager zu): UnrealEditor-Cmd AshLager.uproject -run=pythonscript -script="G:/Game/Tools/lager_essen_umziehen.py" -unattended -nullrhi
import unreal

ALT, ZIEL = "/Game/Eigenbau/Essen", "/Game/Ash/Items/Food"
UMZUG = {   # Ordner: [(alter Name, neuer Name)]
    "BurnedMeat": [("SM_Meat_Burned", "SM_AshBurnedMeat_001"), ("MI_Meat_Burned", "MI_AshBurnedMeat"), ("T_Meat_Burned_Albedo", "T_AshBurnedMeat_BaseColor")],
    "SpoiledMeat": [("SM_Meat_Spoiled", "SM_AshSpoiledMeat_001"), ("MI_Meat_Spoiled", "MI_AshSpoiledMeat"), ("T_Meat_Spoiled_Albedo", "T_AshSpoiledMeat_BaseColor")],
    "Egg": [("SM_Egg_Single", "SM_AshEgg_001")],
    "Cabbage": [("SM_Cabbage_Head", "SM_AshCabbage_001")],
    "CookedFish": [("SM_Fish_01c_Fried", "SM_AshCookedFish_001"), ("MI_FishnMeat_Fried", "MI_AshCookedFish"), ("T_FishnMeat_Fried_A", "T_AshCookedFish_BaseColor")],
    "ShreddedCorn": [("SM_FoodBag_ShreddedCorn", "SM_AshShreddedCorn_001"), ("MI_FoodSeed_Corn", "MI_AshShreddedCorn"), ("T_FoodSeed_Corn_A", "T_AshShreddedCorn_BaseColor")],
}
eal = unreal.EditorAssetLibrary
daten = []
for ordner, paare in UMZUG.items():
    for alt, neu in paare:
        if eal.does_asset_exist(f"{ZIEL}/{ordner}/{neu}"):
            unreal.log_warning(f"ASH-UMZUG schon da {ordner}/{neu}")
            continue
        a = unreal.load_asset(f"{ALT}/{alt}")
        if not a:
            raise RuntimeError(f"ASH-UMZUG fehlt {ALT}/{alt}")
        daten.append(unreal.AssetRenameData(asset=a, new_package_path=f"{ZIEL}/{ordner}", new_name=neu))
if daten and not unreal.AssetToolsHelpers.get_asset_tools().rename_assets(daten):
    raise RuntimeError("ASH-UMZUG rename_assets fehlgeschlagen")
eal.save_directory(ZIEL, only_if_is_dirty=False, recursive=True)
fehlt = [f"{o}/{n}" for o, p in UMZUG.items() for _, n in p if not eal.does_asset_exist(f"{ZIEL}/{o}/{n}")]
unreal.log_warning(f"ASH-UMZUG verschoben={len(daten)} fehlt={fehlt}")
