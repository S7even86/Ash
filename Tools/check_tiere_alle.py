# Tier-Kapitel 30.10.: Durchlauf im laufenden Play, je Tierart ein Halt: Spieler zur Herde, nach 5 s Lage lesen (erschienen, Animations-Blueprint, Ziel bei Angreifern),
# ein Tier töten, nach Todes-Animation Kadaver mit Beute zählen. Ergebnis im Log (ASH-TIERTEST) und in Saved/tiere_test.json.
# Aufruf bei laufendem Play: ue_remote.py "G:/Game/Tools/check_tiere_alle.py [Id,Id]" --project Ash --timeout 30
import builtins
import json
import sys
import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
if not w:
    raise RuntimeError("kein Play")
GS = unreal.GameplayStatics
pl = GS.get_player_pawn(w, 0)
punkte = {a.get_actor_label()[8:-2]: a.get_actor_location() for a in GS.get_all_actors_of_class(w, unreal.TargetPoint) if a.get_actor_label().startswith("V2_tier_")}
if len(sys.argv) > 1:
    punkte = {k: v for k, v in punkte.items() if k in sys.argv[1].split(",")}
liste = sorted(punkte)
erg = {}
st = {"i": -1, "t": 0.0, "phase": "weiter", "tier": None}
SCHRITT = (5.0, 0.5)


def klasse(tid):
    return unreal.load_asset(f"/Game/Ash/Characters/Animals/BP_AshAnimal_{tid}").generated_class()


def carc(tid):
    return unreal.load_asset(f"/Game/Ash/Items/Animals/BP_AshCarcass_{tid}").generated_class()


def takt(dt):
    st["t"] += dt
    if not ues.get_game_world():
        unreal.unregister_slate_post_tick_callback(builtins._ash_tiertest)
        return
    if st["phase"] == "weiter":
        st["i"] += 1
        if st["i"] >= len(liste):
            unreal.unregister_slate_post_tick_callback(builtins._ash_tiertest)
            json.dump(erg, open("G:/Game/Ash/Saved/tiere_test.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            unreal.log_warning(f"ASH-TIERTEST FERTIG {len(erg)}")
            return
        pl.set_actor_location(punkte[liste[st["i"]]], False, True)
        pl.call_method("ChangeHealth", (100000.0, False, None))
        st["phase"], st["t"] = "lesen", 0.0
    elif st["phase"] == "lesen" and st["t"] > 6.0:
        tid = liste[st["i"]]
        tiere = GS.get_all_actors_of_class(w, klasse(tid))
        e = {"zahl": len(tiere)}
        if tiere:
            a = tiere[0]
            m = a.get_editor_property("Mesh") if False else a.get_components_by_class(unreal.SkeletalMeshComponent)[0]
            inst = m.get_anim_instance()
            e["abp"] = inst.get_class().get_name() if inst else None
            e["bewegt"] = max(round(x.get_velocity().length()) for x in tiere)
            e["flieht"] = any(x.get_editor_property("AshWolf").get_editor_property("Fleeing") for x in tiere)
            e["ziel"] = [x.get_editor_property("TargetActor").get_name() if x.get_editor_property("TargetActor") else None for x in tiere][:2]
            e["biss"] = max(x.get_editor_property("AshBiteStart") for x in tiere)
            e["hp"] = a.get_editor_property("AshAttributesRow").row_name.__str__()
            e["delay"] = a.get_editor_property("AshWolf").get_editor_property("CarcassDelay")
            a.call_method("ChangeHealth", (-100000.0, False, None))
            st["warte"] = e["delay"] + 1.0
        else:
            st["warte"] = 0.0
        erg[tid] = e
        st["phase"], st["t"] = "kadaver", 0.0
    elif st["phase"] == "kadaver" and st["t"] > st.get("warte", 0.0):
        tid = liste[st["i"]]
        k = GS.get_all_actors_of_class(w, carc(tid))
        erg[tid]["kadaver"] = len(k)
        if k:
            erg[tid]["kbeute"] = str(k[0].get_editor_property("InitialLootHandle").row_name)
        unreal.log_warning(f"ASH-TIERTEST {tid} {erg[tid]}")
        st["phase"], st["t"] = "weiter", 0.0


alt = getattr(builtins, "_ash_tiertest", None)
if alt:
    unreal.unregister_slate_post_tick_callback(alt)
builtins._ash_tiertest = unreal.register_slate_post_tick_callback(takt)
print("ASH-TIERTEST gestartet", len(liste))
