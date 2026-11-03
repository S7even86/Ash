"""Bäume fällen (Plan docs/superpowers/plans/2026-10-16-baeume-faellen.md), Python-Schritte im Ash-Editor (kein Play).
Aufruf: ue_remote.py "G:/Game/Tools/baum_setup.py <teil>" --project Ash
Teile: lesen (nur lesen: Vorgabewerte von BP_Tree_Base, BP_AshTree_Oak und dem Test-Baum Ash_Test_Eiche, Beute-Zeilen Ash_Tree_Oak_*, Boden-Gegenstand BP_Item)
      kerbe_material (Task 1: T_Timbers_BC/_N aus LakeTown nach Baum/ kopieren, Decal-Material M_AshKerbe + Instanz MI_AshKerbe)
      basis (Task 1: BP_AshTree_Base als Kind von BP_Tree_Base mit Decal-Bauteil „Kerbe“ (MI_AshKerbe) an StaticMesh und HitTree-Override; alle BP_AshTree_* darauf umhängen)
      werte (Task 1–3, NACH add_baum.mjs kerbe/fall/zerlegen: Vorgaben Kerbe/Zittern/Blätter/Fall/Stücke, Knarz-Ton, Kronen-Slots je Modell,
             Leben und Stückzahl je Baum nach Größe, Grund-Holzschaden (Steinbeil), Stück-Beute je Baum, Stammquerschnitt für die Kapsel StammKollision;
             Task 6: echte Modelle je Baum-BP (MODELLE), Buchen-Texturen auf 4K, RespawnTage -> RespawnTime/VerrottStamm aus der
             Tageslänge von BP_AshWeatherManager – nach jeder Änderung der Tageslänge neu laufen lassen, dann speichern)
      fall_assets (Task 2: Knarz-Ton A_Creak_01(+_Cue) aus dem Lager nach Baum/ kopieren, M_AshUnsichtbar für die Krone)
      fall_basis (Task 2: Bauteil „Stamm“ an BP_AshTree_Base, DestructTree-Override)
      zerlegen_basis (Task 3: FullyDestructTree-Override – der Stumpf bleibt, add_baum.mjs zerlegen leert es)
      nachwachsen_basis (Task 4: Overrides RespawnTree + UpdateTreeMesh – add_baum.mjs nachwachsen leert sie)
      speicher_basis (Task 5: Overrides GetFormattedVariables_BPI + LoadData_BPI – add_baum.mjs speicher füllt sie)
      liegend_basis (Task 6 Fix 2: Bauteil StammLog = astloser liegender Stamm an BP_AshTree_Base, Vorlage je Baum-BP mit Wind-Grenze)
      speichern (genau die Assets dieses Plans: BP_AshTree_Base, BP_AshTree_*, Ordner Baum/ – nie L_AshTests/Spielfigur/AC_AshWerkzeug)
Reihenfolge Task 1: kerbe_material -> basis -> node Tools/add_baum.mjs kerbe -> ash_rpc.mjs BaumHiebFx --multicast -> werte -> speichern
Reihenfolge Task 2: fall_assets -> fall_basis -> node Tools/add_baum.mjs fall -> ash_rpc.mjs BaumAufschlagFx --multicast -> werte -> speichern
Reihenfolge Task 3: Tools/ash_tables/apply_loot.py -> zerlegen_basis -> node Tools/add_baum.mjs fall zerlegen -> werte -> speichern
Reihenfolge Task 4: nachwachsen_basis -> node Tools/add_baum.mjs fall zerlegen nachwachsen -> werte -> speichern
Reihenfolge Task 5: speicher_basis -> node Tools/add_baum.mjs fall speicher -> speichern
Reihenfolge Task 6 Fix 2: liegend_basis -> node Tools/add_baum.mjs fall liegend -> werte -> speichern
Signaturen/Abläufe der ESRPG-Klasse: .superpowers/sdd/2026-10-16-baeume-faellen/esrpg-baum.md"""
import json
import sys
import unreal
sys.stdout.reconfigure(encoding="utf-8")
TAG = "ASH-BAUM"
PART = sys.argv[1] if len(sys.argv) > 1 else "lesen"
ESRPG = "/Game/EasySurvivalRPG/Blueprints/"
TREE_VARS = ["DefaultMesh", "CuttedMesh", "Durability", "MaxDurability", "Destructed", "FullyDestructed", "SpawnedFromInstance", "CanRespawn", "RespawnTime",
             "HitLootHandle", "DestructLootHandle", "DestructTopLootHandle", "FullDestructLootHandle", "HitLootSocketName", "InstancedComponentClass", "SaveID", "Experience"]


def pie():
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()


def werte(obj, namen, vorsatz):
    for n in namen:
        try:
            v = obj.get_editor_property(n)
            v = v.row_name if isinstance(v, unreal.DataTableRowHandle) else v
        except Exception as e:
            v = f"FEHLER {e}"
        print(f"{TAG} {vorsatz}{n} = {v}")


def teil_lesen():
    for pfad in (ESRPG + "InteractionObjects/Trees/BP_Tree_Base", "/Game/Ash/Items/Resources/BP_AshTree_Oak"):
        print(f"{TAG} --- {pfad.split('/')[-1]} (Vorgabe)")
        werte(unreal.get_default_object(unreal.load_asset(pfad).generated_class()), TREE_VARS, "")
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_actor_label() == "Ash_Test_Eiche":
            print(f"{TAG} --- Ash_Test_Eiche ({a.get_class().get_name()}) bei {a.get_actor_location()}")
            werte(a, TREE_VARS, "")
            print(f"{TAG} Bauteile: {[c.get_name() for c in a.get_components_by_class(unreal.ActorComponent)]}")
    dt = unreal.load_asset(ESRPG + "DataTables/DT_LootLists")
    for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt)):
        if r["Name"].startswith("Ash_Tree_Oak"):
            print(f"{TAG} Beute {r['Name']}: " + ", ".join(f"{i['ItemHandle']['RowName']} {i['LootChance']:g}x {i['MinAmount']}-{i['MaxAmount']}" for i in r["LootItems"]))
    werte(unreal.get_default_object(unreal.load_asset(ESRPG + "InteractionObjects/Items/BP_Item").generated_class()),
          ["Amount", "SimulatePhysics", "DestroyTime", "CanDecay", "DecayTickTime"], "BP_Item.")


