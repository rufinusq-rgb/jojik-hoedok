from cand import *
import numpy as np,collections
def split(l,mk):
    """고딕 앞부분이 끝나는 F index(포함)와 뒤에 남는 글자 수"""
    F=l['F'];z=l['z'];vis=[i for i,x in enumerate(F) if x[0].strip()][mk:]
    if not vis: return None
    cum=np.cumsum([0]+[z[i] for i in vis]); tot=cum[-1]
    # 앞 k개 고딕, 나머지 명조: score=cum[k]-(tot-cum[k])
    sc=2*cum-tot; k=int(np.argmax(sc)); full=sc[-1]; k0=k
    if sc[k]-full<5: k=len(vis)       # 뒤가 확실히 명조일 때만 나눈다
    if k<len(vis) and sum(z[i]<-1 for i in vis[k:])<3 and k: k=len(vis)
    if k0 and cum[k0]/k0<.25: k=0
    if not k0: k=0
    return dict(k=k,n=len(vis),end=vis[k-1] if k else None,m=float(cum[k]/k) if k else float(tot/len(vis)),tot=float(tot/len(vis)))
