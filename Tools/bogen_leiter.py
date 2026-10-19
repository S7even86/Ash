# Bogen-Leiter (S7even 19.10. abends): „Der Langbogen kann komplett gelöscht werden. Tier 0 Wooden Bow, Tier 1 Hunterbow = Hartholzbogen,
# Legend-Bogen nur mit speziellen Materialien, Tier 3.“ Quelldateien/Skripte sind schon bereinigt (ash_boegen.csv, ash_items_slice.csv …);
# dieses Skript macht die Editor-Seite. Aufruf (Ash offen, kein Play): ue_remote.py "G:/Game/Tools/bogen_leiter.py <teil>" --timeout 300
#   langbogen  Zeilen aus DT_Items/DT_Blueprints/DT_UsableItems/DT_LootLists, Sockel AshGrip_Bow_Long + AshHalter_Ruecken_Bow_Long am Körper,
#              AC_AshHolster (Lage Bow_Long, Art BP_AshLongbow_C), Langbogen-Akteure auf L_AshTests, danach Ordner Longbow + 3 Symbole löschen.
#              Danach: bogen_setup.py werte (Listen 4 -> 3) und export_tables.py.
#   hartholz   Anzeigename „Jagdbogen“ -> „Hartholzbogen“ (+ Beschreibung) in DT_Items und DT_Blueprints (Zeilen-/Asset-/Sockel-Namen
#              bleiben englisch Hunter – S7even 18.10.: Sockel nur englisch).
import csv
import io
import re
import sys
import unreal

TAG = "ASH-BOGENLEITER"
PART = sys.argv[1] if len(sys.argv) > 1 else "langbogen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
LIB = unreal.DataTableFunctionLibrary
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables"
BODY = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
HOLSTER = "/Game/Ash/Systems/Combat/AC_AshHolster"
ZEILEN = {   # Tabelle -> Zeilen, die weg sollen
    "DT_Items": ("Ash_Bow_Long", "Ash_Bow_Long_Gut", "Ash_Bow_Long_Meister", "Ash_Plan_Ash_Recipe_Longbow_Meister"),
    "DT_Blueprints": ("Ash_Recipe_Longbow", "Ash_Recipe_Longbow_Gut", "Ash_Recipe_Longbow_Meister", "Ash_Recipe_Longbow_Pflanzenschnur"),
    "DT_UsableItems": ("Ash_U_Ash_Bow_Long", "Ash_U_Ash_Bow_Long_Gut", "Ash_U_Ash_Bow_Long_Meister"),
}
BEUTE = {"Ash_Debug_Steinwerkzeug": "Ash_Bow_Long", "Ash_Debug_Plaene": "Ash_Plan_Ash_Recipe_Longbow_Meister"}   # Liste -> Eintrag raus
LOESCHEN = ["/Game/Ash/Items/Longbow/BP_AshLongbow", "/Game/Ash/Items/Longbow/SK_AshBow_Long", "/Game/Ash/Items/Longbow/SM_AshLongbow",
            "/Game/Ash/UI/Icons/T_AshIcon_Ash_Bow_Long", "/Game/Ash/UI/Icons/T_AshIcon_Ash_Bow_Long_Gut", "/Game/Ash/UI/Icons/T_AshIcon_Ash_Bow_Long_Meister"]


def tabelle_rows(dt):
    return list(csv.reader(io.StringIO(LIB.export_data_table_to_csv_string(dt))))


def tabelle_schreiben(dt, rows):
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    ok = LIB.fill_data_table_from_csv_string(dt, out.getvalue())
    dt.modify()
    return ok and eal.save_loaded_asset(dt, only_if_is_dirty=False)


