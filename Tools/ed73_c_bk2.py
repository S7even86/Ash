exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshBackups"
bp = unreal.load_asset(P)
CODE = '''(fn HmNachZeigen ()
  (bind _t (Class|BFLAshMenuDaten|Fmt "hm.b.title" (Variables|Default|GetWeltName)))
  (Class|WBPAshWindowFrame|TitelSetzen (Variables|WBP_AshBackups|GetListeRahmen) _t)
  (if (== (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (Widget|SetVisibility (Variables|WBP_AshBackups|GetLeerInfo) "HitTestInvisible")
    (else
      (Widget|SetVisibility (Variables|WBP_AshBackups|GetLeerInfo) "Collapsed"))))'''
print(schreibe(bp, "HmNachZeigen", CODE, params=(), muss=("TitelSetzen", "hm.b.title", "GetLeerInfo")))
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
