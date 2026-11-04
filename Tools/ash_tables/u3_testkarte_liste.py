"""U3a Aufgabe a6 (ohne Editor): welche Gegenstände in welche Kiste der Testkarte kommen. Schreibt H:/ASH/Saved/u3/testkarte.json.
Gruppen nach der Vorlage-Zeile aus u3_umrechnen.py. Bauteile und Platzierbares (Ash_Build_/Ash_Deco_/Ash_Farm_/Samen) kommen in U3b.
Aufruf: python -I Tools/ash_tables/u3_testkarte_liste.py"""
import runpy, sys, io, contextlib, os, json, csv
HIER = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["x", "--pruefen"]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HIER, "u3_umrechnen.py"))
items, mit, nid, vorlage, soll = g["items"], g["mit"], g["nid"], g["vorlage"], g["soll_items"]
SP = g["SP"]
PLAETZE = [("2_Rohstoffe", "2 Resources"), ("3_Werkzeuge", "3 Tools and Weapons"), ("4_Kleidung", "4 Clothing"), ("5_Essen", "5 Food and Potions")]
GRUPPE = {"Wood": "2_Rohstoffe", "Axe": "3_Werkzeuge", "Pickaxe": "3_Werkzeuge", "Knife": "3_Werkzeuge", "BuildingPlan": "3_Werkzeuge",
          "Sword": "3_Werkzeuge", "Spear": "3_Werkzeuge", "Bow": "3_Werkzeuge", "Arrow": "3_Werkzeuge", "Torch": "3_Werkzeuge",
          "FishingRod": "3_Werkzeuge", "BlackJacket": "4_Kleidung", "Backpack": "4_Kleidung", "Apple": "5_Essen", "Bandage": "5_Essen"}
out = {p: [] for p, _ in PLAETZE}
for k in sorted(mit, key=nid):
    n = nid(k)
    if n.startswith(("Ash_Build_", "Ash_Deco_", "Ash_Farm_", "Ash_Seeds_")): continue
    stack = int(soll[n][SP["Maximum Stack"]])
    out[GRUPPE[vorlage(k)]].append([n, min(stack, 50)])
# UMPS-Zeilen mit Ash-Namen, die keine Ash-Quelle haben
for n in ("Ash_Apple", "Ash_Bread"): out["5_Essen"].append([n, 10])
for n in ("Ash_Carrot", "Ash_Wheat"): out["5_Essen"].append([n, 10])
for n in ("Ash_Seeds_Carrot", "Ash_Seeds_Wheat", "Ash_Seeds_Herb"): out["2_Rohstoffe"].append([n, 10])
json.dump({"plaetze": PLAETZE, "inhalt": out}, open("H:/ASH/Saved/u3/testkarte.json", "w", encoding="utf-8"), indent=1)
for p, z in out.items(): print(p, len(z))
