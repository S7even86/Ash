"""ed57: Kontaktbögen (bogen_<fenster>.png) und Befundlisten (befunde.json/.md) aus H:/ASH/Saved/qa/ui57."""
import glob, json, os, re, sys
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont
Q = "H:/ASH/Saved/qa/ui57"
sys.stdout.reconfigure(encoding="utf-8")


def bogen():
    gr = defaultdict(list)
    for f in glob.glob(Q + "/*.png"):
        m = re.match(r"^(.+?)_(\d+x\d+)(_de)?\.png$", os.path.basename(f))
        if m and not m.group(1).startswith(("bogen", "_")):
            gr[m.group(1)].append((m.group(3) is not None, int(m.group(2).split("x")[0]), m.group(2), f))
    try:
        font = ImageFont.truetype("arial.ttf", 26)
    except Exception:
        font = ImageFont.load_default()
    for name, lst in gr.items():
        lst.sort()
        tiles = []
        for de, _, v, f in lst:
            im = Image.open(f).convert("RGB")
            im = im.resize((900, max(1, round(im.height * 900 / im.width))))
            tiles.append((f"{name} {v}{' DE' if de else ''}  (Original {Image.open(f).size[0]}x{Image.open(f).size[1]})", im))
        cols = 3
        rows = (len(tiles) + cols - 1) // cols
        rh = [max(t[1].height for t in tiles[r * cols:(r + 1) * cols]) + 40 for r in range(rows)]
        sheet = Image.new("RGB", (cols * 910 + 10, sum(rh) + 10), (40, 40, 40))
        d = ImageDraw.Draw(sheet)
        y = 5
        for r in range(rows):
            for c, (lab, im) in enumerate(tiles[r * cols:(r + 1) * cols]):
                x = 10 + c * 910
                d.text((x, y + 4), lab, fill=(255, 255, 255), font=font)
                sheet.paste(im, (x, y + 38))
            y += rh[r]
        sheet.save(f"{Q}/bogen_{name}.png")
        print("bogen", name, len(tiles))


def befunde():
    alle = []
    for f in glob.glob(Q + "/pruef*.json"):
        alle += json.load(open(f, encoding="utf-8"))
    json.dump(alle, open(Q + "/befunde.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    agg = defaultdict(lambda: defaultdict(dict))   # fenster -> (art, schluessel) -> {groesse: detail}
    dpi = {}
    for r in alle:
        fen = re.sub(r"_(\d+x\d+)(_de)?$", "", r["bild"])
        tag = r["groesse"] + (" DE" if r["bild"].endswith("_de") else "")
        dpi[tag] = round(r["dpi"], 3)
        for d in r["ueberstand"]:
            if d["klasse"] == "Image" and d["seite"] in ("WBP_AshMenuSzene_C",):
                continue
            agg[fen][("Rand", d["widget"])][tag] = f'{d["klasse"]} {d["rand"]}'
        for d in r["text_eng"]:
            agg[fen][("Text eng", d["widget"])][tag] = f'{d["art"]} "{d["text"]}" zugeteilt {d["zugeteilt"]} gewünscht {d["gewuenscht"]}'
        for d in r["text_klein"]:
            agg[fen][("Text <14px", d["widget"])][tag] = f'"{d["text"]}" {d["px"]}px'
        for d in r["ueberdeckt"]:
            agg[fen][("Überdeckt", d["a"] + " <> " + d["b"])][tag] = f'{d["flaeche_px"]}px²'
    md = ["# Befunde UI-Bildsatz (automatisch, nur Auffälliges)", "", "DPI-Skala je Größe: " + ", ".join(f"{k}: {v}" for k, v in sorted(dpi.items())), ""]
    for fen in sorted(agg):
        md.append(f"## {fen}")
        for (art, w), g in sorted(agg[fen].items()):
            md.append(f"- {art}: `{w}` in {', '.join(sorted(g))} — {next(iter(g.values()))}")
        md.append("")
    open(Q + "/befunde.md", "w", encoding="utf-8").write("\n".join(md))
    print("befunde", len(alle), "Bilder")


if __name__ == "__main__":
    bogen(); befunde()