if PART == "langbogen":
    # 1. Tabellenzeilen
    for name, zeilen in ZEILEN.items():
        dt = unreal.load_asset(f"{DT}/{name}")
        vorher = [str(n) for n in LIB.get_data_table_row_names(dt)]
        weg = [z for z in zeilen if z in vorher]
        for z in weg:
            LIB.remove_data_table_row(dt, z)
        dt.modify()
        rest = [z for z in zeilen if z in [str(n) for n in LIB.get_data_table_row_names(dt)]]
        print(TAG, name, "raus", weg, "noch da", rest, "gespeichert", eal.save_loaded_asset(dt, only_if_is_dirty=False))
    # 2. Beute-Listen: Eintrag aus der Struktur-Liste streichen
    dt = unreal.load_asset(f"{DT}/DT_LootLists")
    rows = tabelle_rows(dt)
    li = rows[0].index("LootItems")
    getan = []
    for r in rows[1:]:
        if r[0] in BEUTE:
            # Einträge einzeln greifen (ItemHandle hat eigene Klammern; strip("()") zerstörte die Struktur -> Liste leer, 19.10. aus HEAD-Export repariert)
            el = re.findall(r'\(ItemHandle=\([^()]*\),[^()]*\)', r[li])
            assert "(" + ",".join(el) + ")" == r[li], (r[0], "Beute-Zerlegung passt nicht")
            teile = [t for t in el if f'RowName="{BEUTE[r[0]]}"' not in t]
            r[li] = "(" + ",".join(teile) + ")"
            getan.append((r[0], len(el), len(teile)))
    print(TAG, "DT_LootLists", getan, "gespeichert", tabelle_schreiben(dt, rows))
    # 3. Sockel am Körper
    skm = unreal.load_asset(BODY)
    weg = []
    for n in ("AshGrip_Bow_Long", "AshHalter_Ruecken_Bow_Long"):
        so = skm.find_socket(n)
        if so:
            skm.remove_socket(n)   # nimmt den Namen, nicht den Sockel
            weg.append(n)
    skm.modify()
    print(TAG, "Körper-Sockel raus", weg, "noch da", [n for n in ("AshGrip_Bow_Long", "AshHalter_Ruecken_Bow_Long") if skm.find_socket(n)],
          "gespeichert", eal.save_loaded_asset(skm, only_if_is_dirty=False))
    # 4. Halterung: Lage-Listen (parallel) und Art-Listen
    hb = unreal.load_asset(HOLSTER)
    cdo = unreal.get_default_object(hb.generated_class())
    ln = [str(n) for n in cdo.get_editor_property("LageName")]
    if "Bow_Long" in ln:
        i = ln.index("Bow_Long")
        for k in ("LageMesh", "LageName", "LageXF", "LageXFR"):
            v = list(cdo.get_editor_property(k))
            del v[i]
            cdo.set_editor_property(k, v)
    an = [str(n) for n in cdo.get_editor_property("ArtNamen")]
    if "BP_AshLongbow_C" in an:
        i = an.index("BP_AshLongbow_C")
        for k in ("ArtNamen", "ArtWerte"):
            v = list(cdo.get_editor_property(k))
            del v[i]
            cdo.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    hb.modify()
    print(TAG, "Halterung Lage", len(cdo.get_editor_property("LageName")), [str(n) for n in cdo.get_editor_property("LageName") if "Bow" in str(n)],
          "Art", len(cdo.get_editor_property("ArtNamen")), "gespeichert", eal.save_loaded_asset(hb, only_if_is_dirty=False))
    # 5. Testgelände: Langbogen-Akteure (Waffen-Tisch, Schießstand)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    welt = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()
    weg = []
    for a in eas.get_all_level_actors():
        try:
            h = a.get_editor_property("ItemHandle")
        except Exception:
            continue
        if str(h.row_name) in ZEILEN["DT_Items"]:
            weg.append(a.get_actor_label())
            eas.destroy_actor(a)
    print(TAG, "Karte", welt, "Akteure raus", weg, "gespeichert", les.save_current_level() if weg else "nichts")
    # 6. Dateien löschen (Verweise sind jetzt weg)
    for p in LOESCHEN:
        refs = sorted(eal.find_package_referencers_for_asset(p, load_assets_to_confirm=False))
        ok = eal.delete_asset(p) if eal.does_asset_exist(p) else "fehlt"
        print(TAG, "gelöscht", p, ok, "Verweise vorher", refs)
    if eal.does_directory_exist("/Game/Ash/Items/Longbow"):
        print(TAG, "Ordner Longbow", eal.delete_directory("/Game/Ash/Items/Longbow"))
    print(TAG, "langbogen FERTIG")

