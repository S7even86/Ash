# Downloads aus dem AshLager (dort r.Substrate=True) bringen glTF-Materialien auf /InterchangeAssets/gltf/Substrate/M_GLTF mit;
# Ash läuft ohne Substrate -> diese Modelle rendern schwarz (S7even 07.10.). Hängt die Instanzen auf die normale Vorlage
# /InterchangeAssets/gltf/M_Default um (gleiche Textur-Parameter). Nach jedem neuen Lager-Download wiederholen.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/fix_gltf_substrate.py /Game/Vendor/Sketchfab /Game/Vendor/CGTrader"
import sys
import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
plain = unreal.load_asset("/InterchangeAssets/gltf/M_Default")
if not plain:
    raise RuntimeError("ASH-GLTFFIX: /InterchangeAssets/gltf/M_Default fehlt")
done = []
for root in [a for a in sys.argv[1:] if a.startswith("/Game/")]:
    for p in eal.list_assets(root, True, False):
        a = unreal.load_asset(p)
        if not isinstance(a, unreal.MaterialInstanceConstant):
            continue
        par = a.get_editor_property("parent")
        if par and "/gltf/Substrate/" in par.get_path_name():
            tex = {str(v.parameter_info.name): v.parameter_value for v in a.get_editor_property("texture_parameter_values")}
            mel.set_material_instance_parent(a, plain)
            for k, t in tex.items():   # Texturen nach dem Umhängen sicherheitshalber neu setzen
                if t:
                    mel.set_material_instance_texture_parameter_value(a, k, t)
            mel.update_material_instance(a)
            eal.save_loaded_asset(a, only_if_is_dirty=False)
            done.append(p.split(".")[-1])
print(f"ASH-GLTFFIX {len(done)} Materialien umgehängt: {done}")
