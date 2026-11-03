# Prüfung Trinkwasser in Stufe 1 (02.11., S7even: Brunnen früher nutzbar): Gras sammeln -> Component_Fiber -> Waterskin an der Werkbank -> am Brunnen füllen -> trinken. Keine Testkiste.
# Eine Play-Sitzung (1 Spieler, rund 30 s). Der Waterskin wird mit AC_AshProfessions.DebugCraft hergestellt (echter ESRPG-Weg ab StartCrafting, ohne Station); Rezept, Liste und Stufe prüft der Tabellenteil.
# Aufruf: Tools/run_check.sh Tools/check_brunnen_kette.py ASH-BRUNNENKETTE   (Editor offen, kein Play)
import csv
import unreal

TAG = "ASH-BRUNNENKETTE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
errs, st = [], {"t": 0.0, "i": 0, "ernte": 0}


def pruef(ok, text):
    print(f"{TAG} {'ok ' if ok else 'FEHLER'} {text}")
    if not ok:
        errs.append(text)


# ---------- Tabellen ----------
LIB = unreal.DataTableFunctionLibrary
P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
bp = LIB.export_data_table_to_json_string(unreal.load_asset(P + "DT_Blueprints"))
i = bp.find('"Name": "Ash_Recipe_Waterskin"')
stueck = bp[i:bp.find('"Name":', i + 10)]
pruef("Component_Fiber" in stueck and "Ash_Leather" not in stueck and "Ash_Sinew" not in stueck, "Rezept Waterskin nur aus Component_Fiber")
cl = LIB.export_data_table_to_json_string(unreal.load_asset(P + "DT_CraftingLists"))
i = cl.find('"Name": "Workbench"')
liste = cl[i:cl.find('"Name"', i + 10)]
pruef("Ash_Recipe_Waterskin" in liste and "Ash_Recipe_Well" in liste, "Waterskin und Well in der Werkbank-Liste")
i = cl.find('"Name": "Character"')
pruef("Character_Workbench" in cl[i:cl.find('"Name"', i + 10)], "Werkbank von Hand herstellbar")
info = {r["Row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_recipe_info.csv", encoding="utf-8"))}
for z in ("Character_Workbench", "Ash_Recipe_Well", "Ash_Recipe_Waterskin"):
    pruef(info[z]["Tier"] == "1" and info[z]["Unlock"] == "Start", f"{z}: Stufe {info[z]['Tier']}, {info[z]['Unlock']}")


# ---------- Play ----------
def welt():
    return list(unreal.EditorLevelLibrary.get_pie_worlds(False))[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(welt(), 0)


def bauteil(name):
    return next(c for c in pc().get_controlled_pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == name)


def fasern():
    return bauteil("AshWater").call_method("DebugCountItem", ("Component_Fiber",))


def ladung():
    return tuple(bauteil("AshWater").call_method("DebugCharges", ("Ash_Waterskin",)))


def sammeln():
    # echte Gras-Büschel der Karte über den Sammel-Weg, bis 8 Fasern da sind
    cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Collectable/BP_Collectable_Base").generated_class()
    gras = [a for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), cls) if str(a.get_editor_property("LootHandle").row_name) == "Ash_GrassTuft"]
    print(f"{TAG} Gras-Büschel auf der Karte: {len(gras)}, Fasern vorher {fasern()}")
    st["gras"] = gras
    pruef(len(gras) >= 4, "Gras-Büschel auf der Karte")
    for a in gras[:8]:
        if fasern() >= 8:
            break
        pc().get_controlled_pawn().set_actor_location(a.get_actor_location() + unreal.Vector(80, 0, 100), False, True)
        a.call_method("TryInteract_BPI", (True, pc()))
        st["ernte"] += 1


def gesammelt():
    print(f"{TAG} {st['ernte']} Büschel benutzt, Fasern {fasern()}")
    pruef(fasern() >= 8, "mindestens 8 Fasern von Hand gesammelt")


def herstellen():
    st["f0"] = fasern()
    bauteil("AshProfessions").call_method("DebugCraft", ("Ash_Recipe_Waterskin", 1))


def hergestellt():
    print(f"{TAG} Fasern {st['f0']} -> {fasern()}, Waterskin {ladung()}")
    pruef(st["f0"] - fasern() == 8, "8 Fasern verbraucht")
    pruef(ladung() == (1, 0, 0), "Waterskin ist da und leer")


def brunnen_auf():
    cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_Well").generated_class()
    bauteil("AshProfessions").call_method("DebugQueueOpenBench", (unreal.GameplayStatics.get_all_actors_of_class(welt(), cls)[0],))


def fuellen():
    cls = unreal.load_asset("/Game/Ash/UI/WBP_AshWellContainer").generated_class()
    f = list(unreal.WidgetLibrary.get_all_widgets_of_class(welt(), cls, False))
    pruef(bool(f), "Brunnen-Fenster offen")
    f[0].call_method("DebugQueueFillClick")


def gefuellt():
    print(f"{TAG} nach „Fill“: {ladung()}")
    pruef(ladung() == (1, 3, 3), "Waterskin am Brunnen gefüllt (3 Schlucke)")


def trinken():
    ch = pc().get_controlled_pawn()
    ch.call_method("ChangeThirst", (20.0 - ch.get_editor_property("Thirst"), False))
    st["d0"] = ch.get_editor_property("Thirst")
    pruef(bauteil("AshWater").call_method("DebugPrepareUse", ("Ash_Waterskin",)), "Waterskin zum Benutzen gefunden")
    ch.call_method("ItemUsed_Server")


def getrunken():
    d = pc().get_controlled_pawn().get_editor_property("Thirst")
    print(f"{TAG} Durst {st['d0']:.1f} -> {d:.1f}, Waterskin {ladung()}")
    pruef(d > st["d0"] + 2 and ladung() == (1, 2, 2), "ein Schluck stillt Durst (steigt langsam), 2 Schlucke bleiben")


STEPS = [(6, sammeln), (8, gesammelt), (8.2, herstellen), (20, hergestellt), (20.2, brunnen_auf), (22, fuellen), (24, gefuellt), (24.2, trinken), (27, getrunken), (27.5, None)]


def tick(dt):
    if not les.is_in_play_in_editor():
        if st["i"] >= len(STEPS):
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as ex:
        errs.append(f"Ausnahme in {fn.__name__ if fn else 'Ende'}: {ex}")
        print(f"{TAG} FEHLER Ausnahme {fn.__name__ if fn else 'Ende'}: {ex}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
