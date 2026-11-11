# Paket 7a (Kampf), Ausdauer: Im Attribut-Satz des Spielers (DT_AttributesPresets, Zeile Character_Player_Base) die
# Erholung EasyRPG.Attributes.Base.EnergyRegeneration von 1 auf 0. Grund: ESRPG hat zwei Erholungen – diese (Base.UpdateStates)
# läuft immer, nur BaseEnergyRestoration am Spieler pausiert nach einem Verbrauch. Mit beiden wäre die Spec-Pause von 1 s
# wirkungslos. Die Erholung übernimmt BaseEnergyRestoration (Tools/archiv-altes-ash/setup_combat.py). KI-Sätze bleiben unverändert.
# Über CSV; vor dem Speichern wird geprüft, dass alle anderen Zeilen unverändert sind. Änderung → docs/esrpg-changes.md.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/ash_tables/apply_combat.py   (Editor offen, kein Play)
import csv
import io
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-COMBATTAB: Play läuft – erst beenden")
LIB = unreal.DataTableFunctionLibrary
ROW = "Character_Player_Base"
OLD = '("EnergyRegeneration", (GameplayTag=(TagName="EasyRPG.Attributes.Base.EnergyRegeneration"),Value=1.000000))'
NEW = '("EnergyRegeneration", (GameplayTag=(TagName="EasyRPG.Attributes.Base.EnergyRegeneration"),Value=0.000000))'
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_AttributesPresets")
src = LIB.export_data_table_to_csv_string(dt)
header = next(csv.reader(io.StringIO(src)))
before = {r["---"]: r for r in csv.DictReader(io.StringIO(src))}
rows = {k: dict(v) for k, v in before.items()}
col = next(c for c in ("InitialAttributesMapped", "InitialAttributes") if OLD in rows[ROW][c] or NEW in rows[ROW][c])
if NEW in rows[ROW][col]:
    print("ASH-COMBATTAB schon 0 – nichts zu tun")
else:
    rows[ROW][col] = rows[ROW][col].replace(OLD, NEW)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    w.writeheader()
    w.writerows(rows.values())
    if not LIB.fill_data_table_from_csv_string(dt, buf.getvalue()):
        raise RuntimeError("ASH-COMBATTAB: Import fehlgeschlagen")
    after = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(dt)))}
    changed = [k for k, v in before.items() if k != ROW and after.get(k) != v]
    if changed or len(after) != len(before) or NEW not in after[ROW][col]:
        unreal.EditorLoadingAndSavingUtils.reload_packages([dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
        raise RuntimeError(f"ASH-COMBATTAB: unerwartete Änderung {changed[:5]} – Tabelle neu geladen, nichts gespeichert")
    dt.modify()
    print("ASH-COMBATTAB gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False),
          f"– {ROW}.{col}: EnergyRegeneration 1 -> 0, {len(after) - 1} andere Zeilen unverändert")
