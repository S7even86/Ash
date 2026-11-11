# Prüfung Zielattrappe BP_AshTrainingDummy (Tools/setup_trainingdummy.py, add_trainingdummy.mjs, testkarte_v2/zielpuppen.py).
# Aufruf: Tools/run_check.sh Tools/check_trainingdummy.py ASH-PUPPENCHECK   (Editor offen mit L_AshTests_V2, kein Play)
# Daten: Bauzeile Building_Dummy zeigt auf die Klasse und die Strohpuppe, Rezept Workbench_Dummy liegt ab Start an der Werkbank
#   (ohne Eisen), 9 Puppen auf V2.
# Play mit 2 Spielern (Wirt + Gast): zwei Treffer über die ESRPG-Schadens-Bibliothek (12, dann 14 kritisch) auf Kampf-Puppe 1 →
#   auf beiden Rechnern Zähler 2, Summe 26 aus 2 Treffern, Text „Summe 26 · 2 Treffer“ sichtbar, je Rechner 2 schwebende Zahlen;
#   Haltbarkeit unverändert; Puppe wackelt (Drehung ≠ 0) und steht danach wieder gerade; 3,5 s später ist die Summe weg und ein
#   neuer Treffer (10) beginnt eine neue Folge (Summe 10 aus 1).
import json
import unreal

TAG = "ASH-PUPPENCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


PUPPE = unreal.load_asset("/Game/Ash/Items/BP_AshTrainingDummy").generated_class()
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
DMG_LIB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary").generated_class()
MELEE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()
FT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/Other/BP_FloatingText").generated_class()
LIB = unreal.DataTableFunctionLibrary

# ---------- Daten ----------
if ues.get_editor_world().get_name() != "L_AshTests_V2":
    err("L_AshTests_V2 ist nicht offen")
bau = LIB.get_data_table_column_as_string(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), "Class")
rows = LIB.get_data_table_row_names(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"))
zeile = dict(zip([str(r) for r in rows], bau)).get("Building_Dummy", "")
if "BP_AshTrainingDummy" not in zeile:
    err(f"Bauzeile Building_Dummy: Class {zeile}")
mesh = dict(zip([str(r) for r in rows], LIB.get_data_table_column_as_string(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), "StaticMesh"))).get("Building_Dummy", "")
if "SM_AshTrainingDummy_001" not in mesh:
    err(f"Bauzeile Building_Dummy: StaticMesh {mesh}")
lists = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_CraftingLists")
wb = dict(zip([str(r) for r in LIB.get_data_table_row_names(lists)], LIB.get_data_table_column_as_string(lists, "Blueprints"))).get("Workbench", "")
if "Workbench_Dummy" not in wb:
    err("Rezept Workbench_Dummy fehlt in der Werkbank-Liste")
bpt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints")
req = dict(zip([str(r) for r in LIB.get_data_table_row_names(bpt)], LIB.get_data_table_column_as_string(bpt, "RequiredItems"))).get("Workbench_Dummy", "")
if "IronIngot" in req or "Ash_Straw" not in req:
    err(f"Rezept Workbench_Dummy: Zutaten {req[:200]}")
n = len([a for a in eas.get_all_level_actors() if a.get_class() == PUPPE])
print(f"{TAG} Daten: Bauzeile, Rezept an der Werkbank, {n} Puppen auf V2")
if n != 9:
    err(f"{n} Puppen auf V2, erwartet 9")


# ---------- Play ----------
def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def puppe(w):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, PUPPE) if a.get_actor_label() == "V2_Zielpuppe_Kampf_1"][0]


def host():
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], PC) if p.is_locally_controlled()][0]


def bpl(name, *args):
    lib = unreal.get_default_object(DMG_LIB)
    w = worlds()[0]
    try:
        return lib.call_method(name, args + (w,))
    except TypeError:
        return lib.call_method(name, (w,) + args)


def hit(dmg, krit):
    data = bpl("MakeCommonDamageData", dmg, MELEE, krit)
    data = data[-1] if isinstance(data, tuple) else data
    h = host()
    bpl("ApplyAdvancedPointDamage", puppe(worlds()[0]), data, h.get_actor_location(), unreal.HitResult(), None, h)


def zahlen(w):
    return len(unreal.GameplayStatics.get_all_actors_of_class(w, FT))


