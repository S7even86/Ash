# Alchemiestation (02.11., Kapitel 16, S7even „lager“): den fertig gedeckten Alchemistentisch aus der Demo-Karte des Pakets
# Medieval Alchemist im Lager zu EINEM Modell verschmelzen, ohne Fenster (Commandlet, kein Lager-Editor neben Ash).
#   --liste  (Standard): nur lesen. Je Tisch-Actor (BP_ALchemist_Table_001) die Teile, die auf ihm stehen (Lage innerhalb der
#            Tischfläche, Höhe über der Platte), nach Ash/Saved/lager_alchemytisch.json und ins Log (ASH-ALCHEMIE).
#   --bauen <Nr>: Tisch Nr (Reihenfolge aus --liste) samt Teilen verschmelzen -> /Game/Ash/Items/AlchemyTable/SM_AshAlchemyTable_001
#            im Lager (Nullpunkt = Fußpunkt des Tischs, Materialien bleiben getrennt), Karte wird NICHT gespeichert.
# Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#         -script="G:/Game/Tools/lager_alchemytisch.py [--bauen 1]" -unattended -nullrhi
import json
import sys

import unreal

TAG = "ASH-ALCHEMIE"
KARTE = "/Game/Vendor/MedievalAlchemist/Levels/Old_Alchemist_Composition_001"
TISCH = "BP_ALchemist_Table_001_C"
ORDNER, NAME = "/Game/Ash/Items/AlchemyTable", "SM_AshAlchemyTable_001"
ZIEL = f"{ORDNER}/{NAME}"
args = sys.argv[1:]
bauen = int(args[args.index("--bauen") + 1]) if "--bauen" in args else 0

unreal.EditorLoadingAndSavingUtils.load_map(KARTE)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
alle = [a for a in eas.get_all_level_actors() if a.get_class().get_name() != "WorldSettings"]
tische = [a for a in alle if a.get_class().get_name() == TISCH]
if not tische:
    raise RuntimeError(f"{TAG} kein {TISCH} auf {KARTE}; Klassen: {sorted({a.get_class().get_name() for a in alle})[:40]}")


def bounds(a):
    o, e = a.get_actor_bounds(False)
    return o - e, o + e


ergebnis = []
for i, t in enumerate(tische, 1):
    lo, hi = bounds(t)
    teile = []
    for a in alle:
        if a is t or not a.get_components_by_class(unreal.StaticMeshComponent) or "skull" in a.get_actor_label().lower():
            continue   # Schädel passen nicht nach Ash (Stil), bleiben weg
        alo, ahi = bounds(a)
        mitte = (alo + ahi) * 0.5
        if lo.x - 10 <= mitte.x <= hi.x + 10 and lo.y - 10 <= mitte.y <= hi.y + 10 and alo.z >= lo.z + 20 and alo.z <= hi.z + 160:
            rel = a.get_actor_location() - t.get_actor_location()
            teile.append({"klasse": a.get_class().get_name(), "label": a.get_actor_label(), "rel": [round(rel.x), round(rel.y), round(rel.z)],
                          "actor": a})
    ergebnis.append({"nr": i, "label": t.get_actor_label(), "ort": [round(v) for v in (t.get_actor_location().x, t.get_actor_location().y, t.get_actor_location().z)],
                     "masse": [round(hi.x - lo.x), round(hi.y - lo.y), round(hi.z - lo.z)], "teile": teile, "actor": t, "lo": lo})
    unreal.log_warning(f"{TAG} Tisch {i} {t.get_actor_label()} {ergebnis[-1]['masse']} cm, {len(teile)} Teile: "
                       + ", ".join(sorted({p['klasse'].replace('_001_C', '') for p in teile})))
