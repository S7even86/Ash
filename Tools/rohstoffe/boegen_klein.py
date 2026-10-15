# Ein gemeinsamer Bogen für kleine Gruppen: Aufruf boegen_klein.py <Bilderordner> <Ausgabe.jpg> <Gruppe> [<Gruppe> ...]
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont
D, OUT, groups = sys.argv[1], sys.argv[2], sys.argv[3:]
fs = [f for g in groups for f in sorted(glob.glob(f"{D}/{g}__*.png"))]
C, W, H = 4, 300, 200
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
R = (len(fs) + C - 1) // C
sh = Image.new("RGB", (C * W, R * (H + 22)), "#1b1b1b"); dr = ImageDraw.Draw(sh)
for i, f in enumerate(fs):
    x, y = (i % C) * W, (i // C) * (H + 22)
    sh.paste(Image.open(f).convert("RGB").resize((W - 4, H)), (x + 2, y))
    dr.text((x + 4, y + H + 2), os.path.basename(f)[:-4].replace("__", " ")[:44], fill="white", font=font)
sh.save(OUT, quality=80); print(len(fs))
