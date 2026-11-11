"""Brushify-Sonde Teil 2 (nur lesend): Tal-Material, Wind- und Wetter-MPCs, Gras-Overrides der Fantasy-Karte.
Aufruf: ue_remote.py "G:/Game/Tools/probe_brushify2.py" --project Ash"""
import unreal

TAG = "ASH-BRUSH2"
mel = unreal.MaterialEditingLibrary
reg = unreal.AssetRegistryHelpers.get_asset_registry()

mi = unreal.load_asset("/Game/Vendor/Brushify/Maps/Fantasy/MaterialOverrides/MI_Landscape_2041")
print(f"{TAG} Tal-MI parent={mi.get_editor_property('parent').get_path_name()}")
for n in mel.get_static_switch_parameter_names(mi):
    print(f"{TAG}   switch {n} = {mel.get_material_instance_static_switch_parameter_value(mi, n)}")
for n in mel.get_scalar_parameter_names(mi):
    print(f"{TAG}   scalar {n} = {round(mel.get_material_instance_scalar_parameter_value(mi, n), 3)}")
for path in ["/Game/Vendor/Brushify/Materials/Wind/MPC_Wind",
             "/Game/Vendor/DynamicVolumetricSky/Materials/MaterialFunctions/MPC_SnowandRain",
             "/Game/Vendor/Brushify/Materials/Landscape/Collections/PlayerPosition"]:
    mpc = unreal.load_asset(path)
    s = [(str(p.get_editor_property("parameter_name")), round(p.get_editor_property("default_value"), 3))
         for p in mpc.get_editor_property("scalar_parameters")]
    v = [str(p.get_editor_property("parameter_name")) for p in mpc.get_editor_property("vector_parameters")]
    print(f"{TAG} {path.split('/')[-1]} scalars={s} vectors={v}")
for a in reg.get_assets_by_path("/Game/Vendor/Brushify/Maps/Fantasy", recursive=True):
    print(f"{TAG} Fantasy-Asset {a.asset_class_path.asset_name} {a.package_name}")
# Wer schreibt MPC_SnowandRain / MPC_Wind? Referenzen aus Ash-Blueprints
for path in ["/Game/Vendor/DynamicVolumetricSky/Materials/MaterialFunctions/MPC_SnowandRain", "/Game/Vendor/Brushify/Materials/Wind/MPC_Wind"]:
    refs = reg.get_referencers(path.rsplit('.', 1)[0], unreal.AssetRegistryDependencyOptions())
    print(f"{TAG} Referenzen auf {path.split('/')[-1]}: {sorted(str(r) for r in refs)[:40]}")
