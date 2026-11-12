import unreal
unreal.load_asset("/Game/Ash/UI/W_ArmorPanel")
w=unreal.find_object(None,"/Game/Ash/UI/W_ArmorPanel.W_ArmorPanel:WidgetTree.SizeBox_1")
w.set_width_override(350.0); w.set_height_override(700.0)
bp=unreal.load_asset("/Game/Ash/UI/W_ArmorPanel")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("ED17 saved",unreal.EditorAssetLibrary.save_asset("/Game/Ash/UI/W_ArmorPanel",only_if_is_dirty=False))
