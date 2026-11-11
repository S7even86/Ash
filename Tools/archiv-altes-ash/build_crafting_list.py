"""Baut docs/reference/crafting-stationen-rezepte.md aus Tools/ash_tables/DT_CraftingLists.json + DT_Blueprints.json.
Vorher im Editor Tools/export_tables.py laufen lassen (ue_remote.py), damit die JSON-Dateien dem Projekt entsprechen.
Aufruf: python Tools/build_crafting_list.py [Datum-Text für die Kopfzeile]"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLES = os.path.join(ROOT, "Tools", "ash_tables")
OUT = os.path.join(ROOT, "docs", "reference", "crafting-stationen-rezepte.md")
stand = sys.argv[1] if len(sys.argv) > 1 else "aktueller Export"

bp = {r["Name"]: r for r in json.load(open(os.path.join(TABLES, "DT_Blueprints.json"), encoding="utf-8"))}
lists = json.load(open(os.path.join(TABLES, "DT_CraftingLists.json"), encoding="utf-8"))


def items(entries):
    return ", ".join(f"{i['Amount']}x {i['ItemHandle']['RowName']}" for i in entries)


def need(entries):
    return ", ".join(f"{i['Amount']} {i['ItemHandle']['RowName']}" for i in entries)


out = ["# Crafting-Stationen und Rezepte (Ist-Stand)", "",
       f"Quelle: `Tools/ash_tables/DT_CraftingLists.json` + `DT_Blueprints.json` (Export aus dem Live-Editor, {stand}). "
       "`Ash_*` = eigene Rezepte, alles andere ESRPG-Original. Die Listen enthalten nur die Start-Rezepte; alle weiteren "
       "Rezepte werden über Baupläne oder Berufsstufen gelernt (siehe `docs/analysis/2026-10-05-crafting-leiter.md`).", ""]
used = set()
for lst in lists:
    rows = [b["RowName"] for b in lst["Blueprints"]]
    out += [f"## {lst['Name']} ({len(rows)} Start-Rezepte)", "", "| Rezept | Ergebnis | Zutaten | Zeit | XP |", "|---|---|---|---|---|"]
    for n in rows:
        used.add(n)
        r = bp[n]
        out.append(f"| {n} | {items(r['ResultItems'])} | {need(r['RequiredItems'])} | {r['RequiredTime']} s | {r['Experience']} |")
    out.append("")
rest = sorted(set(bp) - used)
out += [f"## Rezepte, die gelernt werden müssen ({len(rest)}, in keiner Start-Liste)", "", "| Rezept | Ergebnis | Zutaten | Zeit |", "|---|---|---|---|"]
for n in rest:
    r = bp[n]
    out.append(f"| {n} | {items(r['ResultItems'])} | {need(r['RequiredItems'])} | {r['RequiredTime']} s |")
out.append("")
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print(f"{OUT}: {len(lists)} Stationen, {len(bp)} Rezepte, {len(rest)} lernbar")
