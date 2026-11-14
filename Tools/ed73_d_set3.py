# ed73 Befund 32: Uebernehmen (gold) bleibt auch ausgegraut lesbar: Schrift weiss, solange nichts offen ist, dunkel sobald aktiv (wie Backups/Characters).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshSettings"
bp = unreal.load_asset(P)
reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bpp(P)), widget=ref(f"{bpp(P)}:WidgetTree.KnopfUebernehmenText"), bIsVariable=True)
D = "(R=0.010330,G=0.006512,B=0.003035,A=1.000000)"; W = "(R=1.000000,G=1.000000,B=1.000000,A=1.000000)"
def farbe(c): return f'(Class|Text|SetColorandOpacity :self (Variables|WBP_AshSettings|GetKnopfUebernehmenText) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "{c}" :ColorUseRule "UseColor_Specified"))'
CODE = f'''(fn UebernehmenFarbe (An)
  (if An
    {farbe(D)}
    (else
      {farbe(W)})))'''
bt_dsl.ensure_fn(bp, "UebernehmenFarbe", (("An", "bool"),))
print(schreibe(bp, "UebernehmenFarbe", CODE, params=(("An", "bool"),), muss=("MakeSlateColor", "GetKnopfUebernehmenText")))
