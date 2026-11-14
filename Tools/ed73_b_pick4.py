exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"; ST = '"/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"'
bp = unreal.load_asset(P)
C1 = '''(fn FensterZurueck ()
  (if (Variables|Default|GetGeaendert)
    (Widget|SetVisibility (Variables|WBP_AshCharacterPick|GetFrage) (Utilities|Enum|LiteralenumESlateVisibility "Visible"))
    (Class|WBPAshWindowFrame|Oeffnen (Variables|WBP_AshCharacterPick|GetFrageRahmen))
    (else
      (CallFunction|FensterVerwerfen))))'''
print(schreibe(bp, "FensterZurueck", C1, params=(), muss=("Oeffnen", "FensterVerwerfen", "GetGeaendert"))[-500:])
C2 = f'''(fn HmOeffnen (Modus Erst)
  (Variables|Default|SetModus Modus)
  (Variables|Default|SetErsterStart Erst)
  (if (== Modus 1)
    (Widget|SetText(Text) (Variables|WBP_AshCharacterPick|GetTitel) (Utilities|Text|MakeTextfromStringTable(Advanced) {ST} "hm.ch.new"))))'''
print(schreibe(bp, "HmOeffnen", C2, params=(), muss=("hm.ch.new", "SetModus"))[-500:])
# Fertig ganz rechts (nach Zurueck)
reg("MoveWidget", widgetBlueprint=ref(bpp(P)), widget=ref(f"{bpp(P)}:WidgetTree.KnopfFertig"), newParent=ref(f"{bpp(P)}:WidgetTree.Knoepfe"), childIndex=-1)
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
