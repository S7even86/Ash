# Paket 7d Task 2 (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Fraktion Wolf in DT_Relationships.
# Voraussetzung: E_Faction hat den Wert „Wolf“ (Editor-Oberfläche, Step 3). Zeile Wolf: Freund Wolf; Feind Spieler, Menschen,
# Banditen, Kleintiere, Hühner, Schweine (S7even 10.10.: „alle drei – Spieler, Banditen und andere Tiere“). Wolf zusätzlich
# als Feind bei Player, Human, Bandit (Annahme 2: Banditen/Dorfbewohner wehren sich auf Sicht). ESRPG-Eingriff ->
# docs/esrpg-changes.md, Sicherung Ash/Saved/VendorBackup/<Datum>. Mehrfach ausführbar.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_wolf_data.py" --project Ash --timeout 120   (kein Play)
import json
import unreal

TAG = "ASH-WOLFDATA"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
enum = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Enumerations/E_Faction")
enum.modify()
print(TAG, "E_Faction gespeichert", eal.save_loaded_asset(enum, only_if_is_dirty=False))

dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships")
lib = unreal.DataTableFunctionLibrary
rows = json.loads(lib.export_data_table_to_json_string(dt))
before = {r["Name"]: json.dumps(r, sort_keys=True) for r in rows}
by = {r["Name"]: r for r in rows}
by["Wolf"] = {"Name": "Wolf", "FriendlyFactions": ["Wolf"],
              "EnemyFactions": ["Player", "Human", "Bandit", "SmallAnimals", "Chickens", "Pigs"]}
for n in ("Player", "Human", "Bandit"):
    if "Wolf" not in by[n]["EnemyFactions"]:
        by[n]["EnemyFactions"].append("Wolf")
ok = lib.fill_data_table_from_json_string(dt, json.dumps(list(by.values())))
back = {r["Name"]: r for r in json.loads(lib.export_data_table_to_json_string(dt))}
if back.get("Wolf", {}).get("FriendlyFactions") != ["Wolf"]:
    raise RuntimeError(f"{TAG}: Zeile Wolf nicht übernommen (Enum-Wert „Wolf“ fehlt?) – Tabelle NICHT gespeichert")
for n, txt in before.items():   # fremde Zeilen dürfen sich nur um den Feind Wolf ändern
    r = dict(back[n]); r["EnemyFactions"] = [f for f in r["EnemyFactions"] if f != "Wolf"]
    if json.dumps(r, sort_keys=True) != txt:
        raise RuntimeError(f"{TAG}: Zeile {n} unerwartet verändert – Sicherung einspielen")
dt.modify()
print(TAG, "DT_Relationships gefüllt", ok, "gespeichert", eal.save_loaded_asset(dt, only_if_is_dirty=False))
print(TAG, "Wolf", back["Wolf"], "Bandit-Feinde", back["Bandit"]["EnemyFactions"])
