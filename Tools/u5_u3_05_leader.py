# U5 u3 Schritt 5 (trocken vorbereitet 09.11.): Im Metahuman-Zweig von „Update Customization“ (ThirdPersonCharacter) folgen bisher nur
# Backpack und Gesicht dem BodyMesh; Torso, Bottom, Feet, Head, Vest, Mask hängen an keinem Leader (u1-Befund).
#   1. Neue Funktion AshLeaderMetahuman (DSL): sechs SetLeaderPoseComponent(Bauteil, BodyMesh).
#   2. Aufruf im Metahuman-Zweig hinter „Set Anim Instance Class“ am BodyMesh (letzter Knoten des Zweigs), per Knoten anhängen
#      (Ganzgraph-Schreiben geht bei Zweigen nicht, Lehre 07.10.). Abbruch, wenn der Knoten nicht eindeutig ist.
#   3. read_graph_dsl beider Graphen ausgeben (gegenlesen), kompilieren, speichern.
# Nur ausführen, wenn der Play-Test aus Schritt 1 zeigt, dass Kleidungsteile am MetaHuman nicht folgen.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_05_leader.py" --project Ash
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-05"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
TEILE = ("Torso", "Bottom", "Feet", "Head", "Vest", "Mask")
FN = "(fn AshLeaderMetahuman ()\n  ; Metahuman-Zweig: Kleidungsteile folgen dem MetaHuman-Körper statt dem unsichtbaren Manny-Träger (U5 u3)\n" + "\n".join(
    f"  (Components|SkinnedMesh|SetLeaderPoseComponent :self (Variables|Default|Get{t}) :NewLeaderBoneComponent (Variables|Default|GetBodyMesh))"
    for t in TEILE) + ")"

# 1 Funktion anlegen oder prüfen
graphen = {g.get_name(): g for g in BT.list_graphs(bp)}
if "AshLeaderMetahuman" not in graphen:
    BT.add_function_graph(bp, "AshLeaderMetahuman")
    graphen = {g.get_name(): g for g in BT.list_graphs(bp)}
fn = graphen["AshLeaderMetahuman"]
if "GetMask" not in str(BT.read_graph_dsl(fn)):
    BT.write_graph_dsl(fn, FN)
    print(f"{TAG} Funktion AshLeaderMetahuman geschrieben")
else:
    print(f"{TAG} Funktion vorhanden")

# 2 Aufruf anhängen: hinter dem SetAnimInstanceClass-Knoten, dessen Ziel das BodyMesh ist
g = graphen["Update Customization"]
dsl = str(BT.read_graph_dsl(g))
if "AshLeaderMetahuman" in dsl:
    print(f"{TAG} Aufruf vorhanden")
else:
    kandidaten = []
    for n in BT.find_nodes(g, "Set Anim Instance Class"):
        info = BT.get_node_infos([n])[0]
        ziel = next((p for p in info.input_pins if str(p.name) in ("self", "Target")), None)
        quelle = ""
        for attr in ("linked_to", "links", "linked_pins"):
            if ziel is not None and hasattr(ziel, attr):
                quelle = str(getattr(ziel, attr))
                break
        kandidaten.append((n, info, quelle))
        print(f"{TAG} Kandidat: Ziel-Pin → {quelle[:160]}")
    treffer = [k for k in kandidaten if "BodyMesh" in k[2]]
    if len(treffer) != 1:
        raise RuntimeError(f"{TAG}: SetAnimInstanceClass am BodyMesh nicht eindeutig ({len(treffer)} von {len(kandidaten)}); Pins von Hand prüfen, nichts geändert")
    n, info, _ = treffer[0]
    then_pin = next(p for p in info.output_pins if str(p.name) == "then")
    neu = BT.get_node_infos([BT.create_node(g, "CallFunction|AshLeaderMetahuman", unreal.IntPoint(int(info.pos.x) + 400 if hasattr(info, "pos") else 2400, 0))])[0]
    exec_pin = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
    BT.connect_pins(then_pin.pin_id, exec_pin.pin_id)
    print(f"{TAG} Aufruf hinter SetAnimInstanceClass(BodyMesh) angehängt")

# 3 Gegenlesen, kompilieren, speichern
print(BT.read_graph_dsl(fn))
dsl = str(BT.read_graph_dsl(g))
i = dsl.find("AshLeaderMetahuman")
print(dsl[max(0, i - 600):i + 200])
BT.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} kompiliert und gespeichert")
