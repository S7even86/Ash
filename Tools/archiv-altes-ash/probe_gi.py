# Messsonde (nur lesen): Lade-Zustand der GameInstance während Play (für „Tastatur tot nach Laden“).
import unreal
TAG = "ASH-GI"
for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
    gi = unreal.GameplayStatics.get_game_instance(w)
    out = {}
    for k in ("Loading", "Loaded", "IsGameStarted", "GameStarted", "LoadingScreen", "IsLoading", "IsMultiplayer", "Multiplayer"):
        try:
            v = gi.get_editor_property(k)
            out[k] = v.get_name() if hasattr(v, "get_name") else v
        except Exception:
            pass
    print(f"{TAG} {w.get_name()} {gi.get_class().get_name()} {out}")
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    if pc:
        keys = {}
        for k in ("W", "A", "S", "D", "SpaceBar"):
            key = unreal.Key()
            key.import_text(k)
            keys[k] = pc.is_input_key_down(key)
        pawn = pc.get_controlled_pawn()
        v = pawn.get_velocity() if pawn else None
        keys["Tempo"] = round(v.length(), 1) if v else None
        print(f"{TAG}   gedrückt {keys}")
