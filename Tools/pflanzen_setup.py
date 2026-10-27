"""Pflanzen-Rohstoffe als Sammelobjekte (17.10., docs/analysis/2026-10-17-pflanzen-rohstoffe-einbauplan.md §7/§8, Auswahl S7even).
Je Eintrag in PLAN wie bei Büschen/Gras/Schilf (add_bush_collectables.py):
  BP_AshCollectable_<Name>      Kind von ESRPG BP_Collectable_Base: Modell, Modell nach dem Sammeln, Beute-Zeile, Nachwachsen
  BP_AshInstanced_<Teil>        Kind von BP_InstancedComponent_Collectable (Tausch-Teil für Foliage)
  FT_AshCollectable_<Teil>      Kopie ESRPG FT_Flowers_001, Modell = DefaultMesh, Ausblenden klein 60–80 m / groß 80–100 m
Vorhandene Kräuter (Schafgarbe, Brennnessel, Moos) bekommen nur das neue Modell (ihr Foliage-Typ heißt ohne „Herb_“).
Pilze: verkleinerte Kopien SM_AshPilz_<Name>_v1 (Eckpunkte verkleinert, Kollision als einfache Kiste neu).
Eisenhut: Kopie SM_AshEisenhut_<Name>_v1 mit violetter Material-Instanz; findet das Skript keinen Farb-Parameter, druckt es die
Parameter und lässt den Eisenhut weg (dann Parameter in VIOLETT_PARAM eintragen).
Vorher: Lager-Pakete nach Ash holen (lager_migrate.py: PN_MeadowFlowers, Mushrooms, PN_giantReed, Medieval_Environment Plants),
Tabellen einspielen (apply_items.py, apply_loot.py, apply_recipes.py, apply_crafting_lists.py). Fehlende Modelle werden übersprungen.
Aufruf (Editor offen, kein Play): ue_remote.py "G:/Game/Tools/pflanzen_setup.py [bauen|pruefen|testreihe]" --project Ash --timeout 900"""
import sys
import unreal

