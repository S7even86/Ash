"""Pruefung 'aussehen' (Aufgabe 7): ein Spieler im Editor-Play auf L_AshTests, Testordner mit Kopie von SAVE_Customization/SAVE_LocalData.
Zwei Charaktere A und B mit verschiedenem AshFigurCode; Wechsel A<->B; Dateien und Figur vergleichen."""
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
ERG = {"ok": 0, "fehl": 0}
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def code_von(slot):
    o = unreal.GameplayStatics.load_game_from_slot(slot, 0)
    return [int(x) for x in o.get_editor_property("AshFigurCode")] if o else None
def opt_cur():
    o = unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0)
    return str(o.get_editor_property("AshCurrentCharacter"))
def sicht():
    w = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    acc = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    fig = pawn.get_component_by_class(unreal.load_class(None, "/Game/Ash/Characters/Player/Figur/AC_AshFigur.AC_AshFigur_C"))
    return w, acc, fig
def figcode(fig):
    return [int(x) for x in fig.get_editor_property("AshFigurCode")]
def tests():
    w, acc, fig = sicht()
    A = opt_cur()
    print("PROBE aktueller Charakter nach Beitritt", A)
    pruef("Charakter A angelegt", len(A) > 5, True)
    SLOT = lambda cid: "CHAR_" + cid + "_Host"
    acc.call_method("TestCustSchreiben", (7,)); acc.call_method("AussehenSichern")
    pruef("A: Datei = [7]", code_von(SLOT(A)), [7])
    B = str(acc.call_method("CharakterNeu", ("B",))); acc.call_method("AussehenSichern")  # wie in CharakterAnmelden
    pruef("B: aktueller Charakter", opt_cur(), B)
    pruef("B: erbt Aussehen vom PC", code_von(SLOT(B)), [7])
    acc.call_method("TestCustSchreiben", (9,)); acc.call_method("AussehenSichern")
    pruef("B: Datei = [9]", code_von(SLOT(B)), [9])
    pruef("A: Datei unveraendert [7]", code_von(SLOT(A)), [7])
    acc.call_method("CharakterEintragen", (A, "A")); acc.call_method("AussehenHolen")
    pruef("Wechsel zu A: Customization", code_von("SAVE_Customization"), [7])
    acc.call_method("CharakterEintragen", (B, "B")); acc.call_method("AussehenHolen")
    pruef("Wechsel zu B: Customization", code_von("SAVE_Customization"), [9])
    fig.call_method("FigurSpeichern")
    pruef("Haken FigurSpeichern: B-Datei = Figur", code_von(SLOT(B)), figcode(fig))
    pruef("Haken FigurSpeichern: A-Datei unberuehrt", code_von(SLOT(A)), [7])
    print("PROBE ERGEBNIS", ERG)
def takt(dt):
    try:
        schritt(dt)
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 20.0:
        tests(); st["i"] = 1; st["t1"] = st["t"]
        les.editor_request_end_play()
    elif st["i"] == 1 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
import sys; sys.path.insert(0, "G:/Game/Tools/speicher_umbau"); import karten_sperre; karten_sperre.lade(les, "/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
