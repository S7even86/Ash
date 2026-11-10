# U5 u6.3/u6.4 (10.11. nachts, Nachtentscheidung 01:42: AshFigurCode als eigene Variable statt Strukturfeld):
# u6.4 Speichern: der Aussehen-Code wandert in den vorhandenen UMPS-Spielstand SAV_Customization (neue Variable AshFigurCode, Slot wie UMPS
#   über SavingSystem.GetCustomizationSaveSlotName). AC_AshFigur.FigurSpeichern schreibt ihn; das Fenster ruft es bei Done (u5_u6_05_fenster.py).
# u6.3 Laden: AC_AshFigur.FigurLaden (nur örtlich gesteuerter Spieler) verbindet die Kopf-Bauteile von ThirdPersonCharacter und wendet den
#   gespeicherten Code an; eingehängt hinter UpdateEyelashes im Metahuman-Zweig von Update Customization (Pin-Chirurgie wie 6c).
# Offen bleibt die Weitergabe an andere Spieler (Server-Ereignis, STAND Frage 15 bb). Wiederholbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_06_spielstand.py" --project Ash --timeout 240
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U6-06"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary

# 1) SAV_Customization: Variable AshFigurCode (int-Liste)
sav = unreal.load_asset("/Game/Ash/Core/Save/SAV_Customization")
bt_dsl.ensure_vars(sav, [("AshFigurCode", "int", {"container": "ARRAY"})])
eal.save_loaded_asset(sav, only_if_is_dirty=False)
print(TAG, "SAV_Customization: AshFigurCode vorhanden, gespeichert")

# 2) AC_AshFigur: FigurSpeichern, FigurLaden
ac = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
SPEICHERN = """(fn FigurSpeichern ()
  ; u6.4: Aussehen-Code in den UMPS-Spielstand SAV_Customization schreiben (Slot wie UMPS; den Spielstand legt UMPS in der Lobby an)
  (bind slot (SavingSystem|GetCustomizationSaveSlotName))
  (if (SaveGame|DoesSaveGameExist slot 0)
    (bind sav (Utilities|Casting|CastToSAV_Customization :Object (SaveGame|LoadGamefromSlot slot 0))
      (:then
        (Class|SAVCustomization|SetAshFigurCode :AshFigurCode (Variables|Ash|Figur|GetAshFigurCode) :self sav)
        (SaveGame|SaveGametoSlot sav slot 0))
      (:CastFailed))))"""
LADEN = """(fn FigurLaden ()
  ; u6.3: gespeicherten Code an die eigene Spielfigur - nur beim oertlich gesteuerten Spieler (sonst bekaeme der Gast beim Wirt dessen Aussehen).
  ; Kopf-Bauteile legt UMPS in Update Customization an; hier verbinden, dann anwenden. Weitergabe an andere: Server-Ereignis (STAND 15 bb).
  (bind ch (Utilities|Casting|CastToThirdPersonCharacter :Object (Components|GetOwner))
    (:then
      (if (Pawn|IsLocallyControlled :self ch)
        (CallFunction|FigurVerbinden
          :Body (Class|ThirdPersonCharacter|GetBodyMesh :self ch)
          :Face (Utilities|Casting|CastToSkeletalMeshComponent :Object (Class|ThirdPersonCharacter|GetFaceComponent :self ch))
          :Hair (Utilities|Casting|CastToGroomComponent :Object (Class|ThirdPersonCharacter|GetHairComponent :self ch))
          :Beard (Utilities|Casting|CastToGroomComponent :Object (Class|ThirdPersonCharacter|GetBeardComponent :self ch))
          :Brows (Utilities|Casting|CastToGroomComponent :Object (Class|ThirdPersonCharacter|GetEyebrowsComponent :self ch))
          :Lashes (Utilities|Casting|CastToGroomComponent :Object (Class|ThirdPersonCharacter|GetEyelashesComponent :self ch)))
        ; UMPS fuehrt die Kopf-Bauteile als allgemeine Komponenten -> Casts wie im Fenster (FensterFigur); "Hair Component to Hair" sonst inkompatibel (10.11.)
        (bind slot (SavingSystem|GetCustomizationSaveSlotName))
        (if (SaveGame|DoesSaveGameExist slot 0)
          (bind sav (Utilities|Casting|CastToSAV_Customization :Object (SaveGame|LoadGamefromSlot slot 0))
            (:then
              (bind code (Class|SAVCustomization|GetAshFigurCode :self sav))
              (if (> (Utilities|Array|Length code) 0)
                (CallFunction|FigurAnwenden :Code code)))
            (:CastFailed)))))
    (:CastFailed)))"""
d1 = bt_dsl.write_fn(ac, "FigurSpeichern", [], SPEICHERN, muss=("SaveGameToSlot", "SetAshFigurCode"))
d2 = bt_dsl.write_fn(ac, "FigurLaden", [], LADEN, muss=("FigurVerbinden", "FigurAnwenden", "IsLocallyControlled", "Length"))
eal.save_loaded_asset(ac, only_if_is_dirty=False)
print(TAG, "AC_AshFigur: FigurSpeichern", len(d1), "FigurLaden", len(d2), "gespeichert")

# 3) ThirdPersonCharacter: FigurLaden hinter UpdateEyelashes (Metahuman-Zweig von Update Customization)
tpc = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
g = bt_dsl.graphs(tpc)["Update Customization"]
if "FigurLaden" not in str(BT.read_graph_dsl(g)):
    neu, _ = bt_dsl.hook_after(g, "UpdateEyelashes", "Class|ACAshFigur|FigurLaden", (2600, 1200))
    komp = BT.get_node_infos([BT.create_node(g, "Variables|Default|GetAshFigur", unreal.IntPoint(2300, 1300))])[0]
    BT.connect_pins(next(p for p in komp.output_pins if str(p.name) != "self").pin_id, next(p for p in neu.input_pins if str(p.name) in ("self", "Target")).pin_id)
dsl = str(BT.read_graph_dsl(g))
i = dsl.find("FigurLaden")
print(TAG, "Hook:", dsl[max(0, i - 160):i + 80].replace("\n", " / "))
_, n0 = bt_dsl.compile_errors(tpc.get_name())
BT.compile_blueprint(tpc)
fehler, _ = bt_dsl.compile_errors(tpc.get_name(), n0)
if i < 0 or fehler:
    raise RuntimeError(f"{TAG}: Aufruf fehlt oder Kompilierfehler {fehler} – ThirdPersonCharacter NICHT gespeichert")
eal.save_loaded_asset(tpc, only_if_is_dirty=False)
print(f"{TAG} PASSED SAV_Customization.AshFigurCode, AC_AshFigur.FigurSpeichern/FigurLaden, Aufruf hinter UpdateEyelashes; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
