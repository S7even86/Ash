"""Crafting (Plan docs/superpowers/plans/2026-10-05-crafting-stufe1.md): legt das Bauteil AC_AshProfessions unter
/Game/Ash/Systems/Crafting an, hängt es an die Spielfigur und setzt die Standardwerte – darunter die Rezept-Angaben aus
Tools/ash_tables/ash_recipe_info.csv (Quelle; erzeugt von Tools/build_recipe_info.py).
Reihenfolge: dieses Skript (leeres Bauteil) -> MSYS_NO_PATHCONV=1 node Tools/add_crafting.mjs (Variablen, Funktionen)
-> dieses Skript noch einmal (Standardwerte, Speichern). Mehrfach ausführbar.
Die Berufs-Kennzeichen Ash.Profession.* (Tools/ash_tables/DT_AshGameplayTags.csv, create_ash_tags.py) greifen erst nach einem
Editor-Neustart; vorher meldet das Skript „Kennzeichen fehlen“.
Aufruf: ue_remote.py G:/Game/Tools/setup_crafting.py --project Ash   (Editor offen, kein Play)"""
import csv
import unreal

TAG = "ASH-CRAFT"
FOLDER = "/Game/Ash/Systems/Crafting"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
PROFESSIONS = ["Holz", "Leder", "Schmieden", "Landwirtschaft"]                     # Reihenfolge = Reihenfolge der Kennzeichen und der Anzeige
THRESHOLDS = [0.0, 100.0, 300.0, 700.0, 1500.0]                  # Erfahrung für Stufe 1..5 (Stufe 2 nach rund 20 einfachen Aufträgen)

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary

# AC_AshProfessions: Berufe am Spieler. AC_AshCraftTracker: hängt sich zur Laufzeit an Stationen und merkt sich, wer welchen
# Auftrag gestartet hat (Erfahrung an den Starter, auch bei geschlossenem Fenster).
for name in ("AC_AshProfessions", "AC_AshCraftTracker"):
    if not eal.does_asset_exist(f"{FOLDER}/{name}"):
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", unreal.ActorComponent)
        tools.create_asset(name, FOLDER, unreal.Blueprint, factory)
        print(f"{TAG} angelegt: {FOLDER}/{name}")
# BP_AshAbility_Plan: Fähigkeit der Bauplan-Gegenstände (Kind von ESRPG BP_Ability_AddBlueprint, macht selbst nichts außer sich
# zu beenden – das Lernen übernimmt AC_AshProfessions.OnPlanUsed in ItemUsed_Server)
if not eal.does_asset_exist(f"{FOLDER}/BP_AshAbility_Plan"):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Abilities/Base/BP_Ability_AddBlueprint").generated_class())
    tools.create_asset("BP_AshAbility_Plan", FOLDER, unreal.Blueprint, factory)
    print(f"{TAG} angelegt: {FOLDER}/BP_AshAbility_Plan")
# WBP_AshWorkbenchContainer: Fach-Fenster der Werkbank mit Knopf „Reparieren“ = Kopie von ESRPG UI_LootContainer (Knopf und
# Klick-Logik baut add_crafting.mjs Abschnitt 6). Einziger ESRPG-Eingriff dafür: BP_Building_Workbench zeigt es als Fach-Fenster.
WB_UI = "/Game/Ash/UI/WBP_AshWorkbenchContainer"
if not eal.does_asset_exist(WB_UI):
    eal.duplicate_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_LootContainer", WB_UI)
    print(f"{TAG} angelegt: {WB_UI} (Kopie von UI_LootContainer)")
wb_ui = unreal.load_asset(WB_UI)
bench = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Workbench")
bench_cont = None
for h in sds.k2_gather_subobject_data_for_blueprint(bench):
    obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    if obj and obj.get_name().startswith("ContainerComponent"):
        bench_cont = obj
if bench_cont is None:
    raise RuntimeError(f"{TAG}: BP_Building_Workbench hat kein ContainerComponent")
