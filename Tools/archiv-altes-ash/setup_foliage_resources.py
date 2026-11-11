# Ressourcen als Foliage (02.10.2026, S7even: „wir brauchen die Ressourcen“ – einzeln als Blueprint, viele als Foliage).
# Je Ressource drei Teile unter /Game/Ash/Items/Resources:
#   BP_Ash<Art>_<Name>        Ernte-Blueprint (gibt es schon, Tools/create_resources.py)
#   BP_AshInstanced_<Name>    Tausch-Teil: ESRPG-Instanz-Bauteil (Baum: Kind von BP_InstancedComponent_Tree_Base mit TreeClass,
#                             Sammelobjekt: Kind von BP_InstancedComponent_Collectable mit CollectableActorClass)
#   FT_Ash<Art>_<Name>        Foliage-Typ zum Malen (Kopie des ESRPG-Palmen-/Blumen-Typs: dessen Kollision/Einstellungen,
#                             eigenes Modell, Bauteil-Klasse = Tausch-Teil)
# Der Ernte-Blueprint zeigt mit InstancedComponentClass zurück auf das Tausch-Teil (zum Entfernen/Zurücksetzen der Instanz).
# Erze (BP_AshMine_Copper) bleiben Einzel-Blueprints: ESRPG-Minen haben keinen Foliage-Weg.
# Teile (Aufruf: Tools/ue_remote.py "G:/Game/Tools/setup_foliage_resources.py <teil>" --timeout 600, Editor offen, kein Play):
#   alle     (Vorgabe) alles aus PLAN wie bisher, danach die Baum-Schritte unten
#   baeume   (16.10.) nur die Bäume: neue Fichten (halb/klein) mit grünem Modell + Baum-BP, Tausch-Teile, je Baum-BP ein Foliage-Typ,
#            Foliage-Typ-Einstellungen (Modell = DefaultMesh des Baum-BP, Dichte, Wind bis 15 m, Ausblenden junger Bäume),
#            Wind bis 15 m auch an den Bauteilen der Baum-BPs. Danach baum_setup.py werte + speichern (Leben, Stumpf, Setzling, Beute).
#   pruefen  (16.10.) nur lesen: je FT_AshTree_* Modell = DefaultMesh des Baum-BP, Baum-BP zeigt zurück aufs Tausch-Teil, Kind von BP_AshTree_Base,
#            Wind/Ausblenden wie oben; Abschlusszeile ASH-FOLRES PASSED/FAILED
#   wind     (16.10.) nur Foliage-Typ-Einstellungen + Wind-Grenze der Baum-BPs neu setzen (z. B. nach Änderung von WIND_BIS_CM)
#   buche_rt (16.10.) leichteres Ray-Tracing-Ersatzmodell für die vier Buchen (nur Einstellung am Vendor-Modell, siehe BUCHE_RT)
#   holz     (17.10., holzteile-brief.md) nur Äste (Sammelobjekte) und Totholz: Tausch-Teil + Foliage-Typ je Eintrag in HOLZ; Äste blenden
#            wie die Kräuter bei 60–80 m aus, Totholz ohne Wind (World Position Offset aus) und dünn gesät (TOTHOLZ_DICHTE).
#            Vorher: create_resources.py BP_AshCollectable_Branch_A/B/C und holzteile_setup.py totholz (Blueprints).
# Mehrfach ausführbar.
import sys
import unreal

