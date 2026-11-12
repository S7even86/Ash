# ed28 A13 (12.11.): FigurSpeichern ohne vorhandenen Spielstand. Der Aufrufer (ed28_speichern.sh) hat den Spielstaende-Ordner beiseite gestellt (leer).
# Einzelspieler-Play auf L_AshTests, FigurSpeichern der lokalen Figur aufrufen, Dateien im Ordner vorher/nachher listen.
import json
import os
import unreal

TAG = "ED28-SPEICHERN"
SG = "H:/ASH/Saved/SaveGames"
MAP = "/Game/Ash/World/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
_cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
_dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if _dirty and not (_cur == MAP and all(MAP in d for d in _dirty)):
    raise RuntimeError(f"{TAG}: Karte ungespeichert {_dirty}")
if _cur != MAP:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur"))
TPC = unreal.load_class(None, "/Game/Ash/Core/ThirdPersonCharacter.ThirdPersonCharacter_C")
ACF = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur").generated_class()
st = {"t": 0.0, "phase": 0}


def dateien():
    return sorted(os.listdir(SG)) if os.path.isdir(SG) else None


def tick(dt):
    try:
        st["t"] += dt
        if st["phase"] == 0:
            ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False) if x.get_name().startswith("L_Ash")]
            if not ws:
                if st["t"] > 90:
                    raise RuntimeError("kein Play nach 90 s")
                return
            ps = [p for p in unreal.GameplayStatics.get_all_actors_of_class(ws[0], TPC) if p.is_locally_controlled()]
            if not ps or st["t"] < 8:
                return
            st["ac"] = ps[0].get_component_by_class(ACF)
            print(f"{TAG} vorher: Dateien={dateien()}")
            st["ac"].call_method("FigurSpeichern")
            st["phase"], st["t"] = 1, 0.0
        elif st["phase"] == 1 and st["t"] > 3:
            d = dateien()
            print(f"{TAG} nachher: Dateien={d}")
            neu = [x for x in (d or []) if "ustomization" in x]
            print(f"{TAG} " + ("PASSED SAVE_Customization angelegt: " + ",".join(neu) if neu else "FAILED keine Customization-Datei angelegt"))
            st["phase"] = 2
            les.editor_request_end_play()
        elif st["phase"] == 2 and not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} Play beendet")
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: {e.__class__.__name__}: {e}")
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


h = unreal.register_slate_post_tick_callback(tick)
ps_ = unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
ps_.set_editor_property("PlayNumberOfClients", 1)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 0}}))
print(f"{TAG} StartPIE: {str(r.error) or 'ok'}")
print(f"{TAG} gestartet")
