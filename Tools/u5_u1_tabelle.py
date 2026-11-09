# U5 u1, Teil 3 (09.11.): DT_ItemData als CSV nach Saved exportieren (nur lesen) und Bauteil-Eltern von ThirdPersonCharacter.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u1_tabelle.py" --project Ash --timeout 300
import unreal

ZIEL = "H:/ASH/Saved/u5_u1"
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
csv = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
with open(f"{ZIEL}/DT_ItemData.csv", "w", encoding="utf-8") as f:
    f.write(csv)
zeilen = csv.splitlines()
print("u1: DT_ItemData Zeilen", len(zeilen) - 1)
kopf = zeilen[0] if zeilen else ""
print("u1: Spalten mit Armor:", [s for s in kopf.split(",") if "Armor" in s or "Gender" in s][:10])
treffer = [z.split(",")[0] for z in zeilen[1:] if "ArmorMesh=(" in z and "ArmorMesh=()" not in z]
mh = [z.split(",")[0] for z in zeilen[1:] if "Metahuman" in z]
print("u1: Zeilen mit ArmorMesh:", len(treffer), treffer[:12])
print("u1: Zeilen mit Metahuman-Schlüssel:", len(mh), mh[:12])
for z in zeilen[1:]:
    if z.split(",")[0].strip('"') in ("BlackJacket", "Ash_Cloth_Linen_Shirt", "Jeans"):
        i = z.find("ArmorMesh")
        print("u1:", z.split(",")[0], z[i:i + 500] if i >= 0 else "(kein ArmorMesh)")

# Eltern der Bauteile
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
namen = {}
daten = {}
for h in handles:
    d = sds.k2_find_subobject_data_from_handle(h)
    daten[str(lib.get_handle(d))] = d
    namen[str(lib.get_handle(d))] = str(lib.get_variable_name(d))
for h in handles:
    d = sds.k2_find_subobject_data_from_handle(h)
    try:
        eltern = lib.get_parent_handle(d)
        print(f"u1: {lib.get_variable_name(d)} ← Eltern {namen.get(str(eltern), eltern)}")
    except Exception as e:  # noqa: BLE001
        print(f"u1: {lib.get_variable_name(d)} Eltern-Fehler {e}")
        break
print("u1 Teil 3: fertig")
