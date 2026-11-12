# ed32: Kontaktbogen aus Bildern. Aufruf: python ed32_blatt.py ziel.png bild1:x0,y0,x1,y1[:faktor] ...  (Ausschnitt vergroessert, beschriftet)
import sys
from PIL import Image, ImageDraw
tiles = []
for a in sys.argv[2:]:
    p = a.split(":"); im = Image.open(p[0]); box = tuple(int(v) for v in p[1].split(","))
    c = im.crop(box); f = float(p[2]) if len(p) > 2 else 1
    c = c.resize((int(c.width * f), int(c.height * f)), Image.LANCZOS)
    ImageDraw.Draw(c).text((4, 4), p[0].split("/")[-1][:-4], fill=(255, 255, 0))
    tiles.append(c)
W = sum(t.width for t in tiles); H = max(t.height for t in tiles)
out = Image.new("RGB", (W, H)); x = 0
for t in tiles: out.paste(t, (x, 0)); x += t.width
out.save(sys.argv[1]); print(out.size)
