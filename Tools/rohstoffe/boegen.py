# Kontaktbögen aus fab_treffer.json: je Gegenstand ein Bild (bis 16 Treffer, Nummer, Titel, Preis, Besitz)
import json, os, sys, io
from PIL import Image, ImageDraw, ImageFont
from curl_cffi import requests
OUT = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 16
d = json.load(open("G:/Game/Tools/rohstoffe/fab_treffer.json", encoding="utf-8"))
os.makedirs(OUT + "/thumbs", exist_ok=True)
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
W, H, C = 300, 169, 4
for item, rows in d.items():
    rows = rows[:N]
    R = (len(rows) + C - 1) // C
    sheet = Image.new("RGB", (C * W, R * (H + 40)), "#1b1b1b")
    dr = ImageDraw.Draw(sheet)
    for i, r in enumerate(rows):
        fn = f"{OUT}/thumbs/{r['uid']}.jpg"
        if not os.path.exists(fn) and r["thumb"]:
            try: open(fn, "wb").write(requests.get(r["thumb"], impersonate="chrome", timeout=30).content)
            except Exception: pass
        x, y = (i % C) * W, (i // C) * (H + 40)
        try: sheet.paste(Image.open(fn).convert("RGB").resize((W - 4, H)), (x + 2, y))
        except Exception: dr.rectangle([x + 2, y, x + W - 2, y + H], fill="#444")
        pr = "BESITZ" if r["owned"] else ("gratis" if r["free"] else f"{r['price']}$")
        dr.text((x + 4, y + H + 2), f"{i+1}. {r['title'][:38]}", fill="white", font=font)
        dr.text((x + 4, y + H + 20), f"{pr} | {(r['seller'] or '')[:24]}", fill="#9fd" if r["owned"] else "#ccc", font=font)
    sheet.save(f"{OUT}/bogen_{item.split('/')[0]}.jpg", quality=82)
    print(item, len(rows))
