import sys, unreal
for p in sys.argv[1:]:
    b = unreal.load_asset(p)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    print("ED56-ST", p.split("/")[-1], b.get_editor_property("status") if hasattr(b, "get_editor_property") else "?")
