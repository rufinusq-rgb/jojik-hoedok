# 경영조직 교재(펼침면 PDF) → 편별 묶음(교재_rNN.zip 내용물). heads.json(mkheads.py)·feat2.pkl(feat.py→llr.py)이 있어야 한다.
import json,os,re,sys,pickle,numpy as np,warnings; warnings.filterwarnings('ignore')
import fitz
from PIL import Image
from multiprocessing import Pool
W,H=595.0,841.0; r4=lambda v:round(float(v),4); Z=1309/420.5
ED=[('r01',11,38,'제1편 조직행동 개관'),('r02',39,288,'제2편 개인 수준(individual level)'),('r03',289,554,'제3편 집단 수준(group level)'),('r04',555,878,'제4편 조직 수준(organizational level)')]
WD='/home/claude/work/out'
HD=json.load(open('/home/claude/work/heads.json'))
def init():
    global d,FT; d=fitz.open('/home/claude/work/book.pdf'); from fixocr import fix; FT={P['lab']:fix(P) for P in pickle.load(open('/home/claude/work/feat2.pkl','rb'))}
def inkrow(ink,x0,x1,y0,y1):
    """줄 상자(pt) → 글자 잉크의 위아래(pt). 줄 가운데에서 위아래로 넓힌다."""
    a=ink[:,max(0,int(x0*Z)):max(1,int(x1*Z)+1)]; row=a.any(axis=1); c=int((y0+y1)/2*Z); L=int(8*Z)
    cand=[k for k in range(max(0,c-9),min(len(row),c+10)) if row[k]]
    if not cand: return y0,y1
    s=min(cand,key=lambda k:abs(k-c)); t=b=s; gap=0
    k=s
    while k>max(0,c-L) and gap<3:
        k-=1
        if row[k]: t=k; gap=0
        else: gap+=1
    k=s; gap=0
    while k<min(len(row)-1,c+L) and gap<3:
        k+=1
        if row[k]: b=k; gap=0
        else: gap+=1
    return t/Z,(b+1)/Z
def inkcol(ink,x0,x1,y0,y1):
    a=ink[int(y0*Z):int(y1*Z)+1,max(0,int(x0*Z)):int(x1*Z)+1]; c=np.where(a.any(axis=0))[0]
    return (max(0,int(x0*Z))+c[0])/Z,(max(0,int(x0*Z))+c[-1]+1)/Z
