# 새 기기에서 그림 받기(모자라면 안내가 뜨는지)
# (바탕): 태블릿·PC 번갈아 쓰기 시험: 두 브라우저(기기)가 가짜 드라이브 하나를 같이 쓴다.
# A) PC에서 만든 빈칸이, 태블릿 앱으로 돌아오면(focus) 자동으로 받아져 보이는지
# B) 태블릿에 아직 안 올라간 작업이 있을 때: 묻고(확인) → 받아 오고, 태블릿 작업은 충돌보관 + 되살리기로 남는지
import asyncio,json,time
from playwright.async_api import async_playwright
B='http://localhost:8765/jojik-hoedok/'
STORE={}; SEQ=[0]
def drive(op,a):
    a=json.loads(a)
    if op=='find':
        f=STORE.get(a['name']); return json.dumps(f and {'id':f['id'],'name':a['name'],'modifiedTime':f['mt'],'size':len(f['text'])})
    if op=='readText':
        for n,f in STORE.items():
            if f['id']==a['id']:
                if 'fig' in n: time.sleep(.25)
                return json.dumps(f['text'])
        return json.dumps(None)
    if op=='saveText':
        SEQ[0]+=1; STORE[a['name']]={'id':'f%d'%SEQ[0],'text':a['text'],'mt':time.strftime('%Y-%m-%dT%H:%M:%S.000Z',time.gmtime(time.time()))}; return json.dumps({'id':STORE[a['name']]['id']})
    if op=='saveBlob':
        SEQ[0]+=1; STORE[a['name']]={'id':'f%d'%SEQ[0],'text':a['b64'],'mt':time.strftime('%Y-%m-%dT%H:%M:%S.000Z',time.gmtime(time.time()))}; return json.dumps({'id':'b'})
    if op=='list':
        return json.dumps([{'id':f['id'],'name':n,'size':len(f['text']),'modifiedTime':f['mt']} for n,f in STORE.items()]+[{'id':'z1','name':'교재_r0%d.zip'%k,'size':1} for k in range(1,5)])
    return json.dumps(None)
INIT="""
localStorage.setItem('jojik:tok',JSON.stringify({tok:'t',exp:Date.now()+36e5}));
let _I;Object.defineProperty(window,'JOJIK',{configurable:true,get(){return _I},set(v){_I=v;const D=v.Drive;const c=(op,a)=>window.mockDrive(op,JSON.stringify(a||{})).then(JSON.parse);
  D.connect=async()=>{};D.folder=async()=>'fold';D.find=n=>c('find',{name:n});D.readText=id=>c('readText',{id});D.saveText=(name,text)=>c('saveText',{name,text});
  D.list=async p=>{const l=await c('list');return p?l.filter(f=>f.name.startsWith(p)):l};D.saveBlob=async(name,b)=>{const u=new Uint8Array(await b.arrayBuffer());if(!/^이미지_/.test(name))return {id:'z'};let s='';for(const x of u)s+=String.fromCharCode(x);return c('saveBlob',{name,b64:btoa(s)})};
  D.readBlob=async id=>new Blob([Uint8Array.from(atob(await c('readText',{id})),x=>x.charCodeAt(0))]);}});
"""
CNT="JSON.stringify((U.add.blanks||[]).map(b=>b.id).sort())"
async def device(b,name):
    ctx=await b.new_context(viewport={'width':1300,'height':900})
    await ctx.expose_function('mockDrive',drive); await ctx.add_init_script(INIT)
    page=await ctx.new_page(); errs=[]; page.on('pageerror',lambda e:errs.append(name+': '+str(e)))
    page.on('dialog',lambda d:(print(name,'DIALOG:',d.message[:60].replace('\n',' ')),asyncio.ensure_future(d.accept())))
    return page,errs

ok=True
def chk(n,c,x=''):
    global ok; ok&=bool(c); print('통과' if c else '★실패',n,x)
FM="Object.entries(U.figMy||{}).filter(([k,m])=>m.id).map(([k,m])=>k).sort().join()"
SEE="(async k=>{figOpen('s','');FGV.k=k;figDraw();const i=document.querySelector('#fgv .im img');await new Promise(r=>setTimeout(r,900));const o=[i.src.includes('_blob/'),i.naturalWidth];figClose();return o})"
PUT="(async([k,w])=>{const c=document.createElement('canvas');c.width=w;c.height=300;c.getContext('2d').fillRect(5,5,50,50);const b=await new Promise(r=>c.toBlob(r,'image/png'));await figPut(figList().find(f=>f.k===k),b)})"

import base64,glob,os
async def main():
    for z in sorted(glob.glob('/home/claude/work/out/figparts/*.zip')):
        STORE['쪽지_'+os.path.basename(z)]={'id':'p'+os.path.basename(z),'text':base64.b64encode(open(z,'rb').read()).decode(),'mt':'2026-12-27T00:00:00.000Z'}
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); T,eT=await device(b,'PHONE'); await T.set_viewport_size({'width':390,'height':800})
        await T.goto(B+'index.html#stay'); await T.wait_for_timeout(1000); await T.set_input_files('#zipIn','/home/claude/test/경조_시험_r01.zip')
        await T.wait_for_function("/교재 넣기 완료/.test(document.querySelector('#log').textContent)",timeout=60000)
        await T.wait_for_function("!busy&&!document.querySelector('#go').disabled",timeout=60000); await T.wait_for_timeout(1500)
        # 넣기 전 앱: 그림 없음 안내. 그다음 연결하면 받는 동안 시작 단추가 잠긴다
        await T.evaluate("window.__p=afterConnect();0"); await T.wait_for_timeout(1500); lk=await T.evaluate("document.querySelector('#go').disabled"); await T.screenshot(path='/home/claude/test/ph_dl.png')
        await T.evaluate("window.__p"); await T.wait_for_timeout(500); lg=await T.inner_text('#log'); en=not await T.evaluate("document.querySelector('#go').disabled")
        chk('받는 동안 잠김, 끝나면 열림',lk and en,(lk,en)); chk('모두 받음 안내','모두 받았습니다(11개)' in lg,lg[-200:])
        await T.goto(B+'app.html'); await T.wait_for_timeout(4000); r=await T.evaluate("[figList().length,(D.figs||[]).length,figLack()]"); chk('1편만 있을 때',r[0]==17 and r[1]==548 and '제4편 214개' in r[2],r)
        await T.evaluate("setSide('fg');document.querySelector('#side').classList.add('open')"); await T.wait_for_timeout(500); await T.screenshot(path='/home/claude/test/ph_lack.png'); await T.evaluate("figOpen('s','')"); await T.wait_for_timeout(700); chk('모음에도 안내',await T.query_selector('#fgv .figlack')); await T.screenshot(path='/home/claude/test/ph_lack2.png')
        chk('오류 0',not eT,eT); await b.close()
        c=await p.chromium.launch_persistent_context('/tmp/prof_fg',executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); q=await c.new_page(); await q.goto(B+'app.html'); await q.wait_for_function('typeof D!=="undefined"&&D&&D.figs',timeout=60000); r=await q.evaluate("[figList().length,figLack()]"); chk('다 있으면 안내 없음',r==[548,''],r); await c.close(); print('모두 통과' if ok else '실패 있음')
asyncio.run(main())
