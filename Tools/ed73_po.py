import re,csv
p='H:/ASH/Content/Localization/Game/de/Game.po'
s=open(p,encoding='utf-8',newline='').read()
rows={r['Key']:r['de'] for r in csv.DictReader(open('G:/Game/Tools/ash_tables/ash_st_texte.csv',encoding='utf-8'))}
keys=["hm.b.empty_info","hm.b.title","hm.ch.last","hm.ch.level_played","hm.nw.default","hm.nw.default_id"]
for k in keys:
    pat=re.compile(r'(msgctxt "ST_AshUI,'+re.escape(k)+r'"\r?\nmsgid "[^\n]*"\r?\nmsgstr )"[^\n]*"')
    assert pat.search(s),k
    v=rows[k].replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')
    s=pat.sub(lambda m: m.group(1)+'"'+v+'"',s,count=1)
open(p,'w',encoding='utf-8',newline='').write(s)
print("ok")
