"""U3a Aufgabe a3/a5: Ash-Gegenstände und -Rezepte in UMPS-Tabellen umrechnen (ohne Editor).
Eingang: Ash-Tabellen (G:/Game/Tools/ash_tables), Umfang (u3_umfang.py), Umbenennung (u3_umbenennen.csv),
         Plattenstand der UMPS-Tabellen (H:/ASH/Saved/u3/vorher/*.csv, aus u3_export.py).
Ausgang: H:/ASH/Saved/u3/neu/<Tabelle>.csv = vollständige Soll-Tabelle (alte Zeilen + Ash-Zeilen) für u3_einspielen.py.
Regeln: Plan docs/superpowers/plans/2026-11-05-u3-umrechnung.md (Vorlage-Zeile je Art, Ash-Namen, UMPS-Rohstoffe zusammengelegt).
Aufruf: python -I Tools/ash_tables/u3_umrechnen.py [--pruefen]
"""
import runpy, sys, io, contextlib, csv, os, re, collections
csv.field_size_limit(10**8)
HIER = os.path.dirname(os.path.abspath(__file__))
VORHER, NEU = "H:/ASH/Saved/u3/vorher", "H:/ASH/Saved/u3/neu"
PRUEFEN = "--pruefen" in sys.argv
sys.argv = ["x", os.devnull]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HIER, "u3_umfang.py"))
items, bps, info, mit, mit_r = g["items"], g["bps"], g["info"], g["mit"], g["mit_r"]
ids = g["ids"]
hp = {}
exec(open(os.path.join(HIER, "..", "hausteile_plan.py"), encoding="utf-8").read(), hp)

def lies_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))

# --- Namen ---------------------------------------------------------------------------------------
neu_id = {r["alt"]: r["neu"] for r in csv.DictReader(open(os.path.join(HIER, "u3_umbenennen.csv"), encoding="utf-8"))}
def nid(k): return neu_id.get(k, k)
# UMPS-Rohstoffe -> Ash (Plan Aufgabe a1, S7even 04.11.); Ziel in neuen Namen
ZUSAMMEN = {"Wood": "Ash_Wood", "WoodenStick": "Ash_Stick", "WoodenPlank": "Ash_Plank", "Stone": "Ash_Stone", "Cloth": "Ash_Fiber",
            "Leather": "Ash_Leather", "PurpleBerries": "Ash_Berries", "BrownMushroom": "Ash_Mushroom_Porcini",
            "RedMushroom": "Ash_Mushroom_FlyAgaric", "WaterBottle": "Ash_GlassBottle", "Fish": "Ash_Fish_Blue",
            "RawPork": "Ash_Meat_Raw", "RawChickenMeat": "Ash_Meat_Raw", "CookedPork": "Ash_Meat_Cooked",
            "CookedChickenMeat": "Ash_Meat_Cooked", "BurntPork": "Ash_Meat_Burned", "BurntChickenMeat": "Ash_Meat_Burned",
            "CookedFish": "Ash_Fish_Blue_Cooked", "Arrow": "Ash_Arrow_Wood", "Bandage": "Ash_Bandage", "Potion": "Ash_HerbalPotion_1"}
UMPS_BLEIBT = {r["alt"]: r["neu"] for r in csv.DictReader(open(os.path.join(HIER, "u3_umbenennen.csv"), encoding="utf-8")) if r["herkunft"] == "UMPS"}
UMPS_ID = {**ZUSAMMEN, **UMPS_BLEIBT}

en_name, en_desc = {}, {}
for r in csv.DictReader(open(os.path.join(HIER, "..", "sprache", "texte.csv"), encoding="utf-8-sig")):
    if r["tabelle"] == "DT_Items":
        (en_name if r["spalte"] == "Name" else en_desc)[r["zeile"]] = r["en"]
for r in csv.DictReader(open(os.path.join(HIER, "..", "sprache", "u3_namen_en.csv"), encoding="utf-8-sig")):
    en_name.setdefault(r["zeile"], r["en"]) if not en_name.get(r["zeile"]) else None
    if not en_name.get(r["zeile"]): en_name[r["zeile"]] = r["en"]
for r in csv.DictReader(open(os.path.join(HIER, "..", "sprache", "u3_beschreibung_en.csv"), encoding="utf-8-sig")):
    if not en_desc.get(r["zeile"]): en_desc[r["zeile"]] = r["en"]
for f, s in hp["teile"]():
    k = hp["gegenstand"](f, s)
    if not en_name.get(k): en_name[k] = hp["name"](f, s, "en")
def nslo(text):
    m = re.search(r'NSLOCTEXT\([^,]*,[^,]*,\s*"(.*)"\)', text)
    return m[1] if m else text
def name_en(k):
    return (en_name.get(k) or nslo(items[k]["Name"])).replace('\\"', '"').replace("\\'", "'")
