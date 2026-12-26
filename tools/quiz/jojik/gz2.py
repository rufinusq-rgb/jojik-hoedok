import fitz,glob,json,os,re,shutil
r4=lambda v:round(float(v),4)
W0='/home/claude/work/q/pk/gz2/jojik'; shutil.rmtree('/home/claude/work/q/pk/gz2',ignore_errors=True); os.makedirs(W0+'/data/quiz'); os.makedirs(W0+'/quiz/gz2')
HINT=json.load(open('gz2hint.json')) if os.path.exists('gz2hint.json') else {}
SH=[('03',2,['7~8장','8~9장'],6),('05',3,['1~3장','4~6장'],0),('08',3,['6장 리더십','6~7장'],6),('10',4,['1~2장','3~4장'],0),('13',4,['5~6장'],0)]
# 앞줄에 이어지는 줄
CONT=('달라질 수','소시오메트리__','행동주의학파','인지론학파','집단 발전모형','게르식','(1930','(1940','연구 (1945','- 독','- 생/사','leadership) (1970','(Leader-Member','theory)','대체이론과','heuristic)','bipolarization','method))','의사결정 방식들','Simon의','context)','이루어지는','조직 내부 특성','(contingency factors)','대두배경','부적응','(competing','배경 및 방법','문화, 기술','개념, 목적','리더십 이론(situational','규범이론')
S=[];n=0;cur=0
TT={}
for z,py,subs,carry in SH:
    d=fitz.open(glob.glob(f'/home/claude/in3/z{z}/자료3*.pdf')[0]); cur=carry
    for i,p in enumerate(d):
        n+=1; W,H=p.rect.width,p.rect.height; img=f's{n}.jpg'; p.get_pixmap(matrix=fitz.Matrix(1800/W,1800/W),alpha=False).save(f'{W0}/quiz/gz2/{img}',jpg_quality=82)
        B=lambda bs,pd=2:[r4((min(b[0] for b in bs)-pd)/W),r4((min(b[1] for b in bs)-2)/H),r4((max(b[2] for b in bs)-min(b[0] for b in bs)+2*pd)/W),r4((max(b[3] for b in bs)-min(b[1] for b in bs)+3)/H)]
        L=[]
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                t=' '.join(''.join(s['text'] for s in l['spans']).split()); sz=max(s['size'] for s in l['spans']); bb=l['bbox']
                if t and sz>=10.9: L.append((0 if bb[0]<293 else 1 if bb[0]<552 else 2,bb[1],bb,sz,t))
        L.sort(key=lambda x:(x[0],x[1])); ch=[];kws=[];seen=set()
        for c,y,bb,sz,t in L:
            m=re.match(r'^제(\d+)장$',t)
            if m:
                cur=int(m[1]); tb=[(x[2],x[4]) for x in L if x[3]>=13.9 and x[2][0]>bb[2] and x[2][0]<bb[2]+40 and abs(x[2][1]-bb[1])<20]
                tt=' '.join(a for _,a in tb); TT[py,cur]=tt; ch.append(dict(no=cur,t=tt,box=B([bb]),tbox=B([b for b,_ in tb],3))); continue
            if sz>=13.9: continue
            if t.startswith(CONT) or t.startswith(': '):
                k=kws[-1]; k['t']+=' '+t; k['_b'].append(bb); continue
            kws.append(dict(ch=cur,t=t,_b=[bb]))
        for k in kws:
            if k['ch'] not in [c['no'] for c in ch]: ch.insert(0,dict(no=k['ch'],t=TT[py,k['ch']]))
            k['box']=B(k.pop('_b')); h=HINT.get(f"{py}|{k['ch']}|{k['t']}")
            if h:
                if h.startswith('?'): k['q']=h[1:]
                else: k['h']=h
        S.append(dict(pyeon=py,sub=subs[i],img=img,w=W,h=H,chapters=ch,kws=kws))
# 구조적 차원·상황요인 정리 표(그림이라 글자층이 없어 위치를 손으로 잡음). 좌표는 st3.png 오른쪽 절반(원본 841×595 비율)
p=fitz.open(glob.glob('/home/claude/in3/z12/자료3*.pdf')[0])[0]; W,H=p.rect.width,p.rect.height; n+=1; img=f's{n}.jpg'; p.get_pixmap(matrix=fitz.Matrix(1800/W,1800/W),alpha=False).save(f'{W0}/quiz/gz2/{img}',jpg_quality=82)
X0,PW,PH=1065.6,1065.6,753.7
K=[('Duncan',1120,1222,200,'Duncan'),('Thompson(환경)',1120,1258,231,'Thompson'),('Burns & Stalker',1120,1322,263,''),('Lawrence & Lorsch',1120,1362,294,''),('Pfeffer & Salancik',1120,1352,325,''),
 ('Woodward',1120,1262,404,''),('Perrow',1120,1218,435,''),('Thompson(기술)',1120,1258,466,'Thompson'),('제조/서비스',1120,1256,498,''),('사회기술시스템',1120,1290,529,''),('Aston group, Blau, Meyer',1120,1444,611,''),('Argyris, Meyhew, Aldrich',1120,1442,642,''),
 ('Chandler',1874,1994,232,''),('Child',1874,1944,264,''),('Porter',1874,1960,295,''),('Miles & Snow',1874,2044,327,''),('French & Raven',1874,2076,487,''),
 ('복잡성',1598,1660,411,''),('집권화',1598,1660,436,''),('공식화',1598,1660,462,''),('전문화',1598,1660,488,''),('권한계층',1588,1670,513,'')]
kws=[]
for t,x0,x1,yc,q in K:
    k=dict(ch=4,t=t,box=[r4((x0-X0-3)/PW),r4((yc-14)/PH),r4((x1-x0+6)/PW),r4(28/PH)]); h=HINT.get('4|4|'+t)
    if h: k['q' if h.startswith('?') else 'h']=h.lstrip('?')
    elif q: k['q']=q
    kws.append(k)
S.append(dict(pyeon=4,sub='4장 구조적 차원·상황요인',img=img,w=W,h=H,chapters=[dict(no=4,t=TT[4,4])],kws=kws))
json.dump(dict(v=1,id='gz2',qbase=998000,title='구조화 자료(3~13회차)',blanks=[],qspans=[],struct=S),open(W0+'/data/quiz/gz2.json','w'),ensure_ascii=False,separators=(',',':'))
for g in S: print(g['pyeon'],g['sub'],[(c['no'],c['t']) for c in g['chapters']],len(g['kws']))
