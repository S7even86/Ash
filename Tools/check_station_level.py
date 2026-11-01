# Werkzeug-Leiter Task 5: Prüfung Stationsstufen (Play, 2 Spieler, ein Lauf). Stellt auf L_AshTests_V2 weit draußen kurz Stationen
# und Erweiterungen in den Editor (Karte wird nicht gespeichert, danach entfernt) und liest in Server- und Mitspieler-Welt die
# Rezeptliste (CraftingListHandle) jeder Station:
#   A Amboss + Löschtrog + Blasebalg -> Anvil3 · B Amboss allein -> Anvil · C Amboss + nur Blasebalg -> Anvil (Reihenfolge)
#   D Schmelzofen allein -> Furnace (Esse gestrichen 29.10., keine Ofen-Stufen mehr) · E Amboss + Löschtrog -> Anvil2 · danach Löschtrog von A weg (Server) -> A Anvil
# Aufruf (Git Bash): Tools/run_check.sh Tools/check_station_level.py ASH-STATIONCHECK
import json
import unreal

TAG = "ASH-STATIONCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() != "L_AshTests_V2":
    raise RuntimeError(f"{TAG}: L_AshTests_V2 ist nicht geladen")
cls = lambda p: unreal.load_asset(p).generated_class()
ANVIL, FURNACE = cls("/Game/Ash/Items/BP_AshAnvil"), cls("/Game/Ash/Items/BP_AshFurnace")
TROUGH, BELLOWS = (cls(f"/Game/Ash/Items/{n}/BP_Ash{n}") for n in ("QuenchTrough", "Bellows"))
CRAFT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_CraftingComponent").generated_class()
LEVEL = unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshStationLevel").generated_class()
Y, Z = 60000.0, 3000.0
SETUP = {"A": (ANVIL, 0, [(TROUGH, 250), (BELLOWS, -250)], "Anvil3"), "B": (ANVIL, 4000, [], "Anvil"),
         "C": (ANVIL, 8000, [(BELLOWS, 250)], "Anvil"), "D": (FURNACE, 12000, [], "Furnace"),
         "E": (ANVIL, 16000, [(TROUGH, 250)], "Anvil2")}
spawned, errs = [], []


def err(m):
    errs.append(m)
    print(f"{TAG} FEHLER {m}")


with unreal.ScopedEditorTransaction("AshPruefung"):
    for key, (c, x, parts, _) in SETUP.items():
        spawned.append(eas.spawn_actor_from_class(c, unreal.Vector(x, Y, Z)))
        for pc, dx in parts:
            spawned.append(eas.spawn_actor_from_class(pc, unreal.Vector(x + dx, Y, Z)))
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))
st = {"t": 0.0, "i": 0}


def stations(world):
    out = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        loc = a.get_actor_location()
        if abs(loc.y - Y) < 1 and abs(loc.z - Z) < 1 and a.get_class() in (ANVIL, FURNACE, TROUGH, BELLOWS):
            out.setdefault(round(loc.x), []).append(a)
    return out


def read(expect_override=None):
    def f():
        worlds = unreal.EditorLevelLibrary.get_pie_worlds(False)
        if len(worlds) < 2:
            err(f"nur {len(worlds)} Play-Welt(en)")
        for w in worlds:
            server = bool(unreal.GameplayStatics.get_game_mode(w))
            if expect_override and not server:
                continue
            found = stations(w)
            for key, (c, x, _, want) in SETUP.items():
                want = (expect_override or {}).get(key, want)
                st_actor = [a for a in found.get(x, []) if a.get_class() == c]
                if not st_actor:
                    err(f"{key}: Station fehlt in {'Server' if server else 'Mitspieler'}-Welt")
                    continue
                comp = st_actor[0].get_component_by_class(CRAFT)
                row = str(comp.get_editor_property("CraftingListHandle").get_editor_property("row_name"))
                lv = st_actor[0].get_component_by_class(LEVEL)
                row += f" (Stufe {lv.get_editor_property('Level') if lv else 'ohne Bauteil'})"
                ok = row.split(" ")[0] == want
                print(f"{TAG} {key} {'Server' if server else 'Mitspieler'}: {row} (erwartet {want}) {'ok' if ok else ''}")
                if not ok:
                    err(f"{key}: {row} statt {want}")
    return f


def move_trough():
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
        if unreal.GameplayStatics.get_game_mode(w):
            for a in stations(w).get(250, []):
                if a.get_class() == TROUGH:
                    a.set_actor_location(unreal.Vector(250, Y + 5000, Z), False, False)   # Laufzeit-Verschieben, kein set_editor_property


STEPS = [(6.0, read()), (6.5, move_trough), (9.0, read({"A": "Anvil"})), (9.5, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            if spawned:   # Rückgängig nimmt die Prüfobjekte samt Markierung „ungespeichert“ der Karte zurück
                unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")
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
print(f"{TAG} Play gestartet (2 Spieler)")
