import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("ED31N load", les.load_level("/Game/Ash/World/Maps/L_AshTests"))
print("ED31N map", les.get_current_level().get_outermost().get_name())
