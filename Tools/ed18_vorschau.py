# ed18 (12.11.): BP_CharacterView (Inventar-Vorschau) – die Aufnahme schnitt den Scheitel ab, das Haar lag außerhalb des Bilds (Kopf flach oben, Fuß 10 cm Luft).
# Kamera 6,5 cm höher, Sichtfeld 20 -> 20,5 Grad: Scheitel samt Haar im Bild, Füße bleiben drin.
# Aufruf: Tools/hm_ue.sh "G:/Game/Tools/ed18_vorschau.py bauen|speichern"   (speichern = nur BP_CharacterView)
import sys
import unreal

TAG = "ED18-VORSCHAU"
MODUS = sys.argv[1] if len(sys.argv) > 1 else "bauen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
PFAD = "/Game/Ash/Core/Others/BP_CharacterView"
bp = unreal.load_asset(PFAD)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
if MODUS == "bauen":
    ziele = [lib.get_object(lib.get_data(h)) for h in sds.k2_gather_subobject_data_for_blueprint(bp)]
    cap = next(o for o in ziele if isinstance(o, unreal.SceneCaptureComponent2D))
    ort = cap.get_editor_property("relative_location")
    print(TAG, "vorher", ort, cap.get_editor_property("fov_angle"))
    if abs(ort.z - 17.756180) < 0.01:   # nur einmal anwenden
        cap.set_editor_property("relative_location", unreal.Vector(ort.x, ort.y, ort.z + 6.5))
        cap.set_editor_property("fov_angle", 20.5)
    print(TAG, "nachher", cap.get_editor_property("relative_location"), cap.get_editor_property("fov_angle"))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
elif MODUS == "speichern":
    print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_asset(PFAD, only_if_is_dirty=False))
