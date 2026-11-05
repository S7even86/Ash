"""U3a-Handtest p3: Vergleichsliste UMPS-Rohstoffe gegen Ash-Rohstoffe, ohne Editor (CSV-Export + Byte-Suche in H:/ASH).
Schreibt docs/analysis/2026-11-05-u3a-rohstoffe-vergleich.md. Aufruf: python Tools/ash_tables/u3_rohstoffe_vergleich.py"""
import csv, os, re, struct
H = "H:/ASH/"
def tab(p): return {r[0]: r for r in csv.reader(open(H + p, encoding="utf-8-sig"))}
alt, neu = tab("Saved/u3/vorher/DT_ItemData.csv"), tab("Saved/u3/neu/DT_ItemData.csv")
icon = lambda r: r[5].rsplit(".", 1)[-1] if r and r[5] not in ("", "None") else "–"

# UMPS-ID -> (Ash-ID, Quelle in der Welt laut U3-Plan Aufgabe a1, Sammel-Klassen auf L_AshWorld)
UMPS = {
    "Wood": ("Ash_Wood", "Baumstamm, Rinde, Bäume", "Log, Bark, BarkSnow"),
    "WoodenStick": ("Ash_Stick", "Spawner", ""), "WoodenPlank": ("Ash_Plank", "Spawner, Händler", ""),
    "Stone": ("Ash_Stone", "Steine, Schneesteine, Felsen", "Stones, SnowStones"),
    "Cloth": ("Ash_Fiber", "Kraut, Äste", "Herb, Sticks, SticksSnow"), "Leather": ("Ash_Leather", "Rezepte", ""),
    "PurpleBerries": ("Ash_Berries", "Beerenstrauch", "PurpleBerryBush"),
    "BrownMushroom": ("Ash_Mushroom_Porcini", "brauner Pilz", "BrownMushroom"),
    "RedMushroom": ("Ash_Mushroom_FlyAgaric", "roter Pilz", "RedMushroom"),
    "WaterBottle": ("Ash_GlassBottle", "Spawner", ""), "Fish": ("Ash_Fish_Blue", "Angeln", ""),
    "RawPork": ("Ash_Meat_Raw", "Wildschwein", ""), "RawChickenMeat": ("Ash_Meat_Raw", "Huhn", ""),
    "CookedPork": ("Ash_Meat_Cooked", "Feuer", ""), "CookedChickenMeat": ("Ash_Meat_Cooked", "Feuer", ""),
    "BurntPork": ("Ash_Meat_Burned", "Feuer", ""), "BurntChickenMeat": ("Ash_Meat_Burned", "Feuer", ""),
    "CookedFish": ("Ash_Fish_Blue_Cooked", "Feuer", ""), "Arrow": ("Ash_Arrow_Wood", "Spawner, Rezepte", ""),
    "Bandage": ("Ash_Bandage", "Spawner, Start", ""), "Potion": ("Ash_HerbalPotion_1", "Spawner", ""),
    "Nails": ("", "Spawner, UMPS-Bau", ""), "MetalScrap": ("", "Spawner, UMPS-Bau, Fässer, Schilder", ""),
}
# Wo die alte ID noch als Text steht (Graphen, Spawner, Händler, Missionen). Ohne DT_ItemData und Materialien.
reste = {k: [] for k in UMPS}
pats = {k: struct.pack("<i", len(k) + 1) + k.encode() + b"\0" for k in UMPS}
for root, _, fs in os.walk(H + "Content/Ash"):
    for f in fs:
        if not f.endswith(".uasset") or f == "DT_ItemData.uasset" or f.startswith(("M_", "SM_")): continue
        b = open(os.path.join(root, f), "rb").read()
        for k, p in pats.items():
            if p in b: reste[k].append(f[:-7])
# „Arrow“ ist auch Name von Pfeil-Komponenten: nur die Dateien zählen, die ein Pfeil-Gegenstand sind oder Daten tragen
reste["Arrow"] = [n for n in reste["Arrow"] if n.startswith(("DT_", "BP_Holster_Arrow", "BP_Projectile_Arrow", "BP_Recycler"))]
welt = open(H + "Content/Ash/World/Maps/L_AshWorld.umap", "rb").read()
def anzahl(k): return len(set(re.findall(rb"BP_Harvestable_Environment_" + k.encode() + rb"[0-9_C]*(?=\x00)", welt)))

L = ["# U3a: Rohstoffe UMPS gegen Ash", "",
     "Erzeugt von `Tools/ash_tables/u3_rohstoffe_vergleich.py` ohne Editor, aus den CSV-Exporten (`H:/ASH/Saved/u3`) und einer Byte-Suche in den Assets. "
     "Anlass: Handtest p3 („keinen Stein gefunden“, Wunsch: erst alle Rohstoffe vergleichen).", "",
     "## 1. UMPS-Rohstoffe und ihr Ash-Ersatz", "",
     "„Alte ID noch in“: Dort steht die UMPS-ID noch als Text, meist als Knoten-Wert im Graphen oder als Zeile in Spawner-, Händler- und Missionstabellen. "
     "U3a hat nur Klassen-Standardwerte umgestellt. Dort gibt die Welt also weiter den UMPS-Gegenstand aus.", "",
     "| UMPS-ID | UMPS-Name | UMPS-Symbol | Quelle in der Welt (Anzahl auf L_AshWorld) | Ersatz Ash | Ash-Symbol | Alte ID noch in |", "|---|---|---|---|---|---|---|"]
for k, (a, wo, kl) in UMPS.items():
    zahl = ", ".join(f"{c} {anzahl(c)}" for c in kl.split(", ")) if kl else ""
    q = wo + (f" ({zahl})" if zahl else "")
    ers = f"`{a}` {neu[a][1]}" if a in neu else "fällt weg"
    L.append(f"| `{k}` | {alt[k][1] if k in alt else '–'} | {icon(alt.get(k))} | {q} | {ers} | {icon(neu.get(a))} | {', '.join(sorted(set(reste[k]))) or '–'} |")

ersetzt = {a for a, _, _ in UMPS.values()}
NICHT = ("Ash_Build", "Ash_Deco", "Ash_Arrow", "Ash_Farm_", "Ash_Seeds_", "Ash_Hammer", "Ash_Handle", "Ash_Key", "Ash_Lockpick", "Ash_MetalLock",
         "Ash_RepairKit", "Ash_Coins", "Ash_Mallet", "Ash_BookOfKnowledge", "Ash_WateringCan", "Ash_Bedroll", "Ash_Siegelkette", "Ash_AncientKnowledge",
         "Ash_Jar", "Ash_ClayJug_Raw", "Ash_Bait_Worms", "Ash_Bolt")
L += ["", "## 2. Ash-Rohstoffe ohne UMPS-Gegenstück", "",
      "Sie stehen in `DT_ItemData` und in Rezepten, aber nichts in der UMPS-Welt gibt sie aus. Im Spiel gibt es sie nur über Herstellen oder die Testplätze. "
      "Quellen bringt U6a (Sammeln, Bäume, Erze, Tiere).", "", "| Ash-ID | Name | Symbol |", "|---|---|---|"]
for i, r in neu.items():
    if i.startswith("Ash_") and r[4] == "Other" and i not in ersetzt and not i.startswith(NICHT):
        L.append(f"| `{i}` | {r[1]} | {icon(r)} |")
out = "G:/Game/docs/analysis/2026-11-05-u3a-rohstoffe-vergleich.md"
open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print(out, len(L), "Zeilen")
