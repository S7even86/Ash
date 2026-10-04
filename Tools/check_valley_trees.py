"""Prüfung neues Tal: Bäume fällbar (S7even 04.10.: "alle Bäume fällbar"). Play: je eine gemalte Eiche und Fichte nahe dem
Spieler anfassen wie ein Axthieb (SpawnTree des ESRPG-Tausch-Bauteils) -> Ernte-Baum BP_AshTree_Oak/Spruce mit dem richtigen
Modell (Fichte: grünes SM_AshTree_Spruce_Gruen). Zusätzlich: kein Foliage-Baum im Tal ohne Tausch-Bauteil.
Aufruf: Tools/run_check.sh Tools/check_valley_trees.py ASH-TREECHECK   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-TREECHECK"
MAP = "/Game/Ash/World/Maps/L_AshValley"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
R = "/Game/Ash/Items/Resources/"
KINDS = [("Eiche", R + "BP_AshInstanced_Oak", R + "BP_AshTree_Oak", "SM_Oak_Tree_a"),
         ("Fichte", R + "BP_AshInstanced_Spruce", R + "BP_AshTree_Spruce", "SM_AshTree_Spruce_Gruen")]
cls = {p: unreal.load_asset(p).generated_class() for _, a, b, _ in KINDS for p in (a, b)}
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def touch():
    w = world()
    here = unreal.GameplayStatics.get_player_pawn(w, 0).get_actor_location()
    ifas = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor)
    plain = 0
    for ifa in ifas:
        for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            if m and "tree" in m.get_name().lower() and "stump" not in m.get_name().lower() and c.get_class().get_name() == "FoliageInstancedStaticMeshComponent":
                plain += c.get_instance_count()
    if plain:
        err(f"{plain} Foliage-Bäume ohne Tausch-Bauteil (nicht fällbar)")
    for name, ic, harvest, mesh in KINDS:
        best = None
        for ifa in ifas:
            for c in ifa.get_components_by_class(cls[ic]):
                for i in range(c.get_instance_count()):
                    d = (c.get_instance_transform(i, True).translation - here).length()
                    if best is None or d < best[0]:
                        best = (d, c, i)
        if best is None:
            err(f"{name}: keine geladene Instanz")
            continue
        d, c, i = best
        tree = c.call_method("SpawnTree", (i,))
        names = [m.get_editor_property("static_mesh").get_name() for m in tree.get_components_by_class(unreal.StaticMeshComponent)
                 if m.get_editor_property("static_mesh")]
        print(f"{TAG} {name} ({d / 100:.0f} m): {tree.get_class().get_name()} mit {names}")
        if tree.get_class() != cls[harvest]:
            err(f"{name}: Ernte-Actor {tree.get_class().get_name()}")
        if mesh not in names:
            err(f"{name}: Modell {names}, erwartet {mesh}")


STEPS = [(10.0, touch), (11.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
