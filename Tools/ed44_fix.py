# ED44: AshOwnerNoSee schaltet den Hauptdurchgang nur bei der LOKAL gesteuerten Figur aus (fremde Figuren behalten den Kopf). Nichts speichern.
import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
ALT = '(fn AshOwnerNoSee (Comp FirstPerson)\n  (Utilities|IsValid Comp\n    (:"Is Valid"\n      (Rendering|SetOwnerNoSee Comp FirstPerson)\n      (Rendering|SetCastHiddenShadow Comp true)\n      (Rendering|SetRenderInMainPass Comp (not FirstPerson)))))'
for var in ("(Pawn|IsLocallyControlled :self)", "(Pawn|IsLocallyControlled self)"):
    NEU = ALT.replace("(not FirstPerson)", f"(not (and FirstPerson {var}))")
    try:
        d = bt_dsl.write_fn(bp, "AshOwnerNoSee", (), NEU, muss=("SetRenderInMainPass", "IsLocallyControlled"))
        print("ED44 OK", d.replace(chr(10), " | ")); break
    except Exception as e:
        print("ED44 FEHL", var, str(e)[:400].replace(chr(10), " | "))
else:
    try: print("ED44 zurueck", bt_dsl.write_fn(bp, "AshOwnerNoSee", (), ALT).replace(chr(10), " | "))
    except Exception as e: print("ED44 zurueck FEHL", str(e)[:300])
