# ed24: Alle Ash_Cloth-Zeilen aus Tools/ash_tables/ash_kleidung.csv bekommen in DT_ItemData ein MetaHuman-Modell ("Armor Mesh" Metahuman),
# wie ed22_schuhe.py es für Ash_Cloth_Linen_Feet gemacht hat. Male/Female: Feet-Zeilen ohne Eintrag wie SmallBoots (= wie die Leinen-Schuhe), Kopf und Hände bleiben ohne (wie Ash_Cloth_Linen_Head).
# Masken/Materialien liegen nicht in DT_ItemData, sondern in AC_AshKleidung (apply_kleidung.py --check = PASSED), werden hier nicht angefasst.
# Aufruf: ue_remote.py ed24_kleidung.py [--dry]
import csv
import re
import sys
import unreal

TAG = "ED24"
NL = chr(10)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
dry = "--dry" in sys.argv
soll = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_kleidung.csv", encoding="utf-8")))
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
csv0 = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
zs = csv0.split(NL)
idx = {}
for i, z in enumerate(zs):
    m = re.match(r'"?([^",]+)"?,', z)
    if m:
        idx[m[1]] = i
AM = re.compile(r"Armor Mesh=(.*?),Armor Protec")
pfad = lambda m: m + "." + m.split("/")[-1]
sb = AM.search(zs[idx["SmallBoots"]])[1]
male_fem = re.sub(r',\(Metahuman, ""[^"]*""\)', "", sb)   # ((Male,..),(Female,..))
assert male_fem.startswith("((Male") and "Metahuman" not in male_fem, male_fem

aend, ok, fehl = [], [], []
for r in soll:
    n, mh = r["row"], pfad(r["mesh"])
    if n not in idx:
        fehl.append((n, "Zeile fehlt in DT_ItemData")); continue
    if not unreal.EditorAssetLibrary.does_asset_exist(r["mesh"]):
        fehl.append((n, "Modell fehlt " + r["mesh"])); continue
    i = idx[n]
    cur = AM.search(zs[i])[1]
    if mh in cur:
        ok.append(n); continue
    eintrag = '(Metahuman, ""%s"")' % mh
    if cur == "()":
        neu = (male_fem[:-1] + "," + eintrag + ")") if r["slot"] == "Feet" else "(" + eintrag + ")"
    elif "(Metahuman, None)" in cur:
        neu = cur.replace("(Metahuman, None)", eintrag)
    else:
        fehl.append((n, "unerwartetes Format " + cur[:80])); continue
    zs[i] = zs[i].replace("Armor Mesh=" + cur + ",Armor Protec", "Armor Mesh=" + neu + ",Armor Protec", 1)
    aend.append((n, i))
print(TAG, "schon richtig", ok)
print(TAG, "zu ändern", [a[0] for a in aend])
print(TAG, "nicht möglich", fehl)
if dry or not aend:
    sys.exit(0)
res = unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, NL.join(zs))
csv2 = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
a1, a2 = csv0.split(NL), csv2.split(NL)
ab = [k for k, (a, b) in enumerate(zip(a1, a2)) if a != b]
soll_i = sorted(i for _, i in aend)
print(TAG, "fill", res, "abweichende Zeilen", len(ab), "Soll", len(soll_i), "Zeilenzahl", len(a1), len(a2))
# Rückprüfung: jede geänderte Zeile trägt das Modell, sonst unverändert
alle = all(pfad(r["mesh"]) in AM.search(a2[idx[r["row"]]])[1] for r in soll if r["row"] in idx and not any(f[0] == r["row"] for f in fehl))
if res and ab == soll_i and len(a1) == len(a2) and alle:
    unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "PASSED gespeichert")
else:
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, csv0)
    print(TAG, "FAILED nicht gespeichert, Ausgangsstand zurückgespielt")
