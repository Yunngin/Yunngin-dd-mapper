# draws every map in the output folder to Previews/*.jpg; name parts given as arguments narrow it
import glob,os,sys
from lib import OUT
import view
for p in sorted(glob.glob(OUT+'/*.dungeondraft_map')):
    n=os.path.basename(p)[:-17]
    if sys.argv[1:] and not any(a.lower() in n.lower() for a in sys.argv[1:]): continue
    print(n,view.show(n,40,axes=False),flush=True)
