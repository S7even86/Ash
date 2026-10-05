"""Sauberes Höhenraster der Original-Landschaft (05.10., Fluss bis zum Kartenrand planen).
Headless im Lager auf der unveränderten Brushify-Demokarte. Nur Landschafts-Treffer (Bäume, Felsen, Häuser werden ignoriert,
anders als survey.json). Schreibt Ash/Saved/Valley/heightgrid.json: {"step": 8, "n": 255, "h": [[z m je Y] je X]}.
Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript -script="G:/Game/Tools/valley_heightgrid.py" -unattended -nullrhi"""
import json
import unreal

STEP, N = 8.0, 255
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Vendor/Brushify/Maps/Fantasy/Fantasy")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
IGNORE = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
          if not isinstance(a, unreal.LandscapeProxy)]
h = []
miss = 0
for i in range(N):
    row = []
    for j in range(N):
        x, y = (i + 0.5) * STEP * 100, (j + 0.5) * STEP * 100
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 100000), unreal.Vector(x, y, -100000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, IGNORE, unreal.DrawDebugTrace.NONE, True)
        z = round(hit.to_tuple()[4].z / 100, 2) if hit else None
        miss += z is None
        row.append(z)
    h.append(row)
json.dump({"step": STEP, "n": N, "h": h}, open("G:/Game/Ash/Saved/Valley/heightgrid.json", "w"))
unreal.log_warning(f"ASH-GRID {N}x{N} Raster {STEP} m, ohne Treffer {miss}")
