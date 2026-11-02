# Symbol-Tausch (01.11., S7even: „Tausche die ESRPG-Items, welche noch fehlen“): Gegenstände aus aktiven Rezepten und der Sammelwelt,
# die noch ein ESRPG-Symbol zeigen, bekommen ein Symbol aus einem echten Modell. Tote ESRPG-Zeilen bleiben (Abbau, Entscheidung 0009).
# Aufruf (Ash-Editor offen, kein Play):
#   ue_remote.py "G:/Game/Tools/symbole_esrpg.py render [Zeile,Zeile]" --timeout 900   rendert und importiert nach /Game/Ash/UI/Icons
#   ue_remote.py "G:/Game/Tools/symbole_esrpg.py kleidung [Zeile,Zeile]" --timeout 900  Kleidung aus ash_kleidung.csv von vorn neu
#   ue_remote.py "G:/Game/Tools/symbole_esrpg.py tabelle [--dry]"                       trägt alles ein, was ein Symbol hat
import os
import sys

import unreal

TAG = "ASH-SYMBOLE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
FI = "/Game/Vendor/FantasyInterior01/Meshes/"
FB = "/Game/Vendor/FantasyBundle/Meshes/"
ART = "/Game/Vendor/ArtisanToolsPack/Meshes/"
RES = "/Game/Ash/Items/Resources/"
JUG = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Jars/S_WaterJug"
MGE = "/Game/Vendor/MedievalGameEnvironment/Megascans/"
UF = "/Game/Vendor/UltimateFarming/Meshes/"
PILZ = "/Game/Vendor/Mushrooms/Models/"
BEERE = "/Game/Vendor/PN_WildBerries/Meshes/"
BUEHNE = "/Game/Ash/UI/Icons/Buehne/MI_Sym_"
FARBEN = {"Feuerstein": (0.05, 0.05, 0.06), "Kohle": (0.012, 0.012, 0.012), "Sand": (0.30, 0.22, 0.12), "Harz": (0.50, 0.20, 0.01), "Ton": (0.42, 0.24, 0.14),
          "Leder": (0.20, 0.12, 0.07), "Fell": (0.05, 0.035, 0.025), "Faul": (0.05, 0.04, 0.03), "Wolle": (0.16, 0.14, 0.11), "Verband": (0.62, 0.58, 0.50)}
