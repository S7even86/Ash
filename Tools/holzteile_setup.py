"""Äste, Holz am Boden, Totholz (holzteile-brief.md, 17.10.) – Python-Schritte im Ash-Editor (kein Play).
Aufruf: ue_remote.py "G:/Game/Tools/holzteile_setup.py <teil>" --project Ash --timeout 600
Teile:
  totholz_basis  BP_AshDeadwood_Base (Kind von BP_AshTree_Base) mit leeren Overrides anlegen (add_holzteile.mjs totholz füllt sie),
                 je Modell in TOTHOLZ ein Kind BP_AshDeadwood_<Name> (nur Modelle, die es in Ash gibt)
  totholz_werte  Vorgaben am Totholz: liegt von Anfang an, Stücke nach Länge (STUECKE_AB_CM), Weichholz-Beute Ash_Deadwood_Stueck,
                 Wiederkehr nach RespawnTage × Spieltag (BP_AshWeatherManager), Verrott-/Nähe-Werte wie BP_AshTree_Base, kein Wind
                 (nach jeder Änderung der Tageslänge neu laufen lassen, dann speichern)
  holz_boden     Holz am Boden: je Holzgruppe ein Black-Cherry-Scheit mit eigener Farbe (SM_AshHolz_<Gruppe> + MI_AshHolz_<Gruppe>,
                 Farbe HOLZ_BODEN); danach ash_tables/apply_meshes.py --nur-drop (DT_Items „Drop“ aus ash_meshes.csv)
  pruefen        nur lesen: Totholz, Äste, Holz am Boden stimmig -> ASH-HOLZ PASSED/FAILED
  speichern      genau die Assets dieses Auftrags (nie Karten)
  wald           Testfläche Wald auf L_AshTests (je Baumart/Größe ein Baum-BP, Totholz, Äste mit blauen Schildern, Foliage-Mischwald);
                 speichert L_AshTests (S7even 17.10. so beauftragt); wald_bild = Übersichtsbild aus dem Editor
Reihenfolge: create_resources.py BP_AshCollectable_Branch_A/B/C -> ash_tables/apply_loot.py Ash_Branch,Ash_Deadwood_Hit,Ash_Deadwood_Stueck,Ash_Debug_Holzarten
  -> totholz_basis -> node Tools/add_holzteile.mjs totholz spawner -> totholz_werte -> setup_foliage_resources.py holz -> holz_boden
  -> ash_tables/apply_meshes.py --nur-drop -> speichern -> pruefen"""
import csv
import io
import sys
import unreal
sys.stdout.reconfigure(encoding="utf-8")
TAG = "ASH-HOLZ"
PART = next((a for a in sys.argv[1:] if not a.endswith(".py")), "pruefen")
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
RES = "/Game/Ash/Items/Resources"
TREE = f"{RES}/BP_AshTree_Base"
DW = f"{RES}/BP_AshDeadwood_Base"
LOOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
MGE3D = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/"
BC = "/Game/Vendor/BlackCherryBrokenTrunks01/2_Low/Static_Meshes/"   # aus dem Lager kopiert (17.10.), im Editor nach Vendor/ verschoben
# Totholz-Kind -> liegendes Modell (Kapitel Ressourcen §6: Sichtung 51/53 umgestürzte Tanne/Kiefer, 136/137 Black-Cherry-Stammstücke)
TOTHOLZ = {"FallenFir": MGE3D + "FallenFirTree/SM_FallenFirTree", "FallenPine": MGE3D + "FallenPineTree/SM_FallenPineTree",
           "CherryTrunk01": BC + "SM_BlackCherryBrokenTrunk01_LOW", "CherryTrunk02": BC + "SM_BlackCherryBrokenTrunk02_LOW"}
