# Prüfung Paket 2 (Haare der MetaHuman-Spielfigur), läuft im Editor über Tools/ue_remote.py:
# startet Play, prüft nach 10 s jede BP_AshPlayerCharacter-Figur in jeder Welt und beendet Play wieder.
#   1. Gesicht: Die groben Stufen (head_LOD3, head_LOD57) tragen die Haut der Stufe 0 (head_LOD1). Epic malt ab Original-LOD2
#      die Frisur in die Haut (für Haar-Karten/Helm); wir zeigen auf allen Stufen echte Haare -> sonst doppelte Haare.
#   2. Haare tragen die Creator-Materialien aus Epics BP_MH_Ash_M (MI_WI_*).
#   3. LOD-Synchronisierung: Haar-Zuordnung (1,1,1,1) – echte Haare auf allen Stufen (Karten/Helm wirkten anders);
#      keine Figur auf eine Stufe festgehalten (ForcedLOD -1 = Automatik).
# Ergebnis im Log: "ASH-HAIRCHECK PASSED" oder "ASH-HAIRCHECK FAILED: ..." (Befund Test Woche 3, 30.09.)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-HAIRCHECK: Play läuft schon")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
epic = {}
for h in sds.k2_gather_subobject_data_for_blueprint(unreal.load_asset("/Game/MetaHumans/MH_Ash_M/BP_MH_Ash_M")):
    o = lib.get_object(lib.get_data(h))
    if isinstance(o, unreal.GroomComponent) and o.get_editor_property("groom_asset"):
        epic["MH_" + o.get_name().replace("_GEN_VARIABLE", "")] = [m.get_path_name() if m else None for m in o.get_editor_property("override_materials")]
cls = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "done": False}


def source(m):
    """Zur Laufzeit legt das MetaHuman-Bauteil dynamische Kopien (MID_…) an – verglichen wird deren Vorlage."""
    return m.get_editor_property("parent") if isinstance(m, unreal.MaterialInstanceDynamic) else m


def check(ch):
    errs = []
    face = [c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "MH_Face"][0]
    skin0 = source(face.get_material(face.get_material_index("head_LOD1_shader_shader")))
    for slot in ("head_LOD3_shader_shader", "head_LOD57_shader_shader"):
        m = source(face.get_material(face.get_material_index(slot)))
        if m != skin0:
            errs.append(f"{slot}={m.get_name() if m else None}")
    for gc in ch.get_components_by_class(unreal.GroomComponent):
        want = epic.get(gc.get_name())
        have = [gc.get_material(i).get_path_name() if gc.get_material(i) else None for i in range(gc.get_num_materials())]
        if want is not None and have[:len(want)] != want:
            errs.append(f"{gc.get_name()} Materialien={[p.split('.')[-1] if p else None for p in have]}")
    for sync in ch.get_components_by_class(unreal.LODSyncComponent):
        bad = [str(k) for k, v in sync.custom_lod_mapping.items() if tuple(v.mapping) != (1, 1, 1, 1)]
        if bad:
            errs.append(f"Zuordnung falsch: {bad}")
        if sync.forced_lod != -1:  # keine festgehaltene Stufe mehr (verdeckte die Ursache, entfernt 30.09.)
            errs.append(f"ForcedLOD={sync.forced_lod} (lokal: {ch.is_locally_controlled()})")
    return errs


def tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["done"]:
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    if st["t"] > 10.0:
        errs, n = [], 0
        for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
            for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
                n += 1
                errs += [f"{w.get_name()[:12]}/{ch.get_name()}: {e}" for e in check(ch)]
        print("ASH-HAIRCHECK geprüfte Figuren:", n)
        print("ASH-HAIRCHECK " + ("PASSED" if n and not errs else "FAILED: " + (" | ".join(errs) if errs else "keine Figur gefunden")))
        st["done"] = True
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-HAIRCHECK gestartet")
