import fitz,json,os,re,shutil,zipfile,warnings; warnings.filterwarnings('ignore')
from PIL import Image
r4=lambda v:round(float(v),4); O='/home/claude/work/packs'; shutil.rmtree(O,ignore_errors=True)
os.makedirs(f'{O}/data/quiz')
def zipit(name,ids):
    with zipfile.ZipFile(f'/home/claude/work/out/{name}','w',zipfile.ZIP_STORED) as z:
        for i in ids:
            z.write(f'{O}/data/quiz/{i}.json',f'jojik/data/quiz/{i}.json')
            for f in sorted(os.listdir(f'{O}/quiz/{i}')): z.write(f'{O}/quiz/{i}/{f}',f'jojik/quiz/{i}/{f}')
# ---- 구조화 자료
os.makedirs(f'{O}/quiz/gz1'); d=fitz.open('/mnt/user-data/uploads/Downloads/자료4_구조화 자료(마인드맵 지도찾기 자료).pdf'); S=[]
# 자동 연결이 못 찾거나 다른 곳을 가리키는 키워드 → 목차 글자 앞부분(h)
HINT=json.load(open('/home/claude/work/gzhint.json')) if os.path.exists('/home/claude/work/gzhint.json') else {}
for i,p in enumerate(d):
    W,H=p.rect.width,p.rect.height; img=f's{i+1}.jpg'; p.get_pixmap(matrix=fitz.Matrix(1800/W,1800/W),alpha=False).save(f'{O}/quiz/gz1/{img}',jpg_quality=82)
    L=[]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=' '.join(''.join(s['text'] for s in l['spans']).split())
            if t: L.append((l['bbox'],max(s['size'] for s in l['spans']),t))
    B=lambda bs,pd=2:[r4((min(b[0] for b in bs)-pd)/W),r4((min(b[1] for b in bs)-1)/H),r4((max(b[2] for b in bs)-min(b[0] for b in bs)+2*pd)/W),r4((max(b[3] for b in bs)-min(b[1] for b in bs)+2)/H)]
    ch=[]
    for bb,sz,t in L:
        m=re.match(r'^제(\d+)장$',t)
        if m:
            tb=[(b,x) for b,s,x in L if s>=13.9 and x!=t and b[0]>bb[2] and b[0]<bb[2]+40 and abs(b[1]-bb[1])<20]
            ch.append(dict(no=int(m[1]),t=' '.join(x for _,x in tb),box=B([bb]),tbox=B([b for b,_ in tb],3),_b=bb))
    kws=[]
    for bb,sz,t in L:
        if sz<11.9 or sz>13.5: continue
        c=max((c for c in ch if c['_b'][1]<bb[1] and -20<bb[0]-c['_b'][0]<60),key=lambda c:c['_b'][1])
        k=dict(ch=c['no'],t=t,box=B([(bb[0],bb[1]-2,bb[2],bb[3]+1)])); py=[1,2,2][i]; h=HINT.get(f"{py}|{c['no']}|{t}")
        if h: k['h']=h
        kws.append(k)
    for c in ch: del c['_b']
    S.append(dict(pyeon=[1,2,2][i],sub='1~3장' if i<2 else '4~6장',img=img,w=W,h=H,chapters=ch,kws=kws))
json.dump(dict(v=1,id='gz1',qbase=999000,title='구조화 자료(1회차)',blanks=[],qspans=[],struct=S),open(f'{O}/data/quiz/gz1.json','w'),ensure_ascii=False,separators=(',',':'))
zipit('경조_구조화자료.zip',['gz1'])
# ---- 모의고사
HD=json.load(open('/home/claude/work/heads.json'))
def head(lab,pre): return next(h for h in HD if h['lab']==lab and h['t'].startswith(pre))
RK=[('r01',11,38),('r02',39,288),('r03',289,554),('r04',555,878)]
def spans(q,a,z,mock):
    """목차 a부터 목차 z 바로 앞까지를 쪽마다"""
    (la,ta),(lz,tz)=a,z; ya=head(la,ta)['l'][1]-4; yz=head(lz,tz)['l'][1]-5; o=[]
    for lab in range(la,lz+1):
        y0=ya if lab==la else 68; y1=yz if lab==lz else 548
        if y1-y0<12: continue
        rk,f,_=next(r for r in RK if r[1]<=lab<=r[2]); o.append(dict(rk=rk,q=q,p=lab-f,y=r4(y0/595),h=r4((y1-y0)/595),mock=mock))
    return o
