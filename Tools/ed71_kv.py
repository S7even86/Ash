import sys, re, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
src=open("G:/Game/Tools/ed70_bau.py",encoding="utf-8").read()
m=re.search(r'CODE = f"""(.*?)"""\ndsl',src,re.S).group(1)
P = "(Game|GetPlayerCharacter 0)"
PC = "/Game/Ash/Core/Components/BPC_PlayerComponent.BPC_PlayerComponent_C"
ACP = "/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung.AC_AshKleidung_C"
def slot(i, name, comp):
    return f"""
  (bind _i{i} (Utilities|Array|FindItem _z {name}))
  (if (>= _i{i} 0)
    (Components|SkinnedMesh|SetSkinnedAssetAndUpdate (Variables|Default|Get{comp}) (Utilities|Casting|CastToSkeletalMesh (Utilities|Array|Get(acopy) _m _i{i}))))"""
code=eval('f"""'+m+'"""')
if ARGS[0]=="dbg":
    code=code.replace("  (if (Utilities|String|EqualExactly","  (Development|PrintString (Utilities|String|ToString(Name) Legs))\n  (Development|PrintString (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset (Variables|Default|GetBottom))))\n  (if (Utilities|String|EqualExactly",1)
if ARGS[0]=="dbg2":
    code=code.rstrip()[:-1]+"""
  (Development|PrintString (Utilities|GetObjectName (Rendering|Material|GetMaterial (Variables|Default|GetBottom) 0)))
  (Development|PrintString (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset (Variables|Default|GetBottom)))))"""
if ARGS[0]=="fix1":
    code=code.rstrip()[:-1]+"""
  (Rendering|Material|SetMaterial (Variables|Default|GetBottom) 0 (Rendering|Material|GetMaterial (Variables|Default|GetBottom) 0)))"""
d=bt_dsl.write_fn(bp,"KleidungVorschau",[],code,muss=("SetSkinnedAssetAndUpdate","GetModelle"))
unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
open(OUT,"w",encoding="utf-8").write(d[:200])
