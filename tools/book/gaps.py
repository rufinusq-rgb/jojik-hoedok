from heads1 import *
H,drop,M0=run()
def num(c):
    k,n=c['k'],c['n']
    if k=='c': return 'ⓐⓑⓒ'.find(n)+1 or CIRC.index(n)+1 if n in 'ⓐⓑⓒ' else CIRC.index(n)+1
    if k=='R':
        if n in ROM: return ROM[n]
        return n
    return int(n)
allc={id(c['l']) for c in H}
if __name__=='__main__':
    S=sorted(H,key=lambda c:(c['lab'],c['b'][1]))
    for c in S: c['lv']=LV[c['k']]
    st_={}
    last={}
    print('--- 번호 건너뜀')
    for c in S:
        v=num(c); lv=c['lv']
        if c['k']=='R': last={3:0}; continue
        p=last.get(lv)
        for q in list(last):
            if q>lv: del last[q]
        last[lv]=v
        if (p is None and v!=1) or (p is not None and v not in(p+1,1)) or (p is not None and v==1):
            print(c['lab'],round(c['b'][1]),c['k'],p,'→',v,c['t'][:50])
    print('--- 번호 없는 고딕 줄')
    used=set(id(c['l']) for c in H)|set(id(c['l']) for c in drop)
    for P in R:
        if P['lab'] in NOPG: continue
        m=M0[P['lab']]
        for l in P['L']:
            if id(l) in used or isbox(l['bg']) or l['b'][1]<62 or l['b'][1]>562: continue
            z=[v for v in l['z'] if v]
            if len(z)<2: 
                if re.match(r'^[\(\d①-⑳]',l['t']) and l['b'][0]-m<40: print('  짧음',P['lab'],round(l['b'][1]),round(l['b'][0]-m),l['t'][:40])
                continue
            if np.mean(z[:8])>0.8 and l['b'][0]-m<45:
                # 윗줄이 제목이면 이어지는 줄
                up=[c for c in H if c['lab']==P['lab'] and 3<l['b'][1]-c['b'][1]<19]
                print('  이어짐' if up else '  새줄',P['lab'],round(l['b'][1]),round(l['b'][0]-m),round(float(np.mean(z)),1),l['t'][:60],'<<'+up[-1]['t'][-22:] if up else '')
