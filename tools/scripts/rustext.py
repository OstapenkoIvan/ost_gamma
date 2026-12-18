import glob,re,json,os
d={}
srcs=sorted(glob.glob('/home/claude/tosox/stalker-anomaly-gamedata/gamedata/configs/text/rus/*.xml'))+sorted(glob.glob('/home/claude/anomaly_src/gamedata/configs/text/rus/*.xml'))+sorted(glob.glob('/home/claude/user_gamma/gamma/mods/*/gamedata/configs/text/rus/*.xml'),reverse=True)
for f in srcs:
    try: s=open(f,encoding='cp1251',errors='ignore').read()
    except: continue
    for m in re.finditer(r'<string id="([^"]+)">\s*<text>(.*?)</text>',s,re.S): d[m.group(1)]=m.group(2).strip()
json.dump(d,open('/tmp/rus.json','w'),ensure_ascii=False); print(len(d))
