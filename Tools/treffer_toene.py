"""Treffer-Töne (S7even 15.10. „mach weiter mit den Treffer-Tönen“). ESRPG wählt den Ton je getroffener Oberfläche:
gehaltener Gegenstand -> Item-Tabelle (DT_Items, Spalte Sounds Impact_<Oberfläche>), leere Hände -> HandsImpactSounds der Figur,
sonst DefaultImpactSound. Dieses Skript setzt die Faust-Töne am Spieler (BP_AshPlayerCharacter, Klassen-Standardwerte):
Fleisch = GASP-Faustschlag (MetaSound, 3 Varianten zufällig), Stein = Knochen auf Stein, Holz = Knochen auf Holz (wie bisher).
Aufruf: ue_remote.py "G:/Game/Tools/treffer_toene.py" --project Ash   (kein Play)"""
import unreal

HAENDE = {
    "Impact_Flesh": "/Game/Vendor/GASP/Audio/Foley/MetaSounds/Presets/MSS_FoleySound_Punch",
    "Impact_Rock": "/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Attacking/Impacts/BoneToStone/SC_Impact_BoneToStone",
    "Impact_Wood": "/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Attacking/Impacts/BoneToWood/SC_Impact_BoneToWood",
    "Impact_Grass": "/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Attacking/Impacts/BoneToStone/SC_Impact_BoneToStone",
}
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft – erst beenden")
bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
cdo = unreal.get_default_object(bp.generated_class())
karte = cdo.get_editor_property("HandsImpactSounds")
for k, p in HAENDE.items():
    s = unreal.load_asset(p)
    if not s:
        raise RuntimeError(f"Ton fehlt: {p}")
    karte[k] = s
cdo.set_editor_property("HandsImpactSounds", karte)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
ok = unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
c = unreal.get_default_object(bp.generated_class())
print("ASH-TOENE Haende", {str(k): v.get_name() for k, v in c.get_editor_property("HandsImpactSounds").items()}, "gespeichert", ok)
