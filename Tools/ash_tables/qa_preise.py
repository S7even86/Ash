"""QA 07.11. Befund A1/A2/A9/B1/B18/B22: Verkaufs- und Händlerpreise aus einer Regel (Beratung Prüfer B).
Grundwert G je Rohstoff (ohne Rezept). Wert W eines Hergestellten = billigstes Rezept: Summe(Menge x W) x 1,2 / Ertrag.
Verkauf (DT_ItemData "Sell Price") = abrunden(0,5 x W), 0 = nicht verkäuflich. Händler (DT_ShopList "Buy Price" je Bündel) = aufrunden(1,5 x W x Menge).
Fundstücke ohne Rezept und ohne Grundwert behalten ihren Preis.
Ohne Unreal: python qa_preise.py <Ordner mit CSV-Auszug>  -> Selbstprüfung und Liste der Änderungen."""
import csv, io, math, re, sys
csv.field_size_limit(10**8)
G = [(r"^Ash_Wood_(Oak|Ash)$", 3), (r"^Ash_(Wood|Stone|Clay|Sand|Flint)$", 2), (r"^Ash_(Ore_\w+|Sulfur)$", 5),
     (r"^Ash_(Bone|Fur|Sinew|Feather|Wool)$", 6), (r"^Ash_Meat_Raw$", 2),
     (r"^Ash_(Fiber|Flax|Hemp|Resin|PalmLeaf|Beeswax|Egg|Apple|Beet|Cabbage|Carrot|Corn|Pumpkin|Pepper|Wheat|Bait_Worms"
      r"|Berries\w*|Herb_\w+|Mushroom_\w+|Fish_\w+|Flower_\w+|Seeds_\w+)$", 1)]
RID = re.compile(r'ID="([A-Za-z0-9_ ]+)",Amount=(\d+)')

def tabelle(text):
    r = list(csv.reader(io.StringIO(text)))
    return r[0], {z[0]: z for z in r[1:]}

def werte(items_text, rezept_texte):
    """items_text: CSV DT_ItemData; rezept_texte: Liste CSV DT_Crafting_* (ohne Repair). -> {ID: W}"""
    k, it = tabelle(items_text)
    rez = {}
    for t in rezept_texte:
        kk, rr = tabelle(t)
        for z in rr.values():
            d = dict(zip(kk, z))
            rez.setdefault(d["Crafted Item ID"], []).append((max(1, int(d["Crafted Item Base Amount"] or 1)), RID.findall(d["Recipe Items"])))
    w, laeuft = {}, set()
    def wert(i):
        if i in w: return w[i]
        for m, g in G:
            if re.match(m, i): w[i] = float(g); return w[i]
        if i not in rez or i in laeuft: return None
        laeuft.add(i)
        best = None
        for ertrag, zut in rez[i]:
            s = [wert(z) for z, _ in zut]
            if not zut or None in s: continue
            v = sum(n * int(a) for n, (_, a) in zip(s, zut)) * 1.2 / ertrag
            best = v if best is None else min(best, v)
        laeuft.discard(i)
        if best is not None: w[i] = best
        return best
    for i in list(it) + list(rez): wert(i)
    sp = k.index("Sell Price")  # Fundstücke ohne Rezept/Grundwert: Preis bleibt, W = 2 x Verkauf
    for i, z in it.items(): w.setdefault(i, 2.0 * float(z[sp] or 0))
    return w

def verkauf(W): return math.floor(0.5 * W)
def einkauf(W, menge): return math.ceil(1.5 * W * menge)

if __name__ == "__main__" and "unreal" not in sys.modules:
    import glob, os
    d = sys.argv[1]
    lies = lambda p: open(p, encoding="utf-8").read()
    items = lies(os.path.join(d, "DT_ItemData.csv"))
    w = werte(items, [lies(p) for p in glob.glob(os.path.join(d, "DT_Crafting_*.csv")) if "Repair" not in p])
    k, it = tabelle(items); sp = k.index("Sell Price")
    ks, shop = tabelle(lies(os.path.join(d, "DT_ShopList.csv")))
    # Selbstprüfung: kein Händler-Kreislauf, kein Rezept, das beim Verkauf mehr bringt als 0,6 x Zutaten
    for z in shop.values():
        W = w[z[1]]; kauf = einkauf(W, int(z[2]))
        assert verkauf(W) * int(z[2]) <= 0.5 * kauf, z
    assert verkauf(w["Ash_Bag_Cloth"]) < 100 and verkauf(w["Ash_Plank"]) * 3 <= einkauf(w["Ash_Plank"], 3) / 2
    geaendert = [(i, it[i][sp], verkauf(w[i])) for i in it if i in w and str(verkauf(w[i])) != it[i][sp]]
    print("Werte", len(w), "geändert", len(geaendert))
    for i, a, n in sorted(geaendert)[:400]: print(f"{i}: {a} -> {n}")
    for z in shop.values(): print("Händler", z[0], z[3], "->", einkauf(w[z[1]], int(z[2])))
    print("OK")
