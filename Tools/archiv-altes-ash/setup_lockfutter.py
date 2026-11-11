# Tier-Kapitel 31.10.: Lockfutter je Zuchttier (AC_AshWolf.LureFood); Tier folgt, wenn ein Spieler es in der Hand hält (add_wolf.mjs gehege, LureTick). Umkreis 15 m als Vorgabe.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_lockfutter.py" --project Ash --timeout 120   (kein Play)
import unreal

sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
FUTTER = {"Component_Corn": ("Huhn", "Hahn", "Kueken"), "Component_Beet": ("Schwein", "Eber", "Ferkel"),
          "Ash_Straw": ("Kuh", "Stier", "Kalb", "Schaf", "Widder", "Lamm", "Ziege", "Ziegenbock", "Zicklein")}

for f, tiere in FUTTER.items():
    for t in tiere:
        bp = unreal.load_asset(f"/Game/Ash/Characters/Animals/BP_AshAnimal_{t}")
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        k = None
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), bp)
            if o is not None and "AC_AshWolf" in o.get_class().get_name():
                k = o
        k.set_editor_property("LureFood", f)
        k.set_editor_property("LureRadius", 1500.0)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        print("ASH-LOCK", t, f, unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
