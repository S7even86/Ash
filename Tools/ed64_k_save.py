# ed64: Status aller geaenderten Blueprints pruefen; speichern nur wenn --speichern (ARGS enthaelt "save").
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
L = ["/Game/Ash/Core/Save/BFL_AshSicher", "/Game/Ash/UI/Menus/BFL_AshMenuDaten", "/Game/Ash/UI/Menus/WBP_AshSaveWindow", "/Game/Ash/UI/Menus/WBP_AshWorlds",
     "/Game/Ash/UI/Menus/WBP_AshCharacters", "/Game/Ash/UI/Menus/WBP_AshMenuItem", "/Game/Ash/UI/Menus/WBP_AshPauseMenu", "/Game/Ash/UI/Menus/WBP_AshMainMenu",
     "/Game/Ash/UI/Menus/WBP_AshLager", "/Game/Ash/UI/Menus/WBP_AshNewWorld", "/Game/Ash/UI/Lobby/WBP_AshCharacterPick", "/Game/Ash/UI/Menus/WBP_AshSaveRow",
     "/Game/Ash/UI/Menus/WBP_AshCoop", "/Game/Ash/UI/Menus/WBP_AshWorldRow", "/Game/Ash/Core/Components/BPC_AshCharakterServer"]
SPEICHERN = ARGS == ["save"]
for p in L:
    bp = unreal.load_asset(p)
    _, n0 = bt_dsl.compile_errors(bp.get_name())
    BT.compile_blueprint(bp)
    f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
    st = bp.get_editor_property("status") if hasattr(bp, "get_editor_property") else "?"
    print(p.rsplit("/", 1)[1], st, "Fehler:", len(f), f[:1])
    if SPEICHERN and not f:
        print("  gespeichert:", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
if SPEICHERN:
    dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
    print("DT_ItemData gespeichert:", unreal.EditorAssetLibrary.save_loaded_asset(dt, False))
