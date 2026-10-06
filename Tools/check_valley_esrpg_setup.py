"""ESRPG-Voraussetzungen im Brushify-Tal (06.10. Nachtplan; Quelle docs/reference/esrpg-v4-doku.md Bauen 3.3, Foliage 3.4,
Schritte/Oberflächen, Wasser). Nur lesend, Editor offen, kein Play. Meldet je Punkt ok/FEHLER und PASSED/FAILED:
 A. Bauen: jeder Landschafts-Teil (LandscapeProxy) trägt den Actor-Tag IsLandscape und erzeugt Überlappungs-Ereignisse.
 B. Fällbare Bäume / Sammel-Foliage (FT_AshTree_*, FT_AshCollectable_*): Kollisionsprofil StaticFoliage, Tausch-Komponente ist
    Kind von BP_InstancedComponent_Base, nur-Server-Spawn an (Bäume/Ressourcen sind replizierte Actors), Sichtweite > 6000 cm
    bei Bäumen (0 = unbegrenzt).
 C. Oberflächen: Physik-Material je Landschafts-Ebene und dessen Oberflächentyp (ESRPG: Grass, Sand, Rock, Wood, Flesh, Water);
    ohne -> Schritte/Treffer klingen nach "Default". Nur Bericht (Hinweis, kein FEHLER).
 D. Wasser: Fluss/Seen (Water-Plugin) – Objekttyp und Antwort auf die ESRPG-Kanäle WaterTrace (Kanal 5) und Water (Kanal 6);
    Hinweis, kein FEHLER (Schwimmen/Trinken laufen über AshWater-Bereiche, die eigens geprüft werden).
Aufruf: ue_remote.py "G:/Game/Tools/check_valley_esrpg_setup.py" --project Ash"""
import unreal

TAG = "ASH-ESRPGSETUP"
MAP = "/Game/Ash/World/Maps/L_AshValley"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
errs, notes = [], []


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def gp(o, *names):
    for n in names:
        try:
            return o.get_editor_property(n)
        except Exception:
            pass
    return None


# A. Bauen auf der Landschaft (World Partition: Landschafts-Teile laden, sonst fehlen sie in der Liste)
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs() if "Landscape" in str(d.get_editor_property("native_class"))])
lands = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]
for a in lands:
    tags = [str(t) for t in a.tags]
    ov = gp(a, "generate_overlap_events", "b_generate_overlap_events")
    print(f"{TAG} A {a.get_class().get_name()} {a.get_actor_label()}: Tags {tags}, Überlappung {ov}")
    if "IsLandscape" not in tags or ov is not True:
        err(f"A Bauen: {a.get_actor_label()} – Tag IsLandscape {'IsLandscape' in tags}, Überlappung {ov}")

