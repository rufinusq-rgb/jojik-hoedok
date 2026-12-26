# 반쪽(책 한 쪽)마다: OCR 글자 + 굵기(가로 획 두께 중앙값)·색 특징
import fitz,json,sys,numpy as np,re,pickle
from multiprocessing import Pool
S=4.79
def pagelist():
    L=[]
    order=list(range(3,103))+list(range(431,451))+list(range(103,418))
    for k in order:
        for side in (0,1): L.append((k,side))
    L=L[1:]   # 첫 쪽(머리말 끝) 왼쪽 제외 → 책 11쪽부터
    return [(k,s,11+n) for n,(k,s) in enumerate(L)]
def work(a):
    k,side,lab=a; d=work.d
    p=d[k]; x0=420.5*side; clip=fitz.Rect(x0,0,x0+420.5,595)
    pm=p.get_pixmap(matrix=fitz.Matrix(S,S),clip=clip,alpha=False)
    im=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3)
    lum=im.min(axis=2)
    ink=im.max(axis=2)<150
    out=[]
    def runs(a):
        z=np.zeros((a.shape[0],a.shape[1]+2),np.int8); z[:,1:-1]=a
        df=np.diff(z,axis=1); st=np.where(df==1); en=np.where(df==-1); rl=en[1]-st[1]; rl=rl[rl<16]
        return float(np.mean(np.sort(rl)[len(rl)//5:max(1,len(rl)*3//5)])) if len(rl)>4 else 0
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            cs=[c for s in l['spans'] for c in s['chars']]
            vis=[c for c in cs if c['c'].strip()]
            if not vis: continue
            cx=(l['bbox'][0]+l['bbox'][2])/2
            if (cx>=420.5)!=(side==1): continue
            y0,y1=l['bbox'][1],l['bbox'][3]
            F=[]
            for c in cs:
                X0,Y0,X1,Y1=c['bbox']; X0-=x0; X1-=x0
                if not c['c'].strip(): F.append((c['c'],round(X0,1),round(X1,1),0,0,0)); continue
                a=ink[max(0,int(Y0*S)):int(Y1*S)+1,max(0,int(X0*S)):max(1,int(X1*S)+1)]
                q=im[max(0,int(Y0*S)):int(Y1*S)+1,max(0,int(X0*S)):max(1,int(X1*S)+1)].astype(int)
                th=0;tv=0;red=0
                if a.size and a.any():
                    th=runs(a); tv=runs(a.T)
                    m=a; red=float((q[...,0]-q[...,2])[m].mean())
                F.append((c['c'],round(X0,1),round(X1,1),round(th,2),round(red),round(tv,2)))
            # 배경색: 줄 왼쪽 여백
            yy=int((y0+y1)/2*S); xx=int((l['bbox'][0]-x0)*S)
            bg=im[max(0,yy-8):yy+8,max(0,xx-14):max(1,xx-4)]
            bgv=[int(v) for v in np.median(bg.reshape(-1,3),axis=0)] if bg.size else [255]*3
            out.append(dict(b=[round(l['bbox'][0]-x0,1),round(y0,1),round(l['bbox'][2]-x0,1),round(y1,1)],t=''.join(c['c'] for c in cs).strip(),F=F,bg=bgv))
    return dict(k=k,s=side,lab=lab,L=out)
def init(): work.d=fitz.open('/home/claude/work/book.pdf')
if __name__=='__main__':
    P=pagelist(); print(len(P),P[0],P[-1])
    if len(sys.argv)>1: P=[p for p in P if p[2] in map(int,sys.argv[1:])]
    with Pool(2,init) as pl: R=pl.map(work,P,chunksize=8)
    pickle.dump(R,open('/home/claude/work/feat.pkl','wb'))
