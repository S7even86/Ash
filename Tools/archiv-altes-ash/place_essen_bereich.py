# Testgelände: Essens-Bereich im Raum Bauen (Westhälfte, von der Südtür aus) von L_AshTests – S7even 27.10.: „alle Items offen auf einem Tisch oder je nach
# Material am passenden Platz“, dazu die Feldpflanzen in allen Wachstumsstufen. Handtest docs/tests/2026-10-27-essen-umzug-handtest.md.
# Muster wie place_test_tisch.py: echte ESRPG-Gegenstände (BP_Item, Physik aus) auf Tischen, in Körben, auf einer Kiste; aufgehoben = weg
# bis zum nächsten Play-Start. Die Pflanzenstufen sind feste Modelle (kein Wachsen, nur zum Vergleichen). Nummern = Lager-Karte Essen.
# Wiederholbar: entfernt vorher alles mit Namen Ash_Test_Essen_*. Speichert NICHT (L_AshTests ist eine Datei für alle Objekte).
# Aufruf: ue_remote.py G:/Game/Tools/place_essen_bereich.py --project Ash   (L_AshTests geladen, kein Play)
import unreal

TAG = "ASH-ESSEN"
P = "Ash_Test_Essen"
ORDNER = "Ash/Test/Essen"
TABLE = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Geometry/Props/Furniture/Tables/S_TableWooden"
KORB = "/Game/Vendor/UltimateFarming/Meshes/SM_GreenHouse_Basket"
KISTE = "/Game/Vendor/UltimateFarming/Meshes/SM_WoodenCrate"
UF = "/Game/Vendor/UltimateFarming/Meshes/"
ITEM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"
FARBE = unreal.Color(r=150, g=230, b=255, a=255)   # wie die übrigen Schilder im Testgelände
SUED = unreal.Rotator(roll=0, pitch=0, yaw=-90)    # lesbar von der Südtür (Raum Ernte, x 3220–3580) aus, Blick nach Norden
# Westhälfte von Bauen (x 2950–4240, y 1320–3880) ist frei; Ostseite belegt Ash_Test_Bau_Rampe, x ab 4250 das Animations-Tor
TISCH_Y, BODEN_Y = 1850.0, 2150.0                  # Tisch-Reihe, dahinter Körbe/Kiste/Sack; vor der Tür (y < 1700) bleibt frei
TISCHE = [   # (Mitte x, Schild, [(Zeile, Lager-Nr.)]); Tisch längs in x
    (3750.0, "Fleisch", [("Usable_RawMeat", 729), ("Usable_CookedMeat", 730), ("Usable_BurnedMeat", 748), ("Usable_SpoiledMeat", 752)]),
    (3450.0, "Fisch", [("Usable_Fish_1", 556), ("Usable_CookedFish_1", 701), ("Usable_Fish_2", 558), ("Usable_CookedFish_2", 754)]),
    (3150.0, "Ei und Mais", [("Usable_Egg", 749), ("Ash_Egg_Cooked", 172), ("Component_Corn", 199)]),
]
LIEGEND = {"Component_Corn"}                       # Maiskolben liegt statt zu stehen
BODEN = [   # (x, Behälter oder None, Zeile, Nr., Schild)
    (4020.0, KORB, "Component_Beet", 217, "Rübe"),
    (3800.0, KORB, "Usable_Pepper", 212, "Paprika"),
    (3580.0, KORB, "Component_Cabbage", 753, "Kohl"),
    (3360.0, KISTE, "Component_Pumpkin", 214, "Kürbis"),
    (3100.0, None, "Component_ShreddedCorn", 759, "Maisschrot"),
]
STUFEN_X = [4020.0, 3730.0, 3440.0, 3150.0]        # Blick nach Norden: Osten ist links -> Stufe 1 links (Osten), „geerntet“ rechts
STUFEN = ["Stufe 1", "Stufe 2", "reif (ernten)", "geerntet"]   # kein Gedankenstrich: fehlt in der Schrift der Schilder
# 27.10. (S7even: „die Pflanzen soll es ja auch in der Wildnis geben“): Spalte „reif“ = echte wilde Sammelpflanze (pflanzen_setup.py),
# E erntet, danach Geerntet-Modell bzw. weg, nach 20 min wieder da. Die übrigen Spalten bleiben feste Modelle zum Vergleichen.
WILD = {"Paprika": "Crop_Pepper", "Rübe": "Crop_Turnip", "Kohl": "Crop_Cabbage", "Kürbis": "Crop_Pumpkin", "Mais": "Crop_Corn"}
RES = "/Game/Ash/Items/Resources/"
FELD = [   # (y, Pflanze, [(Modell, Nr.) je Stufe; None = keine Stufe]); vorn niedrig, hinten der hohe Mais
    (2500.0, "Paprika", [("SM_Pepper_Starter", 446), ("SM_Pepper_A_Flower", 438), ("SM_Pepper_A", 437), ("SM_Pepper_A_Harvested", 439)]),
    (2800.0, "Rübe", [("SM_Turnip_Starter", 524), ("SM_Turnip_C", 523), ("SM_Turnip_A", 521), None]),
    (3100.0, "Kohl", [("SM_Cabbage_Starter", 297), ("SM_Cabbage_C", 296), ("SM_Cabbage_A", 294), None]),
    (3400.0, "Kürbis", [("SM_Pumpkin_A_Harvested", 461), ("SM_Pumpkin_A_Harvested", 461), ("SM_Pumpkin_A", 460), ("SM_Pumpkin_A_Harvested", 461)]),
    (3700.0, "Mais", [("SM_Corn_Starter", 330), ("SM_Corn_C", 328), ("SM_Corn_B", 326), ("SM_Corn_B_Harvested", 327)]),
]

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not unreal.EditorLevelLibrary.get_editor_world().get_name() == "L_AshTests":
    raise RuntimeError(f"{TAG}: L_AshTests ist nicht geladen")
