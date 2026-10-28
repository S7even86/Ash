# Testkarte V2: spielt nur die Beute-Zeilen Ash_V2_Kleidung_<Set> aus Tools/ash_tables/ash_loot_slice.csv in DT_LootLists ein.
# Nutzt die geprüfte Tabellen-Hilfe aus apply_slice.py (alle anderen Zeilen bleiben unverändert, sonst Abbruch), fasst aber
# keine andere Tabelle an (DT_Items wird nur gelesen).
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/beute_kleidung.py   → Log ASH-BEUTE
import unreal
QUELLE = "G:/Game/Tools/ash_tables/apply_slice.py"
code = open(QUELLE, encoding="utf-8").read()
kopf = code[:code.index('items = Table("DT_Items")')]          # nur Hilfen und die Klasse Table
hilfe = {"__file__": QUELLE, "__name__": "apply_slice_hilfe"}
exec(compile(kopf, QUELLE, "exec"), hilfe)
Table, handle, read_source, ITEMS_REF = hilfe["Table"], hilfe["handle"], hilfe["read_source"], hilfe["ITEMS_REF"]
LOOT_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.DT_LootLists'"
vorhanden = set(Table("DT_Items").rows)
loot = Table("DT_LootLists")
for r in read_source("ash_loot_slice.csv"):
    if not r["row"].startswith("Ash_V2_Kleidung_"): continue
    eintraege = []
    for teil in filter(None, r["items"].split(";")):
        row, chance, menge = teil.split(":"); lo, hi = menge.split("-")
        if row not in vorhanden: raise RuntimeError(f"ASH-BEUTE {row} fehlt in DT_Items")
        eintraege.append(f"(ItemHandle={handle(ITEMS_REF, row)},LootChance={float(chance):.6f},MinAmount={lo},MaxAmount={hi},"
                         "MinCharges=-1,MaxCharges=-1,MinDurability=-1.000000,MaxDurability=-1.000000,MinDecay=-1.000000,MaxDecay=-1.000000)")
    loot.upsert(r["row"], {"LootHandle": handle(LOOT_REF, r["row"]), "LootItems": "(" + ",".join(eintraege) + ")"})
loot.commit()
unreal.log(f"ASH-BEUTE PASSED {len(loot.touched)} Zeilen: {sorted(loot.touched)}")