# ---- Task 1: BP_AshTree_Base + Kerbe/Zittern/Blätter
eal = unreal.EditorAssetLibrary
ML = unreal.MaterialEditingLibrary
RES = "/Game/Ash/Items/Resources"
BAUM = f"{RES}/Baum"
BASE = f"{RES}/BP_AshTree_Base"
TREE_BASE = ESRPG + "InteractionObjects/Trees/BP_Tree_Base"
M_KERBE, MI_KERBE = f"{BAUM}/M_AshKerbe", f"{BAUM}/MI_AshKerbe"
BLAETTER = "/Game/Vendor/MedievalGameEnvironment/Effects/Leaves/NS_FallingLeaves"
# Leben je Baumgröße = gewünschte Steinbeil-Hiebe × Holzschaden des Steinbeils (Spec §2, einstellbar; Kapitel „Schaden“ stimmt ab).
# Größe = Höhe des Baum-Modells (DefaultMesh): unter JUNG_BIS cm junger Baum, unter MITTEL_BIS mittel, sonst groß.
exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
HIEBE = {k: int(v) for k, v in schaden_gruppe("BP_AshTree_*", "Hiebe_").items()}   # jung / mittel / gross
JUNG_BIS, MITTEL_BIS = 1000.0, 2000.0
# Vorgaben der Kerbe/des Zitterns (Brief Task 1)
VORGABEN = {"KerbeStufen": 4, "KerbeHoehe": 60.0, "ZitternGrad": 1.5, "ZitternDauer": 0.6}


def ash_baeume():
    return sorted(a.split(".")[0] for a in eal.list_assets(RES, recursive=False) if a.split("/")[-1].startswith("BP_AshTree_") and "BP_AshTree_Base" not in a)


def test_klassen():
    # Klassen der Test-Bäume auf L_AshTests (Ash_Test_Eiche/_Fichte) – müssen mit umgehängt werden
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    return {a.get_actor_label(): a.get_class().get_path_name().rsplit(".", 1)[0] for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
            if a.get_actor_label() in ("Ash_Test_Eiche", "Ash_Test_Fichte")}


def bp_bauteile(bp):
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    out = {}
    for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(hd)
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (hd, d))
    return out


def vergleichswert(obj, n):
    # Zeilen-Verweise über den Zeilennamen vergleichen (der Text einer Struktur enthält ihre Speicheradresse)
    v = obj.get_editor_property(n)
    return str(v.row_name) if isinstance(v, unreal.DataTableRowHandle) else str(v)


def kerbe_vorlage(bp):
    # Vorlage des Bauteils „Kerbe“ für genau diesen Blueprint (nie die Vorlage der Elternklasse, Lehre 07.10.)
    c = bp_bauteile(bp).get("Kerbe")
    return unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(c[1], bp) if c else None


def teil_kerbe_material():
    tex = {}
    for n in ("T_Timbers_BC", "T_Timbers_N"):
        if not eal.does_asset_exist(f"{BAUM}/{n}"):
            eal.duplicate_asset(f"/Game/Vendor/LakeTown/Textures/{n}", f"{BAUM}/{n}")
            print(TAG, "kopiert", n)
        tex[n] = unreal.load_asset(f"{BAUM}/{n}")
    if not eal.does_asset_exist(M_KERBE):
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_AshKerbe", BAUM, unreal.Material, unreal.MaterialFactoryNew())
        print(TAG, "angelegt M_AshKerbe")
    m = unreal.load_asset(M_KERBE)
    ML.delete_all_material_expressions(m)
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_DEFERRED_DECAL)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    # DBuffer Farbe+Normal+Rauheit: 5.8 leitet die Decal-Art aus den belegten Ausgängen ab (decal_blend_mode ist veraltet)
    E = lambda cls, x, y: ML.create_material_expression(m, cls, x, y)

    def k(wert, x, y):
        c = E(unreal.MaterialExpressionConstant, x, y)
        c.set_editor_property("r", wert)
        return c

    def op(cls, a, b, x, y):
        n = E(cls, x, y)
        ML.connect_material_expressions(a, "", n, "A")
        ML.connect_material_expressions(b, "", n, "B")
        return n

    def eins(cls, a, x, y):
        n = E(cls, x, y)
        ML.connect_material_expressions(a, "", n, "")
        return n

    def maske(kanal, x, y):
        n = E(unreal.MaterialExpressionComponentMask, x, y)
        for c in "rgba":
            n.set_editor_property(c, c == kanal)
        ML.connect_material_expressions(tc, "", n, "")
        return n

    # Keilform von vorn gesehen = Linse: senkrecht Dreieck keil = 1-|2V-1| (Mitte tief, oben/unten Schnittkante), zu den Seiten hin
    # schmaler (minus 0,8·(2U-1)²) -> spitz auslaufende Kerbe; Rand weich über ×4 und saturate (Kontrollbild 16.10.: ×3-Rechteck sah wie ein Band aus)
    tc = E(unreal.MaterialExpressionTextureCoordinate, -1600, 0)
    # Decal-UV: R läuft entlang der Decal-Höhe (Z), G entlang der Breite (Y) – Kontrollbild 16.10. zeigte die Linse sonst hochkant
    v, u = maske("r", -1400, 100), maske("g", -1400, -100)
    keil = eins(unreal.MaterialExpressionOneMinus, eins(unreal.MaterialExpressionAbs, op(unreal.MaterialExpressionSubtract, op(unreal.MaterialExpressionMultiply, v, k(2.0, -1300, 200), -1200, 100), k(1.0, -1200, 200), -1100, 100), -1000, 100), -900, 100)
    u1 = op(unreal.MaterialExpressionSubtract, op(unreal.MaterialExpressionMultiply, u, k(2.0, -1300, -200), -1200, -100), k(1.0, -1200, -200), -1100, -100)
    quer = op(unreal.MaterialExpressionMultiply, op(unreal.MaterialExpressionMultiply, u1, u1, -1000, -100), k(0.8, -1000, -200), -900, -100)
    form = eins(unreal.MaterialExpressionSaturate, op(unreal.MaterialExpressionMultiply, op(unreal.MaterialExpressionSubtract, keil, quer, -700, 0), k(4.0, -700, 150), -600, 0), -500, 0)
    tiefe = E(unreal.MaterialExpressionScalarParameter, -700, 300)
    tiefe.set_editor_property("parameter_name", "Tiefe")
    tiefe.set_editor_property("default_value", 0.5)
    # Deckkraft = Keil × lerp(0,6..1, Tiefe); innen dunkler (Schatten im Keil), je tiefer desto dunkler
    deck = E(unreal.MaterialExpressionLinearInterpolate, -500, 300)
    ML.connect_material_expressions(k(0.6, -650, 400), "", deck, "A")
    ML.connect_material_expressions(k(1.0, -650, 460), "", deck, "B")
    ML.connect_material_expressions(tiefe, "", deck, "Alpha")
    ML.connect_material_property(op(unreal.MaterialExpressionMultiply, form, deck, -300, 200), "", unreal.MaterialProperty.MP_OPACITY)
    uv = op(unreal.MaterialExpressionMultiply, tc, k(0.5, -1500, 600), -1400, 500)
    bc = E(unreal.MaterialExpressionTextureSample, -1100, 500)
    bc.set_editor_property("texture", tex["T_Timbers_BC"])
    ML.connect_material_expressions(uv, "", bc, "UVs")
    nm = E(unreal.MaterialExpressionTextureSample, -1100, 800)
    nm.set_editor_property("texture", tex["T_Timbers_N"])
    nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    ML.connect_material_expressions(uv, "", nm, "UVs")
    dunkel = E(unreal.MaterialExpressionLinearInterpolate, -700, 600)
    ML.connect_material_expressions(k(1.3, -850, 650), "", dunkel, "A")   # frisches Holz an den Schnittkanten heller
    ML.connect_material_expressions(k(0.55, -850, 700), "", dunkel, "B")
    ML.connect_material_expressions(op(unreal.MaterialExpressionMultiply, keil, tiefe, -850, 750), "", dunkel, "Alpha")
    ML.connect_material_property(op(unreal.MaterialExpressionMultiply, bc, dunkel, -400, 500), "", unreal.MaterialProperty.MP_BASE_COLOR)
    ML.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    ML.connect_material_property(k(0.85, -400, 900), "", unreal.MaterialProperty.MP_ROUGHNESS)
    ML.delete_unused_expressions(m)   # delete_all_material_expressions liess bei jedem Neubau Reste stehen (16.10.: 64 statt 35 Knoten)
    ML.recompile_material(m)
    # connect_material_property scheitert still bei falschem Ausgangsnamen (16.10.: Grundfarbe fehlte) -> prüfen
    fehlt = [p for p in ("MP_OPACITY", "MP_BASE_COLOR", "MP_NORMAL", "MP_ROUGHNESS") if not ML.get_material_property_input_node(m, getattr(unreal.MaterialProperty, p))]
    if fehlt:
        raise RuntimeError(f"{TAG}: M_AshKerbe ohne Eingang {fehlt}")
    mi = unreal.load_asset(MI_KERBE) if eal.does_asset_exist(MI_KERBE) else \
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_AshKerbe", BAUM, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, m)
    ML.update_material_instance(mi)
    print(TAG, "kerbe_material: M_AshKerbe Ausdrücke", ML.get_num_material_expressions(m), "Domäne", m.get_editor_property("material_domain"),
          "Parameter", [str(n) for n in ML.get_scalar_parameter_names(m)], "MI-Eltern", mi.get_editor_property("parent").get_name())


