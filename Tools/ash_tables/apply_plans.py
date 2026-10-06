# Crafting Task 7: legt für jedes Rezept mit Freischalt-Art „Fund“ (Tools/ash_tables/ash_recipe_info.csv) einen Bauplan an:
# Gegenstand Ash_Plan_<Rezept> in DT_Items (Vorlage Quest_BoneMechanism_Blueprint, Name „Bauplan: <Ergebnis>“, Fähigkeit
# BP_AshAbility_Plan – lehrt nichts selbst; das Lernen macht AC_AshProfessions.OnPlanUsed aus dem Namen) und die Beute-Zeile
# Ash_Debug_Plaene (je Bauplan 1, für die Test-Kiste). Übrige Zeilen bleiben unverändert (Helfer aus apply_slice.py).
# Aufruf im laufenden Editor (kein Play): <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/apply_plans.py
import csv
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
ABILITY = "/Script/Engine.BlueprintGeneratedClass'/Game/Ash/Systems/Crafting/BP_AshAbility_Plan.BP_AshAbility_Plan_C'"
LOOT_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.DT_LootLists'"
info = [r for r in csv.DictReader(open(os.path.join(HERE, "ash_recipe_info.csv"), encoding="utf-8")) if r["Unlock"] == "Fund"]
recipes = Table("DT_Blueprints")
items = Table("DT_Items")


def shown(nsloc):
    # sichtbarer Text = letzter Teil in Anführungszeichen von NSLOCTEXT("…", "…", "Text") (ohne regulären Ausdruck:
    # ue_remote.py überträgt Backslashes nicht verlässlich)
    parts = (nsloc or "").split('"')
    return parts[-2] if len(parts) >= 3 else ""


made = []
for r in info:
    rec = recipes.before[r["Row"]]
    result = rec["ResultItems"].split('RowName="')[1].split('"')[0]
    label = shown(items.before[result]["Name"]) if result in items.before else r["Row"]
    row = dict(items.before["Quest_BoneMechanism_Blueprint"])
    pid = "Ash_Plan_" + r["Row"]
    row["ItemHandle"] = handle(ITEMS_REF, pid)
    row["Name"] = text(f"{pid}.Name", f"Bauplan: {label}")
    row["Description"] = text(f"{pid}.Desc", "Einmal gelesen, immer herstellbar. Benutzen, um das Rezept zu lernen.")
    row["UseAbilityClass"] = ABILITY
    row["MaxStack"] = "5"
    items.upsert(pid, row)
    made.append(pid)
items.commit()
loot = Table("DT_LootLists")
entries = ",".join(f"(ItemHandle={handle(ITEMS_REF, p)},LootChance=1.000000,MinAmount=1,MaxAmount=1,MinCharges=-1,MaxCharges=-1,"
                   "MinDurability=-1.000000,MaxDurability=-1.000000,MinDecay=-1.000000,MaxDecay=-1.000000)" for p in made)
base = dict(loot.before.get("Ash_Debug_Plaene") or {h: "" for h in loot.header})
base.update({"---": "Ash_Debug_Plaene", "LootHandle": handle(LOOT_REF, "Ash_Debug_Plaene"), "LootItems": "(" + entries + ")"})
loot.upsert("Ash_Debug_Plaene", base)
loot.commit()
print(f"ASH-PLANS {len(made)} Baupläne angelegt: {made[:3]} …")
