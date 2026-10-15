"""Wumms Task 1 (Rückstoß, S7even 15.10. Weg 1): Startwerte am Spieler setzen, Bau-Ergebnis prüfen, speichern.
Aufruf nach `node Tools/add_kampf.mjs schaden rueckstoss`:  ue_remote.py "G:/Game/Tools/rueckstoss_setup.py" --project Ash  (kein Play)"""
import unreal

RUECKSTOSS = 40.0   # cm Rutschweg bei Schadens-Faktor 1 (Jab 40, Lauf 52, Tritte 72, Konter 80) – im Handtest abstimmen
TEILE = ["/Game/Ash/Characters/Player/BP_AshPlayerCharacter", "/Game/Ash/Core/BFL_AshWorld", "/Game/Ash/Systems/Combat/AC_AshKampf",
         "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base", "/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf"]
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft – erst beenden")
ch = unreal.load_asset(TEILE[0])
cdo = unreal.get_default_object(ch.generated_class())
cdo.set_editor_property("AshWummsAn", True)
cdo.set_editor_property("AshRueckstoss", RUECKSTOSS)
for p in TEILE:
    bp = unreal.load_asset(p)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    st = bp.get_editor_property("status")
    bp.modify()
    ok = unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    print("ASH-RUECK", p.split("/")[-1], st, "gespeichert", ok)
c = unreal.get_default_object(ch.generated_class())
print("ASH-RUECK Werte", c.get_editor_property("AshWummsAn"), c.get_editor_property("AshRueckstoss"))