if bench_cont.get_editor_property("ContainerWidgetClass") != wb_ui.generated_class():
    bench_cont.modify()
    bench_cont.set_editor_property("ContainerWidgetClass", wb_ui.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(bench)
    print(f"{TAG} BP_Building_Workbench: Fach-Fenster = WBP_AshWorkbenchContainer")
print(f"{TAG} Werkbank-Fach: {bench_cont.get_editor_property('ContainerWidgetClass').get_name()}, Plätze {bench_cont.get_editor_property('Slots')}")

# WBP_AshProfessions: Berufs-Übersicht (Task 11, Taste B); Elemente und Logik baut add_crafting.mjs Abschnitt 7
PROF_UI = "/Game/Ash/UI/WBP_AshProfessions"
if not eal.does_asset_exist(PROF_UI):
    factory = unreal.WidgetBlueprintFactory()
    factory.set_editor_property("parent_class", unreal.UserWidget)
    tools.create_asset("WBP_AshProfessions", "/Game/Ash/UI", unreal.WidgetBlueprint, factory)
    print(f"{TAG} angelegt: {PROF_UI}")
prof_ui = unreal.load_asset(PROF_UI)

path = f"{FOLDER}/AC_AshProfessions"
comp_bp = unreal.load_asset(path)
tracker_bp = unreal.load_asset(f"{FOLDER}/AC_AshCraftTracker")

player = unreal.load_asset(PLAYER)
handles = sds.k2_gather_subobject_data_for_blueprint(player)
names = []
for h in handles:
    obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    if obj:
        names.append(obj.get_name().replace("_GEN_VARIABLE", ""))
if "AshProfessions" not in names:
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=comp_bp.generated_class(), blueprint_context=player)
    handle, fail = sds.add_new_subobject(params)
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"{TAG}: Bauteil AshProfessions nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text("AshProfessions"))
    unreal.BlueprintEditorLibrary.compile_blueprint(player)
    print(f"{TAG} BP_AshPlayerCharacter: Bauteil AshProfessions angehängt")

# Rezept-Angaben: nur Rezepte, die es im Spiel gibt (Start, Beruf, Fund)
rows = [r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_recipe_info.csv", encoding="utf-8")) if r["Unlock"] in ("Start", "Beruf", "Fund")]
lists = [r["List"].split("/") for r in rows]
# Reparatur: Gegenstand -> Rezept (für Rezepte im Spiel, deren Ergebnis Haltbarkeit hat)
import io
LIB = unreal.DataTableFunctionLibrary
bps = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints"))))}
its = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"))))}
repair_items, repair_recipes = [], []
for r in rows:
    b = bps.get(r["Row"])
    if not b or 'RowName="' not in b["ResultItems"]:
        continue
    item = b["ResultItems"].split('RowName="')[1].split('"')[0]
    if item in its and float(its[item]["MaxDurability"] or 0) > 0 and item not in repair_items:
        repair_items.append(item)
        repair_recipes.append(r["Row"])
values = {
    "RepairItemIDs": repair_items, "RepairRecipes": repair_recipes, "RepairShare": 0.5,
    "RecipeNames": [r["Row"] for r in rows],
    "RecipeProfession": [r["Profession"] or "None" for r in rows],
    "RecipeLevel": [int(r["ProfessionLevel"]) for r in rows],
    "RecipeXP": [float(r["ProfessionXP"]) for r in rows],
    "RecipeUnlock": [r["Unlock"] for r in rows],
    "RecipeList1": [l[0] for l in lists],
    "RecipeList2": [l[1] if len(l) > 1 else "None" for l in lists],
    "RecipeList3": [l[2] if len(l) > 2 else "None" for l in lists],   # Stationsstufen 11.10.: Kupfer steht in Anvil/Anvil2/Anvil3
    "ProfessionNames": PROFESSIONS,
    "LevelThresholds": THRESHOLDS,
}
cdo = unreal.get_default_object(comp_bp.generated_class())
try:
    for k, v in values.items():
        cdo.set_editor_property(k, v)
    tags = []
    for p in PROFESSIONS:
        t = unreal.GameplayTag()
        t.import_text(f'(TagName="Ash.Profession.{p}")')
        if str(t.get_editor_property("tag_name")) != f"Ash.Profession.{p}":
            raise RuntimeError(f"Kennzeichen Ash.Profession.{p} fehlt (Editor neu starten)")
        tags.append(t)
    cdo.set_editor_property("ProfessionTags", tags)
    unreal.BlueprintEditorLibrary.compile_blueprint(comp_bp)
    cdo = unreal.get_default_object(comp_bp.generated_class())
    print(f"{TAG} AC_AshProfessions: {len(cdo.get_editor_property('RecipeNames'))} Rezepte, Berufe {[str(x) for x in cdo.get_editor_property('ProfessionNames')]}, "
          f"Kennzeichen {[str(t.get_editor_property('tag_name')) for t in cdo.get_editor_property('ProfessionTags')]}, Schwellen {list(cdo.get_editor_property('LevelThresholds'))}")
except Exception as e:
    print(f"{TAG} AC_AshProfessions: Standardwerte noch nicht (vollständig) gesetzt:", e)
saved = []
# eigene Assets immer speichern; geteilte (Spielfigur, ESRPG) nur, wenn sie wirklich geändert wurden – sonst landen unfertige
# Änderungen anderer Fenster mit auf der Platte (Durchsicht 06.10., Prüfung Tools/check_setup_saves.py)
for bp, own in ((comp_bp, True), (tracker_bp, True), (unreal.load_asset(f"{FOLDER}/BP_AshAbility_Plan"), True), (wb_ui, True), (prof_ui, True),
                (player, False), (unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent"), False), (bench, False)):
    if own:
        bp.modify()
    saved.append((bp.get_name(), eal.save_loaded_asset(bp, only_if_is_dirty=not own)))
print(f"{TAG} gespeichert: {saved}")
