"""Texte des Speicher-Umbaus in ST_AshUI (Aufgabe 10 Schritt 5), gezielter Import nach dem Muster von Tools/hm_menue.py.
Haengt nur Zeilen mit fehlenden Schluesseln an Tools/ash_tables/ash_st_texte.csv an und liest die Tabelle ein; vorher/nachher-Vergleich aller Zeilen."""
import unreal, csv, io
ST_PATH = "/Game/Ash/UI/Localization/ST_AshUI"; ST_ID = ST_PATH + ".ST_AshUI"
ST_CSV = "G:/Game/Tools/ash_tables/ash_st_texte.csv"
TEXTE = [
 ("speicher.char_unreadable", "Character file could not be read. It was left untouched.", "Charakter-Datei konnte nicht gelesen werden. Sie blieb unverändert."),
 ("speicher.char_duplicate", "This character is already in this world.", "Dieser Charakter ist schon in dieser Welt."),
 ("speicher.pack_full", "Your pack was full. The rest lies in a bag at your feet.", "Dein Rucksack war voll. Der Rest liegt in einem Beutel zu deinen Füßen."),
 ("pause.backup", "Create backup", "Sicherung anlegen"),
 ("pause.backup_saved", "saved · {0}", "gesichert · {0}"),
]
zeilen = list(csv.DictReader(open(ST_CSV, encoding="utf-8")))
vor_csv = {z["Key"]: (z["SourceString"], z.get("de", "")) for z in zeilen}
neu = [(k, en, de) for k, en, de in TEXTE if k not in vor_csv]
if neu:
    with open(ST_CSV, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        for k, en, de in neu: w.writerow([k, en, de])
    zeilen = list(csv.DictReader(open(ST_CSV, encoding="utf-8")))
nach_csv = {z["Key"]: (z["SourceString"], z.get("de", "")) for z in zeilen}
assert len(nach_csv) == len(zeilen), "doppelte Keys"
assert all(nach_csv[k] == v for k, v in vor_csv.items()), "CSV: alte Zeile veraendert"
print("PROBE CSV vorher", len(vor_csv), "nachher", len(nach_csv), "neu", [k for k, _, _ in neu])
st_t = unreal.load_asset(ST_PATH)
have = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
soll = {z["Key"]: z["SourceString"] for z in zeilen}
if have != soll:
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(["Key", "SourceString"])
    for z in zeilen: w.writerow([z["Key"], z["SourceString"]])
    st_t.modify()
    assert unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, out.getvalue()), "ST nicht eingelesen"
nach = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
verloren = [k for k in have if nach.get(k) != have[k]]
print("PROBE ST vorher", len(have), "nachher", len(nach), "verloren/veraendert", verloren, "neue fehlen", [k for k, _, _ in TEXTE if k not in nach])
assert not verloren
print("PROBE save ST", unreal.EditorAssetLibrary.save_loaded_asset(st_t, False))
