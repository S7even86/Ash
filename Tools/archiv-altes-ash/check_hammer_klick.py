# Prüfung „Hammer-Menü per Klick“ (S7even 10.10., Tools/fix_mallet_toggle.mjs): im Play (Testkarte, 1 Spieler) steht ein gebautes
# Holzfundament vor dem Spieler; der Blick wird darauf gerichtet. Erster Aufruf von TryOpenMalletMenu_Client (= Rechtsklick drücken)
# öffnet das Hammer-Menü, es bleibt nach 1,5 s offen (Loslassen schließt nicht mehr); zweiter Aufruf schließt es.
# 10.10. abends (Handtest S7even g8-hammer: „nochmal Rechtsklick schließt es nicht“): das offene Menü fängt die Maus ab; neu schließt
# UI_MalletMenu.OnPreviewMouseButtonDown bei rechter Taste über CloseSubMenu_BPI – hier geprüft, dass dieser Aufruf das Menü schließt.
# Aufruf: Tools/run_check.sh Tools/check_hammer_klick.py ASH-HAMMERCHECK   (Editor offen, kein Play, Karte L_AshTests_V2)
import json
import unreal

TAG = "ASH-HAMMERCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: bitte erst {MAP} laden")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
DT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
FOUND = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Modular/BP_Building_Foundation").generated_class()
PM = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent").generated_class()
errs, st = [], {"t": 0.0, "i": 0, "actors": []}


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def spawn():
    for a in [a for a in eas.get_all_level_actors() if "AshPruefHammer" in [str(t) for t in a.tags]]:
        eas.destroy_actor(a)
    starts = [a for a in eas.get_all_level_actors() if a.get_class().get_name() == "PlayerStart"]
    if not starts:
        raise RuntimeError(f"{TAG}: kein PlayerStart")
    p = starts[0].get_actor_location()
    f = starts[0].get_actor_forward_vector()
    a = eas.spawn_actor_from_class(FOUND, unreal.Vector(p.x + f.x * 350.0, p.y + f.y * 350.0, p.z - 95.0), unreal.Rotator(0, 0, 0))
    a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=DT, row_name="Building_Modular_Foundation"))
    a.set_editor_property("Built", True)
    a.tags = [unreal.Name("AshPruefHammer")]
    st["actors"].append(a)


def cleanup():
    if st["actors"]:   # Rückgängig nimmt die Prüfobjekte samt Markierung „ungespeichert“ der Karte zurück
        unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))


def world():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(world(), 0)


def is_open():
    return bool(pc().get_hud().get_editor_property("HUD").get_editor_property("MalletMenuIsOpen"))


def stellen():
    # V2 hat zwei Startpunkte: Spieler immer 3,5 m vor das Fundament (Seite −x), sonst zielt er schräg über Brunnen und Bänke
    found = unreal.GameplayStatics.get_all_actors_with_tag(world(), unreal.Name("AshPruefHammer"))
    if found:
        z = found[0].get_actor_location()
        pc().get_controlled_pawn().set_actor_location(unreal.Vector(z.x - 350.0, z.y, z.z + 95.0), False, True)


def aim():
    found = unreal.GameplayStatics.get_all_actors_with_tag(world(), unreal.Name("AshPruefHammer"))
    if not found:
        err("Prüf-Fundament fehlt im Play"); return
    cam = unreal.GameplayStatics.get_player_camera_manager(world(), 0).get_camera_location()
    target = found[0].get_actor_location()
    pc().set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cam, target))


def toggle(label):
    def f():
        pms = pc().get_components_by_class(PM)
        if not pms:
            err("BP_PlayerManagerComponent fehlt am Controller"); return
        pms[0].call_method("TryOpenMalletMenu_Client")
        print(f"{TAG} {label}")
    return f


def close_by_menu():
    # 10.10. abends: was der neue OnPreviewMouseButtonDown des offenen Menüs bei Rechtsklick tut (CloseSubMenu_BPI am Spieler);
    # einen echten Mausklick kann SlateInspector nicht auslösen (nur Tasten) – den bestätigt der Handtest g8-hammer
    pc().call_method("CloseSubMenu_BPI")
    print(f"{TAG} Rechtsklick im offenen Menü (CloseSubMenu_BPI)")


def expect(want, label):
    def f():
        got = is_open()
        print(f"{TAG} {label}: Menü offen = {got}")
        if got != want:
            err(f"{label}: Menü offen = {got}, erwartet {want}")
    return f


STEPS = [(3.5, stellen), (4.0, aim), (4.5, expect(False, "vorher")), (5.0, toggle("Rechtsklick 1")), (6.5, expect(True, "nach Klick 1 (1,5 s später)")),
         (7.0, toggle("Rechtsklick 2")), (8.0, expect(False, "nach Klick 2")),
         (8.5, toggle("Rechtsklick 3 (wieder auf)")), (9.5, close_by_menu), (10.5, expect(False, "nach Rechtsklick im Menü")), (11.0, None)]


def tick(dt_):
    st["t"] += dt_
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cleanup()
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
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


with unreal.ScopedEditorTransaction("AshPruefung"):
    spawn()
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
