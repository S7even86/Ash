# Charakter-Erstellung (Plan Teil 1, Aufgabe 3 Schritt 2): Hautton-Multiplikator „AshSkinTint“ für Gesicht und Körper.
# Die gebackenen MetaHuman-Materialien (MI_Face_Skin_Baked_*, MI_Body_Baked) haben keine Farbwerte mehr. Deshalb:
#   - Gesicht: Kopie des Epic-Elternmaterials von head_LOD1 -> /Game/Ash/Characters/Player/Figur/M_AshFaceBaked, darin VectorParameter
#     AshSkinTint (1,1,1) als Multiplikator vor der Basisfarbe; die Gesichts-Instanzen jedes Kopfes (LOD1/LOD3/LOD5to7) auf die Kopie umhängen.
#   - Körper: M_AshSkinBaked (eigenes Elternmaterial der Kleidung) bekommt denselben Parameter vor der Basisfarbe.
# Mehrfach ausführbar: legt nur an, was fehlt. Aufruf: ue_remote.py "G:/Game/Tools/figur_material.py [Kopf_K1 ...]" --timeout 600 (Editor, kein Play)
# Ausgabe: ASH-FIGURMAT … ; letzte Zeile ASH-FIGURMAT fertig | FAILED
import csv
import sys

import unreal

TAG = "ASH-FIGURMAT"
PARAM = "AshSkinTint"
FIGUR = "/Game/Ash/Characters/Player/Figur"
BODY_PARENT = "/Game/Ash/Characters/Player/Kleidung/M_AshSkinBaked"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
fehler = 0


def hat_param(mat):
    return PARAM in [str(n) for n in mel.get_vector_parameter_names(mat)]


def tint_einbauen(mat):
    """VectorParameter AshSkinTint × bisherige Basisfarbe -> Basisfarbe. Gibt True zurück, wenn neu eingebaut."""
    if hat_param(mat):
        return False
    alt = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    alt_out = mel.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    if alt is None:
        raise RuntimeError(f"{mat.get_name()}: Basisfarbe hat keinen Eingang")
    p = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -1400, 400)
    p.set_editor_property("parameter_name", PARAM)
    p.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -1150, 300)
    mel.connect_material_expressions(alt, alt_out, mul, "A")
    mel.connect_material_expressions(p, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat, only_if_is_dirty=False)
    return True


# 1) Körper
body = unreal.load_asset(BODY_PARENT)
if body is None:
    print(f"{TAG} FEHLER Körper-Elternmaterial fehlt {BODY_PARENT}"); fehler += 1
else:
    print(f"{TAG} Körper {body.get_name()}: {PARAM} {'eingebaut' if tint_einbauen(body) else 'vorhanden'}")

# 2) Gesicht: Elternmaterial der head_LOD1-Instanz des ersten Kopfes kopieren
teile = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")))
nur = [a for a in sys.argv[1:] if a.startswith("Kopf_")]
koepfe = [r for r in teile if r["art"] == "Kopf" and r["asset"] and (not nur or r["row"] in nur)]
face_parent = f"{FIGUR}/M_AshFaceBaked"
if not eal.does_asset_exist(face_parent):
    m0 = unreal.load_asset(koepfe[0]["asset"])
    inst = next(x.get_editor_property("material_interface") for x in m0.get_editor_property("materials") if str(x.get_editor_property("material_slot_name")) == "head_LOD1_shader_shader")
    epic = inst.get_base_material()
    if not eal.duplicate_asset(epic.get_path_name().split(".")[0], face_parent):
        raise RuntimeError(f"{TAG}: Kopie {face_parent} nicht angelegt")
    print(f"{TAG} Gesichts-Elternmaterial kopiert aus {epic.get_name()}")
fp = unreal.load_asset(face_parent)
print(f"{TAG} Gesicht {fp.get_name()}: {PARAM} {'eingebaut' if tint_einbauen(fp) else 'vorhanden'}")
# 3) Gesichts-Instanzen der Köpfe umhängen (Slots head_LOD1/LOD3/LOD57)
for k in koepfe:
    m = unreal.load_asset(k["asset"])
    for sm in m.get_editor_property("materials"):
        slot = str(sm.get_editor_property("material_slot_name"))
        if not slot.startswith("head_"):
            continue
        mi = sm.get_editor_property("material_interface")
        if not isinstance(mi, unreal.MaterialInstanceConstant):
            print(f"{TAG} {k['row']} {slot}: kein MaterialInstanceConstant ({mi.get_class().get_name() if mi else None})"); fehler += 1; continue
        if mi.get_editor_property("parent") is fp:
            continue
        mel.set_material_instance_parent(mi, fp)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
        print(f"{TAG} {k['row']} {slot}: {mi.get_name()} -> {fp.get_name()}")
print(f"{TAG} {'FAILED' if fehler else 'fertig'}")
