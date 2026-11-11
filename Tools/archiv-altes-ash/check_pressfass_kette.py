# Prüfung Kette Pressfass (Kapitel 16, 02.11.), Play mit 1 Spieler, ein Lauf (unter 40 s): auf L_AshTests_V2 an den echten Stationen ohne Test-Kiste.
#  2 Yarrow + 4 Fiber -> Herbal Base (Pressfass) -> mit 4 Yarrow + 4 Nettle -> Distilled Essence (Alchemiestation) -> mit 3 Yarrow -> Small Healing Potion.
#  Medium und Large Healing Potion: Essenz direkt ins Gepäck, sonst dauert der Lauf zu lange (je Rezept dieselben Stationen und derselbe Weg).
#  Das Herausnehmen aus dem Stationsfach ersetzt die Prüfung durch DebugGiveItem; das Sammeln der Pflanzen läuft nicht, geprüft wird nur, dass sie auf der Karte stehen.
#  Dazu: Stationsnamen im Fenster, Liste und Zahl der Rezepte, Yarrow-Pflanzen auf der Karte geben Yarrow.
# Aufruf (Git Bash): Tools/run_check.sh Tools/check_pressfass_kette.py ASH-KETTE
import json
import unreal

TAG = "ASH-KETTE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cls = lambda p: unreal.load_asset(p).generated_class()
CRAFT = cls("/Game/EasySurvivalRPG/Blueprints/Components/BP_CraftingComponent")
PROF = cls("/Game/Ash/Systems/Crafting/AC_AshProfessions")
FASS, TISCH, BANK = cls("/Game/Ash/Items/BP_AshPressBarrel"), cls("/Game/Ash/Items/BP_AshAlchemyTable"), cls("/Game/Ash/Items/BP_AshMasonBench")
LISTEN = ((FASS, "PressBarrel", 1), (TISCH, "AlchemyTable", 11))
# Schritt: Station, Rezept, Zutaten, Ergebnis, Wartezeit
KETTE = [
    (FASS, "PressBarrel_HerbalBase", [("Ash_Herb_Yarrow", 2), ("Component_Fiber", 4)], "Component_HerbalBase", 6.5),
    (TISCH, "AlchemicalCauldron_DistilledEssence", [("Ash_Herb_Yarrow", 4), ("Ash_Herb_Nettle", 4)], "Usable_DistilledEssence", 3.5),
    (TISCH, "Ash_Recipe_HealthPotion_1", [("Ash_Herb_Yarrow", 3)], "Usable_RedDrink", 4.5),
    (TISCH, "Ash_Recipe_HealthPotion_2", [("Usable_DistilledEssence", 2), ("Ash_Herb_Yarrow", 6)], "Ash_HealthPotion_2", 6.5),
    (TISCH, "Ash_Recipe_HealthPotion_3", [("Usable_DistilledEssence", 3), ("Ash_Herb_Yarrow", 9)], "Ash_HealthPotion_3", 8.5),
]
errs, st = [], {"t": 0.0, "i": 0, "n": 0}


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


def find(c):
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w(), c) if a.get_class() == c and a.get_actor_label().startswith("V2_")), None)


def count(item, comp):
    num = lambda v: v[0] if isinstance(v, tuple) else v
    return num(part(pawn(), "AshWater").call_method("DebugCountItem", (item,))) + num(pawn().get_component_by_class(PROF).call_method("DebugStationCount", (comp, item)))


def listen():
    p = pawn().get_component_by_class(PROF)
    mgr = part(pc(), "ManagerComponent")
    for c, lst, zahl in LISTEN:
        a = find(c)
        if a is None:
            err(f"{lst}: Station fehlt auf V2"); continue
        comp = a.get_component_by_class(CRAFT)
        p.call_method("DebugQueueOpenBench", (a,))
        cur = str(comp.get_editor_property("CraftingListHandle").get_editor_property("row_name"))
        n = len(mgr.call_method("GetAvailableBlueprints", (comp,)))
        print(f"{TAG} {lst}: Liste {cur}, {n} Rezepte (erwartet mindestens {zahl})")
        if cur != lst or n < zahl:
            err(f"{lst}: Liste {cur}, {n} Rezepte")
    pc().get_hud().get_editor_property("HUD").call_method("AshOpenWindow", ("Zu",))
    gras = unreal.GameplayStatics.get_all_actors_of_class(w(), cls("/Game/Ash/Items/Resources/BP_AshCollectable_Herb_Yarrow"))
    print(f"{TAG} Yarrow-Pflanzen auf der Karte: {len(gras)}")
    if not gras:
        err("keine Yarrow-Pflanze auf der Karte")


def bank_auf(c):
    def f():
        pawn().get_component_by_class(PROF).call_method("DebugQueueOpenBench", (find(c),))
    return f


def titel(name):
    def f():
        boxen = unreal.WidgetLibrary.get_all_widgets_of_class(w(), cls("/Game/Ash/UI/Windows/WBP_AshStationBox"), False)
        texte = [str(b.get_editor_property("StationTitle")) for b in boxen]
        print(f"{TAG} Fenstertitel {name}: {texte}")
        if not texte or any(t in ("By hand", "Aus der Hand") for t in texte):
            err(f"{name}: Fenstertitel {texte}")
        pc().get_hud().get_editor_property("HUD").call_method("AshOpenWindow", ("Zu",))
    return f


def start(i):
    def f():
        c, rez, zut, erg, _ = KETTE[i]
        comp = find(c).get_component_by_class(CRAFT)
        p = pawn().get_component_by_class(PROF)
        for it, n in zut:
            part(pawn(), "AshWater").call_method("DebugGiveItem", (it, n))
        st["n"] = count(erg, comp)
        p.call_method("DebugSetStation", (comp,))
        p.call_method("DebugStationCraft", (rez, 1))
        print(f"{TAG} {rez} gestartet, Warteschlange {len(comp.call_method('GetBlueprintsQueue'))}")
    return f


def pruefe(i):
    def f():
        c, rez, _z, erg, _ = KETTE[i]
        comp = find(c).get_component_by_class(CRAFT)
        n = count(erg, comp)
        print(f"{TAG} {rez}: {erg} {st['n']} -> {n}")
        if n <= st["n"]:
            err(f"{rez} nicht hergestellt")
        num = lambda v: v[0] if isinstance(v, tuple) else v
        if n > st["n"] and not num(part(pawn(), "AshWater").call_method("DebugCountItem", (erg,))):   # liegt im Stationsfach: wie der Griff des Spielers ins Gepäck
            part(pawn(), "AshWater").call_method("DebugGiveItem", (erg, 1))
        pawn().get_component_by_class(PROF).call_method("DebugSetStation", (None,))
    return f


def zutat_verbraucht():
    tisch = find(TISCH).get_component_by_class(CRAFT)
    rest = count("Component_HerbalBase", tisch)
    print(f"{TAG} Herbal Base nach der Essenz: {rest}")
    if rest:
        err("Herbal Base nicht verbraucht")


STEPS = [(6.0, listen), (6.5, bank_auf(BANK)), (7.5, titel("Steinmetzbank")), (8.0, bank_auf(FASS)), (9.0, titel("Pressfass"))]
t = 9.5
for i, s in enumerate(KETTE):
    STEPS += [(t, start(i)), (t + s[4], pruefe(i))]
    t += s[4] + 0.5
    if i == 1:
        STEPS.append((t, zutat_verbraucht))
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
