# U5 u3 Schritt 3b (Überwacher 09.11., Befund an u3_03_1.png: Haut sticht durch die Bruche): Die Bruche ist die Standardkleidung, darum
# bekommt der Masken-Parameter „AshMask_Legs“ der Körper-Instanz MI_Body_Baked (H:/ASH, Slot 0 von SKM_MH_Ash_M_BodyMesh) als Standardwert
# die Bruche-Maske T_AshClothMask_Knee (wie im alten Ash: apply_kleidung.py FEST „BrucheMaske“, AC_AshKleidung setzt sie ohne Hose).
# Nur Daten an der Instanz; das Masken-Umschalten je Kleidungsstück bleibt u5. Mehrfach ausführbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_03b_bruche_maske.py" --project Ash --timeout 60
import unreal

TAG = "ASH-U3-03b"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
mel = unreal.MaterialEditingLibrary
MI = "/Game/MetaHumans/MH_Ash_M/Body/Materials/MI_Body_Baked"
MASKE = "/Game/Ash/Characters/Player/Kleidung/T_AshClothMask_Knee"
body = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
slot0 = body.get_editor_property("materials")[0].material_interface
if slot0 is None or slot0.get_path_name().split(".")[0] != MI:
    raise RuntimeError(f"{TAG}: Slot 0 des Ash-Körpers ist {slot0.get_path_name() if slot0 else None}, erwartet {MI}")
mi = unreal.load_asset(MI)
tex = unreal.load_asset(MASKE)
vorher = mel.get_material_instance_texture_parameter_value(mi, "AshMask_Legs")
mel.set_material_instance_texture_parameter_value(mi, "AshMask_Legs", tex)
mel.update_material_instance(mi)
unreal.EditorAssetLibrary.save_loaded_asset(mi, only_if_is_dirty=False)
nachher = mel.get_material_instance_texture_parameter_value(mi, "AshMask_Legs")
print(f"{TAG} MI_Body_Baked AshMask_Legs: {vorher.get_name() if vorher else None} → {nachher.get_name() if nachher else None} (Maske {tex.get_editor_property('compression_settings')}), gespeichert")
if nachher is None or nachher.get_name() != "T_AshClothMask_Knee":
    raise RuntimeError(f"{TAG}: Maske nicht gesetzt")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
