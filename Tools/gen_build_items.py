# Hausteile als Gegenstände: trägt die House-Forge-Bauteile aus Tools/hausteile_plan.py (Kapitel Bauen, seit 28.10.; vorher PARTS/STONE
# aus build_items_plan.py) in die Slice-Quellen ein (wiederholbar, vorhandene Zeilen werden ersetzt): ash_items_slice.csv (Gegenstand),
# ash_recipes_slice.csv (Rezept), ash_recipe_extra.csv (Gruppe/Liste je Rezept; ash_recipe_info.csv erzeugt danach build_recipe_info.py),
# Test-Kiste Ash_Debug_Bauteile (ash_loot_slice.csv), build_refund.json/build_pickup.json (Rückgabe).
# Aufruf (Engine-Python, ohne Editor): python Tools/gen_build_items.py ; danach python Tools/build_recipe_info.py
import csv
import io
import re

T = "G:/Game/Tools/ash_tables/"
exec(open("G:/Game/Tools/build_items_plan.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
bo = {r["---"]: r for r in csv.DictReader(open(T + "DT_BuildingObjects.csv", encoding="utf-8"))}


def line(fields, r, nl):
    buf = io.StringIO()
    csv.DictWriter(buf, fieldnames=fields, lineterminator=nl).writerow({k: r.get(k, "") for k in fields})
    return buf.getvalue()


def rewrite(name, key, rows, change=None):
    """unberührte Zeilen bleiben Byte für Byte gleich; eigene Zeilen werden ersetzt oder angehängt"""
    path = T + name
    raw = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.splitlines(keepends=True)
    fields = next(csv.reader([lines[0]]))
    new = {r[key]: r for r in rows}
    out = [lines[0]]
    for ln in lines[1:]:
        r = next(csv.DictReader([lines[0], ln]), None)
        if r is None:
            out.append(ln); continue
        if r[key] in new:
            out.append(line(fields, new.pop(r[key]), nl)); continue
        if change and change(dict(r)) != r:
            out.append(line(fields, change(dict(r)), nl)); continue
        out.append(ln)
    if out[-1] and not out[-1].endswith(("\n", "\r")):
        out[-1] += nl
    out += [line(fields, r, nl) for r in new.values()]
    open(path, "w", encoding="utf-8", newline="").write("".join(out))
    print(f"{name}: {len(rows)} Zeilen eingetragen")


DESC = {"Prim": "Einfaches Bauteil aus Ästen, Seil und Stroh.", "Holz": "Bauteil aus Balken und Brettern.",
        "Stein": "Gemauertes Bauteil mit Holzbalken."}
ZEIT = {"Prim": 2, "Holz": 3, "Stein": 5}
items, recipes, extra = [], [], []
for form, stufe in teile():
    i = gegenstand(form, stufe)
    items.append(dict(row=i, template="Building_Campfire", name_de=name(form, stufe), desc_de=DESC[stufe],
                      icon=f"/Game/Ash/UI/Icons/T_AshIcon_{i}", max_stack=str(MAX_STACK), weight=str(gewicht(form, stufe)),
                      building=bauzeile(form, stufe), drop_mesh="/Game/EasySurvivalRPG/Meshes/Props/Items/SM_Drop_BP_001"))
    recipes.append(dict(row=rezept(form, stufe), station="MasonBench" if stufe == "Stein" else "Workbench", result=i, amount="1",
                        required=";".join(f"{k}:{n}" for k, n in kosten(form, stufe).items()), time=str(ZEIT[stufe]), xp="0", result_charges=""))
    extra.append(dict(Row=rezept(form, stufe), Group=gruppe_rezept(stufe), List=liste(stufe)))   # Stein mit Liste, sonst „Fest“

bps = {r["---"]: r for r in csv.DictReader(open(T + "DT_Blueprints.csv", encoding="utf-8"))}

rewrite("ash_items_slice.csv", "row", items)
rewrite("ash_recipes_slice.csv", "row", recipes)


rewrite("ash_recipe_extra.csv", "Row", extra)
# Test-Kisten (S7even 28.10.: „für alle 3 Arten Stein Holz Stroh jeweils eine Kiste mit den Bauteilen, bitte auch höhere Stückzahlen.
# die alte Kiste entfernen“): je Stufe alle Teile, Boden/Wände/Dach ein voller Stapel (20), der Rest 10. Ash_Debug_Bauteile behält
# nur noch die Stationen (Werkbank, Lagerfeuer, Esse …), die es in keiner anderen Kiste gibt – Kiste „Stationen“ (place_bau_kisten.py).
KISTEN = {s: f"Ash_Debug_Bauteile_{s}" for s in STUFEN}


def kiste(stufe):
    return ";".join(f"{gegenstand(f, s)}:1:{n}-{n}" for f, s in teile() if s == stufe
                    for n in [20 if FORMEN[f]["gruppe"] in ("boden", "waende", "dach") else 10])


WEG = ("Building_BuildingPlan", "Building_Door", "Building_Window", "Ash_Build_")   # alte Bauteile und gesperrte ESRPG-Tür/-Fenster


def chest_items(r):
    if r["row"] == "Ash_Debug_Bauteile":
        r["items"] = ";".join(e for e in r["items"].split(";") if not e.startswith(WEG) or e.split(":")[0] in ("Ash_Build_QuenchTrough", "Ash_Build_Bellows",
                              "Ash_Build_Grindstone", "Ash_Build_Anvil",
                              "Ash_Build_TailorBench", "Ash_Build_CookingPot", "Ash_Build_TanningRack", "Ash_Build_Well", "Ash_Build_CharcoalKiln", "Ash_Build_BeeSkep", "Ash_Build_MasonBench", "Ash_Build_Larder", "Ash_Build_AlchemyTable"))   # Kapitel 16 (29.10.)
    return r


rewrite("ash_loot_slice.csv", "row", [{"row": KISTEN[s], "items": kiste(s)} for s in STUFEN], chest_items)

# Rückgabe beim Zerstören (S7even 07.10.: Hammer „Aufheben“ = Teil zurück, „Zerstören“ = Rohstoffe zurück):
# Bauzeile -> Rezept, dessen Zutaten man beim Zerstören zurückbekommt; liest Tools/add_build_refund.mjs
import json
refund = {bauzeile(f, s): rezept(f, s) for f, s in teile()}
for row in PICKUP_ONLY:
    rec = [k for k, r in bps.items() if re.findall(r'RowName="([A-Za-z0-9_]+)"', r["ResultItems"])[:1] == [row]
           and not k.startswith(("Modular_", "Debug"))]
    if not rec:
        raise SystemExit(f"kein Rezept für {row}")
    refund[row] = rec[0]
json.dump(refund, open(T + "build_refund.json", "w", encoding="utf-8"), indent=1)
print(f"build_refund.json: {len(refund)} Bauzeilen")

# Alle übrigen setzbaren Teile (S7even 07.10.: „Zerstören gibt Kosten zurück“ für Tür, Fenster, Palisaden, Stationen, Möbel, Deko):
# Bauzeile mit Gegenstand (Pickup-Handle oder gleichnamige DT_Items-Zeile) und Rezept, das ihn herstellt -> Rückgabe;
# fehlt der Pickup-Handle, setzt ihn apply_build_items.py (Liste build_pickup.json)
items_dt = {r["---"] for r in csv.DictReader(open(T + "DT_Items.csv", encoding="utf-8"))}
pickup_add, no_recipe = [], []
for row, r in bo.items():
    if row.startswith(("-", "Debug")) or row in refund:
        continue
    have = re.findall(r'"Pickup", \(DataTable="[^"]*",RowName="([A-Za-z0-9_]+)"', r["Handles"])
    item = have[0] if have else (row if row in items_dt else None)
    if not item:
        continue
    if not have:
        pickup_add.append(row)
    rec = [k for k, b in bps.items() if re.findall(r'RowName="([A-Za-z0-9_]+)"', b["ResultItems"])[:1] == [item]
           and not k.startswith(("Modular_", "Debug"))]
    if rec:
        refund[row] = rec[0]
    else:
        no_recipe.append(row)
json.dump(refund, open(T + "build_refund.json", "w", encoding="utf-8"), indent=1)
json.dump(pickup_add, open(T + "build_pickup.json", "w", encoding="utf-8"), indent=1)
print(f"build_refund.json: {len(refund)} Bauzeilen mit Rückgabe, build_pickup.json: {len(pickup_add)} bekommen Pickup, ohne Rezept: {no_recipe}")
