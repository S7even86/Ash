# ed64 Befund 8: Join Co-op listet nur Sitzungen mit AshVersion (fremde Spiele auf App-ID 480 fallen weg), andere Version gedimmt mit Grund.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
M = "/Game/Ash/UI/Menus/"
co = unreal.load_asset(M + "WBP_AshCoop")
BT.compile_blueprint(co)
print("VOR", zaehle(co)["HmVerborgen"])
VERB = '''(fn HmVerborgen (Sitzung)
  (bind _extrasettings (Online|AdvancedSessions|SessionInfo|GetExtraSettings Sitzung))
  (bind _ver (Online|AdvancedSessions|SessionInfo|GetSessionPropertyString _extrasettings "AshVersion")
    (:Found
      (bind _settingvalue (Online|AdvancedSessions|SessionInfo|GetSessionPropertyString _extrasettings "AshVerborgen")
        (:Found
          (return (Utilities|String|EqualExactly(String) _settingvalue "1")))
        (:NotFound
          (return false))
        (:WrongType
          (return false))))
    (:NotFound
      (return true))
    (:WrongType
      (return true))))'''
schreibe(co, "HmVerborgen", VERB, muss=("AshVersion", "AshVerborgen"))
BT.compile_blueprint(co)
# Zeile: andere Version -> gedimmt, Grund im Voll-Feld
wr = unreal.load_asset(M + "WBP_AshWorldRow")
BT.compile_blueprint(wr)
print("VOR Row", zaehle(wr)["Setzen"])
VP = '''(fn HmVersionPruefen (Neu)
  (bind _v (CallFunction|EigenschaftW self Neu "AshVersion"))
  (if (and (not (Utilities|String|IsEmpty _v)) (not (Utilities|String|EqualExactly(String) _v "1")))
    (Widget|SetRenderOpacity (Variables|WBP_AshWorldRow|GetTexte) 0.5)
    (bind _g (Class|BFLAshMenuDaten|Fmt :Key "hm.cs.other_version" :A0 "" :A1 "" :A2 "" :A3 ""))
    (Widget|SetText(Text) (Variables|WBP_AshWorldRow|GetVoll) _g)
    (Widget|SetVisibility (Variables|WBP_AshWorldRow|GetVoll) "HitTestInvisible")))'''
schreibe(wr, "HmVersionPruefen", VP, params=(("Neu", unreal.BlueprintSessionResult.static_struct(), "in"),), muss=("AshVersion", "other_version"))
BT.compile_blueprint(wr)
# Aufruf hinter SetErgebnis in Setzen einhaengen und Neu anschliessen
g = bt_dsl.graphs(wr)["Setzen"]
neu, _ = bt_dsl.hook_after(g, "SetErgebnis", "CallFunction|HmVersionPruefen", (1200, 300))
fe = [k for k in BT.find_nodes(g, "") if "FunctionEntry" in k.get_name()][0]
fi = BT.get_node_infos([fe])[0]
quelle = next(p for p in fi.output_pins if str(p.name) == "Neu")
ziel = next(p for p in neu.input_pins if str(p.name) == "Neu")
BT.connect_pins(quelle.pin_id, ziel.pin_id)
_, n0 = bt_dsl.compile_errors("WBP_AshWorldRow")
BT.compile_blueprint(wr)
f, _ = bt_dsl.compile_errors("WBP_AshWorldRow", n0)
print("FEHLER", f, "NACH", zaehle(wr)["Setzen"])
