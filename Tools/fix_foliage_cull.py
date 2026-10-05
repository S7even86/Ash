"""Sichtweiten der Foliage im neuen Tal (04.10.): Die kopierten ESRPG-Vorlagen (FT_Flowers_001/FT_Grass_001) blenden schon ab 48 m aus
und Büsche werfen keinen Schatten -> Tal wirkt aus der Ferne leer (Brushify-Demo: bis ~1 km). Setzt je Typ Ausblend-Abstand und Schatten,
lädt alle Foliage-Teile, damit die platzierten Bauteile mitziehen, speichert. Dazu Höhennebel auf Demo-Niveau (0,037 -> 0,022).
Aufruf: ue_remote.py "G:/Game/Tools/fix_foliage_cull.py" --project Ash --timeout 900"""
import unreal

R = "/Game/Ash/Items/Resources/"
V = "/Game/Ash/World/Regions/Valley/"
eal = unreal.EditorAssetLibrary
_w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not _w.get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):   # altes Tal (Archiv) – nie die Brushify-Karte (Review 05.10.)
    raise RuntimeError(f"ASH-CULL: nur für L_AshValley_Alt, offen ist {_w.get_path_name()}")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()])
# Typ-Muster: (Ausblenden von, bis in m, Schatten)
RULES = [("FT_AshCollectable_Bush_", 200, 250, True), ("FT_AshCollectable_", 60, 80, False),
         ("FT_Tal_B_Rock_", 320, 400, True), ("FT_Tal_B_Scree_", 110, 150, True), ("FT_Tal_B_Pebbles_", 30, 40, False)]
ar = unreal.AssetRegistryHelpers.get_asset_registry()
names = [str(a.package_name) for a in ar.get_assets_by_path("/Game/Ash/Items/Resources", False) if str(a.asset_name).startswith("FT_AshCollectable_")]
names += [str(a.package_name) for a in ar.get_assets_by_path("/Game/Ash/World/Regions/Valley", False) if str(a.asset_name).startswith("FT_Tal_B_")]
done = []
for p in names:
    n = p.split("/")[-1]
    rule = next((r for r in RULES if n.startswith(r[0])), None)
    if not rule:
        continue
    ft = unreal.load_asset(p)
    ft.modify()
    iv = unreal.Int32Interval()
    iv.min, iv.max = rule[1] * 100, rule[2] * 100
    ft.set_editor_property("cull_distance", iv)
    ft.set_editor_property("cast_shadow", rule[3])
    eal.save_loaded_asset(ft, False)
    done.append(f"{n} {rule[2]} m")
# platzierte Bauteile nachziehen (Foliage-Typ-Änderung erreicht nicht jede Zelle zuverlässig)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
by_mesh = {unreal.load_asset(p).get_editor_property("mesh").get_name(): unreal.load_asset(p) for p in names}
fixed = 0
for ifa in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.InstancedFoliageActor):
    for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        ft = by_mesh.get(m.get_name()) if m else None
        if not ft:
            continue
        cd = ft.get_editor_property("cull_distance")
        if c.get_editor_property("instance_end_cull_distance") != cd.max:
            ifa.modify()
            c.modify()
            c.set_editor_property("instance_start_cull_distance", cd.min)
            c.set_editor_property("instance_end_cull_distance", cd.max)
            c.set_editor_property("cast_shadow", ft.get_editor_property("cast_shadow"))
            fixed += 1
fog = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == "Ash_Hoehennebel"]
for a in fog:
    comp = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
    a.modify()
    comp.modify()
    comp.set_editor_property("fog_density", 0.022)
print("ASH-CULL", done, "Bauteile nachgezogen", fixed, "Nebel", [a.get_actor_label() for a in fog],
      "gespeichert", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
