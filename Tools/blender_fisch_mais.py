# 27.10. (S7even: gebratene Fische 2–4 und geschroteter Mais fehlen – „bau da etwas“). Bereitet die Quellen für das Lager vor:
#  - T_FishnMeat_Fried_A: Fisch-/Fleisch-Atlas der Viking Village Props goldbraun gebraten (für Fisch 2 = 558 SM_Fish_01c)
#  - T_FoodSeed_Corn_A: Saatkorn-Textur der Viking-Saatsäcke maisgelb umgefärbt (Sack 565 = geschroteter Mais)
#  - SM_Fish0 / SM_Fish1: Fishing-System-Fische (750/751) ohne Skelett als feste Modelle (Gegenstand statt Tier)
# Eingang: Exporte aus dem Lager (T_FishnMeat_01a_A.tga, T_FoodSeed_01a_A.tga, SK_Fish0.fbx, SK_Fish1.fbx) im selben Ordner.
# Aufruf: blender.exe -b --python G:/Game/Tools/blender_fisch_mais.py -- <ordner>
import sys
import bpy
import numpy as np

ORDNER = sys.argv[sys.argv.index("--") + 1]
rng = np.random.default_rng(558)


def umfaerben(quelle, ziel, f):
    img = bpy.data.images.load(f"{ORDNER}/{quelle}")
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    rgb = px[..., :3]
    px[..., :3] = np.clip(f(rgb, rgb.mean(axis=2, keepdims=True), h, w), 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw, img.file_format = f"{ORDNER}/{ziel}", "PNG"
    img.save()


def gebraten(rgb, hell, h, w):   # goldbraun, stellenweise dunkle Röststellen
    g = rng.random((25, 25), np.float32)
    flecken = np.kron(g, np.ones((h // 25 + 1, w // 25 + 1), np.float32))[:h, :w, None]
    braun = hell * np.array([1.05, 0.62, 0.3], np.float32) + rgb * 0.15
    return braun * (1 - 0.45 * (flecken > 0.75))


def maisgelb(rgb, hell, h, w):   # gleiche Körnung, Farbe von Maisschrot
    return hell * np.array([1.55, 1.15, 0.35], np.float32) + 0.04


umfaerben("T_FishnMeat_01a_A.tga", "T_FishnMeat_Fried_A.png", gebraten)
umfaerben("T_FoodSeed_01a_A.tga", "T_FoodSeed_Corn_A.png", maisgelb)

for n in ("0", "1"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=f"{ORDNER}/SK_Fish{n}.fbx")
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH":
            for m in [m for m in o.modifiers if m.type == "ARMATURE"]:
                o.modifiers.remove(m)
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
            o.vertex_groups.clear()
        else:
            bpy.data.objects.remove(o)
    for o in bpy.context.scene.objects:
        o.name = o.data.name = f"SM_Fish{n}"
    bpy.ops.export_scene.fbx(filepath=f"{ORDNER}/SM_Fish{n}.fbx", use_selection=False, apply_scale_options="FBX_SCALE_UNITS",
                             bake_space_transform=False, mesh_smooth_type="FACE", path_mode="STRIP", add_leaf_bones=False)
    print("ASH-BLENDER", n, [(o.name, tuple(round(d, 3) for d in o.dimensions)) for o in bpy.context.scene.objects])
