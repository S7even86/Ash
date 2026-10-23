"""Nach einem Headless-Umzug (rename_assets ohne Fenster legt keine Umleitungen an, Originale bleiben als Doppel liegen):
alle Assets unter /Game/Vendor/<Pack> laden und Verweise, die noch auf /Game/<Pack>/… zeigen oder leer sind, auf die
Vendor-Entsprechung setzen (Modelle: Material-Slots, Skelett, Physik-Asset; Material-Instanzen: Elternteil, Textur-Parameter;
Animationen: Skelett). Geänderte Pakete speichern. Meldet alles, was sich nicht auflösen ließ (ASH-VENDORFIX PROBLEM).
Aufruf headless (Lager zu): UnrealEditor-Cmd.exe AshLager.uproject -run=pythonscript -script="G:/Game/Tools/lager_vendor_fix.py Pack1 Pack2" -unattended -nullrhi"""
import sys
import unreal

TAG = "ASH-VENDORFIX"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.search_all_assets(True)
probleme, geaendert, geprueft = [], 0, 0


def vendor(obj, pack):
    """Vendor-Entsprechung eines Objekts, das noch am alten Ort liegt; None, wenn es die nicht gibt."""
    p = obj.get_path_name()
    alt = f"/Game/{pack}/"
    if not p.startswith(alt):
        return obj
    neu = f"/Game/Vendor/{pack}/" + p[len(alt):]
    z = unreal.load_object(None, neu)
    if z is None:
        probleme.append((p, "keine Vendor-Entsprechung"))
    return z


for pack in sys.argv[1:]:
    for p in sorted({x.split(".")[0] for x in eal.list_assets(f"/Game/Vendor/{pack}", recursive=True, include_folder=False)}):
        a = eal.load_asset(p)
        if a is None:
            probleme.append((p, "nicht ladbar"))
            continue
        geprueft += 1
        dirty = False
        if isinstance(a, (unreal.StaticMesh, unreal.SkeletalMesh)):
            mats = list(a.static_materials) if isinstance(a, unreal.StaticMesh) else list(a.materials)
            for i, m in enumerate(mats):
                mi = m.material_interface
                if mi is None:
                    probleme.append((p, f"Slot {i} leer"))
                    continue
                z = vendor(mi, pack)
                if z is not None and z is not mi:
                    if isinstance(a, unreal.StaticMesh):
                        a.set_material(i, z)
                    else:
                        m.material_interface = z
                    dirty = True
            if isinstance(a, unreal.SkeletalMesh) and dirty:
                a.set_editor_property("materials", mats)
            if isinstance(a, unreal.SkeletalMesh):
                for prop in ("skeleton", "physics_asset"):
                    o = a.get_editor_property(prop)
                    if o is not None:
                        z = vendor(o, pack)
                        if z is not None and z is not o:
                            a.set_editor_property(prop, z); dirty = True
        elif isinstance(a, unreal.MaterialInstanceConstant):
            if a.parent is not None:
                z = vendor(a.parent, pack)
                if z is not None and z is not a.parent:
                    mel.set_material_instance_parent(a, z); dirty = True
            for tp in a.texture_parameter_values:
                t = tp.parameter_value
                if t is None:
                    probleme.append((p, f"Textur {tp.parameter_info.name} leer"))
                    continue
                z = vendor(t, pack)
                if z is not None and z is not t:
                    mel.set_material_instance_texture_parameter_value(a, str(tp.parameter_info.name), z); dirty = True
            if dirty:
                mel.update_material_instance(a)
        elif isinstance(a, (unreal.AnimSequenceBase, unreal.BlendSpace, unreal.AnimMontage)):
            s = a.get_editor_property("skeleton")
            if s is not None:
                z = vendor(s, pack)
                if z is not None and z is not s:
                    a.set_editor_property("skeleton", z); dirty = True
        if dirty:
            if eal.save_loaded_asset(a, only_if_is_dirty=False):
                geaendert += 1
            else:
                probleme.append((p, "nicht gespeichert"))
unreal.log_warning(f"{TAG} geprüft={geprueft} geändert={geaendert} Probleme={len(probleme)}")
for q in probleme[:40]:
    unreal.log_warning(f"{TAG} PROBLEM {q}")
unreal.log_warning(f"{TAG} {'OK' if not probleme else 'FEHLER'}")