sys.stdout.reconfigure(encoding="utf-8")
TEIL = next((a for a in sys.argv[1:] if not a.endswith(".py")), "alle")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FOLRES: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
RES = "/Game/Ash/Items/Resources"
IC = "/Game/EasySurvivalRPG/Blueprints/Components/InstancedComponents"
FT = "/Game/EasySurvivalRPG/FoliageType"
# Neue Fichten (16.10., Kapitel Ressourcen §6): BP-Endung -> PN-Modell. Je eine grüne Kopie wie bei spruce_full_01–03 (green_spruce_mesh.py):
# SM_AshTree_Spruce_Gruen_<Endung> mit eigenem Blatt-Material MI_Ash_Fichte_Blatt_<Endung> (gleicher Grünton wie MI_Ash_Fichte_Blatt).
PN = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Meshes/"
FICHTEN_NEU = {**{f"Half_0{i}": f"half/high/spruce_half_0{i}" for i in (1, 2, 3, 4)}, **{f"Small_0{i}": f"small/spruce_small_0{i}" for i in (5, 6, 7)}}
BLATT = "/Game/Ash/World/Regions/Valley/MI_Ash_Fichte_Blatt"
# Name, Ernte-Blueprint, Art (tree/collect), ESRPG-Vorlage für den Foliage-Typ
PLAN = [
    ("Spruce", "BP_AshTree_Spruce", "tree", "FT_Palm_001"),
    ("Oak", "BP_AshTree_Oak", "tree", "FT_Palm_001"),
    ("Berry", "BP_AshCollectable_Berry", "collect", "FT_Flowers_001"),
    ("Moss", "BP_AshCollectable_Herb_Moss", "collect", "FT_Flowers_001"),
    ("Nettle", "BP_AshCollectable_Herb_Nettle", "collect", "FT_Flowers_001"),
    ("Yarrow", "BP_AshCollectable_Herb_Yarrow", "collect", "FT_Flowers_001"),
] + [(f"Spruce_{e}", f"BP_AshTree_Spruce_{e}", "tree", "FT_Palm_001") for e in FICHTEN_NEU]
# Äste und Totholz (17.10.): Art "deadwood" = Baum-Tauschteil (Totholz ist ein Kind von BP_AshTree_Base), Foliage-Typ FT_AshDeadwood_<Name>
TOTHOLZ = ("FallenFir", "FallenPine", "CherryTrunk01", "CherryTrunk02")
HOLZ = [(f"Branch_{x}", f"BP_AshCollectable_Branch_{x}", "collect", "FT_Flowers_001") for x in "ABC"] + [
    (f"Deadwood_{n}", f"BP_AshDeadwood_{n}", "deadwood", "FT_Palm_001") for n in TOTHOLZ]
PLAN += HOLZ
AST_AUSBLENDEN_CM = (6000, 8000)                       # wie die Kräuter (fix_foliage_cull.py)
TOTHOLZ_DICHTE = 0.1                                   # liegende Stämme je 10 x 10 m beim Malen (Fichte 1,0)
# Foliage-Typen der Bäume (S7even 16.10. nach der dritten Waldtest-Messung, docs/analysis/2026-10-16-waldtest.md):
DICHTE_BASIS = 1.0                                     # Fichte = Grundwert (Bäume je 10 x 10 m beim Malen)
DICHTE_ANTEIL = {"Oak": 0.5, "Beech": 0.5, "Spruce": 1.0}   # Eiche und Buche halb so dicht wie Fichte; andere Typen bleiben, wie sie sind
WIND_BIS_CM = 1500                                     # Wind der Blätter (World Position Offset) nur bis 15 m, weiter weg stehen sie still (S7even 16.10. nach Waldtest-Diagnose, vorher 40 m)
JUNG_BIS_CM = 1000.0                                   # jung = Modell unter 10 m (gleiche Regel wie JUNG_BIS in baum_setup.py)
JUNG_AUSBLENDEN_CM = (18000, 20000)                    # junge Bäume blenden ab 180 m aus, ab 200 m weg; große Bäume ohne Grenze (0, 0)
BAUM_BAUTEILE = ("StaticMesh", "Stamm", "StammLog")    # Bauteile der Baum-BPs mit Wind-Grenze (StammLog = astloser liegender Stamm, baum_setup.py liegend_basis)


def cls(path):
    return unreal.load_asset(path).generated_class()


def child_bp(path, parent_path):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", cls(parent_path))
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
        print("ASH-FOLRES angelegt", path)
    return unreal.load_asset(path)


def save(a):
    a.modify()
    return a.get_name(), eal.save_loaded_asset(a, only_if_is_dirty=False)


