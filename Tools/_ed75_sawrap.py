import unreal
if hasattr(unreal, "ToolsetRegistry"): raise RuntimeError("ED75_EDITOR")
OUT="H:/ASH/Saved/qa/ui75/_sa_out.txt"
exec(open('G:/Game/Tools/ed75_s1.py',encoding="utf-8").read())
print(open(OUT,encoding="utf-8").read() if __import__("os").path.exists(OUT) else "")
