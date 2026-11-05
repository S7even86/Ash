"""M0 Testkarten-Aufgabe t4: Tester-Karte L_AshWorld aufräumen. Im Editor H:/ASH, L_AshWorld offen, kein Play.
Raus: Testplätze (Ordner AshTests/*), Giftzonen, Sicherheitszone, moderne Teile (Klassen und Modelle wie testkarte_modern.csv),
Item-Spawner, die einen Gegenstand ohne Sinn auswerfen (UMPS ohne Bleibe-Liste oder Ash nicht „ok“, sinn_pruefung.csv).
Rein: vier Startpunkte nebeneinander am Händler-Lager (alte Startpunkte raus). Speichert die Karte.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/m0_testerkarte.py [--probe]" --timeout 300"""
import csv, re, sys, collections, unreal
TAG = "ASH-M0WELT"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshWorld"), world.get_path_name()
PROBE = "--probe" in sys.argv
KLASSEN = {"BP_ToxicZone_C", "BP_Safezone_C", "BP_CarSpawner_C", "BP_Environmental_Barrel_C", "BP_Environmental_Barrel_02_C",
           "BP_Environmental_RoadSign_01_C", "BP_Environmental_RoadSign_02_C", "BP_GasSource_C", "BP_LootSpawner_WeaponBox_C",
           "BP_TreasureBase_Searchable_C", "BP_Treasure_HoodRuin_02_C", "BP_Treasure_TrunkRuin_02_C", "BP_Turret_C"}
MODELLE = {"SM_CarRuin_02", "SM_Dumpster", "SM_ElectricColumn", "SM_ElectricColumn_02", "SM_FuelTank", "SM_MilitaryTent",
           "SM_MilitaryTent_02", "SM_OilBarrel", "SM_PlasticBottle", "SM_RoadBlock", "SM_TireStack", "SM_TrashCan_01", "SM_WireFence"}
BLEIBT = {"Workbench", "Campfire", "Bed", "StorageChest", "LargeStorageChest", "Cupboard", "Axe", "Nails", "MetalScrap"}
sinn = {r["id"]: r["urteil"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/sinn_pruefung.csv", encoding="utf-8-sig"))}
def gut(i):
    if not i.startswith("Ash_"): return i in BLEIBT
    u = sinn.get(i, "")
    return u == "ok" or u.startswith("prüfen")
ID = re.compile(r'ID(?:_\d+_[0-9A-F]+)?="([A-Za-z0-9_]+)"')
raus = collections.Counter(); weg = []
for a in eas.get_all_level_actors():
    k = a.get_class().get_name(); grund = None
    if str(a.get_folder_path()).startswith("AshTests"): grund = "Testplatz"
    elif k in KLASSEN: grund = k
    elif k == "StaticMeshActor":
        m = a.static_mesh_component.static_mesh
        if m and m.get_name() in MODELLE: grund = m.get_name()
    elif k == "BP_ItemSpawner_C":
        # „Override Item“ (S_InventoryItem) gewinnt vor „Spawner Data“ (Tabelle, schon bereinigt)
        ids = set(ID.findall(a.get_editor_property("Override Item").export_text())) - {"None", ""}
        b = [i for i in ids if not gut(i)]
        if b: grund = "Spawner " + ",".join(sorted(b))
    elif k == "PlayerStart": grund = "alter Startpunkt"
    if grund: raus[grund.split(" ")[0] if grund.startswith("Spawner") else grund] += 1; weg.append((a, grund))
print(TAG, "raus", len(weg), dict(raus))
print(TAG, "Spawner:", sorted({g for _, g in weg if g.startswith("Spawner")})[:80])
if not PROBE:
    joe = next(a for a in eas.get_all_level_actors() if a.get_class().get_name() == "BP_NPC_Joe_C").get_actor_location()
    for a, _ in weg: eas.destroy_actor(a)
    # vier Startpunkte nebeneinander, 6 m vor dem Händler; Höhe über die Landschaft
    for i in range(4):
        x, y = joe.x - 600, joe.y - 300 + 200 * i
        hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, joe.z + 3000), unreal.Vector(x, y, joe.z - 3000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        z = next((h.to_tuple()[4].z for h in hits if "Landscape" in h.to_tuple()[9].get_class().get_name()), joe.z)
        p = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, z + 100), unreal.Rotator(0, 0, 0))
        p.set_actor_label(f"AshWorld_Start_{i + 1}"); p.set_folder_path("AshWorld/Start")
    print(TAG, "gespeichert", les.save_current_level())
