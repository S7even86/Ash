"""Inhalt einer Karte auflisten: Foliage je Mesh (Anzahl, Skalierung), statische Meshes je Asset, Landschafts-Gras (04.10., Vorbild
Brushify-Demo). Headless: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="G:/Game/Tools/inspect_map_content.py <Karte>"
Ausgabe als Warnung ASH-CONTENT ..."""
import collections
import sys
import unreal


def out(*a):
    unreal.log_warning("ASH-CONTENT " + " ".join(str(x) for x in a))


if len(sys.argv) > 1:
    unreal.EditorLoadingAndSavingUtils.load_map(sys.argv[1])
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out("Karte", world.get_path_name())
fol = collections.defaultdict(lambda: [0, 0.0, 9e9, 0.0])
for ifa in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.InstancedFoliageActor):
    for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        if not m:
            continue
        e = fol[m.get_path_name()]
        n = c.get_instance_count()
        e[0] += n
        for i in range(0, n, max(1, n // 50)):
            s = c.get_instance_transform(i, True).scale3d.z
            e[1] += s; e[2] = min(e[2], s); e[3] = max(e[3], s)
for p, (n, ssum, smin, smax) in sorted(fol.items(), key=lambda kv: -kv[1][0]):
    out("Foliage", n, p.split(".")[0], f"Skala {smin:.2f}-{smax:.2f}")
sm = collections.Counter()
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        if m:
            sm[m.get_path_name().split(".")[0]] += 1
    elif "Landscape" not in a.get_class().get_name():
        sm["CLASS " + a.get_class().get_name()] += 1
for p, n in sm.most_common(80):
    out("Actor", n, p)
for ls in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Landscape):
    mat = ls.get_editor_property("landscape_material")
    out("Landschaft", ls.get_actor_label(), mat.get_path_name() if mat else None)
