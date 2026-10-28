# Testkarte V2, Aufgabe 4: kopiert die Inhalte der alten L_AshTests in die Räume von L_AshTests_V2.
# Die alte Karte wird kurz als Unter-Ebene geladen, ihre Teile werden kopiert (nicht verschoben) und die Unter-Ebene
# wieder entfernt. L_AshTests selbst wird nie gespeichert. Ziele je Raum und Ordner: umzug.json › ziele.
# Bricht ab, wenn Play läuft, eine Karte ungespeichert ist, V2 nicht offen ist oder schon Teile umgezogen sind.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/umziehen.py   → Log ASH-UMZUG
import unreal, json, re, collections, pathlib
TAG, ALT = "ASH-UMZUG", "/Game/Ash/Dev/Maps/L_AshTests"
u = json.loads(pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json").read_text(encoding="utf-8"))
regeln = [(re.compile(m), r) for m, r, _ in u["regeln"]]
ziele, namen = u["ziele"], u["raeume"]
log = lambda t: unreal.log(f"{TAG} {t}")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

def abbruch(w):
    if ues.get_game_world() or not w: return "Play läuft"
    if w.get_name() != "L_AshTests_V2": return f"offen ist {w.get_name()}, nicht L_AshTests_V2"
    if [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: return "ungespeicherte Karte"
    if any(str(a.get_folder_path()).startswith("V2/Umzug") for a in eas.get_all_level_actors()): return "Umzug ist schon gelaufen"

def gruppe(ordner):
    return re.sub(r"/Schilder$", "", ordner) if ordner else "None"

def umziehen(w):
    ordnernr = {k: i for i, k in enumerate(namen)}
    st = unreal.EditorLevelUtils.add_level_to_world(w, ALT, unreal.LevelStreamingAlwaysLoaded)
    alt = st.get_loaded_level()
    try:
        les.set_current_level_by_name("L_AshTests_V2")
        teile = collections.defaultdict(list)          # (raum, gruppe) → Actors
        einzeln = []
        for a in eas.get_all_level_actors():
            if a.get_level() != alt: continue
            o = str(a.get_folder_path()) or "None"; l = a.get_actor_label()
            raum = next((r for m, r in regeln if m.search(f"{o}/{l}")), None)
            if raum in (None, "weg", "neu", "klaeren"): continue
            if l in ziele["einzeln"]: einzeln.append((a, raum)); continue
            ziel = ziele.get(raum)
            teile[(raum, gruppe(o) if isinstance(ziel, dict) else "*")].append(a)
        zahl = 0
        def kopieren(liste, raum, ziel, unterordner):
            nonlocal zahl
            xs = [a.get_actor_location().x for a in liste]; ys = [a.get_actor_location().y for a in liste]
            versatz = unreal.Vector(ziel[0] * 100 - (min(xs) + max(xs)) / 2, ziel[1] * 100 - (min(ys) + max(ys)) / 2, 0)
            alte_namen = [a.get_actor_label() for a in liste]
            neu = eas.duplicate_actors(liste, w, versatz)
            ordner = f"V2/Umzug/{ordnernr[raum]:02d}_{namen[raum].replace('frei: ', '').split(',')[0].replace(' ', '_')}/{unterordner}"
            for a, n in zip(neu, alte_namen):
                a.set_actor_label(n); a.set_folder_path(ordner)
            zahl += len(neu)
            log(f"{namen[raum]} · {unterordner}: {len(neu)} Teile, Versatz {versatz.x / 100:.0f} / {versatz.y / 100:.0f} m")
        for (raum, g), liste in sorted(teile.items()):
            ziel = ziele[raum] if g == "*" else ziele[raum].get(g)
            if ziel is None: log(f"FEHLT Ziel für {raum} / {g}, {len(liste)} Teile nicht kopiert"); continue
            kopieren(liste, raum, ziel, g.replace("/", "_") if g != "*" else "alles")
        for a, raum in einzeln:
            kopieren([a], raum, ziele["einzeln"][a.get_actor_label()], "einzeln")
        return zahl
    finally:
        unreal.EditorLevelUtils.remove_level_from_world(alt)

w = ues.get_editor_world()
grund = abbruch(w)
if grund: log(f"FAILED abgebrochen, nichts verändert: {grund}")
else:
    n = umziehen(w)
    dirty_alt = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if "L_AshTests_V2" not in p.get_name()]
    ok = les.save_current_level()
    log(f"{'PASSED' if ok and n else 'FAILED'} {n} Teile kopiert, V2 gespeichert={ok}, alte Karte unberührt={not dirty_alt} {dirty_alt}")
