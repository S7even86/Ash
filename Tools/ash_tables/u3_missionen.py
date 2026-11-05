"""U3a-Fix: alte UMPS-IDs in DT_Missions (Wood, Stone, Cloth, Bandage) auf Ash-IDs. MetalScrap bleibt (Löschfrage an S7even).
Ablauf wie u3_einspielen.py: Export nach vorher/ (nur beim ersten Lauf), Soll bauen, einfüllen, neu exportieren, vergleichen,
nur bei Gleichheit speichern, sonst alten Stand zurück. --trocken: nur die geänderten Zellen zeigen.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_missionen.py [--trocken]" --timeout 120"""
import csv, io, os, re, sys, unreal
TAG = "ASH-U3MISS"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
LIB, EAL = unreal.DataTableFunctionLibrary, unreal.EditorAssetLibrary
MAP = {"Wood": "Ash_Wood", "Stone": "Ash_Stone", "Cloth": "Ash_Fiber", "Bandage": "Ash_Bandage", "WoodenPlank": "Ash_Plank",
       "WoodenStick": "Ash_Stick", "Leather": "Ash_Leather", "Arrow": "Ash_Arrow_Wood", "Potion": "Ash_HerbalPotion_1",
       "Bread": "Ash_Bread", "Apple": "Ash_Apple", "Carrot": "Ash_Carrot", "Wheat": "Ash_Wheat"}
QUOTED = re.compile(r'([=(,]\s*)"(%s)"' % "|".join(sorted(MAP, key=len, reverse=True)))
zelle = lambda c: MAP[c] if c in MAP else QUOTED.sub(lambda m: f'{m[1]}"{MAP[m[2]]}"', c)
rows = lambda s: list(csv.reader(io.StringIO(s)))
t = EAL.load_asset("/Game/Ash/Core/Data/Mission/DT_Missions")
alt = LIB.export_data_table_to_csv_string(t)
v = "H:/ASH/Saved/u3/vorher/DT_Missions.csv"
if not os.path.exists(v): open(v, "w", encoding="utf-8", newline="").write(alt)
r = rows(alt)
soll = [r[0]] + [[z[0]] + [zelle(c) for c in z[1:]] for z in r[1:]]
for a, b in zip(r[1:], soll[1:]):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y: print(TAG, a[0], r[0][i], "|", x[:140], "->", y[:140])
if "--trocken" in sys.argv: raise SystemExit(f"{TAG} TROCKEN, nichts eingefüllt")
out = io.StringIO(); csv.writer(out, lineterminator="\n").writerows(soll); soll_text = out.getvalue()
ok = LIB.fill_data_table_from_csv_string(t, soll_text)
if ok and rows(LIB.export_data_table_to_csv_string(t)) == soll:
    EAL.save_loaded_asset(t, only_if_is_dirty=False)
    open("H:/ASH/Saved/u3/eingespielt/DT_Missions.csv", "w", encoding="utf-8", newline="").write(soll_text)
    print(TAG, "FERTIG gespeichert")
else:
    LIB.fill_data_table_from_csv_string(t, alt); print(TAG, "FEHLER Vergleich weicht ab, alter Stand zurück, nicht gespeichert")
