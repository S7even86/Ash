"""Play-Prüfung Fenster -> „Ins Tal“ -> Figur im Tal gleich (Handtest Punkt 9, Teil 1). Lädt L_AshMainMenu, Play, öffnet „Neues Spiel“,
schaltet Zeilen um (Kopf 2, Haut Blass, Haar Kahl, Haarfarbe Dunkelbraun, Bart Rasiert, Brauen Dicht, Augen Haselnuss, Narbe Braue),
merkt sich die Wahl, klickt „Ins Tal“ (StartGame: Spielstand „New Game“ + Weltwechsel in PIE) und prüft nach dem Laden an der
Spielfigur: AC_AshFigur.Wahl Felder 0–7 = Fensterwahl, Gesichts-Mesh K2, Haar leer, Bart leer, Brauen Dense; Figur-Datei trägt dieselbe Wahl.
Achtung: StartGame schreibt den Spielstand „New Game“ – vorher sichern (run-Skript legt Ash/Saved/SaveGames_Sicherung an).
Aufruf: bash Tools/run_check.sh Tools/check_figur_instal.py ASH-INSTAL   (Editor offen, kein Play; Weltwechsel dauert, bis 4 min)
Letzte Zeile: ASH-INSTAL PASSED | FAILED (n Fehler)"""
import csv
import os

import unreal

