"""Crafting Task 2 (Plan docs/superpowers/plans/2026-10-05-crafting-stufe1.md): prüft ohne Editor, ob Tools/ash_tables/ash_recipe_info.csv
zu den Rezepten (DT_Blueprints.json), den Listen (DT_CraftingLists.json) und den Gruppen (docs/analysis/crafting-gruppen.json) passt.
Aufruf: python Tools/check_recipe_info.py   -> letzte Zeile ASH-RECIPEINFO PASSED / FAILED"""
import csv
import json
import os
import sys

TAG = "ASH-RECIPEINFO"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errs = []


def station(liste):
    # "Anvil2/Anvil3" -> {"Anvil"}: Stationsstufen sind dieselbe Station
    import re as _re
    return {_re.sub(r"\d+$", "", t) for t in liste.split("/") if t}


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


path = os.path.join(ROOT, "Tools/ash_tables/ash_recipe_info.csv")
if not os.path.exists(path):
    err("Tools/ash_tables/ash_recipe_info.csv fehlt (python Tools/build_recipe_info.py)")
    print(f"{TAG} FAILED ({len(errs)} Fehler)")
    sys.exit(1)
rows = list(csv.DictReader(open(path, encoding="utf-8")))
recipes = {r["Name"] for r in json.load(open(os.path.join(ROOT, "Tools/ash_tables/frozen/DT_Blueprints_vor_Task3.json"), encoding="utf-8"))}
lists = {}
for l in json.load(open(os.path.join(ROOT, "Tools/ash_tables/frozen/DT_CraftingLists_vor_Task3.json"), encoding="utf-8")):
    for h in l["Blueprints"]:
        lists.setdefault(h["RowName"], []).append(l["Name"])
groups = json.load(open(os.path.join(ROOT, "docs/analysis/crafting-gruppen.json"), encoding="utf-8"))
group_of = {r["name"]: g["id"] for g in groups for r in g["rezepte"]}
# Extra-Rezepte (Task 10, Tools/ash_tables/ash_recipe_extra.csv): neue Rezepte mit Gruppe und Liste; bei bekannten ersetzt die Liste
extra = list(csv.DictReader(open(os.path.join(ROOT, "Tools/ash_tables/ash_recipe_extra.csv"), encoding="utf-8")))
for e in extra:
    group_of.setdefault(e["Row"], e["Group"])
    lists[e["Row"]] = [x for x in e["List"].split("/") if x]
recipes |= {e["Row"] for e in extra}

names = [r["Row"] for r in rows]
if len(set(names)) != len(names):
    err(f"doppelte Zeilen: {sorted({n for n in names if names.count(n) > 1})}")
quality_rows = {q["recipe"] + suf for q in csv.DictReader(open(os.path.join(ROOT, "Tools/ash_tables/ash_quality.csv"), encoding="utf-8")) for suf in ("_Gut", "_Meister")}
recipes = recipes | quality_rows                                   # Qualitäts-Rezepte entstehen erst mit apply_quality.py
if set(names) != recipes:
    err(f"Zeilen passen nicht zu den Rezepten: fehlt {sorted(recipes - set(names))[:8]}, zu viel {sorted(set(names) - recipes)[:8]}")

