import unreal, json
if not hasattr(unreal, "ToolsetRegistry"): raise RuntimeError("ED65_NICHT_EDITOR")
ARGS=json.loads('["Get Relative Camera Location","Get Camera Relative Rotation","Get Camera FOV","Set Component Visibility"]')
OUT="H:/ASH/Saved/qa/ui75/_out.txt"
exec(open('G:/Game/Tools/ed75_a8.py',encoding="utf-8").read())
print(open(OUT,encoding="utf-8").read() if __import__("os").path.exists(OUT) else "")
