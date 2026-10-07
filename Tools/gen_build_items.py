# Hausteile als Gegenstände: trägt die Zeilen aus Tools/build_items_plan.py in die Slice-Quellen ein (wiederholbar,
# vorhandene Zeilen werden ersetzt): ash_items_slice.csv (Gegenstand), ash_recipes_slice.csv (Rezept), ash_recipe_info.csv
# (Beruf Holz Stufe 1, Start, Figur und Werkbank, Gruppe g04), Bauplan-Rezept Character_BuildingPlan -> Raus,
# Test-Kiste Ash_Debug_Bauteile (ash_loot_slice.csv): Bauplan raus, Hausteile rein.
# Aufruf (Engine-Python, ohne Editor): python Tools/gen_build_items.py
import csv
import io
import re

T = "G:/Game/Tools/ash_tables/"
exec(open("G:/Game/Tools/build_items_plan.py", encoding="utf-8").read())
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


items, recipes, infos = [], [], []
for part, (bo_row, _old, name, desc, base, secs) in PARTS.items():
    cost = wood_cost(base)   # Holz + Stroh + Faser nach ARK
    ic = re.search(r"'(/Game/[^.']+)\.", bo[bo_row]["Icon"]).group(1)
    items.append(dict(row=item_row(part), template="Building_Campfire", name_de=name, desc_de=desc, icon=ic,
                      max_stack=str(MAX_STACK), weight=str(weight(cost)), building=bo_row,
                      drop_mesh="/Game/EasySurvivalRPG/Meshes/Props/Items/SM_Drop_BP_001"))
    recipes.append(dict(row=recipe_row(part), station="Workbench", result=item_row(part), amount="1", required=cost,
                        time=str(secs), xp="0", result_charges=""))
    infos.append(dict(Row=recipe_row(part), Tier="1", Profession="Holz", ProfessionLevel="1", Unlock="Start",
                      ProfessionXP="2.0", Quality="Einfach", List="Character/Workbench", Group="g04"))

bps = {r["---"]: r for r in csv.DictReader(open(T + "DT_Blueprints.csv", encoding="utf-8"))}


def cost_of(bp_row):
    return ";".join(f"{n}:{a}" for n, a in re.findall(r'RowName="([A-Za-z0-9_]+)"\),Amount=(\d+)', bps[bp_row]["RequiredItems"]))


STONE_ROWS = {}   # Teil -> Stein-Bauzeile (für build_refund.json und die Prüfung)
for part, (sname, sdesc) in STONE.items():
    bo_row, _old, _n, _d, base, secs = PARTS[part]
    up_row = re.findall(r'RowName="([A-Za-z0-9_]+)"', bo[bo_row]["UpgradeObject"])[0]
    cost = stone_cost(base)
    sp = stone_part(part)
    STONE_ROWS[part] = up_row
    ic = re.search(r"'(/Game/[^.']+)\.", bo[up_row]["Icon"]).group(1)
    items.append(dict(row=item_row(sp), template="Building_Campfire", name_de=sname, desc_de=sdesc, icon=ic,
                      max_stack=str(MAX_STACK), weight=str(weight(cost)), building=up_row,
                      drop_mesh="/Game/EasySurvivalRPG/Meshes/Props/Items/SM_Drop_BP_001"))
    recipes.append(dict(row=recipe_row(sp), station="Workbench", result=item_row(sp), amount="1", required=cost,
                        time=str(secs + 2), xp="0", result_charges=""))
    infos.append(dict(Row=recipe_row(sp), Tier="2", Profession="Holz", ProfessionLevel="2", Unlock="Beruf",
                      ProfessionXP="10.0", Quality="Einfach", List="Workbench", Group="g06"))

rewrite("ash_items_slice.csv", "row", items)
rewrite("ash_recipes_slice.csv", "row", recipes)


def no_plan(r):
    if r["Row"] == "Character_BuildingPlan":
        r["Unlock"], r["List"] = "Raus", ""
    return r


rewrite("ash_recipe_info.csv", "Row", infos, no_plan)
chest = ";".join(["Ash_Build_Foundation:1:6-6", "Ash_Build_Wall:1:6-6", "Ash_Build_DoorFrame:1:1-1", "Ash_Build_WindowFrame:1:1-1",
                  "Ash_Build_Ceiling:1:4-4", "Ash_Build_Roof:1:4-4", "Ash_Build_RoofWall:1:2-2", "Ash_Build_Stairs:1:1-1"])


def chest_items(r):
    if r["row"] == "Ash_Debug_Bauteile":
        r["items"] = r["items"].replace("Building_BuildingPlan:1:1-1", chest)
    return r


rewrite("ash_loot_slice.csv", "row", [], chest_items)

# Rückgabe beim Zerstören (S7even 07.10.: Hammer „Aufheben“ = Teil zurück, „Zerstören“ = Rohstoffe zurück):
# Bauzeile -> Rezept, dessen Zutaten man beim Zerstören zurückbekommt; liest Tools/add_build_refund.mjs
import json
refund = {bo_row: recipe_row(part) for part, (bo_row, *_r) in PARTS.items()}
refund.update({row: recipe_row(stone_part(part)) for part, row in STONE_ROWS.items()})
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
