import struct,io,os,re,functools
from PIL import Image,ImageDraw
from lib import packfile,T,A,PCK
_t={}
def _table(p):
    f=open(p,'rb'); h=f.read(88); n=struct.unpack('<I',h[84:88])[0]; d={}
    for _ in range(n):
        L=struct.unpack('<I',f.read(4))[0]; nm=f.read(L).rstrip(b'\0').decode(); d[nm]=struct.unpack('<QQ',f.read(16)); f.read(16)
    return f,d
def _pk(k):
    if k not in _t:
        f,d=_table(PCK+'/Dungeondraft.pck' if k=='DD' else T+'/all/'+packfile[k])
        if k=='DD':
            m={}
            for q in d:
                if q.endswith('.stex'):
                    b=q.split('/')[-1]; b=re.sub(r'-[0-9a-f]{32}\.(s3tc\.)?stex$','',b); m.setdefault(b,[]).append(q)
            d=(d,m)
        _t[k]=(f,d)
    return _t[k]
@functools.lru_cache(maxsize=600)
def img(tex):
    if tex.startswith('res://packs/'):
        f,d=_pk(tex.split('/')[3]); o,s=d[tex]; f.seek(o); return Image.open(io.BytesIO(f.read(s))).convert('RGBA')
    f,(d,m)=_pk('DD')
    # resolve through .import for exactness
    imp=tex+'.import'
    if imp in d:
        o,s=d[imp]; f.seek(o); t=f.read(s).decode('utf8','replace'); q=re.search(r'path(?:\.s3tc)?="([^"]+)"',t)[1]
    else: q=m[tex.split('/')[-1]][0]
    o,s=d[q]; f.seek(o); b=f.read(s)
    for sig in (b'RIFF',b'\x89PNG'):
        i=b.find(sig)
        if 0<=i<200: return Image.open(io.BytesIO(b[i:])).convert('RGBA')
    raise ValueError('fmt '+tex)
def sheet(items,out,cols=12,cell=130,bg=(120,115,105),names=None):
    rows=-(-len(items)//cols); W=Image.new('RGB',(cols*cell,rows*(cell+22)),bg); D=ImageDraw.Draw(W)
    for i,t in enumerate(items):
        x,y=(i%cols)*cell,(i//cols)*(cell+22)
        try: im=img(t).copy()
        except Exception as e: D.text((x,y),str(e)[:20],fill='red'); continue
        im.thumbnail((cell-6,cell-6)); W.paste(im,(x+3,y+24),im)
        n=t.split('/')[-1].rsplit('.',1)[0].replace('[ADA]24_','').replace('Sci-Fi','SF'); n=re.sub(r'^(TDV\d+)_1_',r'\1 ',n); s=A[t]['size'] if t in A else None
        D.text((x+2,y),n[:21],fill='white'); D.text((x+2,y+11),(f'{s[0]:g}x{s[1]:g}' if s else ''),fill='yellow')
    W.save(out,quality=85)