def teil_basis():
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    if not eal.does_asset_exist(BASE):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(TREE_BASE).generated_class())
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshTree_Base", RES, None, f)
        print(TAG, "angelegt", BASE)
    base = unreal.load_asset(BASE)
    teile = bp_bauteile(base)
    if "Kerbe" not in teile:
        h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=teile["StaticMesh"][0], new_class=unreal.DecalComponent, blueprint_context=base))
        sds.rename_subobject(h, unreal.Text("Kerbe"))
        print(TAG, "Bauteil Kerbe angelegt", fehler)
    kv = kerbe_vorlage(base)
    # vor dem Umhängen setzen: die Kinder übernehmen die Vorlage beim Umhängen (spätere Änderungen erreichen deren Vorlagen nicht sicher)
    kv.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, VORGABEN["KerbeHoehe"]))
    kv.set_editor_property("decal_material", unreal.load_asset(MI_KERBE))
    kv.set_editor_property("decal_size", unreal.Vector(35.0, 12.0, 6.0))   # AshKerbeSetzen stellt die Größe je Stufe
    kv.set_editor_property("visible", False)   # unsichtbar bis zum ersten Hieb (AshKerbeSetzen)
    # HitTree überschreiben (Funktions-Override mit Parent-Aufruf; der DSL/MCP kann Parent-Knoten nicht anlegen,
    # MCP add_function_graph lehnt die ereignisförmige Funktion ab). Logik hängt add_baum.mjs kerbe dahinter.
    if "HitTree" not in unreal.BlueprintEditorLibrary.list_graph_names(base):
        unreal.BlueprintEditorLibrary.add_function_override(base, "HitTree")
        print(TAG, "HitTree-Override angelegt")
    unreal.BlueprintEditorLibrary.compile_blueprint(base)
    base_cls = base.generated_class()
    ziele = sorted(set(ash_baeume()) | set(test_klassen().values()))
    out = []
    for p in ziele:
        bp = unreal.load_asset(p)
        cls = bp.generated_class()
        if unreal.MathLibrary.class_is_child_of(cls, base_cls):
            out.append((p.split("/")[-1], "schon"))
            continue
        cdo = unreal.get_default_object(cls)
        vorher = {n: vergleichswert(cdo, n) for n in TREE_VARS}
        unreal.BlueprintEditorLibrary.reparent_blueprint(bp, base_cls)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        cdo = unreal.get_default_object(bp.generated_class())
        anders = [n for n in TREE_VARS if vergleichswert(cdo, n) != vorher[n]]
        out.append((p.split("/")[-1], "umgehängt", "Werte gleich" if not anders else f"GEÄNDERT {anders}"))
    print(TAG, "basis: Test-Bäume", test_klassen())
    for x in out:
        print(TAG, "basis:", x)


def stein_holzschaden():
    import re
    csv = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(unreal.load_asset(ESRPG + "DataTables/DT_Items"))
    zeile = next(z for z in csv.splitlines() if z.startswith("Tool_StoneHatchet,"))
    return float(re.search(r'WoodcuttingDamage""\),Value=([0-9.]+)', zeile).group(1))


# ---- Task 6: echte Modelle (S7even 16.10., docs/analysis/2026-10-16-kapitel-ressourcen.md §6) und Zeiten aus dem Spieltag
MGE3D = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/"
OAK = "/Game/Vendor/MAEOakForest/Meshes/Environments/Trees/"
PN = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Meshes/small/"
EB = "/Game/Vendor/EuropeanBeech/Geometry/PivotPainter/"
# Baum-BP -> (DefaultMesh oder None = bleibt, CuttedMesh = Stumpf, SetzlingMesh). Eichen a–f und Fichten (grüne Kopien von spruce_full_01–03,
# green_spruce_mesh.py) haben ihre Modelle schon – passend zu ihren Foliage-Typen. Kiefer/Tanne (Pine/Fir) bleiben wie sie sind.
MODELLE = {**{f"BP_AshTree_Oak{s}": (None, MGE3D + "TreeStumpB/SM_TreeStumpB", OAK + "SM_Oak_Sapling_a") for s in ("", "_b", "_c", "_d", "_e", "_f")},
           "BP_AshTree_Spruce": (None, MGE3D + "FirTreeStump/SM_FirTreeStump", PN + "spruce_small_03"),
           "BP_AshTree_Spruce_02": (None, MGE3D + "FirTreeStump/SM_FirTreeStump", PN + "spruce_small_04"),
           "BP_AshTree_Spruce_03": (None, MGE3D + "FirTreeStump/SM_FirTreeStump", PN + "spruce_small_03"),
           # 16.10.: halbe und junge Fichten (Baum-BP + grünes Modell legt setup_foliage_resources.py baeume an)
           **{f"BP_AshTree_Spruce_{e}": (None, MGE3D + "FirTreeStump/SM_FirTreeStump", PN + f"spruce_small_0{3 + n % 2}")
              for n, e in enumerate(["Half_01", "Half_02", "Half_03", "Half_04", "Small_05", "Small_06", "Small_07"])},
           **{f"BP_AshTree_Beech_0{i}": (EB + f"SM_EuropeanBeech_Forest_0{i + 4}_PP", MGE3D + "OldStump/SM_OldStump", EB + f"SM_EuropeanBeech_Sapling_0{2 - i % 2}_PP")
              for i in range(1, 5)},
           # 02.11. Esche (Eschenholz): Modell aus Modular Medieval Town, schmal und hellgrün, gut von Eiche und Buche zu unterscheiden; Stumpf und Setzling wie die Buche
           "BP_AshTree_Ash": ("/Game/Vendor/Modular_MedievalTown_WI/Meshes/Nature/SM_Tree_3", MGE3D + "OldStump/SM_OldStump", EB + "SM_EuropeanBeech_Sapling_01_PP")}
