# opens and saves every map in the output folder through the MCP server: each must come back identical
import json,os,glob,re,shutil,collections
from lib import OUT,T
from mcp import S
os.makedirs(T+'/out2',exist_ok=True)
s=S(T+'/libs/empty',T+'/out2'); c=collections.Counter(); bad=[]
for src in sorted(glob.glob(OUT+'/*.dungeondraft_map')):
    n=os.path.basename(src)
    o=s.t('map_open',path=src); m=re.findall(r'map-\d+',o)
    if not m: c['no open']+=1; bad.append((n,o[:200])); continue
    r=s.t('map_save',map_id=m[0],path='x.dungeondraft_map',overwrite=True)
    if 'ERR' in r: c['no save']+=1; bad.append((n,r[:200])); continue
    a=open(src,encoding='utf-8').read(); b=open(T+'/out2/x.dungeondraft_map',encoding='utf-8').read()
    c['same' if a==b else 'diff']+=1
    if len(o)>12: c['warned']+=1; print(n,o[:200].replace('\n',' | '))
    if a!=b:
        for x,y in zip(a.split('\n'),b.split('\n')):
            if x!=y: bad.append((n,x.strip()[:160],y.strip()[:160])); break
print(c); [print(b) for b in bad[:30]]
