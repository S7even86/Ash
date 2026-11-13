import os,collections
roots=['J:/Lager/AshLager_Environment/Content','G:/Game/Ash/Content']
c=collections.Counter()
for r in roots:
    for dp,dn,fn in os.walk(r):
        p=dp.replace(chr(92),'/')
        k=p[len(r)+1:].split('/')
        key=r.split('/')[1]+':'+('/'.join(k[:2]) if k[0]=='Vendor' else k[0])
        n=sum(1 for f in fn if f.endswith('.uasset') and (f.startswith('SM_') or f.startswith('S_')))
        if n: c[key]+=n
for k,v in sorted(c.items(),key=lambda a:-a[1])[:45]: print(k,v)
