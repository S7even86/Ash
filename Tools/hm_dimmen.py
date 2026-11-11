# Lager/Hauptmenue B (11.11.): gesperrtes Continue (Host offline, kein Stand) ist auch dann lesbar gedimmt, wenn es gewaehlt ist.
# WBP_AshMenuItem.Anwenden: gewaehlt + gedimmt = Gold bei 45 % Deckkraft, Raute/Unterlinie 40 %, kein Leuchten; Zustand wie vorher (u4b_menue.py ITEM_ZUSTAND).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/hm_dimmen.py" --project Ash --timeout 200
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "HM-DIMMEN"
P = "/Game/Ash/UI/Menus/WBP_AshMenuItem"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")


def lin(h, a=1.0):
    def f(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return f"(R={f(r):.6f},G={f(g):.6f},B={f(b):.6f},A={a:.6f})"


def sc(h, a=1.0):
    return f"(SpecifiedColor={lin(h, a)},ColorUseRule=UseColor_Specified)"


# Zustand wie in u4b_menue.py (Grund + Anwenden); neu: Anwenden dimmt auch den gewaehlten Eintrag (Gold 45 %, Raute/Linie 40 %, Leuchten aus)
Z = f"""(fn Zustand (Wahl Dimm)
  (Variables|Default|SetGewaehlt Wahl)
  (Variables|Default|SetGedimmt Dimm)
  (if Dimm
    (Variables|Default|SetGrund "{lin('#C9BFA9', 0.4)}")
    (else
      (Variables|Default|SetGrund "{lin('#C9BFA9')}")))
  (CallFunction|Anwenden))"""
A = f"""(fn Anwenden ()
  (bind a (Variables|Default|GetAlpha))
  (bind d (select (Variables|Default|GetGedimmt) 0.4 1.0))
  (bind t (Variables|WBP_AshMenuItem|GetText))
  (Widget|SetRenderOpacity (Variables|WBP_AshMenuItem|GetRaute) (* a d))
  (Widget|SetRenderOpacity (Variables|WBP_AshMenuItem|GetUnterlinie) (* a d))
  (Class|Text|SetColorandOpacity :self t :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor (Math|Color|Lerp(LinearColor) :A (Variables|Default|GetGrund) :B (Utilities|Struct|MakeLinearColor :R 0.871367 :G 0.623960 :B 0.194618 :A (select (Variables|Default|GetGedimmt) 0.45 1.0)) :Alpha a) :ColorUseRule "UseColor_Specified"))
  (Appearance|SetShadowColorandOpacity :self t :InShadowColorAndOpacity (Utilities|Struct|MakeLinearColor :R 0.871367 :G 0.623960 :B 0.194618 :A (* (* 0.35 a) (select (Variables|Default|GetGedimmt) 0.0 1.0)))))"""

b = unreal.load_asset(P)
bt_dsl.write_fn(b, "Anwenden", [], A, muss=("SetRenderOpacity", "SetColorandOpacity", "Lerp"))
dsl = bt_dsl.write_fn(b, "Zustand", [], Z, muss=("SetGrund", "Anwenden"))
BT.compile_blueprint(b, True)
unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
print(TAG, "PASSED", dsl.replace(chr(10), " ¶ ")[:300])
