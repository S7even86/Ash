# U5 u3.10 (10.11. nachts, STAND Frage 11a): 33 Creator-Materialien MI_WI_*_K3 fehlen. Befund 07:15: die vier vorhandenen K3-Materialien sind
# mit ihren K2-Gegenstücken identisch (Eltern MI_Hair, gleiche Werte), K2 und K4 ebenso → fehlende K3-Materialien als Kopie des K2-Gegenstücks
# (/Grooms/K2/…_K2 → /Grooms/K3/…_K3). Danach die K3-Grooms wie in u5_u3_06_haare.py a) nach Slot-Name zuordnen (gleiche Regeln). Wiederholbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_10_k3_materialien.py" --project Ash --timeout 240
import csv
import unreal

TAG = "ASH-U3-10"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
zeilen = [r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")) if r["kopf"] == "Kopf_K3"]

# 1) fehlende Materialien aus K2 kopieren
n_neu = n_da = 0
for r in zeilen:
    for m in r["materialien"].split(";"):
        m = m.strip()
        if not m:
            continue
        if eal.does_asset_exist(m):
            n_da += 1
            continue
        quelle = m.replace("/Grooms/K3/", "/Grooms/K2/").replace("/MH_Ash_M_K3/", "/MH_Ash_M_K2/")
        quelle = quelle[:-3] + "_K2" if quelle.endswith("_K3") else quelle
        if not eal.does_asset_exist(quelle):
            raise RuntimeError(f"{TAG}: K2-Gegenstück fehlt für {m}: {quelle}")
        if not eal.duplicate_asset(quelle, m):
            raise RuntimeError(f"{TAG}: Kopie fehlgeschlagen {quelle} → {m}")
        eal.save_asset(m, only_if_is_dirty=False)
        n_neu += 1
print(f"{TAG} Materialien: {n_da} vorhanden, {n_neu} aus K2 kopiert")

# 2) K3-Grooms zuordnen (Regeln aus u5_u3_06_haare.py a)
n_ok = 0
for r in zeilen:
    groom = unreal.load_asset(r["asset"]) if eal.does_asset_exist(r["asset"]) else None
    mats = [unreal.load_asset(m) for m in r["materialien"].split(";") if m and eal.does_asset_exist(m)]
    if groom is None or not mats:
        raise RuntimeError(f"{TAG}: fehlt {r['asset']} ({len(mats)} Materialien)")
    gruppen = groom.get_editor_property("hair_groups_materials")
    neu = unreal.Array(unreal.HairGroupsMaterial)
    basis = groom.get_name()
    geaendert = False
    for g in gruppen:
        slot = str(g.get_editor_property("slot_name")).lower().replace("mi_", "")

        def rest(m):
            n = m.get_name()
            n = n[len("MI_WI_"):] if n.startswith("MI_WI_") else n
            for praefix in (basis + "_", basis.rsplit("_K", 1)[0] + "_"):
                if n.startswith(praefix):
                    n = n[len(praefix):]
                    break
            return n.rsplit("_K", 1)[0].lower() if "_K" in n else n.lower()
        wahl = (next((m for m in mats if rest(m) == slot), None) if slot != "facial_hair" else None) or \
               next((m for m in mats if rest(m) == "hair"), None) or mats[0]
        if g.get_editor_property("material") != wahl:
            geaendert = True
        e = unreal.HairGroupsMaterial()
        e.set_editor_property("slot_name", g.get_editor_property("slot_name"))
        e.set_editor_property("material", wahl)
        neu.append(e)
    if geaendert:
        groom.modify()
        groom.set_editor_property("hair_groups_materials", neu)
        eal.save_loaded_asset(groom, only_if_is_dirty=False)
    n_ok += 1
    print(f"{TAG} {basis}: {[(str(x.get_editor_property('slot_name')), x.get_editor_property('material').get_name() if x.get_editor_property('material') else None) for x in groom.get_editor_property('hair_groups_materials')]}")
print(f"{TAG} PASSED K3: {n_neu} Materialien kopiert, {n_ok} Grooms zugeordnet")
