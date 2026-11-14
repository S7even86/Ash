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
if ARGS[0].startswith("neu") or ARGS[0]=="paladin":
    def slot(i, name, comp):
        return f"""
  (bind _i{i} (Utilities|Array|FindItem _z {name}))
  (if (>= _i{i} 0)
    (bind _sk{i} (Utilities|Casting|CastToSkeletalMesh (Utilities|Array|Get(acopy) _m _i{i})))
    (Components|SkinnedMesh|SetSkinnedAssetAndUpdate (Variables|Default|Get{comp}) _sk{i})
    (bind _ms{i} (Class|SkeletalMesh|GetMaterials _sk{i}))
    (for _j{i} (range (Utilities|Array|Length _ms{i}))
      (bind (_mi{i} _sl{i}) (Utilities|Struct|BreakSkeletalMaterial (Utilities|Array|Get(acopy) _ms{i} _j{i})))
      (Rendering|Material|SetMaterial (Variables|Default|Get{comp}) _j{i} _mi{i})))"""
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
if ARGS[0]=="dbg3":
    code=code.replace("  (if (Utilities|String|EqualExactly","""  (bind (_h2 _c2 _l2 _f2 _b2 _v2 _m2) (Utilities|Struct|BreakSPlayerArmor (Class|BPCPlayerInventoryComponent|GetArmor (Class|BFLShortcuts|GetInventoryComponent (Game|GetPlayerController 0)))))
  (Development|PrintString (Utilities|String|ToString(Name) Legs))
  (Development|PrintString (Utilities|String|ToString(Name) _l2))
  (if (Utilities|String|EqualExactly""",1)
if ARGS[0]=="paladin":
    code=code.replace("FindItem _z Legs",'FindItem _z "Ash_Cloth_Paladin_Legs"')
    assert "Paladin" in code
d=bt_dsl.write_fn(bp,"KleidungVorschau",[],code,muss=("SetSkinnedAssetAndUpdate","GetModelle"))
unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
open(OUT,"w",encoding="utf-8").write(d[:200])
