import pickle,re,statistics as st
R=pickle.load(open('/home/claude/work/feat2.pkl','rb'))
CIRC='①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮ⓐⓑⓒ'
MK=[('R',re.compile(r'^([ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVXl]{1,5})\s*[\.,]\s*(?=\S)')),
    ('p',re.compile(r'^[\(（]\s*(\d{1,2})\s*[\)）]\s*')),('P',re.compile(r'^\((\d{1,2})(?=\s|[가-힣])')),
    ('b',re.compile(r'^(\d{1,2})\s*[\)）]\s*')),('d',re.compile(r'^(\d{1,2})\s*[\.,]\s*(?=\D)')),
    ('c',re.compile(r'^(['+CIRC+r'])\s*'))]
def med(v): v=[x for x in v if x]; return round(st.median(v),2) if v else 0
def cands(P):
    out=[]
    for l in P['L']:
        t=l['t']
        for k,r in MK:
            m=r.match(t)
            if m:
                F=[c for c in l['F'] if c[0].strip()]; n=len(re.sub(r'\s','',m.group(0)))
                body=[c for c in F[n:] if re.match(r'[가-힣A-Za-z]',c[0])][:7]
                out.append(dict(k='p' if k=='P' else k,n=m.group(1),t=t,b=l['b'],bg=l['bg'],lab=P['lab'],th=med([c[3] for c in body]),tv=med([c[5] for c in body]),red=med([c[4] for c in body]) if body else 0,l=l,mk=n)); break
    return out
if __name__=='__main__':
    A=[c for P in R for c in cands(P)]
    from collections import Counter
    print(len(A),Counter(c['k'] for c in A))
    import collections
    for k in 'Rdpbc':
        C=[c for c in A if c['k']==k]
        h=Counter(round(c['tv']*2)/2 for c in C); print(k,sorted(h.items()))
        print('  red',sorted(Counter(int(c['red']//10*10) for c in C).items()))
        x=Counter(int(c['b'][0]//3*3) for c in C if c['tv']>=2.8); print('  x',sorted(x.items()))
