import json,re,numpy as np,cv2,collections,glob
J=json.load(open('figs_all.json'))['figs']
for g,N in (('F',388),('T',130)):
    n=[f['n'] for f in J if f['k'][0]==g]; print(g,len(n),'빠진 번호',sorted(set(range(1,N+1))-set(n)),'겹침',[k for k,c in collections.Counter(n).items() if c>1])
raw={f['k']:f for f in J}
cap={('F',f['n']):(f['r'],f['i'],f['b']) for f in json.load(open('figs.json'))}
cap.update({('T',f['n']):(f['r'],f['i'],f['b']) for f in json.load(open('tabfig.json'))})
by=collections.defaultdict(list)
for r,i,b in cap.values(): by[(r,i)].append(b)
mx=collections.Counter(); out=[]
for r in ('r01','r02','r03','r04'):
    D=json.load(open(f'/home/claude/work/out/{r}/data/{r}.json')); S=collections.defaultdict(list)
    for s in D['search']:
        S[s[0]].append(s)
        for m in re.finditer(r'(그림|표)\s*[<\[]?\s*(\d{1,3})\b',s[5]):
            if int(m[2])>(388 if m[1]=='그림' else 130): mx[(m[1],m[2],r,D['pages'][s[0]]['label'])]+=1
    for i in range(len(D['pages'])):
        im=cv2.imread(f'/home/claude/work/out/{r}/pages/{r}/p{i:02d}.jpg'); H,W=im.shape[:2]
        k=(im.min(axis=2)<215).astype(np.uint8)
        for b in by[(r,i)]: k[max(0,int(b[1])-12):int(b[3])+12,max(0,int(b[0])-12):int(b[2])+12]=0
        full=k.copy()
        for s in S[i]:
            x,y,w,h=s[1]*W,s[2]*H,s[3]*W,s[4]*H; k[max(0,int(y-5)):int(y+h+5),max(0,int(x-10)):int(x+w+10)]=0
        k[:int(.075*H)]=0;k[int(.95*H):]=0
        k=cv2.dilate(k,np.ones((9,9),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(k)
        for x,y,w,h,a in st[1:]:
            if w>200 and h>90: out.append((r,i,D['pages'][i]['label'],int(x),int(y),int(w),int(h)))
print('범위 밖 번호',list(mx)[:20]); print(len(out),len({o[:2] for o in out})); json.dump(out,open('miss.json','w'))
print(collections.Counter(o[0] for o in out)); print([ (o[2],o[5],o[6]) for o in out][:120])
