# Feste SaveIDs auf L_AshTests_V2 (03.11., S7even „Ja, BP_LevelUpdater auf der Testkarte einrichten“). ESRPG erzeugt beim Laden jeden Actor mit SaveID >= 0
# aus Klasse und Lage neu; alles, was nur am Actor eingestellt ist (Herden, Stationen, Kisten, Sammelpflanzen), fiel dabei auf den Klassen-Standard.
# Der BP_LevelUpdater (Label Ash_LevelUpdater) vergibt mit InitUniqueSaveIDs allen Speicher-Actors der Karte feste negative Nummern (−1, −2, …) und merkt
# sich zerstörte Karten-Actors, damit sie nach dem Laden weg bleiben. Neue Actors bekommen erst beim nächsten Init eine Nummer:
# NACH JEDEM AUFSTELL-SKRIPT DER TESTKARTE WIEDERHOLEN (der Init ist fortsetzbar, vergebene Nummern bleiben).
# Aufruf (Editor offen, Karte L_AshTests_V2, kein Play):
#   ue_remote.py "G:/Game/Tools/testkarte_v2/saveids.py" --project Ash            -> setzt den LevelUpdater falls nötig, Init, speichert nur die Karte
#   ue_remote.py "G:/Game/Tools/testkarte_v2/saveids.py --pruefen" --project Ash  -> nur prüfen: ASH-SAVEIDS PASSED / FAILED
import collections
import json
import sys

import unreal

TAG = "ASH-SAVEIDS"
PRUEFEN = "--pruefen" in sys.argv
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
welt = unreal.EditorLevelLibrary.get_editor_world()
if welt.get_name() != "L_AshTests_V2":
    raise RuntimeError(f"{TAG}: offene Karte ist {welt.get_name()}, nicht L_AshTests_V2")
BPI = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Interfaces/BPI_SaveData").generated_class()
LU = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/QuestSystem/BP_LevelUpdater").generated_class()


def speicher_actors():   # wie ESRPG FindAllSaveActors: mit BPI_SaveData, ohne DoesIgnoreSaveLoad
    out = []
    for a in unreal.GameplayStatics.get_all_actors_with_interface(welt, BPI):
        if not a.call_method("DoesIgnoreSaveLoad_BPI"):
            out.append(a)
    return out


def saveid(a):
    ok, sid = a.call_method("GetSaveID_BPI")
    return sid if ok else None


def stand(was):
    akt = speicher_actors()
    je = collections.Counter((a.get_class().get_name(), "negativ" if (saveid(a) or 0) < 0 else "0 oder mehr") for a in akt)
    ids = collections.Counter(saveid(a) for a in akt)
    doppelt = sorted(i for i, n in ids.items() if n > 1 and i is not None and i < 0)
    frei = [a.get_actor_label() for a in akt if (saveid(a) or 0) >= 0]
    print(f"{TAG} {was}: {len(akt)} Speicher-Actors, ohne feste Nummer {len(frei)}, doppelte Nummern {doppelt[:10]}")
    return akt, je, frei, doppelt


lus = unreal.GameplayStatics.get_all_actors_of_class(welt, LU)
if PRUEFEN:
    akt, je, frei, doppelt = stand("Prüfung")
    fehler = []
    if len(lus) != 1:
        fehler.append(f"{len(lus)} BP_LevelUpdater statt 1")
    if frei:
        fehler.append(f"{len(frei)} ohne feste Nummer, z. B. {frei[:8]} – Init wiederholen")
    if doppelt:
        fehler.append(f"doppelte Nummern {doppelt[:8]}")
    for f in fehler:
        print(f"{TAG} FEHLER {f}")
    print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler)")
else:
    akt, je, frei, _ = stand("vorher")
    json.dump({"actors": len(akt), "ohne_feste_nummer": len(frei), "je_klasse": {f"{k} {s}": n for (k, s), n in sorted(je.items())}},
              open("G:/Game/Tools/testkarte_v2/saveids_vorher.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not lus:
        lu = unreal.EditorLevelLibrary.spawn_actor_from_class(LU, unreal.Vector(0.0, 0.0, 0.0))
        lu.set_actor_label("Ash_LevelUpdater")
        print(f"{TAG} BP_LevelUpdater gesetzt")
    elif len(lus) > 1:
        raise RuntimeError(f"{TAG}: {len(lus)} BP_LevelUpdater auf der Karte")
    else:
        lu = lus[0]
    lu.call_method("InitUniqueSaveIDs")
    akt, je, frei, doppelt = stand("nachher")
    if frei or doppelt:
        raise RuntimeError(f"{TAG}: nach dem Init {len(frei)} ohne Nummer, doppelt {doppelt[:8]} – Karte nicht gespeichert")
    print(f"{TAG} Karte gespeichert", unreal.EditorLevelLibrary.save_current_level())
