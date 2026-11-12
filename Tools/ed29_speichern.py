# ed29 (12.11.): speichert genau die drei umgebauten Pakete (BPC_LobbyComponent, BP_LobbyPod, WBP_AshCharacterPick); nichts anderes, kein Save All.
import unreal
TAG = "ED29"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
PFADE = ["/Game/Ash/Core/Components/BPC_LobbyComponent", "/Game/Ash/Core/BP_LobbyPod", "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"]
for p in PFADE:
    b = unreal.load_asset(p)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    assert "UP_TO_DATE" in str(b.get_editor_property("status")), (p, b.get_editor_property("status"))
    print(TAG, "gespeichert" if unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False) else "FEHLER", p)
print(TAG, "weiter schmutzig:", sorted(str(x).split("'")[1] for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
