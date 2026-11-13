# ED42 A: AshOwnerNoSee setzt zusätzlich Hauptdurchgang = nicht Ich-Sicht (Wimpern blieben nach dem Wechsel in die Dritte Person aus). Nichts speichern.
import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
bp=unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
P=(("Comp",unreal.PrimitiveComponent.static_class(),"in",None),("FirstPerson","bool","in",None))
ORIG='(fn AshOwnerNoSee (Comp FirstPerson)\n  (Utilities|IsValid Comp\n    (:"Is Valid"\n      (Rendering|SetOwnerNoSee Comp FirstPerson)\n      (Rendering|SetCastHiddenShadow Comp true))))'
for nm in ["not"]:
    NEU=ORIG[:-3]+f'\n      (Rendering|SetRenderInMainPass Comp (not FirstPerson)))))'
    try:
        d=bt_dsl.write_fn(bp,"AshOwnerNoSee",(),NEU,muss=("SetRenderInMainPass",))
        print("ED42 OK",nm,d.replace(chr(10)," | ")); break
    except Exception as e:
        print("ED42 FEHL",nm,str(e)[:300].replace(chr(10)," | "))
else:
    try: print("ED42 zurueck", bt_dsl.write_fn(bp,"AshOwnerNoSee",(),ORIG).replace(chr(10)," | "))
    except Exception as e: print("ED42 zurueck FEHL",str(e)[:300])
