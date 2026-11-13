import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L
print(L.editor("""import unreal
print([str(p.get_name()) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
print([str(p.get_name()) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
"""))
