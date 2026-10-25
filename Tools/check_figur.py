"""Play-Prüfung Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md). Muster Tools/check_kleidung.py.
Teile (jeder Teil ein eigener Play-Lauf):
  teile          – SetzeFigurLokal mit Testwahl -> Kopf, Grooms, Bindung, Haut-/Haar-/Augen-Parameter an der Figur; Haar_Keins -> Groom leer.
  unbekannt      – unbekannte Zeilennamen -> Standard (K1, erstes Haar mit Asset), keine Fehlerzeile mit AshFigur im Protokoll.
  ich_sicht      – Ich-Sicht an, nach Anwenden Kopf und Grooms unsichtbar, Körper sichtbar.
  datei          – SpeichereFigurDatei -> Ash/Saved/SaveGames/AshFigur.sav; LadeFigurDatei liefert dieselben Werte.
  name           – NamePruefen kürzt auf 16 Zeichen, entfernt Umbrüche; leer -> Spielername.
  respawn        – Figur-Datei -> Start -> Figur gesetzt (BeginPlay-Weg); Tod -> Wiedererscheinen -> gleiche Figur ohne erneutes Senden.
  koop           – zwei Fenster: Gast-Figur beim Host, Host-Figur beim Gast (siehe Plan Aufgabe 4 Schritt 5).
  koop_ohne_datei– Gast ohne Datei -> Standardfigur, AshFigurGesetzt false, keine Fehler.
  koop_spaet     – Host setzt Figur, Gast tritt danach bei -> Gast sieht die Host-Figur.
Aufruf: ue_remote.py "G:/Game/Tools/check_figur.py <Teil>" --project Ash --timeout 240   (Editor offen, kein Play; startet Play selbst)
  oder bash Tools/run_check.sh "Tools/check_figur.py <Teil>" ASH-FIGURCHECK
Letzte Zeile: ASH-FIGURCHECK PASSED <Teil> | FAILED <Teil> (n Fehler)"""
import csv
import os
import sys

import unreal

TAG = "ASH-FIGURCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "teile"
FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz"]
TEILE = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")))
FARBEN = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_farben.csv", encoding="utf-8")))
SAVE = "G:/Game/Ash/Saved/SaveGames/AshFigur.sav"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def pawn():
    return unreal.GameplayStatics.get_player_controller(world(), 0).get_controlled_pawn()


def figur(p=None):
    """Bauteil AC_AshFigur der Figur."""
    p = p or pawn()
    return next((c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("AC_AshFigur")), None)


def teil(name, p=None):
    p = p or pawn()
    return next((c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def wahl(**felder):
    """Wahl-Liste in Feldfolge, nicht genannte Felder leer."""
    return [unreal.Name(felder.get(f, "")) for f in FELDER]


def zeile(row):
    return next((r for r in TEILE if r["row"] == row), None) or next((r for r in FARBEN if r["row"] == row), None)


def name_of(path):
    return path.split("/")[-1].split(".")[0] if path else None


def nicht_gebaut(was):
    def f():
        err(f"{was}: noch nicht gebaut (Plan Aufgabe offen)")
    return f


# ---- Teile ---------------------------------------------------------------------------------------------------------
if PART == "teile":
    STEPS = [(6.0, nicht_gebaut("teile")), (6.5, None)]
elif PART == "unbekannt":
    STEPS = [(6.0, nicht_gebaut("unbekannt")), (6.5, None)]
elif PART == "ich_sicht":
    STEPS = [(6.0, nicht_gebaut("ich_sicht")), (6.5, None)]
elif PART == "datei":
    STEPS = [(6.0, nicht_gebaut("datei")), (6.5, None)]
elif PART == "name":
    STEPS = [(6.0, nicht_gebaut("name")), (6.5, None)]
elif PART == "respawn":
    STEPS = [(6.0, nicht_gebaut("respawn")), (6.5, None)]
elif PART in ("koop", "koop_ohne_datei", "koop_spaet"):
    STEPS = [(6.0, nicht_gebaut(PART)), (6.5, None)]
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART}")


def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0:
        return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} {PART} ({len(st['errs'])} Fehler)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet {PART}")
