"""Wasser-Assets anlegen (Plan docs/superpowers/plans/2026-10-04-wasser.md): legt fehlende Blueprints unter /Game/Ash/Systems/Water an
und hängt Bauteile an. Mehrfach ausführbar. Danach: MSYS_NO_PATHCONV=1 node Tools/add_water.mjs (Variablen, Funktionen),
dann dieses Skript noch einmal (Standardwerte greifen erst, wenn die Variablen existieren).
Aufruf: ue_remote.py G:/Game/Tools/setup_water.py --project Ash   (Editor offen, kein Play)"""
import unreal

TAG = "ASH-WATER"
FOLDER = "/Game/Ash/Systems/Water"
WATER_PLANE = "/Game/EasySurvivalRPG/Blueprints/Misc/WaterSurfaceSystem/BP_WaterPlane"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
# (Ordner, Name, Elternklasse)
ASSETS = [
    (FOLDER, "BP_AshWaterVolume", WATER_PLANE),          # Wasserfläche (ESRPG) + Daten + Trinken; Schwimmen macht das Physics Volume
]
# Bauteile in Blueprints: (Blueprint, Klasse, Name)
COMPONENTS = []
# Bauteile, die es nicht mehr geben soll: (Blueprint, Name). WaterBox (04.10.): unnötig – „im Wasser“ erkennt AC_AshWater
# über einen Strahl auf die Wasserfläche (Kanal WaterTrace), die Fläche allein trägt Luft/Platscher (ESRPG CheckSwimming).
REMOVE_COMPONENTS = [(f"{FOLDER}/BP_AshWaterVolume", "WaterBox")]
# Standardwerte je Blueprint (greifen erst nach add_water.mjs)
DEFAULTS = {
    "BP_AshWaterVolume": {"WaterType": "Teich", "WaterQuality": "Sauber", "bDrinkable": True, "WaterTemperatureOverride": -999.0},
}

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary

for folder, name, parent in ASSETS:
    if eal.does_asset_exist(f"{folder}/{name}"):
        continue
    factory = unreal.BlueprintFactory()
    cls = unreal.load_class(None, parent) if parent.startswith("/Script/") else unreal.load_asset(parent).generated_class()
    factory.set_editor_property("parent_class", cls)
    bp = tools.create_asset(name, folder, unreal.Blueprint, factory)
    print(f"{TAG} angelegt: {bp.get_path_name()} (Eltern {cls.get_name()})")

for bp_path, comp_cls, comp_name in COMPONENTS:
    bp = unreal.load_asset(bp_path)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    names = []
    for h in handles:
        obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if obj:
            names.append(obj.get_name().replace("_GEN_VARIABLE", ""))
    if comp_name in names:
        continue
    new_class = comp_cls if isinstance(comp_cls, type) else unreal.load_asset(comp_cls).generated_class()
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=new_class, blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"{TAG}: {comp_name} nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text(comp_name))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {bp.get_name()}: Bauteil {comp_name} angehängt")

# Variablen, die je Instanz im Level einstellbar sein müssen (Details-Fenster, Werkzeuge)
INSTANCE_EDITABLE = {"BP_AshWaterVolume": ["WaterType", "WaterQuality", "bDrinkable", "WaterTemperatureOverride"]}
for folder, name, parent in ASSETS:
    bp = unreal.load_asset(f"{folder}/{name}")
    for var in INSTANCE_EDITABLE.get(name, []):
        try:
            unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, var, True)
        except Exception as e:
            print(f"{TAG} {name}.{var}: noch nicht einstellbar (erst add_water.mjs):", e)

for bp_path, comp_name in REMOVE_COMPONENTS:
    bp = unreal.load_asset(bp_path)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles[1:]:
        obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if obj and obj.get_name().replace("_GEN_VARIABLE", "") == comp_name:
            sds.delete_subobject(handles[0], h, bp)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            print(f"{TAG} {bp.get_name()}: Bauteil {comp_name} entfernt")

saved = []
for folder, name, parent in ASSETS:
    bp = unreal.load_asset(f"{folder}/{name}")
    values = DEFAULTS.get(name, {})
    if values:
        cdo = unreal.get_default_object(bp.generated_class())
        try:
            for key, value in values.items():
                cdo.set_editor_property(key, value)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            cdo = unreal.get_default_object(bp.generated_class())
            print(f"{TAG} {name}:", {k: cdo.get_editor_property(k) for k in values})
        except Exception as e:
            print(f"{TAG} {name}: Standardwerte noch nicht gesetzt (erst add_water.mjs):", e)
    bp.modify()
    saved.append((name, eal.save_loaded_asset(bp, only_if_is_dirty=False)))
print(f"{TAG} gespeichert: {saved}")
