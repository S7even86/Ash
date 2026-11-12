# ed32: gezielt speichern. Aufruf: hm_ue.sh "G:/Game/Tools/ed32_save.py /Game/..." (nur die genannten Pakete)
import sys, unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
for p in sys.argv[1:]:
    print("ED32 save", p, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
