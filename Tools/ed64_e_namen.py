# ed64 Befund 18 (Weltname 24 Zeichen, Kuerzen mit "…") und 4 (Name nur aus Leerzeichen abgelehnt).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
M = "/Game/Ash/UI/Menus/"
# --- BFL_AshMenuDaten: Kurz + ContinueZeile
bf = unreal.load_asset(M + "BFL_AshMenuDaten")
BT.compile_blueprint(bf)
print("VOR BFL", {k: v for k, v in zaehle(bf).items() if k in ("ContinueZeile",)})
KURZ = '''(fn Kurz (S Max)
  (if (> (Utilities|String|Len S) Max)
    (return (Utilities|String|Append (Utilities|String|Left S (- Max 1)) "…"))
    (else
      (return S))))'''
CZ = '''(fn ContinueZeile (Welt Key)
  (bind _name (CallFunction|AktuellerCharakter 0))
  (bind _host (CallFunction|LetzteHost 0))
  (bind _wk (CallFunction|Kurz 0 Welt 24))
  (if (Utilities|String|IsEmpty _host)
    (if (Utilities|String|IsEmpty Key)
      (return (Utilities|String|Append _name ";;;;"))
      (else
        (bind _taguhr (CallFunction|ContinueTagUhr Key))
        (return (Utilities|String|Append _name (Utilities|String|Append ";" (Utilities|String|Append _wk (Utilities|String|Append ";" (Utilities|String|Append _taguhr ";"))))))))
    (else
      (bind _welt (CallFunction|LetzteWelt 0))
      (bind _wk2 (CallFunction|Kurz 0 _welt 24))
      (return (Utilities|String|Append _name (Utilities|String|Append ";" (Utilities|String|Append _wk2 (Utilities|String|Append ";;;" _host))))))))'''
schreibe(bf, "ContinueZeile", CZ, muss=("Kurz", "LetzteHost", "ContinueTagUhr"))
BT.compile_blueprint(bf)
