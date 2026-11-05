"""Funk beim Beitritt aus (Schrittliste docs/superpowers/plans/2026-11-05-ash-ladebilder-funk.md, Schritt 3). Nichts gelöscht:
- ThirdPersonCharacter: der Knoten „TryToSpawnMonologue“ mit DA_SubtitledDialogue_Male_Respawn wird überbrückt (Vorgänger -> Nachfolger).
- BP_LobbyController: PlaySound2D mit WAV_Monologue_Commander_Welcome bekommt Sound = None.
Aufruf: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/ash_funk_aus.py --timeout 300"""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ASH-FUNK"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")

def suche(bp, text):
    g = next(g for g in BT.list_graphs(bp) if g.get_name() == "EventGraph")
    ns = BT.find_nodes(g)
    return [(n, i) for n, i in zip(ns, BT.get_node_infos(ns)) if text in str(i)]

def pin(info, name, aus=False):
    return next(p for p in (info.output_pins if aus else info.input_pins) if str(p.name) == name)

# 1) Spielfigur
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
t = suche(bp, "DA_SubtitledDialogue_Male_Respawn")
assert len(t) == 1, len(t)
n, info = t[0]
ein, aus = pin(info, "execute"), pin(info, "then", aus=True)
vor, nach = list(ein.connected_pins), list(aus.connected_pins)
print(TAG, "Vorgänger", len(vor), "Nachfolger", len(nach))
if vor and nach:
    assert len(vor) == 1 and len(nach) == 1
    BT.break_pins(vor[0], ein.pin_id)
    BT.break_pins(aus.pin_id, nach[0])
    BT.connect_pins(vor[0], nach[0])
    print(TAG, "Respawn-Funk überbrückt")
else:
    print(TAG, "schon getrennt")
BT.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)

# 2) Lobby
bp2 = unreal.load_asset("/Game/Ash/Core/BP_LobbyController")
t2 = suche(bp2, "WAV_Monologue_Commander_Welcome")
if t2:
    n2, info2 = t2[0]
    BT.set_pin_value(pin(info2, "Sound").pin_id, "None")
    print(TAG, "Lobby-Funk:", BT.get_pin_value(pin(BT.get_node_infos([n2])[0], "Sound").pin_id) or "None")
else:
    print(TAG, "Lobby-Funk schon aus")
BT.compile_blueprint(bp2)
unreal.EditorAssetLibrary.save_loaded_asset(bp2, only_if_is_dirty=False)

# Nachprüfung
n, info = suche(bp, "DA_SubtitledDialogue_Male_Respawn")[0]
print(TAG, "Respawn-Knoten verbunden:", bool(list(pin(info, "execute").connected_pins)), bool(list(pin(info, "then", True).connected_pins)))
print(TAG, "Lobby-Treffer danach:", len(suche(bp2, "WAV_Monologue_Commander_Welcome")))
print(TAG, "FERTIG")
