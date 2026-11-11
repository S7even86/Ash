# Werkzeug-Leiter Task 4 (Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md): Erweiterungen der Schmiede + Schleifstein.
#  Je Teil: BP /Game/Ash/Items/<Teil>/BP_Ash<Teil> = Kind der ESRPG-Deko BP_Building_Pot_2 (setzbar, ohne Herstellmenü),
#  Modell aus Vendor, Baukollision/Stützpunkte auf das Modell (AC_AshStationLevel erkennt die Teile am Klassennamen BP_Ash<Teil>;
#  Actor-Tags gehen nicht – ESRPG überschreibt sie im Aufbau-Skript),
#  Bauzeile Ash_<Teil> in DT_BuildingObjects aus ash_building_slice.csv (gleiche Abbildung wie setup_anvil.py).
#  Gegenstände/Rezepte kommen über die CSV-Quellen und apply_items/apply_recipes (Tools/ash_tables/add_werkzeug_leiter_rows.py).
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_station_parts.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-PARTS"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Decorations/Pots/BP_Building_Pot_2"
# Schleifstein braucht „Benutzen“ (E = schärfen, Tools/add_sharpen.mjs): Deko-Topf hat keine Interaktion -> Vorlage Mörser wie der Amboss
PARENT_USE = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Mortar"
PARTS = {   # Teil: (Modell, Name für AC_AshStationLevel.Needs)
    "QuenchTrough": ("/Game/Vendor/FantasyBundle/Meshes/SM_Washtub", "QuenchTrough"),
    "Bellows": ("/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/OldBellows/SM_OldBellows", "Bellows"),
    "Forge": ("/Game/Vendor/MedievalGameEnvironment/Meshes/Furnace/SM_Furnace_Low", "Forge"),   # ponytail: ohne Kaminaufsatz (zweites Modell)
    "Grindstone": ("/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/GrindWheel/S_GrindWheel", "Grindstone"),
    # Kapitel 16 (29.10.): Dreibein mit Kessel (Warzone, S7even Paar A) über dem Lagerfeuer -> Lagerfeuer-Stufe 2 (Topfgerichte)
    "CookingPot": ("/Game/Vendor/Medieval_Warzone/Meshes/SM_CauldronCookingPot", "CookingPot"),
}


def setup(name, mesh_path, tag):
    bp_path = f"/Game/Ash/Items/{name}/BP_Ash{name}"
    parent = unreal.load_asset(PARENT_USE if name == "Grindstone" else PARENT).generated_class()
    if eal.does_asset_exist(bp_path) and parent.get_name() not in str(eal.find_asset_data(bp_path).get_tag_value("ParentClass")):
        eal.delete_asset(bp_path)   # Vorlage gewechselt (Schleifstein 11.10.): neu anlegen, Bauzeile zeigt auf denselben Pfad
    if not eal.does_asset_exist(bp_path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(f"BP_Ash{name}", f"/Game/Ash/Items/{name}", None, f)
    bp = unreal.load_asset(bp_path)
    mesh = unreal.load_asset(mesh_path)
    if mesh is None:
        raise RuntimeError(f"{TAG}: {mesh_path} fehlt")
    b = mesh.get_bounding_box()
    ext = unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, (b.max.z - b.min.z) / 2)
    comps = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            comps.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), d)

    def tpl(n):
        o = sdl.get_object_for_blueprint(comps[n], bp)
        if o.get_outer().get_name() != bp.generated_class().get_name():
            raise RuntimeError(f"{TAG}: {n} gehört nicht dem Kind")
        return o
    sm = tpl("StaticMesh")
    sm.set_editor_property("static_mesh", mesh)
    sm.set_editor_property("relative_location", unreal.Vector(-(b.max.x + b.min.x) / 2, -(b.max.y + b.min.y) / 2, -b.min.z))
    col = tpl("BuildCollision")
    col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, max(ext.z - 5, 5)))
    col.set_editor_property("relative_location", unreal.Vector(0, 0, ext.z + 5))
    dx, dy = ext.x * 0.8, ext.y * 0.8
    for n, loc in (("SupportChecker", (dx, dy)), ("SupportChecker2", (dx, -dy)), ("SupportChecker3", (-dx, -dy)), ("SupportChecker4", (-dx, dy))):
        if n in comps:
            tpl(n).set_editor_property("relative_location", unreal.Vector(loc[0], loc[1], 0))
    if "SkeletalMesh" in comps:   # Mörser-Vorlage: Skelett-Bauteil leer (wie BP_AshAnvil)
        tpl("SkeletalMesh").set_editor_property("skeletal_mesh_asset", None)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {name}: BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")


for name, (mesh, tag) in PARTS.items():
    setup(name, mesh, tag)

build = Table("DT_BuildingObjects")
for b2 in read_source("ash_building_slice.csv"):
    if b2["row"] not in [f"Ash_{n}" for n in PARTS]:
        continue
    row = dict(build.before[b2["template"]])
    row.update({"Handle": handle(BUILD_REF, b2["row"]), "Name": text(f"{b2['row']}.Name", b2["name_de"]),
                "Class": f"/Script/Engine.BlueprintGeneratedClass'{b2['class']}'",
                "StaticMesh": f"/Script/Engine.StaticMesh'{b2['static_mesh']}'", "Icon": icon(b2["icon"]),
                "DestructibleClass": "None", "MaxDurability": b2["max_durability"],
                "Handles": f'(("Pickup", {handle(ITEMS_REF, b2["pickup_item"])}))'})
    row["RotateByNormal"] = b2["rotate_by_normal"]
    build.upsert(b2["row"], row)
build.commit()
print(f"{TAG} fertig")
