# pt8 Aufgabe 5: Rueckfrage im Rucksack-Fenster: Titel folgt der Frage (Alle ablegen / Zerstoeren), war immer "Destroy" (W_Inventory: neue Funktion AshAskTitel, in AshAsk eingehaengt)
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/W_Inventory"
bp = unreal.load_asset(P)
ist = {}
for x in _widgets(P): ist[x.get("widgetName")] = bool(x.get("bIsVariable"))
for n in ("AshConfirmRahmen", "AshBtnDropAll_T", "AshBtnDestroy_T"):
    print(n, "Variable:", ist.get(n))
    if not ist.get(n):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bpp(P)), widget=ref(f"{bpp(P)}:WidgetTree.{n}"), bIsVariable=True)
CODE = '''(fn AshAskTitel ()
  (if (== (Variables|Default|GetAshConfirm) 1)
    (Class|WBPAshWindowFrame|TitelSetzen (Variables|W_Inventory|GetAshConfirmRahmen) (Widget|GetText(Text) (Variables|W_Inventory|GetAshBtnDropAll_T)))
    (else
      (Class|WBPAshWindowFrame|TitelSetzen (Variables|W_Inventory|GetAshConfirmRahmen) (Widget|GetText(Text) (Variables|W_Inventory|GetAshBtnDestroy_T))))))'''
print(schreibe(bp, "AshAskTitel", CODE, muss=("TitelSetzen", "GetAshBtnDropAll_T", "GetAshBtnDestroy_T")))
g = bt_dsl.graphs(bp)["AshAsk"]
d, dsl = bt_dsl.hook_after(g, "SetAshConfirm", "CallFunction|AshAskTitel", pos=(600, 200))
BT.compile_blueprint(bp)
n0 = 0
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
print("Fehler (alle im Log):", fehler[-2:])
print(dsl)
