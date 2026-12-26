from cand import *
import collections,numpy as np,pickle
def seqs():
    for P in R:
        if 13<=P['lab']<=874: yield P
Gd,Sf=collections.defaultdict(list),collections.defaultdict(list)
for P in seqs():
    cs={id(c['l']):c for c in cands(P)}
    for l in P['L']:
        if l['b'][1]<62 or l['b'][1]>560 or l['bg'][0]<248: continue
        c=cs.get(id(l)); F=[x for x in l['F'] if x[0].strip() and x[5]]
        if c is None:
            if l['b'][2]-l['b'][0]>230: 
                for x in F: Sf[x[0]].append((x[3],x[5]))
        elif (c['k'] in 'Rd' and c['red']>30) or (c['k'] in 'pb' and c['tv']>=2.8 and len(F)<22):
            for x in F: Gd[x[0]].append((x[3],x[5]))
allG=np.array([v for L in Gd.values() for v in L]); allS=np.array([v for L in Sf.values() for v in L])
print(len(allG),allG.mean(0),allG.std(0),len(allS),allS.mean(0),allS.std(0))
def stat(D,A):
    m0=A.mean(0); s0=A.std(0); O={}
    for ch,L in D.items():
        a=np.array(L); n=len(a); k=6
        m=(a.sum(0)+k*m0)/(n+k); s=np.sqrt((((a-m)**2).sum(0)+k*s0**2)/(n+k)); O[ch]=(m,np.maximum(s,.3))
    return O,(m0,s0)
G,g0=stat(Gd,allG); S,s0=stat(Sf,allS)
def llr(ch,th,tv):
    if not tv: return 0.0
    m,s=G.get(ch,g0); a=-(((np.array([th,tv])-m)/s)**2/2).sum()-np.log(s).sum()
    m,s=S.get(ch,s0); b=-(((np.array([th,tv])-m)/s)**2/2).sum()-np.log(s).sum()
    return float(np.clip(a-b,-3,3))
for P in R:
    for l in P['L']:
        l['z']=[llr(x[0],x[3],x[5]) if re.match(r'[가-힣A-Za-z]',x[0]) else 0 for x in l['F']]
pickle.dump(R,open('/home/claude/work/feat2.pkl','wb'))
# 확인
ok=[];bad=[]
for P in seqs():
    for c in cands(P):
        z=[v for v in c['l']['z'][c['mk']:] if v]; m=np.mean(z[:8]) if z else 0
        (ok if c['k'] in 'dR' and c['red']>30 else bad if False else []).append(m)
print(np.percentile(ok,[0,1,2,5,10,50]))