json.dump([{k: v for k, v in e.items() if k not in ("actor", "lo")} | {"teile": [{k: v for k, v in p.items() if k != "actor"} for p in e["teile"]]}
           for e in ergebnis], open("G:/Game/Ash/Saved/lager_alchemytisch.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if bauen:
    e = ergebnis[bauen - 1]
    eal = unreal.EditorAssetLibrary
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)   # im Commandlet None -> alte Bibliothek
    verschmelzen = sms.merge_static_mesh_actors if sms else unreal.EditorLevelLibrary.merge_static_mesh_actors
    smlib = sms if sms else unreal.EditorStaticMeshLibrary
    if not eal.does_directory_exist(ORDNER):
        eal.make_directory(ORDNER)
    for p in (ZIEL, f"{ORDNER}/SM_{NAME}"):
        if eal.does_asset_exist(p):
            eal.delete_asset(p)
    fuss = unreal.Vector(e["actor"].get_actor_location().x, e["actor"].get_actor_location().y, e["lo"].z)
    einst = unreal.MeshMergingSettings(lod_selection_type=unreal.MeshLODSelectionType.ALL_LODS, merge_physics_data=True,
                                       merge_materials=False, computed_light_map_resolution=False)
    typ = type(einst.get_editor_property("pivot_type"))
    einst.set_editor_property("pivot_type", next(getattr(typ, n) for n in dir(typ) if "CUSTOM" in n.upper()))
    einst.set_editor_property("custom_pivot_location", fuss)
    # Verschmelzen nimmt nur StaticMeshActors: je sichtbares Modell-Bauteil der Blueprint-Actors einen Hilfs-Actor an derselben Stelle
    actors = []
    for q in [e["actor"]] + [p["actor"] for p in e["teile"]]:
        for c in q.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh is None or not c.is_visible() or c.hidden_in_game:
                continue
            tr = c.get_world_transform()
            h = eas.spawn_actor_from_class(unreal.StaticMeshActor, tr.translation, tr.rotation.rotator())
            if h is None:
                raise RuntimeError(f"{TAG} spawn_actor_from_class liefert None im Commandlet ({q.get_actor_label()})")
            h.set_actor_scale3d(tr.scale3d)
            h.static_mesh_component.set_static_mesh(c.static_mesh)
            for i, m in enumerate(c.get_materials()):
                h.static_mesh_component.set_material(i, m)
            h.set_actor_label("AshAlchemyTeil_" + c.static_mesh.get_name())
            actors.append(h)
    unreal.log_warning(f"{TAG} {len(actors)} Modell-Bauteile aus {1 + len(e['teile'])} Actors")
    opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=False, new_actor_label="AshAlchemyMerge", base_package_name=f"{ORDNER}/{NAME[3:]}",
                                              spawn_merged_actor=False, mesh_merging_settings=einst)
    verschmelzen(actors, opt)   # Editor hängt selbst „SM_“ vor den Namen
    doppel = f"{ORDNER}/SM_{NAME}"
    if not eal.does_asset_exist(ZIEL) and eal.does_asset_exist(doppel):
        unreal.AssetToolsHelpers.get_asset_tools().rename_assets([unreal.AssetRenameData(unreal.load_asset(doppel), ORDNER, NAME)])
    if not eal.does_asset_exist(ZIEL):
        raise RuntimeError(f"{TAG} Verschmelzen ergab kein {ZIEL}; Ordner: {eal.list_assets(ORDNER, True, False)}")
    sm = unreal.load_asset(ZIEL)
    if smlib.get_simple_collision_count(sm) == 0:
        smlib.add_simple_collisions(sm, unreal.ScriptCollisionShapeType.BOX)
    eal.save_loaded_asset(sm, only_if_is_dirty=False)
    b = sm.get_bounding_box()
    unreal.log_warning(f"{TAG} gebaut {ZIEL}: {b.min.x:.0f}..{b.max.x:.0f} x {b.min.y:.0f}..{b.max.y:.0f} x {b.min.z:.0f}..{b.max.z:.0f} cm, "
                       f"{len(sm.get_editor_property('static_materials'))} Materialplätze, {len(actors)} Actors")
