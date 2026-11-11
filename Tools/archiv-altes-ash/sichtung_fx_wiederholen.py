"""Treffer-Effekte auf der Vergleichskarte (Tools/sichtung_treffer_fx.py) alle 2 s neu auslösen – im Editor-Viewport
(Echtzeit an) und beim Simulieren. Läuft, bis der Editor schließt oder `sichtung_fx_wiederholen.py aus` kommt.
Aufruf: ue_remote.py "G:/Game/Tools/sichtung_fx_wiederholen.py [aus]" --project AshLager"""
import builtins
import sys
import unreal

TAKT = 2.0
alt = getattr(builtins, "_ash_fx_takt", None)
if alt:
    unreal.unregister_slate_post_tick_callback(alt)
    builtins._ash_fx_takt = None
if len(sys.argv) > 1 and sys.argv[1] == "aus":
    print("ASH-TFX Wiederholen aus")
else:
    st = {"t": 0.0}

    def takt(dt):
        st["t"] += dt
        if st["t"] < TAKT:
            return
        st["t"] = 0.0
        welten = [unreal.EditorLevelLibrary.get_editor_world()] + list(unreal.EditorLevelLibrary.get_pie_worlds(False))
        for w in welten:
            if not w or not w.get_name().endswith("L_Sichtung_6_TrefferFX"):
                continue
            for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                if not a.get_actor_label().startswith("FX_T"):
                    continue
                for c in a.get_components_by_class(unreal.FXSystemComponent):
                    c.activate(True)

    builtins._ash_fx_takt = unreal.register_slate_post_tick_callback(takt)
    print("ASH-TFX Wiederholen an (alle 2 s)")
