# 고친 목차 형광펜 PDF(책 쪽수 순서로 정리). 좌표는 앱 묶음의 목차 상자(rNN.json)와 같다.
import fitz,json,pickle,warnings; warnings.filterwarnings('ignore')
import build_jojik as B
COL={3:(.3098,.6902,.4235),4:(.7647,.9137,.6510),5:(.5765,.8275,.3529),6:(.1216,.6157,.3333),7:(.1216,.6157,.3333)}
d=fitz.open('/home/claude/work/book.pdf'); order=list(range(0,103))+list(range(431,451))+list(range(103,431))
PM={P['lab']:(P['k'],P['s']) for P in pickle.load(open('/home/claude/work/feat2.pkl','rb'))}
txt=[d[i].get_text() for i in range(len(d))]; D={}; n={}
for rk,a,b,_ in B.ED:
    for h in json.load(open(f'{B.WD}/{rk}/data/{rk}.json'))['heads']:
        if h['lv']<3: continue
        k,s=PM[a+h['p']]; n[h['lv']]=n.get(h['lv'],0)+1; ox=420.5*s; L=[[h['x'],h['y'],h['w'],h['h']]]+h.get('r2',[])
        R=[(ox+x*420.5,y*595,w*420.5,hh*595) for x,y,w,hh in L]; o=D.setdefault(k,[]); c='%.4f %.4f %.4f rg\n'%COL[h['lv']]
        if h['lv']==7:
            y0=R[0][1];y1=R[-1][1]+R[-1][3]; R=[(R[0][0]-6.8,y0,3.4,y1-y0)]
        for x,y,w,hh in R:
            if h['lv']==5: y+=hh*.4; hh*=.6
            if h['lv']==6: y+=hh-2.4+.6; hh=2.4
            if h['lv']<7: x-=.5; w+=1
            o.append(c+'%.2f %.2f %.2f %.2f re f\n'%(x,595-y-hh,w,hh))
gs=d.get_new_xref(); d.update_object(gs,'<</Type/ExtGState/BM/Multiply/ca 1/CA 1>>')
for k,o in D.items():
    p=d[k]; p.wrap_contents(); x=d.get_new_xref(); d.update_object(x,'<<>>'); d.update_stream(x,('q\n/GSHLmul gs\n'+''.join(o)+'Q').encode())
    t,v=d.xref_get_key(p.xref,'Contents'); L=[f'{c} 0 R' for c in p.get_contents()]+[f'{x} 0 R']; d.xref_set_key(p.xref,'Contents','['+' '.join(L)+']')
    d.xref_set_key(p.xref,'Resources/ExtGState/GSHLmul',f'{gs} 0 R')
assert all(d[i].get_text()==txt[i] for i in range(len(d)))
d.select(order); d.save('/home/claude/work/out/경조ocr_목차형광펜(순서정리)_수정.pdf',garbage=1); print(n,len(d))
q=fitz.open('/home/claude/work/out/경조ocr_목차형광펜(순서정리)_수정.pdf'); print([q[i].get_text()[:12] for i in (102,103,122,123)])
from PIL import Image
S=[]
for i in (103+20-6+0,219,228): 
    pm=q[i].get_pixmap(dpi=100); S.append(Image.frombytes('RGB',(pm.width,pm.height),pm.samples))
I=Image.new('RGB',(S[0].width,sum(s.height for s in S))); y=0
for s in S: I.paste(s,(0,y)); y+=s.height
I.save('/home/claude/work/pdf.png')
