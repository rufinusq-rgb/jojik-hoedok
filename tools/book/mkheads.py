# 목차 확정: 자동 분류 + 눈으로 확인한 보정 → heads.json (책 쪽, 단, 글자, 사각형들)
from gaps import *
from fixocr import fix
BY={P['lab']:fix(P) for P in R}
def line(lab,y,x=None):
    L=[l for l in BY[lab]['L'] if abs(l['b'][1]-y)<4 and (x is None or abs(l['b'][0]-x)<4)]
    return min(L,key=lambda l:l['b'][0])
# (쪽, y) → 제외
EXC={(200,73),(789,348),(428,221),(577,437),(577,465)}
# OCR이 글자를 놓친 제목: (쪽, y, 단, 글자)
FIX={(225,267):(6,"2) A의 산출/투입 < B의 산출/투입"),(225,328):(6,"3) A의 산출/투입 > B의 산출/투입"),
     (361,259):(5,"(2) 갈등 주체에 따른 분류(Stoner, 1978)"),(668,282):(6,"4) 수평적 외부 네트워크(전략적 제휴)"),
     (852,322):(6,"4) 기술 변화(technology innovation)"),(755,259):(5,"(2) 차일드(J. Child)의 전략적 선택이론(strategic choice theory)"),
     (576,231):(7,"② 계전기 조립실험(relay room experiment, 1927~1929)"),(629,178):(7,"② 조정 압력: 집권화(centralization)"),
     (836,412):(7,"③ 재동결(refreezing) (조직 학습(organizational learning))")}
ADDC={(478,72),(786,422),(736,340),(232,231)}
def getheads():
    out=[]
    def add(lab,lv,l,end=None,t=None,mk=1): out.append(dict(lab=lab,lv=lv,l=l,end=end,t=t,mk=mk))
    last={}
    cs=sorted(H+[d for d in drop if d['k'] in 'cbp'],key=lambda c:(c['lab'],c['b'][1],c['b'][0]))
    deep=False   # ⅰ) 아래에 있는 ①인지
    seen=set()
    for c in cs:
        lab,y,k=c['lab'],round(c['b'][1]),c['k']; key=next(((lab,yy) for yy in range(y-3,y+4) if (lab,yy) in FIX),None)
        near=lambda S:any((lab,yy) in S for yy in range(y-3,y+4))
        if key:
            if key in seen: continue
            seen.add(key); add(lab,FIX[key][0],c['l'],None,FIX[key][1]); deep=False; continue
        body=re.sub(r'\s','',c['t'])[c['mk']:]
        if c['why']=='none' or (c in H and not re.search(r'[가-힣A-Za-z]',body)):
            nb=[l for l in BY[lab]['L'] if l is not c['l'] and abs(l['b'][1]-c['b'][1])<4 and 0<=l['b'][0]-c['b'][2]<6]
            if nb and nb[0]['z'] and np.mean([v for v in nb[0]['z'] if v] or [-1])>0.8 and c['dx']<34:
                l=nb[0]; add(lab,LV[k],dict(b=[c['b'][0],min(c['b'][1],l['b'][1]),l['b'][2],max(l['b'][3],c['b'][3])],t=c['t']+' '+l['t'],F=c['l']['F']+l['F'],z=c['l']['z']+l['z']),None,None,1)
            continue
        if near(ADDC) and k=='c': add(lab,7,c['l'],None,None,1); continue
        if c['why']: continue
        if near(EXC): continue
        lv=LV[k]
        if (lab,k)==(359,'b') : lv=5
        if k=='c':
            if c['dx']>40: continue
            if lab==665 and c['dx']>28: continue
            g=c['g']
            if g['n']>12 and g['k']<2: continue
        g=c['g'];end=None
        if g and g['k'] and g['n']-g['k']>3: end=g['end']
        if end is not None:
            F=c['l']['F']; T=[x[0] for x in F]
            if '<' in T[:8] and '>' in T: end=T.index('>')
            elif any(ch in ':：' for ch in T[max(0,end-3):end+6]):
                j=next(i for i in range(max(0,end-3),end+6) if i<len(T) and T[i] in ':：'); end=j-1
            elif k!='c': end=None
        add(lab,lv,c['l'],end,None,c['mk'])
    for lab,y,lv,t in ((359,None,5,None),(755,259.3,5,"(2) 차일드(J. Child)의 전략적 선택이론(strategic choice theory)")):
        if lab==359:
            d=next(d for d in drop if d['lab']==359 and d['k']=='b' and '전통적' in d['t']); F=d['l']['F']; add(359,5,d['l'],None,"(1) 전통적 관점(traditional perspective): 갈등 해악설(~1940년대 중반)")
        else: add(lab,lv,line(lab,y,63.5),None,t)
    # 225쪽 1) (OCR이 통째로 놓침)
    out.append(dict(lab=225,lv=6,l=dict(b=[74.5,228,110,240],t='',F=[],z=[]),end=None,t="1) A의 산출/투입 = B의 산출/투입",mk=1,noocr=True))
    out.sort(key=lambda h:(h['lab'],h['l']['b'][1]))
    return out
