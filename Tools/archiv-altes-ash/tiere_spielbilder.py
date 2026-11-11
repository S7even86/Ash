# Tier-Kapitel 30.10.: Bilder aus dem laufenden Play: Spieler zur Herde, je Art ein Bild vom ersten Tier schräg von vorn über die Editor-Kamera (Simulate-Ansicht nicht nötig).
# Aufruf bei laufendem Play: ue_remote.py "G:/Game/Tools/tiere_spielbilder.py Id,Id" --project Ash --timeout 30
import builtins
import sys
import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
GS = unreal.GameplayStatics
pl = GS.get_player_pawn(w, 0)
pc = GS.get_player_controller(w, 0)
liste = sys.argv[1].split(",")
wolf = unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf").generated_class()
st = {"i": -1, "t": 0.0, "p": "n"}


def takt(dt):
    st["t"] += dt
    if st["p"] == "n":
        st["i"] += 1
        if st["i"] >= len(liste):
            unreal.unregister_slate_post_tick_callback(builtins._ash_sb)
            unreal.log_warning("ASH-SPIELBILD fertig")
            return
        ziel = [a for a in GS.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == f"V2_Herde_{liste[st['i']]}"][0].get_actor_location()
        pl.set_actor_location(ziel + unreal.Vector(0, -1400, 300), False, False)
        st["p"], st["t"] = "a", 0.0
    elif st["p"] == "a" and st["t"] > 5.0:
        k = unreal.load_asset(f"/Game/Ash/Characters/Animals/BP_AshAnimal_{liste[st['i']]}").generated_class()
        t = GS.get_all_actors_of_class(w, k)
        if t:
            o, e = t[0].get_actor_bounds(False)
            d = max(e.x, e.y, e.z, 60.0) * 3.0
            f = t[0].get_actor_forward_vector()
            pos = o + f * d + unreal.Vector(0, 0, d * 0.35)
            pc.set_view_target_with_blend(t[0]) if False else None
            pl.set_actor_location(pos + unreal.Vector(0, 0, 40), False, False)
            pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(pos, o))
        st["p"], st["t"] = "b", 0.0
    elif st["p"] == "b" and st["t"] > 1.2:
        unreal.AutomationLibrary.take_high_res_screenshot(1000, 700, f"spiel_{liste[st['i']]}.png")
        st["p"], st["t"] = "w", 0.0
    elif st["p"] == "w" and st["t"] > 0.6:
        st["p"] = "n"


builtins._ash_sb = unreal.register_slate_post_tick_callback(takt)
print("ASH-SPIELBILD gestartet", len(liste))
