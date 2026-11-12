# ed22: Leinenschuhe (Ash_Cloth_Linen_Feet) hatten in DT_ItemData einen leeren "Armor Mesh" -> am Spieler und in der Inventar-Vorschau fehlten die Schuhe.
# Setzt dort Male/Female wie die UMPS-Stiefel (SmallBoots) und Metahuman = SK_AshLinen_Shoes_MH. Nur diese Zeile ändert sich (wird geprüft).
# Aufruf: ue_remote.py ed22_schuhe.py [--dry]
import re
import sys
import unreal

TAG = "ED22"
NL = chr(10)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
csv = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
zs = csv.split(NL)


def zeile(n):
    return next(i for i, z in enumerate(zs) if z.startswith(n + ",") or z.startswith('"' + n + '",'))


def mesh(n):
    return re.search(r"Armor Mesh=(.*?),Armor Protec", zs[zeile(n)])[1]


print(TAG, "Linen_Feet vorher", mesh("Ash_Cloth_Linen_Feet"))
if "--dry" in sys.argv:
    sys.exit(0)
MH = "/Game/Ash/Characters/Player/Kleidung/SK_AshLinen_Shoes_MH.SK_AshLinen_Shoes_MH"
neu = re.sub(r'\(Metahuman, ""[^"]*""\)', '(Metahuman, ""%s"")' % MH, mesh("SmallBoots"))
assert MH in neu
i = zeile("Ash_Cloth_Linen_Feet")
assert "Armor Mesh=(),Armor Protec" in zs[i]
zs[i] = zs[i].replace("Armor Mesh=(),Armor Protec", "Armor Mesh=" + neu + ",Armor Protec")
res = unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, NL.join(zs))
csv2 = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
a1, a2 = csv.split(NL), csv2.split(NL)
ab = [k for k, (a, b) in enumerate(zip(a1, a2)) if a != b]
print(TAG, "fill", res, "abweichende Zeilen", ab, "Zeilenzahl", len(a1), len(a2), "Soll-Zeile", i)
if res and ab == [i] and len(a1) == len(a2):
    unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "PASSED gespeichert")
else:
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, csv)   # zurück auf den Ausgangsstand im Speicher
    print(TAG, "FAILED nicht gespeichert, Ausgangsstand zurückgespielt")
