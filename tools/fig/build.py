import json,re,sys,os,asyncio,io,shutil,zipfile
sys.path.insert(0,'/home/claude/work/fig/s'); os.chdir('s'); from go import load; from draw import fig,FONT; D=load(); os.chdir('..')
from PIL import Image
from playwright.async_api import async_playwright
ID='fig1'; W='/home/claude/work/fig/pack/'; shutil.rmtree(W,ignore_errors=True); os.makedirs(W+ID)
P={36:'Gordon Allport',38:'Freud',45:'Machiavelli',47:'Holland',50:'Rokeach',51:'Allport',52:'Hofstede',67:'Herzberg',82:'Daniel Goleman',84:'Hans Selye',96:'Maslow',99:'Clayton Alderfer',102:'D. McGregor',103:'D. C. McClelland',105:'Vroom',109:'J. S. Adams',113:'E. Locke',117:'Hackman & Oldham',122:'Deci & Ryan',130:'I. Pavlov',135:'Thorndike',136:'Skinner',154:'Tuckman',170:'Joseph A. Litterer',184:'French & Raven',228:'Tversky & Kahneman',232:'Osborn',243:'Mintzberg',245:'Katz',247:'Taylor',248:'Fayol',249:'Weber',250:'Mayo & Roethlisberger',252:'McGregor',255:'Chandler',257:'Child',262:'Hannan & Freeman',263:'Coase',264:'O. E. Williamson',266:'DiMaggio & Powell',267:'Scott',269:'K. Weick',271:'Senge',315:'Lawrence & Lorsch',318:'Woodward',323:'Perrow',325:'J. Thompson',338:'M. E. Porter',363:'W. Ouchi'}
N={23:'루빈의 컵',33:'피그말리온 효과',37:'가면(mask)',53:'유교적 역동성',54:'불확실성 회피성 × 개인주의',63:'안면기법의 예',64:'미네소타 만족 설문지의 예',65:'직무기술 인덱스의 예',66:'조직반응 인덱스의 예',68:'불만족요인과 만족요인의 비교',132:'파블로프의 개 실험',137:'스키너의 쥐 실험',138:'침팬지 실험',139:'반두라 실험',147:'확장된 소시오그램의 예',148:'소시오메트릭스의 예',165:'호손 공장 연구',166:'애쉬의 실험',209:'의사결정나무(decision tree)',273:'Mintzberg의 조직성장경로 모형',294:'Nordstrom 백화점의 조직도',333:'빅데이터의 규모',352:'이카로스 패러독스'}
T={3:'경영의 세기(Stuart Crainer)',8:'Cattell의 성격목록',14:'집단별 가치관의 중요성 순서',16:'한국인의 삶과 가치 변화',19:'정서노동의 비중이 낮은 직무와 높은 직무',25:'홍길동 씨의 모티베이션 크기',26:'기대감에 긍정적 영향을 미치는 요인들',45:'집단 규범의 기능',59:'LBDQ의 예',71:'명목집단법 운용의 가이드라인',73:'반론자 지명기법의 절차'}
FX={24:(-28,0),62:(0,-587),14:(0,-7),18:(0,-7)}
L=[]
for f in json.load(open('figs.json')):
    n=f['n']; t=D[str(n)][0] if str(n) in D else (P.get(n) or N[n]); assert (str(n) in D)+(n in P)+(n in N)==1,n
    L.append(dict(k=f'F{n}',n=n,g='h' if n in P else 'f',t=t,rk=f['r'],i=f['i'],lab=f['lab'],b=f['b']))
for f in json.load(open('tabfig.json')):
    n=f['n']; b=list(f['b']); a=FX.get(n,(0,0)); b[1]+=a[0]; b[3]+=a[1]; assert (f'T{n}' in D)!=(n in T),n
    L.append(dict(k=f'T{n}',n=n,g='t',t=D[f'T{n}'][0] if f'T{n}' in D else T[n],rk=f['r'],i=f['i'],lab=f['lab'],b=b))
L.sort(key=lambda f:(int(f['rk'][1:]),f['i'],f['b'][1],f['b'][0]))
im=None;ck=None
for f in L:
    key=(f['rk'],f['i'])
    if key!=ck: im=Image.open(f'/home/claude/work/out/{f["rk"]}/pages/{f["rk"]}/p{f["i"]:02d}.jpg').convert('RGB'); ck=key
    b=f['b']; b=[max(0,b[0]),max(0,b[1]),min(im.width,b[2]),min(im.height,b[3])]; c=im.crop(b); c.save(f'{W}{ID}/{f["k"]}.jpg',quality=84,optimize=True); f['o']=list(c.size); f['y']=round(b[1]/im.height,4); f['y1']=round(b[3]/im.height,4); del f['b']; f['s']=None
async def main():
    async with async_playwright() as p:
        B=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); q=await B.new_page(viewport={'width':760,'height':900},device_scale_factor=2)
        await q.goto('file:///home/claude/work/fig/s/_t.html')
        for f in L:
            k=f['k'].lstrip('F')
            if k not in D: continue
            s,w=fig('\n'.join(D[k][1])); assert not w,(k,w)
            await q.evaluate("s=>{document.body.innerHTML='<div id=z style=\"position:absolute;left:0;top:0;width:760px;background:#fff\">'+s+'</div>'}",s); await q.evaluate('document.fonts.ready')
            e=await q.query_selector('#z'); g=Image.open(io.BytesIO(await e.screenshot())).convert('L'); f['s']=list(g.size); g.quantize(16).save(f'{W}{ID}/{f["k"]}s.png',optimize=True)
        await B.close()
asyncio.run(main())
J=dict(id=ID,qbase=997000,title='그림·표 모음',figs=L); js=json.dumps(J,ensure_ascii=False,separators=(',',':'))
out='/home/claude/work/out/경조_그림모음.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_STORED) as z:
    z.writestr('jojik/data/quiz/fig1.json',js,zipfile.ZIP_DEFLATED)
    for x in sorted(os.listdir(W+ID)): z.write(W+ID+'/'+x,f'jojik/quiz/{ID}/{x}')
print(len(L),sum(1 for f in L if f['s']),os.path.getsize(out)/1e6,len(js))
