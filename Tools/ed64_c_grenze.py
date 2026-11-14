# ed64 Befund 16 + 15: New World/New Character bei Hoechstzahl sichtbar gesperrt mit Grund; Pausenmenue reserviert Platz fuer die Unterzeile.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
M = "/Game/Ash/UI/Menus/"
def grenze(name, wbp, maxfn, key):
    bp = unreal.load_asset(M + wbp)
    BT.compile_blueprint(bp)
    code = f'''(fn HmGrenze ()
  (bind _n (Class|BFLAshMenuDaten|{maxfn}))
  (if (>= (Utilities|Array|Length (Variables|Default|GetRecs)) _n)
    (Widget|SetIsEnabled (Variables|{wbp}|GetKnopfNeu) false)
    (Widget|SetRenderOpacity (Variables|{wbp}|GetKnopfNeu) 0.5)
    (bind _t (Class|BFLAshMenuDaten|Fmt :Key "{key}" :A0 (Utilities|String|ToString(Integer) _n) :A1 "" :A2 "" :A3 ""))
    (Widget|SetText(Text) (Variables|{wbp}|GetGrund) _t)
    (Widget|SetVisibility (Variables|{wbp}|GetGrund) "HitTestInvisible")
    (else
      (Widget|SetIsEnabled (Variables|{wbp}|GetKnopfNeu) true)
      (Widget|SetRenderOpacity (Variables|{wbp}|GetKnopfNeu) 1.0)
      (Widget|SetVisibility (Variables|{wbp}|GetGrund) "Collapsed"))))'''
    print("VOR", name, zaehle(bp)["HmGrenze"])
    schreibe(bp, "HmGrenze", code, muss=("GetGrund", key))
    BT.compile_blueprint(bp)
grenze("Worlds", "WBP_AshWorlds", "MaxWelten", "hm.w.max_short")
grenze("Characters", "WBP_AshCharacters", "MaxCharaktere", "hm.ch.max_short")
# Pausenmenue: Platz fuer die Unterzeile von Sicherung anlegen
mi = unreal.load_asset(M + "WBP_AshMenuItem")
if "ZusatzPlatz" not in [str(v) for v in BT.list_variables(mi)]:
    BT.add_variable(mi, "ZusatzPlatz", "bool")
BT.compile_blueprint(mi)
print("VOR MenuItem", zaehle(mi)["ZusatzSetzen"])
ZS = '''(fn ZusatzSetzen (Neu)
  (bind _zusatztext (Variables|WBP_AshMenuItem|GetZusatzText))
  (Variables|Default|SetZusatz Neu)
  (Widget|SetText(Text) _zusatztext Neu)
  (if (Utilities|Text|TextIsEmpty Neu)
    (if (Variables|Default|GetZusatzPlatz)
      (Widget|SetVisibility _zusatztext "Hidden")
      (else
        (Widget|SetVisibility _zusatztext "Collapsed")))
    (else
      (Widget|SetVisibility _zusatztext "HitTestInvisible"))))'''
schreibe(mi, "ZusatzSetzen", ZS, muss=("GetZusatzPlatz",))
PR = '''(fn PlatzReservieren ()
  (Variables|Default|SetZusatzPlatz true)
  (CallFunction|ZusatzSetzen self (Variables|Default|GetZusatz)))'''
schreibe(mi, "PlatzReservieren", PR, muss=("SetZusatzPlatz",))
BT.compile_blueprint(mi)
pm = unreal.load_asset(M + "WBP_AshPauseMenu")
print("VOR Pause", zaehle(pm)["Zeigen"])
ZG = '''(fn Zeigen ()
  (for _index (range 11)
    (bind _aswbp_ash_menu_item (Utilities|Casting|CastToWBP_AshMenuItem (Widget|Panel|GetChildAt (Variables|WBP_AshPauseMenu|GetListe) _index)))
    (Class|WBPAshMenuItem|Zustand _aswbp_ash_menu_item (== _index (Variables|Default|GetAuswahl)) (Utilities|Array|Get(acopy) (Variables|Default|GetDimm) _index)))
  (Class|WBPAshMenuItem|PlatzReservieren (Variables|WBP_AshPauseMenu|GetP10)))'''
schreibe(pm, "Zeigen", ZG, muss=("PlatzReservieren", "Zustand"))
BT.compile_blueprint(pm)
