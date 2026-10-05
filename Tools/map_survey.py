"""Kartenvermessung (05.10., Brushify-Tal: Fluss und POIs planen). Headless im Lager auf der Brushify-Demokarte (gleiche Karte wie
L_AshValley, ohne World Partition). Schreibt Ash/Saved/Valley/survey.json:
  hoehen   - 128 x 128 Raster (16 m), Geländehöhe in m (Strahl nur gegen die Landschaft)
  baeume   - Anzahl Baum-Instanzen je Rasterzelle (Brushify Pine/Spruce)
  objekte  - Einzel-Actors je Gruppe (Haus, Festung, Mühle, Zaun, Brücke, Fels, Klippe, Ruine ...) mit Position in m
Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript -script="G:/Game/Tools/map_survey.py" -unattended -nullrhi"""
import collections
import json
import unreal

unreal.EditorLoadingAndSavingUtils.load_map("/Game/Vendor/Brushify/Maps/Fantasy/Fantasy")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
N, STEP = 128, 16.0
ls = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Landscape)
heights = []
for i in range(N):
    row = []
    for j in range(N):
        x, y = (i + 0.5) * STEP * 100, (j + 0.5) * STEP * 100
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 100000), unreal.Vector(x, y, -100000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [a for a in eas.get_all_level_actors()
                                                     if not isinstance(a, unreal.LandscapeProxy)] if False else [],
                                                     unreal.DrawDebugTrace.NONE, True)
        z = None
        if hit:
            t = hit.to_tuple()
            z = round(t[4].z / 100, 1)
        row.append(z)
    heights.append(row)
trees = [[0] * N for _ in range(N)]
for ifa in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
    for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        if not m or not any(k in m.get_name() for k in ("Pine", "Spruce", "Tree")):
            continue
        for k in range(c.get_instance_count()):
            t = c.get_instance_transform(k, True).translation
            i, j = int(t.x / 100 / STEP), int(t.y / 100 / STEP)
            if 0 <= i < N and 0 <= j < N:
                trees[i][j] += 1
GROUPS = [("Festung", ("Fort", "Wall", "Tower", "Gate", "Palisade")), ("Muehle", ("Windmill",)), ("Bruecke", ("Bridge",)),
          ("Haus", ("House", "Building", "Roof", "Hut", "Barn", "Shed", "Tavern", "Inn", "Smith", "Stable")),
          ("Zaun", ("Fence",)), ("Ruine", ("Ruin", "Rubble")), ("Klippe", ("Cliff",)), ("Fels", ("Rock", "Boulder")),
          ("Weg", ("Road", "Path", "Planks", "Cobble")), ("Wasser", ("Water", "Lake", "River", "Pond"))]
objs = collections.defaultdict(list)
for a in eas.get_all_level_actors():
    n = a.get_class().get_name()
    if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
        n = a.static_mesh_component.static_mesh.get_name()
    elif n in ("InstancedFoliageActor", "Landscape", "ProceduralFoliageBlockingVolume", "ProceduralFoliageVolume"):
        continue
    g = next((g for g, keys in GROUPS if any(k.lower() in n.lower() for k in keys)), None)
    if g:
        l = a.get_actor_location()
        objs[g].append([round(l.x / 100), round(l.y / 100), round(l.z / 100), n])
json.dump({"n": N, "step": STEP, "hoehen": heights, "baeume": trees, "objekte": objs},
          open("G:/Game/Ash/Saved/Valley/survey.json", "w"))
unreal.log_warning("ASH-SURVEY " + ", ".join(f"{g} {len(v)}" for g, v in objs.items()) + f"; Bäume {sum(map(sum, trees))}")
