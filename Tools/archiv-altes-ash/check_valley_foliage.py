# Prüfung Tal-Foliage erntbar (03.10.2026 nachts, Tools/setup_valley_foliage.py + Tools/convert_valley_foliage.py).
# Aufruf: Tools/run_check.sh Tools/check_valley_foliage.py ASH-VFOLCHECK   (Editor offen, kein Play)
# 1. Ohne Play (Tal geladen): keine großen Fichten (spruce_full_01–03) und keine MattedPratia_00 mehr als Deko-Foliage;
#    mindestens so viele wie vorher gezählt (02.10./03.10.: 1784 / 1506 / 1335 Fichten, 658 Pratia) jetzt an den
#    erntbaren Bauteilen; Ernte-Fichten 02/03 tragen ihr eigenes Modell.
# 2. Play (2 Fenster): je Fichten-Variante eine geladene Instanz anfassen (SpawnTree wie ein Axthieb) → Ernte-Fichte mit
#    demselben Modell steht da; ein „Moos“ anfassen (Interact) → Sammel-Actor. Nach 60 s kehren sie von selbst zurück
#    (prüft check_foliage_resources.py). Speichert nichts.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_MGE"   # prüft die Foliage der alten MGE-Karte (seit 04.10. Archiv; neues Tal: FT_AshTree_* aus plant_valley_forests.py)
TAG = "ASH-VFOLCHECK"
R = "/Game/Ash/Items/Resources/"
SP = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Meshes/full/high/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
st = {"t": 0.0, "step": 0, "errs": []}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


_cls = {}


def cls(name):
    # vor Play auflösen und merken: EditorAssetLibrary antwortet während Play nicht (does_asset_exist → False)
    if name not in _cls:
        _cls[name] = unreal.load_asset(R + name).generated_class() if eal.does_asset_exist(R + name) else None
    return _cls[name]


# Variante, Modell, Tausch-Teil, Ernte-Blueprint, Mindestzahl
VARIANTS = [("Fichte 01", "spruce_full_01", "BP_AshInstanced_Spruce", "BP_AshTree_Spruce", 1784),
            ("Fichte 02", "spruce_full_02", "BP_AshInstanced_Spruce_02", "BP_AshTree_Spruce_02", 1506),
            ("Fichte 03", "spruce_full_03", "BP_AshInstanced_Spruce_03", "BP_AshTree_Spruce_03", 1335),
            ("Moos", "SM_MattedPratia_00", "BP_AshInstanced_Moss", "BP_AshCollectable_Herb_Moss", 658)]


def count(w):
    deco, harvestable = {}, {}
    for ifa in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
        for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            n = m.get_name() if m else ""
            cn = c.get_class().get_name()
            if cn == "FoliageInstancedStaticMeshComponent":
                deco[n] = deco.get(n, 0) + c.get_instance_count()
            else:
                harvestable[(cn, n)] = harvestable.get((cn, n), 0) + c.get_instance_count()
    return deco, harvestable


w0 = ues.get_editor_world()
deco, harvestable = count(w0)
for name, mesh, ic, harvest, minimum in VARIANTS:
    left = deco.get(mesh, 0)
    got = harvestable.get((f"{ic}_C", mesh), 0)
    print(f"{TAG} {name}: Deko {left}, erntbar {got} (mindestens {minimum})")
    if left:
        err(f"{name}: noch {left} als Deko-Foliage")
    if got < minimum:
        err(f"{name}: nur {got} erntbar, erwartet mindestens {minimum}")
    h = cls(harvest)
    if h is None or cls(ic) is None:
        err(f"{name}: {harvest} oder {ic} fehlt")
        continue
    dm = unreal.get_default_object(h).get_editor_property("DefaultMesh")
    if dm is None or dm.get_name() != mesh:
        err(f"{name}: {harvest} trägt Modell {dm.get_name() if dm else None}, erwartet {mesh}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def nearest(w, ic_cls):
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    here = pawn.get_actor_location()
    best = None
    ifas = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor)
    comps = [c for ifa in ifas for c in ifa.get_components_by_class(ic_cls)]
    print(f"{TAG} Suche {ic_cls.get_name()}: {len(ifas)} Foliage-Speicher, {len(comps)} Bauteile, {sum(c.get_instance_count() for c in comps)} Instanzen")
    for ifa in ifas:
        for c in ifa.get_components_by_class(ic_cls):
            for i in range(c.get_instance_count()):
                p = c.get_instance_transform(i, True).translation
                d = (p - here).length()
                if best is None or d < best[0]:
                    best = (d, c, i, p)
    return best


def touch():
    w = worlds()[0]
    for name, mesh, ic, harvest, minimum in VARIANTS:
        b = nearest(w, cls(ic))
        if b is None:
            err(f"{name}: keine geladene Instanz in der Play-Welt")
            continue
        d, c, i, p = b
        if name == "Moos":
            before = len(unreal.GameplayStatics.get_all_actors_of_class(w, cls(harvest)))
            c.call_method("Interact", (i,))
            after = len(unreal.GameplayStatics.get_all_actors_of_class(w, cls(harvest)))
            print(f"{TAG} {name} angefasst ({d / 100:.0f} m entfernt): Sammel-Actors {before} → {after}")
            if after != before + 1:
                err(f"{name}: Anfassen ergab keinen Sammel-Actor ({before} → {after})")
            continue
        tree = c.call_method("SpawnTree", (i,))
        meshes = [m.get_editor_property("static_mesh") for m in tree.get_components_by_class(unreal.StaticMeshComponent)]
        names = [m.get_name() for m in meshes if m]
        print(f"{TAG} {name} angefasst ({d / 100:.0f} m entfernt): {tree.get_class().get_name()} mit {names}")
        if tree.get_class() != cls(harvest):
            err(f"{name}: Ernte-Actor {tree.get_class().get_name()}, erwartet {harvest}")
        if mesh not in names:
            err(f"{name}: Ernte-Fichte zeigt {names}, erwartet {mesh}")


STEPS = [(20.0, touch), (21.0, None)]


def tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


if st["errs"]:
    print(f"{TAG} FAILED ({len(st['errs'])} Fehler)")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
