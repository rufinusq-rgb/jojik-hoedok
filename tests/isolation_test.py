# 인사 앱과 경조 앱을 같은 브라우저에서 번갈아 열어 교재·기록이 섞이지 않는지 시험.
# 필요: /home/claude 에서 http.server 8765, /home/claude/insa-hoedok(읽기 전용 복제본), /home/claude/work/out/경조_*.zip
import asyncio,json,zipfile,os,shutil,hashlib
from playwright.async_api import async_playwright
R='http://localhost:8765/'; O='/home/claude/work/out/'; PROF='/tmp/prof_iso'
J=json.load(open('/home/claude/work/out/r01/data/r01.json')); J['title']='제1편 인사 시험용'
with zipfile.ZipFile('/tmp/insa_r01.zip','w') as z:
    z.writestr('data/r01.json',json.dumps(J,ensure_ascii=False)); z.write('/home/claude/work/out/r01/data/r01_words.json','data/r01_words.json')
    for f in sorted(os.listdir('/home/claude/work/out/r01/pages/r01')): z.writestr('pages/r01/'+f,b'INSA'+f.encode())
SNAP="""async(pre)=>{const o={ls:{},ss:{},idb:null,cache:{}};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k.startsWith(pre+':'))o.ls[k]=localStorage.getItem(k)}
 const dbs=(await indexedDB.databases()).map(d=>d.name);o.dbs=dbs.sort();
 if(dbs.includes(pre+'-hoedok'))o.idb=await new Promise((ok,no)=>{const r=indexedDB.open(pre+'-hoedok');r.onsuccess=()=>{const d=r.result,out={};const t=d.transaction('docs');const c=t.objectStore('docs').openCursor();c.onsuccess=()=>{const x=c.result;if(x){out[x.key]=x.value;x.continue()}};t.oncomplete=()=>{d.close();ok(out)}};r.onerror=()=>no(r.error)});
 for(const n of (await caches.keys()).filter(n=>n.startsWith(pre))){const c=await caches.open(n);if(n.includes('shell')){o.cache[n]='shell';continue}const L=[];for(const q of await c.keys()){const b=await (await c.match(q)).arrayBuffer();L.push(q.url+'|'+b.byteLength)}o.cache[n]=L.sort()}
 o.caches=(await caches.keys()).sort();return o}"""
def core(s): return json.dumps({k:s[k] for k in('ls','idb','cache')},sort_keys=True,ensure_ascii=False)
MK="""(tag)=>{const i=5;const b={id:'m-'+tag,q:'me',mine:1,p:i,rk:'r01',lp:i,r:[[.3,.3,.1,.02]],k:[[.3,.3,.1,.02]],chk:false,note:'',t:Date.now()};U.add.blanks.push(b);
 U.add.blanks.push({...b,id:'c-'+tag,mine:undefined,core:1});U.add.hls.push({id:'h-'+tag,c:'y',p:i,rk:'r01',lp:i,r:[[.2,.4,.2,.02]],t:tag});
 U.add.dumunja.push({id:'d-'+tag,mine:1,p:i,rk:'r01',lp:i,t:[{p:i,lp:i,r:[.2,.5,.02,.02],c:tag}],ans:[],w:tag});saveU();note(3).memos.push({id:'mm-'+tag,x:.3,y:.3,w:.26,h:.09,t:'메모 '+tag,f:false});saveNote(3)}"""
CNT="[U.add.blanks.map(b=>b.id).sort().join(),U.add.hls.map(b=>b.id).join(),U.add.dumunja.map(b=>b.id).join(),(NOTES.p3||{memos:[]}).memos.map(m=>m.t).join(),D.rounds[0].title,D.pages.length]"
ok=True
def chk(n,c,x=''):
    global ok; ok&=bool(c); print('통과' if c else '★실패',n,x)
