"""Lande-Geräusch (S7even 15.10.: „beim Landen aus dem Sprung kein Geräusch“). ESRPG spielt Lande-Töne je Untergrund
(Audio/Sounds/Footsteps/Land/<Gras|Sand|Stein|Holz|Wasser>) über BP_Notify_Footstep mit FootstepType = Land – bei Jess steckte
die Marke in der Lande-Animation. Unsere Figur landet mit den Survival-Pack-Animationen AS_*_Land_* (Bewegung/MH) ohne Marke.
Setzt je Animation zwei Marken (foot_l, foot_r) kurz nach dem Aufsetzen auf eine eigene Spur 'AshLanden' (wiederholbar).
Aufruf: ue_remote.py "G:/Game/Tools/lande_schritte.py" --project Ash   (kein Play)"""
import unreal

ANIMS = ["AS_BH_Land_In_Place_End_Seq_MH", "AS_BH_Land-To-Jog_Seq_MH", "AS_1H_Land_In_Place_Seq_MH", "AS_1H_Land-To-Jog_Seq_MH",
         "AS_2H_Land_In_Place_Seq_MH", "AS_2H_Land-To-Jog_Seq_MH"]
ZEIT = 0.04   # s nach Animationsbeginn (die Lande-Animationen beginnen mit dem Aufsetzen)
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft – erst beenden")
AL = unreal.AnimationLibrary
NOTE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/AnimNotifyes/BP_Notify_Footstep").generated_class()
ref = unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/A_Jess_Jog_F_MH")
FT = type(AL.get_animation_notify_events(ref)[0].get_editor_property("notify").get_editor_property("FootstepType"))
land = next(m for m in FT if "LAND" in m.name.upper())
for n in ANIMS:
    seq = unreal.load_asset(f"/Game/Ash/Characters/Animations/Bewegung/MH/{n}")
    if not seq:
        print("ASH-LAND fehlt", n)
        continue
    if "AshLanden" in [str(t) for t in AL.get_animation_notify_track_names(seq)]:
        AL.remove_animation_notify_events_by_track(seq, "AshLanden")
    else:
        AL.add_animation_notify_track(seq, "AshLanden")
    for fuss in ("foot_l", "foot_r"):
        ev = AL.add_animation_notify_event(seq, "AshLanden", ZEIT, NOTE)
        ev.set_editor_property("FootSocket", fuss)
        ev.set_editor_property("FootstepType", land)
    seq.modify()
    unreal.EditorAssetLibrary.save_loaded_asset(seq, only_if_is_dirty=False)
    print("ASH-LAND", n, "2 Marken", land.name)
