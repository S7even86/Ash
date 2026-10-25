# Kleidung 25.10.: neutrale AO-Textur für die Bruche (siehe Tools/kleidung_setup.py bruche_ao). Die Epic-Textur DG_bodyShapeA_Short_AO
# hat Rot = AO (am Bund 0 -> dunkler Bund), Grün = 255, Blau = 0; hier dieselben Kanäle ohne Abdunklung, einfarbig, darum klein.
# Aufruf: python Tools/kleidung_bruche_ao.py  -> Tools/blender/out/kleidung/T_AshBruche_AO.png
from PIL import Image

Image.new("RGB", (16, 16), (255, 255, 0)).save("G:/Game/Tools/blender/out/kleidung/T_AshBruche_AO.png")
print("geschrieben T_AshBruche_AO.png")
