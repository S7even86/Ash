import unreal
for p in ARGS:
    bp=unreal.load_asset(p); print(p, bp.get_editor_property("parent_class") if hasattr(bp,"parent_class") else bp.generated_class().get_super_class() if hasattr(bp.generated_class(),"get_super_class") else "?")
