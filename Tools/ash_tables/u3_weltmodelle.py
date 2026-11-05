"""Welches Ash-Gegenstandsmodell liegt in der Welt (Spalte Mesh in H:/ASH DT_ItemData) und welches gibt es dafür in G:\\Game?
Ohne Editor: H:/ASH/Saved/u3/neu/DT_ItemData.csv, G:/Game/Tools/ash_tables/DT_Items.csv („Drop“-Modell), u3_umbenennen.csv, Dateien auf der Platte.
Schreibt Tools/ash_tables/u3_weltmodelle.csv (liest vergleich_umps_ash.py) und docs/analysis/2026-11-05-u3a-weltmodelle.md.
Aufruf: python Tools/ash_tables/u3_weltmodelle.py"""
import csv, os, re, collections
H, G = "H:/ASH/", "G:/Game/"
neu = list(csv.reader(open(H + "Saved/u3/neu/DT_ItemData.csv", encoding="utf-8-sig")))[1:]
alt_von = {r["neu"]: r["alt"] for r in csv.DictReader(open(G + "Tools/ash_tables/u3_umbenennen.csv", encoding="utf-8-sig"))}
dt = list(csv.reader(open(G + "Tools/ash_tables/DT_Items.csv", encoding="utf-8-sig")))
sm = dt[0].index("StaticMeshes")
drop = {}
for z in dt[1:]:
    m = re.search(r"\(\"Drop\", \"[^']*'([^'.]+)\.", z[sm])
    if m: drop[z[0]] = m[1]
for r in csv.DictReader(open(G + "Tools/ash_tables/ash_meshes.csv", encoding="utf-8")):   # Ash-Modellliste hat Vorrang
    if r.get("row") and r.get("drop"): drop[r["row"]] = r["drop"].split(".")[0]
pfad = lambda p: p.split(".")[0] if p and p != "None" else ""
def art(p):
    if not p: return "keins"
    if p.startswith("/Game/Ash/Shared/BaseAssets/"): return "UMPS"
    if p.startswith("/Game/EasySurvivalRPG/"): return "ESRPG"
    return "Ash"
datei = lambda wurzel, p: os.path.exists(wurzel + "Content" + p[len("/Game"):] + ".uasset")
NICHT = ("Ash_Build", "Ash_Deco", "Ash_Farm_")   # Bauteile, Möbel, Farm: U3b
# Vorschläge für Platzhalter (Namenssuche in G:\Game 05.11., von Hand ausgewählt): Ash-eigene Modelle zuerst, dann Fremdpakete
VORSCHLAG = {"Ash_Bedroll": "SM_AshBedroll_001", "Ash_Herb_Nettle": "SM_AshHerb_Nettle", "Ash_Mushroom_FlyAgaric": "SM_AshPilz_FlyAgaric_v1",
             "Ash_Mushroom_Honey": "SM_AshPilz_Honey_v1", "Ash_Mushroom_Porcini": "SM_AshPilz_Porcini_v1", "Ash_Clay": "SM_AshClay",
             "Ash_Apple": "SM_Apple_01", "Ash_Bread": "SM_Bread", "Ash_Carrot": "SM_Carrot", "Ash_Feather": "SM_Feather_001",
             "Ash_Linen": "SM_Cloth_01_01", "Ash_Glass": "SM_Glassware_001", "Ash_Key": "SM_Key_00", "Ash_Plank": "SM_Planks",
             "Ash_Coins": "SM_Coin_1", "Ash_BookOfKnowledge": "SM_Book_01", "Ash_Jar": "SM_Jar_01"}
fund = {}
for root, _, fs in os.walk(G + "Ash/Content"):
    for f in fs:
        if f[:-7] in VORSCHLAG.values() and f.endswith(".uasset") and f[:-7] not in fund:
            fund[f[:-7]] = "/Game" + os.path.join(root, f)[len(G + "Ash/Content"):].replace("\\", "/")[:-7]
