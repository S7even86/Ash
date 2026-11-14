import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
K="/Game/Ash/Characters/Player/Kleidung/"
mi=unreal.load_asset(K+"MI_AshBruche_Leinen"); src=unreal.load_asset(K+"MI_AshUnderwear_Short")
M=unreal.MaterialEditingLibrary
M.clear_all_material_instance_parameters(mi)
M.set_material_instance_parent(mi, src)
c=unreal.LinearColor(0.80,0.76,0.68,1.0)
for n in ["diffuse_color_1","diffuse_color_2","B_diffuse_color_1","C_color"]:
    M.set_material_instance_vector_parameter_value(mi, n, c)
M.update_material_instance(mi)
print("parent", mi.get_editor_property("parent").get_path_name())
print("save", unreal.EditorAssetLibrary.save_loaded_asset(mi, False))
