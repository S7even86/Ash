# Tier-Kapitel 30.10.: Prüfung in kleinen Stücken. Teile: start (Play an), <Id,Id> (Spieler zur Herde, Lage ausgeben), stand (nur Lage), stop (Play aus).
# Aufruf: ue_remote.py "G:/Game/Tools/check_tiere.py <Teil>" --project Ash --timeout 60
import sys
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
teil = sys.argv[1] if len(sys.argv) > 1 else "stand"
gs = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def welt():
    return unreal.EditorLevelLibrary.get_game_world() if hasattr(unreal.EditorLevelLibrary, "get_game_world") else ues.get_game_world()


if teil == "start":
    les.editor_play_simulate() if False else les.editor_request_begin_play()
    print("ASH-CHECK Play angefordert")
elif teil == "stop":
    les.editor_request_end_play()
    print("ASH-CHECK Play beendet")
else:
    w = ues.get_game_world()
    if not w:
        print("ASH-CHECK kein Play")
    else:
        pl = unreal.GameplayStatics.get_player_pawn(w, 0)
        if teil != "stand":
            for tid in teil.split(","):
                h = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == f"V2_tier_{tid}_P"] if False else []
            ziel = None
            for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint):
                if a.get_actor_label() == f"V2_tier_{teil.split(',')[0]}_P":
                    ziel = a.get_actor_location()
            print("ASH-CHECK Ziel", ziel)
            if ziel:
                pl.set_actor_location(ziel, False, True)
        wolf = unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf").generated_class()
        pp = pl.get_actor_location()
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, wolf):
            p = a.get_actor_location()
            ac = a.get_editor_property("AshWolf")
            print("ASH-CHECK", a.get_class().get_name().replace("BP_AshAnimal_", ""), "d", round((p - pp).length() / 100, 1), "v", round(a.get_velocity().length()), "hp", a.call_method("GetHealth") if False else "",
                  "flieht", ac.get_editor_property("Fleeing"), "ai", a.get_editor_property("IsEnabledAI") if False else "", "ziel", a.get_editor_property("TargetActor").get_name() if a.get_editor_property("TargetActor") else None)
