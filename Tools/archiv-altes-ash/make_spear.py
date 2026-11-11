# Asset-Leiter Stufe 1, Holzspeer (§16, statt Blender – auf dem Rechner ist keins installiert, S7even 07.10. „mach mit dem Speer
# weiter“): Brushify S_WoodenPole (295 cm lang, 17 cm dick, liegt auf X bei z 196) wird zu /Game/Ash/Items/Spear/SM_AshSpear_Wood_001
# umgeformt: Länge auf LENGTH gestaucht, Dicke × THICK, die letzten TIP cm laufen spitz zu. Achse und Griff wie ESRPG SM_Spear_001
# (Griff im Ursprung, Spitze nach +Z, 13° nach −Y geneigt – gemessen 07.10.), damit Socket und Speer-Haltung ohne Drehung passen.
# Wiederholbar (überschreibt die Ash-Kopie). Danach Zeile Weapon_WoodenSpear in Tools/ash_tables/ash_meshes.csv + apply_meshes.py.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/make_spear.py --timeout 120   (Editor offen, kein Play)
import math
import unreal

TAG = "ASH-SPEAR"
SRC = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/ArcheryTarget_01/NewArcheryTarget_01/S_WoodenPole"
DST = "/Game/Ash/Items/Spear/SM_AshSpear_Wood_001"
LENGTH, THICK, TIP = 210.0, 0.22, 25.0
GRIP_BACK = 43.0                      # Griff liegt 43 cm vor dem Ende (ESRPG: Ende z −42)
DIR = unreal.Vector(0.0, -48.05, 210.0)   # ESRPG-Achse Ende (y 7, z −42) -> Spitze (y −41, z 168)
GRIP = unreal.Vector(0.0, -2.5, 0.0)      # ESRPG-Achse bei z 0
eal = unreal.EditorAssetLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if eal.does_asset_exist(DST):
    eal.delete_asset(DST)
if not eal.duplicate_asset(SRC, DST):
    raise RuntimeError(f"{TAG}: Kopie nicht angelegt")
mesh = unreal.load_asset(DST)
desc = mesh.get_static_mesh_description(0)
b = unreal.load_asset(SRC).get_bounding_box()
x0, x1 = b.min.x, b.max.x
yc, zc = (b.min.y + b.max.y) / 2, (b.min.z + b.max.z) / 2
d = DIR.normal()
e1 = unreal.Vector(1.0, 0.0, 0.0)
e2 = unreal.Vector(0.0, d.z, -d.y)    # senkrecht zu d in der YZ-Ebene
butt = GRIP - d * GRIP_BACK
n = desc.get_vertex_count()
for i in range(n):
    vid = unreal.VertexID(i)
    p = desc.get_vertex_position(vid)
    s = (p.x - x0) / (x1 - x0) * LENGTH
    r = THICK * (1.0 if s < LENGTH - TIP else max(0.03, (LENGTH - s) / TIP))
    desc.set_vertex_position(vid, butt + d * s + e1 * ((p.y - yc) * r) + e2 * ((p.z - zc) * r))
mesh.build_from_static_mesh_descriptions([desc])
sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
sub.remove_collisions(mesh)
sub.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.NDOP18)
bb = mesh.get_bounding_box()
print(f"{TAG} {n} Punkte umgeformt, Grenzen {bb.min} .. {bb.max}, gespeichert {eal.save_loaded_asset(mesh, only_if_is_dirty=False)}")
