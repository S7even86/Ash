# Spielt nur ausgewählte Gegenstände aus ash_items_slice.csv in DT_Items ein (04.10., Ash_Stick) – ohne die übrigen Tabellen
# oder anderen Ash-Zeilen anzufassen (spätere Skripte haben manche weitergeschrieben). Nutzt die Helfer aus apply_slice.py.
# Aufruf: ue_remote.py "G:/Game/Tools/ash_tables/apply_items.py Zeile1,Zeile2"
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
wanted = sys.argv[1].split(",")
items = Table("DT_Items")
for i in read_source("ash_items_slice.csv"):
    if i["row"] not in wanted:
        continue
    row = dict(items.before[i["template"]])
    row["ItemHandle"] = handle(ITEMS_REF, i["row"])
    row["Name"] = text(f"{i['row']}.Name", i["name_de"])
    row["Description"] = text(f"{i['row']}.Desc", i["desc_de"])
    row["Icon"] = icon(i["icon"])
    row["MaxStack"] = i["max_stack"]
    row["Weight"] = i["weight"]
    items.upsert(i["row"], row)
items.commit()
