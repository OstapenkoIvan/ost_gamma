exec(open('/home/claude/scripts/ures2.py').read())
for n in S:
    kv=coll(n)
    v=kv.get('boost_electro_immunity')
    if v:
        try: x=float(v.split(';')[0])
        except: continue
        if x>0: print(n,x,kv.get('boost_time','').strip(),kv.get('inv_name','').strip())
