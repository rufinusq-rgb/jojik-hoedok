# 교재 전체를 넣고 실제 마우스·키보드로 시험: 빈칸·핵심·형광펜·두문자·메모, 되돌리기, 새로고침, 갑자기 꺼짐, 줄어듦 경고, 검색, 쪽 이동, 먼 쪽 그리기, 목차 숫자, 속도
import asyncio,json,shutil,re
from playwright.async_api import async_playwright
B='http://localhost:8765/jojik-hoedok/'; O='/home/claude/work/out/'
ZIPS=[O+f'경조_교재_r0{k}.zip' for k in (4,2,1,3)]+[O+'경조_쪽지시험_구조화_모의고사_추가.zip']; ok=True
def chk(n,c,x=''):
    global ok; ok&=bool(c); print('통과' if c else '★실패',n,x)
async def main():
    shutil.rmtree('/tmp/prof_full',ignore_errors=True)
    async with async_playwright() as p:
        ctx=await p.chromium.launch_persistent_context('/tmp/prof_full',executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1400,'height':1000})
        errs=[]
        async def new():
            q=await ctx.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.on('dialog',lambda d:asyncio.ensure_future(d.accept())); return q
        q=await new(); await q.goto(B+'index.html#stay'); await q.wait_for_timeout(700)
        for k,z in enumerate(ZIPS):
            await q.set_input_files('#zipIn',z); await q.wait_for_function(f"(document.querySelector('#log').textContent.match(/완료/g)||[]).length>={k+1}&&!document.querySelector('#go').disabled",timeout=150000)
        await q.click('#go'); await q.wait_for_timeout(5000)
        L=await q.evaluate("D.pages.map(p=>+p.label)"); chk('쪽 11~878 책 순서대로(넣은 순서와 상관없음)',L==list(range(11,879)))
        chk('짝수 쪽이 왼쪽',await q.evaluate("[...document.querySelectorAll('.spread')].slice(1,-1).every(s=>s.children.length===2&&(+D.pages[+s.children[0].dataset.i].label)%2===0)"))
        # 속도(CPU 4배 느리게)
        cdp=await ctx.new_cdp_session(q); await cdp.send('Emulation.setCPUThrottlingRate',{'rate':4}); await q.evaluate('jumpTo(289,0)'); await q.wait_for_timeout(1500)
        r=await q.evaluate("""(async()=>{const v=$('#viewer');const fr=[];let last=performance.now(),run=true;const loop=()=>{const n=performance.now();fr.push(n-last);last=n;if(run)requestAnimationFrame(loop)};requestAnimationFrame(loop);
          for(let k=0;k<60;k++){v.scrollTop+=180;await new Promise(r=>setTimeout(r,33))}await new Promise(r=>setTimeout(r,800));run=false;fr.sort((a,b)=>a-b);return {median:fr[fr.length>>1]|0,p95:fr[Math.floor(fr.length*.95)]|0,max:fr[fr.length-1]|0}})()""")
        chk('스크롤 속도(CPU 4배 느리게)',r['median']<=34 and r['p95']<150,r); await cdp.send('Emulation.setCPUThrottlingRate',{'rate':1})
        async def go(n):
            await q.fill('#goPage',str(n)) if await q.is_visible('#goPage') else None
            i=n-11; await q.evaluate(f"jumpTo({i},0)"); await q.wait_for_timeout(1500); return i
        async def word(i,txt,nth=0):
            return await q.evaluate("""([i,txt,nth])=>{const s=(searchOf(i)||[]).filter(s=>s[5].includes(txt))[nth];if(!s)return null;const f=s[5].indexOf(txt)/s[5].length;const b=PG[i].ov.getBoundingClientRect();
              const v=document.querySelector('#viewer');v.scrollTop+=b.top+s[2]*b.height-400;const c=PG[i].ov.getBoundingClientRect();return [c.left+(s[1]+s[3]*(f+.03))*c.width,c.top+(s[2]+s[4]/2)*c.height]}""",[i,txt,nth])
        async def tap(btn,i,txt):
            await q.click(btn); await q.wait_for_timeout(900); w=await word(i,txt); await q.wait_for_timeout(400); w=await word(i,txt); await q.mouse.click(*w); await q.wait_for_timeout(900); await q.click(btn); await q.wait_for_timeout(300)
        i=await go(441)
        await q.evaluate("loadWords()"); await q.wait_for_timeout(2500)
        await tap('#mkBtn',i,'유능한'); await tap('#ckBtn',i,'주장이다'); await tap('#hlBtn',i,'초점'); await q.screenshot(path='/home/claude/test/f1.png')
        c=await q.evaluate("[U.add.blanks.filter(b=>b.mine).length,U.add.blanks.filter(b=>b.core).length,U.add.hls.length,U.add.blanks[0].rk,U.add.blanks[0].lp,U.add.blanks.concat(U.add.hls).map(b=>b.r[0])]"); chk('마우스로 내 빈칸·핵심·형광펜',c[:5]==[1,1,1,'r03',152],c)
        # 먼 쪽(4편)에도
        j=await go(757); await tap('#hlBtn',j,'차별화'); chk('4편 형광펜',await q.evaluate("U.add.hls.length===2&&U.add.hls[1].rk==='r04'"))
        await q.evaluate("mkUndo&&mkUndo()"); chk('되돌리기',await q.evaluate("U.add.hls.length")==1,await q.evaluate("U.add.hls.length"))
        await tap('#hlBtn',j,'차별화')
        # 메모·두문자는 기록 함수로
        await q.evaluate(f"addMemo({i},.3,.6)"); await q.wait_for_timeout(300); await q.keyboard.type('메모 시험'); await q.wait_for_timeout(1500)
        await q.reload(); await q.wait_for_timeout(5000)
        c=await q.evaluate("[U.add.blanks.length,U.add.hls.length,Object.keys(NOTES),Object.values(NOTES).flatMap(n=>n.memos.map(m=>m.t))]"); chk('새로고침 뒤 그대로',c[0]==2 and c[1]==2 and c[2]==['p30152'] and c[3]==['메모 시험'],c)
        # 갑자기 꺼짐
        await q.evaluate("Store.flush=async()=>{};U.add.blanks.push({...U.add.blanks[0],id:'m-kill'});saveU()"); await q.wait_for_timeout(900); await q.close(run_before_unload=False)
        q=await new(); await q.goto(B+'app.html'); await q.wait_for_timeout(5000); chk('갑자기 꺼져도 마지막 빈칸 남음',await q.evaluate("U.add.blanks.some(b=>b.id==='m-kill')"))
        r=await q.evaluate("""(async()=>{const I=window.JOJIK;const names=[];I.Drive.find=async()=>null;I.Drive.saveText=async n=>{names.push(n)};await I.Local.meta.put('pushedCounts',{b:30,d:10,m:10,h:40});let m='';try{await I.Sync.push()}catch(e){m=e.code}return [m,names,(await I.Sync.snapshot()).app,I.CFG.FOLDER]})()""")
        chk('기록이 갑자기 줄면 드라이브 저장 멈춤',r[0]=='shrink' and all('확인필요' in x for x in r[1]),r); chk('기록 파일 표식·폴더',r[2:]==['jojik-hoedok','경영조직 회독 앱'])
        await q.reload(); await q.wait_for_timeout(4500)
        # 먼 쪽이 그려지는지: 목차 띠 수 = 제목 수
        bad=[]
        for n in (60,200,215,250,359,517,665,707,837,872):
            i=await go(n); a=await q.evaluate(f"[PG[{i}].ov.querySelectorAll('.band').length,heads().filter(h=>h.p==={i}&&h.lv>=3).reduce((s,h)=>s+1+(h.lv<7?(h.r2||[]).length:0),0),PG[{i}].img.naturalWidth]")
            if a[0]!=a[1] or a[2]!=1309: bad.append((n,a))
        chk('먼 쪽 목차 띠·그림',not bad,bad)
        # 검색
        await q.fill('#q','호손'); await q.wait_for_timeout(1500); n=await q.evaluate("document.querySelectorAll('#tree .item').length"); chk('검색 「호손」',n>0,n); await q.fill('#q','호순공장'); await q.wait_for_timeout(1500); n=await q.evaluate("document.querySelectorAll('#tree .item').length"); chk('비슷한 글자 검색 「호순공장」',n>0,n); await q.fill('#q',''); await q.wait_for_timeout(500)
        # 목차 숫자 다시 세기(파이썬)
        H=await q.evaluate("heads().map(h=>[h.id,h.lv,h.t])"); G=await q.evaluate("[...headCounts()]"); G=dict(map(tuple,G))
        import collections
        C='①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮';RN='ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫ'
        def num(t):
            m=re.match(r'^제(\d+)장',t) or re.match(r'^\((\d+)\)',t) or re.match(r'^(\d+)[\).]',t)
            return int(m[1]) if m else C.find(t[0])+1 or RN.find(t[0])+1
        kids=collections.defaultdict(list); st=[]
        for h in H:
            while st and st[-1][1]>=h[1]: st.pop()
            if st: kids[st[-1][0]].append(h)
            st.append(h)
        E={}
        for h in H:
            ks=kids[h[0]]
            if h[1]>=2 and len(ks)>=2 and len({k[1] for k in ks})==1 and [num(k[2]) for k in ks]==list(range(1,len(ks)+1)): E[h[0]]=len(ks)
        d=[(k,E.get(k),G.get(k)) for k in set(E)|set(G) if E.get(k)!=G.get(k)]; T={h[0]:h[2] for h in H}
        chk('목차 숫자',not d,(len(G),[(T[k][:30],a,b) for k,a,b in d[:12]]))
        n=await q.evaluate("answerBlocks().every(b=>b.rows.length>0)"); chk('답안 탭(목차 연습)',n,await q.evaluate("answerBlocks().length"))
        chk('화면 오류 없음',not errs,errs[:3]); await ctx.close(); print('전체','통과' if ok else '실패')
asyncio.run(main())
