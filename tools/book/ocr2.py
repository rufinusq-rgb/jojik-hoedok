import json,fitz,subprocess,os,re,warnings; warnings.filterwarnings('ignore')
from PIL import Image
from multiprocessing import Pool
import pickle
R=pickle.load(open('feat2.pkl','rb')); PM={P['lab']:(P['k'],P['s']) for P in R}; HD=json.load(open('heads.json'))
os.makedirs('/tmp/o',exist_ok=True); os.environ['OMP_THREAD_LIMIT']='1'
def init(): global d; d=fitz.open('book.pdf')
def f(a):
    n,idx=a; ims=[]
    for i in idx:
        h=HD[i]; k,s=PM[h['lab']]; 
        for b in [h['l']]+h['r2']:
            x1=h['x1'] if b is h['l'] else b[2]; cy=(b[1]+b[3])/2
            pm=d[k].get_pixmap(matrix=fitz.Matrix(4.2,4.2),clip=fitz.Rect(420.5*s+b[0]-3,cy-6.6,420.5*s+x1+3,cy+6.6),alpha=False,colorspace=fitz.csGRAY); ims.append((i,Image.frombytes('L',(pm.width,pm.height),pm.samples)))
    out={}
    for j,(i,im) in enumerate(ims):
        W=Image.new('L',(im.width+40,im.height+24),255); W.paste(im,(20,12)); p=f'/tmp/o/{n}_{j}.png'; W.save(p)
    open(f'/tmp/o/{n}.txt','w').write('\n'.join(f'/tmp/o/{n}_{j}.png' for j in range(len(ims))))
    t=subprocess.run(['tesseract',f'/tmp/o/{n}.txt','-','-l','kor+eng','--psm','7'],capture_output=True,text=True).stdout.split('\f')
    for (i,_),x in zip(ims,t): out[i]=(out.get(i,'')+' '+x.strip().replace('\n',' ')).strip()
    return out
if __name__=='__main__':
    I=list(range(len(HD))); J=[(n,I[a:a+60]) for n,a in enumerate(range(0,len(I),60))]; O={}
    with Pool(2,init) as p:
        for o in p.imap_unordered(f,J): O.update(o)
    json.dump(O,open('ocr2.json','w'),ensure_ascii=False); print(len(O))
