# Prüfung Glasflasche (02.11., S7even: Piratenflasche mit Korken, Symbol wechselt mit dem Füllstand). Erst ohne Play: Modell, Tabelle, Symbole, Testkarte.
# Dann eine Play-Sitzung (1 Spieler, rund 20 s) auf der offenen Karte, Schnellleiste:
#   leer   Flasche mit 0 Ladungen zeigt das Leer-Symbol
#   voll   zweite Flasche mit 1 Ladung zeigt das Voll-Symbol
#   trinken  Schluck-Abzug AC_AshWater.Sip -> 0 Ladungen, zwei Leer-Symbole, kein Voll-Symbol
# Aufruf: Tools/run_check.sh Tools/check_glasflasche.py ASH-FLASCHECHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-FLASCHECHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
LEER, VOLL = "T_AshIcon_Usable_WaterJar", "T_AshIcon_Usable_WaterJar_Voll"
errs, st = [], {"t": 0.0, "i": 0}


def pruef(ok, text):
    print(f"{TAG} {'ok ' if ok else 'FEHLER'} {text}")
    if not ok:
        errs.append(text)


# ---------- ohne Play ----------
m = unreal.load_asset("/Game/Ash/Items/Potions/WaterJar/SM_AshWaterJar_002")
b = m.get_bounding_box()
mats = [s.material_interface.get_name() for s in m.get_editor_property("static_materials")]
pruef(abs(b.min.z) < 0.1 and 28 < b.max.z < 31 and mats == ["MI_Bottle", "MI_Pirate_Cork_00"], f"modell {b.max.z:.1f} cm, Drehpunkt unten, Materialien {mats}")
it = unreal.DataTableFunctionLibrary.export_data_table_to_json_string(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"))
i = it.find('"Name": "Usable_WaterJar"')
stueck = it[i:i + 4000]
pruef(i >= 0 and "SM_AshWaterJar_002" in stueck and LEER in stueck and '"MaxCharges": 8' in stueck, "tabelle Usable_WaterJar: neues Modell, Leer-Symbol, 8 Ladungen")
for n in (LEER, VOLL):
    t = unreal.load_asset(f"/Game/Ash/UI/Icons/{n}")
    pruef(t.blueprint_get_size_x() == 256, f"symbol {n} {t.blueprint_get_size_x()} Pixel")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
namen = {a.get_actor_label() for a in eas.get_all_level_actors()}
pruef({"V2_Modell_Glasflasche", "V2_Schild_Glasflasche", "V2_wasser_Glasflasche_P", "Ash_Test_Kiste_Wasser"} <= namen, "testkarte Modell, Schild, Prüfpunkt, Kiste Wasser")


# ---------- Play ----------
def welt():
    return list(unreal.EditorLevelLibrary.get_pie_worlds(False))[0]


def figur():
    return unreal.GameplayStatics.get_player_controller(welt(), 0).get_controlled_pawn()


def wasser():
    return next(c for c in figur().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater")


def symbole():
    # Symbole aller sichtbaren ESRPG-Fächer zählen
    cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_ItemSlot").generated_class()
    namen = []
    for s in unreal.WidgetLibrary.get_all_widgets_of_class(welt(), cls, False):
        r = s.get_editor_property("Icon").get_editor_property("brush").get_editor_property("resource_object")
        namen.append(r.get_name() if r else "")
    return namen.count(LEER), namen.count(VOLL)


def leer_geben():
    wasser().call_method("DebugGiveCharged", ("Usable_WaterJar", 0, True))


def leer_pruefen():
    l, v = symbole()
    print(f"{TAG} Ladungen {tuple(wasser().call_method('DebugCharges', ('Usable_WaterJar',)))}")
    pruef(l == 1 and v == 0, f"leer: {l} Leer-Symbol, {v} Voll-Symbol (erwartet 1, 0)")


def voll_geben():
    wasser().call_method("DebugGiveCharged", ("Usable_WaterJar", 1, True))


def voll_pruefen():
    l, v = symbole()
    print(f"{TAG} Ladungen {tuple(wasser().call_method('DebugCharges', ('Usable_WaterJar',)))}")
    pruef(l == 1 and v == 1, f"voll: {l} Leer-Symbol, {v} Voll-Symbol (erwartet 1, 1)")


def trinken():
    # AC_AshWater.Sip ist der Abzug, den ItemUsed_Server nach dem Trinken ruft (die Testhilfe DebugPrepareUse sucht nur im Inventar, die Flaschen liegen in der Schnellleiste)
    hb = figur().get_editor_property("HotbarContainer")
    for i in range(12):
        wasser().call_method("Sip", (hb, i))


def trinken_pruefen():
    c = tuple(wasser().call_method("DebugCharges", ("Usable_WaterJar",)))
    l, v = symbole()
    print(f"{TAG} Ladungen {c}")
    pruef(c[2] == 0, f"trinken: danach höchstens 0 Ladungen {c}")
    pruef(l == 2 and v == 0, f"trinken: {l} Leer-Symbole, {v} Voll-Symbol (erwartet 2, 0)")


STEPS = [(6, leer_geben), (8, leer_pruefen), (8.1, voll_geben), (10, voll_pruefen), (10.1, trinken), (13, trinken_pruefen), (14, None)]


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
        print(f"{TAG} FEHLER Ausnahme {ex}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