def teil_fichten_neu():
    # grüne Modell-Kopie + Baum-BP (Kopie von BP_AshTree_Spruce: Kind von BP_AshTree_Base, Weichholz-Beute der Fichte) je neuer Fichte
    mel = unreal.MaterialEditingLibrary
    gruen = mel.get_material_instance_vector_parameter_value(unreal.load_asset(BLATT), "Leaf Tint")
    out = []
    for e, quelle in FICHTEN_NEU.items():
        src = unreal.load_asset(PN + quelle)
        leaf = next(i for i, s in enumerate(src.static_materials) if s.material_interface and "leaf" in s.material_interface.get_name().lower())
        mi_path = f"{BLATT}_{e}"
        if not eal.does_asset_exist(mi_path):
            tools.create_asset(mi_path.rsplit("/", 1)[1], mi_path.rsplit("/", 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi = unreal.load_asset(mi_path)
        mel.set_material_instance_parent(mi, src.static_materials[leaf].material_interface)
        mel.set_material_instance_vector_parameter_value(mi, "Leaf Tint", gruen)
        mel.update_material_instance(mi)
        mesh_path = f"{RES}/SM_AshTree_Spruce_Gruen_{e}"
        if not eal.does_asset_exist(mesh_path):
            eal.duplicate_asset(PN + quelle, mesh_path)
        mesh = unreal.load_asset(mesh_path)
        mesh.modify()
        mesh.set_material(leaf, mi)
        bp_path = f"{RES}/BP_AshTree_Spruce_{e}"
        if not eal.does_asset_exist(bp_path):
            eal.duplicate_asset(f"{RES}/BP_AshTree_Spruce", bp_path)
            print("ASH-FOLRES angelegt", bp_path)
        bp = unreal.load_asset(bp_path)
        unreal.get_default_object(bp.generated_class()).set_editor_property("DefaultMesh", mesh)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        out += [save(mi), save(mesh), save(bp)]
        print("ASH-FOLRES Fichte", e, "Modell", mesh.get_name(), "Blatt-Platz", leaf, "=", mi.get_name(), "Grünton", gruen)
    print("ASH-FOLRES Fichten gespeichert", out)


def teil_plan(nur_baeume, plan=PLAN):
    saved = []
    for name, harvest, kind, template in plan:
        if nur_baeume and kind != "tree":
            continue
        harvest_bp = unreal.load_asset(f"{RES}/{harvest}")
        if not harvest_bp and (name, harvest, kind, template) in HOLZ:
            print("ASH-FOLRES übersprungen (Blueprint fehlt noch)", harvest)
            continue
        baum = kind in ("tree", "deadwood")
        # Tausch-Teil
        parent = f"{IC}/BP_InstancedComponent_Tree_Base" if baum else f"{IC}/BP_InstancedComponent_Collectable"
        ic_bp = child_bp(f"{RES}/BP_AshInstanced_{name}", parent)
        ic_cdo = unreal.get_default_object(ic_bp.generated_class())
        ic_cdo.set_editor_property("TreeClass" if baum else "CollectableActorClass", harvest_bp.generated_class())
        ic_cdo.set_editor_property("SpawnOnServerOnly", True)
        unreal.BlueprintEditorLibrary.compile_blueprint(ic_bp)
        # Standardobjekt erst jetzt holen: das Kompilieren des Tausch-Teils (verweist auf den Ernte-Blueprint) erneuert es,
        # ein vorher geholtes Objekt ist danach veraltet und Änderungen daran gehen verloren (02.10. so passiert)
        harvest_cdo = unreal.get_default_object(harvest_bp.generated_class())
        # Foliage-Typ als Kopie der ESRPG-Vorlage
        ft_path = f"{RES}/FT_Ash{ {'tree': 'Tree_', 'collect': 'Collectable_', 'deadwood': ''}[kind]}{name}"   # Totholz: FT_AshDeadwood_<Name>
        if not eal.does_asset_exist(ft_path):
            eal.duplicate_asset(f"{FT}/{template}", ft_path)
            print("ASH-FOLRES angelegt", ft_path)
        ft = unreal.load_asset(ft_path)
        ft.set_editor_property("mesh", harvest_cdo.get_editor_property("DefaultMesh"))
        ft.set_editor_property("component_class", ic_bp.generated_class())
        if (name, harvest, kind, template) in HOLZ:   # Äste/Totholz (17.10.)
            cull = unreal.Int32Interval()
            cull.min, cull.max = AST_AUSBLENDEN_CM if kind == "collect" else (0, 0)
            ft.set_editor_property("cull_distance", cull)
            if kind == "deadwood":
                ft.set_editor_property("evaluate_world_position_offset", False)
                ft.set_editor_property("density", TOTHOLZ_DICHTE)
        # Ernte-Blueprint zeigt zurück auf das Tausch-Teil
        harvest_cdo.set_editor_property("InstancedComponentClass", ic_bp.generated_class())
        unreal.BlueprintEditorLibrary.compile_blueprint(harvest_bp)
        for a in (ic_bp, ft, harvest_bp):
            saved.append(save(a))
        print("ASH-FOLRES", name, "Modell", ft.get_editor_property("mesh").get_name(), "Bauteil", ft.get_editor_property("component_class").get_name(),
              "Baum-Klasse", ic_cdo.get_editor_property("TreeClass" if baum else "CollectableActorClass").get_name(),
              "Ausblenden", ft.get_editor_property("cull_distance"), "Wind", ft.get_editor_property("evaluate_world_position_offset"), "Dichte", ft.get_editor_property("density"))
        print("ASH-FOLRES", name, "Ernte-Blueprint -> Tausch-Teil", unreal.get_default_object(harvest_bp.generated_class()).get_editor_property("InstancedComponentClass"))
    print("ASH-FOLRES gespeichert", saved)


def teil_baum_typen():
    # alle Baum-Foliage-Typen FT_AshTree_*: Modell = DefaultMesh des Baum-BP hinter dem Tausch-Teil (sonst sieht man den Tausch),
    # Wind-Grenze, Ausblenden nur für junge Bäume, Dichte nach Art (FT_AshTree_<Art>_…; SpruceValley/Pine/Fir behalten ihre Dichte)
    out = []
    for p in sorted(a.split(".")[0] for a in eal.list_assets(RES, recursive=False) if a.split("/")[-1].startswith("FT_AshTree_")):
        ft = unreal.load_asset(p)
        n = p.split("/")[-1]
        baum = unreal.get_default_object(ft.get_editor_property("component_class")).get_editor_property("TreeClass")
        mesh = unreal.get_default_object(baum).get_editor_property("DefaultMesh")
        b = mesh.get_bounding_box()
        jung = b.max.z - b.min.z < JUNG_BIS_CM
        ft.modify()
        ft.set_editor_property("mesh", mesh)
        ft.set_editor_property("world_position_offset_disable_distance", WIND_BIS_CM)
        cull = unreal.Int32Interval()
        cull.min, cull.max = JUNG_AUSBLENDEN_CM if jung else (0, 0)
        ft.set_editor_property("cull_distance", cull)
        art = n.split("_")[2]
        if art in DICHTE_ANTEIL:
            ft.set_editor_property("density", DICHTE_BASIS * DICHTE_ANTEIL[art])
        out.append(save(ft))
        print("ASH-FOLRES Typ", n, "->", baum.get_name(), "Modell", mesh.get_name(), f"{b.max.z - b.min.z:.0f} cm", "jung" if jung else "groß",
              "Dichte", round(ft.get_editor_property("density"), 2), "Ausblenden", cull.min, cull.max, "Wind bis", ft.get_editor_property("world_position_offset_disable_distance"),
              "Kollision", ft.get_editor_property("body_instance").get_editor_property("collision_profile_name"))
    print("ASH-FOLRES Typen gespeichert", out)


def teil_baum_wind():
    # Wind-Grenze an den Bauteilen StaticMesh und Stamm – an BP_AshTree_Base UND jedem Kind einzeln (Vorlagen der Kinder erreicht
    # eine Änderung an der Basis nicht sicher, Lehre 07.10.)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    pfade = [f"{RES}/BP_AshTree_Base"] + sorted(a.split(".")[0] for a in eal.list_assets(RES, recursive=False)
                                               if a.split("/")[-1].startswith("BP_AshTree_") and "BP_AshTree_Base" not in a)
    out = []
    for p in pfade:
        bp = unreal.load_asset(p)
        werte = {}
        for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(hd), bp)
            if isinstance(o, unreal.PrimitiveComponent) and o.get_name().replace("_GEN_VARIABLE", "") in BAUM_BAUTEILE:
                o.modify()
                o.set_editor_property("world_position_offset_disable_distance", WIND_BIS_CM)
                werte[o.get_name().replace("_GEN_VARIABLE", "")] = o.get_editor_property("world_position_offset_disable_distance")
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        if sorted(werte) != sorted(BAUM_BAUTEILE):
            raise RuntimeError(f"ASH-FOLRES: {p} Bauteile {werte}, erwartet {BAUM_BAUTEILE}")
        out.append(save(bp))
        print("ASH-FOLRES Wind", p.split("/")[-1], werte)
    print("ASH-FOLRES Baum-BPs gespeichert", out)