weg = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P + "_")]
for a in weg:
    eas.destroy_actor(a)
cls = unreal.load_asset(ITEM).generated_class()
dt = unreal.load_asset(DT)
n = {"Gegenstand": 0, "Modell": 0, "Schild": 0}


def label(a, name):
    a.set_actor_label(f"{P}_{name}")
    a.set_folder_path(ORDNER)


def schild(name, text, pos, groesse=42.0):
    s = eas.spawn_actor_from_class(unreal.TextRenderActor, pos, SUED)
    t = s.text_render
    t.set_text(text)
    t.set_editor_property("world_size", groesse)
    t.set_editor_property("text_render_color", FARBE)
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    label(s, "Schild_" + name)
    n["Schild"] += 1


def modell(name, pfad, pos, yaw=0.0):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, pos, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.static_mesh_component.set_static_mesh(unreal.load_asset(pfad))
    label(a, name)
    n["Modell"] += 1
    return a


def gegenstand(zeile, nr, pos, unterkante):
    """BP_Item mit Physik aus; Unterkante des Modells (Mesh-Bauteil, nicht Actor-Grenzen) auf die Höhe unterkante"""
    rot = unreal.Rotator(roll=0, pitch=90, yaw=0) if zeile in LIEGEND else SUED
    it = eas.spawn_actor_from_class(cls, pos, rot)
    h = unreal.DataTableRowHandle()
    h.data_table, h.row_name = dt, zeile
    it.set_editor_property("ItemHandle", h)
    it.set_editor_property("Amount", 1)
    it.set_editor_property("SimulatePhysics", False)
    sm = [c for c in it.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh][0]
    o, e, _r = unreal.SystemLibrary.get_component_bounds(sm)
    it.set_actor_location(it.get_actor_location() - unreal.Vector(0, 0, (o.z - e.z) - unterkante), False, False)
    label(it, f"{nr}_{zeile}")
    n["Gegenstand"] += 1
    print(f"{TAG} {nr} {zeile}: {sm.static_mesh.get_name()} {round(2 * e.x)}x{round(2 * e.y)}x{round(2 * e.z)} cm")


VORN = 45.0   # Nummern-Schilder an der Tischkante zur Laufseite (Süden)
schild("Kopf", "ESSEN UND FELD", unreal.Vector(3450, 1700, 300))
platte = unreal.load_asset(TABLE).get_bounding_box().max.z
for x, titel, reihe in TISCHE:
    modell("Tisch_" + titel.replace(" ", ""), TABLE, unreal.Vector(x, TISCH_Y, 0), yaw=90.0)   # Tisch längs in x
    schild("Tisch_" + titel.replace(" ", ""), titel, unreal.Vector(x, TISCH_Y, platte + 110))
    for i, (zeile, nr) in enumerate(reihe):
        xx = x - (i - (len(reihe) - 1) / 2) * 48.0   # links (Osten) beginnen
        gegenstand(zeile, nr, unreal.Vector(xx, TISCH_Y, platte + 30), platte)
        schild(f"Nr_{nr}", str(nr), unreal.Vector(xx, TISCH_Y - VORN, platte + 2), 14.0)
