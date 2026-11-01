# Platz 12, 1.11. (S7even): Zerstören eines Stalls oder einer Truhe lässt den Inhalt als Beutel fallen, ein leerer Trog hinterlässt keinen. Urteil ASH-ABRISSBEUTEL PASSED / FAILED.
# Aufruf: Tools/run_check.sh Tools/check_abriss_beutel.py ASH-ABRISSBEUTEL   (L_AshTests_V2 offen, kein Play)
import unreal

TAG = "ASH-ABRISSBEUTEL"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
GS = unreal.GameplayStatics
DTI = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")
CC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
BC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
LIB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_ItemsLibrary")
LOOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer").generated_class()
fehler, st = [], {"t": 0.0, "i": 0}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def welt():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def ware(zeile, n):
    return unreal.get_default_object(LIB.generated_class()).call_method("MakeItemByHandle", kwargs=dict(item_handle=unreal.DataTableRowHandle(data_table=DTI, row_name=zeile), amount=n, charges=-1, durability=-1.0, decay=-1.0, world_context=welt()))


def akteure():
    return GS.get_all_actors_of_class(welt(), unreal.Actor)


def truhe():
    return next(a for a in akteure() if a.get_components_by_class(CC) and ("Chest" in a.get_class().get_name() or "Truhe" in a.get_class().get_name()))


def stall():
    return next(a for a in akteure() if a.get_actor_label() == "V2_Zucht_Huhn")


def trog():
    return next(a for a in akteure() if a.get_actor_label() == "V2_Trog_Aussen")


def abriss(ziel, gefuellt):
    p = ziel.get_actor_location()
    st["ort"], st["vorher"] = p, set(a.get_name() for a in GS.get_all_actors_of_class(welt(), LOOT))
    if gefuellt:
        ziel.get_components_by_class(CC)[0].call_method("TryAddItem", (ware("Ash_Wool", 7),))
    GS.get_player_pawn(welt(), 0).set_actor_location(p + unreal.Vector(0, -1200, 300), False, False)
    pc = GS.get_player_controller(welt(), 0)
    print(f"{TAG} {ziel.get_class().get_name()} TryDestruct", pc.get_components_by_class(BC)[0].call_method("TryDestruct", (ziel,)))


def neu():
    return [a for a in GS.get_all_actors_of_class(welt(), LOOT) if a.get_name() not in st["vorher"] and (a.get_actor_location() - st["ort"]).length() < 1000]


def beutel_da(name):
    n = neu()
    soll(len(n) == 1, f"{name}: ein Beutel liegt da")
    if n:
        inhalt = str(n[0].get_components_by_class(CC)[0].call_method("GetItemList"))
        soll("Ash_Wool" in inhalt and "7" in inhalt, f"{name}: Beutel enthält den Inhalt: {inhalt}")
        print(f"{TAG} {name}: Höhe über Bauteil {n[0].get_actor_location().z - st['ort'].z:.0f} cm")


def kein_beutel():
    soll(not neu(), "Leerer Trog hinterlässt keinen Beutel")
    les.editor_request_end_play()


STEPS = [(5, lambda: abriss(stall(), True)), (7, lambda: beutel_da("Stall")), (8, lambda: abriss(truhe(), True)), (10, lambda: beutel_da("Truhe")), (11, lambda: abriss(trog(), False)), (13, kein_beutel)]


def takt(dt):
    try:
        st["t"] += dt
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler)")
            return
        t_, fn = STEPS[st["i"]]
        if st["t"] >= t_:
            st["i"] += 1
            fn()
    except Exception as e:
        soll(False, f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} gestartet")