def start():
    if len(worlds()) < 2:
        err(f"{len(worlds())} Spielwelten, erwartet 2 (Wirt + Gast)")
    p = puppe(worlds()[0])
    st["halt"] = p.get_editor_property("Durability")
    st["ft0"] = [zahlen(w) for w in worlds()]
    sm = p.get_editor_property("StaticMesh")
    if not sm.static_mesh or sm.static_mesh.get_name() != "SM_AshTrainingDummy_001" or not sm.is_visible() or sm.get_editor_property("hidden_in_game"):
        err(f"Puppe zeigt nicht die Strohpuppe: {sm.static_mesh}, sichtbar {sm.is_visible()}, versteckt {sm.get_editor_property('hidden_in_game')}")
    # Wirt vor die Puppe stellen, Blick zur Puppe (für das Bild)
    h = host(); z = p.get_actor_location()
    h.set_actor_location(unreal.Vector(z.x + 120, z.y + 330, z.z + 100), False, True)
    rot = unreal.MathLibrary.find_look_at_rotation(h.get_actor_location(), unreal.Vector(z.x, z.y, z.z + 120))
    h.get_controller().set_control_rotation(rot)
    hit(12.0, False)
    st["krit1"] = p.get_editor_property("AshKrit")


def zweiter():
    hit(14.0, True)


def wackelt():
    for i, w in enumerate(worlds()):
        if not puppe(w).get_editor_property("AshKrit") or st["krit1"]:
            err(f"{'Wirt' if i == 0 else 'Gast'}: kritisch nach Treffer 1 {st['krit1']}, nach Treffer 2 {puppe(w).get_editor_property('AshKrit')}, erwartet False/True")
    unreal.SystemLibrary.execute_console_command(worlds()[0], "HighResShot 1600x900 filename=ZP_Spiel")
    r = puppe(worlds()[0]).get_editor_property("StaticMesh").get_editor_property("relative_rotation")
    print(f"{TAG} Wackeln: Neigung {r.roll:.1f}°")
    if abs(r.roll) < 0.2:
        err("Puppe wackelt nicht")


def nachher():
    for i, w in enumerate(worlds()):
        wer = "Wirt" if i == 0 else "Gast"
        p = puppe(w)
        nr, summe, folge = p.get_editor_property("AshTrefferNr"), p.get_editor_property("AshSummeWert"), p.get_editor_property("AshFolgeTreffer")
        txt = p.get_editor_property("AshSumme")
        text = str(txt.get_editor_property("text"))
        neu = zahlen(w) - st["ft0"][i]
        print(f"{TAG} {wer}: Treffer {nr}, Summe {summe:.0f} aus {folge}, Text „{text}“, versteckt {txt.get_editor_property('hidden_in_game')}, neue Zahlen {neu}")
        if nr != 2 or round(summe) != 26 or folge != 2:
            err(f"{wer}: Treffer {nr}, Summe {summe}, Folge {folge}, erwartet 2 / 26 / 2")
        if text != "Summe 26 · 2 Treffer" or txt.get_editor_property("hidden_in_game"):
            err(f"{wer}: Summen-Text „{text}“ (versteckt {txt.get_editor_property('hidden_in_game')})")
        if neu < 2:
            err(f"{wer}: {neu} schwebende Zahlen, erwartet 2")
    p = puppe(worlds()[0])
    if abs(p.get_editor_property("Durability") - st["halt"]) > 0.01:
        err(f"Haltbarkeit {st['halt']} -> {p.get_editor_property('Durability')}, erwartet unverändert")
    r = p.get_editor_property("StaticMesh").get_editor_property("relative_rotation")
    if abs(r.roll) > 0.01:
        err(f"Puppe steht nach dem Wackeln schief ({r.roll:.2f}°)")


def summe_weg():
    for i, w in enumerate(worlds()):
        if not puppe(w).get_editor_property("AshSumme").get_editor_property("hidden_in_game"):
            err(f"{'Wirt' if i == 0 else 'Gast'}: Summe 3,5 s nach dem letzten Treffer noch sichtbar")
    hit(10.0, False)


def neue_folge():
    for i, w in enumerate(worlds()):
        p = puppe(w)
        if round(p.get_editor_property("AshSummeWert")) != 10 or p.get_editor_property("AshFolgeTreffer") != 1:
            err(f"{'Wirt' if i == 0 else 'Gast'}: neue Folge Summe {p.get_editor_property('AshSummeWert')} aus {p.get_editor_property('AshFolgeTreffer')}, erwartet 10 aus 1")
    print(f"{TAG} neue Folge geprüft")


STEPS = [(8.0, start), (8.3, zweiter), (8.45, wackelt), (9.6, nachher), (12.0, summe_weg), (12.8, neue_folge), (13.3, None)]


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        w = worlds()[0]
        gt = unreal.GameplayStatics.get_time_seconds(w)
        if "gt0" not in st:
            st["gt0"] = gt - st["t"]
        st["t"] = gt - st["gt0"]
    else:
        st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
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


if st["errs"]:
    print(f"{TAG} FAILED ({len(st['errs'])} Fehler)")
else:
    CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
    CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
