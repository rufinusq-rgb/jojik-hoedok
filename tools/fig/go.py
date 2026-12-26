import sys,re,asyncio,glob,json
from draw import fig,FONT
from playwright.async_api import async_playwright
def load():
    D={}
    for f in sorted(glob.glob('sp*.txt')):
        cur=None
        for l in open(f):
            l=l.rstrip('\n')
            if m:=re.match(r'^#(T?\d+) =(\d+)$',l): cur=None; D[m[1]]=[D[m[2]][0],list(D[m[2]][1])]; continue
            if m:=re.match(r'^#(T?\d+) (.+)$',l): cur=m[1]; assert cur not in D,cur; D[cur]=[m[2],[]]
            elif cur and l.strip(): D[cur][1].append(l)
    return D
async def render(D,out,scale=1.0):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); q=await b.new_page(viewport={'width':2000,'height':1500})
        open('_t.html','w').write(f"<style>@font-face{{font-family:NP;src:url({FONT})}}body{{margin:0;background:#ccc}}div{{position:absolute;width:488px;background:#fff}}b{{font:15px sans-serif;color:#c00}}svg{{width:100%;height:auto;display:block}}</style>"+''.join(f'<div><b>{k} {t}</b>{s}</div>' for k,(t,s) in D.items()))
        import os; await q.goto('file://'+os.path.abspath('_t.html')); await q.evaluate('document.fonts.ready'); await q.wait_for_timeout(400); H=await q.evaluate('()=>{const c=[0,0,0,0];for(const d of document.querySelectorAll("div")){const k=c.indexOf(Math.min(...c));d.style.left=k*500+"px";d.style.top=c[k]+"px";c[k]+=d.offsetHeight+8}return Math.max(...c)}'); await q.set_viewport_size({'width':2000,'height':int(H)}); await q.screenshot(path=out); await b.close()
if __name__=='__main__':
    D=load(); a=sys.argv[1:]; ks=[k for k in D if (not a) or any((r:=x.split('-')) and k.startswith('T')==r[0].startswith('T') and int(r[0].strip('T'))<=int(k.strip('T'))<=int(r[-1].strip('T')) for x in a)]
    R={}
    for k in ks:
        s,w=fig('\n'.join(D[k][1])); R[k]=(D[k][0],s)
        if w: print(k,D[k][0],w)
    ks=list(R)
    for i in range(0,len(ks),44): asyncio.run(render({k:R[k] for k in ks[i:i+44]},f'out{i//44}.png')); print(len(R))
