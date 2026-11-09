# U5 u3 Schritt 7c (09.11.): Kopf-Ausschnitte aus den Gast-Bildern (HighResShot 5760x3240) nach H:/ASH/Saved/qa/u5/u3_07_gast.json
# (Kopfposition als Anteil 0–1). Ausschnitt 1200×960, Kopf etwa ein Drittel der Höhe (Überwacher 09.11.). Aufruf: python Tools/u5_u3_ausschnitt.py
import json
import sys
from PIL import Image

QA = "H:/ASH/Saved/qa/u5"
B, H = 1600, 1280
punkte = json.load(open(f"{QA}/u3_07_gast.json", encoding="utf-8"))
for p in punkte:
    quelle = f"{QA}/u3_07_gast_{p['name']}_voll.png"
    img = Image.open(quelle)
    w, h = img.size
    cx, cy = int(p["x"] * w), int(p["y"] * h) + H // 6          # Kopf im oberen Drittel des Ausschnitts
    box = (max(0, min(w - B, cx - B // 2)), max(0, min(h - H, cy - H // 2)))
    aus = img.crop((box[0], box[1], box[0] + B, box[1] + H))
    ziel = f"{QA}/u3_07_gast_{p['name']}.png"
    aus.save(ziel)
    print(f"ASH-AUSSCHNITT {ziel} aus {w}x{h} um ({cx},{cy}) ok={p.get('ok')}")
if not punkte:
    print("ASH-AUSSCHNITT keine Punkte")
    sys.exit(1)
