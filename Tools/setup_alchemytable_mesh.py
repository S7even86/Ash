# Alchemiestation Schritt 1 (02.11., Kapitel 16, S7even: Demo-Tisch „schon mal ganz gut, aber unsere Holzfarben, unsere Trankflaschen
# und Phiolen“): baut aus dem gedeckten Demo-Tisch des Pakets Medieval Alchemist EIN Modell /Game/Ash/Items/AlchemyTable/SM_AshAlchemyTable_001.
#  Quelle: Ash/Saved/lager_alchemytisch_parts.json (Tools/lager_alchemytisch_export.py, 129 Modell-Bauteile mit Lage relativ zum Tischfuß).
#  Tausch: Tischholz (MI_Alchemist_Table_001) -> unser Holz wie an der Schneiderbank (Brushify MI_Wood_LightPlain);
#          Paket-Flaschen -> unsere Tränke (gleicher Fußpunkt, auf die Höhe der Demo-Flasche skaliert), Reagenzgläser im Ständer -> unsere Phiolen;
#          die zwei Flaschen, die in der Demo vor der Tischkante hingen, fallen weg. Materialien bleiben getrennt (kein Zusammenbacken).
#  Hilfs-Actors werden nach dem Verschmelzen gelöscht, die Karte wird nicht gespeichert. Wiederholbar (ersetzt das Modell).
# Aufruf (Ash-Editor offen, kein Play, Paketteile kopiert): ue_remote.py "G:/Game/Tools/setup_alchemytable_mesh.py" --timeout 600
import json

import unreal

TAG = "ASH-ALCHEMIE"
V = "/Game/Vendor/MedievalAlchemist/"
HOLZ = "/Game/Vendor/Brushify/DesignPacks/MasterMaterial/Presets/Wood/MI_Wood_LightPlain"
ORDNER, NAME = "/Game/Ash/Items/AlchemyTable", "SM_AshAlchemyTable_001"
ZIEL = f"{ORDNER}/{NAME}"
P = "/Game/Ash/Items/Potions/"
# Demo-Flaschen-Actor -> unser Trank (Reihenfolge im JSON: BP_Glassware_003, _4 = runde Flasche Stufe 3; _004, _14 = Essenz;
# _10, _11, _12, _13, _7, _17, BP_Bottle_32 = Kugel mit Hals Stufe 2; BP_Glassware_008 = Wasserkrug-Form)
TAUSCH = {
    "BP_Glassware_003": "HealthPotion_3", "BP_Glassware_4": "StaminaPotion_3",
    "BP_Glassware_004": "DistilledEssence", "BP_Glassware_14": "DistilledEssence",
    "BP_Glassware_10": "HealthPotion_2", "BP_Glassware_11": "StaminaPotion_2", "BP_Glassware_12": "FortifiedHerbalDrink",
    "BP_Glassware_13": "HealthPotion_2", "BP_Glassware_7": "HerbalPotion_3", "BP_Glassware_17": "StaminaPotion_2", "BP_Bottle_32": "FortifiedHerbalDrink",
    "BP_Glassware_008": "WaterJar",
}
PHIOLEN = ["RedDrink", "BlueDrink", "HerbalDrink", "RedDrink"]   # die vier Reagenzgläser im Ständer (BP_Glassware_16), von vorn nach hinten
WEG = {"BP_Bottle_003", "BP_Bottle_004"}                          # hingen in der Demo vor der Kante
GLAS_IM_STAENDER = "SM_Glassware_008"

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
eal = unreal.EditorAssetLibrary
inst = json.load(open("G:/Game/Ash/Saved/lager_alchemytisch_parts.json", encoding="utf-8"))
holz = unreal.load_asset(HOLZ)
if holz is None:
    raise RuntimeError(f"{TAG}: Holz {HOLZ} fehlt")
idx = {}   # Modell-/Materialname -> Pfad im Paket
for p in eal.list_assets(V, True, False):
    idx.setdefault(p.split("/")[-1].split(".")[0], p.split(".")[0])


def mat(name):
    if not name or name == "WorldGridMaterial":
        return None
    kern = name.replace("MID_", "").rsplit("_0", 1)[0] if name.startswith("MID_") else name
    if kern not in idx:
        raise RuntimeError(f"{TAG}: Material {name} ({kern}) nicht im Paket")
    return unreal.load_asset(idx[kern])


BASIS = unreal.Vector(0, 0, 20000)   # weit oben, stört die Testkarte nicht
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("AshAlchemyTeil"):
        eas.destroy_actor(a)
actors = []


def setzen(mesh, loc, rot, scale, label):
    a = eas.spawn_actor_from_object(mesh, BASIS + unreal.Vector(*loc), unreal.Rotator(*rot))
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label("AshAlchemyTeil_" + label)
    actors.append(a)
    return a


