"""Sortiert die Bestandsaufnahme (Ash/Saved/anim_inventory/, aus anim_inventory.py) für die Übersichtsseite.
Normales Python (kein Editor): python Tools/anim_inventory_sort.py -> Ash/Saved/anim_inventory/liste.json"""
import collections
import csv
import json
import re

D = "G:/Game/Ash/Saved/anim_inventory/"
rows = list(csv.DictReader(open(D + "details.csv", encoding="utf-8")))
table = {}   # Animation -> Tabellen-Zeilen (Spieler + Bandit)
for t in ("DT_AshAnimations_Player", "DT_AshAnimations_Bandit"):
    for r in list(csv.reader(open(D + t + ".csv", encoding="utf-8")))[1:]:
        for a in re.findall(r"/([A-Za-z0-9_]+)\.\1", ",".join(r[1:])):
            table.setdefault(a, []).append(r[0])
        for s in re.findall(r'SlotName=""?([A-Za-z]+)', ",".join(r[1:])):
            pass

# Haltung (Reihenfolge wichtig: spezielle Namen zuerst). Status: ash = Ash benutzt die Haltung (DT_UsableItems mit Ash-Gegenständen),
# geplant = im Konzept vorgesehen, rest = nur ESRPG-Inhalt ohne Ash-Gegenstand
GROUPS = [
    (r"Assault_?Rifle", "Sturmgewehr", "rest"), (r"Blunderbuss", "Donnerbüchse", "rest"), (r"GrenadeLauncher", "Granatwerfer", "rest"),
    (r"Rifle", "Gewehr", "rest"), (r"Pistol", "Pistole", "rest"), (r"Crossbow", "Armbrust", "rest"), (r"Bomb", "Bombe", "rest"),
    (r"_RB_|Remote", "Fernzünder-Bombe", "rest"), (r"Detonator", "Zünder", "rest"), (r"Throwing_?Blade", "Wurfklinge", "rest"),
    (r"WaterCan|WateringCan", "Gießkanne", "geplant"), (r"FishingRod", "Angel", "geplant"), (r"Magic", "Magie", "geplant"),
    (r"Bow", "Bogen", "ash"), (r"Spear", "Speer", "ash"), (r"Polearm", "Kriegsaxt/Stangenwaffe", "ash"),
    (r"_TH_|TwoHanded", "Zweihänder", "geplant"), (r"_OH_|Sword", "Schwert (einhändig)", "ash"), (r"Torch", "Fackel", "ash"),
    (r"Showel|Shovel", "Schaufel", "ash"), (r"Stone", "Stein", "ash"), (r"Hatchet|Pickaxe|Mallet|Tools?_|_Tool_", "Werkzeug (Messer, Beil, Spitzhacke, Hammer)", "ash"),
    (r"Blueprint|Reading", "Bauen/Bauplan", "ash"), (r"Hands", "Hände (unbewaffnet)", "ash"),
    (r"Sleep", "Schlafen", "ash"), (r"Eat|Drink", "Essen/Trinken", "ash"), (r"Talk|Emotion|Dance", "Reden/Gesten", "ash"),
    (r"Death", "Tod", "ash"), (r"Roll|Ninja|Dodge", "Ausweichen/Treffer (Ash)", "ash"), (r"Swim", "Schwimmen", "ash"),
]
KINDS = [(r"Magic_(Create|Heal|Fire|Breath|Shield|Teleport|Ultimate)", "Zaubern"), (r"Death", "Tod"), (r"Block", "Block"), (r"Hit", "Treffer"), (r"Reload", "Nachladen"), (r"Throw", "Werfen"),
         (r"Shoot|Charge", "Schießen/Spannen"), (r"_A[0-9]|Attack", "Angriff"), (r"Miss|Mining|Watering|Use|Fishing|Hatchet_|Pickaxe_|Mallet_|Stone_Hit", "Arbeiten/Benutzen"),
         (r"AO|Aim", "Zielen (Blickrichtung)"), (r"Jump|Landing|Fall", "Springen/Landen"), (r"Crouch", "Ducken"), (r"Swim", "Schwimmen"),
         (r"Sprint", "Sprinten"), (r"Jog|Run|Walk|IdleRun", "Gehen/Laufen"), (r"Turn", "Drehen"), (r"Idle|Breath", "Stehen"),
         (r"Sleep", "Schlafen"), (r"Eat|Drink|Reading", "Benutzen"), (r"Talk|Emotion|Dance", "Gesten"), (r"Roll|Dodge", "Ausweichen")]


def group_of(n):
    for pat, g, st in GROUPS:
        if re.search(pat, n):
            return g, st
    return "Grundbewegung", "ash"


def kind_of(n):
    for pat, k in KINDS:
        if re.search(pat, n):
            return k
    return "Sonstiges"


SKEL = {"metahuman_base_skel": "MetaHuman", "SK_Mannequin_Jess_Skeleton": "Jess (ESRPG)"}
out = []
for r in rows:
    p = r["Paket"]
    n = p.split("/")[-1]
    refs = [x for x in r["direkt_benutzt_von"].split(";") if x]
    via = []
    if n in table:
        via.append("Tabelle: " + ", ".join(sorted(set(table[n]))))
    abps = [x for x in refs if x.startswith("ABP_")]
    if abps:
        via.append("Anim-Blueprint: " + ", ".join(abps))
    mix = [x for x in refs if x.startswith(("BS_", "AO_"))]
    if mix:
        via.append("Mischraum: " + ", ".join(mix[:3]) + (" …" if len(mix) > 3 else ""))
    bps = [x for x in refs if x.startswith(("BP_", "AC_", "DT_")) and x not in ("DT_AshAnimations_Player", "DT_AshAnimations_Bandit")]
    if bps:
        via.append("Blueprint: " + ", ".join(bps[:3]))
    if p.startswith("/Game/Ash/Characters/Animations"):
        who = "Spieler (MetaHuman)"
        g, st = group_of(n)
    elif "/Vendor/AnimalVarietyPack/Wolf" in p or "Wolf" in n:
        who, g, st = "Wolf", "Wolf", "ash"
    elif "/Characters/Jess" in p:
        who = "Banditen (ESRPG-Jess-Skelett)"
        g, st = group_of(n)
        if not any(x.startswith(("ABP_", "BS_", "AO_", "AM_", "DT_Animations_Player", "DT_AshAnimations_Bandit")) for x in refs):
            st = "rest"
    elif "/Characters/Undead" in p:
        who, g, st = "Untote (ESRPG)", "Untote", "rest"
    elif "/Meshes/SKMeshes" in p:
        who, g, st = "Gegenstände", re.sub(r"^A_|_Anim.*$", "", n), "ash"
    else:
        who, g, st = "Tiere (ESRPG)", p.split("/")[4] if len(p.split("/")) > 4 else "Tier", "ash"
    out.append({"n": n, "c": r["Klasse"], "len": r["Laenge_s"], "who": who, "g": g, "k": kind_of(n), "st": st,
                "via": " · ".join(via) or ("nur über andere Animationen" if refs else "—"), "p": p})
json.dump(out, open(D + "liste.json", "w", encoding="utf-8"), ensure_ascii=False)
c = collections.Counter((o["who"], o["st"]) for o in out)
for k, v in sorted(c.items()):
    print(v, *k)
print(len(out), "Einträge")
