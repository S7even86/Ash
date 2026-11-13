import unreal, sys
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("ED56-MAP aktuell", les.get_current_level().get_outermost().get_name() if les.get_current_level() else None)
if len(sys.argv) > 1: print("ED56-MAP laden", les.load_level(sys.argv[1]))
