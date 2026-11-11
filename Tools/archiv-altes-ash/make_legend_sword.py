# Schwert-Kapitel Teil 1 (Plan docs/superpowers/plans/2026-10-21-schwert.md): Endstufen-Schwert aus „Dark Knight Longsword“ (Fab,
# S7even 22.10.; Paket in Ash unter /Game/Vendor/Longsword). Das Paket-Modell hat kein Material, liegt mit dem Knauf unten und ist 137 cm
# lang -> eigene Kopie SM_AshLegendSword unter /Game/Ash/Items/LegendSword, ausgerichtet wie die anderen Schwerter (Klinge -Z, Griff +Z,
# Drehpunkt Griffmitte, Parierstange längs X) und auf LAENGE gebracht; Material MI_AshLegendSword als Kind von M_LongswordCustomized
# (Farbregler des Pakets): dunkel, Bronze am Griff wie der legendäre Bogen K1, dunkelroter Stein, ohne Leuchten. Wiederholbar.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/make_legend_sword.py" --timeout 300
import unreal

TAG = "ASH-LEGENDSWORD"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal, mel, tools = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
AU, NA, MT, MQ = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_NewAssetUtils, unreal.GeometryScript_MeshTransforms, unreal.GeometryScript_MeshQueries
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
SRC = "/Game/Vendor/Longsword/Longsword/SM_Longsword"
DIR = "/Game/Ash/Items/LegendSword"
LAENGE = 120.0   # Stellknopf: Gesamtlänge in cm (Eisen im Spiel ~118, Stahl 112,5, Holz 113,6; Paket 137)
FARBEN = {   # Stellknöpfe: Farben (RGB 0..1) und Werte des Paket-Materials
    "BladeBaseColor": (0.20, 0.21, 0.23), "BladeEdgesColor": (0.62, 0.63, 0.66), "HnadleBaseColor": (0.07, 0.07, 0.08),
    "HandleEdgesColor": (0.55, 0.36, 0.16), "HandleGrungeColor": (0.01, 0.01, 0.01), "GemBaseColor": (0.35, 0.02, 0.03),
    "GemEmissiveColor": (0.6, 0.03, 0.02), "BladeEmissiveColor": (0.0, 0.0, 0.0), "BladeEnergyColor": (0.0, 0.0, 0.0)}
WERTE = {"BladeEmissivePower": 0.0, "BladeEnergyPower": 0.0, "GemEmissivePower": 0.3, "SpeedFlow": 0.0,
         "BladeMetallic": 1.0, "HandleMetallic": 1.0, "BladeRoughness": 0.35, "HandleRoughness": 0.45}

m = unreal.load_asset(f"{DIR}/MI_AshLegendSword") if eal.does_asset_exist(f"{DIR}/MI_AshLegendSword") else \
    tools.create_asset("MI_AshLegendSword", DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
mel.set_material_instance_parent(m, unreal.load_asset("/Game/Vendor/Longsword/Materials/M_LongswordCustomized"))
vorlage = unreal.load_asset("/Game/Vendor/Longsword/Materials/MI_LongswordCustomized")
for v in vorlage.get_editor_property("texture_parameter_values"):   # Texturen wie die Paket-Instanz
    mel.set_material_instance_texture_parameter_value(m, v.parameter_info.name, v.parameter_value)
for k, v in FARBEN.items():
    mel.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(*v, 1.0))
for k, v in WERTE.items():
    mel.set_material_instance_scalar_parameter_value(m, k, v)
mel.update_material_instance(m)
eal.save_loaded_asset(m, only_if_is_dirty=False)

src = unreal.load_asset(SRC)
dm = unreal.DynamicMesh()
AU.copy_mesh_from_static_mesh(src, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
pts = [p for p, ok in (MQ.get_vertex_position(dm, i) for i in range(MQ.get_vertex_count(dm))) if ok]
zs = [p.z for p in pts]
lo, hi = min(zs), max(zs)
n = 100
breite = [0.0] * n
for p in pts:
    breite[min(n - 1, int((p.z - lo) / (hi - lo) * n))] = max(breite[min(n - 1, int((p.z - lo) / (hi - lo) * n))], abs(p.x))
g = lo + (max(range(n), key=lambda k: breite[k]) + 0.5) * (hi - lo) / n   # Parierstange = breiteste Stelle
knauf_unten = g - lo < hi - g
ende = lo if knauf_unten else hi
MT.translate_mesh(dm, unreal.Vector(0, 0, -(g + ende) / 2.0))   # Griffmitte in den Ursprung
if knauf_unten:   # Klinge zeigt nach +Z -> um X drehen, Klinge nach -Z
    MT.transform_mesh(dm, unreal.Transform(location=unreal.Vector(0, 0, 0), rotation=unreal.Rotator(roll=180, pitch=0, yaw=0), scale=unreal.Vector(1, 1, 1)))
s = LAENGE / (hi - lo)
MT.transform_mesh(dm, unreal.Transform(location=unreal.Vector(0, 0, 0), rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(s, s, s)))
dst = f"{DIR}/SM_AshLegendSword"
if eal.does_asset_exist(dst):
    new = unreal.load_asset(dst)
    _, outcome = AU.copy_mesh_to_static_mesh(dm, new, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD())
else:
    new, outcome = NA.create_new_static_mesh_asset_from_mesh(dm, dst, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
if not new or outcome != unreal.GeometryScriptOutcomePins.SUCCESS:
    raise RuntimeError(f"{TAG}: {dst} nicht geschrieben ({outcome})")
new.set_editor_property("static_materials", src.get_editor_property("static_materials"))
for i in range(len(new.get_editor_property("static_materials"))):
    new.set_material(i, m)
sme.remove_collisions(new)
sme.add_simple_collisions(new, unreal.ScriptCollisionShapeType.BOX)
eal.save_loaded_asset(new, only_if_is_dirty=False)
b = new.get_bounding_box()
print(f"{TAG} {dst}: {b.min.x:.1f}..{b.max.x:.1f} x {b.min.y:.1f}..{b.max.y:.1f} x {b.min.z:.1f}..{b.max.z:.1f} cm, Knauf war unten {knauf_unten}, "
      f"Maßstab {s:.3f}, Dreiecke {new.get_num_triangles(0)}, Material {m.get_name()}")