def desc_en(k):
    return (en_desc.get(k) or nslo(items[k]["Description"])).replace('\\"', '"').replace("\\'", "'")

# --- Vorlagen ------------------------------------------------------------------------------------
ESSEN = {}
if os.path.exists("H:/ASH/Saved/u3/essen_klassen.csv"):
    ESSEN = {r["item"]: r["klasse"] for r in csv.DictReader(open("H:/ASH/Saved/u3/essen_klassen.csv", encoding="utf-8"))}
dt_kopf, *dt_alt = lies_csv(f"{VORHER}/DT_ItemData.csv")
alt_zeilen = {r[0]: r for r in dt_alt}
SP = {h: i for i, h in enumerate(dt_kopf)}

def vorlage(k):
    n, t = nid(k), items[k]["ItemTags"]
    if "Items.Equipment.Backpack" in t or re.search(r"Backpack|Bag_", n): return "Backpack"
    if "Items.Equipment" in t: return "BlackJacket"
    if "Bandage" in n: return "Bandage"
    if "Stance.Food" in t or "Stance.Drink" in t: return "Apple"
    if re.search(r"Arrow|Bolt", n): return "Arrow"
    if re.search(r"Hatchet|_Axe_", n): return "Axe"
    if "Pickaxe" in n: return "Pickaxe"
    if re.search(r"Ash_Hammer_(Copper|Iron|Steel)$|Mallet", n): return "BuildingPlan"
    if re.search(r"Knife|Hoe|Shovel|SharpStone", n): return "Knife"
    if "FishingRod" in n: return "FishingRod"
    if n == "Ash_Torch": return "Torch"
    if re.search(r"Ash_Bow|Crossbow", n): return "Bow"
    if "Spear" in n: return "Spear"
    if "Items.Weapon" in t: return "Sword"
    return "Wood"

SLOT = {"Head": "Head", "Body": "Chest", "Legs": "Legs", "Pants": "Legs", "Feet": "Feet", "Hands": "Vest", "Back": "Backpack"}   # Hände: kein eigener Platz, Weste ist am Start leer
# Bis U5 Grundkörper als Platzhalter (S7even 05.11.: „Ja, Grundkörper“), sonst blendet Anziehen Oberkörper/Beine aus
K = "/Game/Ash/Shared/BaseAssets/Assets/Characters/Character/UE5/"
GRUND = {s: '((Male, "%s%s.%s"),(Female, "%s%s.%s"),(Metahuman, None))' % (K, m, m.rsplit("/", 1)[1], K, f, f.rsplit("/", 1)[1])
         for s, m, f in (("Chest", "Male/Torso/SK_M_Torso_01", "Female/Torso/SK_F_Torso_01"),
                         ("Legs", "Male/Bottom/SK_M_Bottom_01", "Female/Bottom/SK_F_Bottom_01"))}
ESRPG = "/Game/EasySurvivalRPG"
def pfad(s):
    m = re.search(r"'(/Game/[^']+)'", s)
    return m[1] if m else None

