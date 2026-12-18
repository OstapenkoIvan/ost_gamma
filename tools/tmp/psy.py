exec(open('/home/claude/scripts/ures2.py').read())
import re
names={}
import glob
for p in glob.glob('/home/claude/gamma_repo/G.A.M.M.A/modpack_addons/287-*/gamedata/configs/text/rus/*.xml'):
    s=open(p,'rb').read().decode('cp1251','ignore')
    for i,v in re.findall(r'<string id="([^"]+)">\s*<text>(.*?)</text>',s,re.S): names.setdefault(i,v.strip())
for n in S:
    kv=coll(n)
    for k in ('boost_telepat_protection','boost_psy_health_restore','boost_telepat_immunity'):
        v=kv.get(k)
        if v:
            try: x=float(v.split(';')[0])
            except: continue
            if x>0: print(n,names.get(kv.get('inv_name','').strip(),kv.get('inv_name')),k,x,kv.get('boost_time','').strip())