SC=1500/595
def qimg(pid,pdf,name,parts):
    p=fitz.open(pdf)[0]; ims=[]
    for y0,y1 in parts:
        pm=p.get_pixmap(matrix=fitz.Matrix(SC,SC),clip=fitz.Rect(25,y0,585,y1),alpha=False); ims.append(Image.frombytes('RGB',(pm.width,pm.height),pm.samples))
    ch=sum(i.height for i in ims)+30; C=Image.new('RGB',(1500,int(1500*841/595)),'white'); y=12
    for i in ims: C.paste(i,(40,y)); y+=i.height
    C.save(f'{O}/quiz/{pid}/{name}',quality=85); return [dict(img=name,r=[0,0,1,r4(ch/C.height)])]
def yof(pdf,t): return next(b[1] for b in fitz.open(pdf)[0].get_text('words') if b[4].startswith(t) and b[0]<590) 
def lines(pdf):
    return [(l['bbox'],''.join(s['text'] for s in l['spans'])) for b in fitz.open(pdf)[0].get_text('dict')['blocks'] for l in b.get('lines',[]) if l['bbox'][0]<590]
def mock(pid,pdf,no,nm,rng,items,qbase,al):
    os.makedirs(f'{O}/quiz/{pid}',exist_ok=True); L=[(b,t.replace('\x01','')) for b,t in lines(pdf)]; y=lambda s:next(b[1] for b,t in L if s in t)-4
    n=len(items); ys=[y(f'물음 {k+1})') for k in range(n)]+[y('모의고사 응시')-55]; stem=(y('【문제 1】'),ys[0]); its=[];sp=[]
    for k,(ty,ans,ss) in enumerate(items):
        its.append(dict(q=k+1,type=ty,al=al,ask=qimg(pid,pdf,f'a{k+1}.jpg',[stem,(ys[k],min(ys[k+1],ys[k]+62))]),ans=ans))
        for a,z in ss: sp+=spans(k+1,a,z,nm)
    json.dump(dict(v=1,id=pid,qbase=qbase,quiz=dict(title=f'{nm}고사 {no}회',part=f'{no}회 {nm}고사',range=rng,items=its),blanks=[],qspans=sp),open(f'{O}/data/quiz/{pid}.json','w'),ensure_ascii=False,separators=(',',':'))
    print(pid,len(its),len(sp))
os.makedirs(f'{O}/quiz/m07'); b=fitz.open('best.pdf')
for i in range(6): b[i].get_pixmap(matrix=fitz.Matrix(1300/595,1300/595),alpha=False).save(f'{O}/quiz/m07/h{i+1}.jpg',jpg_quality=80)
P=lambda i,y0=0,y1=1:dict(img=f'h{i}.jpg',r=[.03,y0,.94,r4(y1-y0)])
mock('m07','q07.pdf',7,'중간','제2편 제5장 가치관',[
 ('물음 1) 10점',[P(1),P(2),P(3,0,.235)],[((109,'Ⅰ.'),(110,'3.')),((111,'1. 로키치'),(113,'2. 알포트'))]),
 ('물음 2) 15점',[P(3,.2,1),P(4),P(5),P(6)],[((115,'2. 홉스테드'),(119,'3. 홉스테드'))])],207000,'최고답안 샘플(첨삭본)')
mock('m14','q14.pdf',14,'기말','제3편 제6장 리더십',[
 ('물음 1) 20점',[],[((452,'(1) 피들러'),(455,'(2) 허시'))]),
 ('물음 2) 20점',[],[((455,'(2) 허시'),(458,'(3) 하우스'))]),
 ('물음 3) 10점',[],[])],214000,'해설지가 아직 없습니다. 아래 「교재에서 보기」로 확인하세요.')
zipit('경조_모의고사.zip',['m07','m14'])
# 한꺼번에
zipit('경조_구조화_모의고사_추가.zip',['gz1','m07','m14'])
