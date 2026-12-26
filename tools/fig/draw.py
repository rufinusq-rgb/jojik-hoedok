"""시험장용 단순화 그림: 짧은 줄글 → SVG. 가로 0~100(%), 세로는 답안지 줄(1줄=LH). 검은 펜, 상자·동그라미·화살표만."""
import re,html,math
FONT='Gaegu-Bold.ttf';W=760;LH=40;FS=27
X=lambda v:v*W/100
Y=lambda v:v*LH
def tw(s,fs=FS):
    global _F
    try: _F
    except NameError:
        from PIL import ImageFont
        _F=ImageFont.truetype(__file__.replace('draw.py',FONT),100)
    return _F.getlength(s)*fs/100
    return sum((.86 if ord(c)>0x2e80 else .30 if c in " .,:;'|!()il·" else .62 if c.isupper() or c in '→↔↑↓=+' else .48)*fs for c in s)
class Fig:
    def __init__(s,n): s.n=0;s.o=[];s.b={};s.warn=[];s.tx=[]
    def text(s,x,y,t,a='middle',fs=FS,chk=True):
        L=t.split('/');h=.62 if len(L)>1 else 0
        for k,l in enumerate(L):
            yy=y+(k-(len(L)-1)/2)*.66
            f=fs*(.88 if len(L)>1 else 1)
            s.o.append(f'<text x="{X(x):.1f}" y="{Y(yy)+f*.33:.1f}" text-anchor="{a}" font-size="{f:.1f}">{html.escape(l)}</text>')
            w=tw(l,f);x0=X(x)-(w/2 if a=='middle' else 0 if a=='start' else w)
            s.tx.append((x0,Y(yy)-f*.38,x0+w,Y(yy)+f*.38,l))
            s.n=max(s.n,yy+.45)
            if chk and (x0<-2 or x0+w>W+2): s.warn.append(f'글자 밖: {l}')
    def ln(s,p,d=False,a='',curve=False):
        s.n=max(s.n,max(y for _,y in p)+.12)
        p=[(X(x),Y(y)) for x,y in p]
        if curve and len(p)>2:
            q=f'M{p[0][0]:.1f},{p[0][1]:.1f}'
            for i in range(len(p)-1):
                p0=p[max(0,i-1)];p1=p[i];p2=p[i+1];p3=p[min(len(p)-1,i+2)]
                c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6);c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
                q+=f'C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}'
        else: q='M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in p)
        m=(' marker-end="url(#a)"' if '>' in a else '')+(' marker-start="url(#z)"' if '<' in a else '')
        s.o.append(f'<path d="{q}" fill="none"{" stroke-dasharray=\"7 6\"" if d else ""}{m}/>')
    def box(s,k,x,y,t,sh):
        L=t.split('/');w=max(tw(l,FS*(.88 if len(L)>1 else 1)) for l in L)+(16 if sh!='_' else 6);h=(.92 if len(L)==1 else .3+.66*len(L))*LH
        if sh=='(': w=w*1.12+14;h=h*1.12+6
        cx,cy=X(x),Y(y)
        if sh=='[': s.o.append(f'<rect x="{cx-w/2:.1f}" y="{cy-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#fff"/>')
        if sh=='(': s.o.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{w/2:.1f}" ry="{h/2:.1f}" fill="#fff"/>')
        if cx-w/2<-1 or cx+w/2>W+1 or cy-h/2<-8: s.warn.append(f'상자 밖: {t}')
        for q,(a,b,c,d,e) in s.b.items():
            if abs(a-cx)<(c+w)/2-1 and abs(b-cy)<(d+h)/2-1: s.warn.append(f'상자 겹침: {t} × {q}')
        s.n=max(s.n,(cy+h/2)/LH+.08);s.b[k]=(cx,cy,w,h,sh); s.text(x,y,t)
    short=99
    def edge(s,a,b,st,lab):
        A,B=s.b[a],s.b[b]
        def clip(P,Q):
            dx,dy=Q[0]-P[0],Q[1]-P[1]
            if P[4]=='(':
                t=1/math.hypot(dx/(P[2]/2),dy/(P[3]/2))
            else: t=min((P[2]/2)/abs(dx) if dx else 9e9,(P[3]/2)/abs(dy) if dy else 9e9)
            r=math.hypot(dx,dy);t+=3/r
            return P[0]+dx*t,P[1]+dy*t
        # 가로·세로로 겹치면 곧은 선
        A2,B2=list(A),list(B)
        oy=(max(A[1]-A[3]/2,B[1]-B[3]/2),min(A[1]+A[3]/2,B[1]+B[3]/2));ox=(max(A[0]-A[2]/2,B[0]-B[2]/2),min(A[0]+A[2]/2,B[0]+B[2]/2))
        if oy[1]-oy[0]>14: A2[1]=B2[1]=sum(oy)/2 if abs(A[1]-B[1])>1 else A[1]
        elif ox[1]-ox[0]>14: A2[0]=B2[0]=sum(ox)/2 if abs(A[0]-B[0])>1 else A[0]
        if A2[1]!=A[1] or B2[1]!=B[1]:
            d=1 if B[0]>A[0] else -1;p=(A[0]+d*(A[2]/2+3),A2[1]);q=(B[0]-d*(B[2]/2+3),B2[1])
        elif A2[0]!=A[0] or B2[0]!=B[0]:
            d=1 if B[1]>A[1] else -1;p=(A2[0],A[1]+d*(A[3]/2+3));q=(B2[0],B[1]-d*(B[3]/2+3))
        else: p=clip(A,B);q=clip(B,A)
        s.short=min(s.short,math.hypot(p[0]-q[0],p[1]-q[1])/(1.5 if '<' in st and '>' in st else 1 if '>' in st else .6))
        s.ln([(p[0]*100/W,p[1]/LH),(q[0]*100/W,q[1]/LH)],'.' in st,st)
        if lab:
            mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2;v=abs(q[0]-p[0])<abs(q[1]-p[1])
            if v: s.text((mx+7)*100/W,my/LH,lab,'start',FS*.82)
            else: s.text(mx*100/W,my/LH-.42,lab,'middle',FS*.82)
    def table(s,y,x0,x1,t,ws=None,hd=True):
        R=[r.strip().split('|') for r in t.split('//')];n=max(len(r) for r in R)
        ws=ws or [max(max(tw(l,FS*.92) for l in r[c].strip().split('/'))+22 if c<len(r) else 20 for r in R) for c in range(n)]
        k=(x1-x0)/sum(ws);need=sum(max(max(tw(l,FS*.92) for l in r[c].strip().split('/'))+8 if c<len(r) else 0 for r in R) for c in range(n))
        if need>X(x1-x0): s.warn.append(f'표 좁음 {need:.0f}>{X(x1-x0):.0f}')
        ws=[w*k for w in ws];hs=[max(1,.35+.66*max(c.count('/')+1 for c in r)) for r in R];yy=y
        s.o.append(f'<rect x="{X(x0):.1f}" y="{Y(y):.1f}" width="{X(x1-x0):.1f}" height="{Y(sum(hs)):.1f}" fill="#fff"/>')
        for q,r in enumerate(R):
            if q: s.ln([(x0,yy),(x1,yy)])
            xx=x0
            for c,w in enumerate(ws):
                if c<len(r) and r[c].strip(): s.text(xx+w/2,yy+hs[q]/2,r[c].strip(),fs=FS*.92)
                xx+=w
            yy+=hs[q]
        xx=x0
        for w in ws[:-1]: xx+=w;s.ln([(xx,y),(xx,yy)])
        s.n=max(s.n,yy+.08)
