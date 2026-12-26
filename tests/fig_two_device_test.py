# 그림 바꾸기: 태블릿·PC 번갈아 쓰기 시험: 두 브라우저(기기)가 가짜 드라이브 하나를 같이 쓴다.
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
            if f['id']==a['id']: return json.dumps(f['text'])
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
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        T,eT=await device(b,'TAB'); P,eP=await device(b,'PC')
        for q in (T,P):
            await q.goto(B+'index.html#stay'); await q.wait_for_timeout(800)
            for z in ('/home/claude/test/경조_시험_r01.zip','/home/claude/work/out/경조_그림모음.zip'):
                await q.set_input_files('#zipIn',z); await q.wait_for_timeout(6000 if 'r01' in z else 9000)
        await T.goto(B+'app.html'); await T.wait_for_timeout(4000); print('그림',await T.evaluate('figList().length'))
        await T.evaluate(PUT,['F1',500]); await T.wait_for_timeout(9000); chk('드라이브에 그림 올라감',sum(n.startswith('이미지_') for n in STORE)==1,sorted(STORE))
        await P.evaluate("afterConnect()"); await P.wait_for_timeout(2500); await P.goto(B+'app.html'); await P.wait_for_timeout(8000)
        chk('PC에도 바꾼 그림 보임',await P.evaluate(SEE,'F1')==[True,500],await P.evaluate(FM))
        # 양쪽에서 따로 바꿈(충돌)
        await P.evaluate(PUT,['F2',600]); await P.wait_for_timeout(8000); await T.evaluate(PUT,['F3',700]); await T.wait_for_timeout(1500)
        await T.evaluate("window.dispatchEvent(new Event('focus'))"); await T.wait_for_timeout(14000); chk('충돌 뒤 태블릿에 셋 다',await T.evaluate(FM)=='F1,F2,F3',await T.evaluate(FM)); chk('PC에서 바꾼 것 보임',await T.evaluate(SEE,'F2')==[True,600]); chk('태블릿 것 남음',await T.evaluate(SEE,'F3')==[True,700])
        await T.wait_for_timeout(8000); await P.evaluate("window.dispatchEvent(new Event('focus'))"); await P.wait_for_timeout(16000); chk('PC에도 셋 다',await P.evaluate(FM)=='F1,F2,F3',await P.evaluate(FM)); chk('F3 보임',await P.evaluate(SEE,'F3')==[True,700])
        # 되돌리기도 전해짐
        await P.evaluate("figSet('F1',null)"); await P.wait_for_timeout(9000); await T.evaluate("window.dispatchEvent(new Event('focus'))"); await T.wait_for_timeout(14000); chk('되돌리기 전해짐',await T.evaluate(FM)=='F2,F3',await T.evaluate(FM)); chk('원래 그림',await T.evaluate(SEE,'F1')==[False,1520])
        chk('오류 0',not eT+eP,eT+eP); await b.close(); print('모두 통과' if ok else '실패 있음')
asyncio.run(main())
