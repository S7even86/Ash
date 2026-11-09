# U5 u3 Schritt 6b (Überwacher-Ja 09.11.): UMPS legt die Gesichts-Komponente beim Sichtwechsel neu an, dann gelten wieder die Asset-Materialien
# (LOD3/LOD5–7 mit in die Kopfhaut gemalter Frisur); die Funktion UseUnbakedScalpSkin (u5_u3_06_haare.py) greift nur bis zum nächsten Sichtwechsel.
# Dauerhaft: am Gesichts-Asset SKM_MH_Ash_M_FaceMesh (H:\ASH-Kopie unter /Game/MetaHumans, außerhalb Git) die Slots head_LOD3_shader_shader und
# head_LOD57_shader_shader auf das Material von head_LOD1_shader_shader (MI_Face_Skin_Baked_LOD1) setzen. Nur Daten, Funktion bleibt. Mehrfach ausführbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_06b_gesicht_lods.py" --project Ash --timeout 60
import csv
import unreal

TAG = "ASH-U3-06b"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
# Im Spiel trägt die Figur die Köpfe aus ash_figur_teile.csv (K1–K4, F1: Koepfe/Unpacked/…/SKM_MH_Ash_M_K1_FaceMesh), nicht das Basis-Gesicht
# SKM_MH_Ash_M_FaceMesh (Befund Prüfung 23:03: LOD3-Material blieb nach dem Basis-Umbau) → alle Kopf-Assets plus Basis umstellen.
GESICHTER = ["/Game/MetaHumans/MH_Ash_M/Face/SKM_MH_Ash_M_FaceMesh"] + \
            [r["asset"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")) if r["art"] == "Kopf"]
eal = unreal.EditorAssetLibrary
for pfad in GESICHTER:
    if not eal.does_asset_exist(pfad):
        print(f"{TAG} fehlt: {pfad}")
        continue
    face = unreal.load_asset(pfad)
    alt = list(face.get_editor_property("materials"))
    haut = next((m.material_interface for m in alt if str(m.material_slot_name) == "head_LOD1_shader_shader"), None)
    if haut is None or "LOD1" not in haut.get_name():
        raise RuntimeError(f"{TAG}: {face.get_name()} head_LOD1-Material unerwartet: {haut.get_name() if haut else None}")
    neu, geaendert = [], []
    for m in alt:
        slot = str(m.material_slot_name)
        mat = m.material_interface
        if slot in ("head_LOD3_shader_shader", "head_LOD57_shader_shader") and mat != haut:
            geaendert.append(f"{slot}: {mat.get_name() if mat else None} → {haut.get_name()}")
            mat = haut
        neu.append(unreal.SkeletalMaterial(material_interface=mat, material_slot_name=m.material_slot_name, uv_channel_data=m.uv_channel_data))
    if geaendert:
        face.modify()
        face.set_editor_property("materials", neu)
        eal.save_loaded_asset(face, only_if_is_dirty=False)
    nach = [(str(m.material_slot_name), m.material_interface.get_name() if m.material_interface else None) for m in face.get_editor_property("materials") if "head_" in str(m.material_slot_name)]
    print(f"{TAG} {face.get_name()}: {'geändert: ' + '; '.join(geaendert) if geaendert else 'schon gesetzt'} | Kopf-Slots {nach}")
    if any(n != haut.get_name() for s, n in nach):
        raise RuntimeError(f"{TAG}: {face.get_name()} Slots nicht übernommen")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
