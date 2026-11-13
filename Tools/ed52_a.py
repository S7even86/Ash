# ED52 Punkt 1: Hoechstzahl 10 Welten / 5 Charaktere. Zahlen nur in BFL_AshMenuDaten (MaxWelten, MaxCharaktere). New World / New Character bei voller Zahl gedimmt (Deckkraft 0,5, klickbar),
# Klick zeigt Meldung (W_Notification). Texte vorher: hm_menue.py st. Play darf nicht laufen.
import sys
import unreal
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/ed52_lib.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
TAG = "ED52-A"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
dirty = [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
print(TAG, "ungespeichert vorher:", dirty)
b = bfl_holen()
for n, z in (("MaxWelten", 10), ("MaxCharaktere", 5)):
    bt_dsl.ensure_fn(b, n, [("N", "int", "out")])
    bt_dsl.write_fn(b, n, [("N", "int", "out")], f"(fn {n} ()\n  ; Hoechstzahl (S7even 13.11.): die einzige Stelle\n  (return {z}))")
print(TAG, "BFL", kompilieren(P_BFLD))
for bpp, V, key_max, titel, fn_alt, maxfn, wort in ((P_WORLDS, VWR, "hm.w.max", "hm.worlds", "HmNeuAuf", "MaxWelten", "New World"),
                                              (P_CH, VCH, "hm.ch.max", "hm.characters", "HmNeu", "MaxCharaktere", "New Character")):
    bp = unreal.load_asset(bpp)
    MAXE = f"(Utilities|String|ToString(Integer) ({BFL}{maxfn}))"
    bt_dsl.write_fn(bp, "HmVoll", [], e52_meldung("HmVoll", titel, FMT(key_max, MAXE), f"[AshMenu] {wort} blocked: limit reached"),
                    muss=("GetNotificationName", "AddToViewport", maxfn))
    bt_dsl.write_fn(bp, "HmGrenze", [], f"""(fn HmGrenze ()
  ; Knopf gedimmt (bleibt klickbar), wenn die Hoechstzahl erreicht ist
  (if (>= (Utilities|Array|Length (Variables|Default|GetRecs)) ({BFL}{maxfn}))
    (Widget|SetRenderOpacity ({V}KnopfNeu) 0.5)
    (else
      (Widget|SetRenderOpacity ({V}KnopfNeu) 1.0))))""", muss=(maxfn, "SetRenderOpacity"))
    bt_dsl.write_fn(bp, "HmNeuPruefen", [], f"""(fn HmNeuPruefen ()
  (if (>= (Utilities|Array|Length (Variables|Default|GetRecs)) ({BFL}{maxfn}))
    (CallFunction|HmVoll)
    (else
      (CallFunction|{fn_alt}))))""", muss=(maxfn, "HmVoll", fn_alt))
    BT.compile_blueprint(bp, True)
    eg = BT.get_graph(bp, "EventGraph")
    print(TAG, bpp.rsplit("/", 1)[1], "Klick", e52_ersetze(eg, "|KlickNeu", fn_alt, "HmNeuPruefen"), "Tick", e52_hinter(eg, "|EventTick", "HmGrenze"))
    meine.append(bpp)
    print(TAG, bpp.rsplit("/", 1)[1], kompilieren(bpp))
meine.append(P_BFLD)
speichern()
print(TAG, "ungespeichert nachher:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