WETTER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
RESPAWN_TAGE = 3.0      # Vorgabe für neue Bäume: großer Baum nach 3 Spieltagen (Setzling nach SetzlingAnteil davon)
VERROTT_STAMM_TAGE = 1.0
TEX_MAX = 4096          # Buchen-Texturen (8K) auf 4K begrenzen


def buche_4k(meshes):
    # MaxTextureSize der Buchen-Texturen (Vendor, git-ignoriert) auf 4096: nur eine Einstellung, Quelle bleibt 8K und lässt sich zurückstellen
    tex = {}
    for m in meshes:
        for sl in m.static_materials:
            if sl.material_interface:
                for t in unreal.MaterialEditingLibrary.get_material_used_textures(sl.material_interface):
                    tex[t.get_path_name().split(".")[0]] = t
    for p, t in sorted(tex.items()):
        mx = t.get_editor_property("max_texture_size")
        if p.startswith("/Game/Vendor/EuropeanBeech/") and (mx > TEX_MAX or (mx == 0 and t.blueprint_get_size_x() > TEX_MAX)):
            t.modify()
            t.set_editor_property("max_texture_size", TEX_MAX)
            print(TAG, f"werte: Textur {p} MaxTextureSize {mx} -> {TEX_MAX}, gespeichert {eal.save_loaded_asset(t, only_if_is_dirty=False)}")


