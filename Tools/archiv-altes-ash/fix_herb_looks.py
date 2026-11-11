"""Kräuter sichtbar und echt (04.10., S7even: "Prüfe nochmal alle Ressourcen nach Optik ... sieht kacke aus").
Befund: Brennnessel war Kidney Weed (17 cm flaches Kraut), Moos Matted Pratia (7 cm), Schafgarbe White Everlasting (28 cm) - im Spiel
unsichtbar. Neu: eigene Mesh-Kopien mit Bau-Skalierung (Build Scale), dadurch werden alle schon gesetzten Instanzen im Tal und die
Teststationen automatisch richtig groß, ohne neu zu verteilen:
  SM_AshHerb_Nettle  = UltimateFarming Minze A x1,7  (ca. 0,9 m hoch, buschig, gezackte Blätter wie Nessel)
Schafgarbe und Moos: Tools/set_herb_mesh.py (Schafgarbe = Brushify-Blütenbüschel S_Flowers_01_Large x1,0-1,4, Moos = MAE bemooster
Stein SM_Mossy_Small_Rock_b x3,0-4,2; White Everlasting zeigte nur Stängel, Icelandic Moss wirkte wie glatter gelber Klumpen).
Setzt DefaultMesh der Sammel-BPs und das Mesh der Foliage-Typen (Tal und Teststationen).
Aufruf: ue_remote.py "G:/Game/Tools/fix_herb_looks.py" --project Ash --timeout 900   (kein Play)"""
import unreal

TAG = "ASH-KRAUT"
eal = unreal.EditorAssetLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
R = "/Game/Ash/Items/Resources/"
V = "/Game/Vendor/"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
HERBS = {   # Name: (Quelle, Skalierung, Sammel-BP, Foliage-Typen)
    "Nettle": (V + "UltimateFarming/Meshes/SM_Mint_A", 1.7, "BP_AshCollectable_Herb_Nettle", ["FT_AshCollectable_Nettle"]),
}
for name, (src, scale, bp, fts) in HERBS.items():
    dst = f"{R}SM_AshHerb_{name}"
    if not eal.does_asset_exist(dst):     # Bau-Skalierung nur beim Anlegen: erneutes Setzen baute Meshes wieder in Originalgröße (04.10.)
        eal.duplicate_asset(src, dst)
        m = unreal.load_asset(dst)
        if m.get_num_lods() > 1:
            smes.remove_lods(m)          # mit mehreren LODs greift die Bau-Skalierung nicht
        bs = smes.get_lod_build_settings(m, 0)
        bs.set_editor_property("build_scale3d", unreal.Vector(scale, scale, scale))
        smes.set_lod_build_settings(m, 0, bs)
        eal.save_loaded_asset(m, False)
    m = unreal.load_asset(dst)
    cdo = unreal.get_default_object(unreal.load_asset(R + bp).generated_class())
    cdo.set_editor_property("DefaultMesh", m)
    b = unreal.load_asset(R + bp)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    b.modify()
    eal.save_loaded_asset(b, False)
    for ft_name in fts:
        if eal.does_asset_exist(R + ft_name):
            ft = unreal.load_asset(R + ft_name)
            ft.set_editor_property("mesh", m)
            ft.set_editor_property("affect_distance_field_lighting", True)
            eal.save_loaded_asset(ft, False)
    e = m.get_bounds().box_extent
    print(f"{TAG} {name}: {m.get_name()} {e.x * 2 / 100:.2f} x {e.y * 2 / 100:.2f} x {e.z * 2 / 100:.2f} m, BP {bp}, Foliage {fts}")
# Foliage-Komponenten im offenen Tal übernehmen das neue Mesh beim Ändern des Typs -> Karte speichern
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
meshes = {}
for ifa in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
    for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        if m and m.get_name().startswith("SM_AshHerb_"):
            meshes[m.get_name()] = meshes.get(m.get_name(), 0) + c.get_instance_count()
print(f"{TAG} Instanzen mit neuem Mesh im Tal: {meshes}; gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)}")
