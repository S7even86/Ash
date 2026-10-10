# Paket 7c: Kampfwerte einzelner Waffen aus ash_weapons.csv in DT_Items (Schaden, Holz-/Erzschaden, Haltbarkeit; leere Zelle =
# unverändert; add_tags = fehlende Gameplay-Kennzeichen ergänzen, durch ; getrennt). Nur die genannten Zeilen; Sicherung backup/DT_Items_Weapons_<Zeit>.csv; Table.commit prüft die übrigen Zeilen.
# Danach IMMER in dieser Reihenfolge: apply_quality.py <Rezept> (kopiert die GANZE Grundzeile samt Rezept nach _Gut/_Meister,
# auch Hand-Zeile, Symbol, Modell; ohne eigene Sicherung) -> apply_meshes.py -> apply_icons.py (stellen Modelle/Symbole wieder her). Aufruf: ue_remote.py G:/Game/Tools/ash_tables/apply_weapons.py
import csv
import os
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_weapons: Play läuft")
COLS = {"damage": "Damage", "woodcutting": "WoodcuttingDamage", "mining": "MiningDamage"}


def set_attr(cell, tag, value):
    key = f'TagName="EasyRPG.Attributes.Base.{tag}"),Value='
    if key not in cell:
        raise RuntimeError(f"ASH apply_weapons: {tag} fehlt in der Zeile – nur vorhandene Werte werden gesetzt")
    head, tail = cell.split(key, 1)
    num = tail.split(")")[0]
    return head + key + f"{float(value):.6f}" + tail[len(num):]


items = Table("DT_Items")
changed = []
for w in read_source("ash_weapons.csv"):
    row = dict(items.rows[w["row"]])
    for col, tag in COLS.items():
        if w.get(col, "") != "":
            row["EquipmentAttributes"] = set_attr(row["EquipmentAttributes"], tag, w[col])
    if w.get("max_durability"):
        row["MaxDurability"] = f"{float(w['max_durability']):.6f}"
    for tag in [t for t in (w.get("add_tags") or "").split(";") if t]:
        if f'TagName="{tag}"' not in row["ItemTags"]:
            if "GameplayTags=()" in row["ItemTags"]:
                row["ItemTags"] = row["ItemTags"].replace("GameplayTags=()", f'GameplayTags=((TagName="{tag}"))')
            else:
                row["ItemTags"] = row["ItemTags"].replace("GameplayTags=(", f'GameplayTags=((TagName="{tag}"),', 1)
    if row != items.before[w["row"]]:
        items.upsert(w["row"], row)
        changed.append(w["row"])
if changed:
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    path = os.path.join(HERE, "backup", f"DT_Items_Weapons_{time.strftime('%Y%m%d_%H%M%S')}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=items.header, lineterminator="\n")
        wr.writeheader()
        wr.writerows(items.before[k] for k in changed)
    items.commit()
print(f"ASH apply_weapons: {len(changed)} Zeilen geändert {changed}")
