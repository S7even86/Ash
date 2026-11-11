# Prüfskript Hauptmenü-Umbau: ein Fall je Abschnitt, mit Bildern (Plan docs/superpowers/plans/2026-11-10-hauptmenue-umbau.md).
# Aufruf: python -I Tools/ue_remote.py "G:/Game/Tools/hm_pruefung.py <fall>" --project Ash --timeout 300
# Fälle: basis | (weitere folgen mit den Aufgaben)
import sys
import unreal

FALL = sys.argv[1] if len(sys.argv) > 1 else "basis"
TAG = "HM-PRUEFUNG"
ST_ID = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
ergebnis = []


def pruef(name, ok, detail=""):
    ergebnis.append(bool(ok))
    print(TAG, "OK " if ok else "FEHLER", name, detail)


if FALL == "basis":
    sys.path.insert(0, "G:/Game/Tools")
    import hm_texte
    fehlt = [k for k, _, _ in hm_texte.HM_TEXTE if not unreal.StringTableLibrary.is_registered_table_entry(ST_ID, k)]
    pruef("alle hm.*-Schlüssel in ST_AshUI", not fehlt, f"{len(hm_texte.HM_TEXTE)} Schlüssel, fehlen: {fehlt}")
    import csv
    csv_keys = {z["Key"] for z in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_st_texte.csv", encoding="utf-8"))}
    st_keys = {str(k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
    pruef("keine alte Zeile fehlt (CSV = ST)", csv_keys == st_keys, f"CSV {len(csv_keys)}, ST {len(st_keys)}, nur CSV {len(csv_keys - st_keys)}, nur ST {len(st_keys - csv_keys)}")
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten").generated_class())
    welten = cdo.call_method("Welten", (W, ))
    pruef("Welten() liefert zwei Einträge", len(str(welten).split("~")) == 2, str(welten)[:120])
    pruef("Charaktere() liefert zwei Einträge", len(str(cdo.call_method("Charaktere", (W, ))).split("~")) == 2)
    pruef("Sicherungen() liefert vier Einträge", len(str(cdo.call_method("Sicherungen", (W, "W1",))).split("~")) == 4)
    pruef("AktuellerCharakter() = Runa", str(cdo.call_method("AktuellerCharakter", (W, ))) == "Runa", str(cdo.call_method("AktuellerCharakter", (W, ))))
    pruef("WeltEinzelheiten(W2) = Greywater", "Greywater" in str(cdo.call_method("WeltEinzelheiten", (W, "W2",))))
    t = cdo.call_method("Fmt", (W, "hm.w.enter_as", "Runa", "", "", ""))
    pruef("Fmt ersetzt {0}", str(t) == "Enter as Runa", str(t))
    t2 = cdo.call_method("Fmt", (W, "hm.c.warn", "20 Wood, 6 Bread", "Ashen Vale", "", ""))
    pruef("Fmt ersetzt {0} und {1}", "20 Wood, 6 Bread will not come" in str(t2) and "stay in Ashen Vale" in str(t2), str(t2)[:90])

print(TAG, "Fall", FALL, "ERGEBNIS", sum(ergebnis), "von", len(ergebnis))
