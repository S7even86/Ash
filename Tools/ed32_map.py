import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("ED32 map", les.get_current_level().get_outermost().get_name(), "play", les.is_in_play_in_editor(), "dirtymaps", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