def teil_werte():
    # Vorgaben an jedem Baum-Standardobjekt (Basis + Kinder) einzeln: Änderungen am Standardobjekt der Basis erreichen schon
    # kompilierte Kinder nicht
    holz = stein_holzschaden()
    loot = unreal.load_asset(ESRPG + "DataTables/DT_LootLists")
    loot_zeilen = {str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(loot)}
    # Task 6: RespawnTage (neu, Ash|Baum) – Nachwachszeit in Spieltagen; RespawnTime/VerrottStamm daraus × Tageslänge des Wettermanagers
    bel = unreal.BlueprintEditorLibrary
    base_bp = unreal.load_asset(BASE)
    if "RespawnTage" not in [str(n) for n in bel.list_member_variable_names(base_bp)]:
        t = unreal.EdGraphPinType()
        t.import_text('(PinCategory="real",PinSubCategory="double")')
        if not bel.add_member_variable(base_bp, "RespawnTage", t):
            raise RuntimeError(f"{TAG}: Variable RespawnTage nicht angelegt")
        bel.set_blueprint_variable_category(base_bp, "RespawnTage", unreal.Text("Ash|Baum"))
        bel.compile_blueprint(base_bp)
        for p in ash_baeume():
            bel.compile_blueprint(unreal.load_asset(p))
        print(TAG, "werte: Variable RespawnTage angelegt")
    tag_s = unreal.get_default_object(unreal.load_asset(WETTER).generated_class()).get_editor_property("DayLengthMinutes") * 60.0
    beech = []
    # zweites Argument: nur dieser Baum-BP (02.11. Esche), damit die übrigen Bäume unberührt bleiben
    nur = sys.argv[2] if len(sys.argv) > 2 else None
    for p in [q for q in [BASE] + ash_baeume() if not nur or q.endswith("/" + nur)]:
        c = unreal.get_default_object(unreal.load_asset(p).generated_class())
        name = p.split("/")[-1]
        if name in MODELLE:
            dm, cut, setz = MODELLE[name]
            if dm:
                c.set_editor_property("DefaultMesh", unreal.load_asset(dm))
            c.set_editor_property("CuttedMesh", unreal.load_asset(cut))
            c.set_editor_property("SetzlingMesh", unreal.load_asset(setz))
            if name == "BP_AshTree_Ash":   # eigene Beute-Zeilen, Ash_Wood_Ash = Eschenholz
                for h in ("HitLootHandle", "DestructLootHandle", "DestructTopLootHandle", "FullDestructLootHandle"):
                    alt = str(c.get_editor_property(h).row_name)
                    c.set_editor_property(h, unreal.DataTableRowHandle(data_table=loot, row_name="Ash_Tree_Ash_" + alt.rsplit("Ash_Tree_", 1)[-1].split("_", 1)[1]))
            if "Beech" in name:
                beech += [c.get_editor_property("DefaultMesh"), c.get_editor_property("SetzlingMesh")]
                # Buche gibt Hartholz wie die Eiche (Kapitel Ressourcen §8): eigene Beute-Zeilen Ash_Tree_Beech_* (Ash_Wood_Oak = Hartholz)
                for h in ("HitLootHandle", "DestructLootHandle", "DestructTopLootHandle", "FullDestructLootHandle"):
                    alt = str(c.get_editor_property(h).row_name)
                    c.set_editor_property(h, unreal.DataTableRowHandle(data_table=loot, row_name="Ash_Tree_Beech_" + alt.rsplit("Ash_Tree_", 1)[-1].split("_", 1)[1]))
            print(TAG, f"werte: {name} Modell {c.get_editor_property('DefaultMesh').get_name()}, Stumpf {cut.split('/')[-1]}, Setzling {setz.split('/')[-1]}")
        # Zeiten aus dem Spieltag (eigene RespawnTage je Baum-BP bleiben; 0 = noch nie gesetzt -> Vorgabe)
        if c.get_editor_property("RespawnTage") <= 0:
            c.set_editor_property("RespawnTage", RESPAWN_TAGE)
        c.set_editor_property("RespawnTime", c.get_editor_property("RespawnTage") * tag_s)
        for n, v in VORGABEN.items():
            c.set_editor_property(n, v)
        c.set_editor_property("BlaetterEffekt", unreal.load_asset(BLAETTER))
        # Task 2: Fall-Werte, Knarz-Ton, Kronen-Slots je Modell
        for n, v in FALL_VORGABEN.items():
            c.set_editor_property(n, v)
        c.set_editor_property("KnarzTon", unreal.load_asset(KNARZ_CUE))
        mesh = c.get_editor_property("DefaultMesh")
        krone = [i for i, sl in enumerate(mesh.static_materials) if sl.material_interface and any(k in sl.material_interface.get_name().lower() for k in KRONE_MUSTER)]
        c.set_editor_property("KroneSlots", krone)
        # Kollision des liegenden Stamms = Kapsel entlang der Stammachse (AshFallEnde), Mitte/Halbmesser aus dem Modell
        mx, my, rad = stamm_querschnitt(mesh, krone)
        c.set_editor_property("StammMitte", unreal.Vector(mx, my, 0.0))
        c.set_editor_property("StammRadius", rad)
        print(TAG, f"werte: {name} Stamm Mitte {mx:.0f}/{my:.0f} cm, Halbmesser {rad:.0f} cm")
        # Fix-Runde 2: astloser liegender Stamm (StammLog) – gleiche Länge/Lage wie die Kapsel; dann verschwindet der ganze Baum (alle Plätze)
        log = next((v for k, v in LOGS.items() if name.startswith(k)), None)
        if log:
            # erst rechnen, dann setzen: nie ein Stamm-Modell ohne Stücke (dann wäre mit allen Plätzen in KroneSlots der Baum ganz weg)
            teile = liegend_teile(unreal.load_asset(log), VORGABEN["KerbeHoehe"], mesh.get_bounding_box().max.z, mx, my, rad)
            c.set_editor_property("StammLiegendTeile", teile)
            c.set_editor_property("StammLiegendMesh", unreal.load_asset(log))
            c.set_editor_property("KroneSlots", list(range(len(mesh.static_materials))))
            print(TAG, f"werte: {name} liegend {log.split('/')[-1]} × {len(teile)} Stücke (Maßstab erstes Stück {teile[0].scale3d.x:.2f}/{teile[0].scale3d.y:.2f}/{teile[0].scale3d.z:.2f}), ausgeblendet alle {len(mesh.static_materials)} Plätze")
        else:
            c.set_editor_property("StammLiegendMesh", None)
            c.set_editor_property("StammLiegendTeile", [])
        # Task 3: Stücke, Haltbarkeit je Stück, Grund-Holzschaden (Steinbeil) für den Beil-Faktor, Stück-Beute = Treffer-Zeile mit _Stueck
        for n, v in ZERLEGEN_VORGABEN.items():
            c.set_editor_property(n, v)
        c.set_editor_property("GrundHolzschaden", holz)
        # Task 4: Nachwachsen + Verrotten
        for n, v in NACHWACHS_VORGABEN.items():
            c.set_editor_property(n, v)
        c.set_editor_property("VerrottStamm", VERROTT_STAMM_TAGE * tag_s)
        print(TAG, f"werte: {name} Nachwachsen {c.get_editor_property('RespawnTage'):g} Spieltage = {c.get_editor_property('RespawnTime'):.0f} s, "
                   f"angefangener Stamm verrottet nach {VERROTT_STAMM_TAGE:g} Spieltag = {c.get_editor_property('VerrottStamm'):.0f} s")
        stueck = str(c.get_editor_property("HitLootHandle").row_name).replace("_Hit", "_Stueck")
        if stueck in loot_zeilen:
            c.set_editor_property("StueckLootHandle", unreal.DataTableRowHandle(data_table=loot, row_name=stueck))
        print(TAG, f"werte: {p.split('/')[-1]} Stück-Beute {stueck if stueck in loot_zeilen else '-'}")
        print(TAG, f"werte: {p.split('/')[-1]} Krone {[mesh.static_materials[i].material_interface.get_name() for i in c.get_editor_property('KroneSlots')]}")
        if p == BASE:
            continue
        b = c.get_editor_property("DefaultMesh").get_bounding_box()
        h = b.max.z - b.min.z
        groesse = "jung" if h < JUNG_BIS else "mittel" if h < MITTEL_BIS else "gross"
        leben = HIEBE[groesse] * holz
        c.set_editor_property("MaxDurability", leben)
        c.set_editor_property("Durability", leben)
        c.set_editor_property("Stuecke", STUECKE[groesse])
        print(TAG, f"werte: {p.split('/')[-1]} Höhe {h:.0f} cm -> {groesse}, Leben {leben:g} ({HIEBE[groesse]} Hiebe × {holz:g}), {STUECKE[groesse]} Stücke")
    buche_4k([m for m in beech if m])
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_actor_label() in ("Ash_Test_Eiche", "Ash_Test_Fichte"):
            print(TAG, f"werte: {a.get_actor_label()} auf der Karte: Leben {a.get_editor_property('Durability')}/{a.get_editor_property('MaxDurability')}, KerbeStufen {a.get_editor_property('KerbeStufen')}, "
                       f"Stumpf {a.get_editor_property('CuttedMesh').get_name()}, Setzling {a.get_editor_property('SetzlingMesh')}, RespawnTime {a.get_editor_property('RespawnTime')}")


# ---- Task 2: Fall, Aufschlag, Krone
M_UNSICHTBAR = f"{BAUM}/M_AshUnsichtbar"
LAGER_AUDIO = "G:/AshLager/AshLager/Content/MedievalVillage/Audio"   # Lager nur lesen
KNARZ, KNARZ_CUE = f"{BAUM}/A_Creak_01", f"{BAUM}/A_Creak_01_Cue"
# Vorgaben Fall (Brief Task 2, alle einstellbar)
FALL_VORGABEN = {"FallDauer": 2.4, "FallSchadenAnteil": schaden("BP_AshTree_*", "FallSchadenAnteil"), "FallBreite": 150.0, "UmwerfKraft": 600.0}
# Krone = Material-Slots, deren Material nach Blättern/Zweigen/Fernansicht heißt (alle heutigen Ash-Bäume sind ein einziges Modell)
KRONE_MUSTER = ("leaves", "leaf", "branch", "blatt", "twosided", "decoration", "impostor", "imposter")


