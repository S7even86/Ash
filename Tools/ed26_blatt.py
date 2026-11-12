# Kontaktbogen aus ed26-Bildern: python ed26_blatt.py <ziel.png> <spalten> <bild>...   (Kacheln 640x360)
import sys
from PIL import Image
ziel, sp, bilder = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
zl = (len(bilder) + sp - 1) // sp
b = Image.new("RGB", (640 * sp, 360 * zl))
for i, f in enumerate(bilder):
    b.paste(Image.open(f).convert("RGB").resize((640, 360)), ((i % sp) * 640, (i // sp) * 360))
b.save(ziel)
