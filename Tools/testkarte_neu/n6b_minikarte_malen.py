# Leere Testkarte H:\ASH: macht aus dem Rohbild (Bodenfarben von oben, n6_minikarte_bild.py) das Minikarten-Bild.
# Dazu kommen Hügel-Schattierung und Wasser (Meer, Fluss) aus plan.py. Läuft außerhalb des Editors mit normalem Python und Pillow.
# Bild oben = +X, rechts = +Y, 2048 Punkte über 2016 m. Danach n6_minikarte_bild.py noch einmal: es importiert das fertige Bild.
import sys, math
sys.path.insert(0, "G:/Game/Tools/testkarte_neu")
import plan
from PIL import Image
ROH, FERTIG = "H:/ASH/Saved/ash_minikarte_roh.png", "H:/ASH/Saved/ash_minikarte.png"
N = 2048
roh = Image.open(ROH).convert("RGB")
px = roh.load()
out = Image.new("RGB", (N, N)); po = out.load()
k = 2 * plan.LAND / N                          # m je Bildpunkt
def welt(i, j): return plan.LAND - (j + 0.5) * k, -plan.LAND + (i + 0.5) * k   # Bildspalte i, Zeile j → x, y
SONNE = (-0.5, -0.5, 0.7)                      # Licht von oben links (Nordwest im Bild)
for j in range(N):
    for i in range(N):
        x, y = welt(i, j)
        h = plan.hoehe(x, y)
        dhx = (plan.hoehe(x + k, y) - plan.hoehe(x - k, y)) / (2 * k)
        dhy = (plan.hoehe(x, y + k) - plan.hoehe(x, y - k)) / (2 * k)
        # Normale in Bildrichtung: Bild hoch = +x, rechts = +y
        nx, ny, nz = -dhy, dhx, 1.0
        l = math.sqrt(nx * nx + ny * ny + nz * nz)
        licht = max(0.0, (nx * SONNE[0] + ny * SONNE[1] + nz * SONNE[2]) / l / math.sqrt(sum(s * s for s in SONNE)))
        r, g, b = (255 * (c / 255) ** (1 / 2.2) for c in px[i, j])   # Kamera liefert lineare Bodenfarbe, fürs Bild ins sRGB
        f = 0.6 + 0.55 * licht
        r, g, b = min(255, r * f), min(255, g * f), min(255, b * f)
        if h < plan.SPIEGEL:                       # Wasser: je tiefer, desto blauer
            t = min(1.0, (plan.SPIEGEL - h) / 4.0)
            wr, wg, wb = 40 + 30 * (1 - t), 110 + 50 * (1 - t), 150 + 30 * (1 - t)
            a = 0.55 + 0.4 * t
            r, g, b = r * (1 - a) + wr * a, g * (1 - a) + wg * a, b * (1 - a) + wb * a
        po[i, j] = (int(r), int(g), int(b))
out.save(FERTIG)
open(FERTIG + ".bereit", "w").close()
print("FERTIG", FERTIG)
