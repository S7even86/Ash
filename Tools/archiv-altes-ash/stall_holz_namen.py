# Tier-Kapitel 1.11. (S7even hat das Dach von Hand gesetzt): speichert BP_AshStall_Holz und benennt die restlichen SM_Wood_Roof*-Komponenten fortlaufend in Teil_NN_Dach um (vorhandene Teil_60..63 bleiben).
# Aufruf: ue_remote.py "G:/Game/Tools/stall_holz_namen.py" --project Ash --timeout 60   (kein Play)
import re
import unreal

TAG = "ASH-NAMEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BEL = unreal.BlueprintEditorLibrary
P = "/Game/Ash/Systems/Farming/BP_AshStall_Holz"
bp = unreal.load_asset(P)
print(TAG, "vorher gesichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))


def alle():
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if isinstance(o, unreal.StaticMeshComponent):
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
    return out


c = alle()
roh = sorted((n for n in c if n.startswith("SM_Wood_Roof")), key=lambda n: int(re.sub(r"\D", "", n) or 1))
nr = max(int(n[5:7]) for n in c if re.match(r"Teil_\d\d", n)) + 1
for n in roh:
    print(TAG, n, "->", f"Teil_{nr}_Dach", sds.rename_subobject(c[n], unreal.Text(f"Teil_{nr}_Dach")))
    nr += 1
BEL.compile_blueprint(bp)
print(TAG, "gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
c = alle()
print(TAG, "Dach", sorted(n for n in c if n.endswith("_Dach")), "übrig", [n for n in c if n.startswith("SM_")], "Teile gesamt", len([n for n in c if n.startswith("Teil_")]))
