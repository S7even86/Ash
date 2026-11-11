import unreal
for p in ["/Game/Ash/Core/Components/BPC_PlayerInventoryComponent","/Game/Ash/Core/Components/BPC_PlayerComponent"]:
    print("PROBE load", p, unreal.load_asset(p))
