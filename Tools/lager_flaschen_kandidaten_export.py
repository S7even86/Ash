# Kandidaten Glasflasche ohne Bild (02.11.): Modelle, Farbtexturen und Material-Art fensterlos aus dem Lager holen, für Tools/blender/render_flaschen_kandidaten.py.
# Ziel: Tools/blender/out/flaschen_kandidaten/ und dort kandidaten.json. Ändert nichts im Lager.
# Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#         -script="G:/Game/Tools/lager_flaschen_kandidaten_export.py" -unattended -nullrhi
import json
import os
import re

import unreal

TAG = "ASH-FLASCHE"
OUT = "G:/Game/Tools/blender/out/flaschen_kandidaten"
os.makedirs(OUT, exist_ok=True)
MODELLE = {
    "brushify_science": "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Jars/S_ScienceJar",
    "brushify_specimen": "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Jars/S_SpecimenJar",
    "brushify_wein": "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Jars/S_WineBottle",
    "pirat": "/Game/Vendor/Ship/Pirate/Meshes/SM_Pirate_Bottle_00",
    "stadt_1": "/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/SM_Bottle_1",
    "stadt_2": "/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/SM_Bottle_2",
    "storage_1": "/Game/Vendor/MedievalPropsS01/StaticMeshs/SM_Bottle01",
    "storage_2": "/Game/Vendor/MedievalPropsS01/StaticMeshs/SM_Bottle02",
    "storage_3": "/Game/Vendor/MedievalPropsS01/StaticMeshs/SM_Bottle03",
    "storage_4": "/Game/Vendor/MedievalPropsS01/StaticMeshs/SM_Bottle04",
    "taverne_01": "/Game/Vendor/Dungeon/Medieval_Tavern_Props/Meshes/SM_Bottle_01",
    "taverne_02": "/Game/Vendor/Dungeon/Medieval_Tavern_Props/Meshes/SM_Bottle_02",
}
KEINE_FARBE = re.compile(r"(_N$|_NM$|normal|_R$|rough|_AO|_ORM|_MT$|_M$|mask|_S$|spec|height|_H$|emiss)", re.I)


def export(obj, datei, opt=None):
    task = unreal.AssetExportTask()
    task.set_editor_property("object", obj)
    task.set_editor_property("filename", f"{OUT}/{datei}")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_identical", True)
    task.set_editor_property("prompt", False)
    if opt:
        task.set_editor_property("options", opt)
    return unreal.Exporter.run_asset_export_task(task)


def farb_texturen(mi):
    # Instanzen tragen die Texturen als Parameter, erst danach die Vorgaben des Grundmaterials
    gefunden, m = [], mi
    while isinstance(m, unreal.MaterialInstance):
        for w in m.get_editor_property("texture_parameter_values"):
            t = w.get_editor_property("parameter_value")
            name = str(w.get_editor_property("parameter_info").get_editor_property("name"))
            if t and not KEINE_FARBE.search(t.get_name()) and not KEINE_FARBE.search(name):
                gefunden.append(t)
        m = m.get_editor_property("parent")
    if not gefunden and isinstance(m, unreal.Material):
        gefunden = [t for t in unreal.MaterialEditingLibrary.get_used_textures(m) if not KEINE_FARBE.search(t.get_name())]
    return list({t.get_name(): t for t in gefunden}.values())


opt = unreal.FbxExportOption()
opt.set_editor_property("collision", False)
opt.set_editor_property("level_of_detail", False)
info = {}
for id_, pfad in MODELLE.items():
    sm = unreal.load_asset(pfad)
    ok = export(sm, id_ + ".fbx", opt)
    plaetze = []
    for s in sm.static_materials:
        mi = s.material_interface
        if not mi:
            continue
        try:
            basis = mi.get_base_material()
            tex = farb_texturen(mi)
            for t in tex:
                export(t, t.get_name() + ".tga")
            plaetze.append({"slot": str(s.material_slot_name), "material": mi.get_name(), "art": str(basis.get_editor_property("blend_mode")), "texturen": [t.get_name() for t in tex]})
        except Exception as e:
            plaetze.append({"slot": str(s.material_slot_name), "material": mi.get_name(), "art": "", "texturen": [], "fehler": str(e)})
    info[id_] = {"pfad": pfad, "materialien": plaetze}
    unreal.log_warning(f"{TAG} {id_}: {'ok' if ok else 'FEHLER'} {plaetze}")
json.dump(info, open(f"{OUT}/kandidaten.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
