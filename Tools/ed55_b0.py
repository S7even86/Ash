# Trockenlauf: welche SaveGame-Knoten gibt es wo. Play darf nicht laufen.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
exec(open("G:/Game/Tools/ed55_lib.py", encoding="utf-8").read())
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
out = []
for p in sys.argv[1:]:
    b = unreal.load_asset(p)
    for gn, g in bt_dsl.graphs(b).items():
        try: out += [p.split("/")[-1] + " " + z for z in umstellen(g, True)]
        except Exception as e: out.append(f"{p} {gn} FEHLER {str(e)[:100]}")
open("H:/ASH/Saved/qa/hm/ed55_b0.txt", "a", encoding="utf-8").write("\n".join(out) + "\n"); print("ED55-B0", len(out))