TAG = "ASH-PFLANZEN"
TEIL = next((a for a in sys.argv[1:] if not a.endswith(".py")), "bauen")
# 27.10.: optional Namensliste (bauen Crop_Corn,Crop_Turnip), damit vorhandene Sammelpflanzen nicht neu gespeichert werden
NUR = next((a.split(",") for a in sys.argv[1:] if not a.endswith(".py") and a != TEIL), None)
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
mel = unreal.MaterialEditingLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
RES = "/Game/Ash/Items/Resources"
ESRPG = "/Game/EasySurvivalRPG/Blueprints/"
LOOT = unreal.load_asset(ESRPG + "DataTables/DT_LootLists")
MGE = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Plants/"
UF = "/Game/Vendor/UltimateFarming/Meshes/"
PILZ = "/Game/Vendor/Mushrooms/Models/"
WIESE = "/Game/Vendor/PN_MeadowFlowers/Meshes/flowerMesh/"
NESSEL = "/Game/Vendor/Medieval_Environment/Real_Landscape/Default/Meshes/Plants/"
BEERE = "/Game/Vendor/PN_WildBerries/Meshes/"
VIOLETT = unreal.LinearColor(0.32, 0.12, 0.55, 1.0)
VIOLETT_PARAM = None                      # Name des Farb-Parameters der Wiesenblumen-Materialien, falls die Suche ihn nicht findet
KLEIN, GROSS = (6000, 8000), (8000, 10000)
# Name, Teil (Tausch-Teil/Foliage-Typ), Modell, Modell nach dem Sammeln, Beute-Zeile, Nachwachsen s, Ausblenden, Art (None | "pilz:<Skalierung>" | "violett")
PLAN = [
    ("Herb_Yarrow", "Yarrow", MGE + "WhiteEverlasting/SM_WhiteEverlasting_07", None, "Ash_Herb_Yarrow", 600, KLEIN, None),
    ("Herb_Yarrow_B", "Yarrow_B", MGE + "WhiteEverlasting/SM_WhiteEverlasting_08", None, "Ash_Herb_Yarrow", 600, KLEIN, None),
    ("Herb_Nettle", "Nettle", NESSEL + "SM_Plant_05", None, "Ash_Herb_Nettle", 600, KLEIN, None),
    ("Herb_Nettle_B", "Nettle_B", NESSEL + "SM_Plant_05_Var01", None, "Ash_Herb_Nettle", 600, KLEIN, None),
    ("Herb_Moss", "Moss", MGE + "MattedPratia/SM_MattedPratia_01", None, "Ash_Herb_Moss", 600, KLEIN, None),
    ("Herb_Moss_B", "Moss_B", MGE + "MattedPratia/SM_MattedPratia_06", None, "Ash_Herb_Moss", 600, KLEIN, None),
    ("Herb_Aconite", "Aconite", WIESE + "flower_02_01", None, "Ash_Herb_Aconite", 1200, KLEIN, "violett"),
    ("Herb_Aconite_B", "Aconite_B", WIESE + "flower_04_01", None, "Ash_Herb_Aconite", 1200, KLEIN, "violett"),
    ("Berry_Blueberry", "Berry_Blueberry", BEERE + "Blueberry/Blueberry_08", None, "Ash_Berries_Blueberry", 900, KLEIN, None),
    ("Berry_Raspberry", "Berry_Raspberry", BEERE + "Raspberry/Raspberry_08", None, "Ash_Berries_Raspberry", 900, GROSS, None),
    ("Mushroom_Porcini", "Mushroom_Porcini", PILZ + "SM_Boletus_edulis_1", None, "Ash_Mushroom_Porcini", 1200, KLEIN, "pilz:0.2"),
    ("Mushroom_Honey", "Mushroom_Honey", PILZ + "SM_Armillaria1", None, "Ash_Mushroom_Honey", 1200, KLEIN, "pilz:0.17"),
    ("Mushroom_FlyAgaric", "Mushroom_FlyAgaric", PILZ + "SM_Amanitaceae_1", None, "Ash_Mushroom_FlyAgaric", 1200, KLEIN, "pilz:0.25"),
    ("Flax_A", "Flax_A", UF + "SM_Flax_D", UF + "SM_Flax_D_Harvested", "Ash_Flax", 900, GROSS, None),
    ("Flax_B", "Flax_B", UF + "SM_Flax_F", UF + "SM_Flax_F_Harvested", "Ash_Flax", 900, GROSS, None),
    ("Hemp_A", "Hemp_A", UF + "SM_Hemp_A", None, "Ash_Hemp", 900, GROSS, None),
    ("Hemp_B", "Hemp_B", UF + "SM_Hemp_B", None, "Ash_Hemp", 900, GROSS, None),
    ("Hemp_C", "Hemp_C", UF + "SM_Hemp_C", None, "Ash_Hemp", 900, GROSS, None),
    ("Hemp_Starter", "Hemp_Starter", UF + "SM_Hemp_Starter", None, "Ash_Hemp", 900, KLEIN, None),
    ("Bush_Dead", "Bush_Dead", MGE + "DeadBroomBush/SM_DeadBroomBush_V2", None, "Ash_Bush_Dead", 900, GROSS, None),
    ("Grass_C", "Grass_C", MGE + "WheatGrassB/SM_WheatGrass01_V1", None, "Ash_GrassTuft", 600, KLEIN, None),
    ("Reed_D", "Reed_D", "/Game/Vendor/PN_giantReed/Meshes/Reed_01_01_SM", None, "Ash_Reed", 900, GROSS, None),
    ("Reed_E", "Reed_E", "/Game/Vendor/PN_giantReed/Meshes/Reed_02_03_SM", None, "Ash_Reed", 900, GROSS, None),
    # 27.10. (S7even: „die Pflanzen soll es ja auch in der Wildnis geben“): Feldfrüchte wild, reife Stufe wie auf dem Beet (Essen-Umzug)
    ("Crop_Corn", "Crop_Corn", UF + "SM_Corn_B", UF + "SM_Corn_B_Harvested", "Ash_Wild_Corn", 1200, GROSS, None),
    ("Crop_Turnip", "Crop_Turnip", UF + "SM_Turnip_A", None, "Ash_Wild_Turnip", 1200, KLEIN, None),
    ("Crop_Pumpkin", "Crop_Pumpkin", UF + "SM_Pumpkin_A", UF + "SM_Pumpkin_A_Harvested", "Ash_Wild_Pumpkin", 1200, GROSS, None),
    ("Crop_Pepper", "Crop_Pepper", UF + "SM_Pepper_A", UF + "SM_Pepper_A_Harvested", "Ash_Wild_Pepper", 1200, KLEIN, None),
    ("Crop_Cabbage", "Crop_Cabbage", UF + "SM_Cabbage_A", None, "Ash_Wild_Cabbage", 1200, KLEIN, None),
]


