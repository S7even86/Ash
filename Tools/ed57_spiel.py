"""ed57: Bildsatz Spiel-Fenster auf L_AshTests (Karte nur laden, nie speichern). Nur lesen und fotografieren.
Aufruf: python Tools/ed57_spiel.py <szene[,..]|alle> [--groessen a,b] [--de]
Szenen: hud_leer hud_warnung schnellleiste inventar kiste herstellen karte pause speichern hilfe chat
Öffnen wie in ash_fenster_pruefung.py (echte Tasten per MCP, goto/PRE von dort). Prüf-Spielstand aus qa/saves_v2 wie dort; Sicherung/Rückgabe macht ed57_lauf.py."""
import sys
sys.path.insert(0, "G:/Game/Tools")
import time
import ed57_lib as L
from ash_fenster_pruefung import PRE

MAP = "/Game/Ash/World/Maps/L_AshTests"
PM = 'alle("/Game/Ash/UI/Menus/WBP_AshPauseMenu")[0]'
SZENEN = {
    "hud_leer": ([], []),
    "schnellleiste": ([("P", "inv.call_method('Add Item or Drop', ('Ash_Torch', 1, unreal.Vector(0,0,0))); inv.call_method('Add Item or Drop', ('Ash_Wood', 30, unreal.Vector(0,0,0)))"), ("K", "1")], []),
    "inventar": ([("K", "Tab"), ("P", "inv.call_method('Add Item or Drop', ('Ash_Cloth_Linen_Body', 1, unreal.Vector(0,0,0)))\ni=[k for k in range(len(inv.get_editor_property('Inventory'))) if 'Linen_Body' in inv.get_editor_property('Inventory')[k].export_text()]\nwi.call_method('AshUseOwn', (wi.call_method('Get Slot', (i[0],)),)) if i else print('keine Kleidung')"), ("W", 2)], [("K", "Tab")]),
    "kiste": ([("P", "goto('AshT_9_Truhe_Voll', 100, -35)"), ("K", "E")], [("K", "Tab")]),
    "herstellen": ([("P", "goto('AshT_12_Werkbank')"), ("K", "E")], [("P", "zu()")]),
    "karte": ([("K", "M")], [("K", "Tab")]),
    "pause": ([("K", "P")], [("K", "P")]),
    "speichern": ([("K", "P"), ("W", 1.0), ("P", "p = alle('/Game/Ash/UI/Menus/WBP_AshPauseMenu')[0]; [p.call_method('Schritt', (1,)) for _ in range(6)]; p.call_method('Bestaetigen')"), ("W", 1.5)],
              [("P", "for x in alle('/Game/Ash/UI/Menus/WBP_AshSaveWindow'): x.remove_from_parent()"), ("K", "P")]),
    "hilfe": ([("K", "P"), ("W", 1.0), ("P", "p = alle('/Game/Ash/UI/Menus/WBP_AshPauseMenu')[0]; [p.call_method('Schritt', (1,)) for _ in range(7)]; p.call_method('Bestaetigen')"), ("W", 1.5)],
              [("P", "for x in alle('/Game/Ash/UI/Menus/WBP_AshHelpWindow'): x.remove_from_parent()"), ("K", "P")]),
    "chat": ([("K", "Enter"), ("P", "chat = unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_class(None, '/Game/Ash/UI/Chat/W_Chat.W_Chat_C'), False)[0]; chat.get_editor_property('EditableTextBox_0').set_text(unreal.Text('Hello camp'))"),
              ("K", "Enter"), ("K", "Enter")], [("K", "Enter"), ("K", "Enter")]),
}


def schritte(m, liste):
    for art, v in liste:
        if art == "K":
            m.key(v, 1.5)
        elif art == "P":
            L.editor("import sys\nsys.path.insert(0, 'G:/Game/Tools')\n" + PRE + v + "\n")
            time.sleep(1.0)
        else:
            time.sleep(v)


def main():
    args = sys.argv[1:]
    namen = args[0].split(",") if args else ["hud_leer"]
    if namen == ["alle"]:
        namen = list(SZENEN)
    groessen = args[args.index("--groessen") + 1].split(",") if "--groessen" in args else L.GROESSEN
    de = "--de" in args
    L.take_lock("spiel")
    m = alt = None
    import shutil, os
    TS = 'H:/ASH/Saved/qa/saves_v2'
    try:
        for f in os.listdir(TS):   # fester Prüf-Spielstand (wie ash_fenster_pruefung); Rückgabe: ed57_saves.sh zurueck
            shutil.copy2(f'{TS}/{f}', f'{L.SG}/{f}')
        L.editor(f"import unreal\nif unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():\n    raise RuntimeError('Karte ungespeichert')\n"
                 f"if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0] != {MAP!r}:\n    unreal.EditorLoadingAndSavingUtils.load_map({MAP!r})\n", 240)
        time.sleep(3)
        m, alt = L.play_start(1280, 720, 8)
        time.sleep(6)
        if de:
            L.ed("unreal.InternationalizationLibrary.set_current_culture('de', False)")
            time.sleep(1)
        for n in namen:
            print(f"== {n}", flush=True)
            try:
                auf, zu = SZENEN[n]
                schritte(m, auf)
                time.sleep(1.5)
                L.aufnahme(n, groessen, de=de, dateiname="pruef_spiel" + ("_de" if de else ""))
                schritte(m, zu)
            except Exception as e:
                print(f"  FEHLER {n}: {str(e)[-700:]}", flush=True)
            time.sleep(1)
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