WR=[(77,'범위 제한의 오류',None,'·가혹','·가혹화 경향(harsh tendency)'),(106,'나르시시즘',None,'자신이 특권','자신이 특권적 자격을 지닌 것으로 여기는 경향'),(106,'싸이코패시',None,'행위에 대한 죄의','행위에 대한 죄의식이나 양심의 가책이 결여된 성향'),(652,'스탭 조직(',None,'일명 자','일명 자문조직')]
def clean(t):
    t=re.sub(r'\s+',' ',t).strip()
    t=re.sub(r'^([ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVXl]{1,5})\s*[\.,]\s*',r'\1. ',t) if re.match(r'^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVXl]{1,5}\s*[\.,]',t) else t
    t=re.sub(r'^\((\d+)\)?\s*',r'(\1) ',t); t=re.sub(r'^(\d+)\s*\)\s*',r'\1) ',t); t=re.sub(r'^(\d+)\s*[\.,]\s*',r'\1. ',t); t=re.sub(r'^([①-⑳])\s*',r'\1 ',t)
    m=re.match(r'^(\(\d+\)|\d+\)|\d+\.|[①-⑳])\s([가-힣])\s([가-힣])(?=$|\s*[:：])',t)
    if m: t=m.group(1)+' '+m.group(2)+m.group(3)+t[m.end():]
    t=re.sub(r'\s*[:：]\s*',': ',t); t=re.sub(r'\s+([\)\],])',r'\1',t); t=re.sub(r'\(\s+','(',t)
    return t.strip(' -–·:')