# B. Foliage-Typen
BASE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/InstancedComponents/BP_InstancedComponent_Base")
BASE_C = BASE.generated_class() if BASE else None
ar = unreal.AssetRegistryHelpers.get_asset_registry()
_palm = unreal.load_asset("/Game/EasySurvivalRPG/FoliageType/FT_Palm_001")
TREE_PROFILE = str(_palm.get_editor_property("body_instance").get_editor_property("collision_profile_name")) if _palm else "BlockAll"
for a in sorted(ar.get_assets_by_path("/Game/Ash/Items/Resources", False), key=lambda x: str(x.asset_name)):
    n = str(a.asset_name)
    if not (n.startswith("FT_AshTree_") or n.startswith("FT_AshCollectable_")):
        continue
    ft = unreal.load_asset(str(a.package_name))
    body = gp(ft, "body_instance")
    prof = str(body.get_editor_property("collision_profile_name")) if body else None
    comp = gp(ft, "component_class")
    child = bool(comp and BASE_C and unreal.MathLibrary.class_is_child_of(comp, BASE_C))
    flags = {}
    if comp:
        cdo = unreal.get_default_object(comp)
        for k in ("OnlyServerSpawn", "SpawnOnServerOnly", "SpawnOnDedicatedServer", "CanBeHidden"):
            v = gp(cdo, k)
            if v is not None:
                flags[k] = v
    cull = gp(ft, "cull_distance")
    cmax = cull.max if cull is not None else None
    print(f"{TAG} B {n}: Profil {prof}, Komponente {comp.get_name() if comp else None} (Kind von Base {child}), {flags}, Sichtweite max {cmax}")
    # Sammel-Foliage: StaticFoliage (Tausch in Spielernähe). Bäume: wie ESRPGs eigener Baum (FT_Palm_001 = BlockAll), denn
    # StaticFoliage ignoriert Spielfiguren (man liefe durch); Bäume tauschen erst beim Axtschlag (Doku 3.4)
    want = TREE_PROFILE if n.startswith("FT_AshTree_") else "StaticFoliage"
    if prof != want:
        err(f"B {n}: Kollisionsprofil {prof} statt {want}")
    if not child:
        err(f"B {n}: Tausch-Komponente fehlt oder ist kein Kind von BP_InstancedComponent_Base")
    server = flags.get("OnlyServerSpawn", flags.get("SpawnOnServerOnly"))
    if server is False:
        err(f"B {n}: nur-Server-Spawn aus (im Koop doppelte Actors)")
    if server is None:
        notes.append(f"B {n}: kein nur-Server-Schalter gefunden")
    if flags.get("CanBeHidden") is True and n.startswith("FT_AshTree_"):
        err(f"B {n}: CanBeHidden an (Bäume sollen nicht versteckbar sein)")
    if n.startswith("FT_AshTree_") and cmax not in (None, 0) and cmax <= 6000:
        err(f"B {n}: Sichtweite {cmax} cm (Bäume > 6000)")

# C. Oberflächen der Landschafts-Ebenen
seen = set()
names = set(str(x) for a in lands if type(a) is unreal.Landscape for x in a.get_target_layer_names())
print(f"{TAG} C Ziel-Ebenen der Landschaft: {sorted(names)}")
for li in unreal.ObjectIterator(unreal.LandscapeLayerInfoObject):
    if str(gp(li, "layer_name")) in names and li.get_path_name() not in seen:
        seen.add(li.get_path_name())
        pm = gp(li, "phys_material")
        st = gp(pm, "surface_type") if pm else None
        print(f"{TAG} C Ebene {gp(li, 'layer_name')}: Physik-Material {pm.get_name() if pm else None}, Oberfläche {st}")
        if pm is None:
            notes.append(f"C Ebene {gp(li, 'layer_name')}: kein Physik-Material")
mat = gp(lands[0], "landscape_material") if lands else None
print(f"{TAG} C Landschafts-Material {mat.get_path_name() if mat else None}, Ebenen mit Info {len(seen)}")

# D. Wasser-Kanäle
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.WaterBody):
        c = a.get_water_body_component()
        ot = c.get_collision_object_type()
        ch = {n: getattr(unreal.CollisionChannel, n) for n in dir(unreal.CollisionChannel) if n.startswith("ECC_WATER")}
        r = {n: c.get_collision_response_to_channel(v) for n, v in ch.items()}
        r5 = r.get("ECC_WATER_TRACE")
        r6 = {k: v for k, v in r.items() if k != "ECC_WATER_TRACE"}
        print(f"{TAG} D {a.get_actor_label()}: Objekttyp {ot}, WaterTrace {r5}, Water {r6}, Kollision {c.get_collision_enabled()}")
        if r5 == unreal.CollisionResponseType.ECR_IGNORE:
            notes.append(f"D {a.get_actor_label()}: ignoriert WaterTrace (ESRPG-Wassererkennung trifft das Gewässer nicht)")

for t in notes:
    print(f"{TAG} HINWEIS {t}")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler, {len(notes)} Hinweise)")
