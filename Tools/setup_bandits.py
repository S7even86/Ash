# Paket 7b Task 4 (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md): Werte der Banditen.
#   /Game/Ash/Characters/Enemies/DT_AshEnemyAttributes  eigene Attribut-Vorlagen (Struktur ESRPG STR_AttributesPreset, Werte wie
#     ESRPG Character_Base, aber Leben laut Plan Task 7: Bandit 120, Anführer 250) – ESRPG-Tabelle bleibt unverändert.
#   BP_AshEnemy_Bandit_Base: AshAttributesRow = Ash_Bandit, keine Zufalls-Rüstung/-Meshes (Jess ist unsichtbar; Rüstung würde
#     als Beute fallen), Rüstung fällt nicht und zählt nicht (UseEquipmentAttributes aus – Werte kommen nur aus der Tabelle).
# AC_AshBandit.ApplyStats setzt die Vorlage im Spiel (Tools/add_bandit.mjs). Mehrfach ausführbar.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_bandits.py --timeout 300   (kein Play)
import json
import unreal

TAG = "ASH-BANDITSETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
EN = "/Game/Ash/Characters/Enemies"
DT = f"{EN}/DT_AshEnemyAttributes"
ESRPG_DT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_AttributesPresets")
ROWS = {"Ash_Bandit": {"MaxHealth": 120, "Damage": 10}, "Ash_BanditLeader": {"MaxHealth": 250, "Damage": 20}}

dt = unreal.load_asset(DT)
if not dt:
    f = unreal.DataTableFactory()
    f.set_editor_property("struct", ESRPG_DT.get_editor_property("row_struct"))
    dt = unreal.AssetToolsHelpers.get_asset_tools().create_asset("DT_AshEnemyAttributes", EN, unreal.DataTable, f)
    print(TAG, "Tabelle angelegt", DT)
base_row = [r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(ESRPG_DT)) if r["Name"] == "Character_Base"][0]
rows = []
for name, vals in ROWS.items():
    r = json.loads(json.dumps(base_row))
    r["Name"] = name
    r["PresetHandle"] = {"DataTable": dt.get_path_name(), "RowName": name}
    for k, v in vals.items():
        r["InitialAttributesMapped"][k]["Value"] = v
    rows.append(r)
print(TAG, "Tabelle gefüllt", unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt, json.dumps(rows)),
      unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))
dt.modify()
eal.save_loaded_asset(dt, only_if_is_dirty=False)

bp = unreal.load_asset(f"{EN}/BP_AshEnemy_Bandit_Base")
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("AshAttributesRow", unreal.DataTableRowHandle(data_table=dt, row_name="Ash_Bandit"))
for k in ("RandomizeEquipment", "DropEquipmentItemsOnDeath", "RandomizeMeshes", "UseEquipmentAttributes"):
    cdo.set_editor_property(k, False)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
print(TAG, "Grundfigur gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
cdo = unreal.get_default_object(bp.generated_class())
print(TAG, "Werte", cdo.get_editor_property("AshAttributesRow").row_name, {k: cdo.get_editor_property(k) for k in ("RandomizeEquipment", "DropEquipmentItemsOnDeath", "RandomizeMeshes", "UseEquipmentAttributes")})
for p in ["/Game/Ash/Systems/Combat/AC_AshBandit"]:
    a = unreal.load_asset(p)
    a.modify()
    print(TAG, "gespeichert", p.split("/")[-1], eal.save_loaded_asset(a, only_if_is_dirty=False))
