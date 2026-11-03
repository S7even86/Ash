# Spielt die Ash-Zeilen aus ash_items_slice.csv / ash_recipes_slice.csv in die ESRPG-Tabellen ein (Paket 5).
# Aufruf im laufenden Editor: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/apply_slice.py
#
# Warum CSV: Die MCP-DataTableTools schreiben die ganze Tabelle per JSON neu; dabei überschreibt der Zeilenname
# die Spalte "Name" (Anzeigename) aller Zeilen in DT_Items/DT_Blueprints. Hier wird die Tabelle als CSV gelesen,
# geändert und zurückgeschrieben. Vor dem Speichern wird geprüft, dass jede bestehende Zeile unverändert ist;
# sonst wird die Tabelle von der Platte neu geladen (Änderung verworfen) und abgebrochen.
# Wiederholbar: vorhandene Ash-Zeilen werden ersetzt, nicht verdoppelt. Änderungen -> docs/esrpg-changes.md.
import csv
import io
import os
import re
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
LIB = unreal.DataTableFunctionLibrary
ITEMS_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items'"
BPS_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints'"
START_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StartingEquipment.DT_StartingEquipment'"
NO_LIST = '(DataTable=None,RowName="")'
BUILD_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects.DT_BuildingObjects'"


def read_source(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def text(key, value):
    value = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'NSLOCTEXT("AshItems", "{key}", "{value}")'


def source_text(nsloctext):
    """Quelltext aus NSLOCTEXT("ns", "key", "Text") (Escapes bleiben erhalten)."""
    m = re.search(r'"((?:[^"\\]|\\.)*)"\)\s*$', nsloctext)
    return m.group(1).replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\") if m else nsloctext


def handle(ref, row):
    return f'(DataTable="{ref}",RowName="{row}")'


def stack(row, amount):
    return f"(ItemHandle={handle(ITEMS_REF, row)},Amount={amount},Charges=-1,Durability=-1.000000,Decay=-1.000000)"


def icon(name):
    """Symbol: Name aus dem ESRPG-Symbolordner oder voller Pfad (enthält „/“, z. B. /Game/Ash/UI/Icons/T_Icon_X)"""
    if "/" in name:
        short = name.split("/")[-1]
        return f"/Script/Engine.Texture2D'{name}.{short}'"
    return f"/Script/Engine.Texture2D'/Game/EasySurvivalRPG/Textures/Icons/{name}.{name}'"


def shown(nsloc):
    """Angezeigter Text aus NSLOCTEXT("ns", "key", "Text") ohne regulären Ausdruck (ue_remote.py verträgt keine Backslash-Regex)"""
    parts = (nsloc or "").split('"')
    return parts[-2] if len(parts) >= 3 else (nsloc or "")


def set_drop_mesh(cell, path):
    """Eintrag „Drop“ der StaticMeshes-Liste setzen (Modell, wenn der Gegenstand am Boden liegt); andere Einträge bleiben"""
    short = path.split("/")[-1]
    entry = '("Drop", "/Script/Engine.StaticMesh' + "'" + f"{path}.{short}" + "'" + '")'
    if '("Drop", ' in cell:
        head, tail = cell.split('("Drop", ', 1)
        return head + entry + tail.split(")", 1)[1]
    return append_to_list(cell, [entry])


def append_to_list(value, entries):
    """Hängt Einträge an eine exportierte Array-Liste "(a,b)" an."""
    if not entries:
        return value
    if not value:
        return "(" + ",".join(entries) + ")"
    return value[:-1] + "," + ",".join(entries) + ")"


def add_tags(value, tags):
    """(GameplayTags=((TagName="A"),(TagName="B"))) + Tags; vorhandene werden nicht verdoppelt."""
    new = [f'(TagName="{t}")' for t in tags if f'"{t}"' not in value]
    if not new:
        return value
    inner = value[len("(GameplayTags="):-1]  # "((...),(...))" oder ""
    return "(GameplayTags=" + append_to_list(inner, new) + ")"


def save_checked(asset, name):
    """28.10.: save_loaded_asset meldete am 27.10. Erfolg, ohne DT_LootLists auf die Platte zu schreiben – Rückgabe und Dateizeit prüfen"""
    datei = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()), asset.get_outermost().get_name()[len("/Game/"):] + ".uasset")
    vorher = os.path.getmtime(datei) if os.path.exists(datei) else 0.0
    ok = unreal.EditorAssetLibrary.save_loaded_asset(asset, only_if_is_dirty=False)
    if not ok or not os.path.exists(datei) or os.path.getmtime(datei) <= vorher:   # zweiter Weg wie am 27.10. (save_asset half)
        ok = unreal.EditorAssetLibrary.save_asset(asset.get_outermost().get_name(), only_if_is_dirty=False)
    if not ok or not os.path.exists(datei) or os.path.getmtime(datei) <= vorher:
        raise RuntimeError(f"ASH {name}: NICHT gespeichert (save_loaded_asset {ok}, Datei unverändert) – im Editor ist die Tabelle geändert, von Hand speichern")


