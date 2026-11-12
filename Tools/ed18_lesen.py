import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
print("ED18 play", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
b=unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
if b is None:
    for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path("/Game/Ash",recursive=True):
        if str(a.asset_name)=="AC_AshFigur": print("ED18 pfad",a.package_name)
else:
    gs=bt_dsl.graphs(b)
    print("ED18 graphs",list(gs.keys()))
    for n in sys.argv[1:] or ("TeilZeileVon","FindeTeilIndex","AnzahlVon","FindeBindungIndex"):
        if n in gs: print("ED18 ==",n); print(BT.read_graph_dsl(gs[n]))
