import unreal
print("ED44 save", unreal.EditorAssetLibrary.save_asset("/Game/Ash/Core/ThirdPersonCharacter", only_if_is_dirty=False))
