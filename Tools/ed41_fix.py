# ed41 (13.11.): Wimpern in der Ich-Sicht noch sichtbar. Beleg (Play, komps): Gesicht, Haar, Bart, Brauen haben Hauptdurchgang aus (die alte ESRPG-Logik in
# UpdateCustomization / Kamerawechsel setzt SetRenderInMainPass = nicht Ich-Sicht nur fuer Brauen, Bart, Haar, Gesicht) plus Owner No See; die Wimpern
# (Groom Eyelashes_S_Sparse) stehen als einziges Kopfteil auf Hauptdurchgang an und haengen nur an Owner No See. Fix: FigurKopfOwner schaltet bei den
# Wimpern zusaetzlich den Hauptdurchgang aus (Schatten bleibt durch Cast Hidden Shadow). Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
TAG = "ED41-FIX"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
z = ["(fn FigurKopfOwner ()", "  (bind _asthird_person_character (Utilities|Casting|CastToThirdPersonCharacter (Components|GetOwner)))", "  (if (Pawn|IsLocallyControlled _asthird_person_character)"]
for g in ("GetFace", "GetHair", "GetBeard", "GetBrows", "GetLashes"):
    v = f"(Variables|Default|{g})"
    z.append(f'    (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName {v}) "None")')
    z.append(f"      (Rendering|SetOwnerNoSee {v} true)")
    if g == "GetLashes":
        z.append(f"      (Rendering|SetCastHiddenShadow {v} true)")
        z.append(f"      (Rendering|SetRenderInMainPass {v} false))))")
    else:
        z.append(f"      (Rendering|SetCastHiddenShadow {v} true))")
dsl = bt_dsl.write_fn(b, "FigurKopfOwner", (), "\n".join(z), muss=("SetRenderInMainPass", "GetLashes", "SetOwnerNoSee"))
print(TAG, dsl)
