# Charakter-Erstellung (Plan Teil 1, Aufgabe 4): ESRPGs Anpassungslisten an der Spielfigur auffüllen.
# Die Figur-Wahl reist in ESRPGs vier Anpassungszahlen (HairTypeIndex = Haar*100+Haarfarbe usw., siehe Tools/add_figur.mjs Teil datei).
# ESRPGs Setzer (CustomizeHead/HairColor/PantsColor/SkinColor) übernehmen einen Index nur, wenn er in die Liste passt
# (IsValidIndex auf CustomizedHeadMeshes/HairColors/PantsColors/SkinColors). Deshalb bekommen die Listen 800 Einträge:
# Kopf-Meshes leer (wie heute Eintrag 0 = None, der ESRPG-Kopf ist am MetaHuman unsichtbar), Farben = vorhandene Palette wiederholt.
# Mehrfach ausführbar. Aufruf: ue_remote.py "G:/Game/Tools/figur_esrpg_listen.py [--check]" --timeout 120 (Editor offen, kein Play)
import sys

import unreal

TAG = "ASH-ESRPGLISTEN"
N = 800
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
bp = unreal.load_asset(PLAYER)
cdo = unreal.get_default_object(bp.generated_class())
check = "--check" in sys.argv
probleme = []
for k in ("CustomizedHeadMeshes", "CustomizedHairColors", "CustomizedPantsColors", "CustomizedSkinColors"):
    v = list(cdo.get_editor_property(k))
    if len(v) >= N:
        print(f"{TAG} {k}: {len(v)} Einträge, nichts zu tun")
        continue
    if check:
        probleme.append(f"{k} hat {len(v)} statt {N}")
        continue
    if k == "CustomizedHeadMeshes":
        neu = [None] * N
    else:
        basis = v or [unreal.LinearColor(1, 1, 1, 1)]
        neu = [basis[i % len(basis)] for i in range(N)]
    bp.modify()
    cdo.set_editor_property(k, neu)
    print(f"{TAG} {k}: {len(v)} -> {len(cdo.get_editor_property(k))}")
if check:
    print(f"{TAG} {'FAILED: ' + '; '.join(probleme) if probleme else 'PASSED'}")
    sys.exit(0)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} gespeichert:", eal.save_loaded_asset(bp, only_if_is_dirty=False))
