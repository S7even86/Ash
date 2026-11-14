import csv as _csv, io as _io, unreal
ST_PATH = "/Game/Ash/UI/Localization/ST_AshUI"; ST_ID = ST_PATH + ".ST_AshUI"
ST_CSV = "G:/Game/Tools/ash_tables/ash_st_texte.csv"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play läuft")
st = unreal.load_asset(ST_PATH)
zeilen = list(_csv.DictReader(open(ST_CSV, encoding="utf-8")))
assert len({z["Key"] for z in zeilen}) == len(zeilen)
out = _io.StringIO(); w = _csv.writer(out, lineterminator="\n"); w.writerow(["Key", "SourceString"])
for z in zeilen: w.writerow([z["Key"], z["SourceString"]])
have = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
soll = {z["Key"]: z["SourceString"] for z in zeilen}
print("ED62 ST vorher", len(have), "soll", len(soll), "fehlt", len([k for k in soll if k not in have]), "zuviel", len([k for k in have if k not in soll]), "abweichend", len([k for k in soll if k in have and have[k]!=soll[k]]))
if have != soll:
    st.modify()
    assert unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, out.getvalue())
    print("ED62 ST gespeichert", unreal.EditorAssetLibrary.save_asset(ST_PATH, only_if_is_dirty=False))
print("ED62 ST Apply:", unreal.StringTableLibrary.is_registered_table_entry(ST_ID, "settings.apply"))
