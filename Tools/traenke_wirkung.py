# 28.10. Tränke in drei Stufen (S7even: „Ja, so bauen“): Stufe 2 wirkt doppelt, Stufe 3 dreifach so stark wie Stufe 1 (ESRPG-Werte:
# Roter Trank sofort +25 % Leben, Blauer Trank sofort +25 % Ausdauer, Kräutertrank über 10 s je +15 % Leben, Ausdauer, Durst).
# Legt die fünf neuen Wirkungen als Kopie der ESRPG-Wirkung an (/Game/Ash/Items/Potions/BP_Ability_ChangeState_<Zeile>) und setzt den
# ESRPG-Starken Kräutertrank (Stufe 2 grün) auf das Doppelte (vorher +20 % Leben/Ausdauer, −20 % Durst über 15 s).
# Die Wirkungstexte setzt Tools/traenke_texte.sh (aus Python gesetzte Texte wären nicht übersetzbar); --speichern speichert danach die BPs.
# Aufruf: ue_remote.py "G:/Game/Tools/traenke_wirkung.py [--pruefen|--speichern]" --project Ash   (kein Play)
import sys
import unreal

TAG = "ASH-WIRKUNG"
ESRPG = "/Game/EasySurvivalRPG/Blueprints/Abilities/ItemAbilities/BP_Ability_ChangeState_"
ZIEL = "/Game/Ash/Items/Potions/BP_Ability_ChangeState_"
# Wirkung: (Vorlage, Werte, Text)
WIRKUNG = {
    "Ash_HealthPotion_2": ("RedDrink", {"Health": 0.50}, "Instantly: +50% HPs"),
    "Ash_HealthPotion_3": ("RedDrink", {"Health": 0.75}, "Instantly: +75% HPs"),
    "Ash_StaminaPotion_2": ("BlueDrink", {"Energy": 0.50}, "Instantly: +50% EPs"),
    "Ash_StaminaPotion_3": ("BlueDrink", {"Energy": 0.75}, "Instantly: +75% EPs"),
    "FortifiedHerbalDrink": (None, {"HealthOverTime": 0.30, "EnergyOverTime": 0.30, "ThirstOverTime": 0.30, "Duration": 10.0},
                             "Over time (10 sec): +30% HPs; +30% EPs; +30% Thirst"),
    "Ash_HerbalPotion_3": ("HerbalDrink", {"HealthOverTime": 0.45, "EnergyOverTime": 0.45, "ThirstOverTime": 0.45, "Duration": 10.0},
                           "Over time (10 sec): +45% HPs; +45% EPs; +45% Thirst"),
}
pruefen = "--pruefen" in sys.argv
nur_speichern = "--speichern" in sys.argv
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
fehler = []


def pfad(zeile, vorlage):
    return ESRPG + zeile if vorlage is None else ZIEL + zeile


for zeile, (vorlage, werte, text) in WIRKUNG.items():
    p = pfad(zeile, vorlage)
    if not eal.does_asset_exist(p):
        if pruefen:
            fehler.append(f"{zeile}: {p} fehlt")
            continue
        if not eal.duplicate_asset(ESRPG + vorlage, p):
            raise RuntimeError(f"{TAG} {zeile}: Kopie von {vorlage} misslungen")
    bp = unreal.load_asset(p)
    cdo = unreal.get_default_object(bp.generated_class())
    if not pruefen:
        if not nur_speichern:
            for k, v in werte.items():
                cdo.set_editor_property(k, v)
        bp.modify()
        if not eal.save_loaded_asset(bp, only_if_is_dirty=False):
            fehler.append(f"{zeile}: nicht gespeichert")
    ist = {k: round(cdo.get_editor_property(k), 3) for k in werte}
    t = cdo.get_editor_property("AbilityText")
    if ist != {k: round(v, 3) for k, v in werte.items()} or str(t) != text or unreal.TextLibrary.text_is_culture_invariant(t):
        fehler.append(f"{zeile}: {ist} / {cdo.get_editor_property('AbilityText')}")
    print(f"{TAG} {zeile}: {p.split('/')[-1]} {ist}")
print(f"{TAG} {'PASSED' if not fehler else 'FAILED ' + str(fehler)}")