# Buchen (16.10.): Lumen mit Hardware-Raytracing nimmt bei Nanite-Modellen das Ersatzmodell (Fallback, Buche 13.000–119.000 Dreiecke).
# Das Projekt erlaubt eigene Ray-Tracing-Ersatzmodelle (r.RayTracing.RayTracingProxies.ProjectEnabled): nur fürs Raytracing ein leichteres
# Modell, Nanite-Bild und Fallback bleiben gleich. Ziel je Baum etwa BUCHE_RT_DREIECKE; Modelle, deren Fallback schon leichter ist, bleiben aus.
EB = "/Game/Vendor/EuropeanBeech/Geometry/PivotPainter/"
BUCHEN = [f"{EB}SM_EuropeanBeech_Forest_0{i}_PP" for i in (5, 6, 7, 8)]
BUCHE_RT_DREIECKE = 20000


def teil_buche_rt():
    out = []
    for p in BUCHEN:
        m = unreal.load_asset(p)
        nanite, fallback = m.get_num_nanite_triangles(), m.get_num_triangles(0)
        rt = m.get_editor_property("ray_tracing_proxy_settings")
        an = fallback > BUCHE_RT_DREIECKE
        rt.set_editor_property("enabled", an)
        if an:
            rt.set_editor_property("fallback_target", unreal.NaniteFallbackTarget.PERCENT_TRIANGLES)
            rt.set_editor_property("fallback_percent_triangles", round(BUCHE_RT_DREIECKE / nanite, 4))
        m.modify()
        m.set_editor_property("ray_tracing_proxy_settings", rt)   # löst den Neubau des Modells aus
        out.append(save(m))
        print("ASH-FOLRES Buche", p.split("/")[-1], "Nanite", nanite, "Fallback", fallback, "RT-Ersatz", m.get_editor_property("ray_tracing_proxy_settings"))
    print("ASH-FOLRES Buchen gespeichert (Vendor, nicht in Git)", out)


