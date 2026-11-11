# Platz 14 (01.11.): Zwei Fehler aus dem Paket.
# 1. Schlafrolle, Schneiderbank und Fackeln: Ihre Materialien hängen am Engine-Grundmaterial PBRSurfaceMaterial_MR ohne Nanite-Haken und zeigen im Paket das
#    Standardmaterial. Das Engine-Material bleibt unangetastet (liegt nicht im Repo); die vier Modelle haben 1.200 bis 9.000 Dreiecke und brauchen kein Nanite.
# 2. Legendenbogen: Farb- und Normaltextur ohne Schriftzeichen neu einlesen (Bilder aus Ash/Saved/BogenRig/Legend_Schrift_weg, Vendor liegt nicht im Repo).
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")

for p in ("Bedroll/SM_AshBedroll_001", "TailorBench/SM_AshTailorBench_001", "Torch/SM_AshTorch_001", "Torch/SM_AshTorch_Burning_001"):
    pfad = "/Game/Ash/Items/" + p
    sm = unreal.load_asset(pfad)
    ns = sm.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", False)
    sm.set_editor_property("nanite_settings", ns)
    if "Bedroll" in p:   # ohne Nanite voll 154.000 Dreiecke: Stufen, damit sie nur aus der Nähe zählen
        o = unreal.EditorScriptingMeshReductionOptions()
        o.reduction_settings = [unreal.EditorScriptingMeshReductionSettings(1.0, 1.0), unreal.EditorScriptingMeshReductionSettings(0.2, 0.35), unreal.EditorScriptingMeshReductionSettings(0.05, 0.12)]
        unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lods(sm, o)
    print("ASH-NANITE", sm.get_name(), "Nanite", sm.get_editor_property("nanite_settings").get_editor_property("enabled"), "Dreiecke", sm.get_num_triangles(0), "gespeichert", unreal.EditorAssetLibrary.save_asset(pfad, only_if_is_dirty=False))

ZIEL = "/Game/Vendor/Sketchfab/bow_arrow/Textures"
for name in ("bow_DefaultMaterial_AlbedoTransparency", "bow_DefaultMaterial_Normal"):
    alt = unreal.load_asset(f"{ZIEL}/{name}")
    wert = (alt.get_editor_property("srgb"), alt.get_editor_property("compression_settings"), alt.get_editor_property("lod_group"))
    t = unreal.AssetImportTask()
    t.filename = f"G:/Game/Ash/Saved/BogenRig/Legend_Schrift_weg/{name}.png"
    t.destination_path = ZIEL
    t.destination_name = name
    t.replace_existing = True
    t.replace_existing_settings = False
    t.automated = True
    t.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    neu = unreal.load_asset(f"{ZIEL}/{name}")
    neu.set_editor_property("srgb", wert[0])
    neu.set_editor_property("compression_settings", wert[1])
    neu.set_editor_property("lod_group", wert[2])
    print("ASH-BOGENTEX", name, t.imported_object_paths, neu.blueprint_get_size_x(), neu.get_editor_property("srgb"), neu.get_editor_property("compression_settings").name, "gespeichert", unreal.EditorAssetLibrary.save_asset(f"{ZIEL}/{name}", only_if_is_dirty=False))
