"""U3a: Soll-Tabellen aus H:/ASH/Saved/u3/neu in die UMPS-Tabellen spielen. Im laufenden Editor H:/ASH, kein Play.
Ablauf je Tabelle: Plattenstand muss gleich dem Export in vorher/ sein -> füllen (CSV) -> neu exportieren -> Zeile für Zeile
mit dem Soll vergleichen -> nur bei Gleichheit speichern, sonst den alten Stand wieder einfüllen (kein reload_packages).
Neue Rezept-Tabellen (DT_Crafting_<Station>) werden mit S_CraftingRequiement angelegt.
Falle U1: Listen in Aufzählungen (Hide Mesh=(Skin Color)) beim Einfüllen anführen.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_einspielen.py [Tabelle ...]" --timeout 120"""
import csv, io, os, re, sys, unreal
csv.field_size_limit(10**8)
TAG = "ASH-U3EIN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject"), unreal.Paths.get_project_file_path()
ORDNER = sys.argv[1] if len(sys.argv) > 1 and re.fullmatch(r"u\d+[a-z]?", sys.argv[1]) else "u3"   # Ordner-Parameter (u5.3, 10.11.): Saved/<ordner>/vorher|neu|eingespielt
if ORDNER != "u3": sys.argv = [sys.argv[0]] + sys.argv[2:]
VORHER, NEU, P = f"H:/ASH/Saved/{ORDNER}/vorher", f"H:/ASH/Saved/{ORDNER}/neu", "/Game/Ash/Core/Data/Inventory/"
EINGESPIELT = f"H:/ASH/Saved/{ORDNER}/eingespielt"
LIB, EAL = unreal.DataTableFunctionLibrary, unreal.EditorAssetLibrary
STRUCT = "/Game/Ash/Core/Structs/S_CraftingRequiement"

def zeilen(text):
    r = list(csv.reader(io.StringIO(text)))
    return r[0], {z[0]: z for z in r[1:]}

def anfuehren(text):
    # Hide Mesh=(Skin Color,Hair) -> Hide Mesh=("Skin Color","Hair") in jeder Zelle
    r = list(csv.reader(io.StringIO(text)))
    def fix(c):
        return re.sub(r"Hide Mesh=\(([^)\"]+)\)", lambda m: "Hide Mesh=(" + ",".join(f'"{x.strip()}"' for x in m[1].split(",")) + ")", c)
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    for z in r: w.writerow([fix(c) for c in z])
    return out.getvalue()

def struct_pfad(s):
    s = s.split("'")[1] if "'" in s else s
    return s.split(".")[0]

namen = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(NEU) if f.endswith(".csv"))
if "DT_ItemData" in namen: namen = ["DT_ItemData"] + [n for n in namen if n != "DT_ItemData"]
fehler = []
for n in namen:
    soll_text = open(f"{NEU}/{n}.csv", encoding="utf-8").read()
    kopf_s, soll = zeilen(soll_text)
    pfad = P + n
    neu_angelegt = False
    if EAL.does_asset_exist(pfad):
        t = EAL.load_asset(pfad)
        jetzt = LIB.export_data_table_to_csv_string(t)
        alt_text = open(f"{VORHER}/{n}.csv", encoding="utf-8").read() if os.path.exists(f"{VORHER}/{n}.csv") else None
        # Grundlage: der Export vor U3 oder der zuletzt erfolgreich eingespielte Stand (eingespielt/)
        zuletzt = f"{EINGESPIELT}/{n}.csv"
        if (alt_text is None or zeilen(jetzt)[1] != zeilen(alt_text)[1]) and os.path.exists(zuletzt) \
                and zeilen(jetzt)[1] == zeilen(open(zuletzt, encoding="utf-8").read())[1]:
            alt_text = open(zuletzt, encoding="utf-8").read()
        if alt_text is None or zeilen(jetzt)[1] != zeilen(alt_text)[1]:
            # schon eingespielt? dann gleich mit Soll -> nichts zu tun
            if zeilen(jetzt)[1] == soll: print(TAG, n, "schon aktuell"); continue
            fehler.append(f"{n}: Plattenstand weicht vom Export in vorher/ ab"); print(TAG, "ABBRUCH", fehler[-1]); continue
    else:
        assert n.startswith("DT_Crafting_"), n
        f = unreal.DataTableFactory()
        f.struct = unreal.load_asset(STRUCT)
        t = unreal.AssetToolsHelpers.get_asset_tools().create_asset(n, P[:-1], unreal.DataTable, f)
        alt_text, neu_angelegt = None, True
    ok = LIB.fill_data_table_from_csv_string(t, anfuehren(soll_text))
    kopf_i, ist = zeilen(LIB.export_data_table_to_csv_string(t))
    abw = [k for k in soll if ist.get(k) != soll[k]] + [k for k in ist if k not in soll]
    if ok and not abw and kopf_i == kopf_s:
        EAL.save_loaded_asset(t, only_if_is_dirty=False)
        os.makedirs(EINGESPIELT, exist_ok=True)
        open(f"{EINGESPIELT}/{n}.csv", "w", encoding="utf-8", newline="").write(soll_text)
        print(TAG, n, "gespeichert,", len(soll), "Zeilen", "(neu angelegt)" if neu_angelegt else "")
    else:
        for k in abw[:3]:
            print(TAG, "  Abweichung", k, "\n    soll:", (soll.get(k) or [])[:6], "\n    ist: ", (ist.get(k) or [])[:6])
        if alt_text: LIB.fill_data_table_from_csv_string(t, anfuehren(alt_text))
        fehler.append(f"{n}: {len(abw)} Abweichungen, nicht gespeichert" + ("" if alt_text else " (neue Tabelle bleibt ungespeichert)"))
        print(TAG, "FEHLER", fehler[-1])
print(TAG, "FERTIG" if not fehler else "FEHLER " + "; ".join(fehler))
