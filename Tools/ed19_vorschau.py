# ed19 (12.11.): BP_CharacterView (Inventar-Vorschau) - Aufnahme-Einstellungen setzen. Aufruf: hm_ue.sh "G:/Game/Tools/ed19_vorschau.py <Versuch>|speichern"
# Versuche stehen in V (Name -> Python-Code mit cap = SceneCaptureComponent2D-Vorlage). Nichts wird gespeichert ausser mit "speichern".
import sys
import unreal

TAG = "ED19"
MODUS = sys.argv[1] if len(sys.argv) > 1 else "lesen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
PFAD = "/Game/Ash/Core/Others/BP_CharacterView"
bp = unreal.load_asset(PFAD)
if MODUS == "speichern":
    print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_asset(PFAD, only_if_is_dirty=False))
    raise SystemExit
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
cap = next(o for o in (lib.get_object(lib.get_data(h)) for h in sds.k2_gather_subobject_data_for_blueprint(bp)) if isinstance(o, unreal.SceneCaptureComponent2D))
SCS = unreal.SceneCaptureSource
if MODUS == "ldr":      # Aufnahme wie das Spiel: mit Nachbearbeitung, Tonemap, Belichtung
    cap.set_editor_property("capture_source", SCS.SCS_FINAL_COLOR_LDR)
    cap.set_editor_property("show_flag_settings", [])
elif MODUS == "hdr_basis":   # Ausgangszustand (Rueckweg): HDR-Szenenfarbe, Show-Flags wie im Original
    cap.set_editor_property("capture_source", SCS.SCS_SCENE_COLOR_HDR)
    aus = "Fog VolumetricFog Decals Atmosphere Landscape Particles InstancedFoliage InstancedGrass InstancedStaticMeshes Paper2DSprites TextRender Bloom EyeAdaptation ToneCurve AmbientOcclusion DynamicShadows AmbientCubemap DistanceFieldAO LightShafts ReflectionEnvironment ScreenSpaceReflections TexturedLightProfiles PostProcessing Game LightFunctions".split()
    fl = []
    for n, v in [(n, False) for n in aus[:11]] + [("TemporalAA", True)] + [(n, False) for n in aus[11:]]:
        f = unreal.EngineShowFlagsSetting(); f.set_editor_property("show_flag_name", n); f.set_editor_property("enabled", v); fl.append(f)
    cap.set_editor_property("show_flag_settings", fl)
if MODUS == "haar":     # Haar-Strähnen in der Szenenaufnahme: Gruppen-LOD-Bias -7 (immer feinstes LOD) + Neuaufbau der Bindung
    sys.path.insert(0, "G:/Game/Tools")
    import bt_dsl
    from editor_toolset.toolsets.blueprint import BlueprintTools as BT

    def block(vs):
        if not vs:
            return ""
        v = vs[0]
        return (f"  (bind _c{v} (Utilities|Casting|CastToGroomComponent (Variables|Default|Get{v}Component))\n"
                f"    (:then\n"
                f"      (Utilities|Array|SetArrayElem (Class|GroomComponent|GetGroomGroupsDesc _c{v}) 0 (Utilities|Struct|MakeHairGroupDesc :LODBias -7.0) true)\n"
                f"      (Groom|SetBindingAsset _c{v} (Class|GroomComponent|GetBindingAsset _c{v}))\n"
                + block(vs[1:]) +
                f"    )\n"
                f"    (:CastFailed\n" + block(vs[1:]) + f"    ))\n")
    code = "(fn GroomLodFrei ()\n" + block(("Hair", "Beard", "Eyebrows")) + ")"
    print(TAG, bt_dsl.write_fn(bp, "GroomLodFrei", (), code, muss=("SetArrayElem", "SetBindingAsset")))
    g = BT.get_graph(bp, "Load Customization")
    if "GroomLodFrei" not in str(BT.read_graph_dsl(g)):
        alle = BT.find_nodes(g, "")
        so = [k for k, i in zip(alle, BT.get_node_infos(alle)) if "ShowOnlyActorComponents" in str(getattr(i, "type_id", ""))]
        assert len(so) == 1, len(so)
        inf = BT.get_node_infos(so)[0]
        then = next(p for p in inf.output_pins if str(p.name) == "then")
        assert len(list(then.connected_pins)) == 0
        neu = BT.get_node_infos([BT.create_node(g, "CallFunction|GroomLodFrei", unreal.IntPoint(4000, 600))])[0]
        BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")).pin_id)
        print(TAG, "eingehaengt", "GroomLodFrei" in str(BT.read_graph_dsl(g)))
    BT.compile_blueprint(bp)
    print(TAG, "Fehler", bt_dsl.compile_errors("BP_CharacterView")[0][-3:])
if MODUS == "persist":   # Aufnahme behaelt Ansichts-Zustand (noetig fuer Haar-Strähnen, Voxel-Rueckmeldung)
    cap.set_editor_property("always_persist_rendering_state", sys.argv[2] == "an")
    print(TAG, "persist", cap.get_editor_property("always_persist_rendering_state"))
if MODUS == "modus":    # Primitive-Modus: legacy | alle | liste
    cap.set_editor_property("primitive_render_mode", {"legacy": unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES, "alle": unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES, "liste": unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST}[sys.argv[2]])
    print(TAG, "modus", cap.get_editor_property("primitive_render_mode"))
if MODUS == "licht":     # Licht der Vorschau: Lichtkanal 1 (dort liegt die Figur) und Helligkeit argv[2]
    lt = next(o for o in (lib.get_object(lib.get_data(h)) for h in sds.k2_gather_subobject_data_for_blueprint(bp)) if isinstance(o, unreal.PointLightComponent))
    ch = lt.get_editor_property("lighting_channels"); ch.set_editor_property("channel1", True); lt.set_editor_property("lighting_channels", ch)
    lt.set_editor_property("intensity", float(sys.argv[2]))
    print(TAG, "licht", lt.get_editor_property("lighting_channels"), lt.get_editor_property("intensity"))
print(TAG, MODUS, cap.get_editor_property("capture_source"), len(cap.get_editor_property("show_flag_settings")))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
