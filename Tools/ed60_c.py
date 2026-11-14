import unreal
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
unreal.BlueprintEditorLibrary.compile_blueprint(bp); print("status", bp.get_editor_property("status"))