def child_bp(path, parent):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent)
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
    return unreal.load_asset(path)


def pilz(src, name, sc):
    # verkleinerte Kopie: die Bau-Skalierung (wie fix_bush_looks.py) griff bei den Pilz-Modellen nicht (17.10., blieb 72 cm) ->
    # Eckpunkte selbst verkleinern, nur einmal beim Anlegen; alte Kollision passt dann nicht mehr -> einfache Kiste neu
    dst = f"{RES}/SM_AshPilz_{name}_v1"
    if not eal.does_asset_exist(dst):
        eal.duplicate_asset(src, dst)
        m = unreal.load_asset(dst)
        d = m.get_static_mesh_description(0)
        for i in range(d.get_vertex_count()):
            v = unreal.VertexID(i)
            d.set_vertex_position(v, d.get_vertex_position(v) * sc)
        m.build_from_static_mesh_descriptions([d], False)
        smes.remove_collisions(m)
        smes.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX)
        eal.save_loaded_asset(m, False)
    return unreal.load_asset(dst)


def violett(src, name):
    # Kopie mit eigener Material-Instanz je Platz, Farb-Parameter violett (Blüte); None, wenn kein Farb-Parameter gefunden
    dst = f"{RES}/SM_AshEisenhut_{name}_v1"
    if not eal.does_asset_exist(dst):
        eal.duplicate_asset(src, dst)
    m = unreal.load_asset(dst)
    gesetzt = []
    for i, s in enumerate(unreal.load_asset(src).static_materials):   # Materialien vom Original: die Kopie trägt nach einem Lauf schon die Instanzen
        mat = s.material_interface
        if not mat:
            continue
        params = [str(p) for p in mel.get_vector_parameter_names(mat)]
        p = VIOLETT_PARAM if VIOLETT_PARAM in params else next((p for p in params if any(w in p.lower() for w in ("flower", "blossom", "petal", "tint", "color"))), None)
        print(TAG, name, "Platz", i, mat.get_name(), "Farb-Parameter", params, "->", p)
        if not p:
            continue
        mi_path = f"{RES}/MI_AshEisenhut_{name}_{i}"
        if not eal.does_asset_exist(mi_path):
            tools.create_asset(mi_path.rsplit("/", 1)[1], RES, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi = unreal.load_asset(mi_path)
        mel.set_material_instance_parent(mi, mat)
        mel.set_material_instance_vector_parameter_value(mi, p, VIOLETT)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, False)
        m.set_material(i, mi)
        gesetzt.append(p)
    eal.save_loaded_asset(m, False)
    return m if gesetzt else None


