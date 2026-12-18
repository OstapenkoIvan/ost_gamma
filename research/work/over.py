import os,sys,re,hashlib,collections,json
sys.path.insert(0,'/home/claude/audit/work')
import luafn
MODS='/home/claude/user_gamma/gamma/mods'
en=[l.rstrip('\r\n') for l in open('/tmp/enabled.txt',encoding='utf-8') if l.strip()]
prov=collections.defaultdict(list)  # script -> [(prio, mod, path)]
for pr,m in enumerate(en):
    d=os.path.join(MODS,m,'gamedata','scripts')
    if not os.path.isdir(d): continue
    for f in os.listdir(d):
        if f.lower().endswith('.script'): prov[f.lower()].append((pr,m,os.path.join(d,f)))
def h(p): return hashlib.md5(open(p,'rb').read().replace(b'\r\n',b'\n')).hexdigest()
def info(p):
    lines,cl,funcs=luafn.parse(p)
    names=set(f['name'] for f in funcs if f['depth']==0 and f['name'] and f['name']!='<anon>')
    regs=set()
    for ln,l in enumerate(cl,1):
        if 'RegisterScriptCallback' in l and 'Unregister' not in l:
            m=re.search(r'RegisterScriptCallback\s*\(\s*["\'](\w+)["\']',lines[ln-1])
            if m: regs.add(m.group(1))
    return names,regs,len(lines)
isg=lambda m: m.startswith('G.A.M.M.A') or m.startswith("Jack Harris") 
rows=[]; n_over=0
for f,v in prov.items():
    if len(v)<2: continue
    v.sort()
    w=v[0]; hw=h(w[2])
    losers=[x for x in v[1:] if h(x[2])!=hw]
    if not losers: continue
    n_over+=1
    try: wn,wr,wl=info(w[2])
    except Exception as e: continue
    for x in losers:
        try: ln_,lr,ll=info(x[2])
        except Exception: continue
        lostf=sorted(ln_-wn); lostr=sorted(lr-wr)
        rows.append(dict(f=f,w=w[1],l=x[1],lostf=lostf,lostr=lostr,wl=wl,ll=ll,gw=isg(w[1]),gl=isg(x[1])))
json.dump(rows,open('over.json','w'),ensure_ascii=False)
print('overridden scripts with differing content:',n_over,'pairs:',len(rows))
sus=[r for r in rows if (r['lostf'] or r['lostr'])]
print('pairs with lost top-level functions or registrations:',len(sus))
print('  winner non-GAMMA over GAMMA loser:',sum(1 for r in sus if not r['gw'] and r['gl']))
print('  winner GAMMA:',sum(1 for r in sus if r['gw']))
print('  both non-GAMMA:',sum(1 for r in sus if not r['gw'] and not r['gl']))
