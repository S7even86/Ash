"""Verweisende neu speichern, damit sie die neuen Pfade statt der Umleitungen in /Game/Dreamrise_UMSE tragen. Im Editor H:/ASH, kein Play.
Eine Karte je Aufruf (Speicher). Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/m0_neu_speichern.py <Paket> [...]" --timeout 600"""
import sys, unreal
TAG = "ASH-M0SAVE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
for p in sys.argv[1:]:
    if "/Maps/" in p:
        w = unreal.EditorLoadingAndSavingUtils.load_map(p)
        print(TAG, p, "gespeichert", unreal.EditorLoadingAndSavingUtils.save_map(w, p))
    else:
        a = unreal.EditorAssetLibrary.load_asset(p)
        print(TAG, p, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(a, only_if_is_dirty=False))
