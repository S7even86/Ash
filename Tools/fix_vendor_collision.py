# Kollision für MGE-/Quixel-Meshes (Paket 5). Vendor-Inhalte liegen nicht im Repo → nach jeder MGE-Wiederherstellung erneut ausführen.
# Teil A: Meshes, die als Ernte-Objekt dienen (Kräuter, Stumpf), bekommen eine einfache Box-Kollision (Interaktion, Treffer).
# Teil B: Alle übrigen MGE-Meshes ohne einfache Kollision bekommen "Use Complex Collision As Simple", damit fallende
#         Gegenstände und Figuren nicht durch Böden, Wege, Mauern, Treppen usw. fallen (Befund 28.09., 238/303 im Tal).
#         Ausgenommen: Pflanzen/Bewuchs und Kleinkram (Seile, Ketten, Haken, Äste, Stoff …) und sehr kleine Meshes.
import re
import unreal

V = "/Game/Vendor/MedievalGameEnvironment/"
BOX = [
    V + "Megascans/3D_Plants/WhiteEverlasting/SM_WhiteEverlasting_00",
    V + "Megascans/3D_Plants/KidneyWeed/SM_KidneyWeed_V4",
    V + "Megascans/3D_Plants/MattedPratia/SM_MattedPratia_00",
    V + "Megascans/3D_Assets/BrokenTreeStump/SM_BrokenTreeStump",
]
SKIP = re.compile(r"3D_Plants|Foliage|Grass|Ivy|Fern|Weed|Moss|Leaf|Leaves|Branch|Twig|Rope|Chain|Hook|Cloth|Flag|Banner|Candle|"
                   r"Fly|FootPrint|Poster|Splinter|Decal|Talisman|Straw|Hay|Cobweb|Web|Feather", re.I)
MIN_SIZE = 20.0  # cm, größte Kantenlänge; kleiner = Kleinkram

eal = unreal.EditorAssetLibrary
sml = unreal.EditorStaticMeshLibrary


def simple_count(sm):
    return sml.get_simple_collision_count(sm)


box_done = 0
for path in BOX:
    sm = unreal.load_asset(path)
    if sm and simple_count(sm) == 0:
        sml.add_simple_collisions(sm, unreal.ScriptingCollisionShapeType.BOX)
        eal.save_loaded_asset(sm, only_if_is_dirty=False)
        box_done += 1
print(f"ASH-COLL A: Box-Kollision neu an {box_done} von {len(BOX)} Ernte-Meshes")

reg = unreal.AssetRegistryHelpers.get_asset_registry()
flt = unreal.ARFilter(package_paths=[V[:-1]], recursive_paths=True,
                      class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")])
fixed, skipped, ok = [], 0, 0
for data in reg.get_assets(flt):
    path = str(data.package_name)
    if path in BOX or SKIP.search(path):
        skipped += 1
        continue
    sm = unreal.load_asset(path)
    body = sm.get_editor_property("body_setup")
    if not body:
        skipped += 1
        continue
    flag = body.get_editor_property("collision_trace_flag")
    if simple_count(sm) > 0 or flag == unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        ok += 1
        continue
    ext = sm.get_bounds().box_extent
    if max(ext.x, ext.y, ext.z) * 2 < MIN_SIZE:
        skipped += 1
        continue
    body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    sm.modify()
    eal.save_loaded_asset(sm, only_if_is_dirty=False)
    fixed.append(path.split("/")[-1])
print(f"ASH-COLL B: {len(fixed)} auf Complex-as-Simple gesetzt, {ok} hatten schon Kollision, {skipped} ausgenommen")
print("ASH-COLL B Beispiele:", fixed[:15])
