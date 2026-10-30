# Tier-Kapitel 30.10.: Zucht im laufenden Play. Teile: lage <Art> | futter <Art> <Menge> | tag (einen Spieltag weiter) | toete <Art> <w|m> (Elternteil töten).
# Aufruf: ue_remote.py "G:/Game/Tools/check_zucht.py <Teil> ..." --project Ash --timeout 40
import sys
import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
GS = unreal.GameplayStatics
pl = GS.get_player_pawn(w, 0)
teil = sys.argv[1]
alle = GS.get_all_actors_of_class(w, unreal.Actor)


def stelle(art):
    return next(a for a in alle if a.get_actor_label() == f"V2_Zucht_{art}")


def zu(art):
    return stelle(art).get_components_by_class(unreal.load_asset("/Game/Ash/Systems/Farming/AC_AshZucht").generated_class())[0]


if teil == "tag":
    m = next(a for a in alle if "WeatherManager" in a.get_class().get_name())
    m.call_method("SkipToMorning")
    print("ASH-ZT Tag", m.get_editor_property("DayCount"))
else:
    art = sys.argv[2]
    z = zu(art)
    if teil == "lage":
        pl.set_actor_location(stelle(art).get_actor_location() + unreal.Vector(-800, 0, 200), False, False)
    if teil == "futter":
        z.call_method("TestFutter", (int(sys.argv[3]),))
    if teil == "toete":
        arr = z.get_editor_property("SpawnF" if sys.argv[3] == "w" else "SpawnM")
        for a in arr:
            a.call_method("ChangeHealth", (-100000.0, False, None))
        print("ASH-ZT getötet", len(arr))
    print("ASH-ZT", art, "W", z.get_editor_property("Females"), "M", z.get_editor_property("Males"), "K", z.get_editor_property("Young"), "stehen", len(z.get_editor_property("SpawnF")), len(z.get_editor_property("SpawnM")), len(z.get_editor_property("SpawnK")), "gefüttert Tag", z.get_editor_property("LastFedDay"), "aktiv", z.get_editor_property("Active"), "Geburt", z.get_editor_property("LastBirthDay"), "Wachsen", z.get_editor_property("NextGrowDay"), "Max", z.get_editor_property("MaxAnimals"), "Abst", z.get_editor_property("BreedDays"))
