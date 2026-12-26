# 경조 쪽지·모의고사 추가 파일 만들기: python3 -W ignore build.py [id…]
import sys,os,json,glob,re,shutil,zipfile
sys.path.insert(0,'/home/claude/jojik-hoedok/tools/quiz'); sys.path.insert(0,'/home/claude/work/q')
import pq; from wbook import WBook,r4
import fitz
OUT='/home/claude/work/out'; W='/home/claude/work/q/pk'
ED=[('r01',11,38),('r02',39,288),('r03',289,554),('r04',555,878)]
_B={}
def B(rk):
    if rk not in _B: _B[rk]=WBook(rk,f'{OUT}/{rk}/data/{rk}.json',f'{OUT}/{rk}/data/{rk}_words.json')
    return _B[rk]
def at(lab): return next((rk,lab-f) for rk,f,z in ED if f<=lab<=z)
def body(rk,i):
    ys=[(s[2],s[2]+s[4]) for s in B(rk).R['search'] if s[0]==i and s[2]>0.095 and s[2]<0.925]
    return min(y[0] for y in ys),max(y[1] for y in ys)
ERR=[]
def spans(q,s,mock):
    la,a,lb,z=s if len(s)==4 else (s[0],s[1],s[0],s[2]); o=[]
    for lab in range(la,lb+1):
        rk,i=at(lab); t,b=body(rk,i)
        try:
            y0=B(rk).lineTop(i,a) if lab==la else t
            y1=(B(rk).lineBottom(i,z,a) if lab==la else B(rk).lineBottom(i,z)) if (lab==lb and z) else b
        except Exception as e: ERR.append((q,'범위',lab,str(e)[:160])); continue
        if y1<=y0: ERR.append((q,'거꾸로',lab,a,z)); continue
        d=dict(rk=rk,q=q,p=i,y=r4(y0-.004),h=r4(y1-y0+.008))
        if mock: d['mock']=mock
        o.append(d)
    return o
def build(C):
    pid=C['id']; WD=f'/home/claude/work/q/tmp/{pid}'; shutil.rmtree(WD,ignore_errors=True); Q=f'{WD}/pkg/quiz/{pid}'; os.makedirs(Q)
    z=C['z']; qp=C.get('qpdf') or glob.glob(f'/home/claude/in3/z{z:02d}/자료1*.pdf')[0]; hp=C.get('hpdf') or glob.glob(f'/home/claude/in3/z{z:02d}/자료2*.pdf')[0]
    qd,qi=pq.render(qp,Q,'m'); hd,hi=pq.render(hp,Q,'h'); items=[];bl=[];sp=[];nb=0; mk=C.get('mock')
    for pre,pdf,pgs,w in C.get('extra',[]):
        d=fitz.open(pdf)
        for n in pgs: d[n].get_pixmap(matrix=fitz.Matrix(w/d[n].rect.width,w/d[n].rect.width),alpha=False).save(f'{Q}/{pre}{n+1}.jpg',jpg_quality=80)
    if C.get('book'):
        rk,i=at(C['book']); open(f'{Q}/bk.jpg','wb').write(zipfile.ZipFile(f'{OUT}/경조_교재_{rk}.zip').read(f'jojik/pages/{rk}/p{i:02d}.jpg'))
    for it in C['items']:
        q=it['q']
        if C.get('book'):
            it=dict(it); A=[]
            for a,z_ in it['ask']:
                y0=B(rk).lineTop(i,a)-.006; y1=B(rk).lineBottom(i,z_,a)+.006; A.append(dict(img='bk.jpg',r=[.17,r4(y0),.73,r4(y1-y0)]))
            it['ask']=A
        if 'ask' in it: ask=pq.compose(WD,pid,it['ask'],f'a{q}.jpg'); ans=it['ans']
        else:
            ask=pq.crops(qd,qi,'m',q,q+1 if q+1 in pq.items_y(qd) else None)
            if len(ask)!=1: ask=pq.compose(WD,pid,ask,f'a{q}.jpg')
            ans=pq.crops(hd,hi,'h',q,q+1 if q+1 in pq.items_y(hd) else None)
        if ask[0]['img'].startswith('a'):   # 답 쓰는 빈자리는 줄인다
            import numpy as np; from PIL import Image
            im=Image.open(f'{Q}/{ask[0]["img"]}').convert('RGB'); H=im.height; cr=np.asarray(im)[:int(ask[0]['r'][3]*H)]; bl_=(cr.min(axis=(1,2))>225); keep=[];run=0
            for k,v in enumerate(bl_):
                run=run+1 if v else 0
                if run<=46: keep.append(k)
            if len(keep)<len(bl_):
                C2=np.full((H,im.width,3),255,np.uint8); C2[:len(keep)]=cr[keep]; Image.fromarray(C2).save(f'{Q}/{ask[0]["img"]}',quality=85); ask=[dict(img=ask[0]['img'],r=[0,0,1,r4(len(keep)/H)])]
        x=dict(q=q,type=it['type'],ask=ask,ans=ans)
        if it.get('key'): x['key']=it['key']
        if it.get('al'): x['al']=it['al']
        items.append(x)
        for b in it.get('blanks',[]):
            lab,ph=b[:2]; o=b[2] if len(b)>2 else {}; rk,i=at(lab)
            try: rs=[ph] if isinstance(ph,list) else B(rk).find(i,ph,o.get('after'),o.get('nth',0))
            except Exception as e: ERR.append((pid,q,'빈칸',lab,str(e)[:230])); continue
            rs=[[r4(r[0]-.0015),r[1],r4(r[2]+.0055),r[3]] for r in rs]
            nb+=1; y=dict(id=f'{pid}-{nb:03d}',rk=rk,q=q,p=i,r=rs,k=rs,chk=False,note='')
            if mk: y['mock']=mk
            bl.append(y)
        for s in it.get('spans',[]): sp+=spans(q,s,mk)
    X=dict(v=1,id=pid,qbase=C['qbase'],quiz=dict(title=C['title'],part=C['part'],range=C['range'],items=items),blanks=bl,qspans=sp)
    if C.get('replaces'): X['replaces']=C['replaces']
    use={c['img'] for it in items for k in('ask','ans') for c in it[k]}
    for f in os.listdir(Q):
        if f not in use: os.remove(f'{Q}/{f}')
    D=f'{W}/{pid}'; shutil.rmtree(D,ignore_errors=True); os.makedirs(f'{D}/jojik/data/quiz'); shutil.copytree(Q,f'{D}/jojik/quiz/{pid}')
    json.dump(X,open(f'{D}/jojik/data/quiz/{pid}.json','w'),ensure_ascii=False,separators=(',',':'))
    print(pid,'문항',len(items),'빈칸',len(bl),'범위',len(sp),{it['q']:(len([b for b in bl if b['q']==it['q']]),len([s for s in sp if s['q']==it['q']])) for it in items}); return X
if __name__=='__main__':
    from cfg import ALL
    for C in ALL:
        if len(sys.argv)<2 or C['id'] in sys.argv[1:]: build(C)
    for e in ERR: print('!!',*e)
