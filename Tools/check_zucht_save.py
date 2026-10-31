# Tier-Kapitel 30.10.: Speichern der Zucht im laufenden Play über denselben Weg wie das Spiel (BP_GameInstance.SaveLevelData/LoadLevelData, Muster check_valley_save.py).
# Teile: speichern | laden | lage <Art>. Der Speicherstand liegt nur im Speicher (nichts auf der Platte).
# Aufruf: ue_remote.py "G:/Game/Tools/check_zucht_save.py <Teil> [Art]" --project Ash --timeout 60
import builtins
import sys
import unreal

GS = unreal.GameplayStatics
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
teil = sys.argv[1]
if teil == "speichern":
    s = GS.create_save_game_object(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/SaveSystem/BP_SaveGame_Session").generated_class()) if False else None
    src = open("G:/Game/Tools/check_valley_save.py", encoding="utf-8").read()
    z = [l for l in src.splitlines() if l.startswith("SESSION")]
    print("ASH-ZS Quelle", z[:1])
    exec(z[0], globals())
    s = GS.create_save_game_object(SESSION)
    print("ASH-ZS gespeichert", GS.get_game_instance(w).call_method("SaveLevelData", (s,)))
    builtins._ash_zs = s
elif teil == "laden":
    s = builtins._ash_zs
    found, data = s.call_method("GetLevelData", (s.get_editor_property("CurrentLevel"),))
    print("ASH-ZS Daten", found)
    GS.get_game_instance(w).call_method("LoadLevelData", (s, data))
    pc = GS.get_player_controller(w, 0)
    if pc and not pc.get_controlled_pawn():
        fig = GS.get_all_actors_of_class(w, unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class())
        if fig:
            pc.possess(fig[0])
    print("ASH-ZS geladen")
else:
    art = sys.argv[2]
    n = GS.get_all_actors_of_class(w, unreal.load_asset("/Game/Ash/Systems/Farming/BP_AshStall").generated_class())   # nach dem Laden tragen die Ställe keine Kartennamen mehr
    print("ASH-ZS Tröge", len(n))
    for a in n:
        z = next(k for k in a.get_components_by_class(unreal.load_asset("/Game/Ash/Systems/Farming/AC_AshZucht").generated_class()) if str(k.get_editor_property("Art")) == art)
        print("ASH-ZS", art, "W", z.get_editor_property("Females"), "M", z.get_editor_property("Males"), "K", z.get_editor_property("Young"), "stehen", len(z.get_editor_property("SpawnF")), len(z.get_editor_property("SpawnM")), len(z.get_editor_property("SpawnK")), "Fed", z.get_editor_property("LastFedDay"), "Geburt", z.get_editor_property("LastBirthDay"), "Wachsen", z.get_editor_property("NextGrowDay"))
    k = unreal.load_asset("/Game/Ash/Characters/Animals/BP_AshAnimal_Huhn").generated_class() if art == "Huhn" else None
    if k:
        print("ASH-ZS Hühner in der Welt", len(GS.get_all_actors_of_class(w, k)))
