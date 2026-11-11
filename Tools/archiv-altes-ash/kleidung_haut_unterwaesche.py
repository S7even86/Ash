# Kleidung 25.10.: gemalte Unterwäsche aus der gebackenen Hauttextur des MetaHuman-Körpers entfernen (S7even: „Ich kann immerfort durch den
# Charakter durchsehen“ – Haut per Maske wegzunehmen reißt Löcher; also bleibt die Haut unter der Bruche ganz, nur die graue Unterwäsche
# wird mit Hautfarbe übermalt). Eingabe: Export von T_Body_BC (kleidung_setup.py haut_export), Ausgabe: T_AshBody_BC.png fürs
# Einlesen (kleidung_setup.py haut_import). Grau = geringe Sättigung; Füllung = Hautfarbe aus der Umgebung (grob aufgelöst, weich geblendet).
# Aufruf: python Tools/kleidung_haut_unterwaesche.py [ein.png] [aus.png]
import sys

import numpy as np
from PIL import Image, ImageFilter

EIN = sys.argv[1] if len(sys.argv) > 1 else "G:/Game/Ash/Saved/KleidungSichtung/haut_Basecolor Baked.png"
AUS = sys.argv[2] if len(sys.argv) > 2 else "G:/Game/Tools/blender/out/kleidung/T_AshBody_BC.png"

im = Image.open(EIN).convert("RGB")
a = np.asarray(im).astype(np.float32)
mx, mn = a.max(axis=2), a.min(axis=2)
saett = (mx - mn) / np.maximum(mx, 1.0)
grau = (saett < 0.12) & (mx > 60) & (mx < 200)          # Unterwäsche: grau, mittelhell; Haut ist deutlich gesättigt
maske = Image.fromarray((grau * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))   # Rand mitnehmen (Säume, Kantenglättung)
print("UNTERWAESCHE Pixel", int(grau.sum()), "=", round(100 * grau.mean(), 2), "% der Textur")

# Füllung: Bild grob (256) ohne die Unterwäsche, Lücken schrittweise aus den Nachbarn schließen, dann hochziehen
K = 256
klein = np.asarray(im.resize((K, K), Image.BOX)).astype(np.float32)
mk = np.asarray(maske.resize((K, K), Image.BOX)).astype(np.float32) / 255.0
bekannt = mk < 0.5
farbe = klein * bekannt[..., None]
gewicht = bekannt.astype(np.float32)
for _ in range(K):
    if gewicht.min() > 0:
        break
    f = np.zeros_like(farbe); g = np.zeros_like(gewicht)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f += np.roll(farbe, (dy, dx), (0, 1)); g += np.roll(gewicht, (dy, dx), (0, 1))
    neu = (gewicht == 0) & (g > 0)
    farbe[neu] = f[neu] / g[neu][:, None]
    gewicht[neu] = 1.0
# Streifen aus dem Zeilenweisen Auffüllen glätten, erst grob, dann nach dem Hochziehen fein
fuell = Image.fromarray(farbe.astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)).resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
weich = maske.filter(ImageFilter.GaussianBlur(3))
aus = Image.composite(fuell, im, weich)
aus.save(AUS)
Image.composite(Image.new("RGB", im.size, (255, 0, 255)), im, maske).resize((1024, 1024)).save(AUS.replace(".png", "_maske.png"))
print("geschrieben", AUS)
