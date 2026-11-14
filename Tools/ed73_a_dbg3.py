exec(open("G:/Game/Tools/ed73_a_echt.py", encoding="utf-8").read().split("import sys\nmode")[0])
import re
c = code("HmEchtNeu")
c = re.sub(r"\(\|BPI_GameInstance_(\w+)", lambda m: "(Class|BPIGameInstance|BPIGameInstance" + m.group(1) + "(Message)", c)
lines = c.split("\n")
txt = "\n".join(lines[:14]); d = txt.count("(") - txt.count(")")
txt += ")"*d
open(OUT,"w",encoding="utf-8").write(txt+"\n"+str(d)+"\n"+lines[13])