WELT = {r["id"]: r["mesh"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/u3_weltmodelle_tausch.csv", encoding="utf-8-sig"))}
def ash_zeile(k):
    r, v = items[k], vorlage(k)
    z = list(alt_zeilen[v])
    n = nid(k)
    z[0] = n
    z[SP["Name"]] = name_en(k)
    z[SP["Description"]] = 'NSLOCTEXT("AshItems", "%s.Desc", "%s")' % (n, desc_en(k).replace('"', '\\"').replace("'", "\\'"))   # so exportiert UE es
    z[SP["Maximum Stack"]] = str(int(float(r["MaxStack"] or 1)))
    ic = pfad(r["Icon"])
    if ic and not ic.startswith(ESRPG): z[SP["Item Icon"]] = ic
    m = re.search(r'"Drop",\s*"[^\']*\'(/Game/[^\']+)\'', r["StaticMeshes"])
    if m and not m[1].startswith(ESRPG): z[SP["Mesh"]] = m[1]
    z[SP["Mesh"]] = WELT.get(n, z[SP["Mesh"]])   # Weltmodell-Tausch 05.11. (Ash-eigene Modelle, UMPS-Gegenstück), S7even: „direkt tauschen“
    c = re.search(r"ResourceType=Coins,Value=([\d.]+)", r["CostValue"])
    z[SP["Sell Price"]] = str(int(round(float(c[1])))) if c else "0"
    z[SP["Weight"]] = "%.6f" % float(r["Weight"] or 0)
    z[SP["Rarity"]] = "Common"
    z[SP["Decraft Items"]] = ""
    if n in ESSEN: z[SP["Holdable Class"]] = ESSEN[n]   # eigene Essen-Klasse mit Ash-Werten (u3_essen.py)
    if v == "BlackJacket":   # Kleidung in U3a nur im Inventar (S7even 04.11.), Anlegen in U5
        z[SP["Actions"]] = '("Split","Drop")'
        slot = re.search(r"Items\.Equipment\.(\w+)", r["ItemTags"])
        a = z[SP["Armor Properties"]]
        a = re.sub(r"Armor to Add=\w+", "Armor to Add=" + SLOT.get(slot[1] if slot else "Body", "Chest"), a)
        a = re.sub(r"Armor Mesh=\(.*?\)\),Armor Protec", "Armor Mesh=(),Armor Protec", a)
        a = re.sub(r"Armor Mesh=\((\(.*?\))*\),", "Armor Mesh=(),", a)
        platz = re.search(r"Armor to Add=(\w+)", a)[1]
        if platz in GRUND: a = a.replace("Armor Mesh=(),", "Armor Mesh=%s," % GRUND[platz])
        a = re.sub(r"Armor Protection Percent=[\d.]+", "Armor Protection Percent=0.000000", a)
        a = re.sub(r"Hide Mesh=[^,]*,", "Hide Mesh=,", a)
        a = re.sub(r"(Temperature|Weight) to Add=[\d.]+", r"\1 to Add=0.000000", a)
        z[SP["Armor Properties"]] = a
    return z

def umps_kopie(alt, neu):
    z = list(alt_zeilen[alt]); z[0] = neu
    z[SP["Decraft Items"]] = umbenennen_text(z[SP["Decraft Items"]])
    return z

def umbenennen_text(s):
    # ID="X" bzw. Item ID="X" in Struktur-Texten auf Ash-Namen umstellen (UMPS-Rohstoffe und ESRPG-Namen)
    return re.sub(r'((?:Item )?ID)="([^"]+)"', lambda m: f'{m[1]}="{UMPS_ID.get(m[2], nid(m[2]))}"', s)

# --- DT_ItemData ---------------------------------------------------------------------------------
soll_items = collections.OrderedDict()
for z in dt_alt:
    z = list(z); z[SP["Decraft Items"]] = umbenennen_text(z[SP["Decraft Items"]])
    soll_items[z[0]] = z
for alt, neu in UMPS_BLEIBT.items():
    if alt in alt_zeilen and neu not in soll_items and nid(alt) == neu and alt not in items:
        soll_items[neu] = umps_kopie(alt, neu)
for k in sorted(mit):
    z = ash_zeile(k)
    assert z[0] not in alt_zeilen or z[0] == "Ash_Build_Wall", z[0]
    if z[0] == "Ash_Build_Wall": continue          # U1-Zeile bleibt, wie sie ist
    soll_items[z[0]] = z
# Bauplan: ESRPG-Bauplan und UMPS-BuildingPlan werden eins (Ash_BuildingPlan aus der UMPS-Zeile)
soll_items["Ash_BuildingPlan"] = umps_kopie("BuildingPlan", "Ash_BuildingPlan")
soll_items["Ash_BuildingPlan"][SP["Name"]] = "Building Plan"

# --- Rezepte -------------------------------------------------------------------------------------
STUFE = {"Anvil2": "Anvil", "Anvil3": "Anvil", "Campfire2": "Campfire", "Furnace2": "Furnace"}
TABELLE = {"Character": "DT_Crafting_Player", "Workbench": "DT_Crafting_Workbench", "Campfire": "DT_Crafting_CookingPot"}
def stationen(b):
    lst = [STUFE.get(s, s) for s in info[b]["List"].split("/") if s]
    if "Mortar" in lst: lst = [s for s in lst if s != "MillStone"]
    return list(dict.fromkeys(lst))

RN = re.compile(r'RowName="([A-Za-z0-9_]+)"\),Amount=(\d+)')
def zutaten(b):
    return "(" + ",".join(f'(ID="{nid(i)}",Amount={a},Cached Index=0,Inventory Reference=None,Durability=1.000000,Data Keys=,Data Values=)'
                          for i, a in RN.findall(bps[b]["RequiredItems"])) + ")"
rezepte = collections.defaultdict(collections.OrderedDict)
doppelt = []
for b in sorted(mit_r):
    res = RN.findall(bps[b]["ResultItems"])
    if not res: continue                              # Aufwertungen -> U3b (DT_Crafting_Building)
    (erg, menge), = res
    for st in stationen(b):
        t = TABELLE.get(st, f"DT_Crafting_{st}")
        n = nid(erg)
        zeile = n
        if n in rezepte[t]:   # zweites Rezept für denselben Gegenstand (z. B. Bogen mit Pflanzenschnur): Zeilenname mit _2
            doppelt.append((t, n, b)); zeile = f"{n}_2"
            assert zeile not in rezepte[t], zeile
        zeit = "%.6f" % float(bps[b]["RequiredTime"] or 1)
        rezepte[t][zeile] = [zeile, n, menge, zutaten(b), zeit, "1.000000"]
REZ_KOPF = ["---", "Crafted Item ID", "Crafted Item Base Amount", "Recipe Items", "Crafting Time", "Durability"]

def alte_rezepte(t):
    p = f"{VORHER}/{t}.csv"
    if not os.path.exists(p): return collections.OrderedDict()
    kopf, *z = lies_csv(p)
    assert kopf == REZ_KOPF, (t, kopf)
    out = collections.OrderedDict()
    for r in z:
        r = list(r)
        r[1] = UMPS_ID.get(r[1], r[1])
        r[3] = umbenennen_text(r[3])
        out[r[0]] = r
    if t == "DT_Crafting_Workbench":   # Handtest p8 „nur Item“: UMPS-Rezepte ohne Gegenstand (S7even „ja“ 05.11.)
        for k in ("RepairBench", "WoodenGarage", "Wall"): out.pop(k, None)
        if "LeatherShirt" in out:
            r = out.pop("LeatherShirt"); r[0] = r[1] = "Ash_Cloth_Leather_Body"; out[r[0]] = r
    return out

ausgabe = {"DT_ItemData": (dt_kopf, list(soll_items.values()))}
for t in sorted(set(rezepte) | {"DT_Crafting_Building", "DT_Crafting_Repair"}):
    alt = alte_rezepte(t)
    for n, r in rezepte.get(t, {}).items():
        if n in alt and n != "Ash_Build_Wall": doppelt.append((t, n, "UMPS-Zeile")); continue
        if n == "Ash_Build_Wall": continue
        alt[n] = r
    ausgabe[t] = (REZ_KOPF, list(alt.values()))
# Spawner und Händler: nur Namen umstellen
for t in ["DT_ShopList"] + [f"DT_ItemSpawner_{x}" for x in ("Common", "Food", "LootBox", "ToolBox", "Ammo", "Weapons", "Airdrop")]:
    kopf, *z = lies_csv(f"{VORHER}/{t}.csv")
    sp = kopf.index("Item ID") if "Item ID" in kopf else kopf.index("ID")   # die ID steht hier als eigene Spalte
    ausgabe[t] = (kopf, [[UMPS_ID.get(c, c) if i == sp else c for i, c in enumerate(r)] for r in z])

# --- Prüfungen -----------------------------------------------------------------------------------
alle = set(soll_items)
fehlen = collections.Counter()
for t, (kopf, z) in ausgabe.items():
    if t == "DT_ItemData": continue
    for r in z:
        if t.startswith("DT_Crafting") and r[0] not in rezepte.get(t, {}): continue   # alte UMPS-Zeilen (teils schon kaputt) nicht prüfen
        for i in re.findall(r'(?:Item )?ID="([^"]+)"', ",".join(r[1:])):
            if i not in alle: fehlen[(t, i)] += 1
        if not t.startswith("DT_Crafting") and r[kopf.index("Item ID") if "Item ID" in kopf else kopf.index("ID")] not in alle:
            fehlen[(t, r[0])] += 1
        if t.startswith("DT_Crafting") and r[1] not in alle: fehlen[(t, "Ergebnis " + r[1])] += 1
# alt + Ash (ohne Timber Wall aus U1, Bauplan geht im UMPS-Bauplan auf) + UMPS-Zeilen mit Ash-Namen (ohne Bauplan)
assert len(soll_items) == len(dt_alt) + len(mit) - 1 + sum(1 for a in UMPS_BLEIBT if a != "BuildingPlan"), len(soll_items)
assert all(re.fullmatch(r"[A-Za-z0-9_]+", k) for k in soll_items)
ash_fehlen = {k: v for k, v in fehlen.items() if not k[0].startswith(("DT_ItemSpawner", "DT_ShopList")) and k[0] not in ("DT_Crafting_Repair", "DT_Crafting_Building")}
print(f"DT_ItemData: {len(dt_alt)} alt + {len(soll_items) - len(dt_alt)} neu = {len(soll_items)}")
for t, (kopf, z) in sorted(ausgabe.items()):
    if t != "DT_ItemData": print(f"{t}: {len(z)} Zeilen")
print("zweite Rezepte (Zeilenname _2):", len(doppelt), doppelt[:8])
print("unbekannte IDs in Ash-Tabellen:", dict(list(ash_fehlen.items())[:20]) or "keine")
print("unbekannte IDs in UMPS-Tabellen (alte UMPS-Gegenstände, bleiben):", len(fehlen) - len(ash_fehlen))
assert not ash_fehlen, ash_fehlen
if not PRUEFEN:
    os.makedirs(NEU, exist_ok=True)
    for t, (kopf, z) in ausgabe.items():
        with open(f"{NEU}/{t}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(kopf); w.writerows(z)
    print("geschrieben nach", NEU)
