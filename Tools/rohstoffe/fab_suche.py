# Fab-Shop-Suche je Rohstoff (lesend, ohne Anmeldung, curl_cffi). Ergebnis: Tools/rohstoffe/fab_treffer.json + Vorschaubilder in <Ausgabeordner>/thumbs
import json, os, re, sys, time
from curl_cffi import requests
OUT = sys.argv[1]
Q = {
 "Holz/Baumstamm": ["log pile firewood realistic", "tree trunk logs megascans", "wood logs pack survival"],
 "Brett/Planke": ["wooden planks lumber pile", "planks boards stack realistic"],
 "Stock/Ast": ["sticks branches forest pack", "twigs kindling"],
 "Faser/Garn/Seil": ["rope coil realistic", "twine yarn fiber plant", "hemp rope medieval"],
 "Stein/Bruchstein": ["rocks stones pack megascans", "river rocks pebbles", "stone pile rubble realistic"],
 "Feuerstein": ["flint stone", "obsidian shards rocks"],
 "Eisenerz": ["iron ore rock", "ore deposit mining nodes", "metal ore chunks"],
 "Eisenbarren": ["metal ingots bars", "iron ingot medieval", "blacksmith ingots"],
 "Kohle/Holzkohle": ["coal lumps", "charcoal pile", "coal ore rock"],
 "Ton/Lehm": ["clay lump", "clay deposit mud", "pottery clay"],
 "Stoff/Tuch": ["cloth fabric roll medieval", "linen cloth bolts", "wool bundle"],
 "Harz/Pech": ["resin amber chunks", "tar pitch bucket", "beeswax candle"],
 "Federn": ["feathers pack", "bird feather"],
 "Salz": ["salt crystals", "rock salt"],
 "Sand/Kalk": ["sand pile", "gravel pile lime chalk"],
 "Münzen": ["medieval coins gold silver", "coin pile treasure"],
}
lib = {x["listing"]["uid"] for x in json.load(open("G:/Game/docs/fab-library/fab_library.json", encoding="utf-8"))}
os.makedirs(OUT + "/thumbs", exist_ok=True)
res = {}
seen = {}
for item, qs in Q.items():
    rows = []
    for q in qs:
        r = requests.get("https://www.fab.com/i/listings/search", params={"q": q, "channels": "unreal-engine", "listing_types": "3d-model", "sort_by": "-relevance"}, impersonate="chrome", timeout=30)
        for x in r.json().get("results", [])[:10]:
            if x["uid"] in seen:
                rows.append(seen[x["uid"]]); continue
            imgs = [i for t in (x.get("thumbnails") or []) for i in t.get("images", [])]
            imgs.sort(key=lambda i: abs(i.get("width", 0) - 640))
            p = x.get("startingPrice") or {}
            row = {"uid": x["uid"], "title": x["title"], "seller": (x.get("user") or {}).get("sellerName"), "price": p.get("price"), "free": x.get("isFree"),
                   "rating": (x.get("ratings") or {}).get("averageRating"), "owned": x["uid"] in lib, "thumb": imgs[0]["url"] if imgs else None, "query": q}
            seen[x["uid"]] = row; rows.append(row)
        time.sleep(0.4)
    uniq = {r["uid"]: r for r in rows}
    res[item] = list(uniq.values())
    print(item, len(uniq), flush=True)
json.dump(res, open("G:/Game/Tools/rohstoffe/fab_treffer.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
