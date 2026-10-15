# Kampfwerte Paket 7a (Plan docs/superpowers/plans/2026-10-04-paket7a-bewegung.md). Variablen legt Tools/add_combat.mjs an.
# Setzt die Klassen-Standardwerte am Spieler (BP_AshPlayerCharacter) und – sobald es sie gibt – an AC_AshLockOn/AC_AshDodge,
# dazu den ESRPG-Standard „Schadenszahlen aus“ (BP_GameSave_Settings.ShowFloatingText, Haken im Spiel-Einstellungsmenü;
# ESRPG-Eingriff → docs/esrpg-changes.md, Sicherung Ash/Saved/VendorBackup/2026-10-04). Mehrfach ausführbar.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_combat.py --timeout 120   (Editor offen, kein Play)
import os
import shutil
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-COMBATSETUP: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
VALUES = {
    "/Game/Ash/Characters/Player/BP_AshPlayerCharacter": {
        "ParryWindow": 0.2,              # Parieren: erste 0,2 s des Blocks (Spec)
        "BlockConeDegrees": 120.0,       # Block wirkt nur in diesem Kegel nach vorn (Fragerunde Kampf A4)
        "BlockStaminaCost": 10.0,        # Ausdauer je abgefangenem Treffer (Spec)
        "StaggerSeconds": 1.5,           # parierter Angreifer taumelt (Spec; Handlungssperre der KI in 7b)
        "ParryLockout": 0.5,             # nach dem Loslassen so lange kein neues Parier-Fenster (Review 04.10.: kein Dauer-Parieren)
        "AshBlockEnd": -100.0, "AshBlockStart": -100.0,
        "AttackEnergyConsumption": -15.0,     # ESRPG: negativ = Verbrauch; Spec 15 je Angriff (ESRPG-Standard −1)
        "BlockEnergyRestorationTime": 1.0,    # Regenerations-Pause nach Verbrauch (Spec 1 s; ESRPG-Standard 5)
        "BaseEnergyRestoration": 15.0,        # Erholung je Sekunde (ESRPG 5; Spec offen – Ruling, im Handtest prüfen)
        "HitReactCooldown": 2.5,              # Abgleich Tutorials 03.10.: nach einer Treffer-Reaktion 2,5 s keine neue (gegen Stunlock)
        "LastHitReact": -100.0,
    },
    "/Game/Ash/Systems/Combat/AC_AshLockOn": {"LockOnRange": 2500.0, "LockOnConeDegrees": 60.0, "TargetBarSeconds": 5.0},
    "/Game/Ash/Systems/Combat/AC_AshDodge": {"DodgeStaminaCost": 20.0, "DodgeCooldown": 0.8, "SchrittSchlagAb": 0.2, "DodgeIFrames": 0.3,
                                             "DodgeOrbitRange": 600.0, "DodgeRollDistance": 451.0,   # Handtest 04.10. (l2): Seitrolle vor einem Gegner bis 6 m im Bogen; Rollweite gemessen 336 cm
                                             "DodgeAttackCancel": 0.35,  # Handtest 04.10. (k5): Rolle aus dem eigenen Schlag ab 0,35 s (Treffer bei ca. 0,28 s)
                                             "DodgeRollSeconds": 0.7,    # Laufsperre der Rolle; Handtest 3 (12.10.): Paket-Rolle hat ihren Wurzelweg bei ~0,75 s durch, 0,95 ließ die Figur kurz stehen
                                             "LastDodge": -100.0},
}
saved = []
for path, values in VALUES.items():
    if not eal.does_asset_exist(path):
        print("ASH-COMBATSETUP noch nicht da:", path)
        continue
    bp = unreal.load_asset(path)
    cdo = unreal.get_default_object(bp.generated_class())
    for k, v in values.items():
        cdo.set_editor_property(k, v)
    ANIMS = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
    if path.endswith("BP_AshPlayerCharacter"):   # Treffer-Reaktion nach Richtung (Task 7, Zeilen aus apply_combat_anims.py)
        for d in "FBLR":
            cdo.set_editor_property(f"HitReact{d}", unreal.DataTableRowHandle(data_table=ANIMS, row_name=f"Ash_HitReact_{d}"))
    if path.endswith("AC_AshDodge"):   # Zeile der Rollen-Animation (Tools/ash_tables/apply_combat_anims.py)
        cdo.set_editor_property("DodgeAnim", unreal.DataTableRowHandle(
            data_table=unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player"), row_name="Ash_Dodge_Roll"))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    saved.append((path.split("/")[-1], eal.save_loaded_asset(bp, only_if_is_dirty=False)))
    cdo = unreal.get_default_object(bp.generated_class())   # nach dem Kompilieren neu holen (CDO-Lehre 02.10.)
    print("ASH-COMBATSETUP", path.split("/")[-1], {k: round(cdo.get_editor_property(k), 3) for k in values})
    if path.endswith("AC_AshDodge"):
        print("ASH-COMBATSETUP DodgeAnim", cdo.get_editor_property("DodgeAnim").row_name)

# ESRPG: Schadenszahlen standardmäßig aus
GS = "/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Settings"
backup = "G:/Game/Ash/Saved/VendorBackup/2026-10-04"
src = "G:/Game/Ash/Content/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Settings.uasset"
if not os.path.exists(f"{backup}/BP_GameSave_Settings.uasset"):
    os.makedirs(backup, exist_ok=True)
    shutil.copy2(src, backup)
    print("ASH-COMBATSETUP Sicherung", backup)
gs = unreal.load_asset(GS)
gcdo = unreal.get_default_object(gs.generated_class())
if gcdo.get_editor_property("ShowFloatingText"):
    gcdo.set_editor_property("ShowFloatingText", False)
    unreal.BlueprintEditorLibrary.compile_blueprint(gs)
    gs.modify()
    saved.append(("BP_GameSave_Settings", eal.save_loaded_asset(gs, only_if_is_dirty=False)))
print("ASH-COMBATSETUP ShowFloatingText Standard:", unreal.get_default_object(gs.generated_class()).get_editor_property("ShowFloatingText"))
print("ASH-COMBATSETUP gespeichert", saved)
