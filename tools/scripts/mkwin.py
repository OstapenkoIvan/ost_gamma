#!/usr/bin/env python3
# Собирает /tmp/win/gamedata: для каждого относительного пути (нижний регистр) симлинк на файл-победитель.
# Порядок: включённые моды (/tmp/enabled.txt, первый = победитель) -> EXES (modded exes gamedata) -> VAN (ваниль scripts) -> ANOM (ваниль configs)
import os,sys
MODS='/home/claude/user_gamma/gamma/mods'
en=[l.rstrip('\r\n') for l in open('/tmp/enabled.txt',encoding='utf-8') if l.strip()]
roots=[(m,os.path.join(MODS,m,'gamedata')) for m in en]
roots+=[('EXES','/home/claude/user_anom/anomaly/gamedata'),('VAN','/home/claude/audit/vanilla/repo/gamedata'),('ANOM','/home/claude/anomaly_src/gamedata')]
OUT='/tmp/win/gamedata'
seen={}
idx=open('/tmp/win_index.tsv','w',encoding='utf-8')
for tag,root in roots:
    if not os.path.isdir(root): continue
    for dp,dn,fn in os.walk(root):
        for f in fn:
            ext=f.lower().rsplit('.',1)[-1]
            if ext not in ('script','ltx','xml','lua'): continue
            full=os.path.join(dp,f)
            rel=os.path.relpath(full,root).replace('\\','/').lower()
            if not (rel.startswith('scripts/') or rel.startswith('configs/')): continue
            if rel in seen:
                seen[rel].append(tag); continue
            seen[rel]=[tag]
            dst=os.path.join(OUT,rel)
            os.makedirs(os.path.dirname(dst),exist_ok=True)
            if os.path.lexists(dst): os.remove(dst)
            os.symlink(full,dst)
for rel,tags in sorted(seen.items()):
    idx.write(rel+'\t'+' | '.join(tags)+'\n')
print(len(seen),'files')
