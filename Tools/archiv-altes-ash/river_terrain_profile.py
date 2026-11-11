"""Original-Geländehöhen entlang eines Flusses (05.10., Brushify-Tal: S7even zieht den Fluss grob, Claude rechnet das Gefälle).
Headless im Lager auf der unveränderten Brushify-Demokarte (gleiche Landschaft wie L_AshValley, ohne Flussbett).
Liest Ash/Saved/Valley/river_user.json (samples = [s m, x m, y m, z m]), misst je Probe die Landschaft in der Mitte und
5/10 m seitlich (nur Landschafts-Treffer, Bäume/Felsen werden übersprungen) und schreibt Ash/Saved/Valley/river_terrain.json.
Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript -script="G:/Game/Tools/river_terrain_profile.py" -unattended -nullrhi"""
import json
import math
import unreal

SRC, DST = "G:/Game/Ash/Saved/Valley/river_user.json", "G:/Game/Ash/Saved/Valley/river_terrain.json"
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Vendor/Brushify/Maps/Fantasy/Fantasy")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


# Strahl blockiert am ersten Treffer -> alles außer der Landschaft ignorieren
IGNORE = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
          if not isinstance(a, unreal.LandscapeProxy)]


def land(x, y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x * 100, y * 100, 100000), unreal.Vector(x * 100, y * 100, -100000),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, True, IGNORE, unreal.DrawDebugTrace.NONE, True)
    if not h:
        return None
    t = h.to_tuple()
    return round(t[4].z / 100, 2) if isinstance(t[9], unreal.LandscapeProxy) else None


smp = json.load(open(SRC))["samples"]
out = []
for i, (s, x, y, _) in enumerate(smp):
    a, b = smp[max(0, i - 1)], smp[min(len(smp) - 1, i + 1)]
    dx, dy = b[1] - a[1], b[2] - a[2]
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln
    out.append([s, x, y] + [land(x + nx * o, y + ny * o) for o in (-10, -5, 0, 5, 10)])
json.dump({"spalten": ["s", "x", "y", "-10", "-5", "0", "+5", "+10"], "proben": out}, open(DST, "w"))
miss = sum(1 for r in out for v in r[3:] if v is None)
unreal.log_warning(f"ASH-PROFIL {len(out)} Proben, ohne Landschafts-Treffer {miss}")
