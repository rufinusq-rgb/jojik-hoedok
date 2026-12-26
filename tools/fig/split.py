import json,os,zipfile
W='/home/claude/work/fig/pack/fig1/'; O='/home/claude/work/out/'
J=json.loads(zipfile.ZipFile(O+'경조_그림모음.zip').read('jojik/data/quiz/fig1.json')) if not os.path.exists('/home/claude/work/fig/figs_all.json') else json.load(open('/home/claude/work/fig/figs_all.json'))
json.dump(J,open('/home/claude/work/fig/figs_all.json','w'),ensure_ascii=False)
P=[[]];z=0
for f in J['figs']:
    s=sum(os.path.getsize(W+f['k']+e) for e in ['.jpg']+(['s.png'] if f['s'] else []))
    if z+s>3.3e6: P.append([]);z=0
    P[-1].append(f);z+=s
def put(z,i,figs):
    d=f'fig{i+1}'; z.writestr(f'jojik/data/quiz/{d}.json',json.dumps(dict(id=d,qbase=981000+i*1000,title='그림·표 모음',figs=figs),ensure_ascii=False,separators=(',',':')))
    for f in figs:
        for e in ['.jpg']+(['s.png'] if f['s'] else []): z.write(W+f['k']+e,f'jojik/quiz/{d}/{f["k"]}{e}')
with zipfile.ZipFile(O+'경조_그림모음.zip','w',zipfile.ZIP_STORED) as z:
    for i,x in enumerate(P): put(z,i,x)
os.makedirs(O+'figparts',exist_ok=True)
for i,x in enumerate(P):
    with zipfile.ZipFile(O+f'figparts/fig{i+1}.zip','w',zipfile.ZIP_STORED) as z: put(z,i,x)
    print(i+1,len(x),os.path.getsize(O+f'figparts/fig{i+1}.zip')/1e6)
