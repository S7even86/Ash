"""Durchsicht 06.10.: Die Setup-Skripte speichern geteilte Blueprints (ESRPG, Spielfigur, Temperatur) nur, wenn sie sich wirklich
geändert haben – sonst landen unfertige Änderungen anderer Fenster mit auf der Platte.
Lässt Tools/setup_crafting.py und Tools/setup_water.py je zweimal laufen; der zweite Lauf darf keine dieser Dateien neu schreiben.
Aufruf: ue_remote.py G:/Game/Tools/check_setup_saves.py --project Ash   (Editor offen, kein Play)"""
import os
import runpy
import unreal

TAG = "ASH-SAVECHECK"
SHARED = ["/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent",
          "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Workbench",
          "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_Well",
          "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_WaterStorage",
          "/Game/Ash/Characters/Player/BP_AshPlayerCharacter",
          "/Game/Ash/Systems/Survival/AC_AshTemperature"]
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())


def mtimes():
    return {p: os.path.getmtime(os.path.join(CONTENT, p[len("/Game/"):] + ".uasset")) for p in SHARED}


errs = []
for script in ("setup_crafting.py", "setup_water.py"):
    runpy.run_path(f"G:/Game/Tools/{script}", run_name="__main__")          # erster Lauf darf speichern (z. B. nach add_*.mjs)
    before = mtimes()
    runpy.run_path(f"G:/Game/Tools/{script}", run_name="__main__")
    rewritten = [p.split("/")[-1] for p, t in mtimes().items() if t != before[p]]
    print(f"{TAG} {script} zweiter Lauf: neu geschrieben {rewritten}")
    if rewritten:
        errs.append(f"{script} schreibt unverändert {rewritten} neu")
for e in errs:
    print(f"{TAG} FEHLER {e}")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
