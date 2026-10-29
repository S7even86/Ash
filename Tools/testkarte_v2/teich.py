# Testkarte V2: passt das umgezogene Testbecken an den Badeteich (40 × 40 m) an.
# Wasserfläche (BP_WaterPlane) und Schwimm-Volumen werden mittig gesetzt und auf 40 m gestreckt, der alte 30-m-Boden fällt weg
# (der Rohbau hat einen eigenen Grund), und die alte Rampe gibt es danach an allen vier Seiten, an die Wand geschoben.
# Wiederholbar: frühere Zusatz-Rampen (V2_Teich_Rampe_*) werden ersetzt.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/teich.py   → Log ASH-TEICH
import unreal, json, math, pathlib
u = json.loads(pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json").read_text(encoding="utf-8"))
T = u["grundriss"]["raeume"]["wasser"]; MX, MY, HALB = T["x"] * 100, T["y"] * 100, T["b"] * 50
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
log = lambda t: unreal.log(f"ASH-TEICH {t}")
w = ues.get_editor_world()
if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2": log("FAILED Play läuft oder V2 nicht offen")
else:
    teile = {a.get_actor_label(): a for a in eas.get_all_level_actors() if "Umzug/08_Wasser" in str(a.get_folder_path())}
    for a in [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("V2_Teich_Rampe_")]: eas.destroy_actor(a)
    for name in ("AshWater_Test_PV", "AshWater_Test_Optik"):
        a = teile[name]; o, e = a.get_actor_bounds(False); s = a.get_actor_scale3d()
        a.set_actor_location(unreal.Vector(MX, MY, a.get_actor_location().z), False, False)
        a.set_actor_scale3d(unreal.Vector(s.x * HALB / e.x, s.y * HALB / e.y, s.z))
    alt_boden = teile["AshWater_Test_Boden"].get_actor_location()
    eas.destroy_actor(teile["AshWater_Test_Boden"])
    # 29.10. Wasser-Chat: AshWater_Test_Flach steht jetzt fest am Nordufer des Badeteichs (−28, 99) m, 0,4–0,5 m tief – bei einem neuen Lauf dort lassen
    for n in ("AshWater_Test_Mitte", "AshWater_Test_Flach"):        # Prüfpunkte behalten ihren Abstand zur Beckenmitte
        a = teile[n]; p = a.get_actor_location()
        a.set_actor_location(unreal.Vector(MX + p.x - alt_boden.x, MY + p.y - alt_boden.y, p.z), False, False)
    # Rampe an die Nordwand schieben, dann gedreht an die drei anderen Wände kopieren
    r = teile["AshWater_Test_Rampe"]; o, e = r.get_actor_bounds(False); p = r.get_actor_location()
    dx, dy = p.x - alt_boden.x, -(HALB - e.y)          # Abstand zur Mitte: Nordkante der Rampe an der Wand
    r.set_actor_location(unreal.Vector(MX + dx, MY + dy, p.z), False, False)
    for k in (1, 2, 3):
        c = eas.duplicate_actor(r, w, unreal.Vector(0, 0, 0))
        wk = math.radians(90 * k)
        c.set_actor_location(unreal.Vector(MX + dx * math.cos(wk) - dy * math.sin(wk), MY + dx * math.sin(wk) + dy * math.cos(wk), p.z), False, False)
        rot = r.get_actor_rotation(); c.set_actor_rotation(unreal.Rotator(rot.roll, rot.pitch, rot.yaw + 90 * k), False)
        c.set_actor_label(f"V2_Teich_Rampe_{k}"); c.set_folder_path(str(r.get_folder_path()))
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Wasser und Volumen auf {T['b']} m, 4 Ausstiege, gespeichert={ok}")
