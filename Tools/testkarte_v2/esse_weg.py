# Testkarte V2 (29.10., S7even hat die Esse gestrichen: Stahl am Schmelzofen über den Schmiede-Beruf): nimmt die Esse (BP_AshForge)
# samt Schild „Esse“ und dessen Täfelchen (Tafel + Pfahl aus taefelchen.py) von der Karte. Wiederholbar, findet beim zweiten Lauf nichts.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/esse_weg.py   → Log ASH-NEU
import unreal, re
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ESSE = re.compile(r"Esse(?!n)")          # nicht „Essen“
w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alle = eas.get_all_level_actors()
    weg = [a for a in alle if a.get_class().get_name() == "BP_AshForge_C" or ESSE.search(a.get_actor_label())]
    schilder = [a.get_actor_location() for a in weg if isinstance(a, unreal.TextRenderActor)]
    weg += [a for a in alle if a.get_actor_label().startswith("V2_Taefelchen_") and a not in weg
            and any(((a.get_actor_location() - p) * unreal.Vector(1, 1, 0)).length() < 15 for p in schilder)]
    namen = [a.get_actor_label() for a in weg]
    for a in weg: eas.destroy_actor(a)
    ok = les.save_current_level() if weg else True
    log(f"{'PASSED' if ok else 'FAILED'} Esse weg: {len(namen)} Teile {namen}; gespeichert={ok}")
