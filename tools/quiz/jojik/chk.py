import json,sys,zipfile,io,glob,collections
from PIL import Image,ImageDraw,ImageFont
OUT='/home/claude/work/out'; F={'r01':11,'r02':39,'r03':289,'r04':555}; Z={}
FT=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],26) if glob.glob('/usr/share/fonts/**/*CJK*',recursive=True) else ImageFont.load_default()
def pg(rk,i):
    z=Z.setdefault(rk,zipfile.ZipFile(f'{OUT}/경조_교재_{rk}.zip')); return Image.open(io.BytesIO(z.read(f'jojik/pages/{rk}/p{i:02d}.jpg'))).convert('RGB')
tiles=[]; asks=[]
for pid in sys.argv[1:]:
    X=json.load(open(f'pk/{pid}/jojik/data/quiz/{pid}.json')); P=collections.defaultdict(lambda:([],[]))
    for b in X['blanks']: P[b['rk'],b['p']][0].append(b)
    for s in X['qspans']: P[s['rk'],s['p']][1].append(s)
    for (rk,i),(bl,sp) in sorted(P.items()):
        im=pg(rk,i); W,H=im.size; d=ImageDraw.Draw(im)
        for s in sp: x=30+22*(s['q']-1); d.rectangle([x,s['y']*H,x+14,(s['y']+s['h'])*H],fill=(40,90,255)); d.text((x,s['y']*H+4),str(s['q']),fill='white',font=FT)
        for b in bl:
            for r in b['r']: d.rectangle([r[0]*W,r[1]*H,(r[0]+r[2])*W,(r[1]+r[3])*H],outline=(255,0,0),width=3)
            r=b['r'][0]; d.text((r[0]*W-16,r[1]*H-6),str(b['q']),fill=(200,0,200),font=FT)
        d.text((W/2,8),f'{pid} {F[rk]+i}',fill=(255,0,0),font=FT)
        tiles.append(im.resize((660,int(H*660/W))))
    for it in X['quiz']['items']:
        for k in('ask','ans'):
            for c in it[k]:
                im=Image.open(f'pk/{pid}/jojik/quiz/{pid}/{c["img"]}').convert('RGB'); W,H=im.size; x,y,w,h=c['r']
                im=im.crop((int(x*W),int(y*H),int((x+w)*W),int((y+h)*H))); im=im.resize((440,max(1,int(im.height*440/im.width)))); d=ImageDraw.Draw(im); d.rectangle([0,0,439,im.height-1],outline=(0,140,0) if k=='ask' else (255,120,0),width=3); d.text((300,2),f"{pid}-{it['q']}{'문' if k=='ask' else '답'}",fill=(255,0,0),font=FT); asks.append(im)
n=0
for a in range(0,len(tiles),6):
    t=tiles[a:a+6]; h=t[0].height; S=Image.new('RGB',(1980,h*((len(t)+2)//3)),'white')
    for k,i in enumerate(t): S.paste(i,(660*(k%3),h*(k//3)))
    n+=1; S.save(f'c_{sys.argv[1]}_{n}.jpg',quality=82)
cols=[[0,[]] for _ in range(4)]
for i in asks:
    c=min(cols,key=lambda c:c[0]) if 0 else cols[0] if cols[0][0]+i.height<1900 else cols[1] if cols[1][0]+i.height<1900 else cols[2] if cols[2][0]+i.height<1900 else cols[3]
    c[1].append((c[0],i)); c[0]+=i.height+8
S=Image.new('RGB',(1800,max(c[0] for c in cols)),'gray')
for k,c in enumerate(cols):
    for y,i in c[1]: S.paste(i,(k*450,y))
S.save(f'a_{sys.argv[1]}.jpg',quality=82); print(sys.argv[1:],len(tiles),n,S.size)
