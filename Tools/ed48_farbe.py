import unreal
bp = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
cdo = unreal.get_default_object(bp.generated_class())
z = [str(x) for x in cdo.get_editor_property("FarbenZeile")]
i = z.index("Haarfarbe_Rot")
p = list(cdo.get_editor_property("FarbenP2"))
print("ED48 vorher", i, p[i])
p[i] = 0.6
cdo.set_editor_property("FarbenP2", p)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print("ED48 nachher", list(unreal.get_default_object(bp.generated_class()).get_editor_property("FarbenP2"))[i])
