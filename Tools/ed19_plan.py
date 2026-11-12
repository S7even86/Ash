# erzeugt plan_ed19.json: je Versuch (Name, Python-Code) -> Einstellung + Bild
import json, sys
def cap(code): return "cap=[c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in a.get_class().get_name() for c in a.get_components_by_class(unreal.SceneCaptureComponent2D)][0]\n" + code
FL = "def fl(n,v):\n    L=list(cap.get_editor_property('show_flag_settings'))\n    L=[x for x in L if str(x.get_editor_property('show_flag_name'))!=n]\n    s=unreal.EngineShowFlagsSetting(); s.set_editor_property('show_flag_name', n); s.set_editor_property('enabled', v); L.append(s)\n    cap.set_editor_property('show_flag_settings', L)\n"
versuche = json.load(open(sys.argv[1], encoding="utf-8"))
st = [{"op":"wait","s":3},{"op":"taste","key":"Tab"},{"op":"wait","s":6}]
for name, code in versuche:
    if code: st.append({"op":"py","code":cap(FL+code)})
    st += [{"op":"wait","s":2},{"op":"shot","name":name},{"op":"wait","s":1.5}]
st.append({"op":"ende"})
json.dump({"schritte": st}, open("H:/ASH/Saved/qa/hm/plan_ed19.json","w",encoding="utf-8"))
