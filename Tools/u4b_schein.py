# U4b: Knopf-Schein nach HUD-Vorgabe §3b (Maus: Schein #D9A84A) als weiches Rechteck-Leuchten, 64 x 64, für 9-Slice (Rand 0,5).
# Weiß, Farbe kommt im Widget dazu. Kante des Knopfs liegt 16 px innen; außen weich (Sigma 5 px), innen kurz.
# Aufruf: python Tools/u4b_schein.py  ->  Tools/u4b_assets/T_AshKnopfSchein.png
import math
from PIL import Image

N, KANTE, R = 64, 16, 3.0
img = Image.new("RGBA", (N, N), (255, 255, 255, 0))
px = img.load()
for y in range(N):
    for x in range(N):
        # Abstand zur Kante eines abgerundeten Rechtecks (innen negativ)
        dx = max(KANTE + R - (x + 0.5), (x + 0.5) - (N - KANTE - R), 0)
        dy = max(KANTE + R - (y + 0.5), (y + 0.5) - (N - KANTE - R), 0)
        d = math.hypot(dx, dy) - R
        if d < 0:
            d = max(-(min(x + 0.5 - KANTE, N - KANTE - x - 0.5, y + 0.5 - KANTE, N - KANTE - y - 0.5)), d)
        s = 5.0 if d >= 0 else 2.5
        a = math.exp(-(d * d) / (2 * s * s))
        px[x, y] = (255, 255, 255, int(255 * a))
img.save("G:/Game/Tools/u4b_assets/T_AshKnopfSchein.png")
print("ok")