def bauen():
    fehlt, fertig = [], []
    for name, teil, src, collected, loot, respawn, cull_cm, art in PLAN:
        if NUR and name not in NUR:
            continue
        if not eal.does_asset_exist(src) or (collected and not eal.does_asset_exist(collected)):
            fehlt.append(name)
            print(TAG, "übersprungen, Modell fehlt (Lager-Paket noch nicht in Ash?)", name, src)
            continue
        mesh = unreal.load_asset(src)
        if art and art.startswith("pilz:"):
            mesh = pilz(src, name.split("_", 1)[1], float(art.split(":")[1]))
        elif art == "violett":
            mesh = violett(src, name.split("_", 1)[1])
            if not mesh:
                fehlt.append(name)
                continue
        harvest = child_bp(f"{RES}/BP_AshCollectable_{name}", unreal.load_asset(ESRPG + "InteractionObjects/Collectable/BP_Collectable_Base").generated_class())
        cdo = unreal.get_default_object(harvest.generated_class())
        for k, v in {"DefaultMesh": mesh, "CollectedMesh": unreal.load_asset(collected) if collected else None,
                     "LootHandle": unreal.DataTableRowHandle(data_table=LOOT, row_name=loot), "CanRespawn": True,
                     "RespawnTime": float(respawn), "Experience": 1.0, "ShouldReturnInstance": False}.items():
            cdo.set_editor_property(k, v)
        unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
        ic = child_bp(f"{RES}/BP_AshInstanced_{teil}", unreal.load_asset(ESRPG + "Components/InstancedComponents/BP_InstancedComponent_Collectable").generated_class())
        ic_cdo = unreal.get_default_object(ic.generated_class())
        ic_cdo.set_editor_property("CollectableActorClass", harvest.generated_class())
        ic_cdo.set_editor_property("SpawnOnServerOnly", True)
        unreal.BlueprintEditorLibrary.compile_blueprint(ic)
        cdo = unreal.get_default_object(harvest.generated_class())   # nach dem Kompilieren des Tausch-Teils neu holen (Lehre 02.10.)
        ft_path = f"{RES}/FT_AshCollectable_{teil}"
        if not eal.does_asset_exist(ft_path):
            eal.duplicate_asset("/Game/EasySurvivalRPG/FoliageType/FT_Flowers_001", ft_path)
        ft = unreal.load_asset(ft_path)
        ft.set_editor_property("mesh", mesh)
        ft.set_editor_property("component_class", ic.generated_class())
        ft.set_editor_property("affect_distance_field_lighting", True)
        cull = unreal.Int32Interval()
        cull.min, cull.max = cull_cm
        ft.set_editor_property("cull_distance", cull)
        cdo.set_editor_property("InstancedComponentClass", ic.generated_class())
        unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
        for a in (ic, ft, harvest):
            a.modify()
            eal.save_loaded_asset(a, False)
        b = mesh.get_bounding_box()
        print(TAG, name, mesh.get_name(), f"{(b.max.z - b.min.z):.0f} cm", "Beute", loot, "nach dem Sammeln", collected.split("/")[-1] if collected else "weg")
        fertig.append(name)
    print(TAG, f"gebaut {len(fertig)}/{len(PLAN)}", "fehlt:", fehlt)


def pruefen():
    zeilen = {str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(LOOT)}
    fehler = []
    for name, teil, src, collected, loot, *_ in PLAN:
        bp = unreal.load_asset(f"{RES}/BP_AshCollectable_{name}")
        ft = unreal.load_asset(f"{RES}/FT_AshCollectable_{teil}")
        if loot not in zeilen:
            fehler.append(f"{name}: Beute-Zeile {loot} fehlt in DT_LootLists")
        if not bp or not ft:
            fehler.append(f"{name}: Blueprint oder Foliage-Typ fehlt")
            continue
        cdo = unreal.get_default_object(bp.generated_class())
        if ft.get_editor_property("mesh") != cdo.get_editor_property("DefaultMesh"):
            fehler.append(f"{name}: Foliage-Modell weicht vom Blueprint ab")
        if str(cdo.get_editor_property("LootHandle").row_name) != loot:
            fehler.append(f"{name}: Beute {cdo.get_editor_property('LootHandle').row_name} statt {loot}")
        tausch = unreal.get_default_object(ft.get_editor_property("component_class")).get_editor_property("CollectableActorClass")
        if tausch != bp.generated_class() or cdo.get_editor_property("InstancedComponentClass") != ft.get_editor_property("component_class"):
            fehler.append(f"{name}: Tausch-Teil zeigt nicht auf den Blueprint (oder zurück)")
    print(TAG, "PASSED Pflanzen stimmig" if not fehler else f"FAILED {fehler}")


