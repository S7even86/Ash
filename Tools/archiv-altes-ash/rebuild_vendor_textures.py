# Texturen eines Vendor-Ordners neu aufbereiten: Downloads, die im Lager headless (-nullrhi) importiert wurden, bringen keine
# gebauten Texturdaten mit – der Editor zeigt dann ein graues Schachbrett statt der Grundfarbe (07.10.: Bett Bed Low in Ash).
# lod_bias hin und zurück erzwingt den Neubau; gespeichert werden nur diese Texturen.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/rebuild_vendor_textures.py /Game/Vendor/Sketchfab /Game/Vendor/CGTrader"
import sys
import unreal

eal = unreal.EditorAssetLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-TEXREBUILD: Play läuft")
n = 0
for root in [a for a in sys.argv[1:] if a.startswith("/Game/")]:
    for p in eal.list_assets(root, True, False):
        t = unreal.load_asset(p)
        if isinstance(t, unreal.Texture2D):
            lb = t.get_editor_property("lod_bias")
            t.set_editor_property("lod_bias", lb + 1)
            t.set_editor_property("lod_bias", lb)
            eal.save_loaded_asset(t, only_if_is_dirty=False)
            n += 1
print(f"ASH-TEXREBUILD {n} Texturen neu gebaut")
