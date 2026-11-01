# Prüfung Werkbereich im Raum Herstellen (place_werkbereich.py), Play mit 1 Spieler, ein Lauf:
#  - Kiste Ash_Test_WB_Kiste enthält jede Zutat der Beute-Zeile Ash_Debug_Werkbereich als vollen Stapel
#  - jede Station öffnet über den echten Weg (DebugQueueOpenBench) und bietet Rezepte an; Amboss steht auf Anvil3, Ofen auf Furnace2
#  - je Station ein Rezept herstellen (Zutaten ins Inventar, Brennstoff bei Ofen/Feuer ins Stationsfach) -> Ergebnis im Inventar
#    oder Stationsfach
# Aufruf (Git Bash): Tools/run_check.sh Tools/check_werkbereich.py ASH-WBCHECK
import csv
import json
import pathlib
import unreal

TAG = "ASH-WBCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cls = lambda p: unreal.load_asset(p).generated_class()
I, E = "/Game/Ash/Items/", "/Game/EasySurvivalRPG/Blueprints/"
CRAFT, CC = cls(E + "Components/BP_CraftingComponent"), cls(E + "Components/BP_ContainerComponent")
PROF = cls("/Game/Ash/Systems/Crafting/AC_AshProfessions")
_h = json.loads(pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json").read_text(encoding="utf-8"))["grundriss"]["raeume"]["herstellen"]   # Werkstatthof auf L_AshTests_V2, Meter
ROOM = ((_h["x"] - _h["b"] / 2) * 100, (_h["x"] + _h["b"] / 2) * 100, (_h["y"] - _h["h"] / 2) * 100, (_h["y"] + _h["h"] / 2) * 100)
# Station: (Klasse, erwartete Liste oder None, Rezept, Zutaten, Ergebnis, Brennstoff, Wartezeit s)
TESTS = {
    "Werkbank": (I + "BP_AshWorkbench", "Workbench", "Workbench_Planks", [("Component_Wood", 2)], "Component_Plank", None, 6),
    "Lagerfeuer": (I + "BP_AshCampfire", "Campfire", "Ash_Recipe_Leather", [("Ash_Fur", 1), ("Ash_Wood_Oak", 1)], "Ash_Leather", "Component_Wood", 14),
    "Lagerfeuer_Fleisch": (I + "BP_AshCampfire", None, "Campfire_CookedMeat", [("Usable_RawMeat", 1)], "Usable_CookedMeat|Usable_BurnedMeat", "Component_Wood", 30),   # liegen gelassen verbrennt es weiter (ESRPG)
    "Schmelzofen": (I + "BP_AshFurnace", "Furnace", "Ash_Recipe_CopperLump", [("Ash_Ore_Copper", 2)], "Ash_Copper_Lump", "Component_Coal", 10),
    "Moerser": (I + "BP_AshMortar", "Mortar", "Ash_Recipe_MossBandage",
                [("Ash_Herb_Moss", 3), ("Ash_Linen", 1)], "Ash_Bandage", None, 8),
    "Amboss": (I + "BP_AshAnvil", "Anvil3", "Ash_Recipe_CopperIngot", [("Ash_Copper_Lump", 2)], "Ash_Copper_Ingot", None, 10),
}
row = [r for r in csv.reader(open("G:/Game/Tools/ash_tables/ash_loot_slice.csv", encoding="utf-8")) if r and r[0] == "Ash_Debug_Werkbereich"][0]
WANT = {p.split(":")[0]: int(p.split(":")[2].split("-")[0]) for p in row[1].split(";")}
errs, st = [], {"t": 0.0, "i": 0, "m": {}}


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def w():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(w(), 0)


def pawn():
    return pc().get_controlled_pawn()


def part(a, name):
    return next((c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def in_room(a):
    l = a.get_actor_location()
    return ROOM[0] < l.x < ROOM[1] and ROOM[2] < l.y < ROOM[3]


def find(path):
    c = cls(path)   # genaue Klasse: der Amboss ist ein Kind des Mörsers
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w(), c) if in_room(a) and a.get_class() == c), None)


def count(items, comp):
    return sum(count1(i, comp) for i in items.split("|"))


def count1(item, comp):
    num = lambda v: v[0] if isinstance(v, tuple) else v
    inv = num(part(pawn(), "AshWater").call_method("DebugCountItem", (item,)))
    return inv + num(pawn().get_component_by_class(PROF).call_method("DebugStationCount", (comp, item)))


def crate():
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w(), unreal.Actor)
                 if a.get_actor_label() == "Ash_Test_WB_Kiste"), None)


def kiste_auf():   # ESRPG füllt Beute-Kisten erst beim ersten Öffnen
    if crate():
        pawn().get_component_by_class(PROF).call_method("DebugQueueOpenBench", (crate(),))


