# 28.10. Tränke in drei Stufen (S7even: Stufe 1 Phiole, Stufe 2 „Kugel mit Hals“, Stufe 3 „runde Flasche“, je rot/blau/grün; dazu
# Essenz und leere Glasflasche). Baut aus den Flaschen-BPs von Medieval Alchemist (Vendor/MedievalAlchemist) je Trank ein festes Modell:
# BP kurz neben der Karte spawnen, auf Zielhöhe skalieren, Glas + Flüssigkeit + Korken + Etikett zu einem StaticMesh zusammenführen
# (Drehpunkt unten mittig), eigenes Flüssigkeits-Material (Kind von MI_Glassware_Liquid_001) mit der Farbe des Tranks.
# Ziel: /Game/Ash/Items/Potions/<Trank>/SM_Ash<Trank>_001 und MI_Ash<Trank>_Liquid (Ordner S7even 28.10.).
# Aufruf: ue_remote.py "G:/Game/Tools/traenke_bauen.py [Trank,Trank]" --project Ash   (kein Play; speichert nur die neuen Dateien)
import sys
import unreal

TAG = "ASH-TRAENKE"
QUELLE = "/Game/Vendor/MedievalAlchemist/Meshes/"
ZIEL = "/Game/Ash/Items/Potions/"
LIQ = "/Game/Vendor/MedievalAlchemist/Materials/Meshspecific/MI_Glassware_Liquid_001"
FARBEN = {  # Flüssigkeit unten, oben (linear), Deckkraft unten, oben
    "rot": ((0.30, 0.0, 0.01), (0.80, 0.04, 0.03), 1.0, 0.8),
    "blau": ((0.0, 0.03, 0.32), (0.08, 0.32, 0.85), 1.0, 0.8),
    "gruen": ((0.02, 0.18, 0.02), (0.25, 0.62, 0.08), 1.0, 0.8),
    "essenz": ((0.55, 0.50, 0.30), (0.92, 0.90, 0.74), 0.55, 0.35),
}
# Trank: (Flaschen-BP, Farbe oder None = leer, Zielhöhe cm)
TRAENKE = {
    "RedDrink": ("BP_Vial_001", "rot", 12), "BlueDrink": ("BP_Vial_001", "blau", 12), "HerbalDrink": ("BP_Vial_001", "gruen", 12),
    "HealthPotion_2": ("BP_Bottle_003", "rot", 18), "StaminaPotion_2": ("BP_Bottle_003", "blau", 18),
    "FortifiedHerbalDrink": ("BP_Bottle_003", "gruen", 18),
    "HealthPotion_3": ("BP_Bottle_001", "rot", 22), "StaminaPotion_3": ("BP_Bottle_001", "blau", 22), "HerbalPotion_3": ("BP_Bottle_001", "gruen", 22),
    "DistilledEssence": ("BP_Bottle_002", "essenz", 14), "WaterJar": ("BP_Bottle_003", None, 20),
}
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
nur = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else list(TRAENKE)


def teile(actor):
    return [c for c in actor.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]


def huelle(actor):
    # Hülle aus den Bauteilen (die Actor-Hülle enthält eine leere Wurzel und meldet 256 cm)
    lo, hi = [1e9] * 3, [-1e9] * 3
    for c in teile(actor):
        o, e, _ = unreal.SystemLibrary.get_component_bounds(c)
        for i, (m, x) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
            lo[i], hi[i] = min(lo[i], m - x), max(hi[i], m + x)
    return lo, hi


