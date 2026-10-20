# Prüfung Paket 7a Task 5 (ohne Play): Kampf-Animationen auf dem MetaHuman und ihre Tabellenzeilen.
# Aufruf: Tools/run_check.sh Tools/check_combat_anims.py ASH-CANIMCHECK   (Editor offen, kein Play)
import csv
import io
import unreal

TAG = "ASH-CANIMCHECK"
# 20.10.: veraltet – erwartet die Ninja-Treffer von Paket 7a, seit 12.10. durch die Survival-Pack-Clips ersetzt (Animations-Ordnung 20.10.).
raise SystemExit(f"{TAG} veraltet seit 12.10. (Ninja-Treffer aus Paket 7a); Kampf-Animationen prüft check_kampf.py / check_bogen.py schlag")
R = "/Game/Ash/Characters/Animations/Retargeted"
errs = []
WANT = {"Ash_Dodge_Roll": "Roll_MH", "Ash_HitReact_F": "NinjaTorsoHit_01_MH", "Ash_HitReact_B": "NinjaTorsoBackHit_01_MH",
        "Ash_HitReact_L": "NinjaLArmHit_01_MH", "Ash_HitReact_R": "NinjaRArmHit_01_MH"}
for row, name in WANT.items():
    a = unreal.load_asset(f"{R}/{name}") if unreal.EditorAssetLibrary.does_asset_exist(f"{R}/{name}") else None
    if a is None:
        errs.append(f"{name} fehlt")
        continue
    skel = a.get_editor_property("skeleton").get_name()
    ln = a.get_play_length()
    print(f"{TAG} {name}: {ln:.2f} s, Root Motion {a.get_editor_property('enable_root_motion')}, Skelett {skel}")
    if skel != "metahuman_base_skel":
        errs.append(f"{name}: Skelett {skel}")
    if not a.get_editor_property("enable_root_motion"):
        errs.append(f"{name}: ohne Root Motion")
    if not 0.4 <= ln <= 3.0:
        errs.append(f"{name}: Länge {ln:.2f} s")
dt = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
rows = {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}
for row, name in WANT.items():
    if row not in rows:
        errs.append(f"Tabellenzeile {row} fehlt")
    elif f"{R}/{name}.{name}" not in rows[row]["AnimationToPlay"] or 'SlotName="DefaultSlot"' not in rows[row]["AnimationToPlay"]:
        errs.append(f"Tabellenzeile {row} zeigt nicht auf {name} (Slot DefaultSlot)")
# Handtest 04.10. (k7: „Rolle etwas länger, Figur steht zu ruckartig wieder“): Tempo 0,9. Messung 07.10. (check_dodge_release):
# Ausblenden 0,4 s mit Auslöser -1 begann 0,4 s VOR dem Ende -> Rolle nach 0,6 s abgebrochen, Figur schnappt hoch („springt
# zurück, ruckelt“). Jetzt: Ausblend-Auslöser 0,1 s vor dem Ende (die Rolle läuft ganz durch), weich 0,3 s ins Stehen.
roll = rows.get("Ash_Dodge_Roll", {}).get("AnimationToPlay", "")
print(f"{TAG} Rolle: {roll[roll.find('BlendOutTime'):roll.find(',InTimeToStart')]}")
if "InPlayRate=0.900000" not in roll or "BlendOutTime=0.300000" not in roll or "BlendOutTriggerTime=0.100000" not in roll:
    errs.append("Rolle: erwartet Tempo 0,9, Ausblenden 0,3 s, Ausblend-Auslöser 0,1 s vor dem Ende (k7, 07.10.)")
for e in errs:
    print(f"{TAG} FEHLER {e}")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
