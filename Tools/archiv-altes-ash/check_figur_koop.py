"""Koop-Prüfung der Figur (Aufgabe 0, Teil 2; 26.10.): Play mit zwei Fenstern (Host + Gast, PIE_ListenServer) auf L_AshTests_V2. Jede Figur
schickt im Abgleich einmal ihre Figur-Datei per ServerSetzeFigur (Blueprint-Weg; Python-Aufrufe von Ereignissen laufen im Editor nur örtlich).
Host und Gast lesen dieselbe Datei dieses Rechners (vorher Fenster → Ins Tal, z. B. check_figur_instal.py). Erwartet überall: Wahl (13 Felder)
und Name aus der Datei – beim Server an der Gast-Figur (Server-Aufruf), beim Gast an der Host-Figur (Replikation) und an der eigenen (OnRep).
Stellt die Play-Einstellungen danach zurück. Aufruf: bash Tools/run_check.sh Tools/check_figur_koop.py ASH-KOOP   (Editor offen, kein Play)
Letzte Zeile: ASH-KOOP PASSED | FAILED (n Fehler)"""
import csv
import json

import unreal

TAG = "ASH-KOOP"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
TEILE = {r["row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8"))}
GROOMS_KOPF = {(g["kopf"], g["groom"]): g["asset"] for g in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8"))}
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    les.load_level(MAP)
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "i": 0, "errs": [], "gesendet": None, "fertig": False, "letzte": -1}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def figur_von(p):
    return next((c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("AC_AshFigur")), None) if p else None


def pawns(w):
    return list(unreal.GameplayStatics.get_all_actors_of_class(w, PC))


def eigener(w):
    return next((p for p in pawns(w) if p.is_locally_controlled()), None)


def fremder(w):
    return next((p for p in pawns(w) if not p.is_locally_controlled()), None)


def bereit():
    ws = worlds()
    if len(ws) < 2:
        print(f"{TAG} warte: {len(ws)} Welt(en)"); return False
    for name, w in (("Server", ws[0]), ("Gast", ws[1])):
        ps = pawns(w)
        if len(ps) < 2 or any(figur_von(p) is None for p in ps):
            print(f"{TAG} warte: {name} hat {len(ps)} Figuren"); return False
    return True


def senden():
    # Python-Aufrufe von Ereignissen laufen im Editor immer örtlich (Skript-Schutz, GAllowActorScriptExecutionInEditor) – darum kein
    # ServerSetzeFigur aus Python. Der Abgleich jeder Figur schickt die Figur-Datei selbst (Blueprint-Weg, echter Server-Aufruf);
    # Host und Gast lesen dieselbe Datei dieses Rechners, erwartet ist also überall ihr Inhalt.
    r = figur_von(eigener(worlds()[0])).call_method("LadeFigurDatei")
    st["datei"] = [str(x) for x in r[0]]; st["name"] = str(r[1])
    if len(st["datei"]) < 13 or not st["name"]:
        raise RuntimeError(f"Figur-Datei unvollständig: {st['datei']} {st['name']!r} (vorher Fenster → Ins Tal laufen lassen)")
    st["gesendet"] = st["t"]
    print(f"{TAG} Figur-Datei: {st['datei'][:3]}…, Name {st['name']!r}; warte auf die Abgleiche")


def pruefe_figur(wo, p, soll, name):
    ac = figur_von(p)
    wahl = [str(x) for x in ac.get_editor_property("Wahl")]
    if wahl != soll:
        err(f"{wo}: Wahl {wahl} ≠ {soll}")
    fn = str(ac.get_editor_property("FigurName"))
    if fn != name:
        err(f"{wo}: FigurName {fn!r} ≠ {name!r}")
    face = next((c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "MH_Face"), None)
    m = face.get_editor_property("skeletal_mesh_asset") if face else None
    kn = soll[0].split("_")[-1]
    if not m or kn not in m.get_name():
        err(f"{wo}: Gesicht {m.get_name() if m else None}, erwartet {kn}")
    grooms = {c.get_name(): c.get_editor_property("groom_asset") for c in p.get_components_by_class(unreal.GroomComponent)}
    z = TEILE.get(soll[2]); g = grooms.get("MH_Hair")
    if z is None or not z["asset"]:
        if g is not None: err(f"{wo}: Haar sollte leer sein, ist {g.get_name()}")
    else:
        erwartet = GROOMS_KOPF.get((soll[0], soll[2]), z["asset"]).split("/")[-1].split(".")[0]
        if not g or g.get_name() != erwartet: err(f"{wo}: Haar {g.get_name() if g else None}, erwartet {erwartet}")
    print(f"{TAG} {wo}: Wahl ok={wahl == soll}, Name {fn!r}, Gesicht {m.get_name() if m else None}, Haar {g.get_name() if g else None}")


def pruefen():
    ws = worlds()
    d, n = st["datei"], st["name"]
    pruefe_figur("Server, Gast-Figur (Server-Aufruf vom Gast)", fremder(ws[0]), d, n)
    pruefe_figur("Server, Host-Figur", eigener(ws[0]), d, n)
    pruefe_figur("Gast, Host-Figur (Replikation)", fremder(ws[1]), d, n)
    pruefe_figur("Gast, eigene Figur (Replikation zurück)", eigener(ws[1]), d, n)



def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0:
        return
    st["t"] += dt
    if st["fertig"]:
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    try:
        if st["gesendet"] is None:
            if st["t"] > 240:
                err("Figuren nach 4 min nicht bereit"); st["fertig"] = True; les.editor_request_end_play(); return
            if st["t"] > 15 and int(st["t"]) % 5 == 0 and st["letzte"] != int(st["t"]):
                st["letzte"] = int(st["t"]); st["i"] = 1
                if bereit():
                    senden()
        elif st["t"] - st["gesendet"] > 6.0:
            pruefen(); st["fertig"] = True; les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}"); st["fertig"] = True; les.editor_request_end_play()


# zwei verbundene Fenster nur für den Lauf (Muster check_combat.py)
CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
