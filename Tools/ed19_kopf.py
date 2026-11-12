# Kopf-Ausschnitte (Inventar-Vorschau) nebeneinander: ed19_kopf.py ausgabe.png bild1 bild2 ...  (Namen ohne .png unter H:/ASH/Saved/qa/hm)
import sys
from PIL import Image, ImageDraw
B = "H:/ASH/Saved/qa/hm/"
box = (930, 260, 1150, 420)
ims = [Image.open(f"{B}{n}.png").convert("RGB").crop(box).resize((440, 320), Image.LANCZOS) for n in sys.argv[2:]]
bl = Image.new("RGB", (440 * len(ims), 320))
for i, (im, n) in enumerate(zip(ims, sys.argv[2:])):
    ImageDraw.Draw(im).text((4, 4), n, fill=(255, 255, 0)); bl.paste(im, (440 * i, 0))
bl.save(sys.argv[1])
