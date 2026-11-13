# ED53 Punkt 2 (Teil in freien Paketen): Weltzeilen-Marke fuer Wer=3 (Code) in WBP_AshSaveRow.SetzenRec. Texte vorher: hm_menue.py st. Play darf nicht laufen.
import sys
import unreal
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
TAG = "ED53-B"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset(P_SROW)
r = ganz(FELD("NeuRec", 5))
code = f"""(fn SetzenRec (NeuRec)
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
      (elif (== {r} 3)
        (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) {FMT("hm.mark.code")})
        (else
          (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) {FMT("hm.mark.everyone")}))))))"""
d = bt_dsl.write_fn(b, "SetzenRec", [("NeuRec", "string")], code, muss=("hm.mark.code", "hm.w.line2", "hm.mark.everyone"))
meine.append(P_SROW)
print(TAG, kompilieren(P_SROW))
speichern()
print(TAG, "ungespeichert nachher:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
