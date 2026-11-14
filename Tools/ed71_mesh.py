import unreal
o=""
for p in ARGS:
    m=unreal.load_asset(p)
    o+="%s mats %s\n"%(p,[(str(s.material_slot_name), s.material_interface.get_path_name() if s.material_interface else None) for s in m.get_editor_property("materials")])
    o+=" skeleton %s\n"%m.get_editor_property("skeleton").get_path_name()
    o+=" refs: %s\n"%unreal.EditorAssetLibrary.find_package_referencers_for_asset(p, False)
open(OUT,"w",encoding="utf-8").write(o)
