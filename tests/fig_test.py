# 그림·표 모음 시험: 추가 파일 넣기, 기록 보존, 그림 전부 열림, 바꾸기·되돌리기·다시 쓰기, 새로고침, 화면 크기
import asyncio,shutil,json,sys
from PIL import Image,ImageDraw
from playwright.async_api import async_playwright
B='http://localhost:8765/jojik-hoedok/'; Z='/home/claude/work/out/경조_그림모음.zip'; T='/home/claude/test/'; ok=True
def chk(n,c,x=''):
    global ok; ok&=bool(c); print('통과' if c else '★실패',n,x)
KEY="JSON.stringify((()=>{const u=JSON.parse(JSON.stringify(U));for(const k of ['figMy','menu','side','zoom','fit','spread'])delete u[k];return u})())"
async def main():
    shutil.rmtree('/tmp/prof_fg',ignore_errors=True); shutil.copytree('/tmp/prof_q4','/tmp/prof_fg')
    a=Image.new('RGBA',(2400,1200),(0,0,0,0)); ImageDraw.Draw(a).rectangle((100,100,2300,1100),outline='black',width=20); a.save(T+'my1.png'); Image.new('RGB',(900,1600),'#dff').save(T+'my2.jpg'); open(T+'bad.png','w').write('x')
    async with async_playwright() as p:
        ctx=await p.chromium.launch_persistent_context('/tmp/prof_fg',executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1400,'height':1000})
        q=await ctx.new_page(); er=[]; bad=[]; q.on('pageerror',lambda e:er.append(str(e))); q.on('dialog',lambda d:asyncio.ensure_future(d.accept())); q.on('response',lambda r:bad.append(r.url) if r.status>=400 and 'localhost' in r.url else None)
        await q.goto(B+'app.html'); await q.wait_for_timeout(5000)
        await q.evaluate("""(async()=>{for(let i=0;i<60;i++){U.add.blanks.push({id:'m-fg'+i,mine:1,p:i*9,rk:D.pages[i*9].round,lp:i*9-D.rounds.find(r=>r.key===D.pages[i*9].round).start,r:[[.2,.3,.1,.02]],t:'시험'});U.add.hls.push({id:'h-fg'+i,c:'y',p:i*7,rk:D.pages[i*7].round,lp:i*7-D.rounds.find(r=>r.key===D.pages[i*7].round).start,r:[[.3,.4,.1,.02]],t:'칠'})}U.add.dumunja.push({id:'d-fg1',mine:1,own:1,p:5,rk:'r01',lp:5,t:[{p:5,rk:'r01',lp:5,r:[.2,.5,.02,.02],c:'가'},{p:5,rk:'r01',lp:5,r:[.3,.5,.02,.02],c:'나'}]});
          for(const i of [3,40]){note(i).memos.push({id:'x'+i,x:.5,y:.5,t:'메모'+i});note(i).strokes.push({c:'#000',w:2,a:1,p:[.1,.1,.2,.2]});saveNote(i)}saveU()})()"""); await q.wait_for_timeout(1500); await q.reload(); await q.wait_for_timeout(5000)
        u0=await q.evaluate(KEY); n0=await q.evaluate('Object.keys(NOTES).length'); print('기록 크기',len(u0),n0)
        await q.click('#tabFg'); chk('파일 넣기 전 안내',"그림 모음이 아직" in await q.inner_text('#tree'))
        await q.goto(B+'index.html#stay'); await q.wait_for_timeout(700); await q.set_input_files('#zipIn',Z)
        await q.wait_for_function("/완료/.test(document.querySelector('#log').textContent)&&!document.querySelector('#go').disabled",timeout=90000)
        await q.goto(B+'app.html'); await q.wait_for_timeout(5000)
        chk('기록 그대로',await q.evaluate(KEY)==u0 and await q.evaluate('Object.keys(NOTES).length')==n0)
        r=await q.evaluate("[figList().length,figList().filter(f=>f.s).length,new Set(figList().map(f=>f.k)).size,figList().filter(f=>D.pages[f.p].label!==f.lab).length,figList().filter(f=>f.ch.startsWith('r:')).map(f=>f.k)]"); chk('518개·435개, 쪽 맞음',r[:4]==[518,435,518,0],r)
        N=[]; q.on('request',lambda r:N.append(r.url) if '/quiz/fig' in r.url else None); await q.evaluate("figOpen('s','')"); await q.wait_for_timeout(1500); chk('한꺼번에 안 불러옴',5<len(N)<150,len(N)); await q.evaluate('figClose()')
        r=await q.evaluate("(async()=>{const o=[];for(const f of figList())for(const [s,d] of [[f.dir+f.k+'.jpg',f.o],f.s?[f.dir+f.k+'s.png',f.s]:null].filter(Boolean)){const im=new Image();im.src=s;try{await im.decode();if(im.naturalWidth!==d[0]||im.naturalHeight!==d[1])o.push(s)}catch(e){o.push(s)}}return o})()"); chk('그림 전부 열림',not r,r)
        await q.click('#tabFg'); await q.wait_for_timeout(500); await q.screenshot(path=T+'fg_tab.png')
        await q.click('#tree button:has-text("시험장용 그림")'); await q.wait_for_timeout(1200); await q.screenshot(path=T+'fg_s.png')
        n=await q.evaluate("document.querySelectorAll('#fgv .fgc').length"); chk('시험장용 435',n==435,n)
        await q.click('#fgv button:has-text("교재 그림")'); await q.wait_for_timeout(1200); await q.screenshot(path=T+'fg_o.png'); n=await q.evaluate("document.querySelectorAll('#fgv .fgc').length"); await q.click('#fgv button:has-text("인물 사진")'); n2=await q.evaluate("document.querySelectorAll('#fgv .fgc').length"); chk('인물 사진 켜면 518',n2==518 and n==518-49 or n2==518,(n,n2))
        await q.click('#fgv .bar button:text-is("시험장용")'); await q.click('#fgv .bar button:text-is("표")'); await q.wait_for_timeout(300); chk('표만 119',await q.evaluate("document.querySelectorAll('#fgv .fgc').length")==119)
        await q.click('#fgv .bar button:text-is("전체")'); await q.fill('#fgv input[type=search]','경로 목표'); await q.wait_for_timeout(500); t=await q.inner_text('#fgv .scr'); chk('찾기(붙임표 무시)','경로-목표' in t,t[:80]); await q.fill('#fgv input[type=search]','그림 207'); await q.wait_for_timeout(500)
        await q.click('#fgv .fgc'); await q.wait_for_timeout(700); await q.screenshot(path=T+'fg_one.png'); chk('207번',"그림 207" in await q.inner_text('#fgv .fgt'))
        async def put(f):
            async with q.expect_file_chooser() as fc: await q.click('#fgv .fb button >> nth=0')
            await (await fc.value).set_files(f); await q.wait_for_timeout(1500)
        await put(T+'bad.png'); chk('그림 아닌 파일은 안 바뀜',not await q.evaluate("!!figMine(figList().find(f=>f.k==='F207'))")); 
        await put(T+'my1.png'); r=await q.evaluate("[U.figMy.F207.id,U.figMy.F207.w,U.figMy.F207.h,document.querySelector('#fgv .im img').src]"); chk('내 그림으로 바뀜(1800으로 줄임)',r[1:3]==[1800,900] and r[0] in r[3],r); id1=r[0]
        px=await q.evaluate("(async()=>{const i=new Image();i.src='_blob/'+U.figMy.F207.id;await i.decode();const c=document.createElement('canvas');c.width=5;c.height=5;const x=c.getContext('2d');x.drawImage(i,0,0,1800,900);return [...x.getImageData(2,2,1,1).data]})()"); chk('투명 바탕은 흰색',px[0]>250,px); await q.screenshot(path=T+'fg_my.png')
        await q.reload(); await q.wait_for_timeout(4500); chk('새로고침 뒤에도',await q.evaluate("U.figMy.F207.id")==id1); chk('다른 기록 그대로',await q.evaluate(KEY)==u0)
        await q.evaluate("figOpen('m','')"); await q.wait_for_timeout(600); chk('내 그림 모음 1개',await q.evaluate("document.querySelectorAll('#fgv .fgc').length")==1); await q.click('#fgv .fgc'); await q.wait_for_timeout(400)
        await put(T+'my2.jpg'); r=await q.evaluate("[U.figMy.F207.w,U.figMy.F207.old]"); chk('한 번 더 바꿈, 전 그림 보관',r==[900,[id1]],r)
        await q.click('#fgv button:has-text("전에 넣은")'); await q.wait_for_timeout(600); chk('전에 넣은 그림',await q.evaluate("U.figMy.F207.id")==id1)
        await q.click('#fgv button:has-text("원래 그림으로")'); await q.wait_for_timeout(500); r=await q.evaluate("[U.figMy.F207.id,U.figMy.F207.old.length,document.querySelector('#fgv .im img').src]"); chk('원래 그림',r[0] is None and r[1]==2 and r[2].endswith('F207s.png'),r)
        await q.click('#fgv button:has-text("다시 쓰기")'); await q.wait_for_timeout(600); chk('다시 쓰기',await q.evaluate("!!U.figMy.F207.id"))
        # 줄인 그림이 없는 것에도 넣기
        await q.evaluate("figOpen('o','');FGV.k='F33';figDraw()"); await q.wait_for_timeout(300); await put(T+'my2.jpg'); chk('사진에도 내 그림',await q.evaluate("figList().filter(f=>figHas(f,'s')).length")==436)
        # 기록이 옛것으로 바뀌어도(다른 기기 기록) 거울본에서 살아남
        await q.evaluate("(async()=>{const m=await Store.get('main');delete m.figMy;await Store.ref('main').set(m)})()"); await q.wait_for_timeout(300); await q.evaluate("window.__s=1"); await q.goto('about:blank'); await q.goto(B+'app.html'); await q.wait_for_timeout(4500); chk('기록이 바뀌어도 내 그림 유지',await q.evaluate("Object.values(U.figMy).filter(m=>m.id).length")==2)
        # 그림이 기기에 없을 때
        await q.evaluate("(async()=>{const c=await caches.open('jojik-content-v1');await c.delete(new URL('_blob/'+U.figMy.F207.id,location.href).href);const d=await new Promise(r=>{const o=indexedDB.open('jojik-hoedok',1);o.onsuccess=()=>r(o.result)});await new Promise(r=>{const t=d.transaction('blobs','readwrite');t.objectStore('blobs').delete(U.figMy.F207.id);t.oncomplete=r});figOpen('s','');FGV.k='F207';figDraw()})()"); await q.wait_for_timeout(1500); r=await q.evaluate("[document.querySelector('#fgv .im').innerText,document.querySelector('#fgv .im img').src]"); chk('없으면 원래 그림과 안내','아직 이 기기에' in r[0] and r[1].endswith('F207s.png'),r); bad=[b for b in bad if '_blob' not in b]
        await q.keyboard.press('Escape'); await q.keyboard.press('Escape'); chk('Esc로 닫힘',not await q.query_selector('#fgv'))
        await q.evaluate("figOpen('s','');FGV.k='F300';figDraw()"); await q.wait_for_timeout(300); await q.click('#fgv button:has-text("교재에서 보기")'); await q.wait_for_timeout(1500); chk('교재로 이동',await q.evaluate("(()=>{const f=figList().find(f=>f.k==='F300');return visiblePages().includes(f.p)})()")); await q.screenshot(path=T+'fg_jump.png')
        for w,h,nm in ((390,800,'ph'),(820,1180,'tb')):
            await q.set_viewport_size({'width':w,'height':h}); await q.evaluate("figOpen('s','')"); await q.wait_for_timeout(1200); await q.screenshot(path=T+f'fg_{nm}.png'); o=await q.evaluate("[document.querySelector('#fgv .scr').scrollWidth-document.querySelector('#fgv .scr').clientWidth,document.querySelector('#fgv').scrollWidth-innerWidth]"); chk(nm+' 옆으로 안 넘침',max(o)<=0,o)
            await q.evaluate("FGV.k='T86';figDraw()"); await q.wait_for_timeout(700); await q.screenshot(path=T+f'fg_{nm}1.png'); await q.evaluate("figClose()")
        chk('끝까지 기록 그대로',(await q.evaluate(KEY))==u0); chk('화면 오류 0',not er and not bad,(er,bad)); await ctx.close(); print('모두 통과' if ok else '실패 있음')
asyncio.run(main())
