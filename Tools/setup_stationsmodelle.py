# Kapitel 16 (30.10., S7even „Passt, bau das alles so“ zur Abnahme-Seite docs/tests/2026-10-30-stationen-abnahme.md): restliche
# ESRPG-Stationen bekommen ein Ash-Kind mit eigenem Modell, nach dem Muster von Tools/setup_wasserspeicher.py. Je Station:
#  BP /Game/Ash/Items/BP_Ash<Name> = Kind des ESRPG-BP (Fach, Rezeptliste und Logik bleiben geerbt), Standmodell aus STATIONEN,
#  ESRPG-Animation (SkeletalMesh) aus, Baukollision/Stützpunkte auf das Modell; DT_BuildingObjects <Zeile>: Klasse und Vorschau-Modell;
#  DT_Items <Zeile>: Symbol T_AshIcon_<Zeile> (vorher mit dem Symbol-Wrapper rendern, sonst bleibt das alte Symbol).
# Freischaltung und Rezepte ändert das Skript nicht (Mühlstein und Pressfass bleiben „Raus“, bis S7even ihre Rezepte festlegt).
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_stationsmodelle.py Zeile1,Zeile2" --timeout 600 (ohne Liste: alle)
import os
import sys
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-STATIONSMODELLE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
ES = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/"
STATIONEN = {   # Bauzeile: (ESRPG-Eltern, Ash-BP-Name, Standmodell)
    "Building_PressBarrel": ("BP_Building_PressBarrel", "BP_AshPressBarrel", "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/BarrelOnStand/SM_BarrelOnStand"),   # Sichtung Nr. 107
    "Building_MillStone": ("BP_Building_MillStone", "BP_AshMillStone", "/Game/Ash/Items/Millstone/SM_AshMillstone_001"),
}
wahl = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else list(STATIONEN)
build = Table("DT_BuildingObjects")
items = Table("DT_Items")
for zeile in wahl:
    eltern, name, mesh_pfad = STATIONEN[zeile]
    pfad = f"/Game/Ash/Items/{name}"
    if not eal.does_asset_exist(pfad):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(ES + eltern).generated_class())
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/Ash/Items", None, f)
    bp = unreal.load_asset(pfad)
    mesh = unreal.load_asset(mesh_pfad)
    b = mesh.get_bounding_box()
    ext = unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, (b.max.z - b.min.z) / 2)
    comps = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o is not None:
            comps.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)

    def tpl(n):
        o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(comps[n]), bp)
        if o.get_outer().get_name() != bp.generated_class().get_name():
            raise RuntimeError(f"{TAG}: {n} gehört nicht dem Kind {name}")
        return o

    sm = tpl("StaticMesh")
    sm.set_editor_property("static_mesh", mesh)
    sm.set_editor_property("relative_location", unreal.Vector(0, 0, -b.min.z))   # Unterkante auf den Boden
    if "SkeletalMesh" in comps:
        sk = tpl("SkeletalMesh")
        sk.set_editor_property("skeletal_mesh_asset", None)
        sk.set_editor_property("visible", False)
    col = tpl("BuildCollision")
    col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, max(ext.z - 5, 5)))
    col.set_editor_property("relative_location", unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, ext.z + 5))
    for n, (sx, sy) in (("SupportChecker", (1, 1)), ("SupportChecker2", (1, -1)), ("SupportChecker3", (-1, -1)), ("SupportChecker4", (-1, 1))):
        if n in comps:
            tpl(n).set_editor_property("relative_location", unreal.Vector(sx * ext.x * 0.7, sy * ext.y * 0.7, 0))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {name}: gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")
    row = dict(build.before[zeile])
    row["Class"] = f"/Script/Engine.BlueprintGeneratedClass'{pfad}.{name}_C'"
    row["StaticMesh"] = f"/Script/Engine.StaticMesh'{mesh_pfad}.{mesh_pfad.split('/')[-1]}'"
    build.upsert(zeile, row)
    if eal.does_asset_exist(f"/Game/Ash/UI/Icons/T_AshIcon_{zeile}"):
        row = dict(items.before[zeile])
        row["Icon"] = icon(f"/Game/Ash/UI/Icons/T_AshIcon_{zeile}")
        items.upsert(zeile, row)
    else:
        print(f"{TAG} {zeile}: kein Symbol T_AshIcon_{zeile}, altes bleibt")
build.commit()
items.commit()
print(f"{TAG} fertig: {wahl}")
