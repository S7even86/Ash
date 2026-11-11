# Kapitel 15 Farming (Plan docs/superpowers/plans/2026-10-28-farming.md): legt die Ash-Kindklassen der ESRPG-Beete, -Pflanzen und
# des Komposters unter /Game/Ash/Systems/Farming an und stellt ihre Standardwerte ein. Die Logik steckt in drei kleinen Bauteilen
# (AC_AshCropPlot, AC_AshPlant, AC_AshCompost; Graphen schreibt Tools/add_farming.mjs), die hier an die Klassen gehängt werden.
#   Pflanzen: Kind der ESRPG-Sortenklasse (Modelle und Beute bleiben), MaxGrowthTime = Wachstumstage × Tageslänge (aus
#     Tools/ash_tables/ash_farming.csv und BP_AshWeatherManager.DayLengthMinutes), ESRPG-Nachwachsen abgeschaltet (CanRespawn
#     bei Nachwachs-Sorten an, aber RespawnTime riesig – AC_AshPlant setzt die Pflanze nach der Ernte auf 50 % zurück).
#   Beete: Nässe in Sekunden, voll = ½ Spieltag, Gieß-Treffer rechnet AC_AshCropPlot auf ¼ um; Dünger 2× für 1 Spieltag
#     (ESRPG-Dünger-Timer mit FertilizedTime, gespeichert von ESRPG).
#   Alle: Netz-Aktualisierung 1× je Sekunde (ESRPG ändert Wachstum und Nässe jedes Bild).
# Wiederholbar (neue Tageslänge, neue Werte): legt nur Fehlendes an, setzt Werte neu, speichert nur die eigenen Assets.
# Aufruf: ue_remote.py "G:/Game/Tools/farming_klassen.py" --timeout 300   (Editor offen, kein Play)
import csv

import unreal

TAG = "ASH-FARMKLASSEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
DIR = "/Game/Ash/Systems/Farming"
ES = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects"
SORTEN = {r["Name"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_farming.csv", encoding="utf-8"))}
WATER_FULL_DAYS, FERT_DAYS, FERT_FACTOR, COMPOST_DAYS = 0.5, 1.0, 2.0, 0.5

wm = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager")
TAG_S = float(unreal.get_default_object(wm.generated_class()).get_editor_property("DayLengthMinutes")) * 60.0
print(f"{TAG} Spieltag = {TAG_S:.0f} s")


def anlegen(pfad, eltern_klasse):
    ordner, name = pfad.rsplit("/", 1)
    if not eal.does_asset_exist(pfad):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", eltern_klasse)
        tools.create_asset(name, ordner, None, f)
        print(f"{TAG} neu {name}")
    return unreal.load_asset(pfad)


def bauteil_dran(bp, comp_bp, name):
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        d = sds.k2_find_subobject_data_from_handle(h)
        if str(sdl.get_variable_name(d)) == name:
            return
    h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=comp_bp.generated_class(), blueprint_context=bp))
    if str(fehler):
        raise RuntimeError(f"{TAG} {bp.get_name()}: Bauteil {name} nicht angelegt: {fehler}")
    sds.rename_subobject(h, unreal.Text(name))


def werte(bp, **kw):
    cdo = unreal.get_default_object(bp.generated_class())
    for k, v in kw.items():
        cdo.set_editor_property(k, v)
    return cdo


# Bauteile (leer anlegen; Graphen und Variablen kommen aus add_farming.mjs)
comps = {n: anlegen(f"{DIR}/{n}", unreal.ActorComponent) for n in ("AC_AshCropPlot", "AC_AshPlant", "AC_AshCompost")}
eigene = list(comps.values())

for groesse in ("Small", "Medium", "Large"):
    bp = anlegen(f"{DIR}/BP_AshCropPlot_{groesse}",
                 unreal.load_asset(f"{ES}/Farming/BP_Building_CropPlot_{groesse}").generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bauteil_dran(bp, comps["AC_AshCropPlot"], "AshCropPlot")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    werte(bp, MaxWateredTime=WATER_FULL_DAYS * TAG_S, WateredTimeLimit=0.01, FertilizedMultiplier=FERT_FACTOR,
          FertilizedTime=FERT_DAYS * TAG_S, net_update_frequency=1.0, min_net_update_frequency=1.0)
    eigene.append(bp)

ES_SORTE = {"Beet": "Beet", "Cabbage": "Cabbage", "Pepper": "Pepper", "Corn": "Corn", "Pumpkin": "Pumpkin"}
for sorte, r in SORTEN.items():
    if sorte not in ES_SORTE:   # neue Sorten (Teil 3) bekommen ihre Klasse mit den Modellen
        continue
    bp = anlegen(f"{DIR}/BP_AshPlant_{sorte}",
                 unreal.load_asset(f"{ES}/Farming/BP_Building_Plant_{ES_SORTE[sorte]}").generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bauteil_dran(bp, comps["AC_AshPlant"], "AshPlant")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    nach = r["Regrow"] == "True"
    werte(bp, MaxGrowthTime=float(r["GrowDays"]) * TAG_S, CanRespawn=nach, RespawnTime=1.0e9,
          net_update_frequency=1.0, min_net_update_frequency=1.0)
    eigene.append(bp)

bp = anlegen(f"{DIR}/BP_AshCompostBin", unreal.load_asset(f"{ES}/Placeable/BP_Building_CompostBin").generated_class())
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bauteil_dran(bp, comps["AC_AshCompost"], "AshCompost")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eigene.append(bp)
# Komposter: ½ Spieltag je Dünger (AshDauer/AshRest legt add_farming.mjs kompost an; ohne die Variablen erst das Skript laufen lassen).
# ponytail: die Restzeit wird nicht gespeichert – nach dem Laden beginnen die ½ Tage neu.
cc = unreal.get_default_object(comps["AC_AshCompost"].generated_class())
try:
    cc.set_editor_property("AshDauer", COMPOST_DAYS * TAG_S)
    cc.set_editor_property("AshRest", COMPOST_DAYS * TAG_S)
except Exception as e:
    print(f"{TAG} AC_AshCompost noch ohne Variablen (erst add_farming.mjs kompost):", e)

for a in eigene:
    eal.save_loaded_asset(a, only_if_is_dirty=False)
print(f"{TAG} fertig: {len(eigene)} Assets gespeichert")
