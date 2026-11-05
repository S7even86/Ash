"""Vergleichsseite UMPS gegen Ash (Auftrag Koordinator 05.11.): liest Tools/ash_tables/vergleich_umps_ash.csv,
die CSV-Exporte in H:/ASH/Saved/u3 und sucht in den H:/ASH-Assets, wo die UMPS-ID noch als Text steht.
Schreibt docs/tests/vergleich-umps-ash.html. Bilder als data-URI: Ash aus G:/Game/Ash/Saved/Icons,
UMPS aus H:/ASH/Saved/u3/umps_icons/<Textur>.png, sobald der Editor-Export da ist, sonst Platzhalter.
Aufruf: python Tools/ash_tables/vergleich_umps_ash.py"""
import base64, csv, io, json, os, struct
from PIL import Image
H, G = "H:/ASH/", "G:/Game/"
def tab(p): return {r[0]: r for r in csv.reader(open(H + p, encoding="utf-8-sig"))}
alt, neu = tab("Saved/u3/vorher/DT_ItemData.csv"), tab("Saved/u3/neu/DT_ItemData.csv")
zeilen = list(csv.DictReader(open(G + "Tools/ash_tables/vergleich_umps_ash.csv", encoding="utf-8-sig")))

def hdr_lesen(p):
    """Radiance .hdr, wie ExportTexture2DAsHDR schreibt (unkomprimiertes RGBE trotz Kopfzeile „rle“) -> PIL-Bild in sRGB."""
    import numpy as np
    d = open(p, "rb").read(); i = d.index(b"\n\n") + 2; j = d.index(b"\n", i)
    _, h, _, w = d[i:j].split(); h, w = int(h), int(w)
    assert len(d) - j - 1 == h * w * 4, "RLE-komprimiert, nicht unterstützt"
    px = np.frombuffer(d[j + 1:], np.uint8).reshape(h, w, 4)
    f = np.ldexp(1.0, px[..., 3].astype(int) - 136)[..., None] * px[..., :3]
    return Image.fromarray((np.clip(f, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))

def bild(textur, ordner):
    p = f"{ordner}/{textur}.png"
    if textur and not os.path.exists(p) and os.path.exists(p[:-4] + ".hdr"): im = hdr_lesen(p[:-4] + ".hdr")
    elif not textur or not os.path.exists(p): return ""
    else: im = Image.open(p)
    im = im.convert("RGBA"); im.thumbnail((72, 72))
    b = io.BytesIO(); im.save(b, "WEBP", quality=80)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
textur = lambda r: r[5].rsplit(".", 1)[-1] if r and r[5] not in ("", "None") else ""

# Wo steht die UMPS-ID noch als Text (Knoten-Werte, Tabellen)? DT_ItemData selbst und Materialien zählen nicht.
ids = {z["umps_id"] for z in zeilen if z["umps_id"]}
pats = {k: struct.pack("<i", len(k) + 1) + k.encode() + b"\0" for k in ids}
reste = {k: set() for k in ids}
for root, _, fs in os.walk(H + "Content/Ash"):
    for f in fs:
        if not f.endswith(".uasset") or f == "DT_ItemData.uasset" or f.startswith(("M_", "SM_", "T_")): continue
        b = open(os.path.join(root, f), "rb").read()
        for k, p in pats.items():
            if p in b: reste[k].add(f[:-7])
# Tabellen mit eingespieltem CSV: der Zeilenname bleibt UMPS, zählen nur die übrigen Spalten
for k in reste:
    for n in [n for n in reste[k] if os.path.exists(f"{H}Saved/u3/eingespielt/{n}.csv")]:
        zz = list(csv.reader(open(f"{H}Saved/u3/eingespielt/{n}.csv", encoding="utf-8-sig")))[1:]
        if not any(c == k or f'"{k}"' in c for z in zz for c in z[1:]): reste[k].discard(n)
if "Arrow" in reste:   # „Arrow“ heißen auch Pfeil-Komponenten
    reste["Arrow"] = {n for n in reste["Arrow"] if n.startswith(("DT_", "BP_Holster_Arrow", "BP_Projectile_Arrow", "BP_Recycler"))}
def wort(n):
    for a, w in (("DT_ItemSpawner", "Spawner"), ("DT_ShopList", "Händler"), ("DT_Missions", "Missionen"), ("DT_Crafting", "UMPS-Rezept"),
                 ("BP_Animal_", "Tier"), ("BP_Enemy_", "Gegner"), ("BP_AI_", "Gegner"), ("BP_Recycler", "Recycler")):
        if n.startswith(a): return w
    return n
welt = {r["id"]: r for r in csv.DictReader(open(G + "Tools/ash_tables/u3_weltmodelle.csv", encoding="utf-8-sig"))}   # u3_weltmodelle.py
modell = lambda r: r[14].split(".")[-1] if r and r[14] not in ("", "None") else "–"
def weltmodell(a):
    w = welt.get(a)
    if not w: return ""
    if w["stand"] == "Ash-Modell": return f"Ash ({w['jetzt']})"
    if w["stand"].startswith("UMPS-Modell"): return f"UMPS-Modell des Gegenstücks ({w['jetzt']})"
    s = w["stand"].replace("Platzhalter, ", "")
    return f"fehlt, Platzhalter {w['jetzt']} · {s}" + (f": {w['g_modell'].rsplit('/', 1)[-1]}" if w["g_modell"] and "ESRPG" not in s else "")
daten = []
for z in zeilen:
    u, a = z["umps_id"], z["ash_id"]
    ur, ar = alt.get(u), neu.get(a)
    r = sorted(reste.get(u, ()))
    quelle = ", ".join(x for x in [z["quelle_hand"], ", ".join(sorted({wort(n) for n in r}))] if x)
    if not u: stand = "nur Ash"
    elif r: stand = "offen"
    else: stand = "weg" if a == "fällt weg" else "getauscht"
    at = textur(ar); umps_sym = ar is not None and "/Shared/BaseAssets/" in ar[5]
    hinweis = ("Platzhalter: Holz-Symbol" if at == "T_WoodIcon_UI" else f"nutzt UMPS-Symbol {at}") if umps_sym else ""
    daten.append({"id": u or a, "art": z["art"], "u": u, "un": ur[1] if ur else "", "ub": bild(textur(ur), H + "Saved/u3/umps_icons"),
                  "a": "" if a == "fällt weg" else a, "an": ar[1] if ar else ("fällt weg" if a == "fällt weg" else ""),
                  "ab": bild(at, H + "Saved/u3/umps_icons" if umps_sym else G + "Ash/Saved/Icons"), "h": hinweis,
                  "q": quelle or "–", "s": stand, "noch": ", ".join(r),
                  "uw": modell(ur) if ur else "", "aw": weltmodell(a)})
umps_namen = sorted({textur(alt.get(z["umps_id"])) for z in zeilen} | {textur(neu.get(z["ash_id"])) for z in zeilen
                     if neu.get(z["ash_id"]) and "/Shared/BaseAssets/" in neu[z["ash_id"]][5]} - {""})
open(H + "Saved/u3/umps_icons_liste.txt", "w", encoding="utf-8").write("\n".join(umps_namen) + "\n")   # für u3_symbole_export.py
vorlage = open(G + "Tools/ash_tables/vergleich_umps_ash_vorlage.html", encoding="utf-8").read()
out = G + "docs/tests/vergleich-umps-ash.html"
open(out, "w", encoding="utf-8").write(vorlage.replace("/*DATEN*/[]", json.dumps(daten, ensure_ascii=False)))
print(out, len(daten), "Zeilen,", sum(1 for d in daten if d["ab"]), "Ash-Bilder,", sum(1 for d in daten if d["ub"]), "UMPS-Bilder,", os.path.getsize(out) // 1024, "KB")