if __name__=='__main__':
    O=getheads()
    # 같은 줄 오른쪽에 따로 읽힌 제목 뒷부분을 붙인다
    for h in O:
        if h['end'] is not None or h.get('noocr') or h['lab'] in (225,669): continue
        if h['t']:
            if h['lab']==359: h['l']=dict(h['l'],b=[63.5,371.3,307.5,377.7])
            continue
        while True:
            l=h['l']; nx=[x for x in BY[h['lab']]['L'] if x is not l and abs((x['b'][1]+x['b'][3]-l['b'][1]-l['b'][3])/2)<4 and -3<=x['b'][0]-l['b'][2]<14 and x['b'][0]>l['b'][0]+5 and x['b'][2]>l['b'][2]+1]
            nx=[x for x in nx if np.mean([v for v in x['z'] if v] or [-1])>1.2]
            if not nx: break
            x=nx[0]; h['l']=dict(b=[l['b'][0],min(l['b'][1],x['b'][1]),x['b'][2],max(l['b'][3],x['b'][3])],t=l['t']+('' if x['t'][0] in ':(·' else ' ')+x['t'],F=l['F']+x['F'],z=l['z']+x['z']); print('붙임',h['lab'],h['l']['t'][:90])
    # 두 줄 제목
    for h in O:
        h['r2']=[]
        if (h['end'] is not None or h.get('noocr')) or (h['t'] and h['lab']!=359): continue
        P=BY[h['lab']]; cur=h['l']
        for _ in range(3):
            if cur['b'][2]<330: break
            nx=[l for l in P['L'] if 8<l['b'][1]-cur['b'][1]<19 and l['b'][0]<130 and not any(o['l'] is l for o in O)]
            nx=[l for l in nx if not any(r.match(l['t']) for k,r in MK if k in 'pbdc') and not re.match(r'^[ivⅰⅱⅲxl]+\s*\)',l['t']) and not isbox(l['bg'])]
            z=[v for l in nx[:1] for v in l['z'] if v]
            if not nx or len(z)<2 or np.mean(z)<0.6: break
            h['r2'].append(nx[0]); cur=nx[0]
    rom=0; RN='ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫ'; res=[]
    CH=[14,27,33,44,45,59,86,109,123,158,191,249,295,302,357,390,415,439,505,562,565,626,679,790,831]
    for lab in CH:
        l=[l for l in BY[lab]['L'] if re.match(r'^제\s*\d+\s*장',l['t']) and l['b'][1]>62 and l['b'][0]<62][0]
        r2=[x for x in BY[lab]['L'] if 9<x['b'][1]-l['b'][1]<17 and np.mean([v for v in x['z'] if v] or [0])>2 and x['b'][0]<130 and x['bg'][0]>248] if lab in(390,790,831) else []
        res.append(dict(lab=lab,lv=2,t=re.sub(r'\s+',' ',' '.join([l['t']]+[x['t'] for x in r2])),l=l['b'],x1=l['b'][2],r2=[x['b'] for x in r2]))
    for h in O:
        l=h['l'];F=l['F']
        if h['t']: t=h['t']
        else:
            t=''.join(x[0] for x in F[:h['end']+1]) if h['end'] is not None else l['t']
            for x in h['r2']: t+=' '+x['t']
            x1=l['b'][2]
        x1=F[h['end']][2] if h['end'] is not None else l['b'][2]
        if not h['t']:
            # 콜론 뒤 인용문·참고는 뺀다
            m=re.search(r'\s*[:：]\s*(["“”]|제\s*\d+\s*편)',t)
            if m:
                pos=len(t[:m.start()]); x1=F[min(pos,len(F))-1][2]; t=t[:m.start()]; h['r2']=[]
            m=re.search(r'\s*→.*참고',t)
            if m: x1=F[m.start()-1][2]; t=t[:m.start()]
            t=re.sub(r'<',' ',t) if '<' in t and '>' not in t else t
            t=clean(t)
            if t.count('(')>t.count(')'): t+=')'*(t.count('(')-t.count(')'))
        for (lab,pre,y,old,new) in WR:
            if h['lab']==lab and pre in t:
                h['r2']=[next(x for x in BY[lab]['L'] if 8<x['b'][1]-l['b'][1]<19)]; t=t.replace(old,new)
        if h['lab']==21 and t.startswith('2) 측정지표'): t='2) 측정지표'; x1=l['b'][0]+36
        if h['lab']==463: t=t.replace('④ CI(','④ CⅡ(').replace('⑤ GI(','⑤ GⅡ(').replace('⑤ GI (','⑤ GⅡ(')
        if h['lab']==462: t=t.replace('② AII','② AⅡ').replace('③ CI(','③ CⅠ(').replace('① AI(','① AⅠ(')
        if h['lab']==651: t=t.replace('매트릭스 관리자 종업원','매트릭스 관리자·종업원')
        res.append(dict(lab=h['lab'],lv=h['lv'],t=t,l=l['b'],x1=x1,full=bool(h['end'] is None and not h['t'] and x1==l['b'][2] and l['b'][2]<330 and not any(abs(o['b'][1]-l['b'][1])<5 and o is not l and o['b'][0]>x1-2 for o in BY[h['lab']]['L'])),r2=[x['b'] for x in h['r2']]))
    res.sort(key=lambda h:(h['lab'],h['l'][1]))
    J=[('6) 집단주의 제도적)(','6) 집단주의 Ⅰ(제도적)('),('7) 집단주의 II(','7) 집단주의 Ⅱ('),('Intelligence, Al)','Intelligence, AI)'),('(ingratiation)','(ingratiation)'),('연 구하는','연구하는'),('직무성 과에','직무성과에'),('행동 하고자','행동하고자'),('five-stage group- development','five-stage group-development'),('중 •반','중반'),
       ('의 견·감정','의견·감정'),('육성 되는','육성되는'),('leadership) 과의','leadership)과의'),('존 재하기','존재하기'),('다 르게','다르게'),('전 문성','전문성'),('micro- specific','micro-specific'),('위 기가','위기가'),('실 제 현실','실제 현실'),('진정성 행동(Internalized','진정성 행동(Internalized'),('(7) 영 합','(7) 영합'),('시스템 ㅍ','시스템 Ⅲ'),('시스템 II ','시스템 Ⅱ '),('시스템 IⅣ','시스템 Ⅳ'),('시스템 I ','시스템 Ⅰ '),('변이(異:','변이(變異:'),('선택(選擇selection)','선택(選擇: selection)'),('형식지(型,','형식지(形式知,'),('(variable)(變)','(variable)(變數)')]
    for h in res:
        for a,b in J: h['t']=h['t'].replace(a,b)
        m=re.match(r'^(\S+ )(.*)$',h['t'])
        if m and h['lv']>2: h['t']=m.group(1)+re.sub(r'(?<=[가-힣\)])\. (?=[가-힣])','·',m.group(2)).replace(' • ','·').replace('•','·')
        h['t']=re.sub(r'(시도하게 된다)\. 언제.*',r'\1',h['t'])
    PF={116:('남성여성성','남성-여성성'),362:('접근접근 갈등','접근-접근 갈등'),611:('시스템구조적','시스템-구조적'),669:('(=수평적)','(=수평적 조직)'),673:('(3) 피라미드','(3) 역피라미드'),738:('제품제조 순차적','제품제조 - 순차적'),216:('PO, 성과가','P→O, 성과가'),162:('감정의 크기 강도','감정의 크기: 강도'),150:('(OCB-1)','(OCB-I)')}
    for h in res:
        if h['lab'] in PF: h['t']=h['t'].replace(*PF[h['lab']])
        h['t']=re.sub(r'·\s+','·',h['t'].replace('성과→ 만족','성과→만족').replace(': EP, 노력',': E→P, 노력'))
    n={}
    for i,h in enumerate(res):
        if h['lv']==2: rom=0
        if h['lv']==3:
            rom+=1; h['t']=RN[rom-1]+'. '+re.sub(r'^[^\.]*\.\s*','',h['t'])
        if h['lv']==7:   # ⓐ·⑥ 등 오독 → 앞 번호로 바로잡기
            v=CIRC.find(h['t'][0])+1; j=i-1
            while j>=0 and res[j]['lv']>7: j-=1
            pv=CIRC.find(res[j]['t'][0])+1 if j>=0 and res[j]['lv']==7 else 0
            if v!=pv+1:
                print('①번호',h['lab'],pv,'→',h['t'][:40])
                if pv: h['t']='①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮'[pv]+h['t'][1:]
    json=__import__('json'); json.dump(res,open('/home/claude/work/heads.json','w'),ensure_ascii=False)
    print(collections.Counter(h['lv'] for h in res),'두 줄',sum(bool(h['r2']) for h in res))
    # 번호 연속 확인
    last={}
    for h in res:
        m=re.match(r'^(?:\((\d+)\)|(\d+)\)|(\d+)\.)',h['t']); lv=h['lv']
        v=int(next(x for x in m.groups() if x)) if m else (CIRC.find(h['t'][0])+1 if lv==7 else RN.find(h['t'][0])+1 if lv==3 else None)
        for q in list(last):
            if q>lv: del last[q]
        if lv>2 and v!=last.get(lv,0)+1: print('번호?',h['lab'],lv,last.get(lv),h['t'][:50])
        if lv>2: last[lv]=v
