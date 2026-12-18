import struct,sys
def chunks(b):
    p=0; out=[]
    while p+8<=len(b):
        cid,sz=struct.unpack_from('<II',b,p); p+=8
        out.append((cid&0x7fffffff,b[p:p+sz])); p+=sz
    return out
b=open(sys.argv[1],'rb').read()
top=dict((c,d) for c,d in chunks(b))
res=[]
for _,m in chunks(top[0x1002]):
    c=dict(chunks(m))
    mid=struct.unpack_from('<I',c[0x1000],0)[0]; name=c[0x1000][4:].split(b'\0')[0].decode('latin1')
    flags=struct.unpack_from('<I',c[0x1001],0)[0]
    shoot,bounce,vis,snd=struct.unpack_from('<4f',c[0x1003],0)
    res.append((name,mid,flags,shoot,vis,snd))
for r in sorted(res):
    print("%-40s id=%3d flags=%08x shoot=%.2f vis=%.2f snd=%.2f"%r)
