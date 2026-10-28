# Kleidung 28.10.: mehrere umgebundene Stücke (gleiches MetaHuman-Skelett aus kleidung_umbinden.py) zu einem Modell für einen Platz
# zusammenlegen, z. B. Handschuhe + Armschienen des Schurken-Sets auf den Platz Hände. Materialplätze bleiben getrennt.
# Aufruf: blender -b -P Tools/blender/kleidung_zusammen.py -- <aus.fbx> <SK_Name> <ein1.fbx> <ein2.fbx> [...]
import sys
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
AUS, NAME, EIN = args[0], args[1], args[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
arm, meshes = None, []
for i, p in enumerate(EIN):
    vor = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=p)
    neu = [o for o in bpy.data.objects if o not in vor]
    a = next(o for o in neu if o.type == "ARMATURE")
    ms = [o for o in neu if o.type == "MESH"]
    if arm is None:
        arm = a
    else:
        for m in ms:
            mw = m.matrix_world.copy()
            m.parent = arm; m.matrix_world = mw
            for mod in m.modifiers:
                if mod.type == "ARMATURE":
                    mod.object = arm
        for o in neu:
            if o not in ms:
                bpy.data.objects.remove(o, do_unlink=True)
    meshes += ms
bpy.ops.object.select_all(action="DESELECT")
for m in meshes:
    m.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.join()
meshes[0].name = meshes[0].data.name = NAME
for o in bpy.data.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=AUS, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                         apply_unit_scale=True, mesh_smooth_type="FACE", use_armature_deform_only=False)
print("ZUSAMMEN", NAME, len(meshes[0].data.vertices), "Punkte, Plätze", [m.name for m in meshes[0].data.materials], "->", AUS)
