"""Liste A4 (S7even 15.10.): Stimmen-Listen je Figur füllen (Human Vocalizations, /Game/Vendor/HumanVocalizations).

Je Klasse eine Stimme, drei Listen (Kategorie Ash|Stimme, angelegt von `node Tools/add_kampf.mjs stimme`):
AshStimmeAnstrengung (Schlag), AshStimmeSchmerz (Treffer), AshStimmeTod. Die Stimmen benennen ihre Laute verschieden -> Muster je Stimme.
Stimme tauschen: unten in FIGUREN die Stimme ändern und neu laufen lassen. Aufruf (kein Play): ue_remote.py G:/Game/Tools/stimmen_setup.py
"""
import re
import unreal

TAG = "ASH-STIMME"
HV = "/Game/Vendor/HumanVocalizations"
# Stimme -> (Anstrengung, Schmerz, Tod) als reguläre Ausdrücke auf den Cue-Namen
MUSTER = {
    "HumanMaleA": (r"effort_grunt_\d", r"grunt_pain_\d", r"grunt_pain_death"),
    "HumanMaleB": (r"attack_set[12]_", r"hurt_pain_set_[12]_", r"death_(low|high)_"),
    "HumanMaleC": (r"_attack_\d|effort_short_\d", r"hurt_pain_\d", r"_death_\d"),
    "HumanMaleD": (r"attack_groan", r"hurt_pain_\d", r"_death_\d"),
    "HumanFemaleA": (r"_attack_\d", r"hurt_pain_\d", r"_death_\d"),
}
EN = "/Game/Ash/Characters/Enemies"
FIGUREN = {
    "/Game/Ash/Characters/Player/BP_AshPlayerCharacter": "HumanMaleC",
    "/Game/Ash/Characters/Player/BP_AshPlayerCharacter_F": "HumanFemaleA",
    f"{EN}/BP_AshEnemy_Bandit_Base": "HumanMaleA",
    f"{EN}/BP_AshEnemy_Bandit_Melee": "HumanMaleA",
    f"{EN}/BP_AshEnemy_Bandit_Archer": "HumanMaleB",
    f"{EN}/BP_AshEnemy_Bandit_Leader": "HumanMaleD",
}

if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft – erst beenden")
alle = {}
for stimme in MUSTER:
    alle[stimme] = sorted(p.split(".")[0] for p in unreal.EditorAssetLibrary.list_assets(f"{HV}/{stimme}/Cues", recursive=False))
for pfad, stimme in FIGUREN.items():
    bp = unreal.load_asset(pfad)
    if not bp:
        print(TAG, pfad, "fehlt")
        continue
    cdo = unreal.get_default_object(bp.generated_class())
    zahlen = []
    for feld, muster in zip(("AshStimmeAnstrengung", "AshStimmeSchmerz", "AshStimmeTod"), MUSTER[stimme]):
        tod = feld == "AshStimmeTod"
        namen = [p for p in alle[stimme] if re.search(muster, p.split("/")[-1]) and ("death" in p.split("/")[-1]) == tod]
        liste = [unreal.load_asset(p) for p in namen]
        cdo.set_editor_property(feld, liste)
        zahlen.append(len(liste))
    print(TAG, pfad.split("/")[-1], stimme, "Anstrengung/Schmerz/Tod", zahlen,
          "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
