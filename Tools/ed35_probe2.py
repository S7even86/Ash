import unreal
TAG="ED35-P2"
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
try:
    for v in b.get_editor_property("new_variables"):
        n=str(v.get_editor_property("var_name"))
        if "Code" in n: print(TAG, n, v.get_editor_property("replication_condition"), v.get_editor_property("property_flags"))
except Exception as e: print(TAG,"err",e)
