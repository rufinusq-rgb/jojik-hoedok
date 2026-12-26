# 고친 그림만 담은 추가 파일(fig9)을 넣으면 그 그림만 바뀌고 내 그림·개수는 그대로인지
import asyncio
from playwright.async_api import async_playwright
B='http://localhost:8765/jojik-hoedok/'
async def main():
    async with async_playwright() as p:
        ctx=await p.chromium.launch_persistent_context('/tmp/prof_fg',executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1400,'height':900}); q=await ctx.new_page(); er=[]; q.on('pageerror',lambda e:er.append(str(e)))
        await q.goto(B+'app.html'); await q.wait_for_timeout(4500); m0=await q.evaluate("JSON.stringify([U.figMy,U.add])")
        await q.goto(B+'index.html#stay'); await q.wait_for_timeout(700); await q.set_input_files('#zipIn','/home/claude/work/out/figparts/fig9.zip'); await q.wait_for_function("/완료/.test(document.querySelector('#log').textContent)&&!document.querySelector('#go').disabled")
        await q.goto(B+'app.html'); await q.wait_for_timeout(4500)
        r=await q.evaluate("(async()=>{const l=figList(),n=l.filter(f=>f.dir==='quiz/fig9/');const bad=[];for(const f of n){const i=new Image();i.src=f.dir+f.k+'s.png';try{await i.decode();if(i.naturalHeight!==f.s[1])bad.push(f.k)}catch(e){bad.push(f.k)}}return [l.length,new Set(l.map(f=>f.k)).size,l.filter(f=>f.s).length,n.length,bad]})()")
        ok=r==[518,518,435,35,[]] and await q.evaluate("JSON.stringify([U.figMy,U.add])")==m0 and not er; print(r,er,'통과' if ok else '★실패'); await ctx.close()
asyncio.run(main())
