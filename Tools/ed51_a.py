# ED51 Auftrag 1: Spielzeit je Welt in Weltzeile (WBP_AshSaveRow.SetzenRec) und Detail (WBP_AshWorlds). AshSpielzeit (Sekunden) zaehlt BPC_AshWeltDaten.Takt schon hoch.
# Texte vorher: hm_menue.py st. Play darf nicht laufen.
import sys
import unreal
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
TAG = "ED51-A"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
bw = unreal.load_asset(P_WORLDS)
bt_dsl.ensure_fn(bw, "HmDauer", [("Sek", "float"), ("Text", "string", "out")])
bt_dsl.ensure_fn(bw, "HmSpiel", [("Rec", "string"), ("Text", "string", "out")])
BT.compile_blueprint(bw, True)
DAUER = f"""(fn HmDauer (Sek)
  ; Spielzeit als "12 h 5 min" bzw. "5 min"
  (bind h (Math|Float|Truncate (/ Sek 3600.0)))
  (bind m (Math|Float|Truncate (/ (- Sek (* h 3600.0)) 60.0)))
  (if (> h 0)
    (return {AP('(Utilities|String|ToString(Integer) h)', '" h "', '(Utilities|String|ToString(Integer) m)', '" min"')})
    (else
      (return {AP('(Utilities|String|ToString(Integer) m)', '" min"')}))))"""
SPIEL = f"""(fn HmSpiel (Rec)
  ; Feld 9 des Datensatzes (Spielzeit), leer wenn es fehlt (Platzhalter-Welten)
  (if (> (Utilities|Array|Length {SPLIT("Rec", ";")}) 9)
    (return {FELD("Rec", 9)})
    (else
      (return ""))))"""
bt_dsl.write_fn(bw, "HmDauer", [("Sek", "float"), ("Text", "string", "out")], DAUER, muss=("Truncate", "min"))
bt_dsl.write_fn(bw, "HmSpiel", [("Rec", "string"), ("Text", "string", "out")], SPIEL, muss=("ParseIntoArray",))
# HmDaten: Feld 9 = Spielzeit
SPT = f"(Class|SAVServerData|GetAshSpielzeit :self {_SV})"
W_REC3 = JOIN(["k", "(Utilities|String|ToString(Name) sn)",
               f"(Utilities|String|ToString(Integer) (select (< {_TAG} 1) 1 {_TAG}))",
               UHR(f"(Class|SAVServerData|GetAshUhrzeit :self {_SV})"),
               "(Utilities|String|ToString(Text) (Utilities|Text|AsDateTime(fromUTC) lp))",
               f"(Utilities|String|ToString(Integer) (Class|SAVServerData|GetAshWerDarf :self {_SV}))",
               f"(Utilities|String|ToString(Integer) (Class|SAVServerData|GetAshReiseStufe :self {_SV}))", "lk", "ls", "sp"])
D3 = AS_W_DATEN.replace("(Utilities|Array|Add (Variables|Default|GetRecs) " + W_REC2 + ")",
                        f"(bind sp (CallFunction|HmDauer :Sek {SPT}))" + chr(10) + "          (Utilities|Array|Add (Variables|Default|GetRecs) " + W_REC3 + ")")
assert D3 != AS_W_DATEN
bt_dsl.write_fn(bw, "HmDaten", [], D3, muss=("HmLetzte", "HmDauer", "GetAshSpielzeit", "GetAshReiseStufe"))
# Detail: Zeile Spielzeit
bp = P_WORLDS
add(bp, C["HorizontalBox"], "WSpielzeitZeile", "DetailDaten", 3)
slot(w_(bp, "WSpielzeitZeile"), pad=(0, 5, 0, 0), h="FILL")
l = htext(bp, "WSpielzeitLabel", "WSpielzeitZeile", G_INFO)
l.set_editor_property("text", st("hm.w.playtime"))
slot(l, fill=True)
htext(bp, "WSpielzeit", "WSpielzeitZeile", G_WERT)
variablen(bp, ["WSpielzeit"])
ECHTW = f"({BFL}AktuellerCharakterEcht)"
HD = W_DETAIL.replace(CHAR, ECHTW).replace('"hm.w.enter_as"', f'(select (Utilities|String|IsEmpty {ECHTW}) "hm.w.enter" "hm.w.enter_as")')
VW = lambda v: f'(Utilities|Enum|LiteralenumESlateVisibility "{v}")'
BLOCK = f"""
      (if (Utilities|String|IsEmpty {ECHTW})
        (Widget|SetVisibility ({VWR}WLinksLabel) {VW("Collapsed")})
        (Widget|SetVisibility ({VWR}WLinks) {VW("Collapsed")})
        (else
          (Widget|SetVisibility ({VWR}WLinksLabel) {VW("SelfHitTestInvisible")})
          (Widget|SetVisibility ({VWR}WLinks) {VW("SelfHitTestInvisible")})))"""
HD = HD[:-3] + BLOCK + ")))"
ANKER = f'      (Widget|SetText(Text) ({VWR}WSicherung) {AUS(FELD("rec", 8))})'
assert ANKER in HD
HD = HD.replace(ANKER, ANKER + chr(10) + f'      (Widget|SetText(Text) ({VWR}WSpielzeit) {AUS("(CallFunction|HmSpiel :Rec rec)")})')
bt_dsl.write_fn(bw, "HmDetail", [], HD, muss=("AktuellerCharakterEcht", "WSpielzeit", "HmSpiel", "KnopfEnterText"))
meine.append(P_WORLDS)
# Zeile der Liste
sr = unreal.load_asset(P_SROW)
r = ganz(FELD("NeuRec", 5))
SETZEN = f"""(fn SetzenRec (NeuRec)
  (Variables|Default|SetRec NeuRec)
  (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetWelt) {AUS(FELD("NeuRec", 1))})
  (if (> (Utilities|Array|Length {SPLIT("NeuRec", ";")}) 9)
    (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetInfo) {FMT("hm.w.line2", FELD("NeuRec", 2), FELD("NeuRec", 4), FELD("NeuRec", 9))})
    (else
      (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetInfo) {FMT("hm.w.line", FELD("NeuRec", 2), FELD("NeuRec", 4))})))
  (if (== {r} 0)
    (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) {FMT("hm.mark.solo")})
    (elif (== {r} 1)
      (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) {FMT("hm.mark.friends")})
      (else
        (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) {FMT("hm.mark.everyone")})))))"""
bt_dsl.write_fn(sr, "SetzenRec", [("NeuRec", "string")], SETZEN, muss=("hm.w.line2", "ParseIntoArray"))
meine.append(P_SROW)
print(TAG, "Status", kompilieren(P_WORLDS), kompilieren(P_SROW))
speichern()
