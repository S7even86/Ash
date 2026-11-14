exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"; ST = '"/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"'
bp = unreal.load_asset(P)
C2 = f'''(fn HmOeffnen (Modus Erst)
  (Variables|Default|SetModus Modus)
  (Variables|Default|SetErsterStart Erst)
  (if (== Modus 1)
    (Class|WBPAshWindowFrame|TitelSetzen (Variables|WBP_AshCharacterPick|GetAshRahmen) (Utilities|Text|MakeTextfromStringTable(Advanced) {ST} "hm.ch.new"))))'''
print(schreibe(bp, "HmOeffnen", C2, params=(), muss=("hm.ch.new", "TitelSetzen"))[-500:])
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
