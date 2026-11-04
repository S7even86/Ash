"""U3a Aufgabe a5: Startausrüstung wie in Ash (DT_StartingEquipment Zeile Ash_Start: eine Fackel in der Schnellleiste).
Setzt „Starting Items“ am Inventar des Controllers (Vorlage im BP_PlayerController) und in der Klasse BPC_PlayerInventoryComponent.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_start.py" --timeout 60"""
import re, unreal
TAG = "ASH-U3START"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
START = [("Ash_Torch", 1)]
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); sdl = unreal.SubobjectDataBlueprintFunctionLibrary

def neue_liste(alt):
    out = []
    for i, n in START:
        e = alt[0]
        t = re.sub(r'(ID_\d+_[0-9A-F]+=)"[^"]*"', rf'\1"{i}"', e.export_text())
        t = re.sub(r"(Amount_\d+_[0-9A-F]+=)\d+", rf"\g<1>{n}", t)
        assert e.import_text(t); out.append(e)
    return out

bpc = unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerInventoryComponent")
cdo = unreal.get_default_object(bpc.generated_class())
cdo.set_editor_property("Starting Items", neue_liste(cdo.get_editor_property("Starting Items")))
unreal.EditorAssetLibrary.save_loaded_asset(bpc, only_if_is_dirty=False)
pc = unreal.load_asset("/Game/Ash/Core/BP_PlayerController")
for h in sds.k2_gather_subobject_data_for_blueprint(pc):
    o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    if o and o.get_class().get_name() == "BPC_PlayerInventoryComponent_C":
        o.set_editor_property("Starting Items", neue_liste(o.get_editor_property("Starting Items")))
        print(TAG, "Controller:", [e.export_text()[:60] for e in o.get_editor_property("Starting Items")])
unreal.EditorAssetLibrary.save_loaded_asset(pc, only_if_is_dirty=False)
print(TAG, "FERTIG")
