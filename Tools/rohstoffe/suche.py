# Rohstoff-Suche: Dateinamen-Treffer in Ash + AshLager (Meshes) und Titel-Treffer in der Fab-Bibliothek (704 Pakete)
import json, os, re, sys, collections
ITEMS = {  # Gegenstand: (Suchbegriffe Dateiname (Regex), Suchbegriffe Paket-Titel)
 "Holz/Baumstamm": (r"log|trunk|firewood|woodpile|timber", r"log|wood|timber|lumber|forest"),
 "Brett/Planke":   (r"plank|board", r"plank|lumber|wood"),
 "Stock/Ast":      (r"stick|branch|twig", r"stick|branch|forest|nature"),
 "Faser/Garn/Seil":(r"rope|twine|yarn|fiber|fibre|thread|string", r"rope|fiber|textile|craft"),
 "Stein/Bruchstein":(r"rock|stone|boulder|pebble|cobble", r"rock|stone|boulder|megascans"),
 "Feuerstein":     (r"flint|obsidian|chert|shard", r"flint|stone|rock|survival"),
 "Eisenerz":       (r"ore|iron.?ore|ingot|mine", r"ore|mine|mining|iron|metal|crystal"),
 "Eisenbarren":    (r"ingot|bar|iron", r"ingot|forge|blacksmith|metal|iron"),
 "Kohle/Holzkohle":(r"coal|charcoal|ember", r"coal|charcoal|fuel|survival|forge"),
 "Ton/Lehm":       (r"clay|mud|brick|pottery|pot", r"clay|pottery|mud|brick"),
 "Stoff/Tuch":     (r"cloth|fabric|linen|wool|cotton|textile|sack|burlap", r"cloth|fabric|textile|burlap|sack|tailor"),
 "Harz/Pech":      (r"resin|pitch|tar|wax|candle", r"resin|tar|candle|wax"),
 "Federn":         (r"feather|quill", r"feather|bird|arrow|archery"),
 "Salz":           (r"salt|crystal", r"salt|crystal|mineral"),
 "Sand/Kalk":      (r"sand|lime|chalk|gravel", r"sand|gravel|chalk|lime|beach"),
 "Münzen":         (r"coin|gold|silver|currency|money", r"coin|treasure|gold|currency|money"),
}
roots = {"Ash":"G:/Game/Ash/Content", "Lager":"J:/Lager/AshLager_Environment/Content"}
skip = re.compile(r"/(Developers|Collections|__External|Geometry|StarterContent|EasySurvivalRPG|Sichtung|Sketchfab)/|_Inst|_Mat|MI_|M_|T_|Textures|/Materials")
idx = collections.defaultdict(list)
files=[]
for k,r in roots.items():
    for dp,dn,fn in os.walk(r):
        p=dp.replace("\\","/")
        if skip.search(p+"/"): continue
        for f in fn:
            if f.endswith(".uasset") and re.match(r"(SM|S|BP_Pickup|SK)_?",f):
                files.append((k,p[len(r)+1:],f[:-7]))
print(len(files),"Mesh-Dateien geprüft",file=sys.stderr)
lib=json.load(open("G:/Game/docs/fab-library/fab_library.json",encoding="utf-8"))
out={}
for it,(fn_re,title_re) in ITEMS.items():
    fre=re.compile(fn_re,re.I); tre=re.compile(title_re,re.I)
    meshes=collections.defaultdict(list)
    for k,sub,f in files:
        if fre.search(f):
            pack="/".join(sub.split("/")[:2]) if sub.split("/")[0]=="Vendor" else sub.split("/")[0]
            meshes[(k,pack)].append(f)
    packs=[x["listing"]["title"] for x in lib if tre.search(x["listing"]["title"])]
    out[it]={"meshes":{f"{k}:{p}":v[:6]+([f"…+{len(v)-6}"] if len(v)>6 else []) for (k,p),v in sorted(meshes.items(),key=lambda a:-len(a[1]))[:14]},"fab_titel":packs[:20]}
json.dump(out,open("G:/Game/Tools/rohstoffe/treffer.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for it,v in out.items(): print(it,"| Mesh-Pakete:",len(v["meshes"]),"| Fab-Titel:",len(v["fab_titel"]))