TAG = "ASH-INSTAL"
TEILE = {r["row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8"))}
GROOMS_KOPF = {(g["kopf"], g["groom"]): g["asset"] for g in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8"))}
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
KARTE = "/Game/Ash/World/Maps/L_AshMainMenu"
map_before = ED.get_editor_world().get_path_name().split(".")[0]
MAIN_CLS = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu").generated_class()
st = {"t": 0.0, "i": 0, "errs": [], "wahl": None, "gestartet": None, "fertig": False}
SCHRITTE = [(0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (6, 1), (7, 1), (8, 1)]   # (Zeile, Richtung)


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def worlds():
    return list(unreal.EditorLevelLibrary.get_pie_worlds(False))


def world():
    return sorted(worlds(), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def figur_von(p):
    return next((c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("AC_AshFigur")), None) if p else None


def s_open():
    ws = [w for w in unreal.WidgetLibrary.get_all_widgets_of_class(world(), MAIN_CLS, False) if w.is_in_viewport()]
    if not ws:
        err("Hauptmenü nicht im Viewport"); return
    st["main"] = ws[0]
    ws[0].call_method("MenuChosen", (unreal.Name("New"),))


def s_waehlen():
    p = st["main"].get_editor_property("Pick")
    for zeile, richtung in SCHRITTE:
        p.call_method("FigurWechsel", (zeile, richtung))
    st["wahl"] = [str(x) for x in p.get_editor_property("FigurWahl")]
    p.get_editor_property("NameFeld").set_text(unreal.Text("Ragnar"))   # Namensfeld (26.10.): kommt über die Figur-Datei ins Tal
    print(f"{TAG} Fensterwahl: {st['wahl']}, Name Ragnar")


def s_go():
    p = st["main"].get_editor_property("Pick")
    p.call_method("ClickGo")
    st["gestartet"] = st["t"]
    print(f"{TAG} Ins Tal geklickt")


def s_pruefen():
    # wird ab 20 s nach dem Klick alle 5 s versucht, bis die Spielwelt mit Figur und AC_AshFigur steht (höchstens ~4 min)
    try:
        w = world()
        name = w.get_name()
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        p = pc.get_controlled_pawn() if pc else None
        ac = figur_von(p)
        if "MainMenu" in name or ac is None:
            print(f"{TAG} warte: Welt {name}, Figur {p.get_name() if p else None}, AC {ac is not None}")
            return False
        wahl = [str(x) for x in ac.get_editor_property("Wahl")]
        if len(wahl) < 8:
            z = tuple(p.get_editor_property(k) for k in ("HairTypeIndex", "HairColorIndex", "PantsColorIndex", "SkinColorIndex"))
            print(f"{TAG} warte: Wahl {wahl}, ESRPG-Zahlen {z}, LetzteKodierung {[int(x) for x in ac.get_editor_property('LetzteKodierung')]}")
            return False
        print(f"{TAG} Welt {name}, Figur {p.get_name()}, Wahl {wahl[:8]}")
        soll = st["wahl"][:8]
        if wahl[:8] != soll:
            err(f"Wahl im Tal {wahl[:8]} ≠ Fenster {soll}")
        # Erwartung aus der Fensterwahl (das Fenster startet mit der zuletzt gespeicherten Figur, nicht mit der Standardfigur)
        face = next((c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "MH_Face"), None)
        m = face.get_editor_property("skeletal_mesh_asset") if face else None
        kopf = soll[0]; kn = kopf.split("_")[-1]
        if not m or kn not in m.get_name():
            err(f"Gesicht {m.get_name() if m else None}, erwartet {kn}")
        grooms = {c.get_name(): c.get_editor_property("groom_asset") for c in p.get_components_by_class(unreal.GroomComponent)}
        for comp, feld in (("MH_Hair", 2), ("MH_Beard", 4), ("MH_Eyebrows", 6)):
            z = TEILE.get(soll[feld]); g = grooms.get(comp)
            if z is None or not z["asset"]:
                if g is not None: err(f"{comp}: sollte leer sein ({soll[feld]}), ist {g.get_name()}")
            else:
                erwartet = GROOMS_KOPF.get((kopf, soll[feld]), z["asset"]).split("/")[-1].split(".")[0]
                if not g or g.get_name() != erwartet: err(f"{comp}: {g.get_name() if g else None}, erwartet {erwartet} ({soll[feld]})")
        r = ac.call_method("LadeFigurDatei")
        datei = [str(x) for x in r[0]] if r and len(r) >= 1 else []
        if datei[:8] != soll:
            err(f"Figur-Datei {datei[:8]} ≠ Fenster {soll}")
        if r and len(r) > 1 and str(r[1]) != "Ragnar":
            err(f"Figur-Datei Name {str(r[1])!r}, erwartet 'Ragnar'")
        fn = str(ac.get_editor_property("FigurName"))
        if fn != "Ragnar":
            err(f"Figur im Tal FigurName {fn!r}, erwartet 'Ragnar' (Abgleich lädt die Datei)")
        print(f"{TAG} Figur-Datei: {datei}, gefunden {r[2] if r and len(r) > 2 else '?'}")
        return True
    except Exception as e:
        print(f"{TAG} warte: {str(e)[:100]}")
        return False


def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0:
        return
    st["t"] += dt
    if st["fertig"]:
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            if ED.get_editor_world().get_path_name().split(".")[0] != map_before:
                les.load_level(map_before)
                print(f"{TAG} Karte zurück: {map_before}")
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    if st["gestartet"] is not None:
        if st["t"] - st["gestartet"] > 240:
            err("Spielwelt nach 4 min nicht bereit"); st["fertig"] = True; les.editor_request_end_play(); return
        if st["t"] - st["gestartet"] > 20 and int(st["t"]) % 5 == 0 and st.get("letzte") != int(st["t"]):
            st["letzte"] = int(st["t"])
            if s_pruefen():
                st["fertig"] = True
                les.editor_request_end_play()
        return
    steps = [(8.0, s_open), (11.0, s_waehlen), (13.0, s_go)]
    if st["i"] >= len(steps):
        return
    tt, fn = steps[st["i"]]
    if st["t"] < tt:
        return
    st["i"] += 1
    try:
        fn()
    except Exception as e:
        err(f"Ausnahme in Schritt {st['i']}: {e}")


if ED.get_editor_world().get_path_name().split(".")[0] != KARTE:
    les.load_level(KARTE)
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
