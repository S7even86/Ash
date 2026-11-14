# ed70: Inventar-Vorschau (BP_CharacterView) zeigt die getragene Kleidung: neue Funktion KleidungVorschau
# (PlayerArmor der Spielfigur -> Zeile in AC_AshKleidung.Zeilen -> Modelle[i] auf Torso/Bottom/Feet; ohne Hose Leinen-Unterhose). Aufruf am Ende von LoadCustomization (zweiter Schritt).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
P = "(Game|GetPlayerCharacter 0)"
PC = "/Game/Ash/Core/Components/BPC_PlayerComponent.BPC_PlayerComponent_C"
ACP = "/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung.AC_AshKleidung_C"
def slot(i, name, comp):
    return f"""
  (bind _i{i} (Utilities|Array|FindItem _z {name}))
  (if (>= _i{i} 0)
    (Components|SkinnedMesh|SetSkinnedAssetAndUpdate (Variables|Default|Get{comp}) (Utilities|Casting|CastToSkeletalMesh (Utilities|Array|Get(acopy) _m _i{i}))))"""
CODE = f"""(fn KleidungVorschau ()
  (bind _pc (Utilities|Casting|CastToBPC_PlayerComponent (Actor|GetComponentByClass {P} "{PC}")))
  (bind _ac (Utilities|Casting|CastToAC_AshKleidung (Actor|GetComponentByClass {P} "{ACP}")))
  (bind _z (Class|ACAshKleidung|GetZeilen _ac))
  (bind _m (Class|ACAshKleidung|GetModelle _ac))
  (bind (Head Chest Legs Feet Backpack Vest Mask) (Utilities|Struct|BreakSPlayerArmor (Class|BPCPlayerComponent|GetPlayerArmor _pc))){slot(1,"Chest","Torso")}{slot(2,"Legs","Bottom")}{slot(3,"Feet","Feet")}
  (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset (Variables|Default|GetBottom))) "None")
    (Components|SkinnedMesh|SetSkinnedAssetAndUpdate (Variables|Default|GetBottom) "/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH.SK_AshBruche_Knie_MH")))"""
dsl = bt_dsl.write_fn(bp, "KleidungVorschau", [], CODE, muss=("SetSkinnedAssetAndUpdate", "GetModelle", "GetPlayerArmor", "SK_AshBruche"))
print(dsl)
open(OUT,"w",encoding="utf-8").write(str(dsl))
