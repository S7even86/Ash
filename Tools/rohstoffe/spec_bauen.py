# Kandidaten-Liste für capture_candidates.py aus den Meshes in Ash (Token-Treffer statt Teilstrings)
import json, os, re, collections, sys
SIDE = sys.argv[1] if len(sys.argv) > 1 else "Ash"
ROOT = {"Ash": "G:/Game/Ash/Content", "Lager": "J:/Lager/AshLager_Environment/Content"}[SIDE]
TOK = {
 "Holz": r"log|logs|firewood|trunk|stump|timber|woodpile",
 "Brett": r"plank|planks|board|boards|lumber",
 "Stock": r"stick|sticks|branch|branches|twig|kindling",
 "Faser": r"rope|ropes|twine|yarn|fiber|fibre|thread|hemp|flax",
 "Stein": r"rock|rocks|stone|stones|boulder|pebble|pebbles|rubble|cobble",
 "Feuerstein": r"flint|obsidian|shard|shards|chert",
 "Eisenerz": r"ore|ores|nugget|nuggets|chunk|chunks",
 "Eisenbarren": r"ingot|ingots|bar|bars|bloom",
 "Kohle": r"coal|charcoal|ember|embers|ash",
 "Ton": r"clay|mud|brick|bricks",
 "Stoff": r"cloth|fabric|linen|wool|cotton|textile|sack|burlap|bolt",
 "Harz": r"resin|pitch|tar|wax|amber|candle",
 "Federn": r"feather|feathers|quill",
 "Salz": r"salt|crystal|crystals",
 "Sand": r"sand|lime|chalk|gravel|pile",
 "Muenzen": r"coin|coins|gold|silver|currency|treasure|gem|gems",
}
BAD = re.compile(r"wall|ground|terrain|floor|cliff|road|bridge|building|house|arch|pillar|column|statue|door|window|roof|fence|cave|mine_|tunnel|rail|cart|decal", re.I)
skip = re.compile(r"/(Developers|Collections|__External|Geometry|StarterContent|EasySurvivalRPG|Sichtung|Sketchfab)/|/Materials|/Textures|/Maps?/")
tok = lambda n: [t.lower() for t in re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", n)]
cand = collections.defaultdict(lambda: collections.defaultdict(list))
for dp, dn, fn in os.walk(ROOT):
    p = dp.replace(chr(92), "/")
    if skip.search(p + "/"): continue
    rel = p[len(ROOT):].strip("/").split("/")
    pack = "/".join(rel[:2]) if rel[0] == "Vendor" else rel[0]
    if SIDE == "Lager" and rel[0] == "Vendor": continue   # im Lager Vendor-Kopien = Ash-Duplikate
    for f in fn:
        n = f[:-7] if f.endswith(".uasset") else None
        if not n or not re.match(r"(SM|S)_", n) or BAD.search(n): continue
        ts = tok(n)
        for it, rx in TOK.items():
            if any(re.fullmatch(rx, t) for t in ts):
                cand[it][pack].append((n, "/Game/" + "/".join(rel)))
spec = {}
for it, packs in cand.items():
    rows = []
    for pack, ms in sorted(packs.items(), key=lambda a: -len(a[1])):
        for n, path in sorted(ms)[:3]:
            rows.append({"label": f"{pack.split('/')[-1]}: {n}", "name": n, "pack": path})
    spec[it] = rows[:16]
    print(it, sum(len(v) for v in packs.values()), "Treffer,", len(packs), "Pakete ->", len(spec[it]))
json.dump(spec, open(f"G:/Game/Tools/rohstoffe/spec_{SIDE.lower()}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