def teil_fall_assets():
    import os
    import shutil
    # Knarz-Ton aus dem Lager (MedievalVillage, gleiche Lizenzlage wie der Rest des Lagers): .uasset-Dateien kopieren, im Editor
    # einlesen, im Cue den Wave-Verweis auf die Kopie umbiegen (er zeigte auf /Game/MedievalVillage/...) und beide neu speichern
    ziel = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()) + BAUM.replace("/Game/", "")
    for quelle, name in ((f"{LAGER_AUDIO}/Audio/A_Creak_01.uasset", "A_Creak_01.uasset"), (f"{LAGER_AUDIO}/A_Creak_01_Cue.uasset", "A_Creak_01_Cue.uasset")):
        if not os.path.exists(f"{ziel}/{name}"):
            shutil.copyfile(quelle, f"{ziel}/{name}")
            print(TAG, "kopiert", name)
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([BAUM], True)
    wave, cue = unreal.load_asset(KNARZ), unreal.load_asset(KNARZ_CUE)
    if not wave or not cue:
        raise RuntimeError(f"{TAG}: Knarz-Ton nicht ladbar ({wave}, {cue})")
    n_fix, offen = 0, [cue.get_editor_property("first_node")]
    while offen:
        node = offen.pop()
        if node is None:
            continue
        if isinstance(node, unreal.SoundNodeWavePlayer):
            node.set_editor_property("sound_wave_asset_ptr", wave)
            n_fix += 1
        offen += list(node.get_editor_property("child_nodes"))
    if not n_fix:
        raise RuntimeError(f"{TAG}: im Knarz-Cue keinen Wave-Knoten gefunden")
    print(TAG, "fall_assets: Cue", cue.get_name(), "Wave-Knoten umgebogen", n_fix, "Dauer", round(cue.get_editor_property("duration"), 2), "s")
    # unsichtbares Material für die Krone (Masked, Deckkraft-Maske 0)
    if not eal.does_asset_exist(M_UNSICHTBAR):
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_AshUnsichtbar", BAUM, unreal.Material, unreal.MaterialFactoryNew())
    m = unreal.load_asset(M_UNSICHTBAR)
    ML.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    c = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0)
    c.set_editor_property("r", 0.0)
    ML.connect_material_property(c, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    ML.recompile_material(m)
    if not ML.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY_MASK):
        raise RuntimeError(f"{TAG}: M_AshUnsichtbar ohne Deckkraft-Maske")
    print(TAG, "fall_assets: M_AshUnsichtbar", m.get_editor_property("blend_mode"))


def teil_fall_basis():
    # Bauteil „Stamm“ (StaticMeshComponent an der Wurzel, unsichtbar, ohne Kollision): übernimmt beim Fall den Baum (DefaultMesh) und
    # dreht sich um den Stammfuß; StaticMesh zeigt dann über ESRPGs UpdateTreeMesh den Stumpf. DestructTree-Override (ohne Parent-Aufruf –
    # die Logik schreibt add_baum.mjs fall).
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    base = unreal.load_asset(BASE)
    teile = bp_bauteile(base)
    if "Stamm" not in teile:
        h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=teile["DefaultSceneRoot"][0], new_class=unreal.StaticMeshComponent, blueprint_context=base))
        sds.rename_subobject(h, unreal.Text("Stamm"))
        print(TAG, "Bauteil Stamm angelegt", fehler)
    sv = unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(bp_bauteile(base)["Stamm"][1], base)
    sv.set_editor_property("visible", False)
    sv.set_collision_profile_name("NoCollision")
    sv.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    # Kapsel „StammKollision“ (Kind von Stamm, ohne Kollision): die Kollision des liegenden Stamms nur entlang der Stammachse
    # (AshFallEnde stellt Größe/Lage) – die Modell-Kollision bliebe sonst mit Ast-/Kronen-Hüllen als unsichtbare Wand liegen (Abschluss-Review)
    if "StammKollision" not in bp_bauteile(base):
        h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=bp_bauteile(base)["Stamm"][0], new_class=unreal.CapsuleComponent, blueprint_context=base))
        sds.rename_subobject(h, unreal.Text("StammKollision"))
        print(TAG, "Bauteil StammKollision angelegt", fehler)
    kv = unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(bp_bauteile(base)["StammKollision"][1], base)
    kv.set_collision_profile_name("NoCollision")
    kv.set_editor_property("hidden_in_game", True)
    kv.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    if "DestructTree" not in unreal.BlueprintEditorLibrary.list_graph_names(base):
        unreal.BlueprintEditorLibrary.add_function_override(base, "DestructTree")
        print(TAG, "DestructTree-Override angelegt")
    unreal.BlueprintEditorLibrary.compile_blueprint(base)
    for p in ash_baeume():
        unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(p))
    print(TAG, "fall_basis: Graphen", list(unreal.BlueprintEditorLibrary.list_graph_names(base)))


# ---- Task 3: Stamm zerlegen
# Vorgaben (Brief Task 3). Stuecke nach Stammlänge (Spec §2): werte setzt je Baum-BP STUECKE[jung/mittel/gross] (Größe wie beim Leben);
# die 3 hier gilt nur für BP_AshTree_Base. Totholz (BP_AshDeadwood_*) setzt seine Stücke selbst (holzteile_setup.py), werte fasst es nicht an
ZERLEGEN_VORGABEN = {"Stuecke": 3, "StueckHaltbarkeit": schaden("BP_AshTree_*", "StueckHaltbarkeit")}
STUECKE = {"jung": 2, "mittel": 3, "gross": 4}
STAMM_RADIUS_MIN, STAMM_RADIUS_OHNE = 10.0, 25.0   # Kapsel nie dünner als 10 cm; 25 cm, wenn das Modell keinen Querschnitt hergibt


