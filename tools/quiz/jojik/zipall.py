import zipfile,os,sys
P='/home/claude/work/q/pk'
def z(name,ids):
    f=f'/home/claude/work/out/{name}'
    with zipfile.ZipFile(f,'w',zipfile.ZIP_STORED) as Z:
        for i in ids:
            for r,_,fs in sorted(os.walk(f'{P}/{i}')):
                for x in sorted(fs): Z.write(os.path.join(r,x),os.path.relpath(os.path.join(r,x),f'{P}/{i}'))
    print(name,round(os.path.getsize(f)/1e6,1),'MB')
Q=[f'q{k:02d}' for k in (2,3,4,5,6,8,9,10,11,12,13)]
z('경조_쪽지시험_구조화_모의고사_추가.zip',Q+['x07','x14','g30','g32','gz1','gz2'])
