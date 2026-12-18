import re,sys,json
sys.path.insert(0,'/home/claude/audit/work')
import luafn
subs=json.load(open('subs.json'))
cb=sys.argv[1]
prof=json.load(open('prof.json'))
pm={}
for r in (prof[4],prof[7],prof[8]):
    for row in r['rows']:
        if row['cb']==cb:
            f=re.split(r'[\.:]',row['h'])[0]
            pm.setdefault(f,[]).append(row)
cache={}
def P(p):
    if p not in cache: cache[p]=luafn.parse(p)
    return cache[p]
FL=[('loop',r'\bfor\b|\bwhile\b'),('pairs',r'\bi?pairs\s*\('),('ini',r'ini_sys|system_ini|ini_file|SYS_GetParam|r_float_ex|r_string_ex|r_bool_ex|line_exist|section_exist|:r_\w+\('),('objbyid',r'object_by_id|get_object_by_id'),('alife',r'alife\(\)|alife_object'),('iter',r'iterate_\w+|inventory_for_each'),('storage',r'db\.storage|db\.OnlineStalkers'),('concat',r'\.\.'),('tblnew',r'=\s*\{|\(\s*\{|return\s*\{'),('fmt',r'string\.format|strformat|tostring'),('mcm',r'ui_mcm\.get|get_config|\.get\('),('console',r'get_console|exec_console|get_float|get_bool|get_string'),('ray',r'ray_pick|level\.ray|demonized_geometry_ray|get_target'),('hud',r'get_hud|GetStatic|AddCustomStatic|SetText'),('snd',r'sound_object|play')]
THR=re.compile(r'time_global\(\)|\btg\b|time_continual|device\(\)\.time|get_game_time|\btimer\b|next_update|last_update|_tmr|delay|throttle|\bskip\b|frame\s*%|\bticks?\b',re.I)
rows=[]
for s in subs.get(cb,[]):
    lines,cl,funcs=P(s['path'])
    h=s['handler']; nm=(cb if h=='self' else h).split('.')[-1].split(':')[-1]
    c=[f for f in funcs if f['name'] and f['name'].split('.')[-1].split(':')[-1]==nm]
    c.sort(key=lambda f:f['depth'])
    if not c: rows.append((s['file'],s['mod'],h,0,'?','NOBODY',s['line'])); continue
    f=c[0]; body='\n'.join(cl[f['start']-1:f['end']]); n=f['end']-f['start']+1
    head='\n'.join(cl[f['start']-1:min(f['end'],f['start']+14)])
    thr='T' if THR.search(head) and re.search(r'\breturn\b',head) else ('t' if THR.search(body) else '-')
    fl=[k for k,p in FL if re.search(p,body)]
    rows.append((s['file'],s['mod'],h,n,thr,','.join(fl),f"{f['start']}-{f['end']}"))
rows.sort(key=lambda r:(r[4],-r[3]))
for r in rows:
    f=r[0].replace('.script','')
    p=pm.get(f)
    ps=' '.join(f"{x['avg']:.0f}us×{x['cpf']:.1f}" for x in p) if p else ''
    print(f"{r[4]} {r[3]:4d} {r[0][:44]:44} {r[2][:30]:30} L{r[6]:10} {r[5]:60} {ps}")
