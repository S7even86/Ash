# Paket 7b Task 2: Fraktion „Bandit“ (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md).
# Der Wert „Bandit“ in ESRPG E_Faction wird über die Editor-Oberfläche angelegt (Python kann User-Enums nicht ändern):
# E_Faction öffnen → „Add Enumerator“ → Anzeigename „Bandit“ (03.10. per SlateInspector, siehe Ledger). Dieses Skript
# speichert E_Faction und legt in DT_Relationships die Zeile „Bandit“ an (Freund Bandit, Feind Player + Human) und trägt
# Bandit als Feind bei Player und Human ein. ESRPG-Eingriff → docs/esrpg-changes.md, Sicherung Ash/Saved/VendorBackup/2026-10-03.
# Mehrfach ausführbar. Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_bandit_faction.py --timeout 120   (kein Play)
import json
import unreal

TAG = "ASH-FACTION"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
enum = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Enumerations/E_Faction")
enum.modify()
print(TAG, "E_Faction gespeichert", eal.save_loaded_asset(enum, only_if_is_dirty=False))

dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships")
rows = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
by = {r["Name"]: r for r in rows}
by["Bandit"] = {"Name": "Bandit", "FriendlyFactions": ["Bandit"], "EnemyFactions": ["Player", "Human"]}
for n in ("Player", "Human"):
    if "Bandit" not in by[n]["EnemyFactions"]:
        by[n]["EnemyFactions"].append("Bandit")
ok = unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt, json.dumps(list(by.values())))
back = {r["Name"]: r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))}
print(TAG, "Tabelle gefüllt", ok, "Bandit", back.get("Bandit"), "Player-Feinde", back["Player"]["EnemyFactions"], "Human-Feinde", back["Human"]["EnemyFactions"])
if back.get("Bandit", {}).get("FriendlyFactions") != ["Bandit"]:
    raise RuntimeError(f"{TAG}: Zeile Bandit nicht übernommen (Enum-Wert „Bandit“ fehlt?)")
dt.modify()
print(TAG, "DT_Relationships gespeichert", eal.save_loaded_asset(dt, only_if_is_dirty=False))