def kiste():
    pc().get_hud().get_editor_property("HUD").call_method("AshOpenWindow", ("Zu",))
    crates = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w(), unreal.Actor)
              if a.get_actor_label() == "Ash_Test_WB_Kiste"]
    if not crates:
        err("Werkbereich-Kiste fehlt"); return
    have = {}
    for it in crates[0].get_component_by_class(CC).get_editor_property("Items"):
        n = str(it.get_editor_property("ItemHandle").get_editor_property("row_name"))
        if n == "None":
            continue
        have[n] = have.get(n, 0) + it.get_editor_property("Amount")
    missing = {k: (v, have.get(k, 0)) for k, v in WANT.items() if have.get(k, 0) < v}
    print(f"{TAG} Kiste: {len(have)} Zutaten, {sum(have.values())} Stück; zu wenig: {missing or 'nichts'}")
    if missing:
        err(f"Kiste unvollständig: {missing}")


def oeffnen():
    p = pawn().get_component_by_class(PROF)
    mgr = part(pc(), "ManagerComponent")
    for key, (path, lst, *_r) in TESTS.items():
        if lst is None:
            continue
        a = find(path)
        if a is None:
            err(f"{key}: steht nicht im Raum Herstellen"); continue
        comp = a.get_component_by_class(CRAFT)
        p.call_method("DebugQueueOpenBench", (a,))
        cur = str(comp.get_editor_property("CraftingListHandle").get_editor_property("row_name"))
        n = len(mgr.call_method("GetAvailableBlueprints", (comp,)))
        print(f"{TAG} {key}: Liste {cur} (erwartet {lst}), {n} Rezepte angeboten")
        if cur != lst:
            err(f"{key}: Liste {cur} statt {lst}")
        if not n:
            err(f"{key}: keine Rezepte angeboten")
    pc().get_hud().get_editor_property("HUD").call_method("AshOpenWindow", ("Zu",))
    for n in ("Schleifstein", "Loeschtrog", "Blasebalg"):   # Esse gestrichen (S7even 29.10.)
        sub = {"Schleifstein": "Grindstone", "Loeschtrog": "QuenchTrough", "Blasebalg": "Bellows"}[n]
        if find(f"{I}{sub}/BP_Ash{sub}") is None:
            err(f"{n}: steht nicht im Raum Herstellen")


def herstellen(key):
    def f():
        path, _, recipe, ing, out, fuel, _wait = TESTS[key]
        comp = find(path).get_component_by_class(CRAFT)
        p = pawn().get_component_by_class(PROF)
        for it, n in ing:
            part(pawn(), "AshWater").call_method("DebugGiveItem", (it, n))
        if fuel:   # Feuer/Ofen stellen nur brennend her: Brennstoff ins Fach, dann der An-Knopf wie im Spiel
            p.call_method("DebugGiveToStation", (comp, fuel, 10, -1.0))
            find(path).call_method("TryTurnOn_BPI")
            print(f"{TAG} {key}: angezündet {find(path).get_editor_property('TurnedOn')}")
        st["m"][key] = count(out, comp)
        p.call_method("DebugSetStation", (comp,))
        p.call_method("DebugStationCraft", (recipe, 1))
        print(f"{TAG} {key}: {recipe} gestartet, Warteschlange {len(comp.call_method('GetBlueprintsQueue'))}")
    return f


def pruefen(key):
    def f():
        path, _, recipe, _i, out, _f, _w = TESTS[key]
        comp = find(path).get_component_by_class(CRAFT)
        n0, n1 = st["m"][key], count(out, comp)
        print(f"{TAG} {key}: {out} {n0} -> {n1} {'ok' if n1 > n0 else ''}, Warteschlange {len(comp.call_method('GetBlueprintsQueue'))}")
        if n1 <= n0:
            fach = [(str(i.get_editor_property('ItemHandle').get_editor_property('row_name')), i.get_editor_property('Amount'))
                    for i in find(path).get_component_by_class(CC).get_editor_property('Items')]
            on = find(path).get_editor_property('TurnedOn') if TESTS[key][5] else '-'
            print(f"{TAG} {key}: Fach {[x for x in fach if x[0] != 'None']}, brennt {on}")
        if n1 <= n0:
            err(f"{key}: {recipe} nicht hergestellt")
        pawn().get_component_by_class(PROF).call_method("DebugSetStation", (None,))
    return f


STEPS = [(7.0, kiste_auf), (8.5, kiste), (9.0, oeffnen)]
t = 10.0
for key in TESTS:   # nacheinander: eine offene Station je Spieler
    STEPS += [(t, herstellen(key)), (t + TESTS[key][6], pruefen(key))]
    t += TESTS[key][6] + 1.0
STEPS.append((t, None))
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))


def tick(dt):
    if les.is_in_play_in_editor():
        st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps(before)))
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    when, fn = STEPS[st["i"]]
    if st["t"] < when:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} Play gestartet (1 Spieler)")
