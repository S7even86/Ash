# U5 u6.3 (trocken vorbereitet 09.11. nachts, nicht gelaufen): Bauteil AshFigur (AC_AshFigur) an ThirdPersonCharacter und Aufruf
# „Anwenden(AshFigurCode)“ im Metahuman-Zweig von Update Customization hinter UseUnbakedScalpSkin (Pin-Chirurgie, bt_dsl.hook_after).
# Voraussetzungen: u6.1 (Feld AshFigurCode von Hand in S_PlayerCustomization), u6.2 (AC_AshFigur mit Funktion Anwenden(Code: int-Liste)).
# Bricht ab, wenn das Feld oder die Funktion fehlt. Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_03_anwenden.py" --project Ash --timeout 120
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import sys
sys.path.insert(0, "G:/Game/Tools")   # ue_remote führt das Skript im Editor aus; Tools liegt nicht im Pfad
import bt_dsl
import importlib
importlib.reload(bt_dsl)   # der Editor hält das Modul im Speicher; Änderungen sonst erst nach Editor-Neustart (10.11.)

TAG = "ASH-U6-03"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
ac = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
if "Anwenden" not in bt_dsl.graphs(ac):
    raise RuntimeError(f"{TAG}: AC_AshFigur hat keine Funktion Anwenden (u6.2 Logik zuerst)")
struct = unreal.load_asset("/Game/Ash/Core/Data/Structures/S_PlayerCustomization") if eal.does_asset_exist("/Game/Ash/Core/Data/Structures/S_PlayerCustomization") else None
if struct is None:
    treffer = [a for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "UserDefinedStruct")) if str(a.asset_name) == "S_PlayerCustomization"]
    struct = treffer[0].get_asset() if treffer else None
felder = [str(p) for p in unreal.StructBase.static_struct().get_editor_property("name")] if False else None
probe = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerComponent").generated_class()).get_editor_property("Customization Data").export_text()
if "AshFigurCode" not in probe:
    raise RuntimeError(f"{TAG}: Feld AshFigurCode fehlt in S_PlayerCustomization (u6.1 von Hand) – nichts geändert")

bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
namen = [str(lib.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
if "AshFigur" not in namen:
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=ac.generated_class(), blueprint_context=bp)
    neu, grund = sds.add_new_subobject(params)
    sds.rename_subobject(neu, "AshFigur")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} Bauteil AshFigur angehängt ({grund})")
g = bt_dsl.graphs(bp)["Update Customization"]
if "Anwenden" not in str(BT.read_graph_dsl(g)):
    neu, _ = bt_dsl.hook_after(g, "UseUnbakedScalpSkin", "Class|ACAshFigur|Anwenden", (2200, 1200))
    komp = BT.get_node_infos([BT.create_node(g, "Variables|Default|GetAshFigur", unreal.IntPoint(1900, 1300))])[0]
    BT.connect_pins(next(p for p in komp.output_pins if str(p.name) != "self").pin_id, next(p for p in neu.input_pins if str(p.name) in ("self", "Target")).pin_id)
    # Code-Eingang: Break S_PlayerCustomization (Player Customization) → AshFigurCode
    brk = BT.get_node_infos([BT.create_node(g, "Utilities|Struct|BreakSPlayerCustomization", unreal.IntPoint(1700, 1400))])[0]
    pcv = BT.get_node_infos([BT.create_node(g, "Variables|Default|GetPlayerCustomization", unreal.IntPoint(1500, 1400))])[0]
    BT.connect_pins(next(p for p in pcv.output_pins if str(p.name) != "self").pin_id, brk.input_pins[0].pin_id)
    code_aus = next(p for p in brk.output_pins if str(p.name).startswith("AshFigurCode"))
    BT.connect_pins(code_aus.pin_id, next(p for p in neu.input_pins if str(p.name) in ("Code", "AshFigurCode")).pin_id)
dsl = str(BT.read_graph_dsl(g))
i = dsl.find("Anwenden")
print(dsl[max(0, i - 200):i + 200])
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
if i < 0 or fehler:
    raise RuntimeError(f"{TAG}: Aufruf fehlt oder Kompilierfehler {fehler} – NICHT gespeichert")
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert (danach ABP_SPFP neu kompilieren); schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
