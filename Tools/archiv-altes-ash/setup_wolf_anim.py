# Paket 7d Task 3: Einstellungen der Sequenz-Knoten im AnimGraph von ABP_AshWolf (Knoten legt add_wolf.mjs figur an – je Sequenz
# ein fertiger Abspiel-Knoten): Stehen, Gehen, Rennen (Schleife), Tod (keine Schleife, hält das letzte Bild).
# Tod-Zweig von „Blend Poses by bool“ läuft erst, wenn er aktiv wird (inaktive Zweige laufen nicht mit) -> keine Rücksetz-Einstellung.
# Mehrfach ausführbar.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_wolf_anim.py" --project Ash --timeout 120   (kein Play)
import unreal

TAG = "ASH-WOLFANIM"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
abp = unreal.load_asset("/Game/Ash/Characters/Enemies/ABP_AshWolf")
WANT = ["ANIM_Wolf_IdleBreathe", "ANIM_Wolf_Walk", "ANIM_Wolf_Run", "ANIM_Wolf_Death"]


def mine(c):
    # auch gelöschte Knoten früherer Läufe stehen noch im Speicher – Einstellung dort schadet nicht
    return [n for n in unreal.ObjectIterator(c) if n.get_outermost() == abp.get_outermost() and not n.get_name().startswith("Default__")]


seen = set()
for n in mine(unreal.AnimGraphNode_SequencePlayer):
    node = n.get_editor_property("node")
    seq = node.get_editor_property("sequence")
    if seq and seq.get_name() in WANT:
        node.set_editor_property("loop_animation", seq.get_name() != "ANIM_Wolf_Death")
        n.set_editor_property("node", node)
        seen.add(seq.get_name())
if seen != set(WANT):
    raise RuntimeError(f"{TAG}: Sequenz-Knoten {sorted(seen)} statt {WANT} – erst add_wolf.mjs figur")
print(TAG, "Schleife an: Stehen, Gehen, Rennen; aus: Tod")
unreal.BlueprintEditorLibrary.compile_blueprint(abp)
abp.modify()
print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(abp, only_if_is_dirty=False))
