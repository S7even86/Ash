# Grundfigur kahl (25.10. abends, S7even „Standard-Char neu nur mit Unterhose“): die Spielfigur bekommt das ohne Haar gebackene
# K1-Gesicht (Tools/figur_koepfe.py K1 -> Koepfe/Unpacked/MH_Ash_M_K1/Face), und alle fünf Grooms werden an dieses Gesicht gebunden
# (Haar, Bart, Brauen: Plugin-Grooms mit den Bindungen aus figur_bindungen.py; Wimpern, Schnurrbart: eigene Bindung hier gebaut).
# Körper, Kleidung (Bruche), Sockel, Masken bleiben unberührt. Mehrfach ausführbar.
# Aufruf: ue_remote.py "G:/Game/Tools/figur_standard_kahl.py" --timeout 600   (Editor offen, kein Play)
# Prüfung: bash Tools/run_check.sh "Tools/check_figur.py standard" ASH-FIGURCHECK  und  Tools/check_player_hair.py
import unreal

TAG = "ASH-KAHL"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
FACE = "/Game/Ash/Characters/MetaHumans/Koepfe/Unpacked/MH_Ash_M_K1/Face/SKM_MH_Ash_M_K1_FaceMesh"
BIND = "/Game/Ash/Characters/MetaHumans/Grooms/Bindings"
ARCHETYP = "/MetaHumanCharacter/Optional/Grooms/GroomMesh/SKM_Groom_Head_Legacy02"
GROOMS = "/MetaHumanCharacter/Optional/Grooms/GroomAssets"
# Bauteil -> (Groom-Asset, Bindung). Grooms = die vom Creator an MH_Ash_M angepassten Kopien unter /Game/MetaHumans/MH_Ash_M/Grooms,
# Bindung direkt an K1 ohne Quell-Kopf (wie Epics Bindungen: source_skeletal_mesh None). Plugin-Grooms über den Archetyp-Kopf
# zu übertragen verschob Haar und Brauen (Befund S7even 25.10. spät).
G = "/Game/MetaHumans/MH_Ash_M/Grooms"
PLAN = {
    # Namen mit „Std_“: die Bindungen <Groom>_Kopf_K1 gehören figur_grooms_build.py (angepasste Kopien unter Grooms/K1);
    # gleiche Namen hatten sich am 25.10. gegenseitig überschrieben (Haar der Standardfigur ohne Bindung).
    "MH_Hair": (f"{G}/GroomAsset_0", f"{BIND}/Std_Hair_S_BrushCut_K1"),
    "MH_Beard": (f"{G}/Beard_S_Curly", f"{BIND}/Std_Beard_S_Curly_K1"),
    "MH_Eyebrows": (f"{G}/Eyebrows_M_FlatThick", f"{BIND}/Std_Eyebrows_M_FlatThick_K1"),
    "MH_Eyelashes": (f"{G}/Eyelashes_S_Sparse", f"{BIND}/Std_Eyelashes_S_Sparse_K1"),
    "MH_Mustache": (f"{G}/Mustache_M_Curly", f"{BIND}/Std_Mustache_M_Curly_K1"),
}
face = unreal.load_asset(FACE)
if face is None:
    raise RuntimeError(f"{TAG}: K1-Gesicht fehlt – erst figur_koepfe.py K1")
bp = unreal.load_asset(PLAYER)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
teile = {}
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = lib.get_object(lib.get_data(h))
    if o:
        teile[o.get_name().replace("_GEN_VARIABLE", "")] = o
bp.modify()
mf = teile["MH_Face"]
alt = mf.get_editor_property("skeletal_mesh_asset")
mf.set_editor_property("skeletal_mesh_asset", face)
print(f"{TAG} MH_Face: {alt.get_name() if alt else None} -> {face.get_name()}")
for name, (groom_pfad, bind_pfad) in PLAN.items():
    g = teile[name]
    groom = unreal.load_asset(groom_pfad) if groom_pfad else g.get_editor_property("groom_asset")
    if groom is None:
        print(f"{TAG} {name}: kein Groom – übersprungen"); continue
    b_alt = unreal.load_asset(bind_pfad) if eal.does_asset_exist(bind_pfad) else None
    if b_alt is not None and (b_alt.get_editor_property("groom") is not groom or b_alt.get_editor_property("source_skeletal_mesh") is not None):
        eal.delete_asset(bind_pfad); b_alt = None; print(f"{TAG} alte Bindung {bind_pfad.split('/')[-1]} entfernt (anderer Groom oder Quell-Kopf)")
    if b_alt is None:
        b = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(bind_pfad, groom, face, 100, None, 0)
        if b is None:
            raise RuntimeError(f"{TAG}: Bindung {bind_pfad} nicht gebaut")
        eal.save_loaded_asset(b, only_if_is_dirty=False)
        print(f"{TAG} Bindung gebaut {bind_pfad}")
    b = unreal.load_asset(bind_pfad)
    if b.get_editor_property("groom") is not groom:
        raise RuntimeError(f"{TAG}: Bindung {bind_pfad} gehört zu {b.get_editor_property('groom').get_name()}, nicht zu {groom.get_name()}")
    g.set_editor_property("groom_asset", groom)
    g.set_editor_property("binding_asset", b)
    print(f"{TAG} {name}: {groom.get_name()} / {b.get_name()}")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} gespeichert:", eal.save_loaded_asset(bp, only_if_is_dirty=False))
print(f"{TAG} fertig")
