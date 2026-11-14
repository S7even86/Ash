import unreal
d=[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
d+=["MAP:"+p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
open(OUT,"w").write("\n".join(d))