SCHILD = {"Herb_Yarrow": "Schafgarbe", "Herb_Yarrow_B": "Schafgarbe B", "Herb_Nettle": "Brennnessel", "Herb_Nettle_B": "Brennnessel B",
          "Herb_Moss": "Moos", "Herb_Moss_B": "Moos B", "Herb_Aconite": "Eisenhut", "Herb_Aconite_B": "Eisenhut B",
          "Berry_Blueberry": "Heidelbeere", "Berry_Raspberry": "Himbeere", "Mushroom_Porcini": "Steinpilz", "Mushroom_Honey": "Hallimasch",
          "Mushroom_FlyAgaric": "Fliegenpilz", "Flax_A": "Flachs", "Flax_B": "Flachs B", "Hemp_A": "Hanf A", "Hemp_B": "Hanf B",
          "Hemp_C": "Hanf C", "Hemp_Starter": "Hanf Setzling", "Bush_Dead": "Reisig-Busch", "Grass_C": "Faser-Gras C",
          "Reed_D": "Schilf D", "Reed_E": "Schilf E", "Crop_Corn": "Mais", "Crop_Turnip": "Rübe", "Crop_Pumpkin": "Kürbis",
          "Crop_Pepper": "Paprika", "Crop_Cabbage": "Kohl"}


def testreihe():
    # je Pflanze ein Ernte-Blueprint in einer Reihe vor dem Wald auf L_AshTests (vor den Eichen-Schildern bei y 2050), blaues Schild davor.
    # Speichert die Karte NICHT (S7even speichert L_AshTests selbst). Vorhandene Reihe wird vorher entfernt.
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world.get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshTests."):
        raise RuntimeError(f"{TAG}: L_AshTests ist nicht offen")
    ORDNER = "Testgelaende/Wald/Pflanzen"
    for a in eas.get_all_level_actors():
        if str(a.get_folder_path()) == ORDNER:
            eas.destroy_actor(a)
    x, y = -4700.0, 1750.0
    for name, *_ in PLAN:
        bp = unreal.load_asset(f"{RES}/BP_AshCollectable_{name}")
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 1000), unreal.Vector(x, y, -1000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        z = hit.to_tuple()[4].z if hit and hit.to_tuple()[0] else 0.0
        a = eas.spawn_actor_from_class(bp.generated_class(), unreal.Vector(x, y, z))
        a.set_actor_label(f"Ash_Wald_Pflanze_{name}")
        a.set_folder_path(ORDNER)
        t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y - 90, z + 5), unreal.Rotator(roll=0, pitch=90, yaw=-90))
        t.text_render.set_text(SCHILD[name])
        t.text_render.set_editor_property("world_size", 18)
        t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        t.text_render.set_editor_property("text_render_color", unreal.Color(r=20, g=90, b=255, a=255))
        t.set_actor_label(f"Ash_Wald_Pflanze_Schild_{name}")
        t.set_folder_path(ORDNER)
        print(TAG, "gesetzt", name, round(x), round(y), round(z))
        x += 125.0
    print(TAG, "Testreihe gesetzt (Karte nicht gespeichert)")


{"bauen": bauen, "pruefen": pruefen, "testreihe": testreihe}[TEIL]()
