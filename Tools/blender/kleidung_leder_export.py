# Kleidung Aufgabe 1 (Plan docs/superpowers/plans/2026-10-25-kleidung.md): Lederrüstung MetaHuman (Sketchfab, DevonLux) in drei
# einzelne FBX zerlegen. Die Quelldatei enthält vier gleiche MetaHuman-Skelette (root, root.001 …) mit je Kleidungsteil + Haut-Teil
# (Torso, Legs, CustomFeet, Hands). Beim UE-Import aller vier auf einmal bekamen die Knochen Ziffern (pelvis3) und Kleidung und Haut
# wurden verschmolzen. Hier: je Teil nur das Kleidungsstück mit seinem Skelett, Knochen heißen wie im MetaHuman (root statt root.003).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/kleidung_leder_export.py -- <ein.fbx> <ausordner>
# Ausgabe: <ausordner>/SK_Leather_Chest.fbx, SK_Leather_Pants.fbx, SK_Leather_Boots.fbx
import os
import sys

import bpy

TEILE = {"Leather_Chest": "SK_Leather_Chest", "Leather_Pants": "SK_Leather_Pants", "Leather_Boots": "SK_Leather_Boots"}
ein, aus = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(aus, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=ein)

for mesh_name, datei in TEILE.items():
    mesh = bpy.data.objects[mesh_name]
    arm = next(m.object for m in mesh.modifiers if m.type == "ARMATURE" and m.object)
    for o in bpy.data.objects:
        o.select_set(False)
    # Skelett-Objekt heißt root/root.001 …: in UE wird der Objektname zum Wurzelknochen -> auf "root" setzen
    alt = arm.name
    arm.name = "root"
    arm.data.name = "root"
    mesh.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    pfad = os.path.join(aus, datei + ".fbx")
    bpy.ops.export_scene.fbx(filepath=pfad, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                             apply_unit_scale=True, mesh_smooth_type="FACE", use_armature_deform_only=False)
    print("LEDEREXPORT", datei, "Knoten", len(mesh.data.vertices), "Knochen", len(arm.data.bones), "Skelett war", alt, "->", pfad)
    arm.name = alt
    arm.data.name = alt
