"""M0 Sinn-Regel: Spawner, Händler und Rezepte auf Ash-Gegenstände beschränken (Roadmap 2026-11-05 Abschnitt 9). Im Editor H:/ASH, kein Play.
Eine Zeile fliegt raus, wenn sie einen UMPS-Gegenstand (ohne Ash_) nennt, der nicht auf der Bleibe-Liste steht, oder einen
Ash-Gegenstand ohne Nutzen / weder Quelle noch Nutzen (Tools/ash_tables/sinn_pruefung.csv).
Bleibe-Liste: UMPS-Teile, ohne die vor U3b (Ash-Bauteile setzbar) nicht gespielt werden kann.
DT_Crafting_Building bleibt ganz (UMPS-Bauteile gehen mit U3b).
Ablauf je Tabelle: Plattenstand nach H:/ASH/Saved/m0/vorher sichern -> füllen -> neu exportieren -> mit Soll vergleichen ->
nur bei Gleichheit speichern, sonst alten Stand zurück (kein reload_packages).
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/m0_tabellen.py [--probe]" --timeout 120"""
import csv, io, os, re, sys, unreal
csv.field_size_limit(10**8)
TAG = "ASH-M0TAB"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject"), unreal.Paths.get_project_file_path()
PROBE = "--probe" in sys.argv
P, AUS = "/Game/Ash/Core/Data/Inventory/", "H:/ASH/Saved/m0"
LIB, EAL = unreal.DataTableFunctionLibrary, unreal.EditorAssetLibrary
TABELLEN = ["DT_ShopList", "DT_Crafting_Player", "DT_Crafting_Workbench", "DT_Crafting_Repair", "DT_Crafting_Anvil", "DT_Crafting_BeeSkep"] \
    + ["DT_ItemSpawner_" + x for x in ("Airdrop", "Ammo", "Common", "Food", "LootBox", "ToolBox", "Weapons")]
BLEIBT = {"Workbench", "Campfire", "Bed", "StorageChest", "LargeStorageChest", "Cupboard", "Axe", "Nails", "MetalScrap"}
# ponytail: UMPS-Bauteile (Halteklasse Building/BuildingPlan) bleiben bis U3b, Nägel und Schrott nur als deren Zutat
sinn = {r["id"]: r["urteil"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/sinn_pruefung.csv", encoding="utf-8-sig"))}
ID = re.compile(r'ID="([A-Za-z0-9_]+)"')

def schlecht(i):
    if not i.startswith("Ash_"): return i not in BLEIBT
    return sinn.get(i, "").startswith(("weder", "ohne Nutzen"))

def zeilen(text):
    r = list(csv.reader(io.StringIO(text)))
    return r[0], {z[0]: z for z in r[1:]}

_k, _it = zeilen(LIB.export_data_table_to_csv_string(EAL.load_asset(P + "DT_ItemData")))
_h = _k.index("Holdable Class")
BLEIBT |= {k for k, z in _it.items() if not k.startswith("Ash_") and re.search(r"BP_Holdable_Building(Plan)?\.", z[_h])}
print(TAG, "Bleibe-Liste", len(BLEIBT))
os.makedirs(AUS + "/vorher", exist_ok=True); os.makedirs(AUS + "/nachher", exist_ok=True)
fehler, summe = [], 0
for n in TABELLEN:
    t = EAL.load_asset(P + n)
    if not t: fehler.append(n + " fehlt"); continue
    alt = LIB.export_data_table_to_csv_string(t)
    kopf, alle = zeilen(alt)
    raus = []
    for k, z in alle.items():
        r = dict(zip(kopf, z))
        ids = {r.get("ID", ""), r.get("Item ID", ""), r.get("Crafted Item ID", "")} | set(ID.findall(r.get("Recipe Items", "")))
        b = sorted(i for i in ids if i and schlecht(i))
        if b: raus.append((k, b))
    summe += len(raus)
    print(TAG, n, len(alle), "Zeilen, raus", len(raus), "|", "; ".join(f"{k}({','.join(b)})" for k, b in raus))
    if PROBE or not raus: continue
    open(f"{AUS}/vorher/{n}.csv", "w", encoding="utf-8", newline="").write(alt)
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(kopf)
    for k, z in alle.items():
        if k not in dict(raus): w.writerow(z)
    soll_text = out.getvalue()
    ok = LIB.fill_data_table_from_csv_string(t, soll_text)
    kopf_i, ist = zeilen(LIB.export_data_table_to_csv_string(t))
    _, soll = zeilen(soll_text)
    abw = [k for k in soll if ist.get(k) != soll[k]] + [k for k in ist if k not in soll]
    if ok and not abw and kopf_i == kopf:
        EAL.save_loaded_asset(t, only_if_is_dirty=False)
        open(f"{AUS}/nachher/{n}.csv", "w", encoding="utf-8", newline="").write(soll_text)
        print(TAG, n, "gespeichert,", len(soll), "Zeilen")
    else:
        for k in abw[:3]: print(TAG, "  Abweichung", k, (soll.get(k) or [])[:4], (ist.get(k) or [])[:4])
        LIB.fill_data_table_from_csv_string(t, alt)
        fehler.append(f"{n}: {len(abw)} Abweichungen, alter Stand zurück")
print(TAG, "PROBE" if PROBE else "", "Zeilen raus gesamt", summe, "FERTIG" if not fehler else "FEHLER " + "; ".join(fehler))