def stamm_querschnitt(mesh, krone):
    # Stammquerschnitt 80 cm über der Kerbe (über dem Wurzelansatz, unter der ersten Gabel): Schnittpunkte der Dreieckskanten aller
    # Nicht-Kronen-Abschnitte (LOD 0) mit dieser Ebene; Mitte = Median von x/y, Halbmesser = Median-Abstand (einzelne Äste, die die
    # Ebene schneiden, verschieben beides kaum). -> (x, y, Halbmesser) im Modell-Rahmen
    h = VORGABEN["KerbeHoehe"] + 80.0
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    pts = []
    for s in range(mesh.get_num_sections(0)):
        if sms.get_lod_material_slot(mesh, 0, s) in krone:
            continue
        r = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, 0, s)
        vs, tr = [(v.x, v.y, v.z) for v in r[0]], r[1]
        for i in range(0, len(tr) - 2, 3):
            ecken = (vs[tr[i]], vs[tr[i + 1]], vs[tr[i + 2]])
            for a, b in ((ecken[0], ecken[1]), (ecken[1], ecken[2]), (ecken[2], ecken[0])):
                if (a[2] - h) * (b[2] - h) < 0:
                    f = (h - a[2]) / (b[2] - a[2])
                    pts.append((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])))
    if not pts:
        return 0.0, 0.0, STAMM_RADIUS_OHNE
    mx, my = sorted(p[0] for p in pts)[len(pts) // 2], sorted(p[1] for p in pts)[len(pts) // 2]
    d = sorted(((p[0] - mx) ** 2 + (p[1] - my) ** 2) ** 0.5 for p in pts)
    return mx, my, max(STAMM_RADIUS_MIN, d[len(d) // 2])


def teil_zerlegen_basis():
    # Stumpf bleibt immer (Spec F8): ESRPGs FullyDestructTree (Treffer am Stumpf / Ausgraben) zerstört sonst den Actor samt liegendem
    # Stamm. Override ohne Inhalt – der DSL kann keine Overrides anlegen, add_baum.mjs zerlegen entfernt danach den Parent-Aufruf.
    base = unreal.load_asset(BASE)
    if "FullyDestructTree" not in unreal.BlueprintEditorLibrary.list_graph_names(base):
        unreal.BlueprintEditorLibrary.add_function_override(base, "FullyDestructTree")
        print(TAG, "FullyDestructTree-Override angelegt")
    unreal.BlueprintEditorLibrary.compile_blueprint(base)
    print(TAG, "zerlegen_basis: Graphen", list(unreal.BlueprintEditorLibrary.list_graph_names(base)))


# ---- Task 4: Nachwachsen + Verrotten
# Vorgaben (Brief Task 4, alle einstellbar; SetzlingMesh leer = DefaultMesh mit Maßstab 0,15 – Modelle je Art seit Task 6 in MODELLE;
# VerrottStamm überschreibt teil_werte mit VERROTT_STAMM_TAGE × Spieltag)
NACHWACHS_VORGABEN = {"SetzlingAnteil": 0.5, "NachwachsAbstand": 6000.0, "BauAbstand": 800.0, "VerrottReste": 1800.0, "VerrottStamm": 3600.0, "PruefTakt": 30.0}


def teil_nachwachsen_basis():
    # Overrides ohne Inhalt (add_baum.mjs nachwachsen schreibt sie ohne Parent-Aufruf): RespawnTree (zwei Stufen, eigene Nähe-Regeln),
    # UpdateTreeMesh (Setzling). UpdateTreeMesh setzt den Maßstab von StaticMesh -> prüfen, dass kein Baum-BP dort etwas anderes als 1 hat
    base = unreal.load_asset(BASE)
    for f in ("RespawnTree", "UpdateTreeMesh"):
        if f not in unreal.BlueprintEditorLibrary.list_graph_names(base):
            unreal.BlueprintEditorLibrary.add_function_override(base, f)
            print(TAG, f"{f}-Override angelegt")
    unreal.BlueprintEditorLibrary.compile_blueprint(base)
    for p in [BASE] + ash_baeume():
        bp = unreal.load_asset(p)
        c = bp_bauteile(bp).get("StaticMesh")
        sm = unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(c[1], bp) if c else None
        sc = sm.get_editor_property("relative_scale3d") if sm else None
        if sc and (abs(sc.x - 1) > 0.001 or abs(sc.y - 1) > 0.001 or abs(sc.z - 1) > 0.001):
            print(TAG, f"WARNUNG {p.split('/')[-1]}: StaticMesh-Maßstab {sc} (UpdateTreeMesh stellt 1)")
    print(TAG, "nachwachsen_basis: Graphen", list(unreal.BlueprintEditorLibrary.list_graph_names(base)))


# ---- Task 5: Speichern/Laden
def teil_speicher_basis():
    # ESRPG-Speicherfunktionen (BPI_SaveData, in BP_Tree_Base umgesetzt) überschreiben: GetFormattedVariables_BPI und LoadData_BPI.
    # Beide OHNE Parent-Aufruf (add_function_override legt bei Schnittstellen-Funktionen keinen an, der DSL kann keinen anlegen):
    # add_baum.mjs speicher schreibt sie ganz neu und baut ESRPGs Inhalt nach – ändert ESRPG dort etwas, muss es in add_baum.mjs nachgezogen werden
    base = unreal.load_asset(BASE)
    for f in ("GetFormattedVariables_BPI", "LoadData_BPI"):
        if f not in unreal.BlueprintEditorLibrary.list_graph_names(base):
            unreal.BlueprintEditorLibrary.add_function_override(base, f)
            print(TAG, f"{f}-Override angelegt")
    unreal.BlueprintEditorLibrary.compile_blueprint(base)
    print(TAG, "speicher_basis: Graphen", list(unreal.BlueprintEditorLibrary.list_graph_names(base)))


# ---- Task 6 Fix 2: liegender Stamm ohne Äste (S7even 16.10.: kahle Äste dürfen nicht am liegenden Stamm bleiben)
# Bei Eiche (MAE) und Buche (PivotPainter) deckt das Material „Trunk“ nur den Stammfuß (bis ~2,5 m), oberer Stamm und Äste teilen sich
# „Bark“ bzw. „Tileable“; bei Kiefer/Tanne (Brushify) hängen die Äste an der Rinde. Diese Bäume zeigen beim Aufschlag statt des Modells
# einen astlosen Stamm aus mehreren Stücken eines Stamm-Modells (StammLog). Fichte (PN): Äste auf eigenem Platz -> kein Tausch.
MAE_LOGS = "/Game/Vendor/MAEOakForest/Meshes/Environments/Logs/"
# S7even 17.10. nach dem Vergleichsbild (beech-log-vergleich.png): Buche = glatter Kirschstamm (Nr. 4), Kiefer/Tanne = Eichen-Stamm (Nr. 2);
# MossyLog (Wurzelteller, Zweige) und FallenFir/PineTree (ganze umgestürzte Bäume mit Gabeln) waren als Kette unbrauchbar
LOGS = {"BP_AshTree_Oak": MAE_LOGS + "SM_Oak_Log_d",
        "BP_AshTree_Ash": "/Game/Vendor/BlackCherryBrokenTrunks01/2_Low/Static_Meshes/SM_BlackCherryBrokenTrunk01_LOW",
        "BP_AshTree_Beech": "/Game/Vendor/BlackCherryBrokenTrunks01/2_Low/Static_Meshes/SM_BlackCherryBrokenTrunk01_LOW",
        "BP_AshTree_Fir": MAE_LOGS + "SM_Oak_Log_d", "BP_AshTree_Pine": MAE_LOGS + "SM_Oak_Log_d"}
LOG_UEBERLAPP = 0.04     # Stücke greifen je Ende 4 % ineinander (keine Fuge)
LOG_VERJUENGUNG = 0.35   # Spitze 35 % dünner als der Stammfuß (Fuß = StammRadius = Kapsel)
LOG_STRECK_MAX = 1.15    # ein Stück höchstens 15 % länger als das Stamm-Modell, sonst ein Stück mehr (Review Fix-Runde 2: Tanne 1,5-fach)
_LOG_QUER = {}           # Querschnitt je Stamm-Modell nur einmal rechnen


def log_drehung(achse, roll):
    # Drehung, die die Längsachse des Stamm-Modells (0 = X, 1 = Y) auf lokal +Z legt, vorher um die eigene Achse gerollt (Abwechslung)
    eigen = unreal.Rotator(roll=roll) if achse == 0 else unreal.Rotator(pitch=roll)
    ziel = unreal.Vector(0.0, 0.0, 1.0)
    for kipp in (unreal.Rotator(pitch=90.0), unreal.Rotator(pitch=-90.0), unreal.Rotator(roll=90.0), unreal.Rotator(roll=-90.0)):
        r = unreal.MathLibrary.compose_rotators(eigen, kipp)
        v = unreal.MathLibrary.greater_greater_vector_rotator(unreal.Vector(1.0, 0.0, 0.0) if achse == 0 else unreal.Vector(0.0, 1.0, 0.0), r)
        if (v - ziel).length() < 0.01:
            return r
    raise RuntimeError(f"{TAG}: keine Drehung für Achse {achse}")


def log_querschnitt(log, achse, wert):
    # Querschnitt des Stamm-Modells in der Ebene achse = wert (Mitte der Länge): Schnittpunkte aller Dreieckskanten, Mitte = Median der
    # beiden anderen Koordinaten, Halbmesser = Median-Abstand (Wurzelteller/Aststummel an den Enden zählen so nicht, Lehre Kontrollbild 17.10.:
    # mit der Boxgröße war die Buche nur ein Strich) -> ({Achse: Mitte}, Halbmesser)
    andere = [i for i in range(3) if i != achse]
    pts = []
    for sec in range(log.get_num_sections(0)):
        r = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(log, 0, sec)
        vs, tr = [(v.x, v.y, v.z) for v in r[0]], r[1]
        for i in range(0, len(tr) - 2, 3):
            ecken = (vs[tr[i]], vs[tr[i + 1]], vs[tr[i + 2]])
            for a, b in ((ecken[0], ecken[1]), (ecken[1], ecken[2]), (ecken[2], ecken[0])):
                if (a[achse] - wert) * (b[achse] - wert) < 0:
                    f = (wert - a[achse]) / (b[achse] - a[achse])
                    pts.append(tuple(a[j] + f * (b[j] - a[j]) for j in andere))
    if not pts:
        raise RuntimeError(f"{TAG}: {log.get_name()} ohne Querschnitt")
    m = [sorted(p[j] for p in pts)[len(pts) // 2] for j in range(2)]
    d = sorted(((p[0] - m[0]) ** 2 + (p[1] - m[1]) ** 2) ** 0.5 for p in pts)
    return {andere[0]: m[0], andere[1]: m[1]}, d[len(d) // 2]


def liegend_teile(log, unten, oben, mx, my, rad):
    # Stück-Lagen im Rahmen des Bauteils Stamm (= Baum-Rahmen vor dem Kippen): von Kerbenhöhe bis zur Spitze entlang lokal Z durch die
    # Stammmitte (genau wie die Kapsel StammKollision), Stücke ≈ Modelllänge (kaum gestreckt), Dicke am Fuß = 2 × StammRadius
    b = log.get_bounding_box()
    ext = [b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z]
    achse = 0 if ext[0] >= ext[1] else 1
    la = ext[achse]
    mitte_l = ((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2)[achse]
    if log.get_path_name() not in _LOG_QUER:
        _LOG_QUER[log.get_path_name()] = log_querschnitt(log, achse, mitte_l)
    quer_mitte, r_log = _LOG_QUER[log.get_path_name()]
    laenge = oben - unten
    n = max(1, round(laenge / la))
    if laenge / (n * la) > LOG_STRECK_MAX:
        n += 1
    schritt = laenge / n
    zen = [0.0, 0.0, 0.0]
    zen[achse] = mitte_l
    for j, v in quer_mitte.items():
        zen[j] = v
    out = []
    for k in range(n):
        s_l, s_q = schritt * (1.0 + 2.0 * LOG_UEBERLAPP) / la, rad * (1.0 - LOG_VERJUENGUNG * (k + 0.5) / n) / r_log
        sk = [s_q, s_q, s_q]
        sk[achse] = s_l
        rot = log_drehung(achse, k * 137.0)
        c = unreal.MathLibrary.greater_greater_vector_rotator(unreal.Vector(zen[0] * sk[0], zen[1] * sk[1], zen[2] * sk[2]), rot)
        ort = unreal.Vector(mx, my, unten + (k + 0.5) * schritt) - c
        out.append(unreal.Transform(location=ort, rotation=rot, scale=unreal.Vector(*sk)))
    return out


def teil_liegend_basis():
    # Bauteil „StammLog“ (InstancedStaticMeshComponent, Kind von Stamm, ohne Kollision, unsichtbar) an BP_AshTree_Base; Vorlage an der
    # Basis und jedem Baum-BP einzeln (Lehre 07.10.): unsichtbar, ohne Kollision, beweglich, Wind-Grenze wie das Bauteil StaticMesh
    # (setup_foliage_resources.py WIND_BIS_CM; dessen Teil wind setzt StammLog seitdem mit)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    base = unreal.load_asset(BASE)
    teile = bp_bauteile(base)
    if "StammLog" not in teile:
        h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=teile["Stamm"][0], new_class=unreal.InstancedStaticMeshComponent, blueprint_context=base))
        sds.rename_subobject(h, unreal.Text("StammLog"))
        print(TAG, "Bauteil StammLog angelegt", fehler)
    unreal.BlueprintEditorLibrary.compile_blueprint(base)
    out = []
    for p in [BASE] + ash_baeume():
        bp = unreal.load_asset(p)
        t = bp_bauteile(bp)
        vorlage = lambda n: unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(t[n][1], bp)
        lv, wind = vorlage("StammLog"), vorlage("StaticMesh").get_editor_property("world_position_offset_disable_distance")
        lv.modify()
        lv.set_editor_property("visible", False)
        lv.set_collision_profile_name("NoCollision")   # nur Vorsicht: hielt in der Prüfung nicht, AshStammLiegend schaltet zur Laufzeit ab
        lv.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        lv.set_editor_property("world_position_offset_disable_distance", wind)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        out.append((p.split("/")[-1], wind))
    print(TAG, "liegend_basis: Bauteile", sorted(bp_bauteile(base)), "Wind-Grenze StammLog", out)


def teil_speichern():
    pakete = [BASE] + ash_baeume() + sorted(set(test_klassen().values()) - set(ash_baeume())) + [a.split(".")[0] for a in eal.list_assets(BAUM, recursive=True)]
    out = []
    for p in pakete:
        a = unreal.load_asset(p)
        a.modify()
        out.append((p.split("/")[-1], eal.save_loaded_asset(a, only_if_is_dirty=False)))
    print(TAG, "speichern:", out)
    if not all(ok for _, ok in out):
        raise RuntimeError(f"{TAG}: nicht alles gespeichert")


if pie():
    raise RuntimeError(f"{TAG}: Play läuft")
if PART == "lesen":
    teil_lesen()
elif PART in ("kerbe_material", "basis", "werte", "speichern", "fall_assets", "fall_basis", "zerlegen_basis", "nachwachsen_basis", "speicher_basis", "liegend_basis"):
    globals()[f"teil_{PART}"]()
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART}")
