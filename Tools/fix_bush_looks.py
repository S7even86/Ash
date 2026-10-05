"""Sammel-Büsche dichter (04.10., Ressourcen-Optik): Brushify GenericBush S/M/L wirkten wie dünne Bäumchen. Neu dichte MAE-Büsche
als eigene Kopien mit eingebauter Größe (LODs entfernt - Nanite braucht sie nicht, und nur ohne LODs greift die Bau-Skalierung):
  SM_AshBush_L_v3 = MAE Liguster (Mock Privet) x0,62  -> ca. 2,1 x 2,3 x 1,7 m
  SM_AshBush_M_v3 = MAE Winterbeere b x0,45           -> ca. 1,2 x 1,1 x 1,5 m
  SM_AshBush_S_v3 = MAE Liguster x0,32                -> ca. 1,1 x 1,2 x 0,9 m
Gleiche Instanz-Skalierung wie bisher -> nach dem Sammeln weiter groß -> mittel -> klein -> weg. Setzt DefaultMesh/CollectedMesh der
Sammel-BPs und das Mesh der Foliage-Typen (die gesetzten Büsche im Tal übernehmen es), speichert.
Aufruf: ue_remote.py "G:/Game/Tools/fix_bush_looks.py" --project Ash --timeout 900   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-BUSCH"
R = "/Game/Ash/Items/Resources/"
MAE = "/Game/Vendor/MAEOakForest/Meshes/Environments/Bushes/"
eal = unreal.EditorAssetLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
SRC = {"L": (MAE + "Mock_Privet/SM_MockPrivet_a", 0.62), "M": (MAE + "Common_Winterberry/SM_Winterberry_b", 0.45),
       "S": (MAE + "Mock_Privet/SM_MockPrivet_a", 0.32)}
meshes = {}
# Bau-Skalierung NUR einmal beim Anlegen setzen: erneutes Setzen (auch auf den gleichen Wert) baute die Meshes am 04.10. wieder in
# Originalgröße -> daher feste Namen mit Version, vorhandene Kopien werden nicht mehr angefasst
for g, (src, sc) in SRC.items():
    dst = f"{R}SM_AshBush_{g}_v3"
    m = None
    if not eal.does_asset_exist(dst):
        eal.duplicate_asset(src, dst)
        m = unreal.load_asset(dst)
        if m.get_num_lods() > 1:
            smes.remove_lods(m)
        bs = smes.get_lod_build_settings(m, 0)
        bs.set_editor_property("build_scale3d", unreal.Vector(sc, sc, sc))
        smes.set_lod_build_settings(m, 0, bs)
        eal.save_loaded_asset(m, False)
    meshes[g] = m or unreal.load_asset(dst)
for g, nxt in (("L", "M"), ("M", "S"), ("S", None)):
    bp = unreal.load_asset(f"{R}BP_AshCollectable_Bush_{g}")
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("DefaultMesh", meshes[g])
    cdo.set_editor_property("CollectedMesh", meshes[nxt] if nxt else None)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    eal.save_loaded_asset(bp, False)
    ft = unreal.load_asset(f"{R}FT_AshCollectable_Bush_{g}")
    ft.set_editor_property("mesh", meshes[g])
    eal.save_loaded_asset(ft, False)
    e = meshes[g].get_bounds().box_extent
    print(f"{TAG} {g}: {meshes[g].get_name()} {e.x * 2 / 100:.2f} x {e.y * 2 / 100:.2f} x {e.z * 2 / 100:.2f} m, LODs {meshes[g].get_num_lods()}, "
          f"nach dem Sammeln {nxt or 'weg'}")
for old in ("SM_AshBush_L", "SM_AshBush_M", "SM_AshBush_L2", "SM_AshBush_M2", "SM_AshBush_S"):   # verunglückte Kopien (nicht mehr verwendet)
    if eal.does_asset_exist(R + old) and not unreal.AssetRegistryHelpers.get_asset_registry().get_referencers(R + old, unreal.AssetRegistryDependencyOptions()):
        eal.delete_asset(R + old)
print(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)}")
