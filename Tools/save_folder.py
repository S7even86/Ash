"""Nur die Actors eines Outliner-Ordners speichern (plus gelöschte Actors, deren Datei den Namensanfang enthält), wenn S7even
andere ungespeicherte Änderungen offen hat (05.10.). Aufruf: ue_remote.py "G:/Game/Tools/save_folder.py <Ordner> <Namensanfang>" --project Ash"""
import os
import sys
import unreal

folder, prefix = sys.argv[1], sys.argv[2]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
live = {a.get_package().get_name(): a for a in eas.get_all_level_actors()}
pk = []
for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
    n = p.get_name()
    a = live.get(n)
    if a is not None:
        if str(a.get_folder_path()).startswith(folder):
            pk.append(p)
    else:
        f = "G:/Game/Ash/Content" + n[len("/Game"):] + ".uasset"
        if os.path.exists(f) and prefix.encode() in open(f, "rb").read():
            pk.append(p)
print("ASH-SAVEFOLDER", folder, len(pk), "Pakete, gespeichert", unreal.EditorLoadingAndSavingUtils.save_packages(pk, True) if pk else "nichts")
