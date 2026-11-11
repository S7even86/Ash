"""Kapitel 16 (29.10.): SM_Athanor_001 (Medieval Alchemist, Lager) hat 10 Materialplätze; 6–9 tragen das Ersatzmaterial WorldGridMaterial.
Die Plätze 2–5 (gleicher Import-Name „WorldGridMaterial“) hat der Hersteller mit MI_Athanor_001 belegt – dasselbe für 6–9, dann speichern.
Aufruf im offenen Lager (kein Play): python Tools/ue_remote.py "G:/Game/Tools/lager_athanor_material.py" --project AshLager"""
import unreal

MESH = "/Game/Vendor/MedievalAlchemist/Meshes/Mesh_Components/SM_Athanor_001"
MI = unreal.load_asset("/Game/Vendor/MedievalAlchemist/Materials/Meshspecific/MI_Athanor_001")
mesh = unreal.load_asset(MESH)
for i, s in enumerate(mesh.static_materials):
    if s.material_interface is None or s.material_interface.get_name() == "WorldGridMaterial":
        mesh.set_material(i, MI)
unreal.EditorAssetLibrary.save_asset(MESH, only_if_is_dirty=False)
print("ASH-ATH", [s.material_interface.get_name() for s in mesh.static_materials])