async def main():
    shutil.rmtree(PROF,ignore_errors=True)
    async with async_playwright() as p:
        ctx=await p.chromium.launch_persistent_context(PROF,executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1280,'height':900})
        errs=[]
        async def pg():
            q=await ctx.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.on('dialog',lambda d:asyncio.ensure_future(d.accept())); return q
        q=await pg()
        async def imp(app,z):
            await q.goto(R+app+'/index.html#stay'); await q.wait_for_timeout(700); await q.set_input_files('#zipIn',z)
            await q.wait_for_timeout(1500); await q.wait_for_function("!document.querySelector('#prog')||document.querySelector('#prog').hidden",timeout=90000); await q.wait_for_timeout(1500); return await q.inner_text('#log')
        async def app(a): await q.goto(R+a+'/app.html'); await q.wait_for_timeout(3500)
        await imp('insa-hoedok','/tmp/insa_r01.zip'); await app('insa-hoedok'); await q.evaluate(MK,'insaA'); await q.wait_for_timeout(2500)
        i0=await q.evaluate(SNAP,'insa'); chk('인사 기록 생김',i0['idb'] and 'insaA' in core(i0))
        t=await imp('jojik-hoedok','/tmp/insa_r01.zip'); chk('경조 앱이 인사 묶음을 거절','다른 과목 앱의 묶음' in t)
        await imp('jojik-hoedok',O+'경조_교재_r01.zip'); await app('jojik-hoedok')
        c=await q.evaluate(CNT); chk('경조 첫 화면은 기록 0',c[0]==c[1]==c[2]==c[3]=='',c)
        chk('인사 앱 저장분 그대로(경조를 연 뒤)',core(await q.evaluate(SNAP,'insa'))==core(i0))
        await q.evaluate(MK,'jojikA'); await q.wait_for_timeout(2500); j0=await q.evaluate(SNAP,'jojik')
        chk('인사 앱 저장분 그대로(경조에서 만든 뒤)',core(await q.evaluate(SNAP,'insa'))==core(i0))
        chk('저장 공간 이름이 따로',{'insa-hoedok','jojik-hoedok'}<=set(j0['dbs']) and any(x.startswith('jojik-content') for x in j0['caches']) and any(x.startswith('insa-content') for x in j0['caches']),str(j0['dbs'])+str(j0['caches']))
        t=await imp('insa-hoedok',O+'경조_교재_r01.zip'); chk('인사 앱이 경조 묶음을 거절','넣지 못함' in t)
        await app('insa-hoedok'); c=await q.evaluate(CNT); chk('인사 앱에 인사 기록만',c[0]=='c-insaA,m-insaA' and c[4]=='제1편 인사 시험용',c)
        await q.evaluate(MK,'insaB'); await q.wait_for_timeout(2500)
        chk('경조 저장분 그대로(인사에서 더 만든 뒤)',core(await q.evaluate(SNAP,'jojik'))==core(j0))
        # 번갈아 3번
        for k in range(3):
            await app('jojik-hoedok'); await q.evaluate(MK,f'j{k}'); await q.wait_for_timeout(1200); await app('insa-hoedok'); await q.evaluate(MK,f'i{k}'); await q.wait_for_timeout(1200)
        await app('jojik-hoedok'); c=await q.evaluate(CNT); chk('번갈아 연 뒤 경조 기록',c[1]=='h-jojikA,h-j0,h-j1,h-j2' and 'insa' not in str(c),c)
        await app('insa-hoedok'); c=await q.evaluate(CNT); chk('번갈아 연 뒤 인사 기록',c[1]=='h-insaA,h-insaB,h-i0,h-i1,h-i2' and 'jojik' not in str(c),c)
        # 동시에 두 탭
        q2=await pg(); await q2.goto(R+'jojik-hoedok/app.html'); await q2.wait_for_timeout(3000)
        await asyncio.gather(q.evaluate(MK,'동시인사'),q2.evaluate(MK,'동시경조')); await q.wait_for_timeout(2500); await q.reload(); await q2.reload(); await q.wait_for_timeout(3500)
        a,b=await q.evaluate(CNT),await q2.evaluate(CNT); chk('두 앱을 동시에 열어도 따로',('동시인사' in a[0] and '동시경조' not in a[0]) and ('동시경조' in b[0] and '동시인사' not in b[0]))
        await q2.close()
        # 오프라인
        await ctx.set_offline(True)
        for a,w in(('jojik-hoedok','j2'),('insa-hoedok','i2')):
            try: await app(a); c=await q.evaluate(CNT); chk('오프라인에서 열림 '+a,w in c[0])
            except Exception as e: chk('오프라인 '+a,False,str(e)[:100])
        await ctx.set_offline(False)
        chk('화면 오류 없음',not errs,errs[:3]); await ctx.close(); print('전체','통과' if ok else '실패')
asyncio.run(main())
