exec(open('/tmp/tw.py').read().split('names=set()')[0])
import glob,os
names={}
for r in roots:
    for p in glob.glob(r+'/configs/gameplay/*.xml'):
        b=os.path.basename(p)
        if b not in names: names[b]=p
for b,p in sorted(names.items()):
    s=open(p,'rb').read().decode('cp1251','ignore')
    n=s.count('<specific_character')
    if n: print(b,n,p.split('/mods/')[-1].split('/')[0] if '/mods/' in p else 'BASE')
