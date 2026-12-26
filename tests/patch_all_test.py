# 새 추가 파일 시험: 기록 보존, 옛 파일 대체, 문항 58개 그림, 빈칸·막대 그리기, 구조화, 새로고침
import asyncio,json,shutil
from playwright.async_api import async_playwright
B='http://localhost:8765/jojik-hoedok/'; O='/home/claude/work/out/'; ok=True
def chk(n,c,x=''):
    global ok; ok&=bool(c); print('통과' if c else '★실패',n,x)
async def main():
    shutil.rmtree('/tmp/prof_q3',ignore_errors=True); shutil.copytree('/tmp/prof_q','/tmp/prof_q3')
    async with async_playwright() as p:
        ctx=await p.chromium.launch_persistent_context('/tmp/prof_q3',executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1400,'height':1000})
        q=await ctx.new_page(); er=[]; bad=[]; q.on('pageerror',lambda e:er.append(str(e))); q.on('dialog',lambda d:asyncio.ensure_future(d.accept())); q.on('response',lambda r:bad.append(r.url) if r.status>=400 and 'localhost' in r.url else None)
        await q.goto(B+'index.html#stay'); await q.wait_for_timeout(700); await q.set_input_files('#zipIn',O+'경조_쪽지시험_구조화_모의고사_추가.zip')
        await q.wait_for_function("/완료/.test(document.querySelector('#log').textContent)&&!document.querySelector('#go').disabled",timeout=60000)
        await q.goto(B+'app.html'); await q.wait_for_timeout(5000)
        r=await q.evaluate("[D.quiz.items.length,new Set(D.quiz.items.map(i=>i.key)).size,new Set(D.quiz.items.map(i=>i.q)).size,D.quiz.items.filter(i=>i.dir.includes('m07')||i.dir.includes('m14')).length]"); chk('문항 수·겹침 없음·옛 모의고사 숨김',r[0]==r[1]==r[2] and r[3]==0,r)
        chk('푼 기록 이어짐',await q.evaluate("['p:m07:1','p:m14:3'].map(k=>D.quiz.items.some(i=>i.key===k)&&U.qres[k].last).join()")=='o,x'); chk('내 빈칸 그대로',await q.evaluate("items('blanks').some(b=>b.id==='m-t1')"))
        r=await q.evaluate("""(async()=>{const out=[];for(const it of D.quiz.items)for(const c of [...it.ask,...it.ans]){const im=new Image();im.src=it.dir+c.img;try{await im.decode()}catch(e){out.push(it.key+c.img)}}return out})()"""); chk('문제·해설 그림 전부 열림',not r,r)
        # 빈칸·막대가 있는 쪽 전부 그려 보고 개수 비교
        r=await q.evaluate("""(async()=>{const bl=items('blanks').filter(b=>!b.mine&&!b.core),sp=D.qspans;const P=[...new Set([...bl.map(b=>b.p),...sp.map(s=>s.p)])].sort((a,b)=>a-b);const bad=[];
          for(const p of P){document.querySelector('#viewer').scrollTo({top:PG[p].box.offsetTop});await new Promise(r=>setTimeout(r,220));const n=PG[p].ov.querySelectorAll('.bl').length,w=bl.filter(b=>b.p===p).reduce((s,b)=>s+b.r.length,0),m=PG[p].ov.querySelectorAll('.qsp').length,v=sp.filter(s=>s.p===p).length;const mine=items('blanks').filter(b=>b.p===p&&(b.mine||b.core)).reduce((s,b)=>s+b.r.length,0);if(n!==w+mine||m!==v)bad.push([D.pages[p].label,n,w,m,v])}return [P.length,bl.length,sp.length,bad]})()"""); chk('쪽마다 빈칸·답 막대 그려짐',not r[3],r)
        i=await q.evaluate("D.pages.findIndex(p=>p.label==='116')"); await q.evaluate(f"jumpTo({i},0)"); await q.wait_for_timeout(1500); await q.screenshot(path='/home/claude/test/n_mock.png')
        chk('모의고사는 노랑',await q.evaluate(f"PG[{i}].ov.querySelectorAll('.bl.mock').length")>=5)
        i=await q.evaluate("D.pages.findIndex(p=>p.label==='262')"); await q.evaluate(f"jumpTo({i},0)"); await q.wait_for_timeout(1500); 
        b=await q.query_selector(f".bl.core >> nth=0"); await q.screenshot(path='/home/claude/test/n_quiz.png')
        # 문항마다 열어 보기
        fail=[]
        for it in await q.evaluate("D.quiz.items.map(i=>[i.q,i.key])"):
            await q.evaluate(f"openQuiz({it[0]})"); await q.wait_for_timeout(60)
            t=await q.evaluate("document.querySelector('#quiz,#qz,.quiz,[id*=qui]')?.innerText?.length||0"); 
            if er: fail.append((it,er[-1])); er.clear()
        chk('문항 전부 열림',not fail,fail); await q.wait_for_timeout(500); await q.screenshot(path='/home/claude/test/n_open.png')
        await q.keyboard.press('Escape'); await q.reload(); await q.wait_for_timeout(4500)
        r=await q.evaluate("(()=>{gzResolve();const k=D.struct.flatMap(g=>g.kws);return [D.struct.length,k.length,k.filter(x=>x.st==='chap').map(x=>x.t)]})()"); chk('구조화 13장',r[0]==13,r)
        for n,g in ((3,'n_gz3'),(9,'n_gz9'),(12,'n_gz12')):
            await q.evaluate(f"gzOpen({n},true)"); await q.wait_for_timeout(700); await q.screenshot(path=f'/home/claude/test/{g}.png'); await q.evaluate("document.querySelector('#gzv').remove()")
        await q.evaluate("saveU()"); await q.wait_for_timeout(1200); await q.reload(); await q.wait_for_timeout(4500); chk('새로고침 뒤 기록',await q.evaluate("U.qres['p:m07:1'].last+U.add.blanks.length")=='o1')
        # 같은 파일을 한 번 더 넣어도 그대로
        await q.goto(B+'index.html#stay'); await q.wait_for_timeout(700); await q.set_input_files('#zipIn',O+'경조_쪽지시험_구조화_모의고사_추가.zip'); await q.wait_for_function("/완료/.test(document.querySelector('#log').textContent)&&!document.querySelector('#go').disabled",timeout=60000); await q.goto(B+'app.html'); await q.wait_for_timeout(4500)
        r=await q.evaluate("[D.quiz.items.length,D.struct.length,U.add.blanks.length]"); chk('두 번 넣어도 같음',r[1:]==[13,1],r)
        chk('화면 오류 0',not er and not bad,(er,bad)); await ctx.close(); print('모두 통과' if ok else '실패 있음')
asyncio.run(main())
