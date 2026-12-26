import fitz,sys,warnings
from PIL import Image,ImageDraw
from heads1 import R
PM={P['lab']:(P['k'],P['s']) for P in R}
d=fitz.open('/home/claude/work/book.pdf')
def crop(lab,y0,y1,z=1.7):
    k,s=PM[lab]; pm=d[k].get_pixmap(matrix=fitz.Matrix(z,z),clip=fitz.Rect(420.5*s+35,y0,420.5*s+400,y1),alpha=False)
    im=Image.frombytes('RGB',(pm.width,pm.height),pm.samples); ImageDraw.Draw(im).text((2,2),str(lab),fill=(255,0,0)); return im
def sheet(L,out,cols=2,z=1.7):
    ims=[crop(*a,z=z) for a in L]; w=max(i.width for i in ims); C=[[] for _ in range(cols)]; h=[0]*cols
    for im in ims:
        c=h.index(min(h)); C[c].append((im,h[c])); h[c]+=im.height+6
    S=Image.new('RGB',(w*cols+6*cols,max(h)),(90,90,90))
    for c,L in enumerate(C):
        for im,y in L: S.paste(im,(c*(w+6),y))
    S.save(out)
