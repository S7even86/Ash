# Tal-Foliage erntbar (03.10.2026 nachts), Teil 2: Umstellen. Assets aus Tools/setup_valley_foliage.py.
# Für jeden MGE-Deko-Typ (große Fichten 01–03, MattedPratia_00): alle Positionen (Welt-Transform je Instanz) merken,
# die Deko-Instanzen entfernen (InstancedFoliageActor.remove_all_instances) und an denselben Stellen den erntbaren
# Foliage-Typ setzen (add_instances – landet im Foliage-Speicher der jeweiligen 32-m-Zelle).
# Sicherung: gespeichert wird nur, wenn danach keine Deko-Instanz dieser Modelle übrig ist und die Zahl der erntbaren genau
# um die gemerkte Zahl gestiegen ist – sonst bleibt alles ungespeichert (Karte ohne Speichern neu laden).
# Mehrfach ausführbar (zweiter Lauf findet nichts mehr). Danach: Tools/check_valley_foliage.py.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/convert_valley_foliage.py --timeout 1800   (Editor offen, kein Play)
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
R = "/Game/Ash/Items/Resources/"
SP = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Meshes/full/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-VFOLCONV: Play läuft – erst beenden")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"ASH-VFOLCONV: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
w = ues.get_editor_world()
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
    raise RuntimeError("ASH-VFOLCONV: Karte hat schon ungespeicherte Änderungen – erst klären")
# Modell, Quell-Typ (MGE), Ziel-Typ (erntbar)
PLAN = [("spruce_full_01", SP + "high/F_Spruce_Full_01", R + "FT_AshTree_SpruceValley_01"),
        ("spruce_full_02", SP + "high/F_Spruce_Full_02", R + "FT_AshTree_SpruceValley_02"),
        ("spruce_full_03", SP + "low/spruce_full_03_low_FoliageType", R + "FT_AshTree_SpruceValley_03"),
        ("SM_MattedPratia_00", "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Plants/MattedPratia/F_MattedPratia_00",
         R + "FT_AshCollectable_MossValley")]


def scan():
    """Deko-Transforms je Modell und Zahl der erntbaren Instanzen je (Bauteil-Klasse, Modell)."""
    deco, harv = {}, {}
    for ifa in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
        for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            n = m.get_name() if m else ""
            if c.get_class().get_name() == "FoliageInstancedStaticMeshComponent":
                if any(n == p[0] for p in PLAN):
                    deco.setdefault(n, []).extend(c.get_instance_transform(i, True) for i in range(c.get_instance_count()))
            else:
                harv[(c.get_class().get_name(), n)] = harv.get((c.get_class().get_name(), n), 0) + c.get_instance_count()
    return deco, harv


deco, harv0 = scan()
print("ASH-VFOLCONV vorher Deko:", {k: len(v) for k, v in deco.items()})
targets = {}
with unreal.ScopedSlowTask(len(PLAN), "Tal-Foliage erntbar machen") as task:
    for mesh, src, dst in PLAN:
        task.enter_progress_frame(1, mesh)
        ts = deco.get(mesh, [])
        if not ts:
            print("ASH-VFOLCONV", mesh, "nichts zu tun")
            continue
        src_ft, dst_ft = unreal.load_asset(src), unreal.load_asset(dst)
        unreal.InstancedFoliageActor.remove_all_instances(w, src_ft)
        unreal.InstancedFoliageActor.add_instances(w, dst_ft, ts)
        targets[mesh] = (dst_ft.get_editor_property("component_class").get_name(), len(ts))
        print("ASH-VFOLCONV", mesh, len(ts), "umgestellt auf", dst.split("/")[-1])

deco2, harv1 = scan()
problems = []
for mesh, (ic, n) in targets.items():
    left = len(deco2.get(mesh, []))
    grown = harv1.get((ic, mesh), 0) - harv0.get((ic, mesh), 0)
    print(f"ASH-VFOLCONV {mesh}: Deko übrig {left}, erntbar +{grown} (erwartet +{n})")
    if left or grown != n:
        problems.append(mesh)
if problems:
    print("ASH-VFOLCONV ABBRUCH – nicht gespeichert, Probleme bei", problems, "– Karte ohne Speichern neu laden")
else:
    dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    print("ASH-VFOLCONV speichere", len(dirty), "Karten-Pakete …")
    print("ASH-VFOLCONV gespeichert:", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
