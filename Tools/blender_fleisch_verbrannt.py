# 27.10. (S7even: „aus 730 ein verbranntes“): SM_Meat_02 (Scavengers Loot Pack) -> SM_Meat_Burned + T_Meat_Burned_Albedo.
# Modell leicht geschrumpft (Fleisch zieht beim Verbrennen zusammen), Albedo verkohlt: dunkelbraun mit schwarzen Flecken aus Rauschen.
# 27.10. (S7even: „spoiled meat selbst bauen“): Art „verdorben“ = SM_Meat (729, roh) -> SM_Meat_Spoiled: eingesunken, grau-grün verfärbt, Schimmelflecken.
# Aufruf: blender.exe -b --python G:/Game/Tools/blender_fleisch_verbrannt.py -- <quell-ordner SourceFiles> <ziel-ordner> [verbrannt|verdorben]
import sys
import bpy
import numpy as np

ARGS = sys.argv[sys.argv.index("--") + 1:]
QUELLE, ZIEL = ARGS[:2]
VERDORBEN = ARGS[2:] == ["verdorben"]
NAME = "Spoiled" if VERDORBEN else "Burned"
bpy.ops.wm.read_factory_settings(use_empty=True)
fbx = f"{QUELLE}/Mesh/SM_Meat.FBX" if VERDORBEN else f"{QUELLE}/Mesh/SM_Meat_02.FBX"
try:
    bpy.ops.wm.fbx_import(filepath=fbx)   # neuer FBX-Import ab Blender 4.5
except AttributeError:
    bpy.ops.import_scene.fbx(filepath=fbx)
obj = next(o for o in bpy.context.scene.objects if o.type == "MESH")
obj.name = obj.data.name = f"SM_Meat_{NAME}"
obj.scale = [s * f for s, f in zip(obj.scale, (0.98, 0.98, 0.85) if VERDORBEN else (0.94, 0.94, 0.88))]   # flacher und kleiner (verdorben: eingesunken)

img = bpy.data.images.load(f"{QUELLE}/Textures/T_Meat_Albedo.TGA")
w, h = img.size
px = np.empty(w * h * 4, np.float32)
img.pixels.foreach_get(px)
px = px.reshape(h, w, 4)
rng = np.random.default_rng(730)


def rauschen(zellen):   # Wertrauschen: grobes Zufallsgitter, weich hochgerechnet
    g = rng.random((zellen + 1, zellen + 1), np.float32)
    ys, xs = np.linspace(0, zellen, h, dtype=np.float32), np.linspace(0, zellen, w, dtype=np.float32)
    y0, x0 = np.minimum(ys.astype(int), zellen - 1), np.minimum(xs.astype(int), zellen - 1)
    fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[y0][:, x0], g[y0][:, x0 + 1]
    c, d = g[y0 + 1][:, x0], g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


n = 0.5 * rauschen(6) + 0.3 * rauschen(18) + 0.2 * rauschen(60)
kohle = np.clip((n - 0.36) / 0.18, 0, 1)[..., None]   # 0 = durchgebraten dunkelbraun, 1 = schwarz verkohlt
rgb = px[..., :3]
hell = rgb.mean(axis=2, keepdims=True)
braun = hell * np.array([0.2, 0.1, 0.055], np.float32) + rgb * 0.03   # mehr Grau als Rot, sonst wirkt es im Licht rostig
schwarz = hell * np.array([0.04, 0.035, 0.032], np.float32) + 0.008
px[..., :3] = braun * (1 - kohle) + schwarz * kohle
if VERDORBEN:   # grau-grün verfärbt, dunkle Faulstellen, weißlich-grüne Schimmelflecken
    fleck = np.clip((rauschen(40) - 0.8) / 0.08, 0, 1)[..., None]
    grau = hell * np.array([0.3, 0.27, 0.22], np.float32) + rgb * 0.4   # Fleischrot bleibt, nur fahl
    faul = hell * np.array([0.2, 0.22, 0.12], np.float32) + rgb * 0.1
    px[..., :3] = grau * (1 - kohle) + faul * kohle
    px[..., :3] = px[..., :3] * (1 - fleck) + np.array([0.45, 0.5, 0.38], np.float32) * fleck
img.pixels.foreach_set(px.ravel())
img.filepath_raw = f"{ZIEL}/T_Meat_{NAME}_Albedo.png"
img.file_format = "PNG"
img.save()

bpy.ops.export_scene.fbx(filepath=f"{ZIEL}/SM_Meat_{NAME}.fbx", use_selection=False, apply_scale_options="FBX_SCALE_UNITS",
                         bake_space_transform=False, mesh_smooth_type="FACE", path_mode="STRIP")
print("ASH-BLENDER fertig", w, h, obj.dimensions[:])
