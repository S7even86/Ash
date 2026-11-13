"""ed57: Bildsatz Hauptmenü-Welt (Karte L_AshLobby wird nur geladen, nie gespeichert). Nur lesen und fotografieren.
Aufruf: python Tools/ed57_lobby.py <szene[,szene...]|alle> [--groessen 1024x768,...] [--de]
Szenen: landing hauptmenue worlds newworld backups characters aussehen_face aussehen_full coop_0 coop_1 coop_2 settings_0..settings_6 lager meldung"""
import sys
sys.path.insert(0, "G:/Game/Tools")
import time
import ed57_lib as L

HM = "E.main(w)"
SZENEN = {
    "landing": ("E.zu(w); E.lob(w).call_method('HmLanding', (True,))", ""),
    "hauptmenue": ("E.zu(w)", ""),
    "worlds": ("E.zu(w); E.main(w).call_method('WorldsAuf')", ""),
    "newworld": ("E.zu(w); E.main(w).call_method('WorldsAuf')", "E.seite(w,'WBP_AshWorlds').call_method('HmNeuAuf')"),
    "backups": ("E.zu(w); E.main(w).call_method('WorldsAuf')", "E.seite(w,'WBP_AshWorlds').call_method('HmSicherungenAuf')"),
    "characters": ("E.zu(w); E.main(w).call_method('CharactersAuf')", ""),
    "coop_0": ("E.zu(w); E.main(w).call_method('KoopAuf')", "E.seite(w,'WBP_AshCoop').call_method('ReiterZeigen',(0,))"),
    "coop_1": ("E.zu(w); E.main(w).call_method('KoopAuf')", "E.seite(w,'WBP_AshCoop').call_method('ReiterZeigen',(1,))"),
    "coop_2": ("E.zu(w); E.main(w).call_method('KoopAuf')", "E.seite(w,'WBP_AshCoop').call_method('ReiterZeigen',(2,))"),
}
PICK = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
for nm, fn in (("aussehen_full", "FensterFigur"), ("aussehen_face", "FensterGesicht")):
    arg = "(False,)" if nm.endswith("full") else "(True,)"
    SZENEN[nm] = ("E.zu(w); E.main(w).call_method('CharactersAuf'); import time; time.sleep(2); E.seite(w,'WBP_AshCharacters').call_method('HmAussehen'); time.sleep(4)",
                  f"E.seite(w,PICK).call_method({fn!r}, {arg})".replace("PICK", repr(PICK)))
SZENEN["meldung"] = ("E.zu(w); E.main(w).call_method('WorldsAuf')", "", "E.seite(w,'WBP_AshWorlds').call_method('HmKeinChar')")
SZENEN["lager"] = ("E.zu(w); E.main(w).call_method('KoopAuf'); import time; time.sleep(3); E.seite(w,'WBP_AshCoop').call_method('HmSitzungStart', ('Test World', 4, 1)); time.sleep(6); "
                   "lc = unreal.GameplayStatics.get_player_controller(w,0).get_component_by_class(unreal.load_class(None,'/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C')); lc.call_method('Start Host Countdown', ('L_AshWorld', 90))", "")
for i in range(7):
    SZENEN[f"settings_{i}"] = ("E.zu(w); E.main(w).call_method('EinstellungenAuf')", f"E.seite(w,'WBP_AshSettings').call_method('ReiterZeigen',({i},))")


def main():
    args = sys.argv[1:]
    namen = args[0].split(",") if args else ["hauptmenue"]
    if namen == ["alle"]:
        namen = list(SZENEN)
    groessen = L.GROESSEN
    if "--groessen" in args:
        groessen = args[args.index("--groessen") + 1].split(",")
    de = "--de" in args
    L.take_lock("lobby")
    m = alt = None
    try:
        L.editor("import unreal"+"\n"+"if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(): raise RuntimeError('Karte ungespeichert')"+"\n"
                 "M = '/Game/Ash/World/Maps/L_AshLobby'"+"\n"+"if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0] != M: unreal.EditorLoadingAndSavingUtils.load_map(M)"+"\n", 240)
        time.sleep(3)
        m, alt = L.play_start(1280, 720, 6)
        time.sleep(4)
        if de:
            L.ed("unreal.InternationalizationLibrary.set_current_culture('de', False)")
            time.sleep(1)
        for n in namen:
            print(f"== {n}", flush=True)
            try:
                oeffnen, nachher, *rest = SZENEN[n]
                L.ed(oeffnen)
                time.sleep(2.0)
                if nachher:
                    L.ed(nachher)
                    time.sleep(1.5)
                L.aufnahme(n, groessen, de=de, dateiname="pruef_lobby" + ("_de" if de else ""), nach=(rest[0] if rest else None), warte=(0.6 if rest else 1.5))
            except Exception as e:
                print(f"  FEHLER {n}: {str(e)[-600:]}", flush=True)
            try:
                L.ed("E.zu(w)")
            except Exception as e:
                print("  zu:", str(e)[-200:])
    finally:
        if de:
            try:
                L.ed("unreal.InternationalizationLibrary.set_current_culture('en', False)")
            except Exception as e:
                print("Kultur zurück:", e)
        L.play_stop(m, alt)
        L.free_lock()


if __name__ == "__main__":
    main()