STUECKE_AB_CM = 500.0          # ab 5 m Länge 3 Stücke, sonst 2 (Brief: Stückzahl nach Länge 2–3)
TOTHOLZ_LEBEN = 100.0          # ESRPG-Leben (Durability); bei 0 passiert beim Totholz nichts (DestructTree leer), es füllt sich wieder auf
# Werte, die das Totholz von BP_AshTree_Base übernimmt (dort von baum_setup.py werte gesetzt)
VON_BAUM = ("StueckHaltbarkeit", "GrundHolzschaden", "VerrottReste", "VerrottStamm", "PruefTakt", "NachwachsAbstand", "BauAbstand", "RespawnTage")
OVERRIDES = ("AshKerbeHieb", "DestructTree", "AshStammHieb", "AshStammWeg", "UpdateTreeMesh", "RespawnTree", "OnRep_FallStart", "AshRestTakt")
WETTER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
# Holz am Boden: Gruppe -> (DT_Items-Zeile, Black-Cherry-Scheit, Farbe = Faktor auf die Kirschholz-Textur, Material-Parameter _Color)
B3D = "/Game/Vendor/B3D/Models/FirewoodBCP01/1_High/"
HOLZ_BODEN = {"Weich": ("Component_Wood", "SM_FirewoodBlackCherryPiece01", (1.5, 1.35, 1.0)),
              "Hart": ("Ash_Wood_Oak", "SM_FirewoodBlackCherryPiece02", (0.5, 0.42, 0.36)),
              "Esche": ("Ash_Wood_Ash", "SM_FirewoodBlackCherryPiece03", (1.05, 0.97, 0.82))}


def pie():
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()


def cdo(p):
    return unreal.get_default_object(unreal.load_asset(p).generated_class())


def kinder():
    return [f"{RES}/BP_AshDeadwood_{n}" for n, m in TOTHOLZ.items() if eal.does_asset_exist(m)]


def child_bp(path, parent_cls):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent_cls)
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
        print(TAG, "angelegt", path)
    return unreal.load_asset(path)


def static_mesh_vorlage(bp):
    # Vorlage des geerbten Bauteils StaticMesh für genau diesen Blueprint (Lehre 07.10.: nie die der Elternklasse)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(hd), bp)
        if isinstance(o, unreal.StaticMeshComponent) and o.get_name().replace("_GEN_VARIABLE", "") == "StaticMesh":
            return o
    raise RuntimeError(f"{TAG}: {bp.get_name()} ohne Bauteil StaticMesh")


def teil_totholz_basis():
    base = child_bp(DW, unreal.load_asset(TREE).generated_class())
    for f in OVERRIDES:
        if f not in [str(g) for g in bel.list_graph_names(base)]:
            bel.add_function_override(base, f)
            print(TAG, f"Override {f} angelegt")
    bel.compile_blueprint(base)
    for p in kinder():
        bel.compile_blueprint(child_bp(p, base.generated_class()))
    print(TAG, "totholz_basis: Graphen", [str(g) for g in bel.list_graph_names(base)], "Kinder", [p.split("/")[-1] for p in kinder()])


def laenge(mesh):
    b = mesh.get_bounding_box()
    x, y, z = b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z
    if x < max(y, z):
        raise RuntimeError(f"{TAG}: {mesh.get_name()} liegt nicht entlang X ({x:.0f}/{y:.0f}/{z:.0f} cm) – AshStammHieb teilt entlang X")
    return x


def teil_totholz_werte():
    baum = cdo(TREE)
    tag_s = cdo(WETTER).get_editor_property("DayLengthMinutes") * 60.0
    leer = unreal.DataTableRowHandle(data_table=LOOT, row_name="Ash_Deadwood_Hit")
    for p in [DW] + kinder():
        bp = unreal.load_asset(p)
        c = cdo(p)
        n = p.split("_")[-1]
        mesh = unreal.load_asset(TOTHOLZ.get(n, TOTHOLZ["FallenFir"]))
        stuecke = 3 if laenge(mesh) >= STUECKE_AB_CM else 2
        for k in VON_BAUM:
            c.set_editor_property(k, baum.get_editor_property(k))
        werte = {"DefaultMesh": mesh, "CuttedMesh": None, "SetzlingMesh": None, "BlaetterEffekt": None, "KroneSlots": [], "KerbeStufen": 0,
                 "Liegt": True, "Stuecke": stuecke, "RestStuecke": stuecke, "StueckLeben": baum.get_editor_property("StueckHaltbarkeit"),
                 "MaxDurability": TOTHOLZ_LEBEN, "Durability": TOTHOLZ_LEBEN, "CanRespawn": True, "Experience": 1.0,
                 "RespawnTime": baum.get_editor_property("RespawnTage") * tag_s,
                 "HitLootHandle": leer, "DestructLootHandle": leer, "DestructTopLootHandle": leer, "FullDestructLootHandle": leer,
                 "StueckLootHandle": unreal.DataTableRowHandle(data_table=LOOT, row_name="Ash_Deadwood_Stueck")}
        for k, v in werte.items():
            c.set_editor_property(k, v)
        sm = static_mesh_vorlage(bp)
        sm.modify()
        sm.set_editor_property("evaluate_world_position_offset", False)   # Totholz ohne Wind
        bel.compile_blueprint(bp)
        c = cdo(p)
        print(TAG, f"totholz_werte: {p.split('/')[-1]} Modell {mesh.get_name()} {laenge(mesh):.0f} cm -> {c.get_editor_property('Stuecke')} Stücke, "
                   f"Wiederkehr {c.get_editor_property('RespawnTage'):g} Spieltage = {c.get_editor_property('RespawnTime'):.0f} s, "
                   f"Beute {c.get_editor_property('StueckLootHandle').row_name}, Stück {c.get_editor_property('StueckHaltbarkeit'):g}, "
                   f"Verrotten Reste {c.get_editor_property('VerrottReste'):g} s / Stamm {c.get_editor_property('VerrottStamm'):g} s, Wind {static_mesh_vorlage(bp).get_editor_property('evaluate_world_position_offset')}")


