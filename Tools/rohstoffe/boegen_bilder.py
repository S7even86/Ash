# Kontaktbögen aus den gerenderten Kandidatenbildern: <Ordner>/<Gruppe>__<nr>_<Paket>_<Name>.png -> <Ordner>/bogen_bilder_<Gruppe>.jpg
import os, sys, glob, collections
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]; C = 4; W, H = 300, 200
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
g = collections.defaultdict(list)
for f in sorted(glob.glob(D + "/*__*.png")):
    n = os.path.basename(f); g[n.split("__")[0]].append(f)
for k, fs in g.items():
    R = (len(fs) + C - 1) // C
    sh = Image.new("RGB", (C * W, R * (H + 22)), "#1b1b1b"); dr = ImageDraw.Draw(sh)
    for i, f in enumerate(fs):
        x, y = (i % C) * W, (i // C) * (H + 22)
        sh.paste(Image.open(f).convert("RGB").resize((W - 4, H)), (x + 2, y))
        t = os.path.basename(f)[:-4].split("__")[1]
        dr.text((x + 4, y + H + 2), t[:44], fill="white", font=font)
    sh.save(f"{D}/bogen_bilder_{k}.jpg", quality=80); print(k, len(fs))
