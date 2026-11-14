import unreal
bp=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView"); c=unreal.get_default_object(bp.generated_class())
o=""
try: o+="LCharacter type: %s\n"%[p for p in dir(c) if "character" in p.lower()]
except Exception as e: o+=str(e)
tp=unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter"); t=unreal.get_default_object(tp.generated_class())
o+=str([p for p in dir(t) if "player_comp" in p.lower() or "ash_kleid" in p.lower() or "kleidung" in p.lower()])
open(OUT,"w").write(o)