MODELLE = {
    "Component_Wood": RES + "SM_AshHolz_Weich", "Ash_Wood_Oak": RES + "SM_AshHolz_Hart", "Ash_Wood_Ash": RES + "SM_AshHolz_Esche",
    "Ash_Stick": "/Game/Vendor/MAEOakForest/Meshes/Environments/Sticks/SM_Oak_Stick_a", "Component_Plank": "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/WoodPlanks/S_WoodPlank_Single_01",
    "Component_Fiber": "/Game/Vendor/ModularLostRuinKit/Models/Nature/Foliage/SM_Fol_Grass_Hay_Set1", "Ash_Straw": "/Game/Vendor/Windmills/Meshes/SM_HayBale01",
    "Component_Clay": RES + "SM_AshClay", "Component_Flint": ART + "StoneOre_Mesh@Feuerstein", "Component_Coal": MGE + "3D_Assets/CoalA/SM_CoalA@Kohle",
    "Component_Sand": RES + "SM_AshClay_Mound@Sand", "Ash_Resin": RES + "SM_AshClay@Harz",
    "Ash_ClayJug": JUG, "Ash_ClayJug_Raw": JUG + "@Ton", "Component_Jar": "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Jars/S_SpecimenJar", "Component_Glass": "/Game/Vendor/MedievalAlchemist/Meshes/Mesh_Components/SM_Glassware_004",
    "Component_Ancientknowledge": FI + "SM_Scroll_01", "Usable_Scrollofknowledge": FI + "SM_Scroll_02", "Usable_Bookofknowledge": FI + "SM_Book_01",
    "Ash_Linen": FI + "SM_Cloth_03", "Ash_Bandage": FI + "SM_Cloth_03@Verband", "Ash_Wool": FI + "SM_Cloth_03@Wolle", "Ash_Leather": FB + "SM_Fabric01@Leder", "Ash_Fur": FB + "SM_Fabric01@Fell",
    "Ash_Bone": "/Game/Vendor/Dungeon/Meshes/Skeletons/SM_Skull_00",
    "Ash_Herb_Yarrow": MGE + "3D_Plants/WhiteEverlasting/SM_WhiteEverlasting_07", "Ash_Herb_Nettle": "/Game/Vendor/Medieval_Environment/Real_Landscape/Default/Meshes/Plants/SM_Plant_05",
    "Ash_Herb_Moss": MGE + "3D_Assets/IcelandicMossClusters/SM_IcelandicMossClusters_00", "Ash_Herb_Aconite": "/Game/Vendor/PN_MeadowFlowers/Meshes/flowerMesh/flower_02_01",
    "Ash_Berries": BEERE + "Blackberry/Blackberry_08", "Ash_Berries_Blueberry": BEERE + "Blueberry/Blueberry_08", "Ash_Berries_Raspberry": BEERE + "Raspberry/Raspberry_08",
    "Ash_Berries_Spoiled": BEERE + "Blackberry/Blackberry_08@Faul", "Ash_Mushroom_Porcini": PILZ + "SM_Boletus_edulis_1", "Ash_Mushroom_Honey": PILZ + "SM_Armillaria1",
    "Ash_Mushroom_FlyAgaric": PILZ + "SM_Amanitaceae_1", "Ash_Mushroom_Spoiled": PILZ + "SM_Boletus_edulis_1@Faul", "Ash_Flax": UF + "SM_Flax_F", "Ash_Hemp": UF + "SM_Hemp_A",
    "Ash_Build_Trog": MGE + "3D_Assets/OldWoodenTrough/SM_OldWoodenTrough", "Ash_Build_Stall": "/Game/Ash/Systems/Farming/Stall/SM_AshStall_Demo",
}
modus = sys.argv[1] if len(sys.argv) > 1 else ""
if modus == "kleidung":
    import csv
    kleidung = {r["row"]: r["mesh"] + ("@" + r["material"] if r["material"] else "") for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_kleidung.csv", encoding="utf-8-sig", errors="replace"))}
    MODELLE.update(kleidung)
    os.environ["ASH_ICON_YAW"] = "55"
    os.environ["ASH_ICON_MITTIG"] = "1"
elif modus == "render":   # der Editor behält die Umgebung zwischen zwei Aufrufen
    os.environ.pop("ASH_ICON_YAW", None)
    os.environ.pop("ASH_ICON_MITTIG", None)
if modus in ("render", "kleidung"):
    nur = sys.argv[2].split(",") if len(sys.argv) > 2 else list(kleidung if modus == "kleidung" else MODELLE)
    os.environ.pop("ASH_ICON_EINE_SEITE", None)
    os.environ.pop("ASH_FILL", None)
    if all(z.endswith("_Hands") for z in nur):
        os.environ["ASH_ICON_EINE_SEITE"] = "1"
        os.environ["ASH_FILL"] = "0.6"   # die Mitte sitzt bei der halben Bildfläche nicht genau, mit 0.85 wurden Stulpen angeschnitten
    eal, at = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools()
    for name, farbe in FARBEN.items():
        pfad = BUEHNE + name
        if not eal.does_asset_exist(pfad):
            at.create_asset("MI_Sym_" + name, BUEHNE.rsplit("/", 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi = unreal.load_asset(pfad)
        unreal.MaterialEditingLibrary.set_material_instance_parent(mi, unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*farbe, 1.0))
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
    auftraege = []
    for z in nur:
        modell, _, mat = MODELLE[z].partition("@")
        mat = BUEHNE + mat if mat in FARBEN else mat
        auftraege.append(f"{z}={modell}@{mat}" if mat else f"{z}={modell}")
    # auf L_AshTests_V2 deckt der Himmel die Aufnahme: nur das Modell zeichnen, Belichtung und Bühne wie Kapitel 16
    os.environ["ASH_ICON_NUR_MODELL"] = "1"
    os.environ["ASH_EXPOSURE"] = sys.argv[3] if len(sys.argv) > 3 else "12"   # dritte Angabe: Belichtung für dunkle Stücke
    sys.argv = ["render_icons.py", ",".join(auftraege)]
    src = open("G:/Game/Tools/render_icons.py", encoding="utf-8").read()
    src = src.replace("stage = unreal.Vector(0.0, -400000.0, 20000.0)", "stage = unreal.Vector(0.0, 0.0, 30000.0)")
    exec(src)
elif modus == "png":
    # Symbole aus Blender (Tools/blender/make_schnur_symbol.py): nur den Import von render_icons.py verwenden
    namen = sys.argv[2].split(",") if len(sys.argv) > 2 else ("Ash_PlantString", "Ash_Sinew", "Ash_Feather")
    sys.argv = ["render_icons.py", "--keine"]
    os.environ["ASH_ICON_NUR_MODELL"] = "1"
    src = open("G:/Game/Tools/render_icons.py", encoding="utf-8").read()
    exec(src.split("jobs = [(r[")[0] + src[src.index("def import_png"):src.index("done, failed = [], []")])
    for z in namen:
        print(TAG, z, import_png(f"{OUT}/T_AshIcon_{z}.png", f"T_AshIcon_{z}"))
elif modus == "tabelle":
    HERE = "G:/Game/Tools/ash_tables"
    src = open(HERE + "/apply_slice.py", encoding="utf-8").read()
    exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
    import re
    import time
    dry = "--dry" in sys.argv
    ICONS = "/Game/Ash/UI/Icons/T_AshIcon_"
    ref = lambda z: "/Script/Engine.Texture2D'" + ICONS + z + ".T_AshIcon_" + z + "'"
    hat = lambda z: unreal.EditorAssetLibrary.does_asset_exist(ICONS + z)
    items, buildings, bps = Table("DT_Items"), Table("DT_BuildingObjects"), Table("DT_Blueprints")
    geaendert = {"DT_Items": [], "DT_BuildingObjects": [], "DT_Blueprints": []}

    def setze(t, zeile, wert):
        if t.before[zeile]["Icon"] != wert:
            geaendert[t.name].append(zeile)
            if not dry:
                neu = dict(t.rows[zeile]); neu["Icon"] = wert
                t.upsert(zeile, neu)

    fremd = lambda s: "/Game/Ash/UI/Icons/" not in s
    fertig = {z for z in MODELLE if hat(z)} | {z for z, r in items.before.items() if fremd(r["Icon"]) and hat(z)}   # auch fertige Symbole, die nie eingetragen wurden (Schlafrolle, Kleidung)
    for z in sorted(fertig):
        if z in items.before:
            setze(items, z, ref(z))
    # Rezepte zeigen das Symbol ihres ersten Ergebnisses; Bauzeilen das Symbol ihres Gegenstands (gleiche Zeile oder Ash_Build_<Name>)
    jetzt = {z: (ref(z) if z in fertig else r["Icon"]) for z, r in items.before.items()}
    for name, r in bps.before.items():
        res = re.findall(r'RowName="([^"]+)"', r["ResultItems"])
        if res and res[0] in jetzt and fremd(r["Icon"]) and not fremd(jetzt[res[0]]):
            setze(bps, name, jetzt[res[0]])
    for name, r in buildings.before.items():
        if name.startswith("-") or not fremd(r["Icon"]):
            continue
        q = jetzt.get(name) or jetzt.get("Ash_Build_" + name.replace("Ash_", "").replace("Building_", ""))
        if q and not fremd(q):
            setze(buildings, name, q)
    print(f"{TAG} {[(k, len(v)) for k, v in geaendert.items()]}")
    print(f"{TAG} {geaendert}")
    if dry:
        raise SystemExit(0)
    stempel = time.strftime("%Y%m%d_%H%M%S")
    for t in (items, buildings, bps):
        if geaendert[t.name]:
            with open(f"{HERE}/backup/{t.name}_Icons_{stempel}.csv", "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=t.header, lineterminator="\n")
                w.writeheader()
                w.writerows([t.before[k] for k in geaendert[t.name]])
            t.commit()
    print(f"{TAG} eingetragen – danach Tools/export_tables.py")
else:
    raise SystemExit(f"{TAG}: render oder tabelle")
