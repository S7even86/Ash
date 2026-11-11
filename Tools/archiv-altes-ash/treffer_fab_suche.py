# Fab-Shop-Suche Treffer-Effekte je Material (S7even 15.10.: „je nach Material – Blut bei Lebewesen, Funken bei Stein …,
# such auch in Fab nach Blut, Partikeln und Material“). Lesend, ohne Anmeldung, curl_cffi (Muster Tools/rohstoffe/fab_suche.py).
# Aufruf: python Tools/treffer_fab_suche.py  ->  Tools/treffer_fab_treffer.json (je Gruppe: Titel, Verkäufer, Preis, gratis, Bewertung, schon gekauft)
import json, time
from curl_cffi import requests

Q = {  # Gruppe: [(Suchbegriff, Fab-Typ)]
    "Blut / Lebewesen (Partikel)": [("blood vfx niagara", "vfx"), ("blood impact hit realistic", "vfx"), ("gore blood splatter niagara", "vfx")],
    "Blut (Decals/Material)": [("blood decals realistic", "material"), ("wound blood overlay character", "material")],
    "Funken / Metall / Stein": [("sparks impact niagara", "vfx"), ("melee impact sparks metal", "vfx"), ("rock debris impact dust", "vfx")],
    "Holz / Erde / Wasser": [("wood splinters impact vfx", "vfx"), ("dirt dust impact particles", "vfx"), ("water splash niagara", "vfx")],
    "Treffer-Sammlungen (alle Materialien)": [("surface impact vfx pack", "vfx"), ("bullet melee impacts materials", "vfx"), ("combat hit vfx pack realistic", "vfx")],
    "Treffer-Töne (Fleisch, Faust)": [("punch impact sounds", "audio"), ("melee hit flesh sound effects", "audio"), ("body impact foley", "audio")],
    "Treffer-Töne (Waffen/Material)": [("sword impact metal sound", "audio"), ("melee weapon impacts surfaces sound", "audio"), ("combat sound effects realistic", "audio")],
}
lib = {x["listing"]["uid"] for x in json.load(open("G:/Game/docs/fab-library/fab_library.json", encoding="utf-8"))}
res, seen = {}, {}
for gruppe, qs in Q.items():
    rows = {}
    for q, typ in qs:
        r = requests.get("https://www.fab.com/i/listings/search", params={"q": q, "channels": "unreal-engine", "listing_types": typ, "sort_by": "-relevance"},
                         impersonate="chrome", timeout=30)
        for x in r.json().get("results", [])[:8]:
            if x["uid"] not in seen:
                p = x.get("startingPrice") or {}
                imgs = sorted([i for t in (x.get("thumbnails") or []) for i in t.get("images", [])], key=lambda i: abs(i.get("width", 0) - 640))
                seen[x["uid"]] = {"uid": x["uid"], "title": x["title"], "seller": (x.get("user") or {}).get("sellerName"), "price": p.get("price"),
                                  "free": x.get("isFree"), "rating": (x.get("ratings") or {}).get("averageRating"), "owned": x["uid"] in lib,
                                  "thumb": imgs[0]["url"] if imgs else None, "typ": typ, "query": q}
            rows[x["uid"]] = seen[x["uid"]]
        time.sleep(0.4)
    res[gruppe] = list(rows.values())
    print(gruppe, len(rows), "davon gekauft", sum(r["owned"] for r in rows.values()), "gratis", sum(bool(r["free"]) for r in rows.values()), flush=True)
json.dump(res, open("G:/Game/Tools/treffer_fab_treffer.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
