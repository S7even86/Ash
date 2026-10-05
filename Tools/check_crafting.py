"""Crafting-Prüfungen im laufenden Spiel (2 Spieler, Listen Server) – Plan docs/superpowers/plans/2026-10-05-crafting-stufe1.md.
Aufruf: Tools/run_check.sh "Tools/check_crafting.py <Teil>" ASH-CRAFTCHECK      (Editor offen, kein Play, keine ungespeicherte Karte)
Teile:
#   spike – Task 1: trägt das Freischalten? Ein Rezept, das NICHT in der Werkbank-Liste steht, wird nur dem Mitspieler für die
#           Liste Workbench beigebracht (ESRPG AddBlueprintToList_BPI): er sieht es an der Werkbank, der Host nicht; es bleibt
#           nach Tod und Wiedereinstieg; dasselbe für die Liste der Figur (Character). Ändert keine Tabelle, speichert nichts.
"""
import sys
import unreal

TAG = "ASH-CRAFTCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "spike"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen ({len(dirty)} Pakete)")
    les.load_level(MAP)
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}
LISTS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_CraftingLists")
RECIPES = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints")
WORKBENCH = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Workbench"


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def handle(table, row):
    return unreal.DataTableRowHandle(data_table=table, row_name=row)


def part(a, name):
    for c in a.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == name:
            return c
    return None


def crafting_comp(actor):
    for c in actor.get_components_by_class(unreal.ActorComponent):
        if c.get_class().get_name().startswith("BP_CraftingComponent"):
            return c
    return None


def controllers_server():
    """(Host-Controller, Mitspieler-Controller) in der Server-Welt"""
    pcs = [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.PlayerController)]
    host = unreal.GameplayStatics.get_player_controller(worlds()[0], 0)
    mates = [p for p in pcs if p != host]
    if not mates:
        raise RuntimeError("kein Mitspieler")
    return host, mates[0]


def local_pc(i):
    """der eigene Controller im Fenster i (0 = Host, 1 = Mitspieler)"""
    return unreal.GameplayStatics.get_player_controller(worlds()[i], 0)


def manager(pc):
    m = part(pc, "ManagerComponent")
    if m is None:
        raise RuntimeError(f"{pc.get_name()}: kein ManagerComponent")
    return m


def bench(i):
    cls = unreal.load_asset(WORKBENCH).generated_class()
    found = unreal.GameplayStatics.get_all_actors_of_class(worlds()[i], cls)
    return found[0] if found else None


def offered(i, comp):
    """Rezeptnamen, die der Spieler von Fenster i an diesem Herstell-Bauteil angeboten bekommt (ESRPG GetAvailableBlueprints)"""
    hs = manager(local_pc(i)).call_method("GetAvailableBlueprints", (comp,))
    return {str(h.get_editor_property("row_name")) for h in hs}


# ---------------------------------------------------------------- Teil spike
A, B = "Weapon_Bone_Hammer", "Workbench_MetalHatchet"      # A steht nur in der Liste Character, B nur in Workbench


def spike_setup():
    if bench(0) is None:
        host, _ = controllers_server()
        loc = host.get_controlled_pawn().get_actor_location() + unreal.Vector(300.0, 0.0, 0.0)
        worlds()[0].spawn_actor(unreal.load_asset(WORKBENCH).generated_class(), loc) if hasattr(worlds()[0], "spawn_actor") else \
            unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.load_asset(WORKBENCH).generated_class(), loc)
        print(f"{TAG} Werkbank für den Versuch gesetzt")


def spike_base():
    b0, b1 = bench(0), bench(1)
    if b0 is None or b1 is None:
        raise RuntimeError(f"keine Werkbank in beiden Fenstern (Host {b0}, Mitspieler {b1})")
    o0, o1 = offered(0, crafting_comp(b0)), offered(1, crafting_comp(b1))
    print(f"{TAG} Werkbank bietet an: Host {len(o0)}, Mitspieler {len(o1)} Rezepte; {A} dabei: {A in o0}/{A in o1}")
    if A in o0 or A in o1:
        err(f"Versuch ungültig: {A} steht schon in der Werkbank-Liste")
    if not o0 or o0 != o1:
        err(f"Host und Mitspieler sehen vor dem Lernen verschiedene Listen ({len(o0)} / {len(o1)})")
    _, mate = controllers_server()
    mate.call_method("AddBlueprintToList_BPI", (handle(LISTS, "Workbench"), handle(RECIPES, A)))
    mate.call_method("AddBlueprintToList_BPI", (handle(LISTS, "Character"), handle(RECIPES, B)))


def char_comp(i):
    pc = local_pc(i)
    return crafting_comp(pc.get_controlled_pawn()) or crafting_comp(pc)


def spike_learned():
    o0, o1 = offered(0, crafting_comp(bench(0))), offered(1, crafting_comp(bench(1)))
    print(f"{TAG} nach dem Lernen an der Werkbank: {A} beim Host {A in o0}, beim Mitspieler {A in o1}")
    if A in o0:
        err("der Host sieht ein Rezept, das nur der Mitspieler gelernt hat")
    if A not in o1:
        err("der Mitspieler sieht sein gelerntes Rezept an der Werkbank nicht (Replikation von AdditionalBlueprints?)")
    c0, c1 = char_comp(0), char_comp(1)
    if c0 is None or c1 is None:
        err(f"Herstell-Bauteil der Figur nicht gefunden (Host {c0}, Mitspieler {c1})")
    else:
        p0, p1 = offered(0, c0), offered(1, c1)
        print(f"{TAG} Liste der Figur: {B} beim Host {B in p0}, beim Mitspieler {B in p1} ({len(p0)} / {len(p1)} Rezepte)")
        if B in p0 or B not in p1:
            err(f"Liste Character: {B} Host {B in p0}, Mitspieler {B in p1} (erwartet nein / ja)")
    _, mate = controllers_server()
    st["m"]["pawn"] = mate.get_controlled_pawn()
    st["m"]["pawn"].call_method("ChangeHealth", (-100000.0, False, None))


def spike_dead():
    _, mate = controllers_server()
    p = mate.get_controlled_pawn()
    alive = p.get_editor_property("IsAlive") if p else None
    print(f"{TAG} 10 s nach dem Tod: Figur des Mitspielers {p.get_name() if p else None}, lebt {alive}, neue Figur {p != st['m']['pawn']}")
    o1 = offered(1, crafting_comp(bench(1)))
    print(f"{TAG} nach Tod und Wiedereinstieg: {A} beim Mitspieler {A in o1}")
    if A not in o1:
        err("gelerntes Rezept ist nach dem Tod weg")
    if not alive:
        print(f"{TAG} Hinweis: Figur ist nach 10 s noch nicht wieder im Spiel – Wiedereinstieg selbst ungeprüft")


PARTS = {
    "spike": [(12.0, spike_setup), (15.0, spike_base), (18.0, spike_learned), (28.0, spike_dead), (29.0, None)],
}
STEPS = PARTS[PART]


def finish():
    unreal.unregister_slate_post_tick_callback(h)
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil {PART} ({len(st['errs'])} Fehler)")


def tick(dt):
    st["t"] += dt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            finish()
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet Teil {PART}")
