# Stufe „Wetter-Effekte“ für Ultra Dynamic Sky auf der Probekarte stellen (Kapitel 12 Aufgabe 3, 27.10.2026), zum Messen
# und für Bilder. Stufe per Datei G:/Game/Ash/Saved/uds_quality.txt: "niedrig" oder "hoch" (Standard "hoch").
# Editor offen, kein Play, L_AshTests_UDS offen. Speichert nur die Karte.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/set_uds_quality.py --timeout 60
import os
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_UDS"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-UDSQ: Play läuft – erst beenden")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w.get_path_name().startswith(MAP):
    raise RuntimeError(f"ASH-UDSQ: erst {MAP} öffnen")
_qf = "G:/Game/Ash/Saved/uds_quality.txt"
Q = open(_qf, encoding="utf-8").read().strip() if os.path.exists(_qf) else "hoch"
if os.path.exists(_qf):
    os.remove(_qf)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_class().get_name() == "Ultra_Dynamic_Sky_C":
        modes = type(a.get_editor_property("Sky Mode"))
        a.set_editor_property("Sky Mode", modes.VOLUMETRIC_CLOUDS if Q == "hoch" else getattr(modes, "2D_DYNAMIC_CLOUDS"))
        a.set_editor_property("Use Volumetric Fog", Q == "hoch")
        print("ASH-UDSQ", Q, "| Sky Mode", a.get_editor_property("Sky Mode"), "| Volumennebel", a.get_editor_property("Use Volumetric Fog"),
              "| Bodennebel", a.get_editor_property("Render Ground Fog (Fog Above Distance Fields)"))
print("ASH-UDSQ Karte gespeichert:", unreal.EditorLoadingAndSavingUtils.save_map(w, MAP))