def fluessig_mi(name, farbe):
    pfad = f"{ZIEL}{name}/MI_Ash{name}_Liquid"
    mi = unreal.load_asset(pfad) if eal.does_asset_exist(pfad) else tools.create_asset(
        f"MI_Ash{name}_Liquid", f"{ZIEL}{name}", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel = unreal.MaterialEditingLibrary
    mi.set_editor_property("parent", unreal.load_asset(LIQ))
    u, o, du, do = FARBEN[farbe]
    mel.set_material_instance_vector_parameter_value(mi, "Color_Bottom", unreal.LinearColor(*u, 1.0))
    mel.set_material_instance_vector_parameter_value(mi, "Color_Top", unreal.LinearColor(*o, 1.0))
    mel.set_material_instance_scalar_parameter_value(mi, "Opacity Bottom", du)
    mel.set_material_instance_scalar_parameter_value(mi, "Opacity Top", do)
    mel.set_material_instance_scalar_parameter_value(mi, "Bubbling_Intensity", 0.0)   # wie im BP: Blasen schieben die Oberfläche durchs Glas
    mel.update_material_instance(mi)
    return mi


fertig = []
for name in nur:
    bp, farbe, hoehe = TRAENKE[name]
    act = eas.spawn_actor_from_class(unreal.load_asset(QUELLE + bp).generated_class(), unreal.Vector(0, 0, 0))
    try:
        if farbe is None:   # leere Glasflasche: ohne Flüssigkeit und ohne Etikett
            for c in teile(act):
                if "liquid" in c.static_mesh.get_name().lower() or "Tag" in c.static_mesh.get_name():
                    c.destroy_component(c)
        lo, hi = huelle(act)
        s = hoehe / (hi[2] - lo[2])
        act.set_actor_scale3d(unreal.Vector(s, s, s))
        lo, hi = huelle(act)
        # Boden-Mitte auf den Ursprung: der zusammengeführte Drehpunkt liegt dann unten mittig
        act.set_actor_location(act.get_actor_location() - unreal.Vector((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]), False, False)
        ms = unreal.MeshMergingSettings()
        ms.set_editor_property("merge_materials", False)
        ms.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
        opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=False, spawn_merged_actor=False,
                                                  base_package_name=f"{ZIEL}{name}/Ash{name}_001", mesh_merging_settings=ms)
        # Zusammenführen nimmt nur StaticMeshActors: je Bauteil einen mit gleicher Lage, Modell und Materialien
        hilfe = []
        for c in teile(act):
            h = eas.spawn_actor_from_class(unreal.StaticMeshActor, c.get_world_location(), c.get_world_rotation())
            h.set_actor_scale3d(c.get_world_scale())
            hc = h.static_mesh_component
            hc.set_static_mesh(c.static_mesh)
            for i, m in enumerate(c.get_materials()):
                # der BP legt beim Spawnen vorübergehende Material-Kopien (MID_…) an – die echte Vorlage einsetzen
                hc.set_material(i, m.get_editor_property("parent") if isinstance(m, unreal.MaterialInstanceDynamic) else m)
            hilfe.append(h)
        if eal.does_asset_exist(f"{ZIEL}{name}/SM_Ash{name}_001"):   # eigenes Modell neu bauen
            eal.delete_asset(f"{ZIEL}{name}/SM_Ash{name}_001")
        try:
            sms.merge_static_mesh_actors(hilfe, opt)
        finally:
            for h in hilfe:
                eas.destroy_actor(h)
        mesh = unreal.load_asset(f"{ZIEL}{name}/SM_Ash{name}_001")
        if mesh is None:
            raise RuntimeError(f"{TAG} {name}: Zusammenführen ergab kein Modell")
        if farbe:
            mi = fluessig_mi(name, farbe)
            for i, m in enumerate(mesh.get_editor_property("static_materials")):
                if m.material_interface is None or "Liquid" in m.material_interface.get_name() or m.material_interface.get_name() == "WorldGridMaterial":
                    mesh.set_material(i, mi)
        sms.remove_collisions(mesh)
        sms.add_simple_collisions(mesh, unreal.ScriptingCollisionShapeType.BOX)
        b = mesh.get_bounding_box()
        print(f"{TAG} {name}: {bp} {farbe} {b.max.z - b.min.z:.1f} cm hoch, {max(b.max.x - b.min.x, b.max.y - b.min.y):.1f} breit, "
              f"Materialien {[m.material_interface.get_name() if m.material_interface else None for m in mesh.get_editor_property('static_materials')]}")
        fertig.append(name)
    finally:
        eas.destroy_actor(act)
for p in [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]:
    if p.startswith(ZIEL):
        print(f"{TAG} gespeichert {p.split('/')[-1]}: {eal.save_asset(p, only_if_is_dirty=False)}")
# Die Hilfs-Actors markieren die offene Karte als geändert, obwohl danach nichts bleibt – die Karte wird nicht gespeichert
print(f"{TAG} fertig: {fertig}; Karten ungespeichert (nur Hilfs-Actors, nicht speichern nötig) {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}")
