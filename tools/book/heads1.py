from cls import *
ROM={'Ⅰ':1,'Ⅱ':2,'Ⅲ':3,'Ⅳ':4,'Ⅴ':5,'Ⅵ':6,'Ⅶ':7,'Ⅷ':8,'Ⅸ':9,'Ⅹ':10}
LV=dict(R=3,d=4,p=5,b=6,c=7)
NOPG=set(list(range(11,14))+list(range(36,42))+list(range(281,293))+list(range(546,559))+list(range(875,880)))
def isbox(bg): return not(bg[0]>=249 and bg[1]>=246 and bg[2]>=243)
def margin(P):
    red=[c['b'][0] for c in cands(P) if c['k'] in 'Rd' and c['red']>30 and c['b'][0]<62 and not isbox(c['bg'])]
    return st.median(red) if red else None
def run():
    H=[];drop=[];M0={}
    ev={};
    for P in R:
        m=margin(P)
        M0[P['lab']]=m
    RAW=dict(M0)
    # 여백은 짝/홀 스캔마다 비슷 → 없으면 본문 x로
    for P in R:
        lab=P['lab']
        if lab in NOPG: continue
        m=M0[lab]
        if m is None:
            near=sorted((abs(q-lab),v) for q,v in RAW.items() if v is not None and q%2==lab%2)[:5]
            m=st.median([v for _,v in near]); M0[lab]=m
        for c in cands(P):
            if c['b'][1]<62 or c['b'][1]>562: continue
            g=split(c['l'],c['mk']); c['g']=g; dx=c['b'][0]-m; k=c['k']; c['dx']=dx; why=''
            if isbox(c['bg']): why='box'
            elif k in 'Rd':
                if c['red']<=30: why='notred'
                elif abs(dx)>6: why='x'
            elif k=='p':
                if not 6<=dx<=16: why='x'
                elif g and g['k']==0 and g['tot']<-1.6 and c['b'][2]-c['b'][0]>150: why='serif'
            elif k=='b':
                if not 16<=dx<=27: why='x'
                elif g and g['k']==0 and g['tot']<-1.6 and c['b'][2]-c['b'][0]>150: why='serif'
            elif k=='c':
                if dx>50 or dx<4: why='x'
                elif not g: why='none'
                elif g['k']==0: why='serif'
            c['why']=why
            (drop if why else H).append(c)
    return H,drop,M0
if __name__=='__main__':
    H,drop,M0=run()
    print(len(H),collections.Counter(c['k'] for c in H)); print(collections.Counter((c['k'],c['why']) for c in drop))
    for k,w in (('R','box'),('R','notred'),('R','x'),('d','notred'),('d','x'),('p','x'),('p','serif'),('b','x'),('b','serif'),('c','none'),('c','x')):
        print('###',k,w); 
        L=[c for c in drop if c['k']==k and c['why']==w]
        for c in L[:45]: print(c['lab'],round(c['dx'],1),c['red'],c['g'] and round(c['g']['tot'],1),c['t'][:60])
