# Tier-Kapitel, seit 31.10. mit Gehege: Zucht im laufenden Play. Teile: lage <Art> | futter <Art> <Menge> | tag (einen Spieltag weiter) | toete <Art> <w|m> | tor <Art> (Tor auf/zu) | feld <Art> (Zaunfeld weg) | zahl <Art> <N>
#   | locken <Stallart> <Tier> | folgt <Tier> | hinein <Stallart> <Tier>
# Aufruf: ue_remote.py "G:/Game/Tools/check_zucht.py <Teil> ..." --project Ash --timeout 40
import sys
import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
GS = unreal.GameplayStatics
pl = GS.get_player_pawn(w, 0)
teil = sys.argv[1]
alle = GS.get_all_actors_of_class(w, unreal.Actor)
ITEMS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")


def name(n):
    return next(a for a in alle if a.get_actor_label() == n)


def zu(art):
    return next(k for k in name(f"V2_Zucht_{art}").get_components_by_class(unreal.load_asset("/Game/Ash/Systems/Farming/AC_AshZucht").generated_class()) if str(k.get_editor_property("Art")) == art)


def bericht(art):
    z = zu(art)
    r = z.get_editor_property("Radien")
    print("ASH-ZT", art, "W", z.get_editor_property("Females"), "M", z.get_editor_property("Males"), "K", z.get_editor_property("Young"), "stehen", len(z.get_editor_property("SpawnF")), len(z.get_editor_property("SpawnM")), len(z.get_editor_property("SpawnK")),
          "dicht", z.get_editor_property("Geschlossen"), "Radius", round(min(r)) if r else None, round(max(r)) if r else None, "m²", round(z.get_editor_property("Gesamt")), "belegt", round(z.get_editor_property("Belegt")), "Tröge", [t.get_actor_label() for t in z.get_editor_property("Troege")],
          "gefüttert", z.get_editor_property("LastFedDay"), "Paarung", z.get_editor_property("PaarungTicks"), "Geburt", z.get_editor_property("LastBirthDay"), "aktiv", z.get_editor_property("Active"))


if teil == "tag":
    m = next(a for a in alle if "WeatherManager" in a.get_class().get_name())
    m.call_method("SkipToMorning")
    print("ASH-ZT Tag", m.get_editor_property("DayCount"))
elif teil == "locken":
    # locken <Stallart> <Tier>: Futter in die Hand, nächstes wildes Tier neben den Spieler
    z = zu(sys.argv[2])
    z.call_method("TestHand")
    hb = pl.call_method("GetHotbarContainer") if False else None
    k = unreal.load_asset(f"/Game/Ash/Characters/Animals/BP_AshAnimal_{sys.argv[3]}").generated_class()
    wolf = lambda t: [c for c in t.get_components_by_class(unreal.ActorComponent) if "AC_AshWolf" in c.get_class().get_name()][0]
    wild = [t for t in GS.get_all_actors_of_class(w, k) if wolf(t).get_editor_property("Behavior") != 3]
    print("ASH-ZT wild", len(wild))
    if wild:
        wild[0].set_actor_location(pl.get_actor_location() + unreal.Vector(600, 0, 100), False, True)
elif teil == "folgt":
    k = unreal.load_asset(f"/Game/Ash/Characters/Animals/BP_AshAnimal_{sys.argv[2]}").generated_class()
    wolf = lambda t: [c for c in t.get_components_by_class(unreal.ActorComponent) if "AC_AshWolf" in c.get_class().get_name()][0]
    for t in GS.get_all_actors_of_class(w, k):
        c = wolf(t)
        d = round((t.get_actor_location() - pl.get_actor_location()).length())
        if d < 3000:
            print("ASH-ZT", t.get_name(), "Verhalten", c.get_editor_property("Behavior"), "folgt", c.get_editor_property("Luring"), "Abstand", d)
elif teil == "hinein":
    # hinein <Stallart> <Tier>: folgendes wildes Tier in den Umriss stellen
    k = unreal.load_asset(f"/Game/Ash/Characters/Animals/BP_AshAnimal_{sys.argv[3]}").generated_class()
    wolf = lambda t: [c for c in t.get_components_by_class(unreal.ActorComponent) if "AC_AshWolf" in c.get_class().get_name()][0]
    wild = [t for t in GS.get_all_actors_of_class(w, k) if wolf(t).get_editor_property("Luring")]
    print("ASH-ZT folgende", len(wild))
    if wild:
        wild[0].set_actor_location(name(f"V2_Zucht_{sys.argv[2]}").get_actor_location() + unreal.Vector(200, 300, 150), False, True)
else:
    art = sys.argv[2]
    z = zu(art)
    if teil == "lage":
        pl.set_actor_location(name(f"V2_Zucht_{art}").get_actor_location() + unreal.Vector(-1100, 0, 200), False, False)
    if teil == "futter":
        z.call_method("TestFutter", (int(sys.argv[3]),))
    if teil == "toete":
        arr = z.get_editor_property("SpawnF" if sys.argv[3] == "w" else "SpawnM")
        for a in arr:
            a.call_method("ChangeHealth", (-100000.0, False, None))
        print("ASH-ZT getötet", len(arr))
    if teil == "tor":
        t = name(f"V2_Tor_{art}")
        t.call_method("CloseGate" if t.get_editor_property("GateIsOpened") else "OpenGate")
        print("ASH-ZT Tor offen", t.get_editor_property("GateIsOpened"))
    if teil == "zahl":
        z.call_method("TestZahl", (int(sys.argv[3]),))
    if teil == "feld":
        name(f"V2_Zaun_{art}_N1").destroy_actor()
    bericht(art)