P=lambda t:[tuple(float(v) for v in q.split(',')) for q in t.split()]
def stretch(spec,k):
    o=[]
    for l in spec.strip().split('\n'):
        l=re.sub(r'^([\[(_]\w+@[\d.]+,)([\d.]+)',lambda m:m[1]+f'{.5+(float(m[2])-.5)*k:.3f}',l)
        if re.match(r'^(t|tl|tr|ts) ',l): l=re.sub(r'^(\w+ -?[\d.]+,)(-?[\d.]+)',lambda m:m[1]+f'{.5+(float(m[2])-.5)*k:.3f}',l)
        elif re.match(r'^[CL]d?[<>]* ',l): l=re.sub(r',([\d.]+)',lambda m:f',{.5+(float(m[1])-.5)*k:.3f}',l)
        elif re.match(r'^F ',l): l=re.sub(r'^F ([\d.]+)',lambda m:f'F {.5+(float(m[1])-.5)*k:.3f}',l)
        o.append(l)
    return '\n'.join(o)
def fig(spec):
    r=fig1(spec)
    if re.search(r'^(T|AX|O) ',spec,re.M): return r[:2]
    k=1
    while r[2]<20 and k<1.7: k+=.1; r=fig1(stretch(spec,k))
    return r[:2]
def fig1(spec):
    L=[l.strip() for l in spec.strip().split('\n') if l.strip()];n=float(L[0]);f=Fig(n);E=[]
    for l in L[1:]:
        try:
            if m:=re.match(r'^([\[(_])(\w+)@([\d.]+),([\d.]+) (.+)$',l): f.box(m[2],float(m[3]),float(m[4]),m[5],m[1])
            elif m:=re.match(r'^F ([\d.]+)(?: ([\d.]+)-([\d.]+))?: (.+)$',l):   # 한 줄 흐름
                a,b=float(m[2] or 0),float(m[3] or 100);I=[t.strip() for t in m[4].split('>')]
                w=[max(tw(q,FS*(.88 if '/' in t else 1)) for q in t.strip('()').split('/'))+16+(16 if t[0]=='(' else 0) for t in I];g=(X(b-a)-sum(w))/max(1,len(I)-1)
                if g<22: f.warn.append(f'흐름 좁음 {g:.0f}')
                g=min(g,90);x=X(a)+(X(b-a)-sum(w)-g*(len(I)-1))/2
                ks=[]
                for t,ww in zip(I,w):
                    k=f'f{len(f.b)}';f.box(k,(x+ww/2)*100/W,float(m[1]),t.strip('()') if t[0]=='(' and t[-1]==')' else t,'(' if t[0]=='(' and t[-1]==')' else '[');ks.append(k);x+=ww+g
                for a,b in zip(ks,ks[1:]): f.edge(a,b,'>','')
            elif m:=re.match(r'^T ([\d.]+) ([\d.]+)-([\d.]+)(?: w([\d,.]+))?: (.+)$',l): f.table(float(m[1]),float(m[2]),float(m[3]),m[5],[float(v) for v in m[4].split(',')] if m[4] else None)
            elif m:=re.match(r'^AX ([\d.]+),([\d.]+) ([\d.]+),([\d.]+)$',l): f.ln([(float(m[1]),float(m[2])),(float(m[1]),float(m[4]))],a='<');f.ln([(float(m[1]),float(m[4])),(float(m[3]),float(m[4]))],a='>')
            elif m:=re.match(r'^(C|L)(d?)([<>]*) (.+)$',l): f.ln(P(m[4]),bool(m[2]),m[3],m[1]=='C')
            elif m:=re.match(r'^O ([\d.]+),([\d.]+) ([\d.]+) ([\d.]+)$',l): f.n=max(f.n,float(m[2])+float(m[4])+.1);f.o.append(f'<ellipse cx="{X(float(m[1])):.1f}" cy="{Y(float(m[2])):.1f}" rx="{X(float(m[3])):.1f}" ry="{Y(float(m[4])):.1f}" fill="none"/>')
            elif m:=re.match(r'^(t|tl|tr|ts) (-?[\d.]+),(-?[\d.]+) (.+)$',l): f.text(float(m[2]),float(m[3]),m[4],{'t':'middle','ts':'middle','tl':'start','tr':'end'}[m[1]],FS*(.85 if m[1]=='ts' else 1))
            elif m:=re.match(r'^(\w+)([<>.-]+)(\w+)(?: : (.+))?$',l): f.edge(m[1],m[3],m[2],m[4])
            else: f.warn.append('모르는 줄: '+l)
        except Exception as e: f.warn.append(f'{l} → {e!r}')
    n=f.n
    # 글자끼리 겹침
    for i,a in enumerate(f.tx):
        for b in f.tx[i+1:]:
            if min(a[2],b[2])-max(a[0],b[0])>5 and min(a[3],b[3])-max(a[1],b[1])>6: f.warn.append(f'글자 겹침: {a[4]} × {b[4]}')
        if a[1]<-8 or a[3]>n*LH+3: f.warn.append('글자 위아래 밖: '+a[4])
    dots=''.join(f'<path d="M0,{Y(k)}H{W}" stroke="#9aa7b5" stroke-width="1" stroke-dasharray="1.5 4"/>' for k in range(1,int(n)+1))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-14 -10 {W+28} {n*LH+20:.0f}" width="{W+28}" height="{n*LH+20:.0f}"><defs><marker id="a" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto"><path d="M1,1L10,6L1,11" fill="none" stroke="#16181d" stroke-width="2"/></marker><marker id="z" viewBox="0 0 12 12" refX="2" refY="6" markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto"><path d="M11,1L2,6L11,11" fill="none" stroke="#16181d" stroke-width="2"/></marker></defs><rect x="-14" y="-10" width="{W+28}" height="{n*LH+20:.0f}" fill="#fff"/>{dots}<g stroke="#16181d" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" font-family="NP">{"".join(f.o).replace("<text ","<text stroke='none' fill='#16181d' ")}</g></svg>''',f.warn,f.short
