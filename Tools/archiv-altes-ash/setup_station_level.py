# Werkzeug-Leiter Task 5 (Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md): Stationsstufen.
#  - /Game/Ash/Systems/Crafting/AC_AshStationLevel (ActorComponent, Logik aus Tools/add_station_level.mjs)
#  - DT_CraftingLists: Zeilen Anvil2, Anvil3, Furnace2 (Kopie der Grundliste, Rezepte hängt apply_crafting_lists.py an)
#  - BP_AshFurnace = Kind von ESRPG BP_Building_Furnace (Muster BP_AshAnvil); DT_BuildingObjects.Building_Furnace -> BP_AshFurnace
#  - Bauteil AshStationLevel an BP_AshAnvil (Anvil/Anvil2/Anvil3, braucht QuenchTrough, Bellows) und BP_AshFurnace (Furnace/Furnace2, Forge)
# Reihenfolge: dieses Skript -> node Tools/add_station_level.mjs -> dieses Skript erneut (setzt die Werte) -> build_recipe_info.py
#   -> apply_crafting_lists.py -> setup_crafting.py. Wiederholbar.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_station_level.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-STATIONLEVEL"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
COMP = "/Game/Ash/Systems/Crafting/AC_AshStationLevel"
FURNACE = "/Game/Ash/Items/BP_AshFurnace"
STATIONS = {"/Game/Ash/Items/BP_AshAnvil": (["Anvil", "Anvil2", "Anvil3"], ["QuenchTrough", "Bellows"]),
            FURNACE: (["Furnace"], []),   # Esse gestrichen (S7even 29.10.): Schmelzofen ohne Stufen, Stahl über den Schmiede-Beruf
            "/Game/Ash/Items/BP_AshCampfire": (["Campfire", "Campfire2"], ["CookingPot"])}   # Kapitel 16 (29.10.): Kochtopf mit Dreibein


def make_bp(path, parent_class):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent_class)
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
    return unreal.load_asset(path)


comp_bp = make_bp(COMP, unreal.ActorComponent)
make_bp(FURNACE, unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Furnace").generated_class())
eal.save_loaded_asset(comp_bp, only_if_is_dirty=False)

# Rezeptlisten je Stufe
lists = Table("DT_CraftingLists")
for base, extra in (("Anvil", ["Anvil2", "Anvil3"]), ("Campfire", ["Campfire2"])):
    for name in extra:
        if name not in lists.before:
            row = dict(lists.before[base])
            row.update({"ID": name, "Blueprints": "()"})
            lists.upsert(name, row)
lists.commit()

# Schmelzofen-Bauzeile auf das Ash-Kind
build = Table("DT_BuildingObjects")
row = dict(build.before["Building_Furnace"])
row["Class"] = f"/Script/Engine.BlueprintGeneratedClass'{FURNACE}.BP_AshFurnace_C'"
build.upsert("Building_Furnace", row)
build.commit()

# Bauteil an die Stationen; Werte nur, wenn die Variablen schon da sind (add_station_level.mjs gelaufen)
comp_class = comp_bp.generated_class()
for path, (level_lists, needs) in STATIONS.items():
    bp = unreal.load_asset(path)
    handles = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o is not None:
            handles.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
    if "AshStationLevel" not in handles:
        root = handles.get("DefaultSceneRoot", next(iter(handles.values())))
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=comp_class, blueprint_context=bp))
        if not fail.is_empty():
            raise RuntimeError(f"{TAG}: AshStationLevel an {path} nicht angehängt ({fail})")
        sds.rename_subobject(h, unreal.Text("AshStationLevel"))
        handles["AshStationLevel"] = h
    tpl = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(handles["AshStationLevel"]), bp)
    try:
        tpl.set_editor_property("LevelLists", [unreal.Name(n) for n in level_lists])
        tpl.set_editor_property("Needs", [unreal.Name(n) for n in needs])
        # Lagerfeuer 50 cm: der Topf sitzt in der Feuermitte; mit 5 m zählte ein Nachbarfeuer denselben Topf mit (Handtest 29.10.)
        tpl.set_editor_property("Radius", 50.0 if "Campfire" in path else 500.0)
        state = "Werte gesetzt"
    except Exception:
        state = "Variablen fehlen noch – erst node Tools/add_station_level.mjs, dann dieses Skript erneut"
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {path.split('/')[-1]}: gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, {state}")
print(f"{TAG} fertig")
