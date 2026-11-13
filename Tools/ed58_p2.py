import sys; sys.path.insert(0,"G:/Game/Tools")
import ed57_lib as L
print(L.editor("""import unreal
n=0
for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
    p.set_dirty_flag(False); n+=1
print('entdirtet', n, len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()), len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
"""))
