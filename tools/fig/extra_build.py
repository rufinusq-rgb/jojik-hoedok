import sys,json,os,asyncio,io,zipfile
sys.path[:0]=['/home/claude/work/fig','/home/claude/work/fig/s']; from extra import *; os.chdir('/home/claude/work/fig/s'); from go import load; from draw import fig; D=load(); os.chdir('..')
from PIL import Image; from playwright.async_api import async_playwright
W='/home/claude/work/fig/packx/'; os.makedirs(W,exist_ok=True); J={f['k']:f for f in json.load(open('figs_all.json'))['figs']}
X['17'][2][1]=727; X['484'][2][0]=205; X['860'][2][3]=1015; X['130'][2][:]=[380,1210,1000,1450]; X['131'][2][:]=[380,225,1000,415]
crop=lambda c:Image.open(P(c[0],c[1])).convert('RGB').crop(c[2])
def stack(a,bg='white'):
    w=max(x.width for x in a);S=Image.new('RGB',(w,sum(x.height for x in a)+8*(len(a)-1)),bg);y=0
    for x in a:S.paste(x,(0,y));y+=x.height+8
    return S
L=[]
def meta(r,i): return json.load(open(f'/home/claude/work/out/{r}/data/{r}.json'))['pages'][i]['label']
for k,c in CONT.items():
    f=dict(J[k]); im=stack([Image.open(f'pack/fig1/{k}.jpg').convert('RGB'),crop(c)]); L.append((f,im,k))
FIGS={'62','130','263','403','484','603','612','750'}
for k,c in X.items():
    if k in('131','750b','751','751b'): continue
    im=crop(c)
    if k=='130': im=stack([im,crop(X['131'])])
    if k=='750':
        a=[crop(X[z]).resize((280,214)) for z in('750','750b','751','751b')]; im=Image.new('RGB',(568,436),'white'); [im.paste(z,(j%2*288,j//2*222)) for j,z in enumerate(a)]
    b=k.endswith('b'); sk=str((2000 if b else 1000)+int(k.strip('b')))
    L.append((dict(k='X'+k,n=None,g='f' if k in FIGS else 't',t=D[sk][0],rk=c[0],i=c[1],lab=meta(c[0],c[1]),y=round(c[2][1]/1851,4),y1=round(c[2][3]/1851,4)),im,sk))
async def main():
    async with async_playwright() as p:
        B=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); q=await B.new_page(viewport={'width':760,'height':900},device_scale_factor=2); await q.goto('file:///home/claude/work/fig/s/_t.html')
        for f,im,sk in L:
            im.save(W+f['k']+'.jpg',quality=82,optimize=True); f['o']=list(im.size); f['s']=None
            if sk not in D: continue
            s,w=fig('\n'.join(D[sk][1])); assert not w,(sk,w)
            await q.evaluate("s=>{document.body.innerHTML='<div id=z style=\"position:absolute;left:0;top:0;width:760px;background:#fff\">'+s+'</div>'}",s); await q.evaluate('document.fonts.ready')
            g=Image.open(io.BytesIO(await (await q.query_selector('#z')).screenshot())).convert('L'); f['s']=list(g.size); g.quantize(16).save(W+f['k']+'s.png',optimize=True)
        await B.close()
asyncio.run(main())
F=[x[0] for x in L]; h=len(F)//2
for d,qb,fs in (('figa',980000,F[:h]),('figb',979000,F[h:])):
    o=f'/home/claude/work/out/figparts/{d}.zip'
    with zipfile.ZipFile(o,'w') as z:
        z.writestr(f'jojik/data/quiz/{d}.json',json.dumps(dict(id=d,qbase=qb,title='그림·표 모음',figs=fs),ensure_ascii=False,separators=(',',':')))
        for f in fs:
            for e in ['.jpg']+(['s.png'] if f['s'] else []): z.write(W+f['k']+e,f'jojik/quiz/{d}/{f["k"]}{e}')
    print(d,len(fs),os.path.getsize(o)/1e6)
S=Image.new('RGB',(2000,1900),'#999');c=[0]*5
for f,im,_ in L:
    t=im.copy();t.thumbnail((396,420));j=c.index(min(c));S.paste(t,(j*400,c[j]));c[j]+=t.height+6
S.save('exall.png');print(max(c),len(F),sum(1 for f in F if f['g']=='f'and f['k'][0]=='X'),sum(1 for f in F if f['g']=='t'and f['k'][0]=='X'))
