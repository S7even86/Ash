"""Pruefung 'beitritt' (Aufgabe 4): zwei Spieler im Editor-Play. Vorher: SaveGames beiseite, mk_chars.py (+ SAVE_LocalData mit AshCurrentCharacter=TESTH)."""
import unreal, time
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
gicls = unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C")
cdo = unreal.get_default_object(gicls)
def items(ps_):
    return sum(1 for it in ps_.get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None", ""))
def takt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 30.0:
        for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
            gm = unreal.GameplayStatics.get_game_mode(w)
            print("PROBE world", w.get_name(), "gm", gm.get_class().get_name() if gm else None, "pcs", len(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerController)))
            for pc in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerController):
                try:
                    inv = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent.BPC_PlayerInventoryComponent_C"))
                    print("PROBE live", w.get_name(), pc.get_name(), [(str(i.get_editor_property("ID")), i.get_editor_property("Amount")) for i in inv.get_editor_property("Inventory") if str(i.get_editor_property("ID")) not in ("None", "")])
                except Exception as e:
                    print("PROBE live fehler", e)
            if gm and gm.get_class().get_name() == "SurvivalGamemode_C":
                s = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
                print("PROBE uid", {str(k): str(v) for k, v in s.get_editor_property("AshUidZuChar").items()})
                print("PROBE geparkt", [str(x) for x in s.get_editor_property("AshGeparktIds")])
                print("PROBE players", {str(k): items(v) for k, v in s.get_editor_property("Players Save").items()})
        st["i"] = 1; st["t1"] = st["t"]
    elif st["i"] == 1:
        les.editor_request_end_play(); st["i"] = 2
    elif st["i"] == 2 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
import sys; sys.path.insert(0, "G:/Game/Tools/speicher_umbau"); import karten_sperre; karten_sperre.lade(les, "/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
