# Paket 7a Task 5: Zeilen für Ausweichen und Treffer nach Richtung in DT_AshAnimations_Player (eigene Kopie der ESRPG-Tabelle,
# kein ESRPG-Eingriff). Abgespielt über ESRPG TryPlayMontageOrAnimation (Spalte AnimationToPlay = Sequenz + Slot, wie
# HitReaction_Default). Slot DefaultSlot = ganzer Körper (wie ESRPG-Schaufel/Zauber), damit Rolle und Taumeln die Beine bewegen.
#   Ash_Dodge_Roll     Roll_MH (Flexible Combat System, S7even 04.10.: Rolle), Tempo 0,9, Ausblenden 0,3 s ab 0,1 s vor dem Ende (07.10.)
#   Ash_HitReact_F/B/L/R  Close Combat: Oberkörper vorn/hinten, linker/rechter Arm – 1,5-fach schneller (Originale ~2,5 s)
# Über CSV; vor dem Speichern wird geprüft, dass alle anderen Zeilen unverändert sind. Mehrfach ausführbar.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/ash_tables/apply_combat_anims.py   (Editor offen, kein Play)
import csv
import io
import unreal

# 13.10.: ABGELÖST. Ash_Dodge_Roll und Ash_HitReact_F/B/L/R schreibt seit Teilprojekt A / Handtest 2 Tools/bewegung_setup.py aktionen
# (Paket-Animationen aus Bewegung/MH, eigene Rollen-Kopie). Ein Lauf hier setzte sie auf die alten Animationen (Roll_MH, Ninja…) zurück.
raise RuntimeError("ASH-ANIMTAB: veraltet – Rolle und Treffer-Reaktionen setzt Tools/bewegung_setup.py aktionen")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-ANIMTAB: Play läuft – erst beenden")
LIB = unreal.DataTableFunctionLibrary
R = "/Game/Ash/Characters/Animations/Retargeted"
MONTAGE_NONE = "(Montage=None,InPlayRate=1.000000,InTimeToStartMontageAt=0.000000,StopAllMontages=True)"


def anim(name, rate, blend_in=0.1, blend_out=0.2, trigger=-1.0):
    return (f"(Anim=\"/Script/Engine.AnimSequence'{R}/{name}.{name}'\",SlotName=\"DefaultSlot\",BlendInTime={blend_in:.6f},"
            f"BlendOutTime={blend_out:.6f},InPlayRate={rate:.6f},LoopCount=1,BlendOutTriggerTime={trigger:.6f},InTimeToStartMontageAt=0.000000)")


ROWS = {
    # Handtest 04.10. (k7): Tempo 0,9 (vorher 1,0). Messung 07.10. (check_dodge_release): Ausblenden 0,4 s mit Auslöser -1 begann
    # 0,4 s vor dem Ende -> Rolle nach 0,6 s abgebrochen („bricht ab, springt zurück“). Auslöser 0,1 s vor dem Ende: die Rolle
    # läuft ganz durch (1,0 s), danach 0,3 s weich ins Stehen.
    "Ash_Dodge_Roll": anim("Roll_MH", 0.9, 0.05, 0.3, 0.1),
    "Ash_HitReact_F": anim("NinjaTorsoHit_01_MH", 1.5),
    "Ash_HitReact_B": anim("NinjaTorsoBackHit_01_MH", 1.5),
    "Ash_HitReact_L": anim("NinjaLArmHit_01_MH", 1.5),
    "Ash_HitReact_R": anim("NinjaRArmHit_01_MH", 1.5),
}
dt = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
src = LIB.export_data_table_to_csv_string(dt)
header = next(csv.reader(io.StringIO(src)))
before = {r["---"]: r for r in csv.DictReader(io.StringIO(src))}
rows = {k: dict(v) for k, v in before.items()}
for k, a in ROWS.items():
    rows[k] = {"---": k, "MontageToPlay": MONTAGE_NONE, "AnimationToPlay": a}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
w.writeheader()
w.writerows(rows.values())
if not LIB.fill_data_table_from_csv_string(dt, buf.getvalue()):
    raise RuntimeError("ASH-ANIMTAB: Import fehlgeschlagen")
after = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(dt)))}
changed = [k for k, v in before.items() if k not in ROWS and after.get(k) != v]
missing = [k for k in ROWS if k not in after or R not in after[k]["AnimationToPlay"]]
if changed or missing:
    unreal.EditorLoadingAndSavingUtils.reload_packages([dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
    raise RuntimeError(f"ASH-ANIMTAB: andere Zeilen verändert {changed[:5]} / fehlend {missing} – nichts gespeichert")
dt.modify()
print("ASH-ANIMTAB gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False),
      f"- Zeilen {sorted(ROWS)}, {len(after) - len(ROWS)} andere unverändert")
