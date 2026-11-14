# ed61 Aufgabe 2 (Teil 3): WBP_AshCharacterPick: Pod nur lesen, wenn gueltig (Log: "Attempted to access BP_AshEditorFigur_C via property Pod ... garbage", 36x).
# HmKleidungPruefen und FensterKleidung pruefen IsValid auf Pod statt Name "None". Schreibweise wie ed42_widgets.py (benannte Pins, Class|BPLobbyPod|Get<Teil>).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")


def zaehle():
    return {n: len(BT.find_nodes(g, "")) for n, g in bt_dsl.graphs(bp).items()}


vor = zaehle()
print("VOR", vor)
POD = "_pod"
VP = "Variables|WBP_AshCharacterPick|Get"
TEILE = ("Torso", "Bottom", "Feet", "Vest", "Backpack", "Mask")
NL = chr(10)
STK = lambda k: f'(Utilities|Text|MakeTextfromStringTable(Advanced) "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI" {k})'
binds = NL.join(f"      (bind a{i} (CallFunction|KleidungGetragen :Teil (Class|BPLobbyPod|Get{t} {POD})))" for i, t in enumerate(TEILE))
PRUEF = f"""(fn HmKleidungPruefen ()
  (bind _pod (Variables|Default|GetPod))
  (Utilities|IsValid _pod
    (:"Is Valid"
{binds}
      (if (or (or (or (or (or (or a0 a1) a2) a3) a4) a5) (Variables|Default|GetHoseMerk))
        (Widget|SetVisibility ({VP}KnopfKleidung) "Visible")
        (else
          (Widget|SetVisibility ({VP}KnopfKleidung) "Collapsed"))))
    (:"Is Not Valid"
      (Widget|SetVisibility ({VP}KnopfKleidung) "Collapsed"))))"""
teile = NL.join(f"        (CallFunction|KleidungTeil :Teil (Class|BPLobbyPod|Get{t} {POD}) :Aus Aus)" for t in TEILE if t != "Bottom") + NL + "        (CallFunction|KleidungHose :Aus Aus)"
FENSTER = f"""(fn FensterKleidung (Aus)
  (Variables|Default|SetKleidungAus Aus)
  (Widget|SetText(Text) ({VP}KnopfKleidungText) (select Aus {STK('"fig.show_clothing"')} {STK('"fig.hide_clothing"')}))
  (bind _pod (Variables|Default|GetPod))
  (Utilities|IsValid _pod
    (:"Is Valid"
{teile})))"""
print(bt_dsl.write_fn(bp, "HmKleidungPruefen", (), PRUEF, muss=("IsValid", "KleidungGetragen", "Collapsed")))
print(bt_dsl.write_fn(bp, "FensterKleidung", (("Aus", "bool", "in"),), FENSTER, muss=("IsValid", "KleidungTeil", "fig.show_clothing", "KleidungHose")))
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
nach = zaehle()
print("NACH", nach, "FEHLER", f)
if f or nach["HmKleidungPruefen"] < 30 or nach["FensterKleidung"] < 15:
    raise RuntimeError("nicht speichern")
print("save", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