alt_tab = {r[0]: r for r in csv.reader(open(H + "Saved/u3/vorher/DT_ItemData.csv", encoding="utf-8-sig"))}
gegen = collections.defaultdict(set)   # Ash-ID -> Weltmodelle der ersetzten UMPS-Gegenstände (Vergleichsseite)
for z in csv.DictReader(open(G + "Tools/ash_tables/vergleich_umps_ash.csv", encoding="utf-8-sig")):
    if z["umps_id"] in alt_tab: gegen[z["ash_id"]].add(pfad(alt_tab[z["umps_id"]][14]))
zeilen = []
for r in neu:
    i = r[0]
    if not i.startswith("Ash_") or i.startswith(NICHT): continue
    jetzt = pfad(r[14]); g = drop.get(i) or drop.get(alt_von.get(i, ""), "")
    if art(jetzt) != "Ash" and art(g) != "Ash" and VORSCHLAG.get(i) in fund: g = fund[VORSCHLAG[i]]
    if art(jetzt) == "Ash": stand = "Ash-Modell"
    elif jetzt in gegen.get(i, ()): stand = "UMPS-Modell des Gegenstücks"
    elif art(g) == "Ash" and datei(H, g): stand = "Platzhalter, Ash-Modell schon in H:\\ASH"
    elif art(g) == "Ash" and datei(G + "Ash/", g) and g.startswith("/Game/Vendor/"): stand = "Platzhalter, Fremdpaket-Modell nur in G:\\Game"
    elif art(g) == "Ash" and datei(G + "Ash/", g): stand = "Platzhalter, Ash-Modell nur in G:\\Game"
    elif art(g) == "ESRPG": stand = "Platzhalter, in G:\\Game nur ESRPG-Modell"
    else: stand = "Platzhalter, kein Modell in G:\\Game"
    zeilen.append({"id": i, "name": r[1], "art": r[4], "jetzt": jetzt.rsplit("/", 1)[-1] or "–", "jetzt_art": art(jetzt),
                   "g_modell": g, "stand": stand})
with open(G + "Tools/ash_tables/u3_weltmodelle.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, list(zeilen[0])); w.writeheader(); w.writerows(zeilen)
c = collections.Counter(z["stand"] for z in zeilen)
platz = collections.Counter(z["jetzt"] for z in zeilen if z["jetzt_art"] == "UMPS")
L = ["# U3a: Weltmodelle der Ash-Gegenstände", "",
     "Erzeugt von `Tools/ash_tables/u3_weltmodelle.py` ohne Editor. Anlass: S7even sieht an Platz 2 viele gleiche Holzstamm-Haufen. "
     "Beim Umrechnen hat jede Ash-Zeile das Weltmodell ihrer UMPS-Vorlage geerbt, wenn kein eigenes eingetragen war.", "",
     "## Zählung", "", "| Stand | Anzahl |", "|---|---|"] + [f"| {k} | {v} |" for k, v in c.most_common()] + [
     "", "Häufigste Platzhalter (UMPS-Modell, Anzahl Ash-Gegenstände): " + ", ".join(f"`{k}` {v}" for k, v in platz.most_common(8)) + ".",
     "", "## Liste", "", "| Ash-ID | Name | jetzt in der Welt | Modell in G:\\Game | Stand |", "|---|---|---|---|---|"]
for z in sorted(zeilen, key=lambda z: (z["stand"], z["id"])):
    L.append(f"| `{z['id']}` | {z['name']} | {z['jetzt']} ({z['jetzt_art']}) | {z['g_modell'].rsplit('/', 1)[-1] or '–'} | {z['stand']} |")
md = G + "docs/analysis/2026-11-05-u3a-weltmodelle.md"
alt_md = open(md, encoding="utf-8").read() if os.path.exists(md) else ""
hand = alt_md[alt_md.index("\n## Stand nach"):] if "\n## Stand nach" in alt_md else ""   # handgeschriebener Teil bleibt
open(md, "w", encoding="utf-8").write("\n".join(L) + "\n" + hand)
print(dict(c)); print(platz.most_common(8))