UNLOCK = {"Start", "Beruf", "Fund", "Raus", "Fest"}
PROF = {"", "Holz", "Leder", "Schmieden", "Landwirtschaft"}
OUT_GROUPS = {"g09", "g11", "g17", "g23", "g28", "g29"}          # ganz raus (Spec §4.7); einzelne Rezepte anderer Gruppen zusätzlich
levels = {}
for r in rows:
    n, u, p = r["Row"], r["Unlock"], r["Profession"]
    lvl, tier, xp = int(r["ProfessionLevel"]), int(r["Tier"]), float(r["ProfessionXP"])
    if u not in UNLOCK:
        err(f"{n}: Unlock '{u}' unbekannt")
    if p not in PROF:
        err(f"{n}: Beruf '{p}' unbekannt")
    if not 1 <= tier <= 5:
        err(f"{n}: Stufe {tier}")
    if r["Quality"] not in ("Einfach", "Gut", "Meister"):
        err(f"{n}: Qualität '{r['Quality']}'")
    if u == "Beruf" and (not p or not 2 <= lvl <= 5):
        err(f"{n}: Beruf-Rezept braucht Beruf und Stufe 2–5 (hat '{p}', {lvl})")
    if u != "Beruf" and lvl not in (0, 1):
        err(f"{n}: nur Beruf-Rezepte haben eine Berufsstufe über 1 ({lvl})")
    if group_of.get(n) in OUT_GROUPS and u != "Raus":
        err(f"{n}: Gruppe {group_of.get(n)} ist gestrichen, Unlock ist aber '{u}'")
    want_list = "/".join(lists.get(n.replace("_Gut", "").replace("_Meister", ""), []))
    if u == "Fest":
        if want_list:
            err(f"{n}: 'Fest' ist nur für Rezepte ohne Liste gedacht (steht in {want_list})")
    elif u != "Raus" and station(r["List"]) != station(want_list):
        # 21.10.: Stationsstufen (Anvil2/Anvil3, Furnace2 seit 11.10.) zählen als dieselbe Station wie die Grundliste des eingefrorenen Stands
        err(f"{n}: Liste '{r['List']}', in DT_CraftingLists steht '{want_list}'")
    if u in ("Start", "Beruf", "Fund") and not r["List"]:
        err(f"{n}: angebotenes Rezept ohne Liste")
    if u in ("Start", "Beruf", "Fund") and p and xp <= 0:
        err(f"{n}: Berufs-Rezept ohne Erfahrung")
    if u == "Beruf":
        levels.setdefault(p, set()).add(lvl)
# Qualität (Task 8): je Rezept aus ash_quality.csv eine Zeile _Gut (Beruf, eine Stufe über dem einfachen, mindestens 2) und _Meister (Fund)
byname = {r["Row"]: r for r in rows}
quality = [q["recipe"] for q in csv.DictReader(open(os.path.join(ROOT, "Tools/ash_tables/ash_quality.csv"), encoding="utf-8"))]
for q in quality:
    base = byname.get(q)
    if base is None:
        err(f"Qualität: Grundrezept {q} fehlt")
        continue
    if base["Unlock"] == "Raus":   # 21.10.: gestrichene Grundrezepte (g14 Metallwerkzeuge der Werkbank) haben keine Qualitätsstufen mehr
        continue
    g, m = byname.get(q + "_Gut"), byname.get(q + "_Meister")
    want_lvl = min(max(int(base["ProfessionLevel"]) + 1, 2), 5)
    if g is None or g["Unlock"] != "Beruf" or int(g["ProfessionLevel"]) != want_lvl or g["Quality"] != "Gut" or g["Profession"] != base["Profession"]:
        err(f"{q}_Gut fehlt oder falsch (erwartet Beruf {base['Profession']} Stufe {want_lvl}, Qualität Gut): {g}")
    if m is None or m["Unlock"] != "Fund" or m["Quality"] != "Meister" or m["List"] != base["List"]:
        err(f"{q}_Meister fehlt oder falsch (erwartet Fund, Qualität Meister, Liste {base['List']}): {m}")
print(f"{TAG} {len(rows)} Zeilen; je Freischalt-Art: " + ", ".join(f"{u} {sum(1 for r in rows if r['Unlock'] == u)}" for u in sorted(UNLOCK)))
for p in sorted(PROF - {""}):
    have = sorted(levels.get(p, set()))
    print(f"{TAG} Beruf {p}: Rezepte auf den Stufen {have}; leer: {[l for l in range(2, 6) if l not in have]}")
    if 2 not in have:
        err(f"Beruf {p}: Stufe 2 schaltet nichts frei")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
sys.exit(1 if errs else 0)
