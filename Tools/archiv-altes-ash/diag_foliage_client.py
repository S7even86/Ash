# Diagnose (02.10.2026): warum verschwindet die gemalte Test-Fichte beim Mitspieler nicht? Play auf L_AshValley, im
# Mitspieler-Fenster: Foliage-Manager der GameState, Überlappungs-Abfrage (Radius 0 wie ESRPG) und Entfernen von Hand.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/diag_foliage_client.py   (Editor offen, kein Play). Speichert nichts.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ic_cls = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshInstanced_Spruce").generated_class()
fm_cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_FoliageManagerComponent").generated_class()
tree_cls = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshTree_Spruce").generated_class()
st = {"t": 0.0, "i": 0, "m": {}}


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def comps(w):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
        out += list(a.get_components_by_class(ic_cls))
    return out


def probe():
    for w, who in zip(worlds(), ("Host", "Mitspieler")):
        gs = unreal.GameplayStatics.get_game_state(w)
        fm = gs.get_component_by_class(fm_cls) if gs else None
        cs = comps(w)
        print(f"ASH-DIAGFOL {who}: GameState {gs.get_name() if gs else None}, Foliage-Manager {fm}, Bauteile {len(cs)}, "
              f"Instanzen {[c.get_instance_count() for c in cs]}")
        for c in cs:
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                hits0 = c.get_instances_overlapping_sphere(t.translation, 0.0, True)
                hits1 = c.get_instances_overlapping_sphere(t.translation, 10.0, True)
                print(f"ASH-DIAGFOL {who}   Instanz {i} bei {t.translation}: Kugel r0 {list(hits0)}, r10 {list(hits1)}")
        st["m"][who] = (fm, cs)


def remove_on_client():
    fm, cs = st["m"]["Mitspieler"]
    c = cs[0]
    t = c.get_instance_transform(0, True)
    before = sum(x.get_instance_count() for x in comps(worlds()[1]))
    r = fm.call_method("RemoveInstanceInTransform", (ic_cls, t))
    st["m"]["before"] = before
    print(f"ASH-DIAGFOL Mitspieler: RemoveInstanceInTransform → {r}, vorher {before}")


def after():
    n = sum(x.get_instance_count() for x in comps(worlds()[1]))
    print(f"ASH-DIAGFOL Mitspieler nachher {n} (vorher {st['m']['before']})")


def count(w):
    return sum(x.get_instance_count() for x in comps(w))


def multicast_add():
    fm, cs = st["m"]["Host"]
    c = cs[0]
    t = c.get_instance_transform(0, True)
    t2 = unreal.Transform(location=t.translation + unreal.Vector(0, 150, 0), rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(1, 1, 1))
    st["m"]["c0"] = (count(worlds()[0]), count(worlds()[1]))
    fm.call_method("TryAddInstanceInTransform", (ic_cls, t2))
    print(f"ASH-DIAGFOL TryAdd bei {t2.translation}, vorher Host/Mitspieler {st['m']['c0']}")


def after_add():
    print(f"ASH-DIAGFOL nach TryAdd: Host/Mitspieler {(count(worlds()[0]), count(worlds()[1]))}")


def fell():
    fm, cs = st["m"]["Host"]
    c = [x for x in cs if x.get_instance_count() > 0][0]
    tree = c.call_method("SpawnTree", (0,))
    tree.call_method("DestructTree", (unreal.GameplayStatics.get_player_controller(worlds()[0], 0),))
    st["m"]["tree"] = tree
    print(f"ASH-DIAGFOL gefällt bei {tree.get_actor_location()}: Host/Mitspieler {(count(worlds()[0]), count(worlds()[1]))}")


def respawn():
    print(f"ASH-DIAGFOL vor Nachwachsen: Host/Mitspieler {(count(worlds()[0]), count(worlds()[1]))}")
    st["m"]["tree"].call_method("RespawnTree")


def after_respawn():
    w1 = worlds()[1]
    trees = [x.get_name() for x in unreal.GameplayStatics.get_all_actors_of_class(w1, tree_cls) if abs(x.get_actor_location().x - 2260) < 50]
    print(f"ASH-DIAGFOL nach Nachwachsen: Host/Mitspieler {(count(worlds()[0]), count(w1))}, Baum-Actors beim Mitspieler {trees}")


def touch():
    fm, cs = st["m"]["Host"]
    c = [x for x in cs if x.get_instance_count() > 0][0]
    st["m"]["tree"] = c.call_method("SpawnTree", (0,))
    print(f"ASH-DIAGFOL angefasst: Host/Mitspieler {(count(worlds()[0]), count(worlds()[1]))}")


def show(label):
    def f():
        w1 = worlds()[1]
        trees = [x.get_name() for x in unreal.GameplayStatics.get_all_actors_of_class(w1, tree_cls) if abs(x.get_actor_location().x - 2260) < 50]
        print(f"ASH-DIAGFOL {label}: Host/Mitspieler {(count(worlds()[0]), count(w1))}, Baum-Actors Mitspieler {trees}")
    return f


STEPS = [(15.0, probe), (16.0, touch), (19.0, show("+3 s")), (74.0, show("+58 s")), (77.5, show("+61,5 s")), (80.0, show("+64 s")),
         (90.0, show("+74 s")), (91.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print("ASH-DIAGFOL fertig")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        print("ASH-DIAGFOL Fehler", e)
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DIAGFOL gestartet")