def page(a):
    rk,first,lab=a; i=lab-first; P=FT[lab]; ox=420.5*P['s']
    pm=d[P['k']].get_pixmap(matrix=fitz.Matrix(Z,1851/595),clip=fitz.Rect(ox,0,ox+420.5,595),alpha=False)
    im=Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
    if im.size!=(1309,1851): im=im.resize((1309,1851),Image.LANCZOS)
    ar=np.asarray(im); ink=ar.max(axis=2)<150
    im.save(f'{WD}/{rk}/pages/{rk}/p{i:02d}.jpg',quality=72,optimize=True)
    X=lambda v:v/420.5; Y=lambda v:v/595
    search=[];words=[];tl=[]
    LL=[]
    for li,l in enumerate(P['L']):
        b=l['b']
        if b[1]>570 and re.match(r'^\d{10,}$',l['t']): continue
        y0,y1=inkrow(ink,b[0],b[2],b[1],b[3]); cy=(b[1]+b[3])/2
        if y1-y0<5.6: m=(y0+y1)/2; y0,y1=min(y0,b[1]),max(y1,b[3])
        y0-=.35;y1+=.35
        LL.append((l,li,b[0],y0,b[2],y1))
    LL.sort(key=lambda q:((q[3]+q[5])/2,q[2]))
    for l,li,x0,y0,x1,y1 in LL:
        search.append([i,r4(X(x0)),r4(Y(y0)),r4(X(x1-x0)),r4(Y(y1-y0)),re.sub(r'\s+','',l['t'])])
        cur=[]
        def flush():
            if cur:
                bs=[cur[0][1]]+[c[2] for c in cur]
                words.append([r4(X(bs[0])),r4(Y(y0)),r4(X(bs[-1]-bs[0])),r4(Y(y1-y0)),f'{li}-0',[r4(X(v)) for v in bs]])
        for c in l['F']:
            if c[0].strip(): cur.append(c)
            else: flush(); cur=[]
        flush()
        if .1<Y(y0)<.92 and len(l['t'])>=4: tl.append(X(x0))
    hs=[]
    for h in HD:
        if h['lab']!=lab: continue
        def rect(b,x1):
            y0,y1=inkrow(ink,b[0],x1,b[1],b[3]); a0,a1=inkcol(ink,b[0]-1.5,x1+1,y0,y1)
            if h.get('full') and b is h['l']:   # OCR이 끝 글자를 놓쳐도 잉크가 이어지는 데까지
                col=ink[int(y0*Z):int(y1*Z)+1].any(axis=0); k=int(a1*Z); g=0
                while k<int(362*Z) and g<int(7*Z):
                    k+=1
                    if col[k]: a1=(k+1)/Z; g=0
                    else: g+=1
            return [r4(X(a0)),r4(Y(y0)),r4(X(a1-a0)),r4(Y(y1-y0))]
        r=rect(h['l'],h['x1']); o=dict(p=i,lv=h['lv'],t=h['t'],x=r[0],y=r[1],w=r[2],h=r[3])
        if h['r2']: o['r2']=[rect(b,b[2]) for b in h['r2']]
        if h['lv']==6:   # 밑줄이 글자 바로 아래에 오게
            o['h']=r4(o['h']+1.8/595)
            for q in o.get('r2',[]): q[3]=r4(q[3]+1.8/595)
        hs.append(o)
    hs.sort(key=lambda h:h['y'])
    return dict(i=i,pg=dict(i=i,label=str(lab),w=W,h=H,tl=r4(min(max(min(tl) if tl else .121,.09),.25))),search=search,words=words,heads=hs)
if __name__=='__main__':
    from scholars import scholars
    for rk,a,b,title in ED:
        os.makedirs(f'{WD}/{rk}/pages/{rk}',exist_ok=True); os.makedirs(f'{WD}/{rk}/data',exist_ok=True)
        with Pool(2,init) as pl: Rz=pl.map(page,[(rk,a,l) for l in range(a,b+1)],chunksize=8)
        heads=[dict(p=0,lv=0,t=title,x=0,y=0,w=0,h=0),dict(p=2,lv=1,t=title.split()[0]+' 기출문제',x=0,y=0,w=0,h=0)]+[h for r in Rz for h in r['heads']]
        for k,h in enumerate(heads): h['id']='h%03d'%k
        n=title.split()[0]
        J=dict(round=int(rk[1:]),title=title,range=f'{n} ({a}~{b}쪽)',exam='',pages=[r['pg'] for r in Rz],heads=heads,blanks=[],links=[],dumunja=[],search=[s for r in Rz for s in r['search']],clues=[],maps={},stats=[],caseMarks=[],proseMarks=[],qspans=[],scholars=scholars(heads,a))
        json.dump(J,open(f'{WD}/{rk}/data/{rk}.json','w'),ensure_ascii=False,separators=(',',':'))
        json.dump({str(r['i']):r['words'] for r in Rz},open(f'{WD}/{rk}/data/{rk}_words.json','w'),separators=(',',':'))
        z=f'{WD}/경조_교재_{rk}.zip'
        if os.path.exists(z): os.remove(z)
        os.system(f'cd {WD}/{rk} && rm -rf jojik && mkdir jojik && ln -s ../data jojik/data && ln -s ../pages jojik/pages && zip -qr -0 "{z}" jojik && rm -rf jojik'); print(rk,len(Rz),len(heads),sum(len(g['items']) for g in J['scholars']),round(os.path.getsize(z)/1e6,1),'MB')
