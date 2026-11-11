# Schwert-Kapitel Teil 1, Aufgabe 2 (Plan docs/superpowers/plans/2026-10-21-schwert.md): Holz- und Stahlschwert nach Ash holen.
# Modelle aus Tools/blender/out (ausgerichtet mit Tools/blender/schwert_ausrichten.py: Klinge -Z, Griff +Z, Drehpunkt Griffmitte),
# Texturen aus Ash/Saved/SchwertQuellen (nicht im Repo). Ziel je Schwert /Game/Ash/Items/<Name>/ (S7even 21.10.: Modell, Texturen,
# Material und BP in einem Ordner). Material MI_Ash<Name> auf M_AshTierTint (PBR = AO/Rauheit/Metall in R/G/B), ohne Einfärbung.
# Kollision eine Box, vom FBX mitgebrachte Materialien werden entfernt. Wiederholbar (ersetzt).
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/import_schwerter.py" --timeout 600
import unreal

TAG = "ASH-SCHWERTIMPORT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal, mel, tools = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
MASTER = "/Game/Ash/Items/Shared/Materials/M_AshTierTint"
QUELLE = "G:/Game/Ash/Saved/SchwertQuellen"
SCHWERTER = {"WoodSword": "png", "SteelSword": "tga"}


def importieren(datei, ziel, name, **opt):
    t = unreal.AssetImportTask()
    for k, v in (("filename", datei), ("destination_path", ziel), ("destination_name", name), ("automated", True), ("save", True), ("replace_existing", True)):
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    a = unreal.load_asset(f"{ziel}/{name}")
    if a is None:
        raise RuntimeError(f"{TAG}: {datei} ergab kein Asset ({list(t.get_editor_property('imported_object_paths'))})")
    return a


for n, ext in SCHWERTER.items():
    ziel = f"/Game/Ash/Items/{n}"
    tex = {}
    for teil, param in (("D", "BaseColor"), ("N", "Normal"), ("PBR", "PBR")):
        t = importieren(f"{QUELLE}/T_Ash{n}_{teil}.{ext}", ziel, f"T_Ash{n}_{teil}")
        if teil == "N":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property("srgb", False)
        elif teil == "PBR":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            t.set_editor_property("srgb", False)
        eal.save_loaded_asset(t, only_if_is_dirty=False)
        tex[param] = t
    mi_pfad = f"{ziel}/MI_Ash{n}"
    mi = unreal.load_asset(mi_pfad) or tools.create_asset(f"MI_Ash{n}", ziel, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, unreal.load_asset(MASTER))
    for param, t in tex.items():
        mel.set_material_instance_texture_parameter_value(mi, param, t)
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    vorher = set(eal.list_assets(ziel, False, False))
    sm = importieren(f"G:/Game/Tools/blender/out/SM_Ash{n}.fbx", ziel, f"SM_Ash{n}")
    for i in range(len(sm.get_editor_property("static_materials"))):
        sm.set_material(i, mi)
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    sub.remove_collisions(sm)
    sub.add_simple_collisions(sm, unreal.ScriptCollisionShapeType.BOX)
    eal.save_loaded_asset(sm, only_if_is_dirty=False)
    # vom FBX angelegte Materialien nur melden (Löschen nur mit Ja von S7even)
    extra = [p.split(".")[0] for p in set(eal.list_assets(ziel, False, False)) - vorher
             if isinstance(unreal.load_asset(p.split(".")[0]), unreal.MaterialInterface)]
    if extra:
        print(f"{TAG} {n}: vom FBX angelegt, unbenutzt: {extra}")
    b = sm.get_bounding_box()
    print(f"{TAG} {n}: {b.min.x:.1f}..{b.max.x:.1f} x {b.min.y:.1f}..{b.max.y:.1f} x {b.min.z:.1f}..{b.max.z:.1f} cm, "
          f"Dreiecke {sm.get_num_triangles(0)}, Material {mi.get_name()}")
