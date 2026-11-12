# erzeugt plan_ed19.json fuer ed19_play.py: je Versuch (Name, Python-Code im Play) -> Bild. Aufruf: ed20_plan.py versuche.json  (Liste [[name, code],...]); code darf leer sein
import json, sys
CAP = "cap=[c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in a.get_class().get_name() for c in a.get_components_by_class(unreal.SceneCaptureComponent2D)][0]\nlt=[c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in a.get_class().get_name() for c in a.get_components_by_class(unreal.PointLightComponent)][0]\n"
st = [{"op": "wait", "s": 3}, {"op": "taste", "key": "Tab"}, {"op": "wait", "s": 6}]
for name, code in json.load(open(sys.argv[1], encoding="utf-8")):
    if code: st.append({"op": "py", "code": CAP + code})
    st += [{"op": "wait", "s": 2}, {"op": "shot", "name": name}, {"op": "wait", "s": 1.5}]
st.append({"op": "ende"})
json.dump({"schritte": st}, open("H:/ASH/Saved/qa/hm/plan_ed19.json", "w", encoding="utf-8"))
