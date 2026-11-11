# Beutesack (ESRPG BP_LootContainer, auch Eltern von BP_AshGrave): verkleinerter Jutesack SM_AshLootSack (Tools/make_sack_mesh.py, ca.
# 42 × 27 × 45 cm statt 1,19 × 0,76 × 1,29 m – Handtest S7even 10.10.: „Lootbags viel zu groß“), Skalierung 1. ESRPG-Eingriff:
# Sicherung Ash/Saved/VendorBackup/2026-10-10-sack, Eintrag docs/esrpg-changes.md. Mehrfach ausführbar.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_loot_sack.py" --project Ash --timeout 120   (kein Play)
import os, shutil
import unreal
TAG = "ASH-SACK"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
SACK = "/Game/Ash/Items/SM_AshLootSack"     # verkleinerte Kopie (Tools/make_sack_mesh.py) – Skalierung der Wurzel setzt ESRPG beim Erzeugen auf 1
SCALE = 1.0
PATH = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer"
src = "G:/Game/Ash/Content/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer.uasset"
dst = "G:/Game/Ash/Saved/VendorBackup/2026-10-10-sack/BP_LootContainer.uasset"
if not os.path.exists(dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
bp = unreal.load_asset(PATH)
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), bp)
    if o and o.get_name().replace("_GEN_VARIABLE", "") == "Mesh":
        o.set_editor_property("static_mesh", unreal.load_asset(SACK))
        o.set_editor_property("relative_scale3d", unreal.Vector(SCALE, SCALE, SCALE))
        # der kleine Sack fällt mit Physik aus Bauchhöhe und rollte 3–4 m weg -> stark gedämpft: fällt, kippt, bleibt liegen
        bi = o.get_editor_property("body_instance")
        bi.set_editor_property("linear_damping", 2.0)
        bi.set_editor_property("angular_damping", 20.0)
        o.set_editor_property("body_instance", bi)
        print(TAG, "Mesh", o.static_mesh.get_name(), "Skalierung", SCALE)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
g = unreal.load_asset("/Game/Ash/Items/BP_AshGrave")
unreal.BlueprintEditorLibrary.compile_blueprint(g)
for h in sds.k2_gather_subobject_data_for_blueprint(g):
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), g)
    if o and o.get_name().replace("_GEN_VARIABLE", "") == "Mesh":
        print(TAG, "Grab erbt Skalierung", o.get_editor_property("relative_scale3d"))