def teil_pruefen():
    fehler, basis = [], cls(f"{RES}/BP_AshTree_Base")
    for p in sorted(a.split(".")[0] for a in eal.list_assets(RES, recursive=False) if a.split("/")[-1].startswith("FT_AshTree_")):
        ft, n = unreal.load_asset(p), p.split("/")[-1]
        tausch = ft.get_editor_property("component_class")
        baum = unreal.get_default_object(tausch).get_editor_property("TreeClass")
        c = unreal.get_default_object(baum)
        b = c.get_editor_property("DefaultMesh").get_bounding_box()
        soll_cull = JUNG_AUSBLENDEN_CM if b.max.z - b.min.z < JUNG_BIS_CM else (0, 0)
        cull = ft.get_editor_property("cull_distance")
        if ft.get_editor_property("mesh") != c.get_editor_property("DefaultMesh"):
            fehler.append(f"{n}: Modell {ft.get_editor_property('mesh').get_name()} statt {c.get_editor_property('DefaultMesh').get_name()}")
        if not unreal.MathLibrary.class_is_child_of(baum, basis):
            fehler.append(f"{n}: {baum.get_name()} ist kein Kind von BP_AshTree_Base")
        if "Valley_01" not in n and c.get_editor_property("InstancedComponentClass") != tausch:
            fehler.append(f"{n}: {baum.get_name()} zeigt auf {c.get_editor_property('InstancedComponentClass')} statt {tausch.get_name()}")
        if ft.get_editor_property("world_position_offset_disable_distance") != WIND_BIS_CM or (cull.min, cull.max) != soll_cull:
            fehler.append(f"{n}: Wind {ft.get_editor_property('world_position_offset_disable_distance')}, Ausblenden {cull.min}-{cull.max}")
    print("ASH-FOLRES", "PASSED Baum-Foliage stimmig" if not fehler else f"FAILED {fehler}")


if TEIL == "pruefen":
    teil_pruefen()
elif TEIL == "buche_rt":
    teil_buche_rt()
elif TEIL == "holz":
    teil_plan(False, HOLZ)
elif TEIL == "wind":
    teil_baum_typen()
    teil_baum_wind()
elif TEIL in ("alle", "baeume"):
    teil_fichten_neu()
    teil_plan(TEIL == "baeume")
    teil_baum_typen()
    teil_baum_wind()
else:
    raise RuntimeError(f"ASH-FOLRES: unbekannter Teil {TEIL} (alle | baeume | wind | pruefen | buche_rt | holz)")