if PART == "hartholz":
    NEU_NAME = {"Jagdbogen": "Hartholzbogen", "Jagdbogen (gut)": "Hartholzbogen (gut)", "Jagdbogen (meisterhaft)": "Hartholzbogen (meisterhaft)",
                "Bauplan: Jagdbogen (meisterhaft)": "Bauplan: Hartholzbogen (meisterhaft)"}
    ALT_DESC = "Kurzer Holzbogen mit Sehnenwicklung. Handlich und treffsicher."
    NEU_DESC = "Bogen aus zähem Hartholz mit Sehnenwicklung. Spannt sich straffer und trifft härter als der Holzbogen."
    for name in ("DT_Items", "DT_Blueprints"):
        dt = unreal.load_asset(f"{DT}/{name}")
        rows = tabelle_rows(dt)
        getan = []
        for r in rows[1:]:
            if "Hunter" not in r[0]:
                continue
            alt = list(r)
            for j, feld in enumerate(r):
                if "NSLOCTEXT" not in feld:
                    continue
                for a, b in NEU_NAME.items():
                    feld = feld.replace(f'"{a}"', f'"{b}"')
                feld = feld.replace(ALT_DESC, NEU_DESC)
                r[j] = feld
            if r != alt:
                getan.append(r[0])
        print(TAG, name, "umbenannt", getan, "gespeichert", tabelle_schreiben(dt, rows))
    print(TAG, "hartholz FERTIG")

if PART == "legend_dick":
    # S7even 19.10. abends: „den Legend-Bogen dicker machen“ (nach 1,25 in der Nacht jetzt Faktor aus Blender: bogen_dicker.py Legend.fbx -> Legend_dick15.fbx 1,5).
    # Festes Modell SM_AshLegendBow aus Ash/Saved/BogenRig/SM_AshLegendBow.fbx (Kopie von Legend_dick<F>.fbx) ersetzen, Materialien behalten;
    # danach: bogen_setup.py bogen_import neu Legend (Skelett-Bogen aus SK_Legend.fbx = Kopie von SK_Legend_dick<F>.fbx), bogen_griff.py sehne,
    # check_bogen.py sehne_alle -> bogen_griff.py zugweg Legend=<cm>.
    import shutil
    RIG = "G:/Game/Ash/Saved/BogenRig"
    faktor = next((a for a in sys.argv[2:] if a.replace(".", "").isdigit()), "15")   # Dateiendung, z. B. 15 = Legend_dick15.fbx
    SM = "/Game/Ash/Items/LegendBow/SM_AshLegendBow"
    sm = unreal.load_asset(SM)
    alt_mats = [(str(m.get_editor_property("material_slot_name")), m.get_editor_property("material_interface")) for m in sm.get_editor_property("static_materials")]
    _b = sm.get_bounding_box(); alt_mass = [round(x, 1) for x in (_b.max - _b.min).to_tuple()]
    shutil.copyfile(f"{RIG}/Legend_dick{faktor}.fbx", f"{RIG}/SM_AshLegendBow.fbx")
    shutil.copyfile(f"{RIG}/SK_Legend_dick{faktor}.fbx", f"{RIG}/SK_Legend.fbx")
    pipe = unreal.InterchangeGenericAssetsPipeline()
    pipe.get_editor_property("common_meshes_properties").set_editor_property("recompute_tangents", True)
    pipe.get_editor_property("common_meshes_properties").set_editor_property("recompute_normals", True)
    pipe.get_editor_property("mesh_pipeline").set_editor_property("build_nanite", False)
    pipe.get_editor_property("material_pipeline").set_editor_property("import_materials", False)
    pipe.get_editor_property("animation_pipeline").set_editor_property("import_animations", False)
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.replace_existing = True
    params.override_pipelines = [unreal.SoftObjectPath(pipe.get_path_name())]
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    mgr.import_asset("/Game/Ash/Items/LegendBow", unreal.InterchangeManager.create_source_data(f"{RIG}/SM_AshLegendBow.fbx"), params)
    sm = unreal.load_asset(SM)
    mats = list(sm.get_editor_property("static_materials"))
    nach = dict(alt_mats)
    for m in mats:
        slot = str(m.get_editor_property("material_slot_name"))
        m.set_editor_property("material_interface", nach.get(slot) or alt_mats[0][1])
    sm.set_editor_property("static_materials", mats)
    _b = sm.get_bounding_box(); neu_mass = [round(x, 1) for x in (_b.max - _b.min).to_tuple()]
    print(TAG, "legend_dick Faktor", faktor, "Maße", alt_mass, "->", neu_mass, "Slots", [str(m.get_editor_property("material_slot_name")) for m in mats],
          "gespeichert", eal.save_loaded_asset(sm, only_if_is_dirty=False))