def teil_holz_boden():
    src_mi = unreal.load_asset(B3D + "Material_Instance/MI_FirewoodBlackCherryPieces01")
    if not src_mi:
        raise RuntimeError(f"{TAG}: Black-Cherry-Brennholz fehlt in Ash ({B3D}) – erst aus dem Lager kopieren")
    for gruppe, (row, scheit, farbe) in HOLZ_BODEN.items():
        mi_p, sm_p = f"{RES}/Materials/MI_AshHolz_{gruppe}", f"{RES}/SM_AshHolz_{gruppe}"
        if not eal.does_asset_exist(mi_p):
            tools.create_asset(mi_p.rsplit("/", 1)[1], mi_p.rsplit("/", 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi = unreal.load_asset(mi_p)
        mel.set_material_instance_parent(mi, src_mi)
        mel.set_material_instance_vector_parameter_value(mi, "_Color", unreal.LinearColor(*farbe, 1.0))
        mel.update_material_instance(mi)
        if not eal.does_asset_exist(sm_p):
            eal.duplicate_asset(B3D + scheit, sm_p)
        sm = unreal.load_asset(sm_p)
        sm.modify()
        sm.set_material(0, mi)
        print(TAG, f"holz_boden: {row} -> {sm.get_name()} (aus {scheit}) Material {mi.get_name()} Farbe {mel.get_material_instance_vector_parameter_value(mi, '_Color')}")


def drop_mesh(rows, row):
    import re
    m = re.search(r'\("Drop", "[^\']*\'([^\'.]+)', rows[row]["StaticMeshes"]) if row in rows else None
    return m.group(1) if m else None


def teil_pruefen():
    fehler = []
    tree_cls = unreal.load_asset(TREE).generated_class()
    base = unreal.load_asset(DW)
    if not base:
        fehler.append("BP_AshDeadwood_Base fehlt")
    else:
        fehlt = [f for f in OVERRIDES + ("AshTotholzSpaene",) if f not in [str(g) for g in bel.list_graph_names(base)]]
        if fehlt:
            fehler.append(f"BP_AshDeadwood_Base ohne {fehlt}")
    for n in TOTHOLZ:
        p = f"{RES}/BP_AshDeadwood_{n}"
        if not eal.does_asset_exist(p):
            fehler.append(f"{p.split('/')[-1]} fehlt")
            continue
        bp, c = unreal.load_asset(p), cdo(p)
        m = c.get_editor_property("DefaultMesh")
        soll = 3 if laenge(m) >= STUECKE_AB_CM else 2
        print(TAG, f"pruefen: {n} Modell {m.get_name()} Stücke {c.get_editor_property('Stuecke')}/{c.get_editor_property('RestStuecke')} liegt {c.get_editor_property('Liegt')} "
                   f"Tausch {c.get_editor_property('InstancedComponentClass')}")
        if not unreal.MathLibrary.class_is_child_of(bp.generated_class(), tree_cls):
            fehler.append(f"{n}: kein Kind von BP_AshTree_Base")
        if m.get_path_name().split(".")[0] != TOTHOLZ[n] or c.get_editor_property("Stuecke") != soll or c.get_editor_property("RestStuecke") != soll or not c.get_editor_property("Liegt"):
            fehler.append(f"{n}: Modell/Stücke/Liegt falsch")
        if str(c.get_editor_property("StueckLootHandle").row_name) != "Ash_Deadwood_Stueck" or c.get_editor_property("CuttedMesh"):
            fehler.append(f"{n}: Beute oder Stumpf falsch")
        if not c.get_editor_property("InstancedComponentClass") or not eal.does_asset_exist(f"{RES}/FT_AshDeadwood_{n}"):
            fehler.append(f"{n}: Tausch-Teil/Foliage-Typ fehlt")
        if static_mesh_vorlage(bp).get_editor_property("evaluate_world_position_offset"):
            fehler.append(f"{n}: Wind an")
    for x in "ABC":
        p = f"{RES}/BP_AshCollectable_Branch_{x}"
        if not eal.does_asset_exist(p):
            fehler.append(f"{p.split('/')[-1]} fehlt")
            continue
        c = cdo(p)
        if str(c.get_editor_property("LootHandle").row_name) != "Ash_Branch" or "WoodBranch" not in c.get_editor_property("DefaultMesh").get_name() \
                or not c.get_editor_property("InstancedComponentClass") or not eal.does_asset_exist(f"{RES}/FT_AshCollectable_Branch_{x}"):
            fehler.append(f"{p.split('/')[-1]}: Beute/Modell/Tausch-Teil/Foliage-Typ falsch")
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")
    rows = {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}
    farben = set()
    for gruppe, (row, _, farbe) in HOLZ_BODEN.items():
        soll = f"{RES}/SM_AshHolz_{gruppe}"
        sm = unreal.load_asset(soll)
        mi = sm.get_material(0) if sm else None
        print(TAG, f"pruefen: {row} Boden {drop_mesh(rows, row)} Material {mi.get_name() if mi else None}")
        if drop_mesh(rows, row) != soll or not mi or mi.get_name() != f"MI_AshHolz_{gruppe}":
            fehler.append(f"{row}: Boden-Modell/Material falsch")
        else:
            farben.add(str(mel.get_material_instance_vector_parameter_value(mi, "_Color")))
    if len(farben) != len(HOLZ_BODEN):
        fehler.append(f"Holzfarben nicht verschieden ({farben})")
    print(TAG, "PASSED Äste, Holz am Boden, Totholz stimmig" if not fehler else f"FAILED {fehler}")


def teil_speichern():
    namen = ["BP_AshDeadwood_Base"] + [f"{a}_{n}" for n in TOTHOLZ for a in ("BP_AshDeadwood", "BP_AshInstanced_Deadwood", "FT_AshDeadwood")] + \
            [f"{a}_{x}" for x in "ABC" for a in ("BP_AshCollectable_Branch", "BP_AshInstanced_Branch", "FT_AshCollectable_Branch")] + \
            [f"SM_AshHolz_{g}" for g in HOLZ_BODEN] + [f"Materials/MI_AshHolz_{g}" for g in HOLZ_BODEN]
    pakete = [f"{RES}/{n}" for n in namen] + ["/Game/Ash/Dev/BP_AshDebugSpawner"]
    out = []
    for p in pakete:
        if not eal.does_asset_exist(p):
            out.append((p.split("/")[-1], "fehlt"))
            continue
        a = unreal.load_asset(p)
        a.modify()
        out.append((p.split("/")[-1], eal.save_loaded_asset(a, only_if_is_dirty=False)))
    print(TAG, "speichern:", out)
    if any(ok is False for _, ok in out):
        raise RuntimeError(f"{TAG}: nicht alles gespeichert")


# ---- Testfläche „Wald“ auf L_AshTests (S7even 17.10.: Notiz „wald hier“ bei -2880/4249). Freie Landschaft zwischen den Wänden
# x -5075..-1411, y 1500..7906 (Wände Ash_Mat_Wand_West/West2/West3, Ash_Test_Wand_059). Südteil: je Baumart und Größe ein fällbarer
# Baum-BP im 7-m-Raster (5 Spalten × 4 Reihen), davor eine Reihe Totholz + Äste, je mit blauem Schild; Nordteil (30 × 26 m): kleiner
# Mischwald als Foliage (Instanzen – ESRPG tauscht sie beim Treffen gegen den Baum-BP), dazu Äste und Totholz als Foliage.
# Alles Gesetzte trägt den Tag AshWald (neuer Lauf ersetzt es); Foliage nur, wenn im Waldstück noch keine Instanz dieser Typen steht.
WALD_MAP = "/Game/Ash/Dev/Maps/L_AshTests"
WALD_TAG = "AshWald"
BLAU = unreal.Color(r=20, g=90, b=255, a=255)
WALD_BAEUME = ["BP_AshTree_Oak", "BP_AshTree_Oak_b", "BP_AshTree_Oak_c", "BP_AshTree_Oak_d", "BP_AshTree_Oak_e", "BP_AshTree_Oak_f",
               "BP_AshTree_Beech_01", "BP_AshTree_Beech_02", "BP_AshTree_Beech_03", "BP_AshTree_Beech_04",
               "BP_AshTree_Spruce", "BP_AshTree_Spruce_02", "BP_AshTree_Spruce_03"] + [f"BP_AshTree_Spruce_Half_0{i}" for i in (1, 2, 3, 4)] + \
              [f"BP_AshTree_Spruce_Small_0{i}" for i in (5, 6, 7)]
WALD_RASTER_X, WALD_RASTER_Y = [-4700, -4000, -3300, -2600, -1900], [2300, 3000, 3700, 4400]
WALD_KLEIN_Y = 4900        # Reihe Totholz + Äste
WALD_FLAECHE = (-4900, -1900, 5200, 7800)   # Mischwald (x0, x1, y0, y1)
WALD_ART = {"Oak": "Eiche", "Beech": "Buche", "Spruce": "Fichte", "Deadwood": "Totholz", "Collectable": "Ast"}
WALD_ZUSATZ = {"FallenFir": "Tanne", "FallenPine": "Kiefer", "CherryTrunk01": "Kirsche 1", "CherryTrunk02": "Kirsche 2"}


def wald_name(n):
    t = n.replace("BP_AshTree_", "").replace("BP_AshDeadwood_", "Deadwood_").replace("BP_AshCollectable_Branch_", "Collectable_")
    teile = t.split("_")
    rest = " ".join(teile[1:]) if len(teile) > 1 else ("a" if teile[0] == "Oak" else "full 01")
    return f"{WALD_ART.get(teile[0], teile[0])} {WALD_ZUSATZ.get(rest, rest)}"


def wald_boden(w, x, y):
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 3000.0), unreal.Vector(x, y, -3000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit and hit.to_tuple()[0] else 0.0


def teil_wald():
    import random
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_path_name().split(".")[0] != WALD_MAP:   # genau vergleichen: der Name passt sonst auch auf L_AshTests_V2, dort würde der umgezogene Wald abgerissen
        raise RuntimeError(f"{TAG}: bitte {WALD_MAP} öffnen (auf L_AshTests_V2 steht der Wald im Rohstoff-Hof, siehe Tools/testkarte_v2/)")
    alt = [a for a in eas.get_all_level_actors() if WALD_TAG in [str(t) for t in a.tags]]
    for a in alt:
        eas.destroy_actor(a)
    print(TAG, "wald: alte Wald-Teile ersetzt", len(alt))

    def setzen(cls_path, x, y, text, hoch=120.0):
        z = wald_boden(w, x, y)
        a = eas.spawn_actor_from_class(unreal.load_asset(cls_path).generated_class(), unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=0))
        name = cls_path.split("/")[-1].replace("BP_Ash", "")
        a.set_actor_label(f"Ash_Wald_{name}")
        a.set_folder_path("Testgelaende/Wald")
        a.tags = [unreal.Name(WALD_TAG)]
        s = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y - 250.0, z + hoch), unreal.Rotator(roll=0, pitch=0, yaw=-90))
        s.set_actor_label(f"Ash_Wald_Schild_{name}")
        s.set_folder_path("Testgelaende/Wald/Schilder")
        s.tags = [unreal.Name(WALD_TAG)]
        s.text_render.set_text(text)
        s.text_render.set_editor_property("world_size", 40.0)
        s.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        s.text_render.set_editor_property("text_render_color", BLAU)
        return a

    for i, b in enumerate(WALD_BAEUME):
        m = cdo(f"{RES}/{b}").get_editor_property("DefaultMesh").get_bounding_box()
        setzen(f"{RES}/{b}", WALD_RASTER_X[i % 5], WALD_RASTER_Y[i // 5], f"{wald_name(b)} ({(m.max.z - m.min.z) / 100:.0f} m)")
    klein = [f"{RES}/BP_AshDeadwood_{n}" for n in TOTHOLZ] + [f"{RES}/BP_AshCollectable_Branch_{x}" for x in "ABC"]
    xs = [-4150, -3500, -3000, -2600, -2200, -1900, -1600]   # Tanne 7,3 m lang, Ursprung am Wurzelende, liegt nach -X
    for x, p in zip(xs, klein):
        setzen(p, x, WALD_KLEIN_Y, wald_name(p.split("/")[-1]), 80.0)
    print(TAG, f"wald: {len(WALD_BAEUME)} Baum-BPs, {len(klein)} Totholz/Äste, je mit Schild")

    # Foliage-Mischwald
    x0, x1, y0, y1 = WALD_FLAECHE
    ifas = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor)
    fts = sorted(a.split(".")[0] for a in eal.list_assets(RES, recursive=False)
                 if a.split("/")[-1].split(".")[0].startswith(("FT_AshTree_Spruce", "FT_AshTree_Oak", "FT_AshTree_Beech", "FT_AshCollectable_Branch_", "FT_AshDeadwood_"))
                 and "SpruceValley" not in a)
    klassen = [unreal.load_asset(p).get_editor_property("component_class") for p in fts]
    schon = 0
    for a in ifas:
        for k in klassen:
            for c in a.get_components_by_class(k):
                for i in range(c.get_instance_count()):
                    l = c.get_instance_transform(i, True).translation
                    schon += x0 <= l.x <= x1 and y0 <= l.y <= y1
    if schon:
        print(TAG, f"wald: Foliage schon da ({schon} Instanzen) – nicht neu gesetzt")
    else:
        rnd = random.Random(17)
        art = lambda pre: [p for p in fts if p.split("/")[-1].startswith(pre)]
        plan = []
        # Eiche/Buche halbe Dichte: 10-m-Raster, abwechselnd; Fichte im 5-m-Raster dazwischen (gut die Hälfte der Plätze)
        for gx in range(x0 + 500, x1, 1000):
            for gy in range(y0 + 500, y1, 1000):
                plan.append((rnd.choice(art("FT_AshTree_Oak") if ((gx - x0) // 1000 + (gy - y0) // 1000) % 2 else art("FT_AshTree_Beech")), gx, gy, 150))
        for gx in range(x0 + 250, x1, 500):
            for gy in range(y0 + 250, y1, 500):
                if (gx - x0) % 1000 == 500 and (gy - y0) % 1000 == 500:
                    continue
                if rnd.random() < 0.45:
                    plan.append((rnd.choice(art("FT_AshTree_Spruce")), gx, gy, 120))
        for ft in art("FT_AshCollectable_Branch_") * 2 + art("FT_AshDeadwood_"):
            plan.append((ft, rnd.uniform(x0 + 200, x1 - 200), rnd.uniform(y0 + 200, y1 - 200), 0))
        zahl = {}
        for ft, x, y, streu in plan:
            x, y = x + rnd.uniform(-streu, streu), y + rnd.uniform(-streu, streu)
            t = unreal.Transform(location=unreal.Vector(x, y, wald_boden(w, x, y)), rotation=unreal.Rotator(roll=0, pitch=0, yaw=rnd.uniform(0, 360)))
            unreal.InstancedFoliageActor.add_instances(w, unreal.load_asset(ft), [t])
            k = ft.split("/")[-1].split("_")[1].replace("Ash", "") + "_" + ft.split("/")[-1].split("_")[2]
            zahl[k] = zahl.get(k, 0) + 1
        print(TAG, f"wald: Foliage gesetzt {zahl} auf {(x1 - x0) / 100:.0f} × {(y1 - y0) / 100:.0f} m")
    print(TAG, "wald: Karte gespeichert", les.save_current_level())


def teil_wald_bild():
    # Übersichtsbild aus dem Editor (schräg von Süden über die Testfläche); Datei landet in Ash/Saved/Screenshots
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    ues.set_level_viewport_camera_info(unreal.Vector(-3250, -300, 7000), unreal.Rotator(roll=0, pitch=-58, yaw=90))
    unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, "wald-uebersicht.png")
    print(TAG, "wald_bild: angefordert (Ash/Saved/Screenshots/…/wald-uebersicht.png)")


if pie():
    raise RuntimeError(f"{TAG}: Play läuft")
if PART in ("totholz_basis", "totholz_werte", "holz_boden", "pruefen", "speichern", "wald", "wald_bild"):
    globals()[f"teil_{PART}"]()
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART}")
