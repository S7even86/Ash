import unreal
for p in ("/Game/Ash/Core/Components/BPC_PlayerComponent.BPC_PlayerComponent:EventGraph.K2Node_CustomEvent_7", "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent.BPC_PlayerInventoryComponent:EventGraph.K2Node_CustomEvent_34"):
    unreal.load_asset(p.split(".")[0])
    n = unreal.find_object(None, p)
    print("PROBE evname", p.split(":")[0].split("/")[-1], [x for x in dir(n) if "name" in x.lower() and not x.startswith("_")])
