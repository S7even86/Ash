# Spike B: im laufenden Spiel (PIE) DL_SpikeCorrupted prüfen und – wenn Tools/spike_b_activate.flag existiert –
# per Konsolenbefehl auf Activated schalten. Ausgabe: Anzahl der Würfel im Spiel (sichtbar nur, wenn die Ebene aktiv ist).
import os
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if not world:
    raise RuntimeError("Ash: kein laufendes Spiel (PIE)")


def cubes():
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor)
            if a.get_actor_label().startswith("Ash_Spike_Corrupted_")]


def state():
    sub = next((s for s in unreal.ObjectIterator(unreal.DataLayerSubsystem) if s.get_world() == world), None)
    inst = next((i for i in unreal.ObjectIterator(unreal.DataLayerInstance)
                 if i.get_world() == world and "DL_SpikeCorrupted" in str(i.get_editor_property("data_layer_asset"))), None)
    if not sub or not inst:
        return f"unbekannt (sub={bool(sub)}, inst={bool(inst)})"
    return sub.get_data_layer_instance_runtime_state(unreal.load_asset("/Game/Ash/Spike/DL_SpikeCorrupted"))


print("ASH-SPB vorher: Zustand", state(), "| Würfel im Spiel:", len(cubes()))
if os.path.exists(os.path.join(os.path.dirname(__file__), "spike_b_activate.flag")):
    unreal.SystemLibrary.execute_console_command(world, "wp.Runtime.SetDataLayerRuntimeState Activated DL_SpikeCorrupted")
    print("ASH-SPB Befehl gesendet: Activated")
