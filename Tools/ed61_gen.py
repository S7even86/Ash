import ast,re
t=open("H:/ASH/Saved/qa/ui61/kl2.txt",encoding="utf-8").read().split("\n")
d={}
for l in t:
    m=re.match(r"(Zeilen|Plaetze|Modelle|Materialien|Masken) \d+: (.*)",l)
    if m: d[m.group(1)]=ast.literal_eval(m.group(2))
Z,P,M=d["Zeilen"],d["Plaetze"],d["Modelle"]
rows=[(z,p,m) for z,p,m in zip(Z,P,M) if p in("Body","Legs","Feet") and m!="None"]
print(len(rows))
for r in rows: print(r)
import json; json.dump(rows,open("G:/Game/Tools/_ed61_rows.json","w"))