if PART == "rezepte":
    # S7even 19.10. abends: Holzbogen von Anfang an aus 1 Weichholz + 1 Pflanzenschnur (vorher ESRPG 6 Weichholz + 12 Leinen);
    # Hartholzbogen Stufe 2, Beruf Holz 2, aus 2 Hartholz + 1 Sehne (Pflanzenschnur-Rezept: 2 Hartholz + 1 Pflanzenschnur).
    # Qualität wie apply_quality.py: gut ×1,5, meisterhaft ×2, aufgerundet. Freischaltung/Listen: build_recipe_info.py -> apply_crafting_lists.py, setup_crafting.py.
    import math
    REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items'"
    BASIS = {"Weapon_Bow": [("Component_Wood", 1), ("Ash_PlantString", 1)],
             "Ash_Recipe_HunterBow": [("Ash_Wood_Oak", 2), ("Ash_Sinew", 1)],
             "Ash_Recipe_HunterBow_Pflanzenschnur": [("Ash_Wood_Oak", 2), ("Ash_PlantString", 1)]}
    ZUTATEN = {}
    for r, z in BASIS.items():
        ZUTATEN[r] = z
        if not r.endswith("_Pflanzenschnur"):
            ZUTATEN[r + "_Gut"] = [(i, math.ceil(n * 1.5)) for i, n in z]
            ZUTATEN[r + "_Meister"] = [(i, n * 2) for i, n in z]
    def req(z):
        return "(" + ",".join(f'(ItemHandle=(DataTable="{REF}",RowName="{i}"),Amount={n},Charges=-1,Durability=-1.000000,Decay=-1.000000)' for i, n in z) + ")"
    dt = unreal.load_asset(f"{DT}/DT_Blueprints")
    rows = tabelle_rows(dt)
    ri = rows[0].index("RequiredItems")
    getan = []
    for r in rows[1:]:
        if r[0] in ZUTATEN:
            r[ri] = req(ZUTATEN[r[0]])
            getan.append((r[0], ZUTATEN[r[0]]))
    fehlt = [k for k in ZUTATEN if k not in [g[0] for g in getan]]
    print(TAG, "rezepte", getan, "fehlt", fehlt, "gespeichert", tabelle_schreiben(dt, rows))

if PART == "zeilen_ein":
    # Einblendzeit beliebiger Zeilen in DT_AshAnimations_Player setzen: bogen_leiter.py zeilen_ein Ash_Bogen_Ess_Ziel_St=0.25 Ash_Bogen_Ess_Ziel_Cr=0.25
    # (19.10. spät: Ziel-Schleife nach dem Nachladen blendete in 0,1 s ein – Bogenhand 1215 cm/s; bogen_setup.py essential_zeilen trägt denselben Wert)
    import re
    wuensche = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:] if "=" in a}
    dt = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
    rows = tabelle_rows(dt)
    getan = []
    for r in rows[1:]:
        if r[0] in wuensche:
            for j, feld in enumerate(r):
                if "BlendInTime=" in feld:
                    alt = re.search(r"BlendInTime=([0-9.]+)", feld).group(1)
                    r[j] = re.sub(r"BlendInTime=[0-9.]+", f"BlendInTime={wuensche[r[0]]:.6f}", feld)
                    getan.append((r[0], alt, wuensche[r[0]]))
    print(TAG, "zeilen_ein", getan, "fehlt", [k for k in wuensche if k not in [g[0] for g in getan]], "gespeichert", tabelle_schreiben(dt, rows))

if PART == "zielaus_ein":
    # S7even 19.10. spät: „kurzer Glitch nach dem Nachladen“ – der Senk-Clip (ZielAus, Aim_Begin rückwärts) blendete in 0,05 s ein; nach dem
    # Zielen ist die Pose fast gleich, nach dem Nachladen (Hand am Köcher/Sehne) sprang die Hand in diesen 0,05 s 31 cm. Einblendzeit 0,25 s.
    import re
    EIN = next((float(a) for a in sys.argv[2:] if a.replace(".", "").isdigit()), 0.25)
    dt = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
    rows = tabelle_rows(dt)
    mi = rows[0].index("MontageToPlay") if "MontageToPlay" in rows[0] else None
    getan = []
    for r in rows[1:]:
        if r[0] in ("Ash_Bogen_Ess_ZielAus_St", "Ash_Bogen_Ess_ZielAus_Cr"):
            for j, feld in enumerate(r):
                if "BlendInTime=" in feld:
                    alt = re.search(r"BlendInTime=([0-9.]+)", feld).group(1)
                    r[j] = re.sub(r"BlendInTime=[0-9.]+", f"BlendInTime={EIN:.6f}", feld)
                    getan.append((r[0], alt, EIN))
    print(TAG, "zielaus_ein", getan, "gespeichert", tabelle_schreiben(dt, rows))