def trank(name, vorbild_bounds, yaw, label):
    """Unser Trank-Modell (Fuß unten Mitte) auf Lage und Höhe der Demo-Flasche."""
    sm = unreal.load_asset(f"{P}{name}/SM_Ash{name}_001")
    if sm is None:
        raise RuntimeError(f"{TAG}: Trank {name} fehlt")
    lo, hi = vorbild_bounds
    h_eigen = sm.get_bounding_box().max.z - sm.get_bounding_box().min.z
    s = (hi.z - lo.z) / h_eigen
    setzen(sm, ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z), (0, yaw, 0), (s, s, s), name)


phiole_nr = 0
gruppen = {}
for i in inst:
    gruppen.setdefault(i["actor"], []).append(i)
for actor, teile in gruppen.items():
    if actor in WEG:
        continue
    if actor in TAUSCH or actor == "BP_Glassware_16":
        # Hülle der Glasteile je Flasche (ohne Korken/Etikett) aus Hilfs-Actors ablesen, dann durch unseren Trank ersetzen
        for t in teile:
            ist_glas = t["mesh"].startswith("SM_Glassware") and "liquid" not in t["mesh"] and "Support" not in t["mesh"]
            if actor == "BP_Glassware_16" and t["mesh"] != GLAS_IM_STAENDER and not t["mesh"].startswith("SM_Glassware_Support"):
                continue   # Reagenzglas-Flüssigkeit, Etiketten, Korken fallen weg
            if actor in TAUSCH and not ist_glas:
                continue   # Flüssigkeit, Korken, Etikett der Paket-Flasche fallen weg
            sm = unreal.load_asset(idx[t["mesh"]])
            if t["mesh"].startswith("SM_Glassware_Support"):
                a = setzen(sm, t["loc"], t["rot"], t["scale"], t["mesh"])
                for k, m in enumerate(t["mats"]):
                    if mat(m):
                        a.static_mesh_component.set_material(k, mat(m))
                continue
            probe = setzen(sm, t["loc"], t["rot"], t["scale"], "probe")
            o, e = probe.get_actor_bounds(True)
            lo, hi = o - e - BASIS, o + e - BASIS
            eas.destroy_actor(probe)
            actors.remove(probe)
            if actor == "BP_Glassware_16":
                name, phiole_nr = PHIOLEN[phiole_nr % len(PHIOLEN)], phiole_nr + 1
            else:
                name = TAUSCH[actor]
            trank(name, (lo, hi), t["rot"][2], name)
        continue
    for t in teile:
        sm = unreal.load_asset(idx[t["mesh"]])
        if sm is None:
            raise RuntimeError(f"{TAG}: {t['mesh']} fehlt in Ash (Kopie aus dem Lager?)")
        a = setzen(sm, t["loc"], t["rot"], t["scale"], t["mesh"])
        for k, m in enumerate(t["mats"]):
            neu = holz if m == "MI_Alchemist_Table_001" else mat(m)
            if neu:
                a.static_mesh_component.set_material(k, neu)
unreal.log_warning(f"{TAG} {len(actors)} Hilfs-Actors gesetzt")

if not eal.does_directory_exist(ORDNER):
    eal.make_directory(ORDNER)
for p in (ZIEL, f"{ORDNER}/SM_{NAME}"):
    if eal.does_asset_exist(p):
        eal.delete_asset(p)
einst = unreal.MeshMergingSettings(lod_selection_type=unreal.MeshLODSelectionType.ALL_LODS, merge_physics_data=True,
                                   merge_materials=False, computed_light_map_resolution=False)
typ = type(einst.get_editor_property("pivot_type"))
einst.set_editor_property("pivot_type", next(getattr(typ, n) for n in dir(typ) if "CUSTOM" in n.upper()))
einst.set_editor_property("custom_pivot_location", BASIS)
opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, new_actor_label="AshAlchemyMerge", base_package_name=f"{ORDNER}/{NAME[3:]}",
                                          spawn_merged_actor=False, mesh_merging_settings=einst)
sms.merge_static_mesh_actors(actors, opt)   # Editor hängt selbst „SM_“ vor den Namen
doppel = f"{ORDNER}/SM_{NAME}"
if not eal.does_asset_exist(ZIEL) and eal.does_asset_exist(doppel):
    unreal.AssetToolsHelpers.get_asset_tools().rename_assets([unreal.AssetRenameData(unreal.load_asset(doppel), ORDNER, NAME)])
for a in list(actors):
    try:
        eas.destroy_actor(a)
    except Exception:
        pass
if not eal.does_asset_exist(ZIEL):
    raise RuntimeError(f"{TAG}: Verschmelzen ergab kein {ZIEL}; Ordner: {eal.list_assets(ORDNER, True, False)}")
sm = unreal.load_asset(ZIEL)
sms.remove_collisions(sm)
sms.add_simple_collisions(sm, unreal.ScriptCollisionShapeType.BOX)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
b = sm.get_bounding_box()
print(f"{TAG} gebaut {ZIEL}: {b.min.x:.0f}..{b.max.x:.0f} x {b.min.y:.0f}..{b.max.y:.0f} x {b.min.z:.0f}..{b.max.z:.0f} cm, "
      f"{len(sm.get_editor_property('static_materials'))} Materialplätze, {sm.get_num_triangles(0)} Dreiecke")
