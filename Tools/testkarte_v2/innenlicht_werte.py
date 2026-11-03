# Wertet die sieben neuesten Bilder von check_innenlicht.py aus (HighResShot vergibt die Namen selbst, Reihenfolge wie im Lauf): mittlere Helligkeit (0–255) und Anteil fast schwarzer Bildpunkte. Mit System-Python (Pillow).
import glob, os
from PIL import Image, ImageStat

ORTE = ["Waffenkammer", "Werkstatt", "Schneiderhaus", "Bauernhaus", "Huette", "Stall", "draussen"]
bilder = sorted(glob.glob("G:/Game/Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png"), key=os.path.getmtime)[-len(ORTE):]
for n, p in zip(ORTE, bilder):
    b = Image.open(p).convert("L")
    h = b.histogram()
    print(f"{n:10} {os.path.basename(p):28} Mittel {ImageStat.Stat(b).mean[0]:6.1f}  unter 20: {100 * sum(h[:20]) / sum(h):5.1f} %")
