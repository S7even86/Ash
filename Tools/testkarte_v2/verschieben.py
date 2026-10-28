# Testkarte V2: schiebt die umgezogenen Gruppen (Ordner V2/Umzug/...) von ihren alten Zielen (umzug.json › ziele_alt)
# auf die neuen (› ziele), ohne neu zu kopieren – so bleiben Änderungen anderer Chats an den Kopien erhalten
# (z. B. die Ash-Beete im Bauernhof). Danach wird ziele_alt in umzug.json auf ziele gesetzt, damit ein zweiter Lauf nichts tut.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/verschieben.py   → Log ASH-VERSCHIEBEN
import unreal, json, pathlib
P = pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json")
u = json.loads(P.read_text(encoding="utf-8"))
alt, neu, namen = u["ziele_alt"], u["ziele"], u["raeume"]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
log = lambda t: unreal.log(f"ASH-VERSCHIEBEN {t}")

def ordnerteil(raum):
    i = list(namen).index(raum)
    return f"V2/Umzug/{i:02d}_{namen[raum].replace('frei: ', '').split(',')[0].replace(' ', '_')}/"
versatz = {}                                   # Weltordner → (dx, dy) in Metern
for raum, z in neu.items():
    if raum in ("_info", "einzeln"): continue
    if isinstance(z, dict):
        for g, p in z.items():
            a = alt[raum][g]; versatz[ordnerteil(raum) + g.replace("/", "_")] = (p[0] - a[0], p[1] - a[1])
    else:
        a = alt[raum]; versatz[ordnerteil(raum) + "alles"] = (z[0] - a[0], z[1] - a[1])
einzeln = {l: (p[0] - alt["einzeln"][l][0], p[1] - alt["einzeln"][l][1]) for l, p in neu["einzeln"].items()}

w = ues.get_editor_world()
if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2": log("FAILED Play läuft oder V2 nicht offen")
else:
    zahl, ohne = 0, set()
    for a in eas.get_all_level_actors():
        o = str(a.get_folder_path())
        if not o.startswith("V2/Umzug/"): continue
        d = einzeln.get(a.get_actor_label()) if o.endswith("/einzeln") else versatz.get(o)
        if d is None: ohne.add(o); continue
        if d == (0, 0): continue
        p = a.get_actor_location()
        a.set_actor_location(unreal.Vector(p.x + d[0] * 100, p.y + d[1] * 100, p.z), False, False); zahl += 1
    ok = les.save_current_level()
    if ok and not ohne:
        u["ziele_alt"] = json.loads(json.dumps(neu)); P.write_text(json.dumps(u, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    log(f"{'PASSED' if ok and not ohne else 'FAILED'} {zahl} Teile verschoben, Ordner ohne Ziel={sorted(ohne)}, gespeichert={ok}")