for x, beh, zeile, nr, titel in BODEN:
    boden = 0.0
    if beh:
        modell("Behaelter_" + titel, beh, unreal.Vector(x, BODEN_Y, 0))
        boden = 8.0 if beh == KORB else unreal.load_asset(KISTE).get_bounding_box().max.z   # im Korb, auf der Kiste
    gegenstand(zeile, nr, unreal.Vector(x, BODEN_Y, boden + 30), boden)
    schild("Boden_" + titel, f"{titel} {nr}", unreal.Vector(x, BODEN_Y - 50, 75), 22.0)
for i, s in enumerate(STUFEN):
    schild("Stufe_" + str(i + 1), s, unreal.Vector(STUFEN_X[i], 2330, 30), 24.0)
for y, pflanze, stufen in FELD:
    schild("Feld_" + pflanze, pflanze, unreal.Vector(4215, y, 60), 30.0)   # Name links (östlich) neben der Reihe
    for i, s in enumerate(stufen):
        if s is None:
            schild(f"Feld_{pflanze}_{i + 1}", "verschwindet", unreal.Vector(STUFEN_X[i], y, 30), 20.0)
            continue
        m, nr = s
        mesh = unreal.load_asset(UF + m)
        b = mesh.get_bounding_box()
        yaw = 90.0 if (b.max.y - b.min.y) > (b.max.x - b.min.x) else 0.0   # lange Seite in x, quer zu den Reihen
        if i == 2:
            a = eas.spawn_actor_from_class(unreal.load_asset(f"{RES}BP_AshCollectable_{WILD[pflanze]}").generated_class(),
                                           unreal.Vector(STUFEN_X[i], y, 0), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
            label(a, f"Feld_{pflanze}_{i + 1}_{nr}_Wild")
            n["Modell"] += 1
        else:
            modell(f"Feld_{pflanze}_{i + 1}_{nr}", UF + m, unreal.Vector(STUFEN_X[i], y, 0), yaw)
        schild(f"Feld_{pflanze}_{i + 1}_Nr", str(nr), unreal.Vector(STUFEN_X[i], y - 110, 15), 18.0)
# 28.10. Essen-Umzug C9/C10 (ohne S7even, Vorschlag): Ostseite von Bauen (x 4300–4950, y 1400–2650 frei: südlich vom Animations-Tor,
# westlich der Rampe) – Lagerfeuer, Kiste mit allem zum Kochen und Anbauen (Beute-Zeile Ash_Debug_Essen, apply_loot.py) und drei leere
# Beete. Vorab gepflanzt geht nicht: CropPlot/MaxGrowthTime der Pflanzen und WateredTime der Beete sind nicht je Objekt einstellbar.
# Schnell reif ohne Umbau: Pflanzen wachsen 300 s, Dünger beschleunigt 20-fach (BP_Building_CropPlot_Base FertilizedMultiplier, 180 s lang).
schild("Kopf_Anbau", "KOCHEN UND ANBAU", unreal.Vector(4620, 1420, 300))


def bp_actor(name, pfad, pos):
    a = eas.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class(pfad), pos)
    label(a, name)
    n["Modell"] += 1
    return a


bp_actor("Lagerfeuer", "/Game/Ash/Items/BP_AshCampfire", unreal.Vector(4450, 1580, 0))
schild("Lagerfeuer", "Lagerfeuer", unreal.Vector(4450, 1580, 160), 28.0)
kiste = bp_actor("Kiste", "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1", unreal.Vector(4780, 1580, 0))
kiste.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists"),
                                                                  row_name="Ash_Debug_Essen"))
for c in kiste.get_components_by_class(unreal.ActorComponent):
    if c.get_class().get_name().startswith("BP_ContainerComponent"):
        c.set_editor_property("Slots", 32)   # 23 Sorten, Vorlage hat nur 15 Plätze
schild("Kiste", "Zutaten, Samen, Dünger, Beete", unreal.Vector(4780, 1580, 160), 22.0)
BO = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Farming/"
for g, (bx, by), titel in (("Small", (4800.0, 2000.0), "klein"), ("Medium", (4430.0, 2000.0), "mittel"), ("Large", (4600.0, 2420.0), "groß")):
    bp_actor(f"Beet_{g}", BO + f"BP_Building_CropPlot_{g}", unreal.Vector(bx, by, 0))
    schild(f"Beet_{g}", f"Beet {titel}", unreal.Vector(bx, by - (130 if g == "Large" else 125 if g == "Medium" else 80), 40), 20.0)
schild("Beet_Hilfe", "säen, gießen: reif nach 5 min, mit Dünger in Sekunden", unreal.Vector(4600, 2620, 25), 16.0)
print(f"{TAG} entfernt {len(weg)}, neu {n} – Karte NICHT gespeichert")
