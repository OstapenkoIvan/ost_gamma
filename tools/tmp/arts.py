exec(open('/home/claude/scripts/ures2.py').read())
import re
def fl(x):
    try: return float(str(x).split(';')[0].strip())
    except: return None
out=[]
for n in S:
    kv=coll(n)
    if kv.get('class','').strip() not in ('SCRPTART','ARTEFACT') and not n.startswith('af_'): continue
    a=kv.get('hit_absorbation_sect','').strip()
    if not a: continue
    akv=coll(a)
    sh=fl(akv.get('shock_immunity',0)) or 0
    if sh<=0: continue
    if n.startswith('af_ah') or 'lead_box' in n or n.endswith(('_af_aam','_af_iam','_af_aac','_af_aac')): continue
    out.append((sh,n,fl(kv.get('radiation_restore_speed',0)),fl(akv.get('telepatic_immunity',0)),kv.get('inv_name','').strip()))
for o in sorted(out,reverse=True)[:30]: print(o)