class Table:
    def __init__(self, name):
        self.name = name
        self.dt = unreal.load_asset(P + name)
        src = LIB.export_data_table_to_csv_string(self.dt)
        self.header = next(csv.reader(io.StringIO(src)))
        self.before = {r["---"]: r for r in csv.DictReader(io.StringIO(src))}
        self.rows = {k: dict(v) for k, v in self.before.items()}
        self.touched = set()

    def upsert(self, row_name, values):
        base = self.rows.get(row_name) or {h: "" for h in self.header}
        base.update(values)
        base["---"] = row_name
        self.rows[row_name] = base
        self.touched.add(row_name)

    def commit(self):
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=self.header, lineterminator="\n")
        w.writeheader()
        w.writerows(self.rows.values())
        if not LIB.fill_data_table_from_csv_string(self.dt, buf.getvalue()):
            self.revert("Import fehlgeschlagen")
        after_src = LIB.export_data_table_to_csv_string(self.dt)
        after = {r["---"]: r for r in csv.DictReader(io.StringIO(after_src))}
        changed = [k for k, v in self.before.items() if k not in self.touched and after.get(k) != v]
        missing = [k for k in self.touched if k not in after]
        if changed or missing or len(after) != len(self.rows):
            self.revert(f"Prüfung fehlgeschlagen: veränderte Altzeilen {changed[:5]}, fehlend {missing}")
        save_checked(self.dt, self.name)
        new = len([k for k in self.touched if k not in self.before])
        print(f"ASH {self.name}: {len(self.before)} -> {len(after)} Zeilen ({new} neu, {len(self.touched) - new} ersetzt), "
              f"alle {len(self.before) - len(self.touched & set(self.before))} übrigen Zeilen unverändert, gespeichert")
        return after

    def revert(self, why):
        unreal.EditorLoadingAndSavingUtils.reload_packages([self.dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
        raise RuntimeError(f"ASH {self.name}: {why} – Tabelle von der Platte neu geladen, nichts gespeichert")


try:
    MESH_ROWS = {r["row"] for r in read_source("ash_meshes.csv")}
except OSError:
    MESH_ROWS = set()
# Kapitel 8: Schaden, Rüstung und Haltbarkeit der Gegenstände stehen nur in ash_schaden.csv und gewinnen in item_row
SCHADEN_CSV = os.path.join(HERE, "ash_schaden.csv")
exec(open(os.path.join(HERE, "schaden_csv.py"), encoding="utf-8").read())
SCHADEN_ITEMS = schaden_gegenstaende()


def set_equip_attr(cell, tag, value):
    """Wert eines Ausrüstungs-Kennzeichens ersetzen oder anhängen"""
    if f'"{tag}"' in cell:
        return re.sub(r'(TagName="' + re.escape(tag) + r'"\),Value=)[-\d.]+', lambda m: m.group(1) + f"{float(value):.6f}", cell)
    return append_to_list(cell, [f'(GameplayTag=(TagName="{tag}"),Value={float(value):.6f})'])


def item_row(before, i):
    """Zeile für DT_Items aus einer Zeile von ash_items_slice.csv: Kopie der Vorlagezeile (aus before) mit eigenen Werten.
    Gemeinsamer Helfer von apply_slice.py (Abschnitt 1) und apply_items.py. Fehlende Spalten älterer Zeilen gelten als leer."""
    g = lambda k: i.get(k) or ""
    tpl = before.get(g("template"))
    if not tpl:
        raise RuntimeError(f"ASH Vorlage {g('template')} fehlt")
    row = dict(tpl)
    row["ItemHandle"] = handle(ITEMS_REF, i["row"])
    row["Name"] = text(f"{i['row']}.Name", g("name_de"))
    row["Description"] = text(f"{i['row']}.Desc", g("desc_de"))
    row["Icon"] = icon(g("icon"))
    row["MaxStack"] = g("max_stack")
    row["Weight"] = g("weight")
    if g("max_durability"):
        row["MaxDurability"] = g("max_durability")
    if g("can_decay"):
        row["CanDecay"] = "True" if g("can_decay") == "true" else "False"
        row["DecayTime"] = g("decay_time")
        row["DecayItem"] = handle(ITEMS_REF, g("decay_item"))
    if g("extra_tags"):
        row["ItemTags"] = add_tags(row["ItemTags"], g("extra_tags").split(";"))
    # Ausrüstungswerte (z. B. Ash.Attributes.Insulation:5): ESRPG summiert sie über alle angelegten Teile
    for pair in g("equip_attrs").split(";") if g("equip_attrs") else []:
        tag, value = pair.split(":")
        if f'"{tag}"' in row["EquipmentAttributes"]:   # Kupfer-Stufe 11.10.: Wert der Vorlage ersetzen (z. B. Eisenbeil -> Kupferbeil)
            row["EquipmentAttributes"] = re.sub(r'(TagName="' + re.escape(tag) + r'"\),Value=)[-\d.]+', lambda m: m.group(1) + f"{float(value):.6f}",
                                                row["EquipmentAttributes"])
            continue
        row["EquipmentAttributes"] = append_to_list(
            row["EquipmentAttributes"], [f'(GameplayTag=(TagName="{tag}"),Value={float(value):.6f})'])
    for wert, zahl in SCHADEN_ITEMS.get(i["row"], {}).items():   # Kapitel 8: ash_schaden.csv gewinnt gegen Vorlage und Slice-Zeile
        if wert == "MaxDurability":
            row["MaxDurability"] = f"{zahl:.6f}"
        else:
            row["EquipmentAttributes"] = set_equip_attr(row["EquipmentAttributes"], "EasyRPG.Attributes.Base." + wert, zahl)
    if g("building"):  # Bau-Gegenstand: platziert die DT_BuildingObjects-Zeile
        row["Handles"] = f'(("Building", {handle(BUILD_REF, g("building"))}))'
    # Asset-Leiter 07.10. (Durchsicht, Befund 5): Zeilen aus ash_meshes.csv behalten Modell, Handles und Symbol des Live-Stands –
    # sonst setzt ein erneutes apply_slice/apply_items die ESRPG-Modelle und alten Symbole still zurück
    if i["row"] in MESH_ROWS and i["row"] in before:
        for k in ("StaticMeshes", "Handles", "Icon"):
            row[k] = before[i["row"]].get(k, row[k])
    if g("max_charges"):  # Schlucke/Ladungen (Task 10: Wasserbehälter)
        row["MaxCharges"] = g("max_charges")
    if g("use_ability"):  # 28.10. Tränke: eigene Wirkung (BP-Pfad ohne Endung) statt der Wirkung der Vorlage
        n = g("use_ability").rsplit("/", 1)[1]
        row["UseAbilityClass"] = f"/Script/Engine.BlueprintGeneratedClass'{g('use_ability')}.{n}_C'"
    if g("drop_mesh"):  # Modell am Boden, voller Pfad ohne Endung
        row["StaticMeshes"] = set_drop_mesh(row["StaticMeshes"], g("drop_mesh"))
    return row


items_src = read_source("ash_items_slice.csv")
recipes_src = read_source("ash_recipes_slice.csv")

# 1) Gegenstände: Kopie der Vorlagezeile mit eigenen Werten (item_row oben)
items = Table("DT_Items")
for i in items_src:
    items.upsert(i["row"], item_row(items.before, i))
items_after = items.commit()

# 2) Rezepte: Name, Text, Symbol und Kategorie-Tags vom Ergebnis-Gegenstand
bps = Table("DT_Blueprints")
for r in recipes_src:
    res = items_after.get(r["result"])
    if not res:
        raise RuntimeError(f"ASH Ergebnis {r['result']} fehlt in DT_Items")
    required = [stack(*p.split(":")) for p in r["required"].split(";")]
    for p in r["required"].split(";"):
        if p.split(":")[0] not in items_after:
            raise RuntimeError(f"ASH Zutat {p} in {r['row']} fehlt in DT_Items")
    bps.upsert(r["row"], {
        # eigene, feste Textschlüssel: ESRPG-Texte bekämen beim Import in diese Tabelle sonst jedes Mal neue Schlüssel
        "ID": r["row"], "Name": text(f"{r['row']}.Name", source_text(res["Name"])),
        "Description": text(f"{r['row']}.Desc", source_text(res["Description"])), "Icon": res["Icon"],
        "ResultItems": "(" + stack(r["result"], r["amount"]) + ")",
        "RequiredItems": "(" + ",".join(required) + ")",
        "RequiredTime": r["time"], "Experience": r["xp"], "Tags": res["ItemTags"],
    })
bps.commit()

# 3) Stationen: fehlende Rezepte hinten an die Liste der Station anhängen
lists = Table("DT_CraftingLists")
for station in dict.fromkeys(r["station"] for r in recipes_src):
    row = lists.rows[station]
    add = [handle(BPS_REF, r["row"]) for r in recipes_src
           if r["station"] == station and f'RowName="{r["row"]}"' not in row["Blueprints"]]
    lists.upsert(station, {"Blueprints": append_to_list(row["Blueprints"], add)})
    print(f"ASH   Station {station}: +{len(add)}")
lists.commit()

# 4) Startausrüstung Ash_Start: nur die Fackel in der Schnellleiste
start = Table("DT_StartingEquipment")
start.upsert("Ash_Start", {
    "Handle": handle(START_REF, "Ash_Start"),
    "InventoryList": NO_LIST, "InventoryItems": "",
    "EquipmentList": NO_LIST, "EquipmentItems": "",
    "HotbarList": NO_LIST, "HotbarItems": "(" + stack("Weapon_Torch", 1) + ")",
})
start.commit()

# 5) Beute-Listen (Ernte, Zerlegen, Test-Kiste): "Gegenstand:Chance:Min-Max;..."
LOOT_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.DT_LootLists'"
loot = Table("DT_LootLists")
for r in read_source("ash_loot_slice.csv"):
    entries = []
    for part in r["items"].split(";"):
        row, chance, amounts = part.split(":")
        lo, hi = amounts.split("-")
        if row not in items_after:
            raise RuntimeError(f"ASH Beute {row} in {r['row']} fehlt in DT_Items")
        entries.append(f"(ItemHandle={handle(ITEMS_REF, row)},LootChance={float(chance):.6f},MinAmount={lo},MaxAmount={hi},"
                       "MinCharges=-1,MaxCharges=-1,MinDurability=-1.000000,MaxDurability=-1.000000,MinDecay=-1.000000,MaxDecay=-1.000000)")
    loot.upsert(r["row"], {"LootHandle": handle(LOOT_REF, r["row"]), "LootItems": "(" + ",".join(entries) + ")"})
loot.commit()

# 6) Attribut-Beschreibungen (Anzeige im Charakter-Fenster/Tooltip), Tags aus DT_AshGameplayTags
attrs = Table("DT_Attributes")
for a in read_source("ash_attributes_slice.csv"):
    attrs.upsert(a["row"], {"Tag": f'(TagName="{a["row"]}")', "Name": text(f"{a['row']}.Name", a["name_de"]),
                            "Description": text(f"{a['row']}.Desc", a["desc_de"]), "ValueType": a["value_type"],
                            "Visible": a["visible"], "Dependencies": ""})
attrs.commit()

# 7) Bau-Objekte (z. B. Schlafrolle): Kopie der Vorlagezeile mit eigener Klasse, Mesh und Aufnehmen-Gegenstand
build = Table("DT_BuildingObjects")
for b in read_source("ash_building_slice.csv"):
    row = dict(build.before[b["template"]])
    row.update({"Handle": handle(BUILD_REF, b["row"]), "Name": text(f"{b['row']}.Name", b["name_de"]),
                "Class": f"/Script/Engine.BlueprintGeneratedClass'{b['class']}'",
                "StaticMesh": f"/Script/Engine.StaticMesh'{b['static_mesh']}'", "Icon": icon(b["icon"]),
                "DestructibleClass": "None", "MaxDurability": b["max_durability"],
                "Handles": f'(("Pickup", {handle(ITEMS_REF, b["pickup_item"])}))'})
    # Modell-Korrektur: Versatz nach oben (cm) und Maßstab X;Y;Z; Neigen mit dem Gelände (flache Teile clippen sonst)
    sx, sy, sz = (float(v) for v in b["mesh_scale"].split(";"))
    row["CorrectMeshTransform"] = (f"(Rotation=(X=0.000000,Y=-0.000000,Z=0.000000,W=1.000000),"
                                   f"Translation=(X=0.000000,Y=0.000000,Z={float(b['mesh_offset_z']):.6f}),"
                                   f"Scale3D=(X={sx:.6f},Y={sy:.6f},Z={sz:.6f}))")
    row["RotateByNormal"] = b["rotate_by_normal"]
    build.upsert(b["row"], row)
build.commit()
print("ASH fertig")
