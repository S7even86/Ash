# 28.10. Essen-Umzug Fortsetzung A2: Saatkorn-Textur der Viking-Saatsäcke (T_FoodSeed_01a_A) je Sorte eingefärbt – Rübe, Kürbis, Paprika,
# Kohl (Mais nutzt das gelbe Korn von Maisschrot). Farben sind Vorschläge. Gleiche Körnung, nur Farbe (Helligkeit × Farbton).
# Aufruf: blender.exe -b --python G:/Game/Tools/blender_samen.py -- <ordner mit T_FoodSeed_01a_A.tga>
import sys
import bpy
import numpy as np

ORDNER = sys.argv[sys.argv.index("--") + 1]
FARBE = {"Beet": (0.95, 0.45, 0.35), "Pumpkin": (1.55, 1.45, 1.05), "Pepper": (1.5, 1.3, 0.65), "Cabbage": (0.5, 0.33, 0.24)}
for name, f in FARBE.items():
    img = bpy.data.images.load(f"{ORDNER}/T_FoodSeed_01a_A.tga")
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    hell = px[..., :3].mean(axis=2, keepdims=True)
    px[..., :3] = np.clip(hell * np.array(f, np.float32) + 0.02, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw, img.file_format = f"{ORDNER}/T_AshSeeds_{name}_BaseColor.png", "PNG"
    img.save()
    print("ASH-SAMEN", name)
