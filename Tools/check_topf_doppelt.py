# Prüfung Kochtopf (Kapitel 16, 31.10.): Feuer ohne Topf: Bauen erlaubt. Feuer mit Topf: zweiter Topf gesperrt. Ablauf im Play (nur Wirt, kein Tastendruck): ein neuer Topf als Vorschau weit weg gespawnt.
# Urteil: ASH-TOPFCHECK PASSED / FAILED (n Fehler). Aufruf: bash Tools/run_check.sh Tools/check_topf_doppelt.py ASH-TOPFCHECK   (L_AshTests_V2 offen, kein Play)
import unreal

TAG = "ASH-TOPFCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
TOPF = unreal.load_asset("/Game/Ash/Items/CookingPot/BP_AshCookingPot").generated_class()
FEUER = unreal.load_asset("/Game/Ash/Items/BP_AshCampfire").generated_class()
fehler = []
st = {"t": 0.0, "fertig": False}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
with unreal.ScopedEditorTransaction("AshPruefung"):   # Rückgängig nach dem Lauf nimmt auch die Markierung „ungespeichert“ der Karte zurück
    probe = eas.spawn_actor_from_class(TOPF, unreal.Vector(0, 0, 90000))
    probe.set_actor_label("ASH_TOPFCHECK_Probe")


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def pruefen():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    feuer = unreal.GameplayStatics.get_all_actors_of_class(w, FEUER)
    toepfe = unreal.GameplayStatics.get_all_actors_of_class(w, TOPF)
    mit = [f for f in feuer if any((t.get_actor_location() - f.get_actor_location()).length() < 60 for t in toepfe)]
    ohne = [f for f in feuer if f not in mit]
    print(f"{TAG} {len(feuer)} Feuer, {len(mit)} mit Topf")
    vorschau = toepfe[0]
    if ohne:
        soll(vorschau.call_method("CheckBuildStatus", (ohne[0],)) is True, "Feuer ohne Topf: bauen erlaubt")
    if mit:
        neu = next(a for a in toepfe if a.get_actor_label() == "ASH_TOPFCHECK_Probe")   # steht für die Bau-Vorschau
        soll(neu.call_method("CheckBuildStatus", (mit[0],)) is False, "Feuer mit Topf: zweiter Topf gesperrt")
        soll(neu.call_method("CheckBuildStatus", (ohne[0],)) is True, "zweiter Topf: freies Feuer erlaubt")
    soll(bool(ohne) or bool(mit), "Feuer gefunden")


def takt(dt):
    try:
        st["t"] += dt
        if not st["fertig"] and st["t"] > 8.0:
            st["fertig"] = True
            pruefen()
            les.editor_request_end_play()
        if st["fertig"] and not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")
            print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler)")
    except Exception as e:
        fehler.append(str(e))
        print(f"{TAG} FEHLER Ausnahme: {e}")
        st["fertig"] = True
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} gestartet")
